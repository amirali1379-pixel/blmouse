# Device identification — Bloody W60 Max

## 1. What we know (with evidence)

| Fact | Value | Evidence |
|---|---|---|
| USB VID | `0x09DA` (A4Tech/Bloody) | Linux kernel `hid-a4tech.c` ID table; all research repos |
| Product series string | `SeriesW60Max` | `BloodyWorkShop8.exe` UTF-16LE string table @ `0x100a2be` |
| Firmware naming template | `V_P3332A_%.3X_%d` | same exe, ASCII string near `0x1029xxx` |
| MCU family strings in vendor software | `SN32F`, `SN8F2251B`, `SN8F22E83B` (dongle models) | same exe @ `0x100a43a`+ |
| Firmware image core | ARM Cortex-M (vector table shape, SP in SRAM) | decoded `FW/*.hexEncode` images |
| Sensor naming | `P3332A` (part of firmware file name) | file names + vendor template |

## 2. What we do NOT know yet

| Missing fact | Why it matters | How to get it |
|---|---|---|
| W60 Max USB PID | every command is model-scoped | `lsusb` / Windows device manager; or a USBPcap enumeration capture |
| HID interface number + report descriptor (usage page/usage) | command framing | descriptor dump (`usbhid-dump`, Wireshark USB capture) |
| Numeric model ID (sibling W95 uses `0x0578` in usage value) | probably echoed by opcode `1f` | capture `07 1f` exchange in vendor software |
| Firmware version on device | compare to FW files | `07 1f`-style read or vendor UI |
| Actual MCU part number | flashing compatibility | PCB photo / chip marking; datasheet cross-check |

## 3. Sibling-model evidence (NOT valid for W60 Max commands)

From `RESEARCH_SOURCES.md`:

- Bloodless (V7 family): interface 2, usage page `0xFF30`, feature report
  ID `0x07`, 72-byte reports; model read via opcode `0x1f`; bootloader
  re-enumerates as `09da:d020`.
- bloody-w95-linux (W95 Max): PID `0x1434`, interface 2, usage page
  `0xFF33` usage `0x0578` (= model id), report ID `0x07`, 64-byte feature
  reports; bootloader PID `09da:d023`; raw SPI-flash passthrough opcode `0x21`.
- maxmati driver: 14 A4Tech PIDs (none in the W-series range 0x1434+).

These are the *shape* of the protocol, not W60 Max facts. The W60 Max PID
and model ID must be read from the physical device before any command
beyond passive capture is attempted.

## 4. Planned identification procedure (read-only)

1. Plug the mouse in; `lsusb -d 09da:` lists the PID (Linux) — zero risk.
2. `usbhid-dump` (or USBPcap on Windows) captures report descriptors —
   identifies the vendor interface (usage page `0xFF30/0xFF33`-style) and
   the numeric usage/model-id value.
3. With the vendor software open, capture one `07 1f` request/response —
   records model ID and firmware version without writing anything.
4. Record all of it in this file; only then consider deeper work.
