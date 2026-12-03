"""Bounded, read-only inspection of an APK's ZIP archive structure."""

from dataclasses import asdict, dataclass
from pathlib import Path
from zipfile import BadZipFile, ZipFile


@dataclass(frozen=True, slots=True)
class ArchiveLimits:
    """Resource limits applied to archive metadata."""

    max_entries: int = 10_000
    max_entry_uncompressed_size: int = 128 * 1024 * 1024
    max_total_uncompressed_size: int = 512 * 1024 * 1024


@dataclass(frozen=True, slots=True)
class ArchiveEntry:
    """Metadata for one archive member; member contents are not extracted."""

    name: str
    compressed_size: int
    uncompressed_size: int
    compression_method: int
    is_directory: bool


@dataclass(frozen=True, slots=True)
class ArchiveInspection:
    """Summary of the inspected APK archive."""

    entry_count: int
    compressed_size: int
    uncompressed_size: int
    has_android_manifest: bool
    entries: tuple[ArchiveEntry, ...]

    def to_dict(self) -> dict[str, object]:
        """Convert the result into JSON-serializable built-in types."""
        return {
            "entry_count": self.entry_count,
            "compressed_size": self.compressed_size,
            "uncompressed_size": self.uncompressed_size,
            "has_android_manifest": self.has_android_manifest,
            "entries": [asdict(entry) for entry in self.entries],
        }


class ArchiveInspectionError(ValueError):
    """Raised when an input is not a supported or acceptable APK archive."""


def inspect_archive(
    path: Path,
    *,
    limits: ArchiveLimits | None = None,
) -> ArchiveInspection:
    """Inspect ZIP metadata without extracting or decompressing archive members."""
    active_limits = limits or ArchiveLimits()

    try:
        with ZipFile(path, mode="r") as archive:
            infos = archive.infolist()
    except (BadZipFile, OSError, EOFError) as exc:
        raise ArchiveInspectionError("Input is not a readable ZIP archive") from exc

    if len(infos) > active_limits.max_entries:
        raise ArchiveInspectionError(
            f"Archive contains too many entries (limit: {active_limits.max_entries})"
        )

    total_uncompressed_size = 0
    total_compressed_size = 0
    entries: list[ArchiveEntry] = []
    has_android_manifest = False

    for info in infos:
        if info.file_size > active_limits.max_entry_uncompressed_size:
            raise ArchiveInspectionError(
                f"Archive entry exceeds the uncompressed size limit: {info.filename}"
            )

        total_uncompressed_size += info.file_size
        total_compressed_size += info.compress_size

        if total_uncompressed_size > active_limits.max_total_uncompressed_size:
            raise ArchiveInspectionError(
                "Archive exceeds the total uncompressed size limit"
            )

        if info.filename == "AndroidManifest.xml":
            has_android_manifest = True

        entries.append(
            ArchiveEntry(
                name=info.filename,
                compressed_size=info.compress_size,
                uncompressed_size=info.file_size,
                compression_method=info.compress_type,
                is_directory=info.is_dir(),
            )
        )

    if not has_android_manifest:
        raise ArchiveInspectionError(
            "ZIP archive does not contain a root AndroidManifest.xml entry"
        )

    return ArchiveInspection(
        entry_count=len(entries),
        compressed_size=total_compressed_size,
        uncompressed_size=total_uncompressed_size,
        has_android_manifest=has_android_manifest,
        entries=tuple(entries),
    )
