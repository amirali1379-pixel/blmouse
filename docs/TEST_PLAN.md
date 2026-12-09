# test plan — blmouse

## automated tests

run from the repository root:

```bash
python3 -w error::resourcewarning -m unittest discover -s tests -v
```

coverage includes:
- sha-256 known vector and streaming file hashing.
- xor transform symmetry and empty-key rejection.
- vector-table bounds and parsing.
- format detection that recognizes valid intel hex and the specifically evidenced w60 max image, while leaving unrelated binary data unclassified.
- intel hex syntax, byte counts, checksums, supported record types, type-specific lengths, eof rules, address bounds, extended addressing, out-of-order contiguous data, overlaps, and gaps.
- four supplied w60 max files: pinned raw hashes, decoded header/vector signatures, bytes at `0xeb8c`, and pairwise differences.
- json cli schema for all four files, including presence of `cortex_m_vector_heuristic`, `reset_within_image`, and `bytes_at_0xeb8c`, and absence of legacy keys.
- incomplete vector-table metadata paths where reset and bytes at `0xeb8c` are unavailable.

synthetic fixtures validate parser behavior but do not prove compatibility with arbitrary firmware. real-file tests run only when the original `fw/` directory is present.

## cli checks

```bash
python3 tools/firmware_info.py
python3 tools/firmware_analyzer.py --json
python3 tools/firmware_analyzer.py fw --save-decoded ../blmouse-derived
```

the analyzer must not decode unknown binary files. the decoded output directory must be outside the source directory.

## hash manifests

the ci job verifies derived outputs and vendor reference binaries with:

```bash
sha256sum -c sha256sums.derived
sha256sum -c sha256sums.vendor
```

the expected hashes are stored in those manifest files, not duplicated in workflow yaml.

## hardware checks — not yet performed

1. capture the physical w60 max usb vid/pid and descriptors using standard enumeration only.
2. capture a passive vendor identification exchange from the official software.
3. hash and preserve capture files and experiment notes.
4. do not test write, unlock, flash, spi, or bootloader commands.

## motion-gate executable specification

`tests/test_motion_gate.py` tests the isolated policy model in
`src/blmouse/motion_gate.py`. it uses injected integer monotonic timestamps
(nanoseconds), so the tests do not sleep and do not depend on a mouse, windows
input apis, usb, or firmware execution.

current policy coverage:
- no motion routes a hypothetical trigger to the normal-click path;
- any non-zero relative x or y sample routes to the existing-macro path while
  the sample is within the configured window;
- positive and negative deltas are treated as motion;
- a zero/zero sample does not start or extend the motion window;
- the window boundary is inclusive and expires immediately after it;
- later movement refreshes the timestamp, including movement after expiry;
- repeated decision queries do not consume the recent-motion state;
- invalid windows, deltas, timestamps, and timestamp regressions are rejected.

**important limit:** this is a pure decision-policy model, not an integration test
of workshop, windows raw input, the w60 max sensor, the macro interpreter, or
the hid report path. it does not emit clicks or execute macros. button down/up
ordering, short-click preservation, duplicate suppression, multiple-button
interleaving, and preservation of actual macro delay events remain integration
requirements. they must be tested against the real event/macro path once that
path is identified; the current repository does not contain that runtime.

no numeric motion window is prescribed by this model. tests use a synthetic
window only to verify boundary semantics. the production value must be based
on measured sensor sampling and button-dispatch timing.
