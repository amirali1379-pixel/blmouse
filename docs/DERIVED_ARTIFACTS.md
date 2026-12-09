# Derived firmware artifacts

These files are decoded derivatives of the immutable originals under `FW/`. They are not substitutes for the originals.

| Source index | Derived path | Size (bytes) | SHA-256 |
|---:|---|---:|---|
| 0 | `analysis/decoded/W60Max_P3332A_528_0_33.decoded.bin` | 60336 | `777bce1ffb911008327638356ed600a0dac08d0b16f421d385c0121e4d63562b` |
| 1 | `analysis/decoded/W60Max_P3332A_528_1_33.decoded.bin` | 60336 | `11d3b6163d93016fd2f06889d67438683e82838c2c6911c732ad6fb4afa41481` |
| 2 | `analysis/decoded/W60Max_P3332A_528_2_33.decoded.bin` | 60336 | `67b98ef92274ae0e18e64e0bc490704137c2ceb138d7cccde47455f6b39c6865` |
| 3 | `analysis/decoded/W60Max_P3332A_528_3_33.decoded.bin` | 60336 | `d3a6c6ac6d821d033a1f3d3ec4ac7640f384dcfcfad5dd08c0eb1dc5102780e4` |

**Verification command:** run `sha256sum analysis/decoded/*.bin` from the repository root. The branch validation workflow compares its output to the four values above. The manifest is considered command-verified only after that workflow's `sha256sum` step succeeds.

The offsets and vector interpretation remain subject to the caveats in [FIRMWARE_FORMAT.md](FIRMWARE_FORMAT.md).
