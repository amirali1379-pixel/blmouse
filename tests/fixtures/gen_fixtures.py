"""Generate deterministic test fixtures for blmouse tests.

Fixtures are SYNTHETIC (built in code, never copied from user firmware),
so tests can be redistributed without the original vendor images.
"""

from __future__ import annotations

import os

HERE = os.path.dirname(__file__)
FIXTURES = HERE


def make_synthetic_sn8_container() -> bytes:
    """A tiny synthetic image in the W60 Max container format.

    Structure mirrors the real one at a miniature scale:
    - 0x00..0x03: nonzero header magic
    - 0x04..0x07: Cortex-M SP = 0x2000_0100
    - 0x08..0x0B: Reset = 0x0000_0201 (Thumb bit set)
    - rest: mostly 0x00 filler with a few code-looking bytes
    """
    image = bytearray(0x100)
    image[0:4] = bytes.fromhex("deadbeef")
    image[4:8] = (0x20000100).to_bytes(4, "little")
    image[8:12] = (0x00000201).to_bytes(4, "little")
    image[12:16] = (0x000000ED).to_bytes(4, "little")
    # sprinkle code-like bytes
    image[0x40 : 0x50] = bytes(range(0x10, 0x20))
    image[0x60:0x64] = bytes.fromhex("13981389")
    # encode with the real key
    key = bytes.fromhex("a8f3737d")
    return bytes(b ^ key[i % 4] for i, b in enumerate(image))


def make_synthetic_intel_hex() -> bytes:
    """A tiny valid Intel HEX text with two data records and EOF."""
    def rec(length: int, addr: int, rectype: int, data: bytes) -> str:
        body = bytes([length, (addr >> 8) & 0xFF, addr & 0xFF, rectype]) + data
        chk = (-sum(body)) & 0xFF
        return f":{(body + bytes([chk])).hex()}"

    lines = [
        rec(4, 0x0000, 0x00, bytes.fromhex("deadbeef")),
        rec(4, 0x0004, 0x00, bytes.fromhex("cafebabe")),
        rec(0, 0x0000, 0x01, b""),
    ]
    return ("\r\n".join(lines) + "\r\n").encode("ascii")


def main() -> None:
    os.makedirs(FIXTURES, exist_ok=True)
    sn8 = make_synthetic_sn8_container()
    with open(os.path.join(FIXTURES, "synthetic_sn8_container.bin"), "wb") as stream:\n        stream.write(sn8)
    hexf = make_synthetic_intel_hex()
    with open(os.path.join(FIXTURES, "synthetic_intel_hex.hex"), "wb") as stream:\n        stream.write(hexf)
    print("fixtures written:", os.listdir(FIXTURES))


if __name__ == "__main__":
    main()
