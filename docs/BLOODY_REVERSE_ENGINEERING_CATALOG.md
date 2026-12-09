# Bloody mouse reverse-engineering and protocol project catalog

**Target:** Bloody W60 Max  
**Reviewed:** 2026-12-09  
**Method:** public repository/source inspection; no project binaries were executed and no mouse was contacted.  
**Purpose:** collect prior art for device identification, firmware analysis, HID protocols, macro formats, and sensor-motion handling.

## Evidence rules

- A project is direct Bloody prior art only when its source or documentation names a Bloody/A4Tech mouse and exposes reverse-engineering findings or a device-protocol implementation.
- A PID list is not proof of a complete protocol.
- A protocol shared by several products is not assumed compatible with W60 Max.
- A macro editor, macro file, device-side interpreter, and host-side macro runner are distinct things. Execution location must be proven.
- License status is independent from technical usefulness. No third-party source code has been copied.
- “Verified on hardware” means the upstream project explicitly reports a physical-device test; this review did not repeat those tests.

## Priority findings for motion-gated macro research

### 1. OpenBlood — A4Tech Bloody A70

Repository: https://github.com/tirlarim/open-blood  
Key source files:
- [README](https://github.com/tirlarim/open-blood/blob/master/README.md)
- [Protocol index](https://github.com/tirlarim/open-blood/blob/master/docs/protocol/README.md)
- [Left Click Programming](https://github.com/tirlarim/open-blood/blob/master/docs/protocol/left-click-programming.md)
- [Full Key Programming](https://github.com/tirlarim/open-blood/blob/master/docs/protocol/full-key-programming.md)
- [Microcontroller analysis](https://github.com/tirlarim/open-blood/blob/master/docs/protocol/microcontroller.md)
- [Device/HID identity](https://github.com/tirlarim/open-blood/blob/master/docs/protocol/device-and-hid.md)
- [Features and verification status](https://github.com/tirlarim/open-blood/blob/master/FEATURES.md)
- [License](https://github.com/tirlarim/open-blood/blob/master/LICENSE.md)

**Device scope and evidence**
- Bloody A70 is the explicitly hardware-tested model.
- Other wired models supported by Bloody WorkShop 8 are described as recognized and having settings read/written through similar records, but not tested on those physical models. Do not extend A70 hardware claims to W60 Max.
- A70 protocol notes identify USB 09da:5575, feature report ID 0x07, 64-byte reports, and a vendor collection whose usage changed across recovery states (ff32:04ec / 04ef).
- A70 MCU is identified as Sonix SN8F22E88B. This is A70 evidence, not W60 Max evidence.
- Firmware 0x13 is analyzed with flash addresses and disassembly evidence.

**Macro and button findings**
- The project documents two separate paths: (1) on-device button-programming records and firmware-interpreted sequences; (2) WorkShop host actions that require the Windows application to remain running.
- On the tested A70, simple stored sequences emit HID key/button events with WorkShop closed. Full Key Programming and Left Click Programming have different table structures and selectors.
- Left Click Programming notes document 1, N, and 3 click modes, compiled sequence references, key/button transitions, delay words, and movement words.
- The notes analyze a firmware movement-lock condition: WorkShop-generated movement words in certain click sequences could set a persistent lock bit and suppress later key presses until restart. The author reports a workaround and physical A70 tests.
- This is **macro-generated pointer movement**, not proof of a gate driven by real sensor X/Y movement.
- Arbitrary Oscar macro compilation is explicitly still incomplete/undocumented in the project's own notes.
- Host-side Mouse Gestures use raw relative X/Y from the physical mouse input device. The documented Linux implementation groups events by SYN_REPORT, distinguishes motion from the trigger click, suppresses gesture displacement from the desktop pointer, and restores an original click on a stationary trigger release. This is a host-side input architecture precedent, not an onboard W60 Max implementation.
- The project also describes host-side AMC macro execution for supported actions, while firmware-dependent actions remain device-side.

**Relevance:** highest value currently found for understanding Bloody's distinction between on-device button sequences and host-side WorkShop actions, and why movement words inside macros are not sensor motion. Its relative-X/Y host input path is also a useful conceptual reference.

**Limits:** A70-specific. No W60 Max macro bytecode, controller, flash map, or dispatcher compatibility is established.

**License:** PolyForm Noncommercial License 1.0.0 (source-available, noncommercial terms; not an OSI-approved permissive license). The repository includes vendor firmware images under A4Tech copyright. Do not copy its code or redistribute firmware images into this project without a separate rights review.

### 2. bloody_a90 — A4Tech Bloody A90

Repository: https://github.com/asukaminato0721/bloody_a90  
Key research files:
- [Protocol notes](https://github.com/asukaminato0721/bloody_a90/blob/master/docs/research/PROTOCOL.md)
- [Macro instruction analysis](https://github.com/asukaminato0721/bloody_a90/blob/master/docs/research/MACROS.md)
- [Gesture runtime analysis](https://github.com/asukaminato0721/bloody_a90/blob/master/docs/research/GESTURE-RUNTIME.md)
- [Firmware 0C comparison](https://github.com/asukaminato0721/bloody_a90/blob/master/docs/research/FIRMWARE-0C.md)
- [P85 comparison](https://github.com/asukaminato0721/bloody_a90/blob/master/docs/research/P85-COMPARISON.md)
- [Research index](https://github.com/asukaminato0721/bloody_a90/blob/master/docs/research/README.md)

**Device scope and evidence**
- Target is Bloody A90. The notes record a unit at USB 09da:fafd, model word 04fd, firmware 07, core 2; a later official update changed the observed identity to 09da:5450 and firmware 0c.
- Protocol notes describe a vendor HID interface, usage page ff32, usage 04fd, report ID 0x07, and 64-byte feature reports.
- The analysis uses Ghidra for the Windows WorkShop binary and SN8 disassembly for firmware. The SN8F2288 instruction set decodes relevant code, but the notes explicitly say this does not establish the exact MCU part number.
- Firmware image and host software are treated as separate analysis targets.

**Macro and motion findings**
- The repository has detailed macro instruction analysis: key-down/up, modifiers, mouse buttons, delays, relative movement, variables, conditions, loops, jumps, and repeat behavior.
- It distinguishes source AMC/XML, compiled device words, and resulting HID events; these are not interchangeable formats.
- The host-side gesture runtime reads physical relative X/Y from the A90's Linux evdev device, merges motion events into frames at SYN_REPORT, and uses raw relative deltas rather than desktop cursor pixels.
- Its host gesture system can suppress gesture movement from the desktop and preserve a stationary trigger click. This is directly relevant as a host-side architectural precedent.
- The project also describes a host macro VM and separate device-side macro/configuration actions. It reads physical key state through a vendor HID status path; that is not the same as reading physical sensor movement.
- The documentation flags some macro movement execution/compatibility as unverified. Do not treat every decoded opcode as proven to execute on hardware.

**Relevance:** high for macro representation, host/device separation, physical relative-motion capture, and event ordering. One of the strongest sources for a host-side motion-gate design.

**Limits:** A90-specific firmware, addresses, model IDs, command semantics, and macro encodings. No W60 Max compatibility is established.

**License:** no explicit license was found in the reviewed repository metadata/files. Treat reuse as not cleared unless the upstream owner adds a license. Read and cite; do not copy code.

### 3. jmcjm/Bloodless — Bloody V7 / V7M

Repository: https://github.com/jmcjm/Bloodless  
Key files: [README](https://github.com/jmcjm/Bloodless), [Protocol](https://github.com/jmcjm/Bloodless/blob/main/PROTOCOL.md), [Reverse engineering notes](https://github.com/jmcjm/Bloodless/blob/main/REVERSE_ENGINEERING.md).

- Scope is specifically the V_P3305_010 family (model value 0x010); the project refuses other model families.
- Documents a 72-byte HID feature report, report ID 0x07, interface 2, usage page 0xFF30, model identification, settings, and configuration structures.
- Protocol notes include stored button/macro sequences with elementary key/button events and delay values.
- Provides Linux configuration tooling and backup-before-mutation behavior.
- Useful for V7/V7M protocol and macro-record comparison, but does not establish W60 Max compatibility or a sensor-motion gate.

**License:** MIT. Reference only; no source copied.

### 4. sprinterz5/bloody-w95-linux — Bloody W95 Max

Repository: https://github.com/sprinterz5/bloody-w95-linux

- Scope: W95 Max, reported USB identity 09da:1434 and firmware naming W95Max_P3332A_578_*.
- Documents a W95-specific HID path, including interface 2, report ID 0x07, 64-byte feature reports, usage page 0xFF33, and model/firmware identification.
- Contains Linux tooling and reverse-engineered settings/RGB protocol notes.
- Also documents potentially destructive bootloader/raw-SPI paths. Those paths are out of scope and must not be executed or ported.
- W95 Max is a sibling P3332A model, not W60 Max. Similar family strings do not prove common firmware layout or commands.

**License:** MIT. Reference only; no source copied.

### 5. C0rn3j/a4tech_bloody_p85_driver — Bloody P85

Repository: https://gitlab.com/C0rn3j/a4tech_bloody_p85_driver  
A later A90 research comparison identifies the reviewed P85 source snapshot as commit 912a769664801aff1c4f26f4c815b35fac4ee9ad.

- Scope: P85; a protocol/configuration driver, not an A90 or W60 Max driver.
- The A90 comparison reports HID feature report 7, interface 2, and 64/72-byte report handling in the P85 source.
- It documents device identification, brightness, runtime sensitivity and persistent sensitivity storage. Its DPI write address/encoding differs from A90's, demonstrating why matching command numbers do not establish matching payload semantics.
- The comparison explicitly says the P85 source has no button/macro configuration API.
- GitLab source was not independently fetched in this review; technical claims are attributed to the A90 project's file-by-file comparison, not represented as a fresh P85 hardware test.

**License:** upstream license was not independently confirmed from accessible source during this review. Do not reuse code until verified.

### 6. maxmati/a4tech-bloody-linux-driver — older wired Bloody models, including V8/V8M

Repository: https://github.com/maxmati/a4tech-bloody-linux-driver  
Key files: [Mouse.h](https://github.com/maxmati/a4tech-bloody-linux-driver/blob/master/Mouse.h), [Mouse.cpp](https://github.com/maxmati/a4tech-bloody-linux-driver/blob/master/Mouse.cpp), [README](https://github.com/maxmati/a4tech-bloody-linux-driver/blob/master/README.md).

- PID table lists older devices including V5, V7, V8, V8M, R-series, J95S, RT5, A7 and A9 under VID 0x09da.
- V8 is listed as PID 0x11f5; V8M as 0x1094. These are project mappings, not a universal PID guarantee across revisions.
- Actual utility is limited to backlight-level get/set. It does not implement sensor X/Y, button events, macro storage, macro interpretation, or macro dispatch.
- Function named readFromMouse first sends a control OUT request and then performs a control IN read. It is not a passive read-only operation. Do not run it as a passive probe or transplant its USB writes.

**License:** GPL-3.0. No source copied.

### 7. OpenRGB — Bloody RGB controller

Repository: https://github.com/CalcProgrammer1/OpenRGB  
Key files:
- [Device detection](https://github.com/CalcProgrammer1/OpenRGB/blob/master/Controllers/A4TechController/BloodyMouseController/BloodyMouseControllerDetect.cpp)
- [HID controller](https://github.com/CalcProgrammer1/OpenRGB/blob/master/Controllers/A4TechController/BloodyMouseController/BloodyMouseController.cpp)
- [LED mapping](https://github.com/CalcProgrammer1/OpenRGB/blob/master/Controllers/A4TechController/BloodyMouseController/RGBController_BloodyMouse.cpp)

- Detector names Bloody W60 Pro, W70 Max, W90 Max, W90 Pro and MP 50RS.
- Uses vendor ID 0x09DA, interface 2, and product-specific usage pages/usages. Source identifies W60 Pro/W70 Max/W90 Max/W90 Pro with usage page 0xFF33; MP 50RS has a different collection.
- Controller sends feature reports for LED initialization and direct per-LED RGB values (command family beginning 07 03 06).
- RGB-control implementation only, not a full settings or macro protocol. It does not read sensor motion or implement macro dispatch.
- W60 Pro is not W60 Max. Do not transfer its PID, usage, or RGB commands to W60 Max without direct identity evidence.

**License:** GPL-2.0-or-later. Reference only; no source copied.

### 8. OpenMouse mouse-protocol — A4Tech/Bloody R36 Ultra

Repository: https://github.com/OpenMouse-Project/mouse-protocol  
Key files: [A4Tech protocol codec](https://github.com/OpenMouse-Project/mouse-protocol/tree/main/src/a4tech), [R36 Ultra protocol notes](https://github.com/OpenMouse-Project/mouse-protocol/blob/main/docs/a4tech-r36-ultra.md), [Bloody protocol implementation](https://github.com/OpenMouse-Project/mouse-protocol/tree/main/src/bloody).

- Explicitly verified model is R36 Ultra 2.4 GHz receiver, USB 09da:fa38, family 0x0438, firmware 0x15.
- Measured configuration interface uses report ID 0x07, 64-byte feature reports, usage page 0xFF32; DPI and polling-rate writes were read back on R36 Ultra.
- Repository contains a separate Bloody/W70 Max codec area, but top-level protocol support list names R36 Ultra as the only A4Tech model with a verified driver. Treat other code paths as unverified until their own hardware evidence is documented.
- Does not implement macro editing, macro execution, or sensor-motion reading.

**License:** AGPL-3.0-or-later. No source copied.

### 9. Fan4Metal/mouse_tray — Bloody SG5 Pro 8K receiver battery protocol

Repository: https://github.com/Fan4Metal/mouse_tray  
Relevant source: [README and protocol provenance](https://github.com/Fan4Metal/mouse_tray).

- Lists A4Tech Bloody SG5 Pro (8K dongle) as a supported battery-monitoring target.
- README says protocol was reverse-engineered from a USB capture contributed by a user in issue #5.
- Narrow receiver/battery telemetry, not a full mouse configuration or macro protocol.
- No sensor/macro execution path is implemented.

**License:** check current repository license before reuse; no code copied.

### 10. emilmelnikov/a4tech-bloody-backlight-level — derivative utility

Repository: https://github.com/emilmelnikov/a4tech-bloody-backlight-level

- README explicitly credits maxmati's project as the original reverse-engineering source.
- C backlight utility with a systemd unit; not an independent protocol investigation.
- README directs further protocol work to the P85 GitLab project.
- Count it as a derivative implementation, not a separate independent discovery.

**License:** inspect current repository license before reuse; no code copied.

### 11. BoranCanOzel/Bloody-AMC-Sens-Converter — AMC file transformation

Repository: https://github.com/BoranCanOzel/Bloody-AMC-Sens-Converter

- README says it reads .amc files and scales X/Y movement commands by a multiplier.
- Useful evidence that AMC files can contain movement commands, but it does not document the binary device protocol, device macro interpreter, or a validated W60 Max execution path.
- README gives no explicit license in the reviewed root; reuse is not cleared.

**Relevance:** macro-file tooling only; not a device reverse-engineering project.

### 12. Vakarux12/bloody-sn8encode-re — unverified source lead

Claimed repository URL: https://github.com/Vakarux12/bloody-sn8encode-re

- Search indexes describe it as Bloody7 HID configuration tooling plus structural analysis of the .sn8encode5 Sonix firmware cipher.
- Direct GitHub repository/API access returned 404 during this review, so its current source, README, license, branches, and findings could not be independently inspected.
- Earlier cached references described firmware-unit extraction and cipher analysis, but cache text is not sufficient evidence to rely on algorithms or license.
- Keep it as a lead only. The candidate W60 Max XOR transform in this repository was independently derived from the four supplied W60 Max files and is not sourced from this unavailable project.

**License/status:** unavailable for verification. No code or algorithm copied.

## Supporting tools and adjacent work (not Bloody-specific reverse-engineering projects)

### Sonix SN8 disassemblers

- [vpelletier/dissn8](https://github.com/vpelletier/dissn8): public SN8F2288 disassembler/assembler tooling, GPL-2.0. Used as a tool in related Sonix firmware analysis; it is not a Bloody mouse project and does not identify the W60 Max MCU.
- [Marisa-Chan/sn8dis](https://github.com/Marisa-Chan/sn8dis): SN8 disassembly tool referenced by A90 research. Tool support only; not evidence about W60 Max hardware.

### Generic architecture comparators

- [CRDRAKO 54H firmware analysis](https://github.com/8e9nQxe/Wireless-Mouse-Firmware-Reverse-Engineering): non-Bloody mouse; describes separated sensor-motion, button-dispatch and macro paths. Architecture reference only.
- [Attack Shark X3](https://github.com/prodmutant/Attack-Shark-X3): non-Bloody mouse; useful host-vs-device macro distinction only.
- [Gloryctl](https://github.com/sammko/gloryctl): Glorious mouse protocol, useful ordered Up/Down and delay model only.
- ZMK is keyboard firmware, not a Bloody mouse project; general event-dispatch concepts only.

## Findings relevant to the W60 Max motion-gated macro

1. **Best concrete sensor-motion precedents are host-side, not firmware-side.** A90 and A70 OpenBlood research describe reading physical relative X/Y from Linux input devices and grouping events. This proves a host can observe relative motion independently of desktop cursor pixels on those Linux systems. It does not prove Windows Raw Input integration or a W60 Max-specific sensor path.
2. **Bloody has on-device macro execution on some tested models.** A70 OpenBlood tests show stored sequences emit HID events with WorkShop closed; Bloodless documents stored sequences for V7/V7M. Device-side gating is a plausible research target, but no source maps the W60 Max macro dispatcher.
3. **Bloody also has host-side actions.** OpenBlood distinguishes host-only WorkShop actions from flash-resident sequences. A90 likewise separates host gesture/macro runtime from firmware-dependent actions. The W60 Max WorkShop8 import/apply path must be traced rather than assumed.
4. **Macro movement instructions are not physical sensor movement.** A70 sequence words that move the pointer are interpreter commands. They cannot proxy sensor-originated X/Y.
5. **Sibling firmware families differ materially.** Sources show differences in usage pages, report lengths, device IDs, firmware families, flash layouts, and model-specific encoders. Never copy a PID, opcode, memory address, checksum, or macro encoding to W60 Max without direct evidence.

## Coverage and limitations

This is the set of public, discoverable projects found and inspected in this research pass. It is not a guarantee that no private, deleted, unindexed, or non-GitHub project exists. Search coverage includes GitHub and GitLab references surfaced by public source links. Update the catalog when new source repositories, captures, or model-specific writeups are found.

No third-party code has been copied. This catalog is research metadata and links only. Firmware images distributed by upstream projects remain subject to their original copyright and license terms.


## 13. High-relevance lineage reference — A60cir / Bloody7 / Sonix SN8 / P3332A

Repository lead: https://githubhelp.com/Vakarux12/bloody-sn8encode-re  
Claimed upstream repository: https://github.com/Vakarux12/bloody-sn8encode-re

A cached public README describes an A60cir/Acir2 target (09da:72e7) with Sonix SN8 MCU and P3332A sensor, plus reverse engineering of Bloody7 HID configuration, Bloody7 macro/config file encryption, and .sn8encode5 firmware containers. It claims findings generalize across Bloody7 models and reports 287 firmware images decoded. Direct GitHub API/raw source currently returns 404, so treat all project-specific technical details as cached README claims, not independently verified source evidence. License is unknown.

Why this matters to W60 Max: official Bloody documentation identifies W60 Max's sensor as MAX BC3332-A; the user's supplied W60 Max firmware filenames contain P3332A. This makes A60cir one of the closest known lineage-adjacent RE references. The shared sensor designation and Bloody software family make its methodology highly relevant. They do not establish same MCU, same firmware container, same HID protocol or same macro interpreter.

Cross-check: OpenBlood independently documents WorkShop's 62 wired firmware-family identifiers and 3 Sonix controller variants; only A70/SN8F22E88B was physically checked by that project. This supports broad shared WorkShop configuration conventions while warning against assuming a single MCU.

No code or cipher implementation copied. Do not port A60cir .sn8encode5 AES, HID opcodes, addresses or bytecode to W60 Max without direct evidence.
