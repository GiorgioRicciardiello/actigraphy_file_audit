from pathlib import Path
import hashlib
from typing import Dict


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    """
    Compute SHA-256 checksum for a file (streamed, memory-safe).
    """
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()


def compute_checksums(file: str, folders: Dict[str, Path]) -> Dict[str, str | None]:
    """
    Compute checksum of a given filename across multiple folders.

    Returns
    -------
    dict: folder -> checksum or None if file not present
    """
    out = {}
    for name, folder in folders.items():
        p = folder / file
        if p.exists():
            out[name] = sha256_file(p)
        else:
            out[name] = None
    return out
