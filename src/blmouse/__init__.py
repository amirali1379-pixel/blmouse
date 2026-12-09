"""blmouse — read-only analysis tooling for Bloody W60 Max firmware images.

Evidence-first reverse-engineering support package:
- integrity: hashes and checksums
- firmware: format detection, SN8-encoded container decode, Intel HEX parsing
- usb: device identification data (VID/PID evidence collected from research)
- analyze: high-level inventory and analysis reports

No code in this package writes to a mouse or to original firmware files.
"""

__version__ = "0.1.0"

from . import integrity, firmware, usb  # noqa: F401
