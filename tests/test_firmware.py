"""Read-only firmware tests using synthetic fixtures and pinned W60 Max files."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))

from blmouse import firmware, integrity  # noqa: E402

FIXTURES = HERE / "fixtures"
FW = ROOT / "FW"


def hex_record(address: int, rectype: int, data: bytes = b"") -> str:
    body = bytes([len(data), address >> 8, address & 0xFF, rectype]) + data
    checksum = (-sum(body)) & 0xFF
    return ":" + (body + bytes([checksum])).hex().upper()


class TestIntegrity(unittest.TestCase):
    def test_sha256_known_vector(self):
        self.assertEqual(
            integrity.sha256_bytes(b"abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        )

    def test_intel_hex_checksum(self):
        body = bytes([0x04, 0x00, 0x00, 0x00]) + bytes.fromhex("deadbeef")
        self.assertEqual(integrity.intel_hex_checksum(body), 0xC4)

    def test_sha256_file_streams(self):
        path = FIXTURES / "synthetic_intel_hex.hex"
        self.assertEqual(integrity.sha256_file(str(path)), integrity.sha256_bytes(path.read_bytes()))


class TestSn8Container(unittest.TestCase):
    def setUp(self):
        self.path = FIXTURES / "synthetic_sn8_container.bin"
        self.raw = self.path.read_bytes()
        self.key = bytes.fromhex("a8f3737d")

    def test_roundtrip(self):
        decoded = firmware.sn8_decode(self.raw, self.key)
        self.assertEqual(firmware.sn8_encode(decoded, self.key), self.raw)

    def test_empty_key_rejected(self):
        with self.assertRaises(ValueError):
            firmware.sn8_decode(self.raw, b"")

    def test_decoded_header_and_vector(self):
        decoded = firmware.sn8_decode(self.raw, self.key)
        self.assertEqual(decoded[:4], bytes.fromhex("deadbeef"))
        vector = firmware.VectorTableARM.parse(decoded)
        self.assertEqual(vector.sp, 0x20000100)
        self.assertEqual(vector.reset, 0x00000201)
        self.assertTrue(vector.looks_like_cortex_m())

    def test_partial_vector_word_ignored(self):
        self.assertEqual(firmware.VectorTableARM.parse(b"12345", offset=4).words, [])

    def test_negative_vector_offset_rejected(self):
        with self.assertRaises(ValueError):
            firmware.VectorTableARM.parse(b"1234", offset=-1)

    def test_incomplete_vector_metadata_uses_none_paths(self):
        short_image = b"\x00" * 8
        vector = firmware.VectorTableARM.parse(short_image)
        self.assertIsNone(vector.reset)
        bytes_at, reset_within = firmware._image_metadata(short_image, vector)
        self.assertIsNone(bytes_at)
        self.assertFalse(reset_within)

    def test_filler_decodes_to_zero(self):
        self.assertEqual(self.raw[0x20:0x24], self.key)

    def test_entropy_drops_after_decode(self):
        self.assertLess(firmware.entropy(firmware.sn8_decode(self.raw, self.key)), firmware.entropy(self.raw))


class TestDetectFormat(unittest.TestCase):
    def test_intel_hex_detected(self):
        data = (FIXTURES / "synthetic_intel_hex.hex").read_bytes()
        fmt, notes = firmware.detect_format(data)
        self.assertEqual(fmt, "intel-hex")
        self.assertTrue(any("valid Intel HEX" in note for note in notes))

    def test_synthetic_binary_not_misidentified_as_w60max(self):
        data = (FIXTURES / "synthetic_sn8_container.bin").read_bytes()
        fmt, notes = firmware.detect_format(data)
        self.assertEqual(fmt, "binary-unknown")
        self.assertTrue(any("unclassified binary" in note for note in notes))

    def test_malformed_hex_not_accepted(self):
        fmt, _ = firmware.detect_format(b":04000000deadbeef00\n")
        self.assertNotEqual(fmt, "intel-hex")

    def test_empty_file(self):
        self.assertEqual(firmware.detect_format(b"")[0], "empty")


class TestIntelHexParser(unittest.TestCase):
    def fixture_records(self):
        return firmware.parse_intel_hex((FIXTURES / "synthetic_intel_hex.hex").read_text(encoding="ascii"))

    def test_parse_fixture(self):
        records = self.fixture_records()
        self.assertEqual(len(records), 3)
        self.assertEqual(records[0].data, bytes.fromhex("deadbeef"))
        self.assertEqual(records[1].address, 0x0004)
        self.assertEqual(records[2].rectype, 1)

    def test_linear_data_concat(self):
        self.assertEqual(firmware.intel_hex_linear_data(self.fixture_records()), bytes.fromhex("deadbeefcafebabe"))

    def test_bad_checksum_rejected(self):
        with self.assertRaisesRegex(ValueError, "checksum"):
            firmware.parse_intel_hex(hex_record(0, 0, bytes.fromhex("deadbeef"))[:-2] + "00\n")

    def test_missing_eof_rejected(self):
        with self.assertRaisesRegex(ValueError, "EOF"):
            firmware.parse_intel_hex(hex_record(0, 0, b"\x01"))

    def test_record_after_eof_rejected(self):
        text = hex_record(0, 1) + "\n" + hex_record(0, 0, b"\x01")
        with self.assertRaisesRegex(ValueError, "after EOF"):
            firmware.parse_intel_hex(text)

    def test_invalid_record_type_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsupported record type"):
            firmware.parse_intel_hex(hex_record(0, 6))

    def test_type_specific_length_rejected(self):
        with self.assertRaisesRegex(ValueError, "requires"):
            firmware.parse_intel_hex(hex_record(0, 4, b"\x00"))

    def test_nonzero_address_on_metadata_record_rejected(self):
        with self.assertRaisesRegex(ValueError, "address must be zero"):
            firmware.parse_intel_hex(hex_record(1, 1))

    def test_data_record_crossing_64k_rejected(self):
        with self.assertRaisesRegex(ValueError, "crosses"):
            firmware.parse_intel_hex(hex_record(0xFFFF, 0, b"\x01\x02"))

    def test_start_address_records_are_accepted(self):
        text = "\n".join([
            hex_record(0, 3, bytes.fromhex("00000001")),
            hex_record(0, 5, bytes.fromhex("00000001")),
            hex_record(0, 1),
        ])
        records = firmware.parse_intel_hex(text)
        self.assertEqual(firmware.intel_hex_linear_data(records), b"")

    def test_extended_linear_address_is_honored(self):
        text = "\n".join([
            hex_record(0, 4, bytes.fromhex("0001")),
            hex_record(0x0000, 0, b"AB"),
            hex_record(0x0002, 0, b"CD"),
            hex_record(0, 1),
        ])
        self.assertEqual(firmware.intel_hex_linear_data(firmware.parse_intel_hex(text)), b"ABCD")

    def test_out_of_order_but_contiguous_records_are_sorted_by_address(self):
        text = "\n".join([
            hex_record(2, 0, b"CD"),
            hex_record(0, 0, b"AB"),
            hex_record(0, 1),
        ])
        self.assertEqual(firmware.intel_hex_linear_data(firmware.parse_intel_hex(text)), b"ABCD")

    def test_overlap_rejected(self):
        records = firmware.parse_intel_hex("\n".join([
            hex_record(0, 0, b"ABC"),
            hex_record(2, 0, b"XY"),
            hex_record(0, 1),
        ]))
        with self.assertRaisesRegex(ValueError, "overlapping"):
            firmware.intel_hex_linear_data(records)

    def test_gap_rejected(self):
        records = firmware.parse_intel_hex("\n".join([
            hex_record(0, 0, b"AB"),
            hex_record(4, 0, b"CD"),
            hex_record(0, 1),
        ]))
        with self.assertRaisesRegex(ValueError, "gap"):
            firmware.intel_hex_linear_data(records)

    def test_data_after_eof_rejected_by_linearizer(self):
        records = [
            firmware.IntelHexRecord(0, 0, 1, b"", 0),
            firmware.IntelHexRecord(1, 0, 0, b"X", 0),
        ]
        with self.assertRaisesRegex(ValueError, "after EOF"):
            firmware.intel_hex_linear_data(records)


@unittest.skipUnless(FW.is_dir(), "FW originals not present")
class TestRealW60MaxContainers(unittest.TestCase):
    FILES = [f"W60Max_P3332A_528_{index}_33.hexEncode" for index in range(4)]

    def test_all_decode_and_match_signatures(self):
        for name in self.FILES:
            with self.subTest(file=name):
                data = (FW / name).read_bytes()
                self.assertTrue(firmware.is_w60max_xor_container(data))
                decoded = firmware.sn8_decode(data)
                vector = firmware.VectorTableARM.parse(decoded)
                self.assertEqual(decoded[:4], firmware.W60MAX_HEADER)
                self.assertEqual(vector.sp, firmware.W60MAX_SP)
                self.assertEqual(vector.reset, firmware.W60MAX_RESET)

    def test_raw_hashes_stable(self):
        expected = {
            "W60Max_P3332A_528_0_33.hexEncode": "3f565e48d542f2f800c39032b3930888889e534351123c0ffd41e7609252461f",
            "W60Max_P3332A_528_1_33.hexEncode": "e8131b0176b4849d4ac43edb90def1902ee438f85d8bc443d167e1177d7f912e",
            "W60Max_P3332A_528_2_33.hexEncode": "612f91d96d4b0967106a7cb419d23cf561ad4e80ff8b5c414efe23bede9d1e0e",
            "W60Max_P3332A_528_3_33.hexEncode": "688639bfca60ccc9bf0442871584da0855f7a83f6cad6b231aa8026939a3bbe4",
        }
        for name, digest in expected.items():
            with self.subTest(file=name):
                self.assertEqual(integrity.sha256_file(str(FW / name)), digest)

    def test_bytes_at_0xeb8c_are_reported_without_semantic_label(self):
        expected = ["32 5E B2 56", "33 5E B2 56", "30 5E B2 56", "31 5E B2 56"]
        for name, expected_bytes in zip(self.FILES, expected):
            with self.subTest(file=name):
                data = (FW / name).read_bytes()
                result = firmware.analyze_sn8_container(name, data)
                self.assertEqual(result.bytes_at_0xEB8C, expected_bytes)
                self.assertFalse(result.reset_within_image)

    def test_pair_diffs(self):
        images = [(FW / name).read_bytes() for name in self.FILES]
        self.assertEqual(sum(a != b for a, b in zip(images[0], images[1])), 9)
        self.assertEqual(sum(a != b for a, b in zip(images[2], images[3])), 8)

    def test_json_cli_reports_current_schema_for_all_four_files(self):
        completed = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "firmware_analyzer.py"), "--json"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        report = json.loads(completed.stdout)
        entries = {
            entry["file"]: entry
            for entry in report["files"]
            if entry.get("format") == "w60max-xor-container"
        }
        self.assertEqual(set(entries), set(self.FILES))
        for name, entry in entries.items():
            with self.subTest(file=name):
                decoded = entry["decoded"]
                self.assertIn("cortex_m_vector_heuristic", decoded)
                self.assertIn("reset_within_image", decoded)
                self.assertIn("bytes_at_0xEB8C", decoded)
                self.assertNotIn("version_hint", decoded)
                self.assertNotIn("cortex_m_vector", decoded)

    def test_analyzer_refuses_unrecognized_binary(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            firmware.analyze_sn8_container("unknown.bin", b"\x00" * 60336)


if __name__ == "__main__":
    unittest.main()
