"""Pure, deterministic policy for recent physical sensor motion.

This module is an executable specification only. It is not wired to Bloody
WorkShop, a Windows input hook, USB, or W60 Max firmware.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ClickRoute(Enum):
    """Decision at a hypothetical existing macro trigger."""

    MACRO = "macro"
    NORMAL_CLICK = "normal_click"


@dataclass
class RecentMotionGate:
    """Remember non-zero relative sensor samples within a measured time window.

    Timestamps are monotonic nanoseconds supplied by the caller. No clock,
    device, input hook, macro runner, or output event is created here.

    The window is inclusive: a sample is recent when the elapsed time is
    less than or equal to window_ns.
    """

    window_ns: int
    _last_motion_ns: int | None = None
    _last_observed_ns: int | None = None

    def __post_init__(self) -> None:
        self._validate_timestamp(self.window_ns, "window_ns")
        if self.window_ns == 0:
            raise ValueError("window_ns must be greater than zero")

    @staticmethod
    def _validate_timestamp(value: int, name: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer monotonic timestamp")
        if value < 0:
            raise ValueError(f"{name} must be non-negative")

    @staticmethod
    def _validate_delta(value: int, name: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer relative delta")

    def _observe_time(self, now_ns: int) -> None:
        self._validate_timestamp(now_ns, "now_ns")
        if self._last_observed_ns is not None and now_ns < self._last_observed_ns:
            raise ValueError("timestamps must be monotonic")
        self._last_observed_ns = now_ns

    @property
    def last_motion_ns(self) -> int | None:
        """Timestamp of the latest non-zero relative sensor sample."""
        return self._last_motion_ns

    def record_sensor_sample(self, dx: int, dy: int, now_ns: int) -> None:
        """Record a relative sensor sample; zero/zero does not refresh motion."""
        self._validate_delta(dx, "dx")
        self._validate_delta(dy, "dy")
        self._observe_time(now_ns)
        if dx != 0 or dy != 0:
            self._last_motion_ns = now_ns

    def is_moving(self, now_ns: int) -> bool:
        """Return whether a non-zero sample is still inside the motion window."""
        self._observe_time(now_ns)
        if self._last_motion_ns is None:
            return False
        return now_ns - self._last_motion_ns <= self.window_ns

    def route_click(self, now_ns: int) -> ClickRoute:
        """Return a route decision; deliberately does not emit or execute events."""
        return ClickRoute.MACRO if self.is_moving(now_ns) else ClickRoute.NORMAL_CLICK
