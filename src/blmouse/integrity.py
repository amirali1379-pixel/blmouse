"""Hashing and checksum helpers (read-only).

Only standard, verified algorithms: SHA-256 for artifacts, and byte-sum
checksums used by recorded firmware container records.
"""

from __future__ import annotations

import hashlib
from typing import Iterable


def sha256_file(path: str) -> str:
    """SHA-256 of a file, streamed (never loads whole file into memory)."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    """SHA-256 of a bytes object."""
    return hashlib.sha256(data).hexdigest()


def byte_sum(data: Iterable[int] | bytes, modulus: int = 256) -> int:
    """Plain byte-sum checksum (mod 2^8 by default).

    Some vendor containers use a trailing byte-sum; we compute it only as a
    *reported observation*, not as a verified integrity mechanism, unless a
    fixture proves it.
    """
    if isinstance(data, bytes):
        return sum(data) % modulus
    return sum(data) % modulus


def intel_hex_checksum(data: bytes) -> int:
    """Two's-complement checksum used by Intel HEX records: (-sum) & 0xFF."""
    return (-sum(data)) & 0xFF
