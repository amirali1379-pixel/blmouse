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

## 5. Bloody7 compatibility and the V7 macro research — new evidence

This section records additional evidence found after the initial assessment. It does not change
the earlier conclusion that W60 Max firmware internals are not yet mapped.

### 5.1 Official confirmation that W60 Max is supported by Bloody7

The official Bloody W60 Max product/download page lists both Bloody WorkShop8 and
"Bloody7 Upgraded Version", and describes WorkShop8 as a free upgrade from Bloody7:
https://www.bloody.com/en/Detailed.php?cid=233&rid=1

The official Bloody download page also lists W60 Max among the supported mouse models:
https://www.bloody.com/en/download.php

An official Bloody download page in another language explicitly describes Bloody7 as
supporting wired W60/W70/W72/W90/W95 mice (with stated exclusions for wireless R80/R90 and
Q/ES series):
https://www.bloody.com/tr/download.php?id=6

**Established:** Bloody officially distributes Bloody7 support for W60 Max. The V7/Bloody7
research is therefore relevant to the software family used with this target; it is not merely
a guess based on a similarly named mouse.

**Not established:** shared software support does not establish identical MCU, firmware image,
instruction set, memory map, USB protocol, macro bytecode, sensor driver, or execution path
between W60 Max and V7/V7M.

### 5.2 What the public V7 reverse-engineering project actually demonstrates

The Bloodless project documents live USB captures and memory observations for devices in the
family `V_P3305_010` (V7/V7M), including a Sonix SN8F2253B controller and firmware versions
F5/F3:
https://github.com/jmcjm/Bloodless/blob/main/PROTOCOL.md

Its protocol notes report a 72-byte feature report (report ID 0x07) on vendor HID interface 2,
and a button/configuration block at 0x1b00. They describe macro action sequences in that block,
with sequence references from button slots. The report labels several operations as confirmed
on the examined V7/V7M devices; the delay opcode 0x28 is explicitly marked as a hypothesis.

The project also describes macros being retained in the mouse's configuration and provides
examples of button actions referencing stored sequences. This is meaningful evidence that at
least the examined V7/V7M implementation can execute stored macro sequences on-device.

**Scope boundary:** these are V7/V7M observations, not W60 Max observations. The W60 Max
firmware family strings previously found in this repository include P3332A, whereas Bloodless
identifies its examined V7/V7M family as P3305_010. No evidence currently bridges those
firmware families or proves that their memory layouts/opcodes are compatible. Do not copy
V7/V7M opcodes, addresses, report sizes, or sequence encodings into W60 Max tooling.

The Bloodless reverse-engineering guide also warns that its vendor application may
automatically flash newer firmware and overwrite configuration:
https://github.com/jmcjm/Bloodless/blob/main/REVERSE_ENGINEERING.md
That workflow includes unlock/read and write procedures. Those procedures are **not** part of
this project's authorized scope; no such command was sent and none is proposed here.

### 5.3 Interpretation of the supplied XML macro

The supplied XML contains a vendor macro syntax sequence including a 30 ms delay, left-button
down, additional delays, and left-button up. This establishes the macro's authored command
sequence, but the XML alone does not identify:
- whether Bloody7 translates the XML into a device-side sequence or executes any part on the PC;
- the exact device-side bytecode generated for this macro;
- whether the delay command maps to the V7/V7M hypothesized 0x28 action;
- whether W60 Max uses the V7/V7M configuration-block layout;
- whether the mouse firmware exposes a branch/condition based on sensor X/Y deltas.

The official W60 Max Bloody7 compatibility page plus the Bloodless V7/V7M findings justify
investigating the conversion path in Bloody7. They do not yet prove where this particular
XML macro executes on W60 Max. In particular, the XML element `<Software>1</Software>`
is not, by itself, sufficient evidence of host-side or device-side execution.

### 5.4 Consequence for the proposed motion gate

The new evidence raises confidence that the existing Bloody macro feature may have a
device-resident implementation path, because the same Bloody7 software family supports W60
Max and a separate V7/V7M family has documented on-device macro sequences.

However, the key W60 Max-specific questions remain open:
1. What exact macro representation does Bloody7 generate for this W60 Max?
2. Does the W60 Max store that representation in its own configuration memory?
3. Which W60 Max firmware routine consumes the stored macro actions?
4. Where are raw sensor X/Y deltas read, and are they available before the click action is
   dispatched?
5. Can a simple moving/not-moving predicate be evaluated at that point without changing the
   existing macro engine?
6. Can delayed button-down and button-up transitions retain their original order and click
   duration?

Until those questions are answered from W60 Max-specific evidence, implementation remains
**plausible but unproven**. The next safe step is static inspection of the existing Bloody7
software's XML import/conversion path and the already available W60 Max artifacts. Do not run
the vendor updater, send feature reports, unlock memory, write configuration, or flash the
device as part of this read-only phase.

### 5.5 Distinguish Bloody7, WorkShop8, and the supplied XML

The official W60 Max product page identifies its sensor as **MAX BC3332-A 10K** and links the model to Bloody WorkShop8:
https://www.bloody.com/en/product.php/product.php?id=233&pid=10

The official W60 Max software page offers both Bloody WorkShop8 and a Bloody7 upgraded-version download:
https://www.bloody.com/en/Detailed.php?cid=233&rid=1

The official Bloody download page describes WorkShop8 support for wired W60/W70/W72/W90/W95 mice (with listed exclusions):
https://bloody.com/tr/download.php?id=6

Third-party macro documentation distinguishes the older Bloody7 formats:
- `.amc` is described as the main Bloody7 / Oscar Editor macro format.
- `.mgn` is described as a format used by Bloody7 Ultra Core 3.
Source: https://promacro.ru/en/knowledge-base/macro-formats/

A separate WorkShop8 installation guide describes importing macros into WorkShop8 and then loading the selected macro onto a mouse button:
https://promacro.ru/en/instructions/how-to-install-macros-via-bloody-workshop8/

A WorkShop8 macro publisher explicitly describes its `.xml` macro files as being for Bloody WorkShop8, not Bloody7:
https://www.youtube.com/watch?v=-wkdWk6LYxo

**Careful interpretation:** the supplied XML sample should be investigated as a WorkShop8-style macro artifact, rather than assumed to be a Bloody7 `.amc`/`.mgn` file. These sources are third-party descriptions, not a vendor-published formal grammar for the exact XML schema. The XML itself still does not prove whether the application interprets commands on the PC, converts them to device bytecode, or mixes both stages.

### 5.6 New target-specific sensor evidence

The official W60 Max product page specifies the sensor as MAX BC3332-A 10K, CPI range 100–12,000, frame speed 8,000 fps, and tracking speed 250 ips:
https://www.bloody.com/en/product.php/product.php?id=233&pid=10

This narrows the target sensor identity compared with the earlier unknown-sensor status. It does **not** expose the sensor's register interface, firmware driver, motion-delta buffer, or the point at which X/Y deltas become available to button handling. The sensor-to-firmware path remains unmapped.

### 5.7 Updated research conclusion

The best-supported working model is now:
- W60 Max is officially supported by both Bloody7 (upgraded version) and WorkShop8.
- The supplied XML resembles the WorkShop8 macro artifact class described by third-party sources; Bloody7's documented macro formats are different.
- The V7/V7M reverse-engineering results establish on-device macro sequences for that specific family only.
- W60 Max's official sensor is MAX BC3332-A 10K, but its firmware motion-data path is still unknown.

Therefore, the next static-analysis target should be the **WorkShop8 XML import/parser and the W60 Max-specific macro upload/conversion path**, not an assumption that Bloody7 directly parses this XML. If only Bloody7 binaries are available, inspect their AMC/MGN path separately as a compatibility comparison, not as proof of the WorkShop8 XML execution path.

No vendor application was executed, no USB traffic was sent or captured, and no device memory/configuration was read or written during this research. No firmware files or `FW/` paths were modified.
