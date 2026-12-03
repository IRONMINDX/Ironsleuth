"""High-level APK ingestion workflow."""

from dataclasses import dataclass
from pathlib import Path

from ironsleuth.ingestion.archive import (
    ArchiveInspection,
    ArchiveLimits,
    inspect_archive,
)
from ironsleuth.ingestion.hashing import calculate_sha256
from ironsleuth.ingestion.validator import validate_input_file


@dataclass(frozen=True, slots=True)
class ApkInspection:
    """Basic identity and archive information for an APK sample."""

    file_name: str
    file_size: int
    sha256: str
    archive: ArchiveInspection

    def to_dict(self) -> dict[str, object]:
        """Convert the inspection result into JSON-serializable data."""
        return {
            "file_name": self.file_name,
            "file_size": self.file_size,
            "sha256": self.sha256,
            "archive": self.archive.to_dict(),
        }


def inspect_apk(
    path: Path,
    *,
    max_input_size: int | None = None,
    archive_limits: ArchiveLimits | None = None,
) -> ApkInspection:
    """Validate, fingerprint, and inspect an APK without modifying it."""
    if max_input_size is None:
        validated_path = validate_input_file(path)
    else:
        validated_path = validate_input_file(path, max_size=max_input_size)

    file_size = validated_path.stat().st_size
    sha256 = calculate_sha256(validated_path)
    archive = inspect_archive(validated_path, limits=archive_limits)

    return ApkInspection(
        file_name=validated_path.name,
        file_size=file_size,
        sha256=sha256,
        archive=archive,
    )
