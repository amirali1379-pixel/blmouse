"""Deterministic contract tests for the motion-gate policy model.

These tests do not claim to exercise Bloody WorkShop or W60 Max hardware.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from blmouse.motion_gate import ClickRoute, RecentMotionGate


class TestRecentMotionGate(unittest.TestCase):
    WINDOW = 100

    def setUp(self):
        self.gate = RecentMotionGate(window_ns=self.WINDOW)

    def test_no_sensor_motion_routes_click_to_normal_click(self):
        self.assertEqual(self.gate.route_click(0), ClickRoute.NORMAL_CLICK)

    def test_nonzero_x_sample_enables_macro_route(self):
        self.gate.record_sensor_sample(dx=1, dy=0, now_ns=10)
        self.assertEqual(self.gate.route_click(10), ClickRoute.MACRO)

    def test_nonzero_y_sample_enables_macro_route(self):
        self.gate.record_sensor_sample(dx=0, dy=-1, now_ns=10)
        self.assertEqual(self.gate.route_click(10), ClickRoute.MACRO)

    def test_negative_x_sample_is_real_motion(self):
        self.gate.record_sensor_sample(dx=-7, dy=0, now_ns=10)
        self.assertTrue(self.gate.is_moving(10))

    def test_negative_y_sample_is_real_motion(self):
        self.gate.record_sensor_sample(dx=0, dy=-7, now_ns=10)
        self.assertTrue(self.gate.is_moving(10))

    def test_zero_delta_does_not_create_motion(self):
        self.gate.record_sensor_sample(dx=0, dy=0, now_ns=10)
        self.assertIsNone(self.gate.last_motion_ns)
        self.assertEqual(self.gate.route_click(10), ClickRoute.NORMAL_CLICK)

    def test_zero_delta_does_not_extend_existing_motion_window(self):
        self.gate.record_sensor_sample(dx=1, dy=0, now_ns=10)
        self.gate.record_sensor_sample(dx=0, dy=0, now_ns=90)
        self.assertEqual(self.gate.last_motion_ns, 10)
        self.assertFalse(self.gate.is_moving(111))

    def test_motion_window_includes_exact_boundary(self):
        self.gate.record_sensor_sample(dx=1, dy=0, now_ns=10)
        self.assertTrue(self.gate.is_moving(110))

    def test_motion_expires_one_tick_after_boundary(self):
        self.gate.record_sensor_sample(dx=1, dy=0, now_ns=10)
        self.assertFalse(self.gate.is_moving(111))
        self.assertEqual(self.gate.route_click(111), ClickRoute.NORMAL_CLICK)

    def test_later_motion_sample_refreshes_window(self):
        self.gate.record_sensor_sample(dx=1, dy=0, now_ns=10)
        self.gate.record_sensor_sample(dx=0, dy=2, now_ns=90)
        self.assertEqual(self.gate.last_motion_ns, 90)
        self.assertTrue(self.gate.is_moving(190))

    def test_new_motion_after_expiry_reenables_macro_route(self):
        self.gate.record_sensor_sample(dx=1, dy=0, now_ns=10)
        self.assertFalse(self.gate.is_moving(111))
        self.gate.record_sensor_sample(dx=-1, dy=0, now_ns=112)
        self.assertEqual(self.gate.route_click(112), ClickRoute.MACRO)

    def test_repeated_click_decisions_do_not_consume_motion_state(self):
        self.gate.record_sensor_sample(dx=1, dy=0, now_ns=10)
        self.assertEqual(self.gate.route_click(20), ClickRoute.MACRO)
        self.assertEqual(self.gate.route_click(30), ClickRoute.MACRO)
        self.assertEqual(self.gate.route_click(111), ClickRoute.NORMAL_CLICK)

    def test_timestamp_regression_is_rejected(self):
        self.gate.record_sensor_sample(dx=1, dy=0, now_ns=20)
        with self.assertRaisesRegex(ValueError, "monotonic"):
            self.gate.record_sensor_sample(dx=1, dy=0, now_ns=19)

    def test_query_timestamp_regression_is_rejected(self):
        self.gate.record_sensor_sample(dx=1, dy=0, now_ns=20)
        with self.assertRaisesRegex(ValueError, "monotonic"):
            self.gate.is_moving(19)

    def test_zero_window_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            RecentMotionGate(window_ns=0)

    def test_negative_window_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-negative"):
            RecentMotionGate(window_ns=-1)

    def test_non_integer_window_is_rejected(self):
        with self.assertRaises(TypeError):
            RecentMotionGate(window_ns=1.5)

    def test_non_integer_sensor_delta_is_rejected(self):
        with self.assertRaisesRegex(TypeError, "dx"):
            self.gate.record_sensor_sample(dx=0.5, dy=0, now_ns=1)

    def test_negative_timestamp_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-negative"):
            self.gate.is_moving(-1)


if __name__ == "__main__":
    unittest.main()