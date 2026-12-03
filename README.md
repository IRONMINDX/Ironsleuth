# IronSleuth

**A learning project exploring Android application analysis.**

IronSleuth is an experimental, open-source project I'm building to learn by doing: Python development, software design, Android application internals, static analysis, and security engineering. The long-term ambition is to grow it into a useful tool for inspecting Android application packages (APKs), collecting technical evidence, and producing clear reports.

> **Project status:** Early learning and development. The repository currently contains planning documents and a starter scaffold. Functional APK analysis has not been implemented yet. Interfaces, dependencies, and architecture may change as the project develops.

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

These are goals, not features that are available today.

## What it is not

IronSleuth is not currently an antivirus, a malware-verdict engine, an exploit generator, or an infrastructure-scanning platform. Finding a permission, API reference, URL, or other static indicator does not by itself prove that an app performs a behavior or is malicious. Static analysis also cannot establish that an app is safe.

## Learning and development approach

This is a learning project, so the implementation will grow incrementally. Important choices will be explored, compared, and documented as the project evolves. AI coding tools may help with focused implementation tasks, but generated code must be reviewed, understood, and tested before it is accepted.

The current plan is to use:

- **Python** for the CLI and analysis logic.
- **Typer** as a candidate for the CLI framework.
- **Androguard** for Android and DEX inspection where it fits.
- **JADX** for Java-like source decompilation when needed.
- **Apktool** for resource decoding when useful.
- **pytest** and **Ruff** for tests and code quality.
- **SQLite** as a possible lightweight store for persistent analysis metadata once the basic ingestion workflow is working.

These are planned or candidate technologies, not all installed dependencies. Choices can change when we understand the requirements better.

## Intended CLI direction

The command interface is still to be implemented. Possible future commands include:

```bash
ironsleuth info sample.apk
ironsleuth analyze sample.apk --output report.json
ironsleuth decompile sample.apk --output-dir ./decompiled
```

The initial implementation will be much smaller: accept an APK, validate the input, calculate its SHA-256 hash, inspect its archive structure, and return basic structured information.

## Development roadmap

1. [x] Establish project identity and initial scope.
2. [x] Draft initial architecture and security principles.
3. [x] Select the MIT licence.
4. [ ] Create the public repository and make the initial commit.
5. [ ] **M1 — APK ingestion:** input validation, hashing, and bounded archive inspection.
6. [ ] **M2 — Manifest analysis:** package metadata, permissions, and components.
7. [ ] **M3 — Static analysis:** selected DEX, resource, and network-indicator extraction.
8. [ ] **M4 — Evidence handling:** normalized observations, provenance, and correlation.
9. [ ] **M5 — Storage and reporting:** optional persistent history and portable exports.
10. [ ] **Later exploration:** optional AI-assisted interpretation and isolated dynamic-analysis research.

The roadmap is provisional. Each milestone should be small enough to understand, test, and revise.

## Security

APK files and everything derived from them are untrusted input. Static analysis must not execute an APK or automatically contact URLs found inside it. Read [SECURITY.md](SECURITY.md) before contributing or running analysis experiments.

## Contributing

Contribution guidance will be expanded as the project becomes functional. For now, substantial changes should be discussed before implementation. See [AGENTS.md](AGENTS.md) for the expectations given to AI coding agents.

## Licence

IronSleuth is intended to be distributed under the MIT License. See [LICENSE](LICENSE). The copyright-holder placeholder in that file must be replaced before publishing the repository.
