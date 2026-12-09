"""Static PE inventory tests; the vendor executable is parsed, never executed."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from pe_static_inventory import PEFormatError, parse_pe  # noqa: E402

VENDOR = ROOT / "BloodyWorkShop8.exe"
EXPECTED_SHA256 = "ecc019f4470977ae47e7145ef4a1296f1a0435ed1d310a0c4f763a1441ab9ae1"


class TestPEStaticInventory(unittest.TestCase):
    def test_non_pe_input_is_rejected(self):
        with self.assertRaisesRegex(PEFormatError, "MZ"):
            parse_pe(b"not a PE file")

    def test_truncated_dos_header_pointer_is_rejected(self):
        data = bytearray(0x40)
        data[:2] = b"MZ"
        data[0x3C:0x40] = (0xFFFFFFF0).to_bytes(4, "little")
        with self.assertRaisesRegex(PEFormatError, "PE signature"):
            parse_pe(bytes(data))

    @unittest.skipUnless(VENDOR.is_file(), "vendor WorkShop8 executable is not present")
    def test_workshop8_pe_identity_and_pinned_hash(self):
        result = parse_pe(VENDOR.read_bytes(), include_strings=False)
        self.assertEqual(result["sha256"], EXPECTED_SHA256)
        self.assertEqual(result["size"], 23_218_712)
        self.assertEqual(result["machine"], 0x014C)  # IMAGE_FILE_MACHINE_I386
        self.assertEqual(result["optional_magic"], 0x010B)  # PE32
        self.assertEqual(result["section_count"], 9)
        self.assertEqual(result["image_base"], 0x00400000)
        self.assertEqual(result["entry_rva"], 0x64F0)
        self.assertEqual(result["timestamp"], 1_794_367_161)

    @unittest.skipUnless(VENDOR.is_file(), "vendor WorkShop8 executable is not present")
    def test_workshop8_imports_expose_hid_and_host_input_apis(self):
        result = parse_pe(VENDOR.read_bytes(), include_strings=False)
        imports = {item["dll"]: set(item["functions"]) for item in result["imports"]}
        self.assertTrue({
            "HIDD_GETFEATURE", "HIDD_SETFEATURE", "HIDP_GETCAPS"
        } <= {name.upper() for name in imports["HID.DLL"]})
        user32 = {name.upper() for name in imports["USER32.DLL"]}
        self.assertTrue({
            "SETWINDOWSHOOKEXW", "GETCURSORPOS", "SENDINPUT", "MOUSE_EVENT"
        } <= user32)

    @unittest.skipUnless(VENDOR.is_file(), "vendor WorkShop8 executable is not present")
    def test_workshop8_macro_and_delay_metadata_is_present(self):
        result = parse_pe(VENDOR.read_bytes())
        strings = {item["text"].casefold() for item in result["interesting_strings"]}
        combined = "\n".join(strings)
        for token in (
            "tdbmacrof il elistingthread".replace(" ", ""),
            "tmacroeditrecordform",
            "tmacroeditstatementform",
            "ttabmacroedit3",
            ".amc",
            ".amc2",
            "testmacro\\testmacro.amc",
            "todmbdelaybrick",
            "todmedelayset",
        ):
            self.assertIn(token, combined)


if __name__ == "__main__":
    unittest.main()
