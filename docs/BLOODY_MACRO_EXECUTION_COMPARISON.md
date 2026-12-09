# Bloody family macro execution comparison

**Reviewed:** 2026-12-09  
**Scope:** A70, A90, V7/V7M and the WorkShop 8 software family  
**Method:** read-only inspection of upstream research documents and source notes. No vendor binary was executed, no mouse was contacted, and no USB traffic or device writes were performed.

## Executive result

The evidence now supports a more precise family-level model:

- Bloody products demonstrably use **both device-side stored sequences and host-side WorkShop actions**, but the split is model- and feature-dependent.
- A70 provides the strongest direct hardware evidence for device-side execution of stored button sequences with WorkShop closed.
- A70 also provides direct evidence that other WorkShop actions are host-dependent and stop working when WorkShop closes, even when the button assignment remains stored.
- A90 has a detailed source/firmware-derived macro compiler and dispatch map, but its own research explicitly says mouse macro execution has not been tested. Its Linux gesture runtime is host-side and reads physical relative X/Y from a separate evdev interface.
- V7/V7M research documents a stored macro/sequence region and button-table references on the specific `V_P3305_010` family, including two physical units and several firmware revisions. It does not establish that its complete macro runtime is interchangeable with A70/A90.
- Repeated instruction words such as `21xx`, `20xx`, `25xx`, `24xx`, and `28xx` are a useful cross-project lead. Similar numeric words are not, by themselves, proof of one shared interpreter or identical timing semantics.

## Evidence matrix

| Model/project | Macro representation and trigger | Execution evidence | Motion/input evidence | Classification |
|---|---|---|---|---|
| A70 / OpenBlood | WorkShop uploads stored records; button/profile tables reference sequences terminated by `262f` | Physical A70 emitted programmed click/key sequences with WorkShop closed | Host gesture code reads physical relative X/Y from the physical input device | Device-side sequence execution: hardware-reported. Host gestures: source and runtime behavior documented |
| A90 / bloody_a90 | Source text is compiled to words; button table stores press/release actions and macro references; firmware routine dispatches references | Firmware dispatch and compiler are source/disassembly-derived; project explicitly says mouse macro execution remains untested | Host gesture runtime reads X/Y from a separate evdev interface; vendor report parser handles buttons/wheel/profile/sensitivity | Compiler/dispatch: source-derived. Macro playback: unknown. Host motion path: documented |
| V7/V7M / Bloodless | `V_P3305_010` button block has sequence area, `c0xx` references, press/release pairs and special-action table | Stored records are confirmed in captures from two mice; actual general sequence playback coverage is not clearly stated in the inspected protocol | No physical sensor-motion-to-macro gate documented | Storage format: capture-confirmed for this family. General runtime semantics: partial/unknown |
| WorkShop 8 (A70/V7 captures) | WorkShop edits model-specific records and can also maintain host-side assignments | A70 tests separate stored device actions from host-dependent actions | WorkShop8 uses HID feature APIs and host input APIs in the W60 Max-supported executable inventory; exact macro call graph remains unmapped | Shared vendor application, multiple execution paths; per-model mapping required |

## A70: strongest device-versus-host distinction

OpenBlood's A70 Left Click Programming report says the mouse emitted one, two, or three physical HID button down/up pairs after WorkShop had prepared and installed the action; the behavior continued with WorkShop closed. Its Full Key Programming notes also document ordinary stored keyboard and mouse sequences.

The same A70 research distinguishes host-only WorkShop actions. Mouse Gestures, Screen Capture, Open a file, Paste Text, Minimum and Maximum stopped responding after WorkShop closed, despite their assignments remaining in the saved configuration. Some actions have a host-side `Mouse.xml` entry and a corresponding host runner rather than a meaningful on-device sequence.

This is direct evidence that a single Bloody model and one WorkShop application can combine:
1. on-device stored sequences;
2. host-side actions dispatched by WorkShop;
3. settings/actions that are applied live without a flash upload.

It is not evidence that every WorkShop action is device-side or that every Bloody model uses the A70 record layout.

A70's movement-lock finding is also important but must be kept in scope: certain WorkShop-generated macro movement words caused later key presses to be suppressed on the tested A70 firmware. Those words are macro-generated movement instructions, not physical sensor X/Y. The result is a warning about interpreter semantics, not a motion-sensor API.

Sources:
- https://github.com/tirlarim/open-blood/blob/master/docs/protocol/left-click-programming.md
- https://github.com/tirlarim/open-blood/blob/master/docs/protocol/full-key-programming.md

## A90: detailed compiler, but playback still unverified

The A90 research identifies:
- an EXE text-instruction compiler at function `0060ca14`;
- firmware word dispatch at routine `0d92`;
- button table construction at `00619b60`;
- assignment-to-internal-text conversion at `0062f6c8`;
- selection of direct instructions or macro references at `006112e0`;
- multiword macro allocation/deduplication at `0060ed38`;
- firmware macro-reference handling at routine `1153`.

Its notes describe key down/up, mouse button down/up, modifiers, delay words, relative movement, branches, repetition modes and storage references. The project compares compiler output with words from an existing factory backup. That validates portions of encoding against stored data, not playback behavior.

The A90 project explicitly states: **macro execution on the mouse remains untested**. Therefore, its dispatch analysis is not hardware proof that arbitrary compiled macros execute as expected.

The gesture runtime separately discovers the physical A90 input interface and consumes relative X/Y from evdev. The vendor status report parser handles button bits, wheel, profile and sensitivity, not physical X/Y. This is a strong signal-separation precedent: physical sensor deltas and vendor button/configuration status are distinct inputs.

Sources:
- https://github.com/asukaminato0721/bloody_a90/blob/master/docs/research/MACROS.md
- https://github.com/asukaminato0721/bloody_a90/blob/master/docs/research/GESTURE-RUNTIME.md
- https://github.com/asukaminato0721/bloody_a90/blob/master/src/vendor_input.rs
- https://github.com/asukaminato0721/bloody_a90/blob/master/src/linux_input.rs

## V7/V7M: a separate, well-bounded storage family

Bloodless identifies its tested family as `V_P3305_010`, with a Sonix SN8F2253B and firmware F5; a second V7M unit reports the same family with subtype 1 and firmware F3. Its capture notes describe:
- vendor HID interface 2, usage page `0xFF30`, report ID `0x07`;
- a 72-byte feature report and 16-byte input report;
- a button block with sequence storage, press/release pairs and references;
- `262f` as a sequence terminator;
- `21xx/20xx` keyboard transitions and `25xx/24xx` mouse-button transitions;
- delay opcode `28` as a hypothesis, not a confirmed interpretation.

The stored sequence region and references are confirmed from captured blocks on two mice. The document includes examples of Ctrl+C/Ctrl+V and a double-click sequence. However, the reviewed evidence does not establish a complete, independently tested macro playback runtime or physical-motion gating.

Do not generalize its Sonix MCU, report lengths, model word, block layout, opcodes or addresses to A70, A90 or W60 Max.

Source:
- https://github.com/jmcjm/Bloodless/blob/main/PROTOCOL.md

## What appears shared, and what does not

### Shared at the conceptual level

- WorkShop can represent button assignments as press and release actions.
- Stored sequence/macro references exist in multiple researched Bloody model families.
- Key and mouse-button transition concepts recur across projects.
- Delay-like instructions recur, but their exact units, timer source and scheduling semantics need per-model validation.
- Host-side WorkShop actions coexist with device-side configuration in at least one tested model.
- Physical relative X/Y can be acquired by host software independently of vendor button/status reports.

### Not established as shared

- One universal macro bytecode or interpreter.
- One universal macro source format (AMC, XML and compiled words must remain separate).
- One universal button-table layout or flash address map.
- One universal delay timer or exact delay semantics.
- One universal trigger/dispatch path.
- One universal sensor event transport.
- A common firmware MCU or instruction set across the models.

## Implications for motion-gated use of an existing macro

The architecture question must be answered in this order:

1. Determine whether the selected macro is executed by WorkShop on the PC, by the mouse firmware, or by a hybrid path.
2. Locate the physical button edge that currently invokes it.
3. Locate the physical sensor-originated relative X/Y source independently.
4. Prove where those paths can be joined without using desktop cursor coordinates or macro-generated movement.
5. Preserve the existing macro body, original Delay events, and Down/Up ordering.

The intended behavior remains:
- stationary physical mouse: pass one ordinary click and do not invoke the existing macro;
- recent nonzero physical sensor X/Y: invoke the existing macro unchanged;
- once physical motion expires: return to ordinary-click behavior.

No model-specific integration point is identified by this comparative review. No real-device test is authorized or recommended yet.

## Next research questions

1. In the exact WorkShop8 build, which UI action and callback serialize the macro record?
2. Does the W60 Max-supported WorkShop8 executable route macro playback through the host input hook, a device table upload, or both?
3. Are the A70 and V7 WorkShop8 record structures selected by explicit model/family branches in the executable?
4. Can the A90 compiler/dispatch model be compared to WorkShop8's classes and record layouts without assuming bytecode compatibility?
5. Does any model's host runner read physical relative X/Y and dispatch the *same existing macro assignment*, or is its gesture system a separate feature?

## Scope and safety

This document is read-only comparative research. It adds no device communication, USB/HID write path, firmware modification, macro engine or hardware test. It does not alter `FW/`. No third-party source code or firmware was copied.
