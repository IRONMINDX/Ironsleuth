import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from ironsleuth.cli.main import main
from ironsleuth.ingestion.archive import (
    ArchiveInspectionError,
    ArchiveLimits,
    inspect_archive,
)
from ironsleuth.ingestion.hashing import calculate_sha256
from ironsleuth.ingestion.service import inspect_apk
from ironsleuth.ingestion.validator import InputValidationError, validate_input_file


def create_apk(path: Path, *, extra_entries: int = 0) -> Path:
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("AndroidManifest.xml", b"manifest-placeholder")
        archive.writestr("classes.dex", b"dex-placeholder")
        for index in range(extra_entries):
            archive.writestr(f"assets/file-{index}.bin", b"data")
    return path


def test_validate_input_file_returns_resolved_path(tmp_path: Path) -> None:
    sample = tmp_path / "sample.apk"
    sample.write_bytes(b"sample")

    assert validate_input_file(sample) == sample.resolve()


def test_validate_input_file_rejects_missing_file(tmp_path: Path) -> None:
    with pytest.raises(InputValidationError, match="does not exist"):
        validate_input_file(tmp_path / "missing.apk")


def test_validate_input_file_rejects_directory(tmp_path: Path) -> None:
    with pytest.raises(InputValidationError, match="regular file"):
        validate_input_file(tmp_path)


def test_validate_input_file_rejects_empty_file(tmp_path: Path) -> None:
    sample = tmp_path / "empty.apk"
    sample.touch()

    with pytest.raises(InputValidationError, match="empty"):
        validate_input_file(sample)


def test_validate_input_file_enforces_size_limit(tmp_path: Path) -> None:
    sample = tmp_path / "large.apk"
    sample.write_bytes(b"12345")

    with pytest.raises(InputValidationError, match="size limit"):
        validate_input_file(sample, max_size=4)


def test_calculate_sha256_matches_known_digest(tmp_path: Path) -> None:
    sample = tmp_path / "sample.bin"
    sample.write_bytes(b"IronSleuth")

    assert calculate_sha256(sample) == hashlib.sha256(b"IronSleuth").hexdigest()


def test_calculate_sha256_rejects_non_positive_chunk_size(tmp_path: Path) -> None:
    sample = tmp_path / "sample.bin"
    sample.write_bytes(b"data")

    with pytest.raises(ValueError, match="chunk_size"):
        calculate_sha256(sample, chunk_size=0)


def test_inspect_archive_reads_metadata_without_extracting(tmp_path: Path) -> None:
    sample = create_apk(tmp_path / "sample.apk")

    result = inspect_archive(sample)

    assert result.entry_count == 2
    assert result.has_android_manifest is True
    assert {entry.name for entry in result.entries} == {
        "AndroidManifest.xml",
        "classes.dex",
    }
    assert not (tmp_path / "AndroidManifest.xml").exists()


def test_inspect_archive_rejects_non_zip_file(tmp_path: Path) -> None:
    sample = tmp_path / "not-an-apk.apk"
    sample.write_text("not a zip archive", encoding="utf-8")

    with pytest.raises(ArchiveInspectionError, match="ZIP archive"):
        inspect_archive(sample)


def test_inspect_archive_requires_android_manifest(tmp_path: Path) -> None:
    sample = tmp_path / "missing-manifest.apk"
    with ZipFile(sample, "w") as archive:
        archive.writestr("classes.dex", b"dex-placeholder")

    with pytest.raises(ArchiveInspectionError, match="AndroidManifest.xml"):
        inspect_archive(sample)


def test_inspect_archive_enforces_entry_count_limit(tmp_path: Path) -> None:
    sample = create_apk(tmp_path / "many-entries.apk", extra_entries=2)

    with pytest.raises(ArchiveInspectionError, match="too many entries"):
        inspect_archive(sample, limits=ArchiveLimits(max_entries=2))


def test_inspect_archive_enforces_total_uncompressed_size(tmp_path: Path) -> None:
    sample = create_apk(tmp_path / "large-content.apk")

    with pytest.raises(ArchiveInspectionError, match="total uncompressed"):
        inspect_archive(
            sample,
            limits=ArchiveLimits(max_total_uncompressed_size=10),
        )


def test_inspect_apk_returns_identity_and_preserves_original(tmp_path: Path) -> None:
    sample = create_apk(tmp_path / "sample.apk")
    original_bytes = sample.read_bytes()

    result = inspect_apk(sample)

    assert result.file_name == "sample.apk"
    assert result.file_size == len(original_bytes)
    assert result.sha256 == hashlib.sha256(original_bytes).hexdigest()
    assert result.archive.has_android_manifest is True
    assert sample.read_bytes() == original_bytes


def test_info_command_prints_json(capsys, tmp_path: Path) -> None:
    sample = create_apk(tmp_path / "sample.apk")

    exit_code = main(["info", str(sample)])

    captured = capsys.readouterr()
    result = json.loads(captured.out)
    assert exit_code == 0
    assert result["file_name"] == "sample.apk"
    assert result["archive"]["has_android_manifest"] is True
    assert captured.err == ""


def test_info_command_reports_invalid_input(capsys, tmp_path: Path) -> None:
    exit_code = main(["info", str(tmp_path / "missing.apk")])

    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.out == ""
    assert "error:" in captured.err
