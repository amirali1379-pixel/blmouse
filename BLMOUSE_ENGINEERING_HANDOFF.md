# blmouse — Engineering Handoff / Next-Chat Continuation

**Purpose:** This file is the source of truth for continuing the Bloody W60 Max reverse-engineering and tooling project in a new ChatGPT conversation.

**Repository:** https://github.com/amirali1379-pixel/blmouse  
**Firmware folder:** https://github.com/amirali1379-pixel/blmouse/tree/main/FW  
**Mouse:** Bloody W60 Max  
**Current state:** User has uploaded firmware-related HEX/binary files to the repository. The assistant has not yet successfully read the repository contents because GitHub connector requests repeatedly failed internally. No repository files have been modified by the assistant.

---

## 1. Main goal

Build and improve the user's own `blmouse` project by studying relevant open-source mouse firmware/protocol reverse-engineering projects and extracting reusable engineering methods and code where licensing permits.

The immediate target is the Bloody W60 Max. The goal is to understand its actual firmware/container format, USB/HID protocol, device identification, configuration storage, and safe backup/validation mechanisms.

Do not assume the W60 Max uses the same MCU, memory map, command IDs, firmware format, or bootloader as another Bloody model. Establish compatibility from evidence first.

## 2. User's explicit instruction

The user asked:

> "az har project harchi lazem dari darbiar be project khodemoon ezafeh kon"

Meaning: extract whatever is useful from every relevant project and add it to our own project.

The user then asked for a file that preserves in the next chat:
- what the goal is;
- what must be done;
- which GitHub repositories are sources;
- what must be extracted from each source.

This document fulfills the continuity/documentation part. It does **not** claim that code has already been integrated.

## 3. Required working rules

1. **No guessing.** Inspect the actual repository, binaries, USB descriptors, and captured traffic before claiming a fact.
2. **Read first, modify later.** Preserve original firmware files byte-for-byte.
3. Keep original firmware and derived/decoded files in separate directories.
4. Record hashes (SHA-256) for all source binaries and every derived artifact.
5. Never transplant another mouse model's memory offsets, command IDs, checksum algorithm, or flash procedure without proving compatibility.
6. No firmware flashing or write commands until device identity, file format, checksum, bootloader behavior, recovery path, and exact target compatibility are established.
7. Every imported component must have its source URL, license, upstream commit/hash, modifications, and compatibility notes recorded.
8. Add tests for parsers/checksums using known fixtures. For unknown formats, report confidence and unresolved hypotheses explicitly.
9. Make changes in small, reviewable commits. Do not overwrite or silently reformat user files.
10. Do not claim a feature is implemented until code is actually committed or a patch/file is produced and tested.

## 4. Research repositories / source material

Treat the following as research leads. Verify repository identity, current availability, source code, license, and relevance before copying anything.

### A. Bloodless
URL: https://github.com/jmcjm/Bloodless

Why relevant:
- Reverse-engineering work around A4Tech/Bloody mouse configuration.
- Useful lead for HID/USB communication, device identification, protocol framing, and configuration access.

Extract / study:
- Device discovery and model identification logic.
- HID interface selection and report handling.
- Command framing, request/response structure, timeouts, and error handling.
- Read-only configuration queries and device information.
- Backup/export formats, if present.
- Any documented model-specific protocol differences.
- Memory layout and checksum logic only as model-specific research, not assumptions for W60 Max.

Do not assume V7/V7M protocol details apply to W60 Max.

### B. bloody-sn8encode-re
Previously identified source lead:
https://github.com/search?q=bloody-sn8encode-re&type=repositories

Why relevant:
- Research lead for examining Bloody firmware containers / `.sn8encode5`-style files and possible Sonix SN8-family firmware encoding.
- Potentially useful for distinguishing raw firmware from encoded/wrapped firmware.

Extract / study:
- File-format identification and parser structure.
- Header and block layout, if documented.
- Encoding/decode implementation and exact input/output assumptions.
- Integrity/checksum validation.
- Known supported MCU and firmware families.
- Tests and sample files, if licensed and publicly available.

Critical restriction:
- Do not conclude W60 Max uses SN8 or this format merely because a file is HEX or has a similar extension.
- Do not use an encoder to produce flashable output until the exact chip and format are confirmed.

### C. bloody-w95-linux
URL: https://github.com/sprinterz5/bloody-w95-linux

Search result describes it as Linux tooling and a reverse-engineered protocol for the Bloody W95 Max (RGB, DPI), including a Wine capture method.

Extract / study:
- USB VID/PID/interface discovery.
- HID report descriptor handling.
- How Windows vendor-software traffic was captured through Wine.
- Model-specific protocol commands and their evidence.
- Separation between generic HID transport and W95 Max-specific commands.

Compatibility warning: W95 Max is not W60 Max. Treat its command map as a comparison/reference only.

### D. maxmati/a4tech-bloody-linux-driver
URL: https://github.com/maxmati/a4tech-bloody-linux-driver

Why relevant:
- A small C++/libusb implementation for A4Tech Bloody mice.
- Its README documents adding supported devices by identifying USB PID and updating the compatible-device list and model mapping.

Extract / study:
- Device enumeration and PID-to-model registry.
- Minimal libusb transport lifecycle.
- How the project isolates model-specific behavior.
- Build/test structure and license obligations.

Compatibility warning: the README gives V7M as an example; support for W60 Max is not established.

### E. Linux kernel A4Tech HID driver
URL: https://github.com/torvalds/linux/blob/master/drivers/hid/hid-a4tech.c

Why relevant:
- Authoritative example of how Linux handles known A4Tech HID quirks.
- Contains a small USB VID/PID match table and model-specific quirk flags.

Extract / study:
- USB VID/PID matching patterns.
- HID probe/parse/start lifecycle.
- How quirks are isolated per device.
- Whether any W60 Max identifiers are already supported upstream.

Do not copy kernel code wholesale into the user-space application; use it as a reference and follow GPL licensing if code is reused.

### F. USB capture / protocol-diff methodology
A possible passive-observation reference surfaced:
https://github.com/Phnem/Hidder

Its project description says it passively records USB/HID traffic while the vendor application performs settings changes, with no hardware writes from the probe. Verify its implementation, platform requirements, and license before reuse.

Extract / study:
- Passive capture workflow.
- Guided one-setting-at-a-time experiment.
- Export format for captured packets.
- Separation of observation from command transmission.

Use only as a capture methodology reference; do not assume it supports W60 Max out of the box.

## 5. Verified research findings from current web review

These are repository/page descriptions visible during research, not proof of W60 Max compatibility:

- Bloodless explicitly limits its supported firmware family to `V_P3305_010` / model `0x010` and says other models are refused. It documents backup-before-change behavior. This is a strong protocol-research reference, but its implementation must not be used against W60 Max until model identity matches.
- `bloody-sn8encode-re` describes a Bloody7 HID configuration protocol on Feature Report 7 and a `.sn8encode5` firmware cipher. Its own scope says it does not flash modified firmware and that the bootloader integrity check is not understood. This strongly supports keeping our first implementation read-only.
- `bloody-w95-linux` is explicitly about W95 Max. It may help compare a newer Bloody model's capture and HID approach, but is not a W60 Max protocol specification.
- `maxmati/a4tech-bloody-linux-driver` demonstrates a small libusb device registry approach and describes adding devices by USB PID. It does not establish W60 Max support.
- Linux kernel `hid-a4tech.c` documents quirks for a limited list of A4Tech IDs; it is useful for understanding standard HID handling, not for proprietary Bloody configuration commands.
- `Hidder` is a possible passive-capture workflow reference. Its implementation and license must be checked before integration.

Research citations/URLs:
- https://github.com/jmcjm/Bloodless
- https://github.com/Vakarux12/bloody-sn8encode-re
- https://github.com/sprinterz5/bloody-w95-linux
- https://github.com/maxmati/a4tech-bloody-linux-driver
- https://github.com/torvalds/linux/blob/master/drivers/hid/hid-a4tech.c
- https://github.com/Phnem/Hidder

## 6. Additional source discovery to perform

Search GitHub for further projects using these exact topic groups:
- `Bloody mouse protocol`
- `A4Tech Bloody HID`
- `Bloody firmware reverse engineering`
- `SN8 firmware decoder`
- `Sonix SN8 firmware`
- `gaming mouse HID protocol`
- `USB HID feature report mouse`
- `mouse firmware dump parser`
- `USBPcap mouse protocol reverse engineering`
- `hidapi gaming mouse configuration`

For every candidate:
1. Confirm repository exists.
2. Read README/docs and inspect source tree.
3. Check license.
4. Identify supported mouse models and MCU.
5. Find tests, sample captures, and binary fixtures.
6. Extract only reusable methods/code that fit the target and license.
7. Record why it is or is not compatible with W60 Max.

## 7. Project architecture to build

Proposed architecture (adapt to the existing repository after inspecting it; do not blindly create duplicate structures):

```text
blmouse/
├── FW/
│   └── original/                 # original user-provided firmware, unchanged
├── docs/
│   ├── ENGINEERING_HANDOFF.md    # this document
│   ├── DEVICE_IDENTIFICATION.md
│   ├── FIRMWARE_FORMAT.md
│   ├── USB_HID_PROTOCOL.md
│   ├── RESEARCH_SOURCES.md
│   └── TEST_PLAN.md
├── tools/
│   ├── firmware_info/            # metadata, hashes, signatures
│   ├── firmware_analyzer/        # read-only binary/HEX parser
│   ├── usb_capture/              # capture/import/analyze USB traffic
│   └── packet_diff/              # compare controlled captures
├── src/
│   ├── device/                   # model identification and capabilities
│   ├── transport/                # HID/USB transport abstraction
│   ├── protocol/                 # model-specific command codecs
│   ├── firmware/                 # format detection and block parsing
│   └── integrity/                # verified checksums/hashes
└── tests/
    ├── fixtures/
    ├── firmware_parser/
    ├── protocol/
    └── integrity/
```

This is a proposal, not a claim about the current tree. First inspect the existing repository and adapt its actual language/build system.

## 8. Work plan (strict order)

### Phase 0 — Acquire and inventory the real project
- Read the complete `blmouse` repository tree.
- Inspect every file under `FW`.
- Determine file extensions, sizes, file signatures, encoding, and whether files are raw HEX, Intel HEX, binary, encrypted/encoded containers, or LFS pointers.
- Compute SHA-256 hashes.
- Identify existing code, tools, dependencies, license, and build instructions.
- Produce an inventory report. Do not change files yet.

### Phase 1 — Identify the physical device
- Capture USB VID/PID, interface numbers, endpoints, HID report descriptors, manufacturer/product strings, and device version.
- Identify the MCU/USB bridge only when supported by descriptors, firmware metadata, PCB markings, or other reliable evidence.
- Record uncertainty rather than guessing.

### Phase 2 — Analyze firmware safely
- Detect Intel HEX vs raw binary vs wrapper/container.
- Parse record types, addresses, segment/linear address records, EOF, checksums, and gaps for Intel HEX.
- For binary/container files, inspect magic bytes, headers, block tables, entropy, strings, and repeated structures.
- Compare files and versions using hashes and binary diffs.
- Do not modify source firmware.
- Do not attempt decryption/decoding until the candidate format and algorithm are supported by evidence and legal to use.

### Phase 3 — Study USB/HID behavior
- Use a USB capture workflow (for example USBPcap/Wireshark on Windows, or usbmon/Wireshark on Linux) while performing one setting change at a time in the official Bloody software.
- Capture baseline, change one setting, capture again, restore baseline, and repeat.
- Separate enumeration traffic from application commands.
- Determine whether commands use HID Feature Reports, Output Reports, control transfers, or vendor-specific endpoints.
- Build a packet-diff report.
- Start with read-only identification and configuration queries.

### Phase 4 — Implement reusable modules
- Firmware metadata/hash inventory.
- Intel HEX parser and raw binary inspector.
- Firmware container detector.
- Verified checksum implementations with test fixtures.
- USB/HID device enumerator and capture importer.
- Protocol abstraction with a separate model profile.
- W60 Max profile only after evidence confirms protocol details.
- Backup/export with integrity verification.

### Phase 5 — Validate and document
- Unit tests for each parser and checksum.
- Golden fixtures with hashes and expected parse output.
- Hardware tests limited to read-only operations initially.
- Record exact hardware/software/firmware versions and test outcomes.
- Create a clear compatibility matrix.
- Only consider write/flash functionality after a separate safety review and verified recovery method.

## 9. Immediate next actions in the next chat

1. Ask the user to attach a ZIP of the existing repository if GitHub retrieval still fails. Do not ask for README; user has already said there is no README.
2. If GitHub access works, clone/read the exact repo and inspect `FW` first.
3. Produce a real file inventory: path, size, extension, detected format, SHA-256, notes.
4. Inspect the existing project structure and identify its language/toolchain.
5. Research the repositories in Section 4, verify URLs/licenses, and extract relevant source code/methods.
6. Create `docs/RESEARCH_SOURCES.md` with source-by-source findings, exact upstream file paths, licenses, extracted concepts/code, and W60 Max compatibility status.
7. Update this handoff document with actual findings and completed work.
8. Implement the first safe deliverable: read-only firmware inventory/analyzer integrated into the existing project.

## 10. What must not happen

- Do not invent filenames, repository contents, firmware formats, chip models, protocol commands, memory addresses, or checksum algorithms.
- Do not say that code has been added when only a plan has been written.
- Do not flash experimental firmware.
- Do not use V7/V7M/SN8 memory maps on W60 Max without confirming the same hardware and firmware family.
- Do not overwrite original files.
- Do not introduce unrelated features or rewrite the project before understanding its existing architecture.
- Do not promise anti-cheat safety or build concealment/evasion mechanisms. Keep work focused on legitimate device analysis, configuration, backup, and validation.

## 11. Definition of done for the first milestone

The first milestone is complete only when:
- The actual repository tree has been inspected.
- Every file in `FW` has an inventory row and SHA-256.
- Firmware file formats are classified with evidence or explicitly marked unknown.
- Device USB descriptors are recorded.
- Research source repositories and licenses are verified.
- A read-only analyzer exists in the project's actual language/build system.
- Tests pass and a test log is saved.
- No original firmware file was changed.
- The next-chat handoff is updated with exact paths, commits, and remaining work.

---

**Status note for next chat:** Previous GitHub connector attempts to read `amirali1379-pixel/blmouse` failed with internal errors, including attempts to fetch the repository root and recursive Git tree. This is an access/tool limitation, not evidence that the repository or `FW` folder is missing. Do not repeat claims that the files were inspected. Retry once through an alternate supported GitHub route; otherwise ask for the ZIP attachment.
