"""Extract requested permission declarations from a parsed manifest."""

from xml.etree import ElementTree

from ironsleuth.models import PermissionInfo

ANDROID_NAMESPACE = "http://schemas.android.com/apk/res/android"
ANDROID_ATTRIBUTE = f"{{{ANDROID_NAMESPACE}}}"
PERMISSION_ELEMENTS = (
    "uses-permission",
    "uses-permission-sdk-23",
    "uses-permission-sdk-m",
)


class PermissionParsingError(ValueError):
    """Raised when a requested permission declaration is invalid."""


def extract_permissions(root: ElementTree.Element) -> list[PermissionInfo]:
    """Extract supported direct-child permission declarations in source order.

    Invalid ``maxSdkVersion`` values are represented as ``None`` because the
    declaration remains useful evidence even when that optional value is not
    an integer. Missing ``android:name`` is rejected to avoid misleading
    permission records.
    """
    permissions: list[PermissionInfo] = []
    for element in root:
        if element.tag not in PERMISSION_ELEMENTS:
            continue

        name = element.attrib.get(_android_attribute("name"))
        if name is None or not name.strip():
            raise PermissionParsingError(
                f"{element.tag} declaration requires a non-empty android:name"
            )

        permissions.append(
            PermissionInfo(
                name=name,
                declaration_type=element.tag,
                max_sdk_version=_parse_max_sdk_version(
                    element.attrib.get(_android_attribute("maxSdkVersion"))
                ),
                uses_permission_flags=element.attrib.get(
                    _android_attribute("usesPermissionFlags")
                ),
            )
        )
    return permissions


def _android_attribute(name: str) -> str:
    return f"{ANDROID_ATTRIBUTE}{name}"


def _parse_max_sdk_version(value: str | None) -> int | None:
    if value is None:
        return None

    try:
        parsed = int(value)
    except ValueError:
        return None

    return parsed if parsed >= 0 else None