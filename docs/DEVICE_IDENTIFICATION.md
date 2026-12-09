# Device identification — Bloody W60 Max

## 1. Observed facts with evidence

| Fact | Value | Evidence |
|---|---|---|
| USB VID | `0x09DA` (A4Tech/Bloody vendor ID) | Linux kernel `hid-a4tech.c` ID table; research repositories |
| Product series string | `SeriesW60Max` | string observed in `BloodyWorkShop8.exe` |
| Firmware naming template | `V_P3332A_%.3X_%d` | string observed in vendor executable |
| MCU-family strings in vendor software | `SN32F`, `SN8F2251B`, `SN8F22E83B` | strings in vendor executable; some refer to dongle models |
| Sensor/model text | `P3332A` | firmware filenames and vendor string |

## 2. Candidate / unverified observations

| Candidate | Evidence | Why unverified |
|---|---|---|
| ARM Cortex-M vector-table interpretation | decoded words include SP `0x200003E0` and Reset `0x000780F5` | Reset target is outside the supplied `0xEBB0`-byte image; base address is unknown; vendor executable also contains `SN8F` 8-bit-family strings. This remains a heuristic, not an MCU identification. |

## 3. What we do NOT know yet

| Missing fact | Why it matters | Read-only evidence needed |
|---|---|---|
| W60 Max USB PID | model-specific identification | USB enumeration / device manager |
| HID interface and report descriptor | descriptor layout only; no commands inferred | passive descriptor capture |
| Numeric model ID | cannot be inferred from sibling models | vendor-software observation only after a safe passive method is established |
| Actual MCU part number | required to interpret architecture/memory layout | PCB photo/chip marking and corroborating documentation |
| Flash/load base address | required to interpret absolute vector addresses | firmware format documentation or corroborated hardware evidence |

## 4. Sibling-model evidence — not W60 Max facts

- Bloodless (V7 family): interface 2, usage page `0xFF30`, feature report ID `0x07`, 72-byte reports.
- bloody-w95-linux (W95 Max): PID `0x1434`, interface 2, usage page `0xFF33`, usage `0x0578`, 64-byte feature reports.
- These are sibling-device observations and must not be copied into W60 Max identification.

## 5. Passive identification scope

This repository currently contains no code that sends USB commands or writes to a device. Future identification work must remain passive/read-only: enumerate descriptors and preserve captures without issuing vendor feature reports, write commands, unlocks, flash operations, SPI passthrough, or bootloader jumps.
