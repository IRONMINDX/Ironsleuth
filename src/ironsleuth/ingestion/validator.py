"""Input validation for APK files."""

from pathlib import Path


DEFAULT_MAX_INPUT_SIZE = 256 * 1024 * 1024


class InputValidationError(ValueError):
    """Raised when an input file cannot be accepted for ingestion."""


def validate_input_file(
    path: Path,
    *,
    max_size: int = DEFAULT_MAX_INPUT_SIZE,
) -> Path:
    """Return a resolved input path after basic filesystem checks.

    The extension is deliberately not used as proof that a file is an APK.
    Archive structure is checked separately by the archive inspector.
    """
    try:
        resolved_path = path.expanduser().resolve(strict=True)
    except FileNotFoundError as exc:
        raise InputValidationError(f"Input file does not exist: {path}") from exc
    except OSError as exc:
        raise InputValidationError(f"Cannot access input path: {path}") from exc

    if not resolved_path.is_file():
        raise InputValidationError(f"Input path is not a regular file: {path}")

    try:
        file_size = resolved_path.stat().st_size
    except OSError as exc:
        raise InputValidationError(f"Cannot read input file metadata: {path}") from exc

    if file_size == 0:
        raise InputValidationError("Input file is empty")

    if file_size > max_size:
        limit_mib = max_size / (1024 * 1024)
        raise InputValidationError(
            f"Input file exceeds the size limit of {limit_mib:.0f} MiB"
        )

    return resolved_path
