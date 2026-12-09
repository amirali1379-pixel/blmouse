# W60 Max reverse-engineering roadmap

**Target:** Bloody W60 Max  
**Branch:** `fix/handoff-and-firmware-validation`  
**Created:** 2026-12-09  
**Status:** active research plan; static/offline only  
**Primary objective:** establish whether the existing W60 Max macro can be conditionally invoked from physical sensor motion, without replacing the macro engine or changing its stored Delay events.

## 1. Fixed scope and constraints

- Work only on `fix/handoff-and-firmware-validation`.
- Do not modify any file under `FW/`.
- Do not add USB command senders, feature-report writes, device configuration writes, unlock, SPI, bootloader, flash, or firmware-patching code.
- Do not run the Bloody updater or WorkShop against a physical mouse during this research phase.
- Do not perform real-device experiments yet. The user has explicitly requested more reverse-engineering evidence before hardware tests.
- Do not copy third-party source code or firmware images. Record provenance and license status.
- Never infer that same product branding, sensor family, WorkShop support, a similar filename, or a common HID report ID proves identical MCU, protocol, macro bytecode, or execution path.
- Separate observed facts, upstream claims, source-derived findings, hypotheses, and unknowns.

## 2. Priority order

### P1 — Locate the existing Macro pipeline (highest priority)

**Question:** where does a WorkShop8 macro go from the editor/source file to an assigned physical button and then to execution?

Trace these distinct stages in the exact W60 Max-supported WorkShop8 build:

1. Macro file import and parser/schema.
2. Internal event representation.
3. Macro compiler/serializer.
4. Button-to-macro assignment and binding.
5. Device upload/storage path, if any.
6. Host-side runner/dispatcher, if any.
7. Physical button event path and decision to start the macro.
8. Macro interpreter and timer/delay scheduler, if device-side.

Inspect statically: PE metadata, section/import tables, resources, strings, XML schemas/templates, cross-references and call graphs. Hash every exact binary and record its version. Do not execute it or issue device requests.

Use A70 and A90 as *comparative references*, not as substitutes for W60 Max evidence:
- OpenBlood A70 reports hardware-tested stored button sequences that emit HID events with WorkShop closed, and separately identifies WorkShop host actions.
- bloody_a90 documents source macro → compiled words and firmware dispatch, but explicitly says mouse macro execution remains untested in that research.
- These two projects demonstrate that both device-side and host-side paths exist in the Bloody ecosystem; neither tells us which path W60 Max uses.

**Deliverable:** a stage-by-stage data-flow diagram with each edge tagged by evidence source and confidence; a table showing what is executed on the PC, uploaded to the mouse, or unresolved.

**Pass condition:** the actual W60 Max macro trigger and execution location are identified from its own binary/configuration evidence. A macro editor page or XML file alone is not sufficient.

### P2 — Establish W60 Max firmware architecture, MCU and address map

This is a prerequisite for interpreting firmware control flow. Do not label W60 Max as Sonix SN8 merely because A60cir uses SN8 or filenames contain P3332A.

Current repository observations:
- Four supplied W60 Max containers are 60,336 bytes and match the candidate repeating XOR transform plus observed decoded header/vector signatures.
- The decoded vector-like words include SP `0x200003E0` and reset value `0x000780F5`.
- The reset target lies outside the decoded payload's `0xEBB0` byte range. The current Cortex-M classification is a heuristic, and the load/base mapping is unresolved.
- The A60cir/Bloody7 SN8 project is a lineage/methodology lead only. Its MCU and `.sn8encode5` cipher are not established for W60 Max.

Tasks:
1. Validate the candidate decoded image against independent signatures, not only the same XOR transform used to produce it.
2. Determine whether the vector table is genuine and identify the reset target's address mapping.
3. Compare instruction patterns against plausible architectures only after collecting enough bytes and structural evidence.
4. Search vendor binaries for MCU/compiler/toolchain identifiers, model tables and firmware-family strings; treat strings as clues, not proof.
5. Cross-check any controller identification against a physical chip marking or an authoritative W60 Max-specific source if one becomes available.
6. Record confidence and falsifying evidence for each architecture candidate.

**Deliverable:** architecture decision record, memory/load map with provenance, and a reproducible disassembly setup. If architecture cannot be established, stop before interpreting functions.

**Pass condition:** instruction set, image mapping and controller identity are independently corroborated. A Cortex-M-looking vector pair alone does not pass.

### P3 — Map physical sensor X/Y acquisition and button-edge paths

**Question:** where does actual BC3332-A sensor motion enter the W60 Max firmware/input pipeline, and can it be distinguished from macro-generated movement?

After P2 passes:
1. Identify sensor bus/driver initialization and sensor model/configuration references.
2. Trace motion-ready/interrupt/polling code to signed relative X/Y accumulation.
3. Trace physical button sampling/debounce/edge aggregation separately.
4. Trace motion and button events into the USB HID report scheduler.
5. Identify macro-generated movement instructions and ensure they are not confused with sensor deltas.
6. Identify whether any WorkShop/vendor status report contains physical X/Y. Do not assume a button-state notification is a motion stream.

Use A90 as a strong *signal-separation* example: its documented vendor report `07 01` contains button state, wheel, profile and sensitivity; its host gesture path obtains physical relative X/Y from the separate evdev mouse interface. OpenBlood A70 also uses raw relative X/Y for host gestures. These are useful analysis patterns, not W60 Max report-layout evidence.

**Deliverable:** W60 Max-specific data-flow graph: sensor sample → relative delta → report path; physical button edge → macro trigger; macro-generated movement → output path.

**Pass condition:** physical sensor X/Y origin and macro trigger path are both located, and their distinction is supported by disassembly or target-specific capture evidence.

### P4 — Reconstruct WorkShop8 configuration and HID protocol boundaries

- Identify standard HID input interfaces separately from vendor configuration interfaces.
- Establish exact W60 Max VID/PID, interface numbers, usages, report IDs and lengths only from W60 Max-specific evidence.
- Trace WorkShop8 query, parse, serialize, upload and apply routines statically.
- Compare settings-record formats against OpenBlood's WorkShop family only where the record structures and model IDs match.
- Treat the A60cir Bloody7 report-7 opcode map as a lead, not a W60 Max protocol specification.

**Deliverable:** protocol map with every request/reply field tagged by model and evidence class. No report replay or device communication in this phase.

### P5 — Firmware container and macro file format comparison

- Compare W60 Max `.hexEncode` containers with A60cir `.sn8encode5` only at the byte-structure level.
- Establish magic, lengths, trailers, checksums, entropy, repeated blocks and transform behavior independently.
- Do not port AES keys, nonce logic, XOR assumptions, addresses, opcodes or macro words from another model without a direct format match.
- Compare WorkShop8 XML/other macro artifacts separately from Bloody7 AMC and device-side compiled words.

**Deliverable:** format compatibility matrix with positive and negative evidence. Similar naming is not a pass condition.

## 3. First comparative research pass — findings already established

### A70 (OpenBlood)
- Its Left Click Programming document reports physical A70 tests in which stored button sequences emitted HID button events while WorkShop was closed.
- Its Full Key Programming document describes button tables, profile selection, press/release sequences and host-handled profile/application actions.
- Its host gesture path uses raw relative X/Y from the physical input device, grouped by `SYN_REPORT`; stationary trigger release restores an ordinary click.
- This is strong evidence that a Bloody product can have both device-side sequence execution and separate host-side actions. It is not W60 Max proof.

### A90 (bloody_a90)
- `docs/research/MACROS.md` distinguishes source macro text, compiled instruction words and firmware dispatch. It documents firmware dispatch routines but explicitly says device macro execution remains untested.
- `docs/research/GESTURE-RUNTIME.md` obtains physical relative X/Y from the mouse's evdev interface and does not use desktop cursor pixels.
- `src/vendor_input.rs` parses vendor report `07 01` into button bits, wheel, profile and sensitivity. It does not parse physical X/Y.
- `src/linux_input.rs` reads physical relative axes X/Y from a separate input-event interface.
- This is a concrete example of why vendor button-state notifications and physical sensor motion must remain separate data sources.

### W60 Max (current repository)
- Official product material identifies the W60 Max sensor as MAX BC3332-A 10K and lists 512 KB onboard memory and WorkShop8.
- The official W60 Max software listing currently advertises Bloody WorkShop8, version `V2026.1202_MUI`, posted 2026-12-02.
- Current firmware analysis still does not establish exact MCU, instruction set, load address, USB PID, HID descriptors, sensor routine, macro dispatcher or macro execution location.

## 4. Evidence and test discipline

Every research claim must carry:
- exact model and firmware/software version;
- source file, URL, binary hash, or capture identifier;
- method used (static string/reference analysis, disassembly, source inspection, official product listing, etc.);
- evidence class: hardware-reported upstream, source-derived, official statement, community-reported, inference, or unknown;
- confidence and explicit limits.

Write tests only for claims that can be deterministically checked offline:
- binary/parser invariants and pinned hashes;
- disassembly/decoder fixture invariants once architecture is validated;
- macro source-to-bytecode comparisons using known artifacts;
- static call-graph/metadata assertions where stable;
- separation of physical X/Y input from vendor status and macro-generated movement in any host-side reference implementation.

Do not write a test that claims to prove a W60 Max hardware behavior using only a synthetic state model or another model's firmware. Hardware integration tests remain blocked until the user authorizes a separate, controlled validation phase.

## 5. Stop/go gates before any implementation

No implementation work begins until:
1. P1 identifies where the W60 Max macro actually executes and where it is triggered.
2. P2 establishes a defensible W60 Max firmware architecture and address map if the path is onboard.
3. P3 identifies the physical sensor-motion source and its relation to button dispatch.
4. A proposed gate insertion point is shown in W60 Max-specific evidence.
5. Event semantics are documented: one ordinary click when stationary; existing macro unchanged when moving; no duplicate click; correct Down/Up ordering; short-click preservation; original Delay values unchanged.
6. A separate test plan can validate those semantics without first modifying device firmware.

If the evidence shows the macro runs host-side, stop firmware patch research and trace the WorkShop8 host trigger path instead. If the macro is device-side, do not patch until the sensor, button, dispatcher and timer paths are all mapped.

## 6. Sources for the current pass

- Official W60 Max product specification: https://www.bloody.com/en/product.php?id=233&pid=10
- Official W60 Max WorkShop8 listing: https://www.bloody.com/en/Detailed.php?cid=233&rid=1
- OpenBlood A70 Left Click Programming: https://github.com/tirlarim/open-blood/blob/master/docs/protocol/left-click-programming.md
- OpenBlood A70 Full Key Programming: https://github.com/tirlarim/open-blood/blob/master/docs/protocol/full-key-programming.md
- OpenBlood A70 MCU notes: https://github.com/tirlarim/open-blood/blob/master/docs/protocol/microcontroller.md
- bloody_a90 macro analysis: https://github.com/asukaminato0721/bloody_a90/blob/master/docs/research/MACROS.md
- bloody_a90 gesture runtime: https://github.com/asukaminato0721/bloody_a90/blob/master/docs/research/GESTURE-RUNTIME.md
- bloody_a90 vendor status parser: https://github.com/asukaminato0721/bloody_a90/blob/master/src/vendor_input.rs
- bloody_a90 physical input reader: https://github.com/asukaminato0721/bloody_a90/blob/master/src/linux_input.rs
- A60cir/SN8 project cached README: https://githubhelp.com/Vakarux12/bloody-sn8encode-re (lead only; direct repository availability and claims remain unverified)

## 7. Safety record

This roadmap is research-only. No device was contacted, no USB traffic was sent, no vendor binary was executed, no source code was copied, and no file under `FW/` was changed.


## 8. P1 progress — first static pass over the exact WorkShop8 executable

**Binary:** `BloodyWorkShop8.exe`  
**Size:** 23,218,712 bytes  
**SHA-256:** `ecc019f4470977ae47e7145ef4a1296f1a0435ed1d310a0c4f763a1441ab9ae1` (matches the repository inventory)  
**PE timestamp field:** `1794367161` = 2026-11-11 03:19:21 UTC. This PE timestamp is not, by itself, a product-version assertion.  
**Static PE facts:** machine `0x014C` (I386), PE32 optional header `0x010B`, 9 sections, image base `0x00400000`, entry RVA `0x64F0`.

### Directly observed in the import table

- `HID.DLL`: `HidD_GetFeature`, `HidD_SetFeature`, `HidP_GetCaps`, plus preparsed-data and device-attribute helpers.
- `USER32.DLL`: `SetWindowsHookExW`, `GetCursorPos`, `GetAsyncKeyState`, `SendInput`, `mouse_event`, and ordinary message-loop APIs.
- The same executable has a `TmouseGestures` / `TformMouseGesturesDialog` subsystem. These APIs and class names establish host-side input/gesture code exists in WorkShop8; they do **not** prove that the W60 Max macro runner uses that code or that the input source is physical per-device X/Y.
- No direct `GetRawInputData` or `RegisterRawInputDevices` import appeared in this first import-table pass. This is not proof they are absent from all runtime paths; dynamic resolution and alternate input paths have not been ruled out.

### Macro/editor metadata strings

The binary contains these exact class/type strings:
- `TdbAccountMacrosProcessor`
- `TdbMacroFileListingThread`
- `TmacroeditRecordForm`
- `TmacroeditStatementForm`
- `TtabMacroEdit3`
- `TodmbDelayBrick`, `TodmeDelaySet`, and `TultracomboDelay`

It also contains the suffix strings `.amc` and `.amc2`, and a `TestMacro\\TestMacro.amc` path string. This proves those names occur in the binary; it does not yet prove which exact format W60 Max's current Macro UI imports, which is uploaded, or how a macro is invoked.

### Interpretation and next static trace

This confirms a useful decomposition for P1:
1. Macro account/file listing and editor data structures exist.
2. Delay-specific editor/data classes exist.
3. HID feature-report query/set APIs exist in the same executable.
4. A separate host-side global input hook / event injection subsystem exists.

The next reverse-engineering task is to map the data/control flow between these components: identify the macro import parser and event model, trace macro serialization/binding, and locate the code path that calls the HID feature-report helpers or a host-side runner. The current metadata does not yet establish the actual execution location.

A read-only parser is now available at `tools/pe_static_inventory.py`; it reads headers, sections, imports and selected strings without loading or executing the executable. Its regression tests pin the exact binary hash and the observed metadata/import/string boundaries.
