"""Extract basic application metadata from decoded manifest XML."""

from xml.etree import ElementTree

from ironsleuth.models import AppMetadata
from ironsleuth.parsers.permissions import PermissionParsingError, extract_permissions

ANDROID_NAMESPACE = "http://schemas.android.com/apk/res/android"
ANDROID_ATTRIBUTE = f"{{{ANDROID_NAMESPACE}}}"


class MetadataParsingError(ValueError):
    """Raised when manifest XML cannot be converted to application metadata."""


def extract_app_metadata(manifest_xml: str) -> AppMetadata:
    """Extract basic application metadata from decoded manifest XML."""
    try:
        root = ElementTree.fromstring(manifest_xml)
    except ElementTree.ParseError as exc:
        raise MetadataParsingError(f"Malformed Android manifest XML: {exc}") from exc

    if root.tag != "manifest":
        raise MetadataParsingError(
            f"Expected manifest root element, found {root.tag!r}"
        )

    package_name = root.attrib.get("package")
    if package_name is None or not package_name.strip():
        raise MetadataParsingError("Manifest package attribute is required and cannot be empty")

    version_code = _parse_version_code(root.attrib.get(_android_attribute("versionCode")))
    uses_sdk_elements = root.findall("uses-sdk")
    if len(uses_sdk_elements) > 1:
        raise MetadataParsingError("Manifest contains duplicate uses-sdk elements")
    uses_sdk = uses_sdk_elements[0] if uses_sdk_elements else None
    try:
        requested_permissions = extract_permissions(root)
    except PermissionParsingError as exc:
        raise MetadataParsingError(str(exc)) from exc

    return AppMetadata(
        package_name=package_name,
        version_name=root.attrib.get(_android_attribute("versionName")),
        version_code=version_code,
        min_sdk=_sdk_attribute(uses_sdk, "minSdkVersion"),
        target_sdk=_sdk_attribute(uses_sdk, "targetSdkVersion"),
        compile_sdk=root.attrib.get(_android_attribute("compileSdkVersion")),
        requested_permissions=requested_permissions,
    )


def _android_attribute(name: str) -> str:
    return f"{ANDROID_ATTRIBUTE}{name}"


def _parse_version_code(value: str | None) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except ValueError:
        return None


def _sdk_attribute(element: ElementTree.Element | None, name: str) -> str | None:
    if element is None:
        return None
    return element.attrib.get(_android_attribute(name))
