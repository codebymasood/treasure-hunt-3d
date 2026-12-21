"""Generate small, seamless textures using only the Python standard library."""
from math import cos, sin, pi
from pathlib import Path
import struct
import zlib

OUT = Path(__file__).resolve().parent / "assets"
N = 256


def save_png(name, pixels):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    rows = bytearray()
    for y in range(N):
        rows.append(0)
        for x in range(N):
            rows.extend(max(0, min(255, round(v))) for v in pixels(x, y))
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 2, 0, 0, 0))
    data += chunk(b"IDAT", zlib.compress(bytes(rows), 9))
    data += chunk(b"IEND", b"")
    (OUT / name).write_bytes(data)


def noise(x, y, seed):
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 65535) / 65535


def sand(x, y):
    u, v = 2*pi*x/N, 2*pi*y/N
    dune = 3*sin(3*u + 2*sin(v)) + 2*cos(4*v + sin(2*u))
    grain = (noise(x, y, 4)-.5)*12
    if noise(x, y, 9) > .986:
        grain -= 20
    d = dune + grain
    return (218+d, 180+d, 119+d*.8)


def brick(x, y):
    row = y // 64
    bx = (x + (row % 2)*64) % N
    col, lx, ly = bx // 128, bx % 128, y % 64
    grain = (noise(x, y, 7)-.5)*13
    shade = (noise(col, row, 12)-.5)*17
    edge = min(lx, 127-lx, ly, 63-ly)
    if edge < 3:
        return (83+grain, 73+grain, 58+grain)
    bevel = 13 if ly < 7 or lx < 6 else -8 if ly > 58 else 0
    d = grain + shade + bevel
    return (153+d, 122+d, 82+d*.8)


def water(x, y):
    u, v = 2*pi*x/N, 2*pi*y/N
    wave = sin(4*v + 1.5*sin(2*u)) + .45*sin(9*v + 2*sin(3*u))
    glint = max(0, wave-.8)*20
    grain = (noise(x, y, 3)-.5)*3
    return (32+glint+grain, 112+wave*4+glint+grain, 124+wave*4+glint+grain)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, fn in (("sand.png", sand), ("brick.png", brick), ("water.png", water)):
        save_png(name, fn)
