import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock

import pytest

from ironsleuth.parsers.manifest import (
    ManifestParsingError,
    _load_apk,
    decode_android_manifest,
)


def test_load_apk_enables_manifest_analysis(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    apk_path = tmp_path / "sample.apk"
    apk_instance = Mock()
    apk_constructor = Mock(return_value=apk_instance)
    androguard_module = ModuleType("androguard")
    androguard_module.__path__ = []
    core_module = ModuleType("androguard.core")
    core_module.__path__ = []
    apk_module = ModuleType("androguard.core.apk")
    apk_module.APK = apk_constructor
    monkeypatch.setitem(sys.modules, "androguard", androguard_module)
    monkeypatch.setitem(sys.modules, "androguard.core", core_module)
    monkeypatch.setitem(sys.modules, "androguard.core.apk", apk_module)

    loaded_apk = _load_apk(apk_path)

    assert loaded_apk is apk_instance
    apk_constructor.assert_called_once_with(str(apk_path), skip_analysis=False)


def test_decode_android_manifest_returns_plain_decoded_xml(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    apk_path = tmp_path / "sample.apk"
    expected_xml = '<manifest package="example.app"/>\n'
    manifest_printer = Mock()
    manifest_printer.is_valid.return_value = True
    manifest_printer.get_xml.return_value = expected_xml.encode("utf-8")
    androguard_apk = Mock()
    androguard_apk.get_android_manifest_axml.return_value = manifest_printer
    apk_loader = Mock(return_value=androguard_apk)
    monkeypatch.setattr("ironsleuth.parsers.manifest._load_apk", apk_loader)

    decoded_xml = decode_android_manifest(apk_path)

    assert decoded_xml == expected_xml
    assert isinstance(decoded_xml, str)
    apk_loader.assert_called_once_with(apk_path)


def test_decode_android_manifest_wraps_and_preserves_parser_failure(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    apk_path = tmp_path / "broken.apk"
    parser_error = ValueError("invalid ZIP directory")
    apk_loader = Mock(side_effect=parser_error)
    monkeypatch.setattr("ironsleuth.parsers.manifest._load_apk", apk_loader)

    with pytest.raises(ManifestParsingError, match="invalid ZIP directory") as error:
        decode_android_manifest(apk_path)

    assert error.value.__cause__ is parser_error


def test_decode_android_manifest_rejects_missing_manifest(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    androguard_apk = Mock()
    androguard_apk.get_android_manifest_axml.return_value = None
    monkeypatch.setattr(
        "ironsleuth.parsers.manifest._load_apk", Mock(return_value=androguard_apk)
    )

    with pytest.raises(ManifestParsingError, match="does not contain"):
        decode_android_manifest(tmp_path / "no-manifest.apk")


def test_decode_android_manifest_rejects_invalid_manifest(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    manifest_printer = Mock()
    manifest_printer.is_valid.return_value = False
    androguard_apk = Mock()
    androguard_apk.get_android_manifest_axml.return_value = manifest_printer
    monkeypatch.setattr(
        "ironsleuth.parsers.manifest._load_apk", Mock(return_value=androguard_apk)
    )

    with pytest.raises(ManifestParsingError, match="could not decode"):
        decode_android_manifest(tmp_path / "invalid-manifest.apk")
