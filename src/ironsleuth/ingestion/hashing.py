"""File fingerprinting helpers."""

import hashlib
from pathlib import Path


DEFAULT_CHUNK_SIZE = 1024 * 1024


def calculate_sha256(path: Path, *, chunk_size: int = DEFAULT_CHUNK_SIZE) -> str:
    """Calculate a file's SHA-256 digest without reading it all into memory."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    digest = hashlib.sha256()
    with path.open("rb") as file_handle:
        for chunk in iter(lambda: file_handle.read(chunk_size), b""):
            digest.update(chunk)

    return digest.hexdigest()
