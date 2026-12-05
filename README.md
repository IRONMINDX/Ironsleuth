# IronSleuth

**A learning project exploring Android application analysis.**

IronSleuth is an experimental, open-source project I'm building to learn by doing: Python development, software design, Android application internals, static analysis, and security engineering. The long-term ambition is to grow it into a useful tool for inspecting Android application packages (APKs), collecting technical evidence, and producing clear reports.

> **Project status:** Early learning and development. The initial repository foundation is in place, and the first APK-ingestion workflow is being implemented. IronSleuth is not a production-ready analysis tool.

## Why build it?

The goal is to learn how an Android analysis tool works by building one in small, understandable steps. The project will prioritize:

- Learning the formats and structures inside Android APKs.
- Building a small Python CLI before considering a graphical interface.
- Extracting technical observations and keeping their evidence and provenance.
- Practising secure handling of untrusted files and external tools.
- Understanding and documenting engineering decisions instead of adding complexity without a reason.
- Keeping core analysis useful without requiring an AI service.

## What it may become

If development goes well, IronSleuth may eventually support:

- APK metadata and Android manifest inspection.
- DEX and application-code analysis.
- Resource and network-indicator extraction.
- Evidence correlation and historical analysis records.
- Exportable TXT, JSON, and HTML reports.
- Optional AI-assisted interpretation that is clearly separated from observed evidence.

These are goals, not features that are all available today.

## What it is not

IronSleuth is not currently an antivirus, a malware-verdict engine, an exploit generator, or an infrastructure-scanning platform. Finding a permission, API reference, URL, or other static indicator does not by itself prove that an app performs a behavior or is malicious. Static analysis also cannot establish that an app is safe.

## Learning and development approach

This is a learning project, so the implementation will grow incrementally. Important choices will be explored, compared, and documented as the project evolves. AI coding tools may help with focused implementation tasks, but generated code must be reviewed, understood, and tested before it is accepted.

The initial implementation uses:

- **Python** for the CLI and analysis logic.
- **Python's standard library** for initial file handling, hashing, ZIP inspection, and argument parsing.
- **Androguard 4.1.x** for the initial Android manifest decoding adapter. The adapter is isolated under `ironsleuth.parsers` and is not yet used by the M1 `info` command.
- **pytest** and **Ruff** for tests and code quality.
- **SQLite** as a possible lightweight store for persistent analysis metadata once the basic ingestion workflow is working.

Other tools such as Androguard, JADX, and Apktool may be evaluated when later milestones require them. They are not dependencies of the initial ingestion workflow.

## Current command

After installing the project in editable mode, the initial command is:

```bash
pip install -e ".[dev]"
ironsleuth info sample.apk
```

The `info` command is intended to validate the input, calculate its SHA-256 digest, inspect ZIP archive metadata, and print a JSON summary. It does not decompile or execute the APK.

The M2.1 parser experiment exposes `decode_android_manifest(Path)` in
`ironsleuth.parsers.manifest`. It returns decoded XML text and wraps Androguard
parser failures in `ManifestParsingError`; it does not perform manifest analysis.

The M2.2 metadata parser exposes `extract_app_metadata(str)` in
`ironsleuth.parsers.metadata`. It returns an `AppMetadata` value containing
basic package, version, and SDK declarations from the decoded XML.

M2.3 also preserves requested permission declarations in `AppMetadata`. These
are manifest declarations only; they do not prove that a permission was
granted or used at runtime.

## Development roadmap

1. [x] Establish project identity and initial scope.
2. [x] Draft initial architecture and security principles.
3. [x] Select the MIT licence.
4. [x] Create the public repository and make the initial commit.
5. [x] **M1 — APK ingestion:** input validation, hashing, and bounded archive inspection.
6. [ ] **M2 — Manifest analysis:** package metadata, permissions, and components.
7. [ ] **M3 — Static analysis:** selected DEX, resource, and network-indicator extraction.
8. [ ] **M4 — Evidence handling:** normalized observations, provenance, and correlation.
9. [ ] **M5 — Storage and reporting:** optional persistent history and portable exports.
10. [ ] **Later exploration:** optional AI-assisted interpretation and isolated dynamic-analysis research.

The roadmap is provisional. Each milestone should be small enough to understand, test, and revise.

## Security

APK files and everything derived from them are untrusted input. Static analysis must not execute an APK or automatically contact URLs found inside it. Read [SECURITY.md](SECURITY.md) before contributing or running analysis experiments.

The initial archive inspector reads ZIP central-directory metadata and does not extract or decompress archive members. It applies limits to input size, entry count, and declared uncompressed sizes. These checks are an initial safeguard, not a complete sandbox or a guarantee that hostile parser inputs are harmless.

## Contributing

Contribution guidance will be expanded as the project becomes functional. For now, substantial changes should be discussed before implementation. See [AGENTS.md](AGENTS.md) for the expectations given to AI coding agents.

## Licence

IronSleuth is intended to be distributed under the MIT License. See [LICENSE](LICENSE). The copyright-holder placeholder in that file must be replaced before publishing the repository.
