"""Permission declarations extracted from an Android manifest."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PermissionInfo:
    """One requested permission declaration and its manifest attributes."""

    name: str
    declaration_type: str
    max_sdk_version: int | None = None
    uses_permission_flags: str | None = None
