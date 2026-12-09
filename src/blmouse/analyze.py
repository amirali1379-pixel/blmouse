"""High-level inventory/analysis entry points (all read-only)."""

from __future__ import annotations

import os
from typing import Iterable

from .firmware import (
    FirmwareInfo,
    detect_format,
    analyze_sn8_container,
    Sn8ContainerAnalysis,
)
from .integrity import sha256_file


def inventory_fw_dir(fw_dir: str) -> list[FirmwareInfo]:
    """Inventory every file under ``fw_dir``: size, hash, detected format."""
    out: list[FirmwareInfo] = []
    for name in sorted(os.listdir(fw_dir)):
        path = os.path.join(fw_dir, name)
        if not os.path.isfile(path):
            continue
        data = open(path, "rb").read()
        fmt, notes = detect_format(data)
        out.append(
            FirmwareInfo(
                path=path,
                size=len(data),
                sha256=sha256_file(path),
                detected_format=fmt,
                notes=notes,
            )
        )
    return out


def analyze_fw_files(fw_dir: str) -> list[Sn8ContainerAnalysis]:
    """Run the sn8encode5 container analysis over every FW file."""
    out: list[Sn8ContainerAnalysis] = []
    for name in sorted(os.listdir(fw_dir)):
        path = os.path.join(fw_dir, name)
        if not os.path.isfile(path):
            continue
        data = open(path, "rb").read()
        fmt, _ = detect_format(data)
        if fmt == "binary-container":
            out.append(analyze_sn8_container(path, data))
    return out


def render_inventory_md(items: Iterable[FirmwareInfo]) -> str:
    """Render the inventory as a Markdown table."""
    lines = [
        "| file | size (bytes) | SHA-256 | detected format |",
        "|---|---|---|---|",
    ]
    for it in items:
        lines.append(
            f"| `{os.path.basename(it.path)}` | {it.size} | `{it.sha256}` | {it.detected_format} |"
        )
    return "\n".join(lines)
