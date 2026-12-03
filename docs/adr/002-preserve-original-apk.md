# ADR-002: Preserve the original APK

- **Status:** Proposed
- **Date:** 2026-12-03

## Context

Analysis tools may create, modify, or extract files. The original sample should remain a stable reference so analysis can be reproduced and its identity checked.

## Decision

Treat the user-provided APK as immutable input. Calculate and record its SHA-256 digest during ingestion. Read it directly when safe and practical. Any operation that writes files must use a separate working copy or isolated workspace. A later integrity check may recompute the digest.

## Consequences

- The original sample is not intentionally modified by IronSleuth.
- The digest provides a practical identity check for re-imports and historical records.
- Some operations may require extra disk space for working data.
- SHA-256 identifies file bytes; it does not establish that a sample is safe or malicious.
