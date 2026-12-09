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
