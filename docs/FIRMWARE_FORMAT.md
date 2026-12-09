# Firmware container format — Bloody W60 Max `.hexEncode`

**Status:** a candidate repeating-XOR transform and the byte patterns below
are reproducible observations from the four supplied files. Their
interpretation remains limited; see **Anomalies**.

## 1. Observed filename pattern

```
W60Max_P3332A_528_<core>_<ver>.hexEncode
```

The four filenames use core indices 0–3. The vendor executable contains the
strings `V_P3332A_%.3X_%d`, `SeriesW60Max`, and `kernel1`…`kernel4`.
These strings are observations in the executable; they do not independently
establish the meaning of every filename field.

## 2. Candidate container transform

Applying a repeating 4-byte XOR key to the supplied files:

```
key = A8 F3 73 7D
decoded[i] = raw[i] XOR key[i mod 4]
```

produces the same four-byte decoded header `5A B6 6B 7F` and the same
initial vector-like words in all four images. The key is reproducible from
the supplied bytes; this does not establish the complete container format
or an upstream specification, nor does it show that other SN8/Sonix files
use this transform.

## 3. Decoded image layout — byte observations

The decoded image size is **60,336 bytes = `0xEBB0`**, covering offsets
**`0x0000..0xEBAF`** inclusive.

| Offset / region | Observed bytes or value | Interpretation |
|---|---|---|
| `0x0000..0x0003` | `5A B6 6B 7F` | observed header; meaning unknown |
| `0x0004` | SP word `0x200003E0` | vector-like word; architecture not confirmed |
| `0x0008` | Reset word `0x000780F5` | vector-like word; target address is outside the supplied image |
| `0x000C` | HardFault word `0x000000ED` | observed value; meaning not established |
| `0xEB8C..0xEB8F` | file 0: `32 5E B2 56`; file 1: `33 5E B2 56`; file 2: `30 5E B2 56`; file 3: `31 5E B2 56` | observed bytes; meaning unknown |
| `0x0000..0xEBAF` | 60,336 bytes | complete decoded image range |

The observed pairwise differences are 9 byte positions for files 0/1 and
8 byte positions for files 2/3. Their meaning is not established; in
particular, the evidence does not prove a two-build/two-version layout.

## 4. Anomalies and unresolved interpretation

1. **Reset target exceeds image length.** The observed Reset vector is
   `0x780F5` (Thumb bit set). Clearing the Thumb bit gives `0x780F4`,
   still greater than the image size `0xEBB0`. Therefore
   `reset_within_image` is `false`. The image's load/base address is
   unknown, so this is an address-space anomaly, not proof of a corrupt image.
2. **HardFault vector value.** The word at offset `0x000C` is
   `0x000000ED`. Its validity or meaning cannot be established from the
   supplied files alone.
3. **Base address unknown.** No confirmed flash/load base address is
   available. Do not infer one from the Reset value.
4. **Cortex-M is only a candidate.** The SP/Reset words resemble a
   Cortex-M vector-table pattern and are reported by code as
   `cortex_m_vector_heuristic`, not as a confirmed architecture. The
   vendor executable also contains `SN8F` family strings associated with
   8-bit devices. Those strings do not prove that this W60 Max image is an
   8-bit image either; they make a definitive Cortex-M conclusion unsafe
   without chip/board evidence.
5. **Bytes at `0xEB8C`.** Only the raw four-byte sequences are recorded.
   The first byte happens to be printable ASCII in each file, but the
   field's purpose is unknown. Do not call it a version digit or infer a
   version number.

## 5. What is not established

- Exact MCU/SoC and instruction-set architecture.
- Flash/load base address and complete memory map.
- Meaning of the header, marker words, or bytes at `0xEB8C`.
- W60 Max USB PID, HID descriptors, or command protocol.
- Bootloader behavior or a safe firmware-write/recovery procedure. No
  device-writing or USB-command code is part of this project.

## 6. Tooling and validation

- `src/blmouse/firmware.py`: read-only candidate validation, XOR transform,
  vector heuristic, and Intel HEX parser.
- `tools/firmware_analyzer.py`: reports `cortex_m_vector_heuristic`,
  `reset_within_image`, and raw `bytes_at_0xEB8C`.
- `analysis/decoded/`: derived images; paths and SHA-256 values are recorded
  in [DERIVED_ARTIFACTS.md](DERIVED_ARTIFACTS.md) and
  [SHA256SUMS.derived](../SHA256SUMS.derived).
- Vendor reference hashes are recorded in
  [SHA256SUMS.vendor](../SHA256SUMS.vendor).
- `tests/test_firmware.py`: tests the JSON CLI schema, the four supplied
  firmware files, and incomplete-vector metadata paths.

The XOR round-trip property is a codec consistency check; it does not prove
the semantic interpretation of the decoded image.
