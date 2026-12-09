#!/usr/bin/env python3
"""firmware_info — inventory firmware files: size, SHA-256, detected format.

Read-only. Never writes to firmware files. Output: human table or JSON.

Usage:
    python3 tools/firmware_info.py [DIR] [--json]
    (default DIR: ../FW relative to this file)
"""

from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

from blmouse.analyze import inventory_fw_dir, render_inventory_md  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dir", nargs="?", default=os.path.join(ROOT, "FW"),
                    help="directory to inventory (default: FW/)")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of a table")
    args = ap.parse_args()

    if not os.path.isdir(args.dir):
        print(f"error: not a directory: {args.dir}", file=sys.stderr)
        return 2

    items = inventory_fw_dir(args.dir)
    if args.json:
        print(json.dumps([it.as_dict() for it in items], indent=2))
    else:
        print(render_inventory_md(items))
        print()
        print(f"{len(items)} file(s); all hashes computed with streaming SHA-256")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
