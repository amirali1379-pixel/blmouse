"""Regression checks for the scope and wording of cross-model research evidence.

These tests validate that the repository keeps evidence provenance and model
boundaries explicit. They do not independently verify upstream claims, identify
the W60 Max MCU, or prove protocol/firmware compatibility.
"""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def read_doc(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8").casefold()


class TestBloodyFamilyEvidenceBoundaries(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sources = read_doc("RESEARCH_SOURCES.md")
        cls.review = read_doc("BLOODY_FAMILY_ARCHITECTURE_REVIEW.md")
        cls.catalog = read_doc("BLOODY_REVERSE_ENGINEERING_CATALOG.md")
        cls.roadmap = read_doc("REVERSE_ENGINEERING_ROADMAP.md")

    def test_w60_max_workshop8_support_has_model_specific_and_general_sources(self):
        # The official W60 Max page and general support page are separate evidence.
        self.assertIn("detailed.php?cid=233&rid=1", self.sources)
        self.assertIn("bloody.com/update/", self.sources)
        self.assertIn("w60 max", self.sources)

    def test_a60cir_sn8_project_is_not_mislabeled_as_w60_max_proof(self):
        for token in ("a60cir/acir2", "sonix sn8", "p3332a", ".sn8encode5"):
            self.assertIn(token, self.sources)
        self.assertIn("unverified but high-value lead", self.sources)
        self.assertIn("not proof that the mcu", self.sources)
        self.assertIn("do not reuse its .sn8encode5 aes transform", self.sources)

    def test_openblood_virtual_model_counts_are_not_hardware_test_counts(self):
        for token in ("62", "252", "248", "virtual-model results", "only a70 physically"):
            self.assertIn(token, self.sources)
        self.assertIn("virtual-model tested", self.review)
        self.assertIn("only a70 physically tested", self.review)

    def test_controller_variants_are_not_collapsed_into_one_family_mcu(self):
        for controller in ("sn8f2253b", "sn8f2288", "sn8f22e88b"):
            self.assertIn(controller, self.sources)
        self.assertIn("only a70's sn8f22e88b physically identified", self.sources)

    def test_physical_sensor_motion_is_distinguished_from_macro_movement(self):
        self.assertIn("physical relative x/y", self.review)
        self.assertIn("macro-generated pointer movement", self.review)
        self.assertIn("vendor hid status report that exposes button/configuration state", self.review)
        self.assertIn("physical relative x/y", self.catalog)
        self.assertIn("not proof of a gate driven by real sensor x/y", self.catalog)

    def test_workshop_support_does_not_claim_a_universal_macro_interpreter(self):
        self.assertIn("do not prove a common macro interpreter", self.sources)
        self.assertIn("one shared macro interpreter across all bloody mice", self.review)
        self.assertIn("unknown / unsupported", self.review)
        self.assertIn("w60 max macro dispatcher / execution location", self.review)

    def test_roadmap_priority_order_and_stop_go_gates_are_recorded(self):
        positions = [
            self.roadmap.index("### p1 — locate the existing macro pipeline"),
            self.roadmap.index("### p2 — establish w60 max firmware architecture"),
            self.roadmap.index("### p3 — map physical sensor x/y"),
            self.roadmap.index("### p4 — reconstruct workshop8"),
            self.roadmap.index("### p5 — firmware container"),
        ]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("pass condition", self.roadmap)
        self.assertIn("no implementation work begins until", self.roadmap)

    def test_a90_vendor_status_is_not_claimed_as_sensor_motion(self):
        self.assertIn("report `07 01`", self.roadmap)
        self.assertIn("does not parse physical x/y", self.roadmap)
        self.assertIn("separate evdev input interface", self.roadmap)

    def test_w60_max_architecture_is_not_assumed_to_be_sn8_or_cortex_m(self):
        self.assertIn("0x000780f5", self.roadmap)
        self.assertIn("0xebb0", self.roadmap)
        self.assertIn("cortex-m classification is a heuristic", self.roadmap)
        self.assertIn("do not label w60 max as sonix sn8", self.roadmap)

    def test_research_scope_prohibits_protocol_and_firmware_transplant_without_match(self):
        for token in (
            "no source code copied",
            "no device contacted",
            "no usb traffic",
            "no changes under fw/",
        ):
            self.assertIn(token, self.sources)
        self.assertIn("without direct format/identity matches", self.sources)


if __name__ == "__main__":
    unittest.main()
