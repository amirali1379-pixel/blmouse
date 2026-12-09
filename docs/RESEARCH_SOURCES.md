# Research sources — verification record (2026-12-09)

This register separates source observations, license status, and any use of source code. The sources below are sibling-model references unless explicitly stated otherwise; none establishes W60 Max hardware identity or protocol compatibility.

## 1. jmcjm/Bloodless — EXISTS, MIT

- URL: https://github.com/jmcjm/Bloodless
- Language: Python 3.11+ (GTK4 GUI optional).
- Scope: Bloody V7 family only — `bloodless/config.py` lists `0x010` (family `V_P3305_010`); model read via opcode `0x1f`, not by USB PID. Its own model check refuses other models.
- Key docs: `PROTOCOL.md` (72-byte feature report, ID `0x07`, interface 2, usage page `0xFF30`), `REVERSE_ENGINEERING.md` (QEMU/KVM + usbmon capture workflow tied to USB port, not PID).
- Safety design: mutating CLI commands call `config.save_backup(mouse)` first; backups under `~/.local/state/bloodless/backups/`.
- Extracted concepts: opcode `1f` device-info read; backup-before-change pattern; capture/decode tooling shape (`tools/decode_usbmon.py`). No source code copied into this project.
- W60 Max compatibility: not established; reference only.

## 2. Vakarux12/bloody-sn8encode-re — SOURCE UNAVAILABLE FOR VERIFICATION

- URL in handoff: https://github.com/Vakarux12/bloody-sn8encode-re
- Current direct GitHub repository/API access returned 404. Public search indexes still describe a project for Bloody7 HID configuration and `.sn8encode5` Sonix firmware-cipher analysis, but the source, README, license, branches, and findings could not be independently inspected in this review.
- Treat it as an unverified lead, not a usable technical or licensing source. The documented `.sn8encode5` cipher therefore remains unsourced from this project.
- A candidate repeating-XOR transform was derived independently from the four supplied W60 Max containers (key `A8 F3 73 7D`); this does not establish the complete container format or upstream specification. Cipher keys for other models remain unknown.

## 3. sprinterz5/bloody-w95-linux — EXISTS, MIT

- URL: https://github.com/sprinterz5/bloody-w95-linux
- Scope: W95 Max (`09da:1434`, firmware `W95Max_P3332A_578_*`) — sibling P3332A model. Its documentation describes interface 2, report ID `0x07`, 64-byte feature reports, usage page `0xFF33`, and model/firmware identification.
- It also documents dangerous sibling-model operations, including bootloader and raw SPI paths. Those are not evidence that the W60 Max supports the same commands.
- Extracted concepts: passive-capture workflow, one-setting-at-a-time experiment discipline, and the need to keep dangerous operations out of scope. No source code copied into this project.
- W60 Max compatibility: not established.

## 4. maxmati/a4tech-bloody-linux-driver — EXISTS, GPLv3

- URL: https://github.com/maxmati/a4tech-bloody-linux-driver
- C++/libusb; `Mouse.h` carries a 14-PID table (VID `0x09DA`), with no W-series PID. Its source describes interface 2 and feature-report handling.
- License: GPLv3. No code copied into this project. The source was consulted as reference material only.

## 4.1 maxmati/a4tech-bloody-linux-driver — V8/V8M USB identity reference, GPL-3.0

- URL: https://github.com/maxmati/a4tech-bloody-linux-driver
- Relevant files: `Mouse.h`, `Mouse.cpp`, `README.md`, `LICENSE.md`.
- `Mouse.h` defines VID `0x09DA`, V8 PID `0x11F5`, and V8M PID `0x1094`; both appear in its 14-entry compatible-PID array. `Mouse.cpp` labels those entries Bloody V8 and Bloody V8M.
- Scope: Linux backlight-level utility. Its public API covers enumeration, device selection, and backlight level; no sensor X/Y path or macro engine/dispatcher is present.
- Protocol clue: backlight command constants are magic `0x07`, opcode `0x11`, and read/write flags `0x00` / `0x80`. Its `readFromMouse` helper sends a request through `writeToMouse` before receiving a response; it is not a passive read-only operation.
- Safety: source contains USB control OUT transfers. Do not execute the utility, send/replay its reports, or copy its USB routines into this repository.
- W60 Max compatibility: **not established**. These V8/V8M PIDs are sibling references only; they do not identify the W60 Max.
- License: GPL-3.0. Reference only; no code copied.

## 5. Linux kernel drivers/hid/hid-a4tech.c — EXISTS, GPL-2.0

- URL: https://github.com/torvalds/linux/blob/master/drivers/hid/hid-a4tech.c
- Covers old A4Tech PIDs and wheel quirks; it does not document a W60 Max vendor-configuration protocol.
- License: GPL-2.0. No code copied into this project.

## 6. Phnem/Hidder — EXISTS, license CONFLICT

- URL: https://github.com/Phnem/Hidder
- Its LICENSE file states proprietary/all-rights-reserved terms while the README claims MIT. Treat it as proprietary; no code or documentation copied.
- Only general capture-methodology concepts were considered; none establishes W60 Max behavior.

## 7. 8e9nQxe/Wireless-Mouse-Firmware-Reverse-Engineering — EXISTS, license NOT CONFIRMED

- URL: https://github.com/8e9nQxe/Wireless-Mouse-Firmware-Reverse-Engineering
- Relevant report: `CRDRAKO/CRDRAKO_54H_mouse_firmware_arch_analysis_en.md`.
- Scope: CRDRAKO 54H firmware, not Bloody. The report describes sensor motion sample decode/callbacks, relative `dx/dy` accumulation, separate button-edge/event-dispatch paths, and a separate macro service/storage path.
- Relevance: strongest architectural example for locating the boundary between sensor motion, button events, and macro dispatch.
- Limits: does not prove the exact requested motion gate exists; no W60 Max identity, opcode, address, or bytecode compatibility. Repository license was not confirmed in this review. Documentation consulted only; no code copied.

## 8. prodmutant/Attack-Shark-X3 — EXISTS, MIT

- URL: https://github.com/prodmutant/Attack-Shark-X3
- Relevant files: `docs/FINDINGS.md`, `attackshark/macro.py`.
- Scope: Attack Shark X3 only. Its documentation distinguishes restricted device-side key macros from host-side macros that support mouse movement.
- Relevance: proves why a macro editor or macro-upload feature does not, by itself, establish where every macro action executes.
- Limits: its event format, report IDs, slots, firmware behavior, and host runner are device-specific. No code copied.

## 9. sammko/gloryctl — EXISTS, MIT

- URL: https://github.com/sammko/gloryctl
- Scope: reverse-engineered Glorious mouse HID protocol.
- Relevance: macro sequences model ordered Up/Down events with per-event millisecond delays; useful for reasoning about event order and delay preservation.
- Limits: no sensor-motion gate; protocol and event encoding are Glorious-specific. No code copied.

## 10. Bloody-specific prior-art catalog — expanded 2026-12-09

The detailed project-by-project review is maintained in [BLOODY_REVERSE_ENGINEERING_CATALOG.md](BLOODY_REVERSE_ENGINEERING_CATALOG.md). Newly inspected sources include:

- `tirlarim/open-blood` — A70 firmware/HID, on-device button sequences, host-side WorkShop actions and Linux relative-X/Y gesture handling; PolyForm Noncommercial 1.0.0.
- `asukaminato0721/bloody_a90` — A90 firmware/WorkShop analysis, macro instruction notes, host macro VM and raw evdev X/Y gesture path; no explicit license found.
- `C0rn3j/a4tech_bloody_p85_driver` — P85 protocol/configuration source, reviewed indirectly through the A90 comparison at commit `912a769664801aff1c4f26f4c815b35fac4ee9ad`; upstream license not independently verified.
- `CalcProgrammer1/OpenRGB` — W60 Pro/W70 Max/W90 Max/W90 Pro/MP 50RS RGB feature-report implementation; GPL-2.0-or-later.
- `OpenMouse-Project/mouse-protocol` — R36 Ultra verified configuration protocol; AGPL-3.0-or-later.
- `Fan4Metal/mouse_tray` — SG5 Pro 8K receiver battery protocol derived from a contributed USB capture.

These are model-specific references only. None identifies the W60 Max PID, HID descriptor, firmware architecture, macro interpreter, or sensor-motion path.

## Cross-source sibling-model observations — not W60 Max

The following values/patterns are described by at least two independent sibling-model sources in this register. They are evidence about those sibling models only, not confirmed W60 Max constants:

- VID `0x09DA`.
- Interface 2 and feature-report ID `0x07`.
- Read/write flag values `0x00` / `0x80`.
- Device-identification opcode `0x1f`.

Values found only in one sibling source (including bootloader re-enumeration PIDs and unlock sequences) are intentionally not listed as cross-source confirmations.

## Observations from the supplied W60 Max files

- Candidate repeating-XOR key: `A8 F3 73 7D`; derived from the supplied containers, not copied from upstream code.
- **Observed filename pattern:** `W60Max_P3332A_528_<core>_<ver>.hexEncode`.
- **Observed differences:** files 0/1 differ at 9 byte positions; files 2/3 differ at 8 byte positions. The interpretation as builds or versions is not established.
- A candidate XOR decoder was derived from the supplied files; the complete format and upstream specification remain unknown.

## Source-use policy

The projects above are architecture/protocol references only. No third-party source code has been copied into this repository. Any future reuse requires a separate license, provenance, and hardware-compatibility review.


## 11. Bloody family-wide architecture review — added 2026-12-09

- Full cross-model comparison: [BLOODY_FAMILY_ARCHITECTURE_REVIEW.md](BLOODY_FAMILY_ARCHITECTURE_REVIEW.md).
- Adds a layer-by-layer comparison of A70, A90, V7/V7M, W95 Max, P85, older V8/V8M, W60 Pro/W70 Max, R36 Ultra and adjacent macro-format projects.
- Key additional evidence: OpenBlood's README and feature tracker distinguish its physically tested A70 from other WorkShop 8 wired firmware families modeled through virtual images; it reports 62 accepted wired firmware-family identifiers and 252 analyzed images / 248 accepted virtual models. These counts are OpenBlood project claims, not a statement that all retail models were physically tested.
- Key architectural conclusion: recurring configuration-record conventions do not prove a common macro interpreter. Device-side stored sequences and host-side WorkShop/macro/gesture paths both appear in Bloody research.
- Physical relative X/Y in A70/A90 Linux gesture projects is distinct from macro-generated pointer movement and vendor HID button/configuration status.
- R36 Ultra research documents separate keyboard, mouse, and configuration HID interfaces on that receiver; this is a useful example of transport separation, not a universal wired-Bloody interface map.
- WorkShop 8 XML versus Bloody7 AMC/MGN and Oscar X7 AMC remain separate artifact classes pending primary format/compiler evidence.
- No source code copied; no device contacted; no USB traffic or writes; no changes under FW/.


## 12. W60 Max lineage bridge — official specifications + Bloody7/Sonix reverse-engineering lead

- Official W60 Max product page: https://www.bloody.com/en/product.php?id=233&pid=10 — identifies MAX BC3332-A 10K sensor, up to 12,000 CPI, 8,000 FPS, 250 IPS, 35G, 125–2000 Hz and 512 KB onboard memory. This confirms the sensor family and model specifications, not the MCU.
- Official W60 Max software page: https://www.bloody.com/en/Detailed.php?cid=233&rid=1 — lists Bloody WorkShop8 for W60 Max.
- Official general WorkShop8 support: https://bloody.com/update/ — says Bloody 8 software supports all Bloody mice except Q series.
- Official regional model-family listing: https://www.bloody.com/tr/download.php?id=6 — lists WorkShop8 as applying to wired W60/W70/W72/W90/W95 families except Q and ES series.
- Vakarux12/bloody-sn8encode-re (cached public README only): https://githubhelp.com/Vakarux12/bloody-sn8encode-re — describes a Bloody A60cir/Acir2 target with Sonix SN8 MCU and P3332A sensor; claims Bloody7 HID protocol findings generalize across the Bloody7 lineup and reports decoding 287 .sn8encode5 firmware images. Direct GitHub API and raw README returned 404 in this review; no source, license, commit, or full protocol could be independently checked. Treat as an unverified but high-value lead.
- OpenBlood README: https://github.com/tirlarim/open-blood — only A70 physically tested; other WorkShop8 wired models recognized and handled through shared settings records, not physically tested by OpenBlood.
- OpenBlood FEATURES: https://github.com/tirlarim/open-blood/blob/master/FEATURES.md — reports 62 WorkShop family identifiers, 252 modeled firmware images and 248 accepted virtual images; these are software/virtual-model results, not 248 physical mice.
- OpenBlood microcontroller notes: https://github.com/tirlarim/open-blood/blob/master/docs/protocol/microcontroller.md — WorkShop family table names SN8F2253B, SN8F2288, SN8F22E88B; only A70's SN8F22E88B physically identified in that project.
- Lineage assessment: the user's supplied W60 Max filenames include P3332A, aligning with the A60cir project's sensor designation and Bloody's official BC3332-A W60 Max sensor naming. This is a credible lineage clue, not proof that the MCU, firmware container, HID protocol, or macro interpreter is the same.
- Reuse decision: WorkShop8 static analysis and the A60cir project's Bloody7/SN8 methodology are high-priority references. Do not reuse its .sn8encode5 AES transform, report opcodes, firmware addresses, or macro bytecode against W60 Max without direct format/identity matches.


## 2026-12-09 — A70/A90 comparative macro and input-path trace
- OpenBlood A70 Left Click Programming: https://github.com/tirlarim/open-blood/blob/master/docs/protocol/left-click-programming.md — reports physical A70 tests of stored sequences with WorkShop closed; A70-specific only.
- OpenBlood A70 Full Key Programming: https://github.com/tirlarim/open-blood/blob/master/docs/protocol/full-key-programming.md — documents stored button tables and separate host-handled profile/application actions.
- bloody_a90 macro analysis: https://github.com/asukaminato0721/bloody_a90/blob/master/docs/research/MACROS.md — documents source macro to compiled words and firmware dispatch; explicitly states actual mouse macro execution remains untested.
- bloody_a90 gesture runtime: https://github.com/asukaminato0721/bloody_a90/blob/master/docs/research/GESTURE-RUNTIME.md — host gesture path reads physical relative X/Y from evdev.
- bloody_a90 vendor status parser: https://github.com/asukaminato0721/bloody_a90/blob/master/src/vendor_input.rs — vendor report 07 01 carries button, wheel, profile and sensitivity state, not physical X/Y.
- bloody_a90 input reader: https://github.com/asukaminato0721/bloody_a90/blob/master/src/linux_input.rs — reads physical relative X/Y from a separate input-event interface.
- W60 Max official product specification: https://www.bloody.com/en/product.php?id=233&pid=10 — MAX BC3332-A sensor, 512 KB onboard memory and WorkShop8 listing.
- W60 Max official WorkShop8 page: https://www.bloody.com/en/Detailed.php?cid=233&rid=1 — current page lists Bloody WorkShop8 V2026.1202_MUI, posted 2026-12-02.
- Architecture caution: W60 Max's current vector-like reset value 0x000780F5 points outside the 0xEBB0-byte payload under a zero-based interpretation. Cortex-M remains a heuristic; load/base mapping and MCU are unknown. A60cir SN8 evidence is not W60 Max MCU proof.


## 2026-12-09 — exact WorkShop8 executable static inventory
- `BloodyWorkShop8.exe` in this branch: 23,218,712 bytes; SHA-256 `ecc019f4470977ae47e7145ef4a1296f1a0435ed1d310a0c4f763a1441ab9ae1` (repository inventory).
- PE metadata from read-only parsing: I386 / PE32, 9 sections, image base `0x00400000`, entry RVA `0x64F0`, PE timestamp field `1794367161` (2026-11-11 03:19:21 UTC). PE timestamp is not treated as product version.
- HID import table: `HidD_GetFeature`, `HidD_SetFeature`, `HidP_GetCaps` and HID preparsed-data/attribute helpers.
- Host input imports: `SetWindowsHookExW`, `GetCursorPos`, `GetAsyncKeyState`, `SendInput`, `mouse_event`. Their presence establishes host input/gesture code, not the W60 Max Macro execution path.
- Macro/editor strings: `TdbAccountMacrosProcessor`, `TdbMacroFileListingThread`, `TmacroeditRecordForm`, `TmacroeditStatementForm`, `TtabMacroEdit3`, `TodmbDelayBrick`, `TodmeDelaySet`, `TultracomboDelay`, `.amc`, `.amc2`, and `TestMacro\\TestMacro.amc`.
- Reproducible static inventory: `tools/pe_static_inventory.py`; regression coverage: `tests/test_pe_static_inventory.py`. The binary is never executed.
