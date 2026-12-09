"""Evidence-based, read-only firmware inspection helpers.

The W60 Max XOR transform is recognized only when the decoded bytes match
multiple observed W60 Max signatures (length, header, and vector words).
Unknown binary files are never assumed to use this transform.

Intel HEX parsing follows record-type length/address rules, requires one EOF
record, and rejects records after EOF. No function in this module writes FW.
"""
from __future__ import annotations

import collections
import hashlib
import math
from dataclasses import dataclass, field
from typing import Optional

SN8_XOR_KEY = bytes.fromhex("a8f3737d")
W60MAX_IMAGE_SIZE = 0xEBB0
W60MAX_HEADER = bytes.fromhex("5ab66b7f")
W60MAX_SP = 0x200003E0
W60MAX_RESET = 0x000780F5


@dataclass
class FirmwareInfo:
    path: str
    size: int
    sha256: str
    detected_format: str
    notes: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "path": self.path, "size": self.size, "sha256": self.sha256,
            "detected_format": self.detected_format, "notes": self.notes,
        }


def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = collections.Counter(data)
    n = len(data)
    return -sum((count / n) * math.log2(count / n) for count in counts.values())


def sn8_decode(data: bytes, key: bytes = SN8_XOR_KEY) -> bytes:
    """Apply the repeating-key XOR transform to a copy of the input."""
    if not key:
        raise ValueError("XOR key must not be empty")
    return bytes(byte ^ key[index % len(key)] for index, byte in enumerate(data))


def sn8_encode(data: bytes, key: bytes = SN8_XOR_KEY) -> bytes:
    """XOR is symmetric; this helper exists for codec/fixture tests only."""
    return sn8_decode(data, key)


@dataclass
class VectorTableARM:
    """Initial Cortex-M vector words; W60 Max's table starts at offset 4."""
    words: list[int] = field(default_factory=list)

    @classmethod
    def parse(cls, image: bytes, max_words: int = 16, offset: int = 4) -> "VectorTableARM":
        if offset < 0 or max_words < 0:
            raise ValueError("offset and max_words must be non-negative")
        end = min(len(image), offset + max_words * 4)
        words = [
            int.from_bytes(image[pos:pos + 4], "little")
            for pos in range(offset, end - 3, 4)
        ]
        return cls(words=words)

    @property
    def sp(self) -> Optional[int]:
        return self.words[0] if self.words else None

    @property
    def reset(self) -> Optional[int]:
        return self.words[1] if len(self.words) > 1 else None

    def looks_like_cortex_m(self) -> bool:
        sp, reset = self.sp, self.reset
        return (
            sp is not None and reset is not None
            and 0x20000000 <= sp < 0x20400000
            and bool(reset & 1) and reset < 0x20000000
        )


def is_w60max_xor_container(data: bytes) -> bool:
    """Return true only for the multi-signature W60 Max image observed here.

    This is deliberately not a generic SN8/Sonix format detector. It validates
    the exact file length, decoded four-byte header, and two vector words.
    """
    if len(data) != W60MAX_IMAGE_SIZE:
        return False
    decoded = sn8_decode(data)
    if decoded[:4] != W60MAX_HEADER:
        return False
    vector = VectorTableARM.parse(decoded, max_words=2, offset=4)
    return vector.sp == W60MAX_SP and vector.reset == W60MAX_RESET


def _parse_intel_hex_records(text: str) -> list["IntelHexRecord"]:
    records: list[IntelHexRecord] = []
    eof_seen = False
    nonempty_seen = False

    expected_lengths = {1: 0, 2: 2, 3: 4, 4: 2, 5: 4}
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if eof_seen:
            raise ValueError(f"line {lineno}: record found after EOF")
        nonempty_seen = True
        if not line.startswith(":"):
            raise ValueError(f"line {lineno}: does not start with ':'")
        if len(line) % 2 == 0:
            raise ValueError(f"line {lineno}: hex record has an odd number of digits")
        try:
            raw_record = bytes.fromhex(line[1:])
        except ValueError as exc:
            raise ValueError(f"line {lineno}: non-hex characters") from exc
        if len(raw_record) < 5:
            raise ValueError(f"line {lineno}: record too short")

        length, addr_hi, addr_lo, rectype = raw_record[:4]
        address = (addr_hi << 8) | addr_lo
        if len(raw_record) != length + 5:
            raise ValueError(f"line {lineno}: byte count does not match record size")
        if sum(raw_record) & 0xFF:
            raise ValueError(f"line {lineno}: checksum mismatch")
        if rectype not in range(6):
            raise ValueError(f"line {lineno}: unsupported record type 0x{rectype:02x}")
        if rectype in expected_lengths and length != expected_lengths[rectype]:
            raise ValueError(
                f"line {lineno}: record type {rectype:02X} requires "
                f"{expected_lengths[rectype]} data bytes, got {length}"
            )
        if rectype != 0 and address != 0:
            raise ValueError(f"line {lineno}: address must be zero for record type {rectype:02X}")
        if rectype == 0 and address + length > 0x10000:
            raise ValueError(f"line {lineno}: data record crosses 64-KiB boundary")

        data = raw_record[4:-1]
        checksum = raw_record[-1]
        records.append(IntelHexRecord(length, address, rectype, data, checksum))
        if rectype == 1:
            eof_seen = True

    if not nonempty_seen:
        raise ValueError("Intel HEX input is empty")
    if not eof_seen:
        raise ValueError("Intel HEX EOF record is missing")
    return records


def detect_format(data: bytes) -> tuple[str, list[str]]:
    """Classify only formats supported by positive structural evidence."""
    notes: list[str] = []
    if data.startswith(b":"):
        try:
            _parse_intel_hex_records(data.decode("ascii"))
        except (UnicodeDecodeError, ValueError) as exc:
            notes.append(f"starts with ':' but is not valid Intel HEX: {exc}")
        else:
            notes.append("valid Intel HEX records, checksums, and EOF")
            return "intel-hex", notes

    if is_w60max_xor_container(data):
        decoded = sn8_decode(data)
        notes.extend([
            "60336-byte image matches observed W60 Max XOR-decoded header",
            f"decoded vector SP={W60MAX_SP:#x}, Reset={W60MAX_RESET:#x}",
            f"raw entropy {entropy(data):.3f}; decoded entropy {entropy(decoded):.3f} bits/byte",
        ])
        return "w60max-xor-container", notes

    if data:
        sample = data[:64]
        if all(0x20 <= byte < 0x7F or byte in (9, 10, 13) for byte in sample):
            notes.append("printable leading bytes; format not identified")
            return "text-unknown", notes
        notes.append(f"unclassified binary; entropy {entropy(data):.3f} bits/byte")
        return "binary-unknown", notes
    return "empty", ["empty file"]


@dataclass
class IntelHexRecord:
    length: int
    address: int
    rectype: int
    data: bytes
    checksum: int


def parse_intel_hex(text: str) -> list[IntelHexRecord]:
    """Parse strict Intel HEX records, including required terminal EOF."""
    return _parse_intel_hex_records(text)


def intel_hex_linear_data(records: list[IntelHexRecord]) -> bytes:
    """Return contiguous data bytes in address order, honoring type 02/04 bases.

    Start-address records (03/05) are metadata and do not contribute bytes.
    Any overlap or address gap is rejected rather than silently concatenated.
    """
    base = 0
    memory: dict[int, int] = {}
    eof_seen = False
    for index, rec in enumerate(records):
        if eof_seen:
            raise ValueError("record found after EOF")
        if rec.rectype == 0:
            start = base + rec.address
            for offset, byte in enumerate(rec.data):
                absolute = start + offset
                if absolute in memory:
                    raise ValueError(f"overlapping data at 0x{absolute:x}")
                memory[absolute] = byte
        elif rec.rectype == 1:
            if rec.length != 0 or rec.address != 0:
                raise ValueError("malformed EOF record")
            eof_seen = True
            if index != len(records) - 1:
                raise ValueError("record found after EOF")
        elif rec.rectype == 2:
            if rec.length != 2 or rec.address != 0:
                raise ValueError("malformed extended segment address record")
            base = int.from_bytes(rec.data, "big") << 4
        elif rec.rectype == 4:
            if rec.length != 2 or rec.address != 0:
                raise ValueError("malformed extended linear address record")
            base = int.from_bytes(rec.data, "big") << 16
        elif rec.rectype in (3, 5):
            if rec.length != 4 or rec.address != 0:
                raise ValueError(f"malformed start-address record type {rec.rectype:02X}")
        else:
            raise ValueError(f"unsupported Intel HEX record type {rec.rectype}")

    if not eof_seen:
        raise ValueError("Intel HEX EOF record is missing")
    if not memory:
        return b""
    addresses = sorted(memory)
    expected = list(range(addresses[0], addresses[-1] + 1))
    if addresses != expected:
        first_gap = next(
            address for address in range(addresses[0], addresses[-1] + 1)
            if address not in memory
        )
        raise ValueError(f"gap in Intel HEX data at 0x{first_gap:x}")
    return bytes(memory[address] for address in addresses)


@dataclass
class Sn8ContainerAnalysis:
    path: str
    raw_sha256: str
    decoded_sha256: str
    raw_entropy: float
    decoded_entropy: float
    vector: VectorTableARM
    bytes_at_0xEB8C: Optional[str]
    reset_within_image: bool
    notes: list[str] = field(default_factory=list)


def _image_metadata(
    decoded: bytes, vector: VectorTableARM
) -> tuple[Optional[str], bool]:
    """Return optional marker bytes and reset-range status for an image.

    Incomplete images/vector tables retain explicit unavailable values instead
    of manufacturing a reset address or marker field.
    """
    bytes_at_0xEB8C = None
    if len(decoded) >= 0xEB90:
        bytes_at_0xEB8C = decoded[0xEB8C:0xEB90].hex(" ").upper()
    reset_address = None if vector.reset is None else (vector.reset & ~1)
    reset_within_image = reset_address is not None and reset_address < len(decoded)
    return bytes_at_0xEB8C, reset_within_image


def analyze_sn8_container(path: str, data: bytes) -> Sn8ContainerAnalysis:
    """Analyze a candidate only after the W60 Max signatures validate."""
    if not is_w60max_xor_container(data):
        raise ValueError("input does not match the observed W60 Max XOR-container signatures")
    decoded = sn8_decode(data)
    vector = VectorTableARM.parse(decoded)
    bytes_at_0xEB8C, reset_within_image = _image_metadata(decoded, vector)
    return Sn8ContainerAnalysis(
        path=path,
        raw_sha256=hashlib.sha256(data).hexdigest(),
        decoded_sha256=hashlib.sha256(decoded).hexdigest(),
        raw_entropy=entropy(data),
        decoded_entropy=entropy(decoded),
        vector=vector,
        bytes_at_0xEB8C=bytes_at_0xEB8C,
        reset_within_image=reset_within_image,
        notes=[
            "decoded with repeating XOR key A8 F3 73 7D",
            "W60 Max header and vector signatures validated before analysis",
        ],
    )
