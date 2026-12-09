# On-device movement-dependent click delay — feasibility assessment

**Target:** Bloody W60 Max  
**Branch reviewed:** `fix/handoff-and-firmware-validation`  
**Assessment type:** static, evidence-bounded review  
**Device writes / USB commands:** none  
**Files under `FW/`:** not modified

## Executive conclusion

An on-device click delay that is conditional on recent mouse movement is **architecturally plausible**, but the evidence currently extracted from this repository is **not sufficient to establish that the W60 Max firmware can implement it**, or to identify a safe code location for doing so.

The current repository contains firmware-container decoding and structural observations, vendor-application inventory, and sibling-model USB protocol research. It does **not** contain a confirmed W60 Max MCU identity, a confirmed firmware load address, a confirmed HID descriptor/protocol capture, a passive USB identification capture, or a verified disassembly/control-flow map of the W60 Max firmware.

Therefore:
- Do not claim that the feature is already supported by the extracted firmware.
- Do not transplant sibling-model USB commands or protocol layouts.
- Do not modify or flash firmware based on the current vector-table heuristic.
- A separate feasibility milestone is required before any firmware implementation.

## Requested behavior, stated precisely

The proposed behavior is:

1. Firmware observes motion from the mouse sensor.
2. Firmware records a recent-motion state or timestamp.
3. When a button-down event occurs, firmware checks whether motion occurred within a defined recent-motion window.
4. If recent motion is present, firmware delays the button-down report by a configured interval (for example, 30 ms).
5. If no recent motion is present, firmware sends the button-down report without this added delay.

This is a **movement-conditioned click delay**, not necessarily an acceleration-conditioned delay. To make the delay depend on speed or acceleration, firmware would additionally need reliable motion deltas and timestamps (speed estimate), or successive speed estimates (acceleration estimate). Merely knowing that a nonzero movement report occurred is not enough to calculate acceleration.

The exact policy for button release must also be defined. If button-down is delayed but button-up is sent immediately, a short click could be shortened or lost. A correct implementation would need to preserve event order and click duration, for example by scheduling both transitions consistently from the original press/release timestamps. This is a design requirement, not a claim about current firmware behavior.

## Evidence actually present

### 1. Supplied firmware files and derived images

- Four original files exist under `FW/`, each 60,336 bytes.
- A repeating XOR transform using key `A8 F3 73 7D` produces the same decoded header `5A B6 6B 7F` and the same vector-like words across the four files.
- The decoded image length is `0xEBB0`.
- The vector-like words include SP `0x200003E0` and Reset `0x000780F5`.
- Clearing the Thumb bit gives Reset target `0x000780F4`, which is still outside the supplied image range. The image load/base address is unknown.
- The word at offset `0x000C` is `0x000000ED`; its meaning is unknown.
- Bytes at `0xEB8C..0xEB8F` differ between files, but their meaning is unknown.
- The firmware analyzer deliberately reports a `cortex_m_vector_heuristic`; it does not identify the MCU.

Sources: `docs/FIRMWARE_FORMAT.md`, `docs/DERIVED_ARTIFACTS.md`, `src/blmouse/firmware.py`, and `tools/firmware_analyzer.py`.

**What this proves:** the supplied files share reproducible byte patterns under the candidate transform.

**What this does not prove:** the exact CPU architecture, MCU part number, flash map, firmware entry point, sensor driver, button-processing routine, USB report scheduler, or that the image can be safely modified.

### 2. Device and vendor-software identification

- The vendor executable contains strings including `SeriesW60Max`, `V_P3332A_%.3X_%d`, `P3332A`, and MCU-family strings such as `SN32F`, `SN8F2251B`, and `SN8F22E83B`.
- Some family strings may refer to other devices/dongles. They do not independently identify the W60 Max MCU.
- VID `0x09DA` is recorded as the A4Tech/Bloody vendor ID.
- The W60 Max PID is unknown in the current evidence set.
- No W60 Max HID report descriptor or interface capture is present.

Source: `docs/DEVICE_IDENTIFICATION.md` and `docs/INVENTORY.md`.

**What this proves:** the repository has vendor-software strings and a vendor-ID reference.

**What this does not prove:** the W60 Max controller, report format, button-report implementation, sensor-report path, or any firmware configuration interface.

### 3. USB protocol research

The repository records interface 2, feature report ID `0x07`, report sizes, usage pages, and opcodes from the Bloodless V7 and W95 Max projects. These are explicitly sibling-model observations only.

The repository explicitly states that no W60 Max protocol facts have yet been captured. It also excludes sending vendor feature reports, writes, unlocks, SPI requests, flash operations, or bootloader commands.

Sources: `docs/USB_HID_PROTOCOL.md`, `docs/RESEARCH_SOURCES.md`, and `src/blmouse/usb.py`.

**Conclusion:** sibling-model protocols cannot be used as evidence that the W60 Max exposes a command to set click delay or upload a macro.

### 4. Existing automated tests

The Python tests cover file hashes, the candidate XOR transform, vector parsing/heuristics, Intel HEX parsing, and JSON CLI output. They are offline parser/analysis tests. They do not execute the mouse firmware, emulate the sensor, validate USB reports, or test click timing on hardware.

Source: `docs/TEST_PLAN.md`.

**Conclusion:** passing these tests validates the analysis tooling, not the proposed device behavior.

## Feasibility by required capability

| Required capability | Evidence status | Assessment |
|---|---|---|
| Identify the actual MCU and instruction set | Not established | Blocker for reliable disassembly/build work |
| Map firmware image to flash/load addresses | Not established | Blocker for trustworthy code-location analysis |
| Identify the sensor motion-data path | Not established | Cannot confirm where motion can be observed |
| Identify button state/report path | Not established | Cannot confirm where a click can be delayed |
| Identify USB HID report scheduling | Not established | Cannot confirm report timing or event semantics |
| Implement a timer/queue in the firmware | Not established | Plausible in principle, unproven on this target |
| Preserve down/up ordering and click duration | No implementation or hardware test | Must be designed and tested if implementation becomes justified |
| Configure the behavior through the device | W60 Max protocol unknown | No supported configuration path established |

## Design implications if later evidence supports implementation

A robust implementation would need to make the decision at the original button-down event, rather than delaying every USB report indiscriminately.

At minimum, the firmware design would need:
- a motion-validity window based on sensor deltas and a monotonic timer;
- an explicit movement threshold to avoid treating sensor noise as movement;
- a bounded pending-button-event queue;
- stable ordering of press and release transitions;
- a defined policy for multiple buttons, rapid repeated clicks, and a release arriving before the delayed press is emitted;
- timer resolution and worst-case scheduling latency measurements;
- a bypass path that preserves the original behavior when the feature is disabled.

A fixed 30 ms delay is an added input latency of 30 ms for affected clicks. It is not evidence of a 30 ms hardware timer resolution, nor does the repository establish that the firmware can schedule reports at that precision.

## Evidence needed to move from plausible to implementable

The next read-only evidence gates are:

1. Capture the physical device's standard USB enumeration descriptors and exact VID/PID.
2. Obtain a clear PCB/controller marking or another independent source identifying the exact MCU.
3. Establish the firmware load/base address and architecture from corroborating evidence.
4. Produce a defensible static disassembly of the decoded image only after architecture and address mapping are established.
5. Identify the sensor motion path, button state path, and HID report scheduler in that disassembly.
6. Passively capture the official application's normal identification exchange; do not inject or replay traffic.
7. Only after those gates, write a separate implementation design and test plan. Any firmware modification or device write requires a separately authorized scope and safety review.

## Scope and safety record

This assessment is documentation only. It adds no USB command sender, HID feature-report sender, device configuration writer, firmware flasher, unlock, SPI, or bootloader code. It does not modify anything under `FW/` and does not claim that Anti-Cheat detection or non-detection can be guaranteed.
