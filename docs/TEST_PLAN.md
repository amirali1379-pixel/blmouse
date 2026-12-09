# Test plan — blmouse

## Automated tests

Run from the repository root:

```bash
python3 -m unittest discover -s tests -v
```

Coverage includes:
- SHA-256 known vector and streaming file hashing.
- XOR transform symmetry and empty-key rejection.
- Vector-table bounds and parsing.
- Format detection that recognizes valid Intel HEX and the specifically evidenced W60 Max image, while leaving unrelated binary data unclassified.
- Intel HEX syntax, byte counts, checksums, supported record types, type-specific lengths, EOF rules, address bounds, extended addressing, out-of-order contiguous data, overlaps, and gaps.
- Four supplied W60 Max files: pinned raw hashes, decoded header/vector signatures, version byte, and pairwise differences.

Synthetic fixtures validate parser behavior but do not prove compatibility with arbitrary firmware. Real-file tests run only when the original `FW/` directory is present.

## CLI checks

```bash
python3 tools/firmware_info.py
python3 tools/firmware_analyzer.py --json
python3 tools/firmware_analyzer.py FW --save-decoded ../blmouse-derived
```

The analyzer must not decode unknown binary files. The decoded output directory must be outside the source directory.

## Hardware checks — not yet performed

1. Capture the physical W60 Max USB VID/PID and descriptors without issuing vendor commands.
2. Capture a passive vendor identification exchange from the official software.
3. Hash and preserve capture files and experiment notes.
4. Do not test write, unlock, flash, SPI, or bootloader commands.
