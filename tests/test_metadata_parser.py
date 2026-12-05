import pytest

from ironsleuth.models import AppMetadata
from ironsleuth.parsers.metadata import MetadataParsingError, extract_app_metadata

ANDROID_NAMESPACE = "http://schemas.android.com/apk/res/android"


def test_extract_app_metadata_reads_complete_manifest() -> None:
    manifest = f'''<manifest xmlns:android="{ANDROID_NAMESPACE}"
        package="com.example.app"
        android:versionName="1.2.3"
        android:versionCode="42"
        android:compileSdkVersion="35">
        <uses-sdk android:minSdkVersion="24" android:targetSdkVersion="35" />
    </manifest>'''

    assert extract_app_metadata(manifest) == AppMetadata(
        package_name="com.example.app",
        version_name="1.2.3",
        version_code=42,
        min_sdk="24",
        target_sdk="35",
        compile_sdk="35",
        requested_permissions=[],
    )


def test_extract_app_metadata_handles_missing_optional_attributes() -> None:
    manifest = '<manifest package="com.example.app" />'

    assert extract_app_metadata(manifest) == AppMetadata(package_name="com.example.app")


def test_extract_app_metadata_rejects_missing_package_attribute() -> None:
    with pytest.raises(MetadataParsingError, match="package attribute"):
        extract_app_metadata("<manifest />")


def test_extract_app_metadata_rejects_empty_package_attribute() -> None:
    with pytest.raises(MetadataParsingError, match="package attribute"):
        extract_app_metadata('<manifest package="" />')


def test_extract_app_metadata_handles_missing_uses_sdk() -> None:
    manifest = '<manifest package="com.example.app" />'

    metadata = extract_app_metadata(manifest)

    assert metadata.min_sdk is None
    assert metadata.target_sdk is None


def test_extract_app_metadata_preserves_sdk_codenames() -> None:
    manifest = f'''<manifest xmlns:android="{ANDROID_NAMESPACE}"
        package="com.example.app">
        <uses-sdk android:minSdkVersion="Q" android:targetSdkVersion="VanillaIceCream" />
    </manifest>'''

    metadata = extract_app_metadata(manifest)

    assert metadata.min_sdk == "Q"
    assert metadata.target_sdk == "VanillaIceCream"


def test_extract_app_metadata_uses_none_for_invalid_version_code() -> None:
    manifest = f'''<manifest xmlns:android="{ANDROID_NAMESPACE}"
        package="com.example.app" android:versionCode="not-an-integer" />'''

    metadata = extract_app_metadata(manifest)

    assert metadata.version_code is None


def test_extract_app_metadata_rejects_malformed_xml() -> None:
    with pytest.raises(MetadataParsingError, match="Malformed Android manifest XML"):
        extract_app_metadata('<manifest package="com.example.app">')


def test_extract_app_metadata_rejects_wrong_root_element() -> None:
    with pytest.raises(MetadataParsingError, match="Expected manifest root"):
        extract_app_metadata("<application />")


def test_extract_app_metadata_rejects_duplicate_uses_sdk_elements() -> None:
    manifest = """
        <manifest package="com.example.app">
            <uses-sdk />
            <uses-sdk />
        </manifest>
    """

    with pytest.raises(MetadataParsingError, match="duplicate uses-sdk"):
        extract_app_metadata(manifest)
