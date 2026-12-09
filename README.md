# blmouse

Read-only research and analysis of Bloody W60 Max firmware files.

## Current status

The repository contains a candidate XOR decoder, an Intel HEX parser, synthetic tests, and observations from four supplied firmware images. The exact MCU, firmware load/base address, USB PID, and W60 Max HID protocol are not established. The Cortex-M interpretation is heuristic only. No device-command transmission, configuration write, unlock, flash, SPI, or bootloader code is included.

Original firmware files in `FW/` are immutable. Derived decoded outputs and their hashes are listed in [docs/DERIVED_ARTIFACTS.md](docs/DERIVED_ARTIFACTS.md). Vendor executable/DLL redistribution rights are unresolved; see [docs/INVENTORY.md](docs/INVENTORY.md). Their recorded hashes are checked by the branch validation workflow.

## Bloody reverse-engineering prior art

The catalog of publicly found Bloody/A4Tech mouse reverse-engineering and protocol projects, including exact model scope, source files, macro findings, protocol evidence, license status, and W60 Max relevance, is in [docs/BLOODY_REVERSE_ENGINEERING_CATALOG.md](docs/BLOODY_REVERSE_ENGINEERING_CATALOG.md). It separates verified model-specific findings from sibling-model clues and unavailable/unlicensed sources.

## W60 Max lineage bridge

New evidence connects the W60 Max BC3332-A/P3332A sensor designation and official WorkShop8 support to a highly relevant A60cir/Bloody7/Sonix SN8 reverse-engineering lead. The exact MCU, container cipher, HID protocol and macro interpreter remain unproven. See [docs/BLOODY_FAMILY_ARCHITECTURE_REVIEW.md](docs/BLOODY_FAMILY_ARCHITECTURE_REVIEW.md) for the evidence and reuse matrix.

## Bloody family-wide architecture review

The cross-model review of A70, A90, V7/V7M, W95 Max, P85, V8/V8M, W60 Pro/W70 Max, R36 Ultra and related macro-format projects is documented in [docs/BLOODY_FAMILY_ARCHITECTURE_REVIEW.md](docs/BLOODY_FAMILY_ARCHITECTURE_REVIEW.md). It separates shared conventions, model-specific facts, evidence classes, licensing, and unknowns. The strongest current conclusion is that configuration-record patterns recur across some WorkShop 8 wired families, while a universal macro interpreter or sensor-motion path is not established.

## Motion-gated macro research

The current design and evidence assessment for running the existing macro only when the sensor has recently reported physical movement is in [docs/MOTION_GATED_MACRO_RESEARCH.md](docs/MOTION_GATED_MACRO_RESEARCH.md). The feature is architecturally plausible, but W60 Max's macro execution location, sensor path, macro dispatcher, MCU, and firmware address map are not yet established. This is documentation only; no firmware or device writes are included.

## Prioritized reverse-engineering roadmap

The ordered investigation plan, evidence gates, safety constraints, and current comparative findings for Macro execution, physical sensor X/Y, firmware architecture, WorkShop8, and firmware formats are recorded in [docs/REVERSE_ENGINEERING_ROADMAP.md](docs/REVERSE_ENGINEERING_ROADMAP.md). The active first pass is to identify the W60 Max Macro execution/trigger path, then establish the physical sensor-motion path. No real-device testing is authorized in this phase.

## Static vendor-binary inventory

A read-only PE inventory tool for the bundled WorkShop8 executable is available at `tools/pe_static_inventory.py`. It reports PE headers, sections, imports and selected strings without executing the vendor binary:

```bash
python3 tools/pe_static_inventory.py BloodyWorkShop8.exe
```

The static observations and their limits are recorded in [docs/REVERSE_ENGINEERING_ROADMAP.md](docs/REVERSE_ENGINEERING_ROADMAP.md).

## Validation

From the repository root:

```bash
python3 -W error::ResourceWarning -m unittest discover -s tests -v
python3 tools/firmware_info.py
python3 tools/firmware_analyzer.py --json
sha256sum analysis/decoded/*.bin
```

Synthetic fixtures are generated in `tests/fixtures/`. The validation workflow compiles the Python sources, regenerates synthetic fixtures, records strict-warning test output in `analysis/test_log.txt`, and checks decoded/vendor-file hashes.

## Safety

Do not modify `FW/`. Keep analysis read-only. Do not send USB commands or write to the physical device.
