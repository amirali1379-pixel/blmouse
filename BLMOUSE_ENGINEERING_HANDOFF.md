# blmouse — Engineering Handoff

**Repository:** https://github.com/amirali1379-pixel/blmouse  
**Target:** Bloody W60 Max  
**Working branch:** `fix/handoff-and-firmware-validation`  
**Validated implementation revision:** `33463f63876554a8b1f85060fc81e6067ebe5b8c`  
**Validation-log commit:** `9a49292b708bd9d1271f5da9cc873cea610f2838`  
**Validation workflow:** run 8, GitHub Actions run ID `48206535744`, conclusion `success`.

## Current verified status

The branch contains a read-only firmware analysis implementation, a stricter Intel HEX parser, synthetic fixtures, 34 unit tests, documentation corrections, and a branch-scoped validation workflow.

The exact W60 Max MCU, flash/load base address, USB PID, HID descriptors, and device protocol are **not established**. The ARM/Cortex-M interpretation remains a heuristic candidate only. No code that sends USB commands or writes/configures the physical device was added.

## Latest validation result

Executed on the GitHub Actions runner from the repository root against implementation revision `33463f63876554a8b1f85060fc81e6067ebe5b8c`.

- Python: **3.15.2**
- UTC time: **2026-12-09T01:38:35Z**
- Python syntax compilation: passed for `src/blmouse/*.py`, `tools/*.py`, `tests/test_firmware.py`, and `tests/fixtures/gen_fixtures.py`.
- Fixture regeneration: `python3 tests/fixtures/gen_fixtures.py` completed successfully.
- Exact test command: `python3 -W error::ResourceWarning -m unittest discover -s tests -v`
- Result: **Ran 34 tests in 0.152s — OK**. No ResourceWarning was emitted.
- `sha256sum analysis/decoded/*.bin`: all four hashes matched [docs/DERIVED_ARTIFACTS.md](docs/DERIVED_ARTIFACTS.md).
- `sha256sum BloodyWorkShop8.exe BridgeToUser.exe Dll/*.dll`: all four vendor-reference hashes matched [docs/INVENTORY.md](docs/INVENTORY.md).
- Branch-scope check: no changed path under `FW/`.
- Full output: `analysis/test_log.txt`; it was committed in `9a49292b708bd9d1271f5da9cc873cea610f2838`.

The workflow also checks the branch diff against `main`, compiles Python files, regenerates the synthetic fixtures, runs the strict-warning test command, verifies both hash groups, and commits the fresh test log. Documentation-only changes to this handoff do not trigger another test run.

## Firmware observations — do not over-interpret

The four original files under `FW/` are each 60,336 bytes. Applying the observed repeating XOR key `A8 F3 73 7D` yields the same four-byte header `5A B6 6B 7F` and the vector-like words recorded in [docs/FIRMWARE_FORMAT.md](docs/FIRMWARE_FORMAT.md).

The decoded image length is `0xEBB0`, with valid byte offsets `0x0000..0xEBAF`.

Raw bytes at `0xEB8C..0xEB8F`:
- file 0: `32 5E B2 56`
- file 1: `33 5E B2 56`
- file 2: `30 5E B2 56`
- file 3: `31 5E B2 56`

These are observed bytes; their meaning is unknown. Do not label them a version field.

## Known anomalies

1. **Reset vector outside the supplied image.** The observed Reset word is `0x780F5` (Thumb bit set). Clearing the Thumb bit gives `0x780F4`, still greater than the image length `0xEBB0`. The analyzer reports `reset_within_image: false`. This is an address-range observation, not proof of corruption.
2. **HardFault vector word.** The word at offset `0x000C` is `0x000000ED`; its interpretation is unverified.
3. **Base/load address unknown.** There is no confirmed base address, so the absolute Reset value cannot be mapped to this image from current evidence.
4. **Cortex-M is a candidate, not a fact.** The vector-like words are suggestive, but the vendor executable also contains `SN8F` family strings associated with 8-bit devices. Neither those strings nor the vector heuristic alone identifies the W60 Max MCU. The CLI field is deliberately named `cortex_m_vector_heuristic`.

## Derived artifacts and vendor reference files

- Decoded files and complete SHA-256 values: [docs/DERIVED_ARTIFACTS.md](docs/DERIVED_ARTIFACTS.md).
- Vendor executable/DLL sizes and SHA-256 values plus redistribution warning: [docs/INVENTORY.md](docs/INVENTORY.md).
- The vendor executables and DLLs were **not removed**. The decision to keep or remove them belongs to the repository owner; redistribution rights must be confirmed before repackaging or redistribution.

## Repository map

- `FW/`: original firmware inputs; immutable for this task.
- `analysis/decoded/`: decoded derivatives; hashes in `docs/DERIVED_ARTIFACTS.md`.
- `analysis/test_log.txt`: fresh strict-warning test output and SHA-256 command output.
- `src/blmouse/firmware.py`: read-only candidate validation, XOR transform, vector heuristic, Intel HEX parser.
- `src/blmouse/analyze.py`: read-only inventory and analysis.
- `src/blmouse/integrity.py`: SHA-256/checksum helpers.
- `src/blmouse/usb.py`: evidence registry; W60 Max PID/protocol remain unknown.
- `tools/firmware_info.py`, `tools/firmware_analyzer.py`: read-only CLI tools.
- `tests/fixtures/`: synthetic fixtures and `gen_fixtures.py`.
- `tests/test_firmware.py`: 34 test methods.
- `.github/workflows/validate.yml`: branch-scoped validation workflow.

## Safety constraints

1. Do not modify anything under `FW/`.
2. Do not add code that sends USB commands, feature reports, configuration writes, unlocks, SPI requests, flash operations, or bootloader jumps.
3. Keep analysis and hardware identification passive/read-only.
4. Do not infer W60 Max PID, HID descriptors, model ID, MCU, base address, or command semantics from sibling models.
5. Do not treat a heuristic vector-table pattern as architecture identification.
6. Do not infer meaning from the raw bytes at `0xEB8C`.
7. Preserve originals and record hashes for derived artifacts.
8. The vendor executable/DLL keep-or-remove decision belongs to the repository owner.

## Milestone checklist

- [x] Inspect actual repository files and current implementation.
- [x] Keep the branch diff free of changes under `FW/`.
- [x] Replace version-field interpretation with raw byte reporting and tests across all four files.
- [x] Correct image size/range and document the address/architecture anomalies.
- [x] Rename the CLI vector result to `cortex_m_vector_heuristic` and report `reset_within_image`.
- [x] Record decoded-artifact paths and SHA-256 values; verify with `sha256sum`.
- [x] Record vendor executable/DLL SHA-256 values and redistribution warning without removing the files.
- [x] Relocate synthetic fixtures to `tests/fixtures/` and correct the generator path.
- [x] Add `.gitignore` and `README.md`.
- [x] Run 34 tests with ResourceWarnings treated as errors; save fresh output.
- [x] Update this handoff with the actual validation revision and results.
- [ ] Capture physical W60 Max USB descriptors passively.
- [ ] Identify the actual MCU and corroborate the flash/load base address.
- [ ] Establish the meaning of the vector-like words and bytes at `0xEB8C` from independent evidence.
- [ ] Complete the vendor redistribution-rights review.

**Do not mark hardware identification or the full firmware format as complete until the unchecked evidence items are independently established.**
