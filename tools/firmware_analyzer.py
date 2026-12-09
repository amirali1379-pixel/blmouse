#!/usr/bin/env python3
"""Read-only analyzer for known W60 Max firmware containers and Intel HEX.

Unknown binary files are reported but are never passed through the W60 Max
XOR transform. Decoded outputs, when requested, are written only to OUTDIR.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))

from blmouse.firmware import analyze_sn8_container, detect_format, sn8_decode  # noqa: E402


def cross_diff(first: bytes, second: bytes) -> dict:
    shared = min(len(first), len(second))
    offsets = [index for index in range(shared) if first[index] != second[index]]
    return {
        "count": len(offsets) + abs(len(first) - len(second)),
        "first_offsets": [hex(offset) for offset in offsets[:10]],
        "lengths": [len(first), len(second)],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dir", nargs="?", default=str(ROOT / "FW"))
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--save-decoded", metavar="OUTDIR",
                        help="write validated W60 Max decoded images to OUTDIR")
    args = parser.parse_args()

    source_dir = Path(args.dir).resolve()
    if not source_dir.is_dir():
        print(f"error: not a directory: {source_dir}", file=sys.stderr)
        return 2

    output_dir = Path(args.save_decoded).resolve() if args.save_decoded else None
    if output_dir is not None:
        # Never permit decoded artifacts to overwrite source files.
        if output_dir == source_dir or source_dir in output_dir.parents:
            print("error: --save-decoded must be outside the source directory", file=sys.stderr)
            return 2
        output_dir.mkdir(parents=True, exist_ok=True)

    report: dict = {"files": [], "cross_diffs": []}
    decoded_cache: dict[str, bytes] = {}
    for path in sorted(source_dir.iterdir()):
        if not path.is_file():
            continue
        data = path.read_bytes()
        detected, notes = detect_format(data)
        entry = {
            "file": path.name,
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "format": detected,
            "notes": notes,
        }
        if detected == "w60max-xor-container":
            analysis = analyze_sn8_container(str(path), data)
            decoded = bytes(byte ^ bytes.fromhex("a8f3737d")[index % 4]
                            for index, byte in enumerate(data))
            entry["decoded"] = {
                "sha256": analysis.decoded_sha256,
                "entropy_raw": round(analysis.raw_entropy, 3),
                "entropy_decoded": round(analysis.decoded_entropy, 3),
                "sp": hex(analysis.vector.sp),
                "reset": hex(analysis.vector.reset),
                "cortex_m_vector_heuristic": analysis.vector.looks_like_cortex_m(),
                "reset_within_image": analysis.reset_within_image,
                "bytes_at_0xEB8C": analysis.bytes_at_0xEB8C,
            }
            decoded_cache[path.name] = decoded
            if output_dir is not None:
                destination = output_dir / (path.name + ".decoded.bin")
                destination.write_bytes(decoded)
                entry["decoded"]["saved_to"] = str(destination)
        report["files"].append(entry)

    names = list(decoded_cache)
    for index, first_name in enumerate(names):
        for second_name in names[index + 1:]:
            report["cross_diffs"].append({
                "a": first_name, "b": second_name,
                **cross_diff(decoded_cache[first_name], decoded_cache[second_name]),
            })

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for entry in report["files"]:
            print(f"== {entry['file']} ({entry['size']} bytes, {entry['format']})")
            print(f"   sha256(raw): {entry['sha256']}")
            decoded = entry.get("decoded")
            if decoded:
                print(f"   sha256(decoded): {decoded['sha256']}")
                print(f"   entropy: {decoded['entropy_raw']} -> {decoded['entropy_decoded']}")
                print(f"   vector: SP={decoded['sp']} Reset={decoded['reset']}")
                print(f"   bytes at 0xEB8C: {decoded['bytes_at_0xEB8C']}")
                print(f"   Cortex-M vector heuristic: {decoded['cortex_m_vector_heuristic']}")
                print(f"   reset within image: {decoded['reset_within_image']}")
                if decoded.get("saved_to"):
                    print(f"   decoded saved to: {decoded['saved_to']}")
        print("\ncross-file decoded diffs:")
        for diff in report["cross_diffs"]:
            print(f"   {diff['a']} vs {diff['b']}: {diff['count']} bytes differ "
                  f"(first: {', '.join(diff['first_offsets'][:5])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
