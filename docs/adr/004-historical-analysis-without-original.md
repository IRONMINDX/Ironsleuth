# ADR-004: Retain historical analysis when the original APK is unavailable

- **Status:** Proposed
- **Date:** 2026-12-03

## Context

A user may delete or move an APK after analysis but still want to revisit previously saved findings. Historical results should not disappear merely because the original file is no longer present.

## Decision

Allow saved analysis records and reports to be viewed and exported when the original APK is unavailable. Clearly mark the original sample as unavailable and do not imply that a fresh analysis can be performed. If a sample is re-imported, compare its SHA-256 digest with the recorded digest. A new analysis should be recorded as a separate run rather than silently overwriting the historical one.

## Consequences

- Historical findings remain useful independently of the original file.
- A fresh analysis requires the sample to be available again.
- Matching hashes indicate matching file bytes, not identical provenance or safety.
- Persistent storage must retain enough sample identity and analysis metadata to explain old results.
