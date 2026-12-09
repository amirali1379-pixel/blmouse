#!/usr/bin/env python3
"""firmware_analyzer — read-only analysis of firmware images.

For each file in a directory:
- detect format (Intel HEX text vs binary container)
- if binary container: attempt sn8encode5-style decode (XOR key A8 F3 73 7D),
  report decoded SHA-256, entropy before/after, Cortex-M vector words,
  version digit observations, and cross-file diff summary.

Optionally writes decoded images to an output directory (--save-decoded),
NEVER to the source directory, and never modifies originals.

Usage:
    python3 tools/firmware_analyzer.py [DIR] [--json] [--save-decoded OUTDIR]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

from blmouse import firmware  # noqa: E402
from blmouse.firmware import (  # noqa: E402
    analyze_sn8_container,
    detect_format,
    sn8_decode,
)


def cross_diff(a: bytes, b: bytes) -> dict:
    diffs = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]
    return {"count": len(diffs), "first_offsets": [hex(o) for o in diffs[:10]]}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dir", nargs="?", default=os.path.join(ROOT, "FW"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--save-decoded", metavar="OUTDIR",
                    help="write decoded images to OUTDIR (derived artifacts)")
    args = ap.parse_args()

    if not os.path.isdir(args.dir):
        print(f"error: not a directory: {args.dir}", file=sys.stderr)
        return 2
    if args.save_decoded:
        os.makedirs(args.save_decoded, exist_ok=True)

    report: dict = {"files": [], "cross_diffs": []}
    decoded_cache: dict[str, bytes] = {}

    for name in sorted(os.listdir(args.dir)):
        path = os.path.join(args.dir, name)
        if not os.path.isfile(path):
            continue
        data = open(path, "rb").read()
        fmt, notes = detect_format(data)
        entry = {
            "file": name,
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "format": fmt,
            "notes": notes,
        }
        if fmt == "binary-container":
            ana = analyze_sn8_container(path, data)
            entry["decoded"] = {
                "sha256": ana.decoded_sha256,
                "entropy_raw": round(ana.raw_entropy, 3),
                "entropy_decoded": round(ana.decoded_entropy, 3),
                "sp": hex(ana.vector.sp) if ana.vector.sp is not None else None,
                "reset": hex(ana.vector.reset) if ana.vector.reset is not None else None,
                "cortex_m_vector": ana.vector.looks_like_cortex_m(),
                "version_digit_at_0xEB8C": chr(data[0]) if False else None,
            }
            dec = sn8_decode(data)
            if len(dec) > 0xEB8D:
                entry["decoded"]["version_digit_at_0xEB8C"] = chr(dec[0xEB8C])
            decoded_cache[name] = dec
            if args.save_decoded:
                out = os.path.join(args.save_decoded, name + ".decoded.bin")
                open(out, "wb").write(dec)
                entry["decoded"]["saved_to"] = out
        report["files"].append(entry)

    # pairwise diffs over decoded images
    names = list(decoded_cache)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            d = cross_diff(decoded_cache[a], decoded_cache[b])
            report["cross_diffs"].append({"a": a, "b": b, **d})

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for e in report["files"]:
            print(f"== {e['file']} ({e['size']} bytes, {e['format']})")
            print(f"   sha256(raw): {e['sha256']}")
            if "decoded" in e:
                d = e["decoded"]
                print(f"   sha256(decoded): {d['sha256']}")
                print(f"   entropy: {d['entropy_raw']} -> {d['entropy_decoded']}")
                print(f"   vector: SP={d['sp']} Reset={d['reset']} cortex_m={d['cortex_m_vector']}")
                print(f"   version digit @0xEB8C: {d['version_digit_at_0xEB8C']}")
                if "saved_to" in d:
                    print(f"   decoded saved to: {d['saved_to']}")
        print()
        print("cross-file decoded diffs:")
        for c in report["cross_diffs"]:
            print(f"   {c['a']} vs {c['b']}: {c['count']} bytes differ (first: {', '.join(c['first_offsets'][:5])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
