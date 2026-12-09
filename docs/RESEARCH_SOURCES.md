# Research sources — verification record (2026-12-09)

Per handoff §3 rule 7: every source's URL, license, relevance and
extraction decision is recorded here. Verified by direct fetch.

## 1. jmcjm/Bloodless — EXISTS, MIT

- URL: https://github.com/jmcjm/Bloodless
- Language: Python 3.11+ (GTK4 GUI optional).
- Scope: Bloody V7 family **only** — `bloodless/config.py`:
  `SUPPORTED_MODELS = {0x010}` (family `V_P3305_010`); model read via
  opcode `0x1f`, not by USB PID. Everything else is refused.
- Key docs: `PROTOCOL.md` (opcode table for 72-byte feature report,
  ID `0x07`, interface 2, usage page `0xFF30`), `REVERSE_ENGINEERING.md`
  (QEMU/KVM + usbmon capture workflow tied to USB *port*, not PID).
- Safety design worth copying: every mutating CLI command calls
  `config.save_backup(mouse)` first; backups under
  `~/.local/state/bloodless/backups/`.
- Extracted concepts (MIT, attribution in code comments where used):
  opcode `1f` device-info read; backup-before-change pattern;
  capture-decode tooling shape (`tools/decode_usbmon.py`).
- W60 Max compatibility: **refused by its own model check** — reference only.

## 2. Vakarux12/bloody-sn8encode-re — DOES NOT EXIST (404)

- URL in handoff: https://github.com/Vakarux12/bloody-sn8encode-re
- Verified: raw.githubusercontent.com (HEAD/main/master) → 404; GitHub
  page → 404; the user account exists but has no such repo (renamed or
  deleted); GitHub search + web search found no fork or mirror.
- Impact: the documented `.sn8encode5` cipher could not be taken from it.
- Mitigation (done): re-derived the encoding **from our own containers** —
  repeating-XOR key `A8 F3 73 7D` (see `FIRMWARE_FORMAT.md`). The vendor
  exe's own `.sn8encode5` string confirms the format family. Cipher keys
  for other models remain unknown.

## 3. sprinterz5/bloody-w95-linux — EXISTS, MIT

- URL: https://github.com/sprinterz5/bloody-w95-linux
- Scope: W95 Max (`09da:1434`, firmware `W95Max_P3332A_578_*`) — sibling
  P3332A model. Documents: interface 2, report ID `0x07`, 64-byte
  feature reports, usage page `0xFF33` usage `0x0578`; `07 1f` →
  model/fw; **dangerous opcodes** (`07 28 01` bootloader jump →
  re-enumerates `09da:d023`; `07 21` raw SPI-flash passthrough).
- Wine capture method (`docs/wine.md`, `wine/hidsniff.c`): LD_PRELOAD
  hidraw ioctl logger with a write-guard allowlist — the vendor app runs
  while writes are blocked and answered with the expected echo.
- Extracted concepts (MIT): Wine/LD_PRELOAD passive-capture workflow;
  the A→B→A one-setting-at-a-time experiment discipline; dangerous-
  opcode list (we blacklist `0x21`, `0x28`, `0x00` commands in design).
- W60 Max compatibility: protocol *shape* transferable, constants not.

## 4. maxmati/a4tech-bloody-linux-driver — EXISTS, GPLv3

- URL: https://github.com/maxmati/a4tech-bloody-linux-driver
- C++/libusb; `Mouse.h` carries a 14-PID table (VID `0x09DA`) — no
  W-series PID. Detaches kernel driver on interface 2, then feature
  report `07 11` (backlight) read/write with flag byte `0x00`/`0x80`.
- Extracted: PID-registry pattern; libusb control-transfer read/write of
  feature reports. **License: GPLv3 — no code copied** into our
  MIT-style tooling; only the structure/values informed `src/blmouse/usb.py`.

## 5. Linux kernel drivers/hid/hid-a4tech.c — EXISTS, GPL-2.0

- URL: https://github.com/torvalds/linux/blob/master/drivers/hid/hid-a4tech.c
- Only fixes double-wheel quirks for 4 old A4Tech PIDs (`0x0006`, `0x000A`,
  `0x001A`, `0x022B`) — no W60 Max, no vendor-config protocol.
- Value: authoritative confirmation that VID `0x09DA` belongs to A4Tech
  and that the kernel leaves vendor interfaces to userspace (hidraw).
- No code extracted (GPL); ID values only.

## 6. Phnem/Hidder — EXISTS, license CONFLICT

- URL: https://github.com/Phnem/Hidder
- LICENSE file: "Proprietary … All rights reserved" while README claims
  MIT — treat as proprietary; **no code or docs copied**.
- Concepts (uncopyrightable methodology): two capture modes — WebHID via
  Chrome DevTools Protocol hooking `navigator.hid`, and native MinHook
  DLL hooking `HidD_SetFeature/GetFeature`; strict zero-write invariants
  (SECURITY.md); A→B→A correlator diffing before/during/after captures.
- Windows 10/11 only; not used here.

## Cross-cutting conclusions

- Confirmed constants across ≥2 independent repos: VID `0x09DA`;
  vendor channel = interface 2 / feature report ID `0x07`; read flag
  `0x00` vs write flag `0x80`; bootloader re-enumeration PIDs
  `09da:d020/d023`; unlock constant `072500005249182201`.
- Our own additions: container XOR key `A8 F3 73 7D`; naming scheme
  `W60Max_P3332A_528_<core>_<ver>`; 4 files = 2 builds × 2 versions.
- Biggest gap closed: sn8encode cipher re-derived locally after source
  repo deletion. Biggest open gap: W60 Max USB PID + model ID — needs
  one `lsusb`/descriptor capture from the physical mouse.
