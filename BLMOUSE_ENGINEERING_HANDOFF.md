# blmouse — Engineering Handoff

**Repository:** https://github.com/amirali1379-pixel/blmouse  
**Target:** Bloody W60 Max  
**Working branch:** `fix/handoff-and-firmware-validation`  
**Prior documented branch head before the expanded Bloody prior-art catalog:** `9710f0e63c2804d2f24c1b6a420bd7c3a9d2671a`  
**Last independently verified baseline implementation:** `33463f63876554a8b1f85060fc81e6067ebe5b8c`  
**Baseline validation:** Run 8, GitHub Actions run ID `48206535744`, conclusion `success`.  
**Current change validation:** not run by this documentation update; do not claim a new result unless Actions completes.

## Current verified status

The branch contains read-only firmware analysis, a stricter Intel HEX parser,
synthetic fixtures, and documentation that separates observations from
interpretation. The exact W60 Max MCU, flash/load base address, USB PID, HID
descriptors, and device protocol are **not established**. The ARM/Cortex-M
interpretation remains a heuristic candidate only.

The motion-gated macro research is documented in
[docs/MOTION_GATED_MACRO_RESEARCH.md](docs/MOTION_GATED_MACRO_RESEARCH.md).
The design is to gate the existing macro invocation using recent nonzero
sensor X/Y motion; it does not add a macro engine or alter the macro's existing
Delay steps. The location of the W60 Max macro trigger and sensor path remains
unknown, so this is not yet an implementation-ready firmware patch.

No code that sends USB commands or writes/configures the physical device is
part of this scope.

## Firmware observations — do not over-interpret

The four original files under `FW/` are each 60,336 bytes. Applying a
candidate repeating XOR key `A8 F3 73 7D` yields the same four-byte header
`5A B6 6B 7F` and the vector-like words recorded in
[docs/FIRMWARE_FORMAT.md](docs/FIRMWARE_FORMAT.md). This is a transform
derived from the supplied files; the complete container format and any
upstream specification remain unknown.

The decoded image length is `0xEBB0`, with valid byte offsets
`0x0000..0xEBAF`.

Raw bytes at `0xEB8C..0xEB8F`:
- file 0: `32 5E B2 56`
- file 1: `33 5E B2 56`
- file 2: `30 5E B2 56`
- file 3: `31 5E B2 56`

These are observed bytes; their meaning is unknown. Do not label them a
version field. Files 0/1 differ at 9 byte positions; files 2/3 differ at 8.
That does not prove a build/version relationship.

## Known anomalies

1. **Reset vector outside the supplied image.** The observed Reset word is
   `0x780F5` (Thumb bit set). Clearing the Thumb bit gives `0x780F4`,
   still greater than the image length `0xEBB0`. The analyzer reports
   `reset_within_image: false`. This is an address-range observation,
   not proof of corruption.
2. **HardFault vector word.** The word at offset `0x000C` is
   `0x000000ED`; its interpretation is unverified.
3. **Base/load address unknown.** There is no confirmed base address, so
   the absolute Reset value cannot be mapped to this image from current
   evidence.
4. **Cortex-M is a candidate, not a fact.** The vector-like words are
   suggestive, but sibling/vendor strings do not identify the W60 Max MCU.
   Neither those strings nor the vector heuristic is sufficient.
5. **Bytes at `0xEB8C`.** Their purpose is unknown; do not infer a version
   digit or version number.

## Derived artifacts and vendor reference files

- Decoded files and SHA-256 values: [docs/DERIVED_ARTIFACTS.md](docs/DERIVED_ARTIFACTS.md) and [SHA256SUMS.derived](SHA256SUMS.derived).
- Vendor executable/DLL hashes and redistribution warning:
  [docs/INVENTORY.md](docs/INVENTORY.md) and [SHA256SUMS.vendor](SHA256SUMS.vendor).
- Vendor executables and DLLs remain in the repository. The decision to
  keep or remove them belongs to the repository owner; redistribution
  rights must be confirmed before repackaging or redistribution.

## Repository map

- `FW/`: original firmware inputs; immutable.
- `analysis/decoded/`: decoded derivatives; hashes in `SHA256SUMS.derived`.
- `analysis/test_log.txt`: local/manual log only when deliberately updated;
  CI logs are uploaded as workflow artifacts.
- `src/blmouse/firmware.py`: read-only candidate validation, XOR transform,
  vector heuristic, Intel HEX parser.
- `src/blmouse/analyze.py`: read-only inventory and analysis.
- `src/blmouse/integrity.py`: SHA-256/checksum helpers.
- `src/blmouse/usb.py`: evidence registry; W60 Max PID/protocol remain unknown.
- `tools/firmware_info.py`, `tools/firmware_analyzer.py`: read-only CLI tools.
- `tests/fixtures/`: synthetic fixtures and `gen_fixtures.py`.
- `tests/test_firmware.py`: unit tests, including the subprocess JSON CLI test.
- `docs/MOTION_GATED_MACRO_RESEARCH.md`: comparable projects, exact gate
  design, Bloody-specific evidence gaps, implementation paths, and test plan.
- `docs/BLOODY_REVERSE_ENGINEERING_CATALOG.md`: model-by-model catalog of
  public Bloody/A4Tech reverse-engineering projects, macro/protocol findings,
  license status, evidence limits, and relevance to W60 Max.
- `docs/RESEARCH_SOURCES.md`: research URLs, license/provenance notes, and
  explicit sibling-model limitations.
- `docs/USB_HID_PROTOCOL.md`: protocol evidence boundaries and passive capture plan.
- `docs/TEST_PLAN.md`: automated, hash, and hardware validation plan.
- `docs/DEVICE_IDENTIFICATION.md`: device identity evidence and unknowns.
- `docs/DERIVED_ARTIFACTS.md`: derived artifact inventory.
- `docs/INVENTORY.md`: repository and vendor binary inventory.
- `SHA256SUMS.derived`, `SHA256SUMS.vendor`: independent hash manifests.
- `pyproject.toml`: minimal project metadata and tested Python floor.
- `.github/workflows/validate.yml`: push/PR validation matrix and artifact upload.

## CI history

The following history was read from GitHub Actions:

| Run | Run ID | Result | Observed reason |
|---:|---:|---|---|
| 1 | `48206152265` | failure | 12 test errors because synthetic fixtures were looked up under `tests/` after they were located under `tests/fixtures/`; the log includes `FileNotFoundError`. |
| 3 | `48206280187` | failure | The 34-test suite completed, but the workflow failed while pushing the bot-generated test-log commit: Git rejected the push as non-fast-forward. Hash comparison steps also reported mismatches in that run's log. |
| 5 | `48206441601` | failure | The 34-test suite completed, but the bot-generated test-log push was rejected as non-fast-forward; the log also recorded hash comparison mismatches. |
| 8 | `48206535744` | success | Commit `33463f63876554a8b1f85060fc81e6067ebe5b8c`; 34 tests passed and both derived/vendor hash checks matched. |

Commits after `33463f63876554a8b1f85060fc81e6067ebe5b8c` and before
the current validation work were limited to handoff/test-log documentation
updates. CI no longer commits test logs; each Python matrix job uploads its
log as an artifact.

## Safety constraints

1. Do not modify anything under `FW/`.
2. Do not add code that sends USB commands, HID feature reports, configuration
   writes, unlocks, SPI requests, flash operations, or bootloader jumps.
3. Keep analysis and hardware identification passive/read-only.
4. Do not infer W60 Max PID, HID descriptors, model ID, MCU, base address, or
   command semantics from sibling models.
5. Do not treat a heuristic vector-table pattern as architecture identification.
6. Do not infer meaning from the raw bytes at `0xEB8C`.
7. Preserve originals and record hashes for derived artifacts.
8. The vendor executable/DLL keep-or-remove decision belongs to the repository owner.
9. An unknown binary must remain unknown unless direct evidence supports a
   specific classification.
10. A test may be reported as passed only after it was actually executed and
    its result is available from the test output or Actions run.
11. Upstream code may be reused only after a precise license, provenance, and
    compatibility review; otherwise do not copy it.

## Remaining work — ordered

1. Statically inspect the WorkShop8 XML import/compile path and determine
   whether the macro trigger and playback are host-side, device-side, or hybrid.
2. Passively record USB descriptors (VID/PID, interfaces, HID report
   descriptor) using standard enumeration/GET_DESCRIPTOR only; no HID
   feature report and no vendor command.
3. Capture a PCAP of one identification exchange performed by the official
   vendor application; hash the capture and record notes. Capture passively,
   without injection or replay.
4. Identify the MCU from independent evidence (PCB, descriptors, and/or
   firmware); do not infer it from sibling models.
5. Establish the firmware load/base address and architecture, then map the
   sensor X/Y path, button-edge path, macro dispatcher/interpreter, and HID
   report scheduler.
6. Prove the recent-motion gate policy with deterministic offline tests before
   proposing any firmware or host integration.
7. Complete the research license/provenance audit and vendor binary
   redistribution-rights review.
8. Any capability that writes to the device requires a separate safety review
   and is currently outside scope.

## Milestone checklist

- [x] Inspect actual repository files and current implementation.
- [x] Keep the branch diff free of changes under `FW/`.
- [x] Replace version-field interpretation with raw bytes at `0xEB8C`.
- [x] Correct image size/range and document address/architecture anomalies.
- [x] Keep the Cortex-M result explicitly heuristic.
- [x] Record decoded-artifact hashes in a separate manifest.
- [x] Record vendor executable/DLL hashes and redistribution warning.
- [x] Relocate synthetic fixtures to `tests/fixtures/` and correct generator paths.
- [x] Run the baseline strict-warning suite on Actions Run 8 (34 tests).
- [x] Document motion-gated macro architecture and comparable-project evidence.
- [ ] Audit all research licenses/provenance.
- [ ] Capture passive vendor identification exchange.
- [ ] Capture passive USB descriptors.
- [ ] Identify the actual MCU and corroborate the flash/load base address.
- [ ] Map the W60 Max sensor, button, macro, and report paths.
- [ ] Validate the motion-gate policy with deterministic tests.
- [ ] Complete the vendor redistribution-rights review.
- [ ] Validate the current branch head on Actions and record the actual run ID.

**Do not mark hardware identification, complete firmware format, license audit,
or vendor redistribution review complete until their evidence items are
independently established.**
