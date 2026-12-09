"""Tests for blmouse firmware parsing/decoding.

Fixture strategy:
- synthetic sn8 container + Intel HEX fixtures (generated deterministically),
- the REAL W60 Max containers from ../../FW (marked skip-if-missing so the
  suite also runs in environments without the vendor images).

Safety: every test is read-only with respect to FW originals.
"""

from __future__ import annotations

import hashlib
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

from blmouse import firmware, integrity  # noqa: E402

FIXTURES = os.path.join(HERE, "fixtures", "fixtures")
FW = os.path.join(ROOT, "FW")


class TestIntegrity(unittest.TestCase):
    def test_sha256_known_vector(self):
        # SHA-256("abc") — official NIST test vector
        self.assertEqual(
            integrity.sha256_bytes(b"abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        )

    def test_intel_hex_checksum(self):
        # record :04000000deadbeef -> checksum 0xC4 (verified by fixture)
        body = bytes([0x04, 0x00, 0x00, 0x00]) + bytes.fromhex("deadbeef")
        self.assertEqual(integrity.intel_hex_checksum(body), 0xC4)

    def test_sha256_file_streams(self):
        p = os.path.join(FIXTURES, "synthetic_intel_hex.hex")
        self.assertEqual(integrity.sha256_file(p), integrity.sha256_bytes(open(p, "rb").read()))


class TestSn8Container(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(FIXTURES, "synthetic_sn8_container.bin")
        self.raw = open(self.path, "rb").read()
        self.key = bytes.fromhex("a8f3737d")

    def test_roundtrip(self):
        dec = firmware.sn8_decode(self.raw, self.key)
        enc = firmware.sn8_encode(dec, self.key)
        self.assertEqual(enc, self.raw)

    def test_decoded_header_and_vector(self):
        dec = firmware.sn8_decode(self.raw, self.key)
        self.assertEqual(dec[0:4], bytes.fromhex("deadbeef"))
        vec = firmware.VectorTableARM.parse(dec)
        self.assertEqual(vec.sp, 0x20000100)
        self.assertEqual(vec.reset, 0x00000201)
        self.assertTrue(vec.looks_like_cortex_m())

    def test_filler_decodes_to_zero(self):
        # region 0x20..0x40 in the synthetic image is all 0x00 plaintext,
        # so the container must show the raw 4-byte key repeating there
        self.assertEqual(self.raw[0x20 : 0x24], self.key)

    def test_entropy_drops_after_decode(self):
        dec = firmware.sn8_decode(self.raw, self.key)
        self.assertLess(firmware.entropy(dec), firmware.entropy(self.raw))


class TestDetectFormat(unittest.TestCase):
    def test_intel_hex_detected(self):
        p = os.path.join(FIXTURES, "synthetic_intel_hex.hex")
        data = open(p, "rb").read()
        fmt, notes = firmware.detect_format(data)
        self.assertEqual(fmt, "intel-hex")
        self.assertTrue(any("':'" in n or "hex" in n for n in notes))

    def test_binary_container_detected(self):
        p = os.path.join(FIXTURES, "synthetic_sn8_container.bin")
        data = open(p, "rb").read()
        fmt, notes = firmware.detect_format(data)
        self.assertEqual(fmt, "binary-container")
        self.assertTrue(any("entropy" in n for n in notes))


class TestIntelHexParser(unittest.TestCase):
    def test_parse_fixture(self):
        text = open(os.path.join(FIXTURES, "synthetic_intel_hex.hex"), "r").read()
        records = firmware.parse_intel_hex(text)
        self.assertEqual(len(records), 3)
        self.assertEqual(records[0].data, bytes.fromhex("deadbeef"))
        self.assertEqual(records[1].address, 0x0004)
        self.assertEqual(records[2].rectype, 1)

    def test_linear_data_concat(self):
        text = open(os.path.join(FIXTURES, "synthetic_intel_hex.hex"), "r").read()
        records = firmware.parse_intel_hex(text)
        data = firmware.intel_hex_linear_data(records)
        self.assertEqual(data, bytes.fromhex("deadbeefcafebabe"))

    def test_bad_checksum_rejected(self):
        with self.assertRaises(ValueError):
            firmware.parse_intel_hex(":04000000deadbeef00\n")

    def test_gap_rejected(self):
        # two data records with a gap between 0x0002 and 0x0004
        def rec(length: int, addr: int, rectype: int, data: bytes) -> str:
            body = bytes([length, (addr >> 8) & 0xFF, addr & 0xFF, rectype]) + data
            chk = (-sum(body)) & 0xFF
            return f":{(body + bytes([chk])).hex()}"

        hex_text = "\n".join([
            rec(2, 0x0000, 0x00, b"\xde\xad"),   # ends at 0x0002
            rec(2, 0x0004, 0x00, b"\xbe\xef"),   # starts at 0x0004 -> gap
            rec(0, 0x0000, 0x01, b""),
        ]) + "\n"
        records = firmware.parse_intel_hex(hex_text)
        with self.assertRaises(ValueError):
            firmware.intel_hex_linear_data(records)


@unittest.skipUnless(os.path.isdir(FW), "FW originals not present")
class TestRealW60MaxContainers(unittest.TestCase):
    """Validate our findings against the actual W60 Max containers."""

    FILES = [f"W60Max_P3332A_528_{i}_33.hexEncode" for i in range(4)]

    def test_all_decode_to_cortex_m(self):
        for name in self.FILES:
            with self.subTest(file=name):
                data = open(os.path.join(FW, name), "rb").read()
                dec = firmware.sn8_decode(data)
                vec = firmware.VectorTableARM.parse(dec)
                self.assertEqual(vec.sp, 0x200003E0)
                self.assertEqual(vec.reset, 0x000780F5)
                self.assertTrue(vec.looks_like_cortex_m())

    def test_raw_hashes_stable(self):
        # pin the observed hashes so accidental modification is caught
        expected = {
            "W60Max_P3332A_528_0_33.hexEncode": "3f565e48d542f2f800c39032b3930888889e534351123c0ffd41e7609252461f",
            "W60Max_P3332A_528_1_33.hexEncode": "e8131b0176b4849d4ac43edb90def1902ee438f85d8bc443d167e1177d7f912e",
            "W60Max_P3332A_528_2_33.hexEncode": "612f91d96d4b0967106a7cb419d23cf561ad4e80ff8b5c414efe23bede9d1e0e",
            "W60Max_P3332A_528_3_33.hexEncode": "688639bfca60ccc9bf0442871584da0855f7a83f6cad6b231aa8026939a3bbe4",
        }
        for name, sha in expected.items():
            with self.subTest(file=name):
                self.assertEqual(
                    integrity.sha256_file(os.path.join(FW, name)), sha
                )

    def test_version_digits_appear(self):
        # decoded byte at 0xEB8C is an ASCII version digit
        data = open(os.path.join(FW, "W60Max_P3332A_528_0_33.hexEncode"), "rb").read()
        dec = firmware.sn8_decode(data)
        self.assertEqual(chr(dec[0xEB8C]), "2")

    def test_file_pairs(self):
        # 0 vs 1 differ in exactly 9 bytes; 2 vs 3 in exactly 8 bytes
        def load(i):
            return open(os.path.join(FW, self.FILES[i]), "rb").read()
        d01 = sum(1 for a, b in zip(load(0), load(1)) if a != b)
        d23 = sum(1 for a, b in zip(load(2), load(3)) if a != b)
        self.assertEqual(d01, 9)
        self.assertEqual(d23, 8)


if __name__ == "__main__":
    unittest.main()
