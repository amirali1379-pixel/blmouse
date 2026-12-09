# Firmware container format — Bloody W60 Max `.hexEncode`

**Status:** decode verified; interpretation documented with confidence levels.
All findings below come from the four files in `FW/` themselves plus
cross-checking against sibling-model research (see `RESEARCH_SOURCES.md`).

## 1. File naming scheme

```
W60Max_P3332A_528_<core>_<ver>.hexEncode
^^^^^^^ ^^^^^^^ ^^^
model   sensor  model-id   core = 0..3, ver = version digits
```

Evidence: the vendor software `BloodyWorkShop8.exe` contains the
format template `V_P3332A_%.3X_%d` and the string `SeriesW60Max`
(at file offset `0x100a2be`, UTF-16LE string table), plus `kernel1`…`kernel4`
strings — matching the four files with core = 0..3. The sibling project
bloody-w95-linux documents the same scheme for W95 Max
(`W95Max_P3332A_578_<core>_<ver>`), where `578` is that model's numeric ID.

## 2. Container encoding — VERIFIED

The whole file is XOR-encoded with a repeating 4-byte key:

```
key = A8 F3 73 7D        (period 4, starts at file offset 0)
decoded[i] = raw[i] XOR key[i mod 4]
```

How the key was derived (no guessing — derived from the file's own filler):
wherever the plaintext has long 0x00 runs, the container shows the repeating
pattern `A8 F3 73 7D`. Decoding with this key:

- entropy drops from 6.90 to 6.33 bits/byte;
- 0x00 becomes the dominant byte (≈26% of the decoded image);
- version digits appear as ASCII ('2'/'3', '0'/'1') at offset `0xEB8C`;
- decoded offset 4 onward is a consistent Cortex-M vector table.

The same encoding family is referenced by the vendor software strings
`.sn8`, `.sn8encode`, `.sn8encode5` (offset `0x102aab5`, UTF-16LE),
which sibling projects call the "sn8encode5 firmware cipher". The original
`bloody-sn8encode-re` repository that documented this cipher is now
deleted (404), so the key was re-derived from the containers themselves.

## 3. Decoded image layout — observed

| Region | Content | Confidence |
|---|---|---|
| `0x0000..0x0003` | header magic `5A B6 6B 7F` (not part of vector table) | observed, meaning unknown |
| `0x0004` | Cortex-M vector table: SP=`0x200003E0`, Reset=`0x000780F5` (Thumb), NMI=`0x000780C9`, HardFault=`0x000000ED` | high (4 files agree) |
| `0x0000..0xEBCF` | code+data; marker word `13 98 13 89`/`13 98 13 A9` appears 425× | observed, purpose unknown |
| `0xEB8C` | ASCII version digit (files show '2','3','0','1') | high |
| size 60336 = 0xEBD0 | total decoded size, identical in all 4 files | high |

All four files are the **same length** and pair up as near-twins:
files 0/1 differ in 9 bytes, files 2/3 in 8 bytes, but pair 0/1 vs pair 2/3
differ in ~41k bytes (69%) — i.e. two firmware builds × two versions each.

## 4. What we do NOT claim

- Which Sonix/SN32F MCU exactly: the vendor exe references `SN32F` and
  DongleM models name `SN8F2251B`/`SN8F22E83B`, but the image itself
  contains no explicit MCU ID string. SP=0x200003E0 (SRAM at 0x20000000)
  and the vector-table shape indicate an ARM Cortex-M core — the exact
  chip is **unconfirmed** until descriptors/PCB evidence is captured.
- Meaning of the 4-byte header magic and of the `1398 13xx` markers.
- Any bootloader behavior or flash procedure: **not attempted**.

## 5. Tooling

- `tools/firmware_analyzer.py` — decode, hash, entropy, vector, diff report
  (writes decoded images only to a separate `--save-decoded` directory).
- `src/blmouse/firmware.py` — library functions (`sn8_decode`,
  `VectorTableARM.parse`, `detect_format`, Intel HEX parser).
- Tests: `tests/test_firmware.py` (17 tests, includes the real-container
  class `TestRealW60MaxContainers` pinning the observed SHA-256 hashes).

Round-trip safety: `sn8_encode(sn8_decode(x)) == x` is unit-tested, so the
codec is exactly self-consistent; original files are never written.
