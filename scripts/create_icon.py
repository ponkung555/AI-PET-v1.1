from __future__ import annotations

import struct
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ICON_PATH = ROOT / "assets" / "ai_pet.ico"


def rgba_to_png(width: int, height: int, pixels: list[tuple[int, int, int, int]]) -> bytes:
    raw_rows = []
    for y in range(height):
        row = bytearray([0])
        for x in range(width):
            row.extend(pixels[y * width + x])
        raw_rows.append(bytes(row))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    payload = zlib.compress(b"".join(raw_rows), 9)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", payload) + chunk(b"IEND", b"")


def rect(
    pixels: list[tuple[int, int, int, int]],
    width: int,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    for y in range(y0, y1):
        for x in range(x0, x1):
            if 0 <= x < width:
                pixels[y * width + x] = color


def make_icon_png(size: int) -> bytes:
    pixels = [(0, 0, 0, 0)] * (size * size)
    scale = size // 32
    orange = (237, 112, 79, 255)
    dark = (13, 13, 13, 255)
    mint = (110, 242, 177, 255)
    blue = (90, 167, 255, 255)
    purple = (143, 124, 255, 255)

    def srect(x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        rect(pixels, size, x0 * scale, y0 * scale, x1 * scale, y1 * scale, color)

    # Claude block
    srect(3, 8, 13, 18, orange)
    srect(1, 11, 15, 16, orange)
    srect(6, 11, 7, 14, dark)
    srect(11, 11, 12, 14, dark)

    # Codex terminal
    srect(14, 8, 28, 18, (32, 36, 44, 255))
    srect(16, 10, 26, 16, (16, 19, 24, 255))
    srect(18, 12, 19, 14, mint)
    srect(23, 12, 24, 14, mint)

    # Gemini spark
    srect(14, 20, 18, 24, purple)
    srect(18, 18, 24, 26, blue)
    srect(24, 20, 28, 24, purple)
    srect(20, 21, 22, 23, (215, 243, 255, 255))

    return rgba_to_png(size, size, pixels)


def write_ico() -> None:
    ICON_PATH.parent.mkdir(parents=True, exist_ok=True)
    images = [(32, make_icon_png(32)), (64, make_icon_png(64)), (128, make_icon_png(128))]
    header = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + len(images) * 16
    entries = []
    payload = []

    for size, png in images:
        entry_size = 0 if size == 256 else size
        entries.append(
            struct.pack(
                "<BBBBHHII",
                entry_size,
                entry_size,
                0,
                0,
                1,
                32,
                len(png),
                offset,
            )
        )
        payload.append(png)
        offset += len(png)

    ICON_PATH.write_bytes(header + b"".join(entries) + b"".join(payload))
    print(ICON_PATH)


if __name__ == "__main__":
    write_ico()
