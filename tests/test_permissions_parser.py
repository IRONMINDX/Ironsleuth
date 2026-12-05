from xml.etree import ElementTree

import pytest

from ironsleuth.models import PermissionInfo
from ironsleuth.parsers.metadata import MetadataParsingError, extract_app_metadata
from ironsleuth.parsers.permissions import PermissionParsingError, extract_permissions

ANDROID_NAMESPACE = "http://schemas.android.com/apk/res/android"


def parse_manifest(body: str) -> ElementTree.Element:
    return ElementTree.fromstring(
        f'<manifest xmlns:android="{ANDROID_NAMESPACE}" package="com.example.app">'
        f"{body}</manifest>"
    )


def test_extract_permissions_returns_empty_list_when_declarations_are_absent() -> None:
    assert extract_permissions(parse_manifest("")) == []


def test_extract_permissions_reads_one_declaration() -> None:
    root = parse_manifest(
        '<uses-permission android:name="android.permission.INTERNET" />'
    )

    assert extract_permissions(root) == [
        PermissionInfo(
            name="android.permission.INTERNET",
            declaration_type="uses-permission",
        )
    ]


def test_extract_permissions_supports_all_declaration_types_and_attributes() -> None:
    root = parse_manifest(
        '<uses-permission android:name="one" android:maxSdkVersion="28" />'
        '<uses-permission-sdk-23 android:name="two" '
        'android:usesPermissionFlags="neverForLocation" />'
        '<uses-permission-sdk-m android:name="three" '
        'android:maxSdkVersion="33" android:usesPermissionFlags="installer" />'
    )

    assert extract_permissions(root) == [
        PermissionInfo("one", "uses-permission", 28),
        PermissionInfo("two", "uses-permission-sdk-23", None, "neverForLocation"),
        PermissionInfo("three", "uses-permission-sdk-m", 33, "installer"),
    ]


def test_extract_permissions_preserves_order_and_duplicates() -> None:
    root = parse_manifest(
        '<uses-permission android:name="same" />'
        '<permission android:name="custom.permission" />'
        '<uses-permission android:name="same" />'
    )

    assert [item.name for item in extract_permissions(root)] == ["same", "same"]


def test_extract_permissions_handles_missing_optional_attributes() -> None:
    root = parse_manifest('<uses-permission-sdk-23 android:name="example" />')

    assert extract_permissions(root) == [
        PermissionInfo("example", "uses-permission-sdk-23")
    ]


def test_extract_permissions_rejects_missing_permission_name() -> None:
    root = parse_manifest("<uses-permission />")

    with pytest.raises(PermissionParsingError, match="android:name"):
        extract_permissions(root)


def test_extract_permissions_uses_none_for_invalid_max_sdk_version() -> None:
    root = parse_manifest(
        '<uses-permission android:name="example" android:maxSdkVersion="Q" />'
    )

    assert extract_permissions(root)[0].max_sdk_version is None


def test_extract_permissions_uses_none_for_negative_max_sdk_version() -> None:
    root = parse_manifest(
        '<uses-permission android:name="example" android:maxSdkVersion="-1" />'
    )

    assert extract_permissions(root)[0].max_sdk_version is None


def test_extract_app_metadata_wraps_missing_permission_name_error() -> None:
    manifest = f'''<manifest xmlns:android="{ANDROID_NAMESPACE}"
        package="com.example.app"><uses-permission /></manifest>'''

    with pytest.raises(MetadataParsingError, match="android:name"):
        extract_app_metadata(manifest)


def test_extract_app_metadata_includes_requested_permissions() -> None:
    manifest = f'''<manifest xmlns:android="{ANDROID_NAMESPACE}"
        package="com.example.app">
        <uses-permission android:name="android.permission.INTERNET" />
    </manifest>'''

    metadata = extract_app_metadata(manifest)

    assert metadata.requested_permissions == [
        PermissionInfo("android.permission.INTERNET", "uses-permission")
    ]
