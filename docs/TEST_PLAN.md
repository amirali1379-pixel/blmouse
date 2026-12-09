# Test plan — blmouse

## Automated tests

Run from the repository root:

```bash
python3 -W error::ResourceWarning -m unittest discover -s tests -v
```

Coverage includes:
- SHA-256 known vector and streaming file hashing.
- XOR transform symmetry and empty-key rejection.
- Vector-table bounds and parsing.
- Format detection that recognizes valid Intel HEX and the specifically evidenced W60 Max image, while leaving unrelated binary data unclassified.
- Intel HEX syntax, byte counts, checksums, supported record types, type-specific lengths, EOF rules, address bounds, extended addressing, out-of-order contiguous data, overlaps, and gaps.
- Four supplied W60 Max files: pinned raw hashes, decoded header/vector signatures, bytes at `0xEB8C`, and pairwise differences.
- JSON CLI schema for all four files, including presence of `cortex_m_vector_heuristic`, `reset_within_image`, and `bytes_at_0xEB8C`, and absence of legacy keys.
- Incomplete vector-table metadata paths where reset and bytes at `0xEB8C` are unavailable.

Synthetic fixtures validate parser behavior but do not prove compatibility with arbitrary firmware. Real-file tests run only when the original `FW/` directory is present.

`tests/test_research_evidence.py` adds documentation/evidence-boundary regression checks. It verifies that the research records cite separate W60 Max-specific and general WorkShop8 support sources; keep the A60cir/SN8/P3332A project scoped as a lineage lead rather than W60 Max proof; distinguish OpenBlood virtual-model counts from physical-device validation; retain the multiple-controller caveat; and keep physical sensor X/Y separate from macro-generated movement and vendor HID status. These are documentation-integrity tests: they guard against accidental overclaiming but do not independently validate upstream projects or establish W60 Max hardware compatibility.

## Vendor PE static inventory

```bash
python3 tools/pe_static_inventory.py BloodyWorkShop8.exe
```

`tests/test_pe_static_inventory.py` checks malformed-input rejection and, when the vendor binary is present, its pinned SHA-256, PE32/I386 identity, section count, image base, entry RVA, HID imports, host input API imports, and macro/delay metadata strings. The executable is parsed as data only; it is never loaded or executed.

## CLI checks

```bash
python3 tools/firmware_info.py
python3 tools/firmware_analyzer.py --json
python3 tools/firmware_analyzer.py FW --save-decoded ../blmouse-derived
```

The analyzer must not decode unknown binary files. The decoded output directory must be outside the source directory.

## Hash manifests

The CI job verifies derived outputs and vendor reference binaries with:

```bash
sha256sum -c SHA256SUMS.derived
sha256sum -c SHA256SUMS.vendor
```

The expected hashes are stored in those manifest files, not duplicated in workflow YAML.

## Hardware checks — not yet performed

1. Capture the physical W60 Max USB VID/PID and descriptors using standard enumeration only.
2. Capture a passive vendor identification exchange from the official software.
3. Hash and preserve capture files and experiment notes.
4. Do not test write, unlock, flash, SPI, or bootloader commands.

## Motion-gate executable specification

`tests/test_motion_gate.py` tests the isolated policy model in
`src/blmouse/motion_gate.py`. It uses injected integer monotonic timestamps
(nanoseconds), so the tests do not sleep and do not depend on a mouse, Windows
input APIs, USB, or firmware execution.

Current policy coverage:
- no motion routes a hypothetical trigger to the normal-click path;
- any non-zero relative X or Y sample routes to the existing-macro path while
  the sample is within the configured window;
- positive and negative deltas are treated as motion;
- a zero/zero sample does not start or extend the motion window;
- the window boundary is inclusive and expires immediately after it;
- later movement refreshes the timestamp, including movement after expiry;
- repeated decision queries do not consume the recent-motion state;
- invalid windows, deltas, timestamps, and timestamp regressions are rejected.

**Important limit:** this is a pure decision-policy model, not an integration test
of WorkShop, Windows Raw Input, the W60 Max sensor, the macro interpreter, or
the HID report path. It does not emit clicks or execute macros. Button Down/Up
ordering, short-click preservation, duplicate suppression, multiple-button
interleaving, and preservation of actual macro Delay events remain integration
requirements. They must be tested against the real event/macro path once that
path is identified; the current repository does not contain that runtime.

No numeric motion window is prescribed by this model. Tests use a synthetic
window only to verify boundary semantics. The production value must be based
on measured sensor sampling and button-dispatch timing.
