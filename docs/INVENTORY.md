# blmouse — repository inventory (review baseline)

This inventory records the files observed on `main` before the validation-fix branch. Raw vendor firmware hashes below are the pinned values used by the real-file tests. Re-run `python3 tools/firmware_info.py` from a checkout to refresh the full inventory.

## Original W60 Max firmware — immutable

| file | size | SHA-256 | classification |
|---|---:|---|---|
| `W60Max_P3332A_528_0_33.hexEncode` | 60336 | `3f565e48d542f2f800c39032b3930888889e534351123c0ffd41e7609252461f` | W60 Max XOR-container candidate; decoded header/vector signatures match |
| `W60Max_P3332A_528_1_33.hexEncode` | 60336 | `e8131b0176b4849d4ac43edb90def1902ee438f85d8bc443d167e1177d7f912e` | same observed signature family |
| `W60Max_P3332A_528_2_33.hexEncode` | 60336 | `612f91d96d4b0967106a7cb419d23cf561ad4e80ff8b5c414efe23bede9d1e0e` | same observed signature family |
| `W60Max_P3332A_528_3_33.hexEncode` | 60336 | `688639bfca60ccc9bf0442871584da0855f7a83f6cad6b231aa8026939a3bbe4` | same observed signature family |

The candidate transform is repeating XOR key `A8 F3 73 7D`. The current analyzer recognizes it only when the file length and decoded W60 Max header/vector signatures all match. This does not establish a generic SN8/Sonix format or identify the exact MCU.

## Vendor software/reference files

The initial repository inventory recorded these items. Their presence does not imply permission to redistribute them; check applicable vendor terms before publishing or packaging:
- `BloodyWorkShop8.exe` — 23,218,712 bytes
- `BridgeToUser.exe` — 59,544 bytes
- `Dll/DLL_ZoomControl.dll` — 101,944 bytes
- `Dll/DLL_PenSuit.dll` — 83,520 bytes
- `Execute.ini`, `ini/AppConfig.ini`, `ini/UsbID.txt`, `ini/FeaturesStatistics.ini`, `ini/Internet_AdvertisementQueue.ini`, `Tools/Remove.ico`, `Installed.log`

The prior inventory recorded hashes for these items. Refresh those hashes from the repository before using this file as a complete integrity manifest.

## Project implementation

- `src/blmouse/firmware.py` — format detection, observed W60 Max XOR transform, vector parser, strict Intel HEX parser.
- `src/blmouse/integrity.py` — hash/checksum helpers.
- `src/blmouse/analyze.py` — read-only inventory and analysis entry points.
- `src/blmouse/usb.py` — sibling-model evidence registry; W60 Max PID/protocol remain unknown.
- `tools/firmware_info.py`, `tools/firmware_analyzer.py` — read-only CLI tools.
- `tests/test_firmware.py`, `tests/fixtures/` — synthetic fixtures plus conditional tests against the original W60 Max files.
- `docs/` — device identification, firmware format, USB/HID protocol, research sources, test plan.

Derived decoded firmware hashes are not yet recorded in a checked-in manifest. Generate them with the analyzer and preserve decoded files outside `FW/`.
