# blmouse — Engineering Handoff

**Repository:** https://github.com/amirali1379-pixel/blmouse  
**Target:** Bloody W60 Max  
**Default branch at review start:** `main`  
**Review/fix branch:** `fix/handoff-and-firmware-validation`

## Current verified status

This document replaces the stale status note that claimed the repository could not be read. The repository was successfully inspected through GitHub on 2026-12-09. The review was read-only until this fix branch was created.

Implemented:
- Four original W60 Max firmware containers are present under `FW/`; each is 60,336 bytes and has a pinned raw SHA-256 in `docs/INVENTORY.md` and tests.
- `src/blmouse/firmware.py` contains a repeating XOR transform using key `A8 F3 73 7D`. The W60 Max interpretation is based on the observed decoded header and vector words; this does **not** prove the exact MCU or full upstream format specification.
- A read-only analyzer and inventory tooling exist.
- Synthetic unit fixtures and tests exist. The previous saved test log reported 17 passing tests, but also emitted unclosed-file ResourceWarnings. That historical log is not a fresh validation of the current branch.
- Research notes exist for Bloodless, bloody-w95-linux, maxmati/a4tech-bloody-linux-driver, Linux kernel hid-a4tech, and Hidder. License and model compatibility differ by source; see `docs/RESEARCH_SOURCES.md`.

Not yet established:
- W60 Max physical USB VID/PID, interface descriptors, HID report descriptor, model ID, or live protocol exchange.
- Exact MCU/SoC identity, memory map, bootloader behavior, or safe firmware-write/recovery procedure.
- A proven W60 Max configuration command set.
- Reusable upstream code integrated from the research projects. The current repository primarily records findings and implements local read-only analysis; do not describe sibling-model protocol code as W60 Max support.
- A reproducible clean test run on this branch until the tests are executed in a real checkout.

## Non-negotiable safety rules

1. Preserve every file under `FW/` byte-for-byte. Never write decoded data into `FW/`.
2. Never infer W60 Max protocol, PID, MCU, memory map, command IDs, or bootloader behavior from V7/V7M/W95 devices.
3. Do not send write, unlock, flash, SPI passthrough, or bootloader-jump commands.
4. Unknown binary files must remain unknown. Do not apply a candidate decoder merely because a file is binary.
5. Every derived artifact must have a path and SHA-256 recorded.
6. Reuse code only after checking the exact upstream file, license, provenance, and compatibility.
7. Mark a test as passed only when it was actually run; distinguish synthetic fixture coverage from real-device evidence.

## Repository map (actual project layout)

- `FW/`: original vendor firmware and vendor application reference files. Treat as immutable.
- `src/blmouse/firmware.py`: read-only format detection, W60 Max candidate validation, XOR transform, vector parsing, Intel HEX parser.
- `src/blmouse/integrity.py`: hash/checksum helpers.
- `src/blmouse/analyze.py`: inventory and high-level analysis.
- `src/blmouse/usb.py`: evidence registry; W60 Max PID/protocol fields remain unknown.
- `tools/firmware_info.py`, `tools/firmware_analyzer.py`: command-line tools.
- `tests/test_firmware.py`, `tests/fixtures/`: synthetic fixtures and tests; real-file tests are conditional on `FW/`.
- `docs/`: inventory, firmware-format notes, device identification, protocol plan, research notes, test plan.
- `analysis/`: historical analysis output/logs; old logs are not proof of current test status.

## Firmware analysis facts and limits

The four files named `W60Max_P3332A_528_<core>_33.hexEncode` have equal length (60,336 bytes). Applying the repeating XOR key `A8 F3 73 7D` yields:
- header bytes `5A B6 6B 7F`;
- vector SP `0x200003E0`;
- reset vector `0x000780F5` (Thumb bit set);
- version-related ASCII digit observations near offset `0xEB8C`.

These observations are repeatable across the four supplied files. They support a W60 Max-specific candidate transform, not a generic assertion that every SN8/Sonix image uses this key. The source repository previously cited for the SN8 cipher is unavailable (404); the key was derived from the supplied images, not copied from that source. The exact chip and container specification remain unknown.

## Intel HEX parser contract

The parser must validate:
- hexadecimal syntax, byte count, and checksum;
- supported record types 00 through 05;
- type-specific data lengths and zero address fields for metadata records;
- data records not crossing a 64-KiB record boundary;
- exactly one terminal EOF record, with no records after it.

The linearizer must honor extended segment (02) and extended linear (04) bases, ignore start-address metadata (03/05), and reject overlaps or gaps rather than silently concatenate ambiguous data.

## Validation commands

From repository root:

```bash
python3 -m unittest discover -s tests -v
python3 tools/firmware_info.py
python3 tools/firmware_analyzer.py --json
```

The previous `analysis/test_log.txt` is historical and includes ResourceWarnings. Replace it only after running the commands above in a real checkout. No test result is asserted by this handoff.

## Remaining work — ordered

1. Run the full test suite on the fix branch; save fresh output and fix all failures/warnings.
2. Add/verify a minimal project setup and CI workflow if the supported Python versions and platform are settled. Do not claim CI until an Actions run is green.
3. Recompute and record SHA-256 for each decoded output in a derived-artifact manifest; keep decoded images outside `FW/`.
4. Capture physical W60 Max USB descriptors (VID/PID, interfaces, endpoints, HID report descriptor) using a passive/read-only method.
5. Capture one vendor identification exchange while the official software identifies the device; preserve PCAP and notes with hashes. Do not transmit speculative requests.
6. Identify MCU only from corroborating firmware/PCB/descriptor evidence.
7. Audit every research-source statement and record exact upstream paths, commit hashes, license, and whether any code was actually reused.
8. Add README and dependency/build metadata only after selecting the supported runtime and packaging expectations.
9. Consider any device-writing feature only after a separate safety review and verified recovery path; it is currently out of scope.

## First milestone acceptance criteria

- [x] Actual repository tree and current source/docs inspected.
- [x] Four original firmware hashes are recorded and pinned in tests.
- [x] Candidate W60 Max transform has repeatable local evidence.
- [x] Read-only analyzer exists.
- [ ] Intel HEX parser strictness and tests pass on a clean run.
- [ ] Test log regenerated without warnings.
- [ ] Decoded artifact hashes recorded.
- [ ] Physical W60 Max USB descriptors captured.
- [ ] Research licenses/provenance independently audited.
- [ ] Next handoff updated with actual fix commit and test evidence.

**Do not call the first milestone complete while any unchecked hardware or validation item remains.**
