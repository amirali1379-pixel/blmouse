# Motion-gated existing macro — W60 Max feasibility and fix plan

**Target:** Bloody W60 Max  
**Branch reviewed:** `fix/handoff-and-firmware-validation`  
**Date:** 2026-12-09  
**Scope:** read-only research and documentation; no firmware or device writes  
**Primary behavior:** run the mouse's already-configured macro only when the physical sensor has recently reported movement; otherwise pass through a normal click.

## 1. Executive conclusion

The feature is **technically plausible**, but not yet proven implementable inside the W60 Max firmware. The most useful Bloody-specific prior art is now cataloged in [BLOODY_REVERSE_ENGINEERING_CATALOG.md](BLOODY_REVERSE_ENGINEERING_CATALOG.md). OpenBlood (A70) and bloody_a90 (A90) both document host-side capture of physical relative X/Y input; OpenBlood also documents on-device macro sequences and separate host-only WorkShop actions. Bloodless documents stored V7/V7M button sequences. These findings establish that both host-side and device-side execution paths exist in different Bloody models, but they do not establish W60 Max behavior. CRDRAKO remains a non-Bloody firmware architecture comparator; Attack Shark X3 and Gloryctl remain generic macro architecture comparators.

None of these projects is the W60 Max. Their addresses, opcodes, report sizes, macro encodings, sensor drivers, and firmware routines must not be copied into this target.

The safest target design is a **small gate around the existing macro trigger**, not a new macro engine:

- A sensor-motion event updates a recent-motion timestamp/state.
- At the existing macro trigger, the gate checks that state.
- If recent motion exists, invoke the existing macro exactly as configured, preserving its own Delay steps.
- If no recent motion exists, bypass the macro and deliver one ordinary click.
- The gate does not rewrite the macro sequence, add a second delay, estimate speed, calculate acceleration, or introduce movement curves.

A short recent-motion window is necessary because the sensor sample and button event are not guaranteed to be processed in the same instant. Its duration must be derived from measured polling/event timing, not guessed.

## 2. Exact requested behavior and non-goals

### Required behavior

1. Use **real relative sensor motion** (nonzero X or Y delta), not Windows cursor displacement.
2. Treat the mouse as moving while a recent valid motion sample remains inside a bounded time window.
3. On a click while moving, let the existing macro execute unchanged.
4. On a click while stationary, bypass the macro and send the normal click once.
5. When motion expires, return to stationary behavior automatically.
6. Preserve button-down/button-up order and the original click semantics. Do not lose a short click or emit duplicate clicks.
7. Keep the macro's existing user-authored Delay commands intact.

### Explicit non-goals

- No new macro language or macro engine.
- No speed/acceleration/trajectory classification.
- No additional delay outside the macro's existing Delay steps.
- No Windows cursor-position or `WM_MOUSEMOVE` heuristic.
- No claims about anti-cheat detection or non-detection.

## 3. What the W60 Max repository actually establishes

The current branch contains:
- Four W60 Max firmware-container files, each 60,336 bytes, and reproducible decoded-byte observations.
- A candidate repeating XOR transform, but no established complete container specification.
- A vector-like stack/reset pair, but no confirmed MCU, instruction set, or flash/load base.
- Vendor binaries including `BloodyWorkShop8.exe` and two DLLs, with hashes recorded.
- A vendor string `SeriesW60Max`, firmware naming string `V_P3332A_%.3X_%d`, and MCU-family strings that do not independently identify the W60 Max controller.
- An official product-page reference to the MAX BC3332-A 10K sensor.
- Official support listings for both Bloody WorkShop8 and an upgraded Bloody7 version.

The branch does **not** currently establish:
- W60 Max USB PID or HID report descriptors.
- W60 Max-specific vendor protocol or macro bytecode.
- Whether the supplied WorkShop8-style XML is executed on the PC, converted and uploaded, or split between host and device.
- The actual W60 Max sensor X/Y acquisition routine.
- The W60 Max button event / macro dispatch routine.
- The W60 Max macro interpreter or report scheduler.
- A verified MCU architecture, memory map, or safe firmware modification route.

The existing Python tests validate parsers, hashes, and format heuristics. They do not execute the firmware, emulate the sensor, or validate click timing on hardware.

See also [CLICK_DELAY_FEASIBILITY.md](CLICK_DELAY_FEASIBILITY.md), [FIRMWARE_FORMAT.md](FIRMWARE_FORMAT.md), [DEVICE_IDENTIFICATION.md](DEVICE_IDENTIFICATION.md), and [USB_HID_PROTOCOL.md](USB_HID_PROTOCOL.md).

## 4. Comparable projects — what transfers and what does not

### 4.1 CRDRAKO 54H — strongest firmware architecture reference

Source: https://github.com/8e9nQxe/Wireless-Mouse-Firmware-Reverse-Engineering/blob/main/CRDRAKO/CRDRAKO_54H_mouse_firmware_arch_analysis_en.md

The published analysis describes:
- A sensor path from motion-sample decode through `sensor_irq_thread` and `sensor_motion_callback`.
- The callback accumulating relative `dx/dy` and forwarding or retaining motion depending on transport readiness.
- Separate button-edge aggregation and control-event dispatch paths.
- A distinct macro service/thread and a macro-slot storage table with allocated storage pages and chunked macro data operations.

**Why it helps:** it demonstrates a realistic firmware architecture in which sensor motion, button events, transport/reporting, and macro execution can be separately identified. It gives us a good model for the functions and boundaries to look for in W60 Max.

**What it does not prove:** the report does not establish that CRDRAKO has the exact requested motion-conditioned macro feature. It does not identify W60 Max functions, MCU, addresses, protocol, or macro format. The repository's license status was not confirmed during this review; do not copy code from it.

### 4.2 Attack Shark X3 — strongest reference for host-vs-device macro separation

Sources:
- https://github.com/prodmutant/Attack-Shark-X3
- https://github.com/prodmutant/Attack-Shark-X3/blob/main/docs/FINDINGS.md
- https://github.com/prodmutant/Attack-Shark-X3/blob/main/attackshark/macro.py

The project documents two execution targets:
- Device-side macros are uploaded to the mouse firmware and, on that specific device, support a restricted keyboard-event representation.
- Macros that need mouse movement are executed host-side because the examined device macro representation cannot store movement events.
- Its macro model represents events on a timeline and chooses a target according to what that firmware can represent.

**Why it helps:** this is the key warning for Bloody. Seeing a Macro page or a macro upload operation does not prove that every macro is executed inside the mouse. We must trace the actual WorkShop8 conversion/upload path and confirm where the click/macro is executed.

**What it does not prove:** Attack Shark's two-byte device event format, report IDs, slot behavior, and host runner are specific to that product. None may be transplanted to Bloody. The repository is MIT licensed; no code was copied.

### 4.3 Gloryctl — useful reference for event ordering and delay representation

Source: https://github.com/sammko/gloryctl

The reverse-engineered Glorious mouse protocol describes macros as ordered Up/Down events with per-event millisecond delays, stored in macro banks and bound to buttons.

**Why it helps:** it is a useful conceptual example for preserving event order, release transitions, and delays when a macro is invoked.

**What it does not prove:** it does not document sensor-motion gating, and its event structure and protocol are Glorious-specific. The repository is MIT licensed; no code was copied.

### 4.4 ZMK and other open firmware

ZMK's event/behavior architecture is a general reference for dispatching input events, but it is keyboard firmware rather than a Bloody mouse implementation. It is not a direct source of code for this target.

### 4.5 Bloody V8 Linux driver — useful USB identity clue, not a macro implementation

Source: https://github.com/maxmati/a4tech-bloody-linux-driver

This public C++/libusb project explicitly lists:
- VID `0x09DA`.
- Bloody V8 PID `0x11F5`.
- Bloody V8M PID `0x1094`.
- A 14-entry compatible-PID array containing those two entries.

Its `Mouse.cpp` maps those PIDs to the labels “Bloody V8” and “Bloody V8M”. This establishes that these identifiers were used by this project for devices it labels V8 and V8M. It does **not** establish that either PID belongs to the W60 Max, nor that all V8/V8M revisions use the same PID.

The README describes the project as a Linux utility for setting the backlight level. The public source exposes device enumeration, device selection, `setBackLightLevel`, and `getBackLightLevel`; it does not expose sensor-relative X/Y input, button-edge processing, macro storage, a macro interpreter, or macro dispatch. Therefore it is not an implementation source for motion-gated macros.

**Protocol/safety observation:** the source uses a 72-byte control-transfer buffer and labels its backlight command with magic `0x07`, opcode `0x11`, and read/write flag values `0x00` / `0x80`. Its `writeToMouse` helper issues a USB control OUT transfer. More importantly, `readFromMouse` first calls `writeToMouse` with a request and only then issues a control IN transfer. Consequently, even the helper named “read” is not a passive-read-only operation. Do not run this utility, invoke these helpers, replay its reports, or transplant its USB calls into this project.

**Usefulness for this investigation:** retain the V8/V8M PID values as sibling-model research leads only. If a physical W60 Max is later passively enumerated, compare its actual VID/PID and descriptors against this reference; do not infer identity from a product name or P3332A string. The project's GPL-3.0 license is recorded for provenance; no source code was copied.

### 4.6 OpenBlood — Bloody A70: on-device sequence vs host action

Source: https://github.com/tirlarim/open-blood  
Detailed source map: [Bloody reverse-engineering catalog](BLOODY_REVERSE_ENGINEERING_CATALOG.md).

The A70 project reports physical-device tests of stored button sequences that emit HID events with WorkShop closed. It separately documents WorkShop actions (for example, gesture and desktop actions) that stop working when the host application closes. This is direct evidence that one Bloody product can have both device-side button sequence execution and host-side action execution.

The A70 Left Click Programming analysis also disassembles a movement-related sequence handler. The documented movement words are instructions emitted by the macro interpreter; they are not sensor X/Y samples. The reported movement-lock behavior therefore must not be mistaken for physical-motion gating.

The same project describes Linux host-side gesture input from raw relative X/Y, frame-grouped by SYN_REPORT, with the trigger click preserved when no movement occurs. This is a valuable host architecture precedent, but it is not Windows Raw Input evidence and not W60 Max firmware evidence.

The project is A70-specific and uses PolyForm Noncommercial License 1.0.0. No code or firmware image was copied.

### 4.7 bloody_a90 — Bloody A90: macro format and raw movement path

Source: https://github.com/asukaminato0721/bloody_a90  
Detailed source map: [Bloody reverse-engineering catalog](BLOODY_REVERSE_ENGINEERING_CATALOG.md).

The A90 research documents a macro instruction set and distinguishes source AMC/XML, compiled device words, and resulting HID reports. It also documents a Linux host gesture runtime that reads physical evdev relative X/Y and uses raw deltas rather than desktop cursor coordinates. This is the closest discovered host-side precedent for the requested physical-motion condition.

Important boundaries:
- A90 USB identities, firmware revisions, addresses, opcodes, and instruction encodings are A90-specific.
- The notes explicitly leave some macro movement execution/compatibility unverified.
- The A90 repository has no explicit license in the reviewed files; do not copy its code.

### 4.8 Bloodless — V7/V7M stored button sequences

Source: https://github.com/jmcjm/Bloodless  
The V7/V7M project documents stored button sequences and elementary key/button actions with delays, but its own model check refuses non-V_P3305_010 families. It is useful for understanding that Bloody firmware can store and execute button actions on some product families, not for importing its report sizes, usage page, model IDs, or sequence encoding into W60 Max.

## 5. Proposed minimal architecture

The gate should be placed at the **existing macro invocation decision point**, after the physical button event is identified but before the existing macro is started.

```text
Sensor reports relative dx/dy
          |
          v
  update last_motion_time
          |
          |                         Physical button event
          |                                  |
          v                                  v
  recent_motion(now) ----------------> existing macro trigger
                                             |
                              +--------------+--------------+
                              |                             |
                         moving=true                  moving=false
                              |                             |
                              v                             v
                    existing macro runner             normal click path
                    (unchanged sequence)              (exactly once)
                              |
                              v
                    existing Delay steps
                    (unchanged)
```

A minimal state model is:

```text
on_sensor_sample(dx, dy, now):
    if dx != 0 or dy != 0:
        last_motion_time = now

is_moving(now):
    return last_motion_time is valid
       and now - last_motion_time <= measured_motion_window

on_existing_macro_trigger(button, now):
    if is_moving(now):
        invoke_existing_macro(button)   # no macro edits
    else:
        emit_normal_click_once(button)
```

This is pseudocode only, not a claim that these functions already exist in W60 Max.

### Why a timestamp/window is needed

Checking only whether the current sensor sample has nonzero `dx/dy` at the exact instant of the click can miss motion: the most recent sensor sample may have arrived just before the button event. A recent-motion timestamp bridges that scheduling gap without introducing speed or acceleration logic.

The window must be measured against the real sensor polling cadence and the button-event dispatch latency. It must also be long enough to tolerate normal event ordering but short enough that a click after the mouse has stopped is classified stationary. Do not pick a numeric value until those timings are observed.

### Click and macro event correctness

- The stationary bypass must produce the original click exactly once.
- The moving path must not also leak the original click if the existing macro replaces it.
- If the macro engine owns both press and release, the gate must not independently emit a second release.
- If the firmware delays or schedules button transitions, preserve their order and do not let a release overtake its corresponding press.
- Rapid repeated clicks, long holds, multiple buttons, and a release arriving before a pending event must be handled according to the existing engine's semantics.
- Do not change the macro's stored delay values or add a separate delay in the gate.

## 6. Two implementation paths — choose only after proving where the macro runs

### Path A — macro executes inside W60 Max firmware

This is the preferred path if the requirement is that the behavior live inside the mouse.

Required code locations to identify statically:
1. Sensor sample decode / X-Y delta production.
2. Motion callback or the earliest common point where valid relative deltas are available.
3. Physical button-edge detection and aggregation.
4. Macro trigger selection / macro dispatcher.
5. Macro interpreter and its existing timer/delay handling.
6. HID report scheduler for button press/release output.

Implementation concept: update the recent-motion state from the sensor path, then consult it at the macro dispatch point. Keep the macro interpreter unchanged.

**Blocker:** none of those W60 Max routines has been mapped in the current repository. No firmware patch should be attempted until architecture, load address, and control flow are established.

### Path B — macro executes in Bloody's Windows application

If static evidence shows the macro is host-side, the gate belongs in the existing host macro trigger path, not in the mouse firmware.

The host application would need to:
- read relative motion for the specific Bloody device (for example, a per-device Raw Input stream);
- timestamp nonzero relative X/Y deltas using a monotonic clock;
- apply the same recent-motion boolean at the existing macro trigger;
- bypass the macro and forward one ordinary click when stationary.

This path would require an existing or newly available host application source/integration point. The current repository does not contain the WorkShop8 application source, and the current branch does not yet prove that WorkShop8 uses a host macro runner for this XML.

A host-side prototype can validate the gate policy, but it is **not equivalent** to an onboard firmware feature.

### Hybrid path

If WorkShop8 uploads a macro but also handles some trigger logic on the PC, identify the exact boundary first. Do not assume the XML's `<Software>` field determines execution location by itself.

## 7. Bloody-specific investigation plan — ordered gates

### Gate 1 — identify the actual macro pipeline

- Treat the supplied XML as a WorkShop8-style artifact pending formal schema confirmation; do not treat it as a Bloody7 `.amc` or `.mgn` file.
- Statically inspect the existing WorkShop8 executable and resources for XML parsing, macro compilation, macro upload, button binding, and host-side playback paths.
- Compare Bloody7 only as a separate compatibility path because official W60 Max support for Bloody7 does not prove that WorkShop8 and Bloody7 use the same macro representation.
- Record which parts of the macro are serialized to the device and which are executed on the PC.
- Do not run the updater, send feature reports, replay captures, or change device configuration during this gate.

**Pass condition:** evidence identifies the trigger path and whether the macro interpreter is device-side, host-side, or hybrid.

### Gate 2 — establish W60 Max hardware and USB identity

- Passively capture standard USB enumeration descriptors: VID, PID, interfaces, endpoints, and HID report descriptors.
- Keep standard descriptor requests separate from vendor feature reports.
- Identify the controller from a clear PCB/chip marking or an independent authoritative source.
- Preserve captures and hashes.

**Pass condition:** exact target identity and descriptor structure are documented from the physical W60 Max, not inferred from V7/W95.

### Gate 3 — establish firmware architecture and address map

- Confirm the actual MCU and instruction set independently.
- Establish the firmware load/base address from corroborated evidence.
- Revisit the decoded image only after those are known.
- Produce a static disassembly with correct architecture and address mapping.
- Trace call/data references to the sensor path, button path, macro dispatcher, macro interpreter, and report scheduler.

**Pass condition:** the proposed insertion point is identified in W60 Max-specific control flow, not guessed from another mouse.

### Gate 4 — prove the gate policy offline

Before touching device behavior, implement a small host-independent state-machine model and tests for:
- no motion ever observed -> stationary;
- nonzero X-only motion -> moving;
- nonzero Y-only motion -> moving;
- zero deltas/noise-free sample -> no state refresh;
- click just inside the measured window -> macro route;
- click just outside the window -> normal-click route;
- motion stops -> stationary after expiry;
- rapid clicks and simultaneous buttons;
- press/release ordering and exactly-once behavior;
- existing macro Delay sequence remains byte-for-byte / semantically unchanged.

The test model should use injected timestamps; do not use sleeps or timing-flaky tests.

### Gate 5 — implementation review

Only after Gates 1–4 pass:
- write a separate design for the exact host or firmware path;
- prove the original click path and macro path are mutually exclusive for one physical click;
- preserve a disabled/bypass mode that matches original behavior;
- define recovery and rollback before any firmware modification;
- obtain separate authorization for any device-writing or flashing operation.

## 8. Validation matrix for the eventual fix

| Physical input | Recent sensor motion? | Expected route | Required assertion |
|---|---:|---|---|
| Click while resting | No | Normal click | One normal click; no macro |
| Click during X motion | Yes | Existing macro | Macro once; configured Delay unchanged |
| Click during Y motion | Yes | Existing macro | Same as X motion |
| Click after motion window expires | No | Normal click | No stale macro trigger |
| Zero-delta sensor sample | No new motion | No refresh | Does not falsely keep moving active |
| Rapid click sequence while moving | Yes | Existing macro policy | No duplicate or reordered events |
| Rapid click sequence while stationary | No | Normal click | No lost/duplicated click |
| Short press/release | Either | Selected route | Release never overtakes or erases press |
| Feature disabled | Irrelevant | Original behavior | Byte/behavior-compatible bypass |

Hardware validation, if later authorized, must record raw input timestamps and output report timestamps. A passing offline state-machine test is not proof of firmware timing.

## 9. Current blockers and evidence status

| Item | Status | Consequence |
|---|---|---|
| Official W60 Max support in WorkShop8 and upgraded Bloody7 | Documented by official Bloody pages in the existing feasibility report | Supports investigating both software paths |
| W60 Max sensor model MAX BC3332-A 10K | Official product-page evidence recorded in existing report | Narrows sensor identity, but not driver internals |
| V7/V7M on-device macro implementation | Documented by Bloodless for its P3305_010 family | Strong sibling evidence only; not W60 Max proof |
| Sensor and macro paths separated in a mouse firmware | Documented in CRDRAKO 54H analysis | Useful architecture pattern only |
| Host-vs-device macro distinction | Documented in Attack Shark X3 | Shows why macro execution location must be proven |
| Ordered macro events with per-event delay | Documented in Gloryctl | Conceptual reference only |
| W60 Max macro bytecode / upload representation | Unknown | Cannot yet patch or generate a compatible macro |
| W60 Max sensor X/Y routine | Unknown | Cannot yet implement a device-side motion state |
| W60 Max macro dispatch location | Unknown | Cannot yet place the gate |
| W60 Max MCU and flash/load address | Unknown | Cannot safely disassemble or patch |
| W60 Max USB PID / descriptors | Unknown | Cannot claim sibling protocol compatibility |

## 10. Source and reuse record

- CRDRAKO 54H architecture report: documentation reference only; repository license was not confirmed in this review; no code copied.
- Attack Shark X3: MIT; architecture and findings consulted; no code copied.
- Gloryctl: MIT; event-model reference only; no code copied.
- Bloodless: MIT; V7/V7M protocol reference already recorded in [RESEARCH_SOURCES.md](RESEARCH_SOURCES.md); no code copied.
- Official Bloody W60 Max product/software pages and third-party WorkShop8 format references are listed in [CLICK_DELAY_FEASIBILITY.md](CLICK_DELAY_FEASIBILITY.md).

No third-party source code was copied into this project.

## 11. Scope and safety record

This document is research and design only. It adds no USB sender, HID feature-report writer, device configuration writer, unlock, SPI, bootloader, firmware flasher, or firmware patch. It does not modify anything under `FW/`.

Do not infer that a feature is safe or supported merely because a sibling mouse has a similar macro editor. Do not make anti-cheat detection claims.


## 12. Continued comparative research — 2026-12-09

The first follow-up pass inspected the upstream A70 and A90 research documents and source, not just their README summaries.

### A70 — device-side sequence evidence and host-side motion evidence

OpenBlood's `docs/protocol/left-click-programming.md` reports physical A70 tests where stored button sequences emitted HID button events while WorkShop was closed. Its `full-key-programming.md` separates stored button-table sequences from host-handled profile/application actions. The A70 host gesture path separately reads raw relative X/Y from the physical input device and groups motion by `SYN_REPORT`. This establishes both device-side and host-side execution paths on that A70; it does not identify the W60 Max path.

### A90 — source compiler, firmware dispatch, and signal separation

The A90 `docs/research/MACROS.md` documents source macro text, compiled instruction words and firmware dispatch. Importantly, the document explicitly says actual macro execution on the mouse remains untested. The A90 `docs/research/GESTURE-RUNTIME.md` and `src/linux_input.rs` use physical relative X/Y from the separate evdev input interface. Its `src/vendor_input.rs` parser treats vendor report `07 01` as button bits, wheel, profile and sensitivity state; it does not decode physical X/Y.

**New engineering consequence:** a vendor HID button/status notification must not be treated as the physical sensor-motion stream. The physical relative motion source and the macro trigger source must be mapped independently. This is now an explicit P3 requirement in [REVERSE_ENGINEERING_ROADMAP.md](REVERSE_ENGINEERING_ROADMAP.md).

### W60 Max firmware architecture caution

The current decoded W60 Max vector-like values are SP `0x200003E0` and reset `0x000780F5`; the payload is `0xEBB0` bytes, so the reset target is outside the payload's simple zero-based range. The current Cortex-M classification is heuristic and the image load/base mapping is unresolved. The `SN8` naming in existing helper identifiers and the A60cir P3332A/SN8 lead do not establish that W60 Max is a Sonix SN8 device. Confirm the architecture and address mapping before disassembly claims or function labels are trusted.

### Updated research sequence

1. Trace WorkShop8 macro import → compile → bind → upload/host dispatch → trigger → execution.
2. Establish W60 Max MCU/instruction set and image base mapping.
3. Trace physical sensor X/Y acquisition separately from physical button edges and macro-generated movement.
4. Map W60 Max HID/configuration boundaries.
5. Compare container and macro formats only after positive format identity evidence.

No binary was executed, no mouse was contacted, no USB traffic was sent, no device/firmware writes were performed, and `FW/` remains unchanged.


## 13. WorkShop8 executable — initial static result

The exact `BloodyWorkShop8.exe` in the branch was parsed statically. Its pinned repository SHA-256 is `ecc019f4470977ae47e7145ef4a1296f1a0435ed1d310a0c4f763a1441ab9ae1`. PE metadata identifies a 32-bit I386 / PE32 executable with nine sections. The import table includes `HidD_GetFeature`, `HidD_SetFeature`, `HidP_GetCaps`, and host input APIs including `SetWindowsHookExW`, `GetCursorPos`, `GetAsyncKeyState`, `SendInput`, and `mouse_event`.

Macro-related metadata includes `TdbAccountMacrosProcessor`, `TdbMacroFileListingThread`, `TmacroeditRecordForm`, `TmacroeditStatementForm`, `TtabMacroEdit3`, delay-related class names, and suffix strings `.amc` / `.amc2`. This establishes macro editor/file-listing and delay UI/data structures plus HID and host-input subsystems in the same executable. It does not yet establish a call path between them or where the W60 Max macro executes.

The global hook and cursor APIs are a lead for WorkShop's host-side gesture subsystem; they must not be mistaken for proof of a per-device physical sensor X/Y feed. The exact macro trigger and serialization path remain the P1 blocker. The static parser and tests are documented in [REVERSE_ENGINEERING_ROADMAP.md](REVERSE_ENGINEERING_ROADMAP.md).
