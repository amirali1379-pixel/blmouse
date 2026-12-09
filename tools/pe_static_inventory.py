#!/usr/bin/env python3
"""Read-only PE metadata, import, and string inventory for vendor binaries.

This tool never loads or executes the inspected binary. It reads bytes and
prints a JSON report suitable for static reverse-engineering notes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
from pathlib import Path


class PEFormatError(ValueError):
    """Raised when an input is not a structurally readable PE file."""


def _unpack(data: bytes, fmt: str, offset: int):
    size = struct.calcsize(fmt)
    if offset < 0 or offset + size > len(data):
        raise PEFormatError(f"truncated PE field at file offset 0x{offset:x}")
    return struct.unpack_from(fmt, data, offset)


def _u16(data: bytes, offset: int) -> int:
    return _unpack(data, "<H", offset)[0]


def _u32(data: bytes, offset: int) -> int:
    return _unpack(data, "<I", offset)[0]


def _u64(data: bytes, offset: int) -> int:
    return _unpack(data, "<Q", offset)[0]


def _cstring(data: bytes, offset: int, limit: int = 4096) -> str:
    if offset < 0 or offset >= len(data):
        raise PEFormatError(f"string offset outside file: 0x{offset:x}")
    end = data.find(b"\0", offset, min(len(data), offset + limit))
    if end < 0:
        raise PEFormatError(f"unterminated string at file offset 0x{offset:x}")
    return data[offset:end].decode("ascii", errors="replace")


def parse_pe(data: bytes, *, include_strings: bool = True) -> dict:
    """Parse PE headers/imports and optionally collect selected printable strings."""
    if len(data) < 0x40 or data[:2] != b"MZ":
        raise PEFormatError("missing DOS MZ signature")
    pe_offset = _u32(data, 0x3C)
    if pe_offset + 4 > len(data) or data[pe_offset:pe_offset + 4] != b"PE\0\0":
        raise PEFormatError("missing PE signature")

    coff = pe_offset + 4
    machine = _u16(data, coff)
    section_count = _u16(data, coff + 2)
    timestamp = _u32(data, coff + 4)
    optional_size = _u16(data, coff + 16)
    optional = coff + 20
    magic = _u16(data, optional)
    if magic == 0x10B:
        is_64 = False
        image_base = _u32(data, optional + 28)
        directory_offset = optional + 96
        thunk_size = 4
    elif magic == 0x20B:
        is_64 = True
        image_base = _u64(data, optional + 24)
        directory_offset = optional + 112
        thunk_size = 8
    else:
        raise PEFormatError(f"unsupported optional-header magic 0x{magic:04x}")

    entry_rva = _u32(data, optional + 16)
    size_of_image = _u32(data, optional + 56)
    size_of_headers = _u32(data, optional + 60)
    section_table = optional + optional_size
    sections = []
    for index in range(section_count):
        offset = section_table + index * 40
        if offset + 40 > len(data):
            raise PEFormatError("truncated section table")
        raw_name = data[offset:offset + 8].split(b"\0", 1)[0]
        sections.append({
            "name": raw_name.decode("ascii", errors="replace"),
            "virtual_size": _u32(data, offset + 8),
            "virtual_address": _u32(data, offset + 12),
            "raw_size": _u32(data, offset + 16),
            "raw_offset": _u32(data, offset + 20),
        })

    def rva_to_offset(rva: int) -> int:
        if rva < size_of_headers and rva < len(data):
            return rva
        for section in sections:
            start = section["virtual_address"]
            span = max(section["virtual_size"], section["raw_size"])
            if start <= rva < start + span:
                offset = section["raw_offset"] + rva - start
                if offset >= len(data):
                    break
                return offset
        raise PEFormatError(f"RVA 0x{rva:x} is not backed by file data")

    imports: list[dict] = []
    import_rva = _u32(data, directory_offset + 8)
    if import_rva:
        descriptor = rva_to_offset(import_rva)
        for _ in range(4096):
            if descriptor + 20 > len(data):
                raise PEFormatError("truncated import descriptor")
            original_thunk, _time, _chain, name_rva, first_thunk = _unpack(
                data, "<IIIII", descriptor
            )
            if not (original_thunk or name_rva or first_thunk):
                break
            dll_name = _cstring(data, rva_to_offset(name_rva)).upper()
            thunk_rva = original_thunk or first_thunk
            thunk_offset = rva_to_offset(thunk_rva)
            functions = []
            for index in range(65536):
                pos = thunk_offset + index * thunk_size
                value = _u64(data, pos) if is_64 else _u32(data, pos)
                if value == 0:
                    break
                ordinal_flag = 1 << (63 if is_64 else 31)
                if value & ordinal_flag:
                    functions.append(f"ordinal:{value & 0xffff}")
                    continue
                hint_name = rva_to_offset(value)
                _hint = _u16(data, hint_name)
                functions.append(_cstring(data, hint_name + 2))
            else:
                raise PEFormatError(f"unterminated thunk table for {dll_name}")
            imports.append({"dll": dll_name, "functions": functions})
            descriptor += 20
        else:
            raise PEFormatError("unterminated import descriptor table")

    interesting_strings: list[dict] = []
    if include_strings:
        pattern = re.compile(
            r"macro|\.amc2?|delay|hid|usb|mouse|button|sensor|p3332a|"
            r"seriesw60max|kernel[1-4]|profile|gesture|upload|workshop",
            re.IGNORECASE,
        )
        seen: set[tuple[int, str]] = set()
        for match in re.finditer(rb"[\x20-\x7e]{5,}", data):
            value = match.group().decode("ascii", errors="replace")
            if pattern.search(value):
                item = (match.start(), value[:240])
                if item not in seen:
                    seen.add(item)
                    interesting_strings.append({"offset": item[0], "text": item[1]})
        wide_pattern = re.compile(rb"(?:[\x20-\x7e]\x00){5,}")
        for match in wide_pattern.finditer(data):
            value = match.group()[::2].decode("ascii", errors="replace")
            if pattern.search(value):
                item = (match.start(), value[:240])
                if item not in seen:
                    seen.add(item)
                    interesting_strings.append({"offset": item[0], "text": item[1]})
        interesting_strings.sort(key=lambda item: item["offset"])

    return {
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "pe_offset": pe_offset,
        "machine": machine,
        "section_count": section_count,
        "timestamp": timestamp,
        "optional_magic": magic,
        "is_64_bit": is_64,
        "image_base": image_base,
        "entry_rva": entry_rva,
        "size_of_image": size_of_image,
        "sections": sections,
        "imports": imports,
        "interesting_strings": interesting_strings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", default="BloodyWorkShop8.exe")
    parser.add_argument("--no-strings", action="store_true")
    args = parser.parse_args()
    path = Path(args.file)
    try:
        result = parse_pe(path.read_bytes(), include_strings=not args.no_strings)
    except (OSError, PEFormatError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
