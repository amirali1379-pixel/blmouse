"""USB device identification knowledge for Bloody/A4Tech mice.

All values are **recorded evidence**, not assumptions:

- VID 0x09DA is the registered A4Tech/Bloody vendor ID (confirmed by the
  Linux kernel ``hid-a4tech.c`` ID table and all research repos).
- Interface 2 / feature report ID 0x07 / usage page 0xFF33 or 0xFF30 is the
  vendor configuration channel used by sibling Bloody models (Bloodless
  documents 0xFF30; bloody-w95-linux documents 0xFF33 usage = model ID).
- The W60 Max PID is **unknown** — it must be read from the physical device
  before any command is attempted (see docs/DEVICE_IDENTIFICATION.md).
"""

from __future__ import annotations

from dataclasses import dataclass


# Verified across Linux kernel hid-a4tech.c and multiple research repos.
A4TECH_USB_VID = 0x09DA

# Bootloader re-enumeration PIDs documented by sibling projects
# (Bloodless: 09da:d020 during flash; bloody-w95-linux: 09da:d023).
# Observed on other models — NOT confirmed for W60 Max.
KNOWN_BOOTLOADER_PIDS = {
    0xD020: "Bloodless (V7 family): mouse re-enumerates during flash",
    0xD023: "bloody-w95-linux (W95 Max): bootloader after 07 28 01 jump command",
}


@dataclass
class BloodyDevice:
    """Known identification facts for one Bloody mouse model."""

    model: str
    pid: int | None          # None = not yet observed on hardware
    usage_page: int | None   # 0xFF30 (Bloodless) or 0xFF33 (w95-linux) style
    usage: int | None        # usage value doubles as numeric model ID on w95
    protocol_family: str
    evidence: str

    def as_dict(self) -> dict:
        return {
            "model": self.model,
            "pid": None if self.pid is None else f"{self.pid:04x}",
            "usage_page": None if self.usage_page is None else f"{self.usage_page:#06x}",
            "usage": None if self.usage is None else f"{self.usage:#06x}",
            "protocol_family": self.protocol_family,
            "evidence": self.evidence,
        }


# Sibling-model evidence base (research sources; NOT W60 Max facts).
SIBLING_DEVICES = [
    BloodyDevice(
        model="Bloody V7 family (Bloodless project target)",
        pid=None,
        usage_page=0xFF30,
        usage=None,
        protocol_family="feature report 7, 72-byte, opcodes 02/25/1f/20/2f/28/11/0d",
        evidence="github.com/jmcjm/Bloodless PROTOCOL.md (MIT)",
    ),
    BloodyDevice(
        model="Bloody W95 Max",
        pid=0x1434,
        usage_page=0xFF33,
        usage=0x0578,
        protocol_family="interface 2, report ID 0x07, 64-byte feature reports",
        evidence="github.com/sprinterz5/bloody-w95-linux docs/protocol.md (MIT)",
    ),
    BloodyDevice(
        model="Bloody W60 Max (our target)",
        pid=None,
        usage_page=None,
        usage=None,
        protocol_family="unknown until captured",
        evidence="no descriptor capture yet — PID must be read from device",
    ),
]

# maxmati/a4tech-bloody-linux-driver Mouse.h PID table (GPLv3, values only).
A4TECH_KNOWN_PIDS = {
    0xFEE3: "J95S", 0x7F1B: "RT5", 0x1094: "V8M", 0x7C10: "R8",
    0x172A: "V5", 0xF613: "V7", 0x11F5: "V8", 0x1485: "R7",
    0x14EE: "R8_1", 0x1A5A: "R3", 0xF633: "AL9", 0xF643: "R70",
    0x7E36: "A7", 0x1003: "A9",
}

# Linux kernel drivers/hid/hid-a4tech.c quirk table (GPL-2.0, values only).
KERNEL_A4TECH_QUIRK_PIDS = {
    0x0006: "WCP32PU", 0x000A: "X5_005D", 0x001A: "RP_649", 0x022B: "NB_95",
}
