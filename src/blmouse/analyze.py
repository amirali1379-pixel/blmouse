"""High-level inventory/analysis entry points (all read-only)."""
from __future__ import annotations

import os
from typing import Iterable

from .firmware import (
    FirmwareInfo, detect_format, analyze_sn8_container, Sn8ContainerAnalysis,
)
from .integrity import sha256_file


def inventory_fw_dir(fw_dir: str) -> list[FirmwareInfo]:
    """Inventory every regular file in fw_dir without assuming its format."""
    out: list[FirmwareInfo] = []
    for name in sorted(os.listdir(fw_dir)):
        path = os.path.join(fw_dir, name)
        if not os.path.isfile(path):
            continue
        with open(path, "rb") as stream:
            data = stream.read()
        detected, notes = detect_format(data)
        out.append(FirmwareInfo(
            path=path, size=len(data), sha256=sha256_file(path),
            detected_format=detected, notes=notes,
        ))
    return out


def analyze_fw_files(fw_dir: str) -> list[Sn8ContainerAnalysis]:
    """Analyze only files matching all observed W60 Max container signatures."""
    out: list[Sn8ContainerAnalysis] = []
    for name in sorted(os.listdir(fw_dir)):
        path = os.path.join(fw_dir, name)
        if not os.path.isfile(path):
            continue
        with open(path, "rb") as stream:
            data = stream.read()
        if detect_format(data)[0] == "w60max-xor-container":
            out.append(analyze_sn8_container(path, data))
    return out


def render_inventory_md(items: Iterable[FirmwareInfo]) -> str:
    lines = [
        "| file | size (bytes) | SHA-256 | detected format |",
        "|---|---|---|---|",
    ]
    for item in items:
        lines.append(
            f"| `{os.path.basename(item.path)}` | {item.size} | "
            f"`{item.sha256}` | {item.detected_format} |"
        )
    return "\n".join(lines)
