# IronSleuth Architecture

**Status:** Working proposal for a learning project. This document describes intended direction, not implemented functionality. It should evolve as we learn more and test the design.

## 1. Project and design goals

IronSleuth is being built as a practical way to learn Python, Android application internals, static analysis, and software engineering. The first goal is a small local CLI, not a production-grade analysis platform.

The architecture should:

- Keep the first implementation small and understandable.
- Separate command-line handling from analysis logic.
- Preserve the original APK and record its SHA-256 digest.
- Prefer direct archive inspection, extracting only what a task requires.
- Treat APK contents and outputs from analysis tools as untrusted.
- Keep observations linked to the evidence that produced them.
- Work without an AI service; AI interpretation, if ever added, remains optional.
- Avoid speculative abstractions and dependencies before a real need exists.

## 2. Initial analysis flow

```text
User selects APK
      |
      v
Input validation
      |
      v
Record sample identity (SHA-256)
      |
      v
Inspect APK archive directly
      |
      +---- Read entries and metadata in place
      |
      +---- Selectively extract files when a parser/tool needs paths
      |
      v
Collect structured observations
      |
      v
Return results / export report
      |
      +---- Optional persistent history (later; SQLite candidate)
```

The initial M1 milestone stops at safe input validation, hashing, bounded archive inspection, and basic structured output. M2.1 adds an isolated Androguard adapter that can decode manifest XML text. M2.2 adds a standard-library XML parser and `AppMetadata` model for basic package, version, and SDK declarations. M2.3 adds ordered requested-permission declarations to that model; these are observations of manifest contents, not evidence of grants or runtime use. None of these M2 parsers connect to the M1 CLI. DEX analysis, decompilation, databases, and AI remain later work.

## 3. Proposed package layout

Create modules only when a milestone needs them. Do not create empty packages just to match a diagram.

```text
src/ironsleuth/
    __init__.py
    cli/                 # command parsing and user-facing output
    ingestion/           # input validation, hashing, archive inspection
    models/              # small data structures shared by modules
    parsers/             # APK component parsers, added when needed
    analyzers/           # focused analysis rules, added when needed
    evidence/            # observations and provenance, added when needed
    reporting/           # export formats, added when needed
```

This is a direction, not a requirement to create every directory immediately. The first implementation may need only `cli` and `ingestion`.

## 4. Component responsibilities

### CLI

Parse user arguments, present progress and errors, and call application functionality. It should not contain APK parsing or analysis logic.

### Ingestion

Validate the input file, calculate its SHA-256 digest, inspect the archive safely, and establish the sample identity. It must not modify the original APK.

### Parsers

Read specific APK structures and convert them into IronSleuth-owned values. Third-party parser objects should remain inside the adapter boundary. A parser reports what it observed; it does not decide that an app is malicious.

### Analyzers

Apply focused rules to parsed data and produce observations with evidence references. Avoid claiming runtime behavior based only on static indicators.

### Evidence and findings

Keep the source of each observation: relevant archive member, file path, class/method or location where available, tool name/version, and limitations. Distinguish direct observations from inferences and unverified interpretations.

### Reporting

Present stored observations without inventing or silently changing evidence. JSON is useful for structured output; readable text and HTML can be added as needs become clear.

### Optional AI interpretation

AI is a possible later feature, not a dependency of core analysis. It may summarize or interpret bounded evidence, but must not invent artifacts, execute commands, or silently alter findings and severity.

## 5. APK preservation and inspection strategy

### Original sample

Treat the user-provided APK as immutable input:

- Never write analysis output into the original file.
- Calculate and record SHA-256 during ingestion.
- Use direct, read-only archive access where possible.
- If an operation may modify data or requires a filesystem tree, use a separate working copy or extracted workspace.
- A later integrity check may recompute the hash to confirm the original still matches the recorded sample identity.

A separate full copy is not required for every read-only operation. The implementation should avoid needless duplication while ensuring tools that may write to files never receive the original as a writable target.

### Hybrid archive inspection

Use a hybrid approach:

1. Read archive entries and metadata directly by default.
2. Read individual members directly when supported by the relevant parser.
3. Extract only selected members or create a working copy when a tool genuinely requires filesystem paths or may modify its input.
4. Keep extracted data inside an isolated per-analysis workspace.

Direct reading is not automatically safe. Enforce limits on input size, entry count, individual uncompressed size, total uncompressed size, and processing time. Validate member paths and avoid writing outside the workspace.

## 6. Workspace, history, and exports

These are separate concerns and should not be conflated.

### Temporary workspace

Use a per-analysis temporary workspace for extracted files and intermediate artifacts. Clean it up according to an explicit lifecycle policy. Do not delete it while a tool is still using it.

### Persistent analysis history

Offer persistent history as an option once the basic workflow is stable. SQLite is the current candidate for lightweight local metadata, such as:

- Sample SHA-256 and basic APK metadata.
- Analysis timestamps and status.
- Findings and evidence references.
- Tool names and versions.
- References to retained artifacts, if any.

The database should not automatically become a repository for entire APK binaries or every extracted file. Keep the original sample under the user's control. Database schema and retention rules should be designed when the persistence milestone begins.

### Exportable reports

Allow users to export results to a location they choose. JSON is the first structured format to consider; readable TXT and HTML can follow. Exporting a report should not require retaining a persistent database.

### Historical analysis when the APK is unavailable

Retain saved analysis records independently of the original APK's continued availability. If the original is missing:

- Show the historical findings and report data that were retained.
- Clearly mark the original sample as unavailable.
- Do not imply that a fresh analysis can be run.
- Allow the user to re-import a sample for a new analysis.

When a sample is re-imported, compare its SHA-256 digest with the recorded digest. A matching digest indicates matching file bytes; a different digest represents a different sample, even if the filename is the same. A new analysis should be recorded separately rather than silently overwriting the historical run.

## 7. External tool integration

JADX and Apktool are external tools, not Python libraries embedded in the analysis logic. If integration is needed:

- Invoke tools using argument arrays, never shell-interpolated command strings.
- Check executable availability and record tool versions.
- Use dedicated per-analysis working directories.
- Apply timeouts and bounded output capture.
- Capture exit status and useful error information.
- Never execute the APK itself.

Androguard 4.1.x is a runtime dependency for the M2.1 manifest decoding adapter. The adapter uses its `APK` parser with manifest analysis enabled and accesses the decoded Android manifest through the documented AXML interface. Keep Androguard-specific types inside `ironsleuth.parsers`; expand this integration only when a later milestone requires a specific analysis feature.

## 8. Conceptual finding structure

A future finding may include:

- Stable finding or rule identifier.
- Title and concise description.
- Severity/priority only when justified.
- Classification such as observed, inferred, or unverified.
- Evidence references and provenance.
- Tool name and version.
- Confidence rationale, if confidence is used.
- Limitations and suggested manual verification.

Do not finalize a schema before the first real parsers and findings exist.

## 9. Decisions still open

- Exact Python version and dependency versions.
- CLI framework and final command names.
- Archive limits and configuration mechanism.
- Workspace retention defaults and user-facing options.
- When to introduce SQLite and its schema.
- Report defaults and supported formats.
- Whether a future GUI or web interface is worthwhile.
- Whether AI-assisted interpretation adds enough value and what data it may receive.
- Whether dynamic analysis is feasible and how it can be safely isolated.

Important decisions should be recorded in `docs/adr/`. ADRs should capture the context, alternatives, decision, and consequences. They are not needed for every small coding choice.
