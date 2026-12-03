# ADR-003: Separate temporary workspaces, persistent history, and exports

- **Status:** Proposed
- **Date:** 2026-12-03

## Context

Users may want temporary intermediate files, retained analysis history, or a portable report they can take elsewhere. These needs have different lifecycles and should not be tied to one storage mechanism.

## Decision

Design for three distinct options:

1. Temporary per-analysis workspaces for extracted files and intermediate artifacts.
2. Optional persistent local analysis history. SQLite is the current candidate for lightweight metadata and findings, to be introduced after basic ingestion works.
3. User-directed report exports, independent of whether persistent history is enabled.

Do not store entire APK binaries or every extracted file in SQLite by default.

## Consequences

- Users can export a report without keeping a database.
- Temporary artifacts can be cleaned independently of saved findings.
- Persistent history requires a later schema, retention, and backup design.
- Workspace retention behavior must be explicit and configurable where appropriate.
