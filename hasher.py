"""
Lazarus-Twin: Cryptographic State Fingerprinting Engine
Uses SHA-256 to generate deterministic file and payload digests.
"""

import hashlib
from pathlib import Path
from typing import Union


def hash_bytes(data: Union[bytes, str]) -> str:
    """Compute lowercase SHA-256 hex digest for a string or raw bytes."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def hash_file(filepath: Union[str, Path], chunk_size: int = 65536) -> str:
    """
    Compute SHA-256 hex digest for a file using chunked binary streaming.
    Memory-efficient: avoids loading entire files into RAM.
    """
    path = Path(filepath)
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    hasher = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            hasher.update(chunk)

    return hasher.hexdigest()


def check_file_integrity(
    filepath: Union[str, Path], expected_hash: str
) -> tuple[bool, str]:
    """
    Verify whether a file's current SHA-256 matches an expected baseline hash.
    Returns (is_valid, current_hash).
    """
    current_hash = hash_file(filepath)
    is_valid = current_hash.lower() == expected_hash.strip().lower()
    return is_valid, current_hash


def hash_directory(
    dirpath: Union[str, Path], pattern: str = "*"
) -> dict[str, str]:
    """
    Scan a directory and map filename -> SHA-256 hash for matching files.
    """
    directory = Path(dirpath)
    if not directory.is_dir():
        raise NotADirectoryError(f"Directory not found: {directory}")

    state: dict[str, str] = {}
    for entry in sorted(directory.glob(pattern)):
        if entry.is_file():
            state[entry.name] = hash_file(entry)

    return state


if __name__ == "__main__":
    # Quick manual demo
    test_str = "Lazarus-Twin Mission Control"
    print(f"Sample String Hash : {hash_bytes(test_str)}")
    
    # Hash current script itself
    self_hash = hash_file(__file__)
    print(f"Self File Hash     : {self_hash}")
