# ADR-001: Hybrid APK inspection

- **Status:** Proposed
- **Date:** 2026-12-03

## Context

IronSleuth needs to inspect APK contents. Extracting every entry up front can waste disk space and expose the tool to unnecessary archive-extraction risks. Direct archive access is efficient, but some parsers or external tools may require filesystem paths.

## Decision

Use direct, read-only archive inspection by default. Read individual members directly where possible. Selectively extract files, or create a separate working copy, only when an operation requires filesystem paths or may modify data.

## Consequences

- Avoids unnecessary full extraction for simple inspection.
- Supports tools that need real files through controlled extraction.
- Requires explicit archive limits and safe path handling.
- Adds some branching between direct-read and extraction workflows.
