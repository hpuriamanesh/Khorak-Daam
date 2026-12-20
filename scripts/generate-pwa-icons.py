"""Generate the Sarchah Nik Daneh app icons using only Python's standard library."""
import math
import struct
import zlib
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "client" / "public"
OUTPUT.mkdir(parents=True, exist_ok=True)
# Ellipses in a 512-unit canvas form a stylized ear of wheat.
grains = [(256, 141, 13, 31, 0)]
for y in (192, 232, 272, 312):
    grains.extend([(232, y, 13, 29, -0.70), (280, y, 13, 29, 0.70)])
shapes = [(x, y, a, b, math.cos(t), math.sin(t)) for x, y, a, b, t in grains]

def pixel(x, y):
    gold = abs(x - 256) < 5 and 158 < y < 380
    for cx, cy, a, b, c, s in shapes:
        dx, dy = x - cx, y - cy
        u, v = c * dx - s * dy, s * dx + c * dy
        if (u / a) ** 2 + (v / b) ** 2 <= 1:
            gold = True
            break
    return (249, 207, 115) if gold else (18, 107, 86)

def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)

def generate(size):
    raw = bytearray()
    scale = 512 / size
    for y in range(size):
        raw.append(0)
        for x in range(size):
            samples = [pixel((x + ox) * scale, (y + oy) * scale)
                       for oy in (0.25, 0.75) for ox in (0.25, 0.75)]
            raw.extend(sum(c[i] for c in samples) // 4 for i in range(3))
    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    (OUTPUT / f"icon-{size}.png").write_bytes(png)

for size in (192, 512):
    generate(size)
