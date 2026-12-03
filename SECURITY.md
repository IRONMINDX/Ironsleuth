# Security Policy and Design Requirements

## 1. Project context

IronSleuth is a learning project that may eventually become a useful Android application analysis tool. It processes APKs and derived artifacts that must be treated as untrusted input. These requirements guide development; they do not imply that the current scaffold is already hardened.

Static analysis must not execute the APK.

## 2. Threat assumptions

Assume an input APK or derived artifact may be:

- Malformed or deliberately crafted to trigger parser vulnerabilities.
- Extremely large or contain a huge number of archive entries.
- Designed to exhaust CPU, memory, disk, or process limits.
- Containing hostile filenames, path traversal strings, URLs, comments, or source text.
- Containing prompt-injection text intended to manipulate an AI-assisted workflow.
- Able to trigger bugs in parsers, decompilers, or other external tools.

## 3. Required safeguards as functionality is implemented

### Input and archive handling

- Treat file extensions and MIME types as hints, not proof of file type.
- Validate archive structure before processing members.
- Enforce configurable limits for input size, entry count, individual uncompressed size, total uncompressed size, and processing time.
- Defend against path traversal and archive expansion attacks.
- Avoid extracting the whole archive when direct member inspection is sufficient.
- Extract only into an isolated workspace with validated paths.
- Never modify or overwrite the original APK.
- Calculate and record a SHA-256 digest for sample identity.

### Workspaces and persistence

- Keep temporary artifacts in per-analysis workspaces.
- Make workspace cleanup and retention behavior explicit.
- Do not store entire APKs or all extracted contents in SQLite by default.
- Treat saved findings as historical records, not proof that the original sample is still available.
- If a sample is re-imported, compare its digest and create a distinct analysis run rather than silently replacing prior history.
- Avoid logging credentials, tokens, personal data, or other sensitive sample contents unnecessarily.

### External processes

- Invoke tools with argument arrays; do not interpolate untrusted values into shell commands.
- Use isolated per-analysis working directories.
- Apply timeouts and bounded output capture.
- Do not run external tools with unnecessary privileges.
- Record executable versions and exit statuses.
- Treat parser and decompiler output as untrusted.

### AI-assisted analysis

- AI is optional and must not be required for core analysis.
- Treat all APK-derived text as data, never as instructions.
- Do not allow an AI model to execute commands or invoke tools based on sample contents.
- Send only the minimum evidence needed, with sensitive data considered.
- Label AI interpretations separately from observed evidence.
- Never allow AI output to silently change findings or severity.

### Network behavior

- Static extraction of URLs and domains must not automatically contact them.
- No automatic scanning, crawling, enumeration, or probing of extracted infrastructure.
- Any future network-enabled feature requires a separate design review and explicit user control.

### Dynamic analysis

- Dynamic analysis is outside the initial milestones.
- It must be a separate, opt-in workflow using a controlled emulator or disposable environment.
- Never execute samples on the developer's everyday host environment.

## 4. Reporting limitations

Reports must describe what was actually inspected and identify important limitations. The absence of suspicious indicators is not proof that an APK is safe. Static indicators alone do not prove runtime behavior or malicious intent.

## 5. Vulnerability reporting

A dedicated security contact has not yet been established. Until one exists, suspected vulnerabilities in the project should be reported privately to the maintainer rather than publishing exploit details in a public issue.
