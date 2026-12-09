"""Firmware format detection and decoding (read-only).

Formats understood so far, with evidence per file:

- ``sn8encode5``-style XOR container (W60 Max ``.hexEncode`` files):
  XOR with repeating 4-byte key ``A8 F3 73 7D`` starting at file offset 0.
  Evidence: filler bytes decode to 0x00 runs; decoded image begins with a
  Cortex-M vector table (SP=0x200003E0, Reset=0x000780F5 thumb, HardFault
  0xED); entropy drops 6.90 -> 6.33; version digits appear as ASCII
  ('2'->'3', '0'->'1') near end of image.
- Intel HEX (text) — parsed record by record.

Nothing here writes firmware; decoding produces new bytes in memory only.
"""

from __future__ import annotations

import hashlib
import math
import collections
from dataclasses import dataclass, field
from typing import Optional

# Key derived from the W60 Max container's own filler pattern:
# the container repeats A8 F3 73 7D wherever the plaintext is 0x00.
SN8_XOR_KEY = bytes.fromhex("a8f3737d")


@dataclass
class FirmwareInfo:
    path: str
    size: int
    sha256: str
    detected_format: str
    notes: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "path": self.path,
            "size": self.size,
            "sha256": self.sha256,
            "detected_format": self.detected_format,
            "notes": self.notes,
        }


def entropy(data: bytes) -> float:
    """Shannon entropy in bits/byte of a bytes object."""
    if not data:
        return 0.0
    counts = collections.Counter(data)
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def detect_format(data: bytes) -> tuple[str, list[str]]:
    """Classify firmware bytes with the evidence we can actually see.

    Returns (format, notes). Never guesses beyond observed signatures.
    """
    notes: list[str] = []
    head = data[:64]
    if data.startswith(b":") and all(b in b"0123456789abcdefABCDEF:\r\n" for b in data[:512]):
        notes.append("leading ':' and hex/CR/LF-only first 512 bytes")
        return "intel-hex", notes
    printable = sum(1 for b in head if 0x20 <= b < 0x7F)
    if printable == len(head):
        notes.append("first 64 bytes fully printable ASCII")
        return "text-unknown", notes
    # binary containers: report entropy and periodicity observation only
    ent = entropy(data)
    notes.append(f"entropy {ent:.3f} bits/byte")
    # periodic filler detection: dominant byte pattern with period 4
    freq = collections.Counter(data)
    if freq:
        top = freq.most_common(4)
        notes.append("top bytes: " + ", ".join(f"{b:#04x}:{c}" for b, c in top))
    return "binary-container", notes


def sn8_decode(data: bytes, key: bytes = SN8_XOR_KEY) -> bytes:
    """Decode an sn8encode5-style XOR container (never modifies input)."""
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def sn8_encode(data: bytes, key: bytes = SN8_XOR_KEY) -> bytes:
    """Re-encode plaintext into the XOR container (for round-trip tests)."""
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


@dataclass
class VectorTableARM:
    """Initial Cortex-M vector-table words of a decoded image.

    In the W60 Max container layout the image starts with a 4-byte header
    magic; the vector table itself begins at offset 4.
    """

    words: list[int] = field(default_factory=list)

    @classmethod
    def parse(cls, image: bytes, max_words: int = 16, offset: int = 4) -> "VectorTableARM":
        words: list[int] = []
        for i in range(offset, min(len(image), offset + max_words * 4), 4):
            words.append(int.from_bytes(image[i : i + 4], "little"))
        return cls(words=words)

    @property
    def sp(self) -> Optional[int]:
        return self.words[0] if self.words else None

    @property
    def reset(self) -> Optional[int]:
        return self.words[1] if len(self.words) > 1 else None

    def looks_like_cortex_m(self) -> bool:
        """Heuristic: SP in SRAM (0x2000_0000 range) and odd Reset (Thumb)."""
        sp, rst = self.sp, self.reset
        if sp is None or rst is None:
            return False
        return 0x20000000 <= sp < 0x20400000 and (rst & 1) == 1 and rst < 0x20000000


@dataclass
class IntelHexRecord:
    length: int
    address: int
    rectype: int
    data: bytes
    checksum: int


def parse_intel_hex(text: str) -> list[IntelHexRecord]:
    """Parse Intel HEX text into records, validating record checksums.

    Raises ValueError on malformed records or checksum mismatch.
    """
    records: list[IntelHexRecord] = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if not line.startswith(":"):
            raise ValueError(f"line {lineno}: does not start with ':'")
        try:
            rec_bytes = bytes.fromhex(line[1:])
        except ValueError:
            raise ValueError(f"line {lineno}: non-hex characters")
        if len(rec_bytes) < 5:
            raise ValueError(f"line {lineno}: record too short")
        length, addr_hi, addr_lo, rectype = rec_bytes[0:4]
        addr = (addr_hi << 8) | addr_lo
        data = rec_bytes[4 : 4 + length]
        checksum = rec_bytes[-1]
        if len(rec_bytes) != 5 + length:
            raise ValueError(f"line {lineno}: length field does not match record size")
        if (-sum(rec_bytes[:-1])) & 0xFF != checksum:
            raise ValueError(f"line {lineno}: checksum mismatch")
        records.append(IntelHexRecord(length, addr, rectype, data, checksum))
    return records


def intel_hex_linear_data(records: list[IntelHexRecord]) -> bytes:
    """Concatenate data records honoring 02/04 extended-address records.

    Gaps between records are not filled; result is only meaningful when
    the records are contiguous (use with care).
    """
    base = 0
    out = bytearray()
    expect_next = None
    for rec in records:
        if rec.rectype == 0:
            addr = base + rec.address
            if expect_next is not None and addr != expect_next:
                raise ValueError(f"gap or overlap at 0x{addr:x} (expected 0x{expect_next:x})")
            out += rec.data
            expect_next = addr + len(rec.data)
        elif rec.rectype == 1:
            break
        elif rec.rectype == 2:
            seg = int.from_bytes(rec.data, "big") << 4
            base = seg
            expect_next = None
        elif rec.rectype == 4:
            base = int.from_bytes(rec.data, "big") << 16
            expect_next = None
        elif rec.rectype in (0, 3, 5):
            pass
    return bytes(out)


@dataclass
class Sn8ContainerAnalysis:
    """Observations about one decoded W60 Max container."""

    path: str
    raw_sha256: str
    decoded_sha256: str
    raw_entropy: float
    decoded_entropy: float
    vector: VectorTableARM
    version_hint: Optional[str]
    notes: list[str] = field(default_factory=list)


def analyze_sn8_container(path: str, data: bytes) -> Sn8ContainerAnalysis:
    """Decode and summarize one ``.hexEncode`` container."""
    decoded = sn8_decode(data)
    vec = VectorTableARM.parse(decoded)
    # version digits seen near end of decoded W60 Max images (offset 0xEB8C)
    version_hint = None
    if len(decoded) >= 0xEB90:
        b = decoded[0xEB8C : 0xEB90]
        if b and all(0x30 <= c <= 0x39 for c in b):
            version_hint = b.decode()
    notes = ["decoded with XOR key A8 F3 73 7D (period 4)"]
    if vec.looks_like_cortex_m():
        notes.append(
            f"Cortex-M vector table: SP={vec.sp:#x}, Reset={vec.reset:#x} (Thumb)"
        )
    return Sn8ContainerAnalysis(
        path=path,
        raw_sha256=hashlib.sha256(data).hexdigest(),
        decoded_sha256=hashlib.sha256(decoded).hexdigest(),
        raw_entropy=entropy(data),
        decoded_entropy=entropy(decoded),
        vector=vec,
        version_hint=version_hint,
        notes=notes,
    )
