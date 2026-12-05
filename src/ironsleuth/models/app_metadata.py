"""Application metadata extracted from an Android manifest."""

from dataclasses import dataclass, field

from ironsleuth.models.permission_info import PermissionInfo


@dataclass(frozen=True, slots=True)
class AppMetadata:
    """Basic identity and SDK metadata declared by an Android application."""

    package_name: str
    version_name: str | None = None
    version_code: int | None = None
    min_sdk: str | None = None
    target_sdk: str | None = None
    compile_sdk: str | None = None
    requested_permissions: list[PermissionInfo] = field(default_factory=list)
