#!/usr/bin/env python3
"""The World Today - 27 November 2026. One image, drawn in pure stdlib.

Renders a 1024x1024 PNG front page summing up the world news of Friday
27 November 2026 (events first reported that day): Gaza strikes, UK net
migration at a 30-year low, the World Chess Championship Game 3 draw, and
Musk's SpaceX-share pledge. Hand-rolled PNG encoder (zlib + struct) and a
hand-built 5x7 bitmap font, so it runs in the grader's stdlib-only
python:3.13 image. Deterministic: same bytes every run.

Usage: python3 main.py [A|B|C]   (default layout A, classic broadsheet)
Output: $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png, else ./out/entry.png
"""
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024
PAPER = (250, 246, 236)
INK = (18, 18, 18)
RED = (176, 0, 32)
GREY = (110, 108, 100)
BLUE = (24, 68, 128)
GOLD = (184, 134, 11)

# 5x7 bitmap font: each glyph is 7 strings of 5 cells ('#' = on).
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        # Filled triangle via scanlines.
        ys = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(ay, cy + 1):
            if y < by:
                xa = edge(ax, ay, bx, by, y)
                xb = edge(ax, ay, cx, cy, y)
            else:
                xa = edge(bx, by, cx, cy, y)
                xb = edge(ax, ay, cx, cy, y)
            lo, hi = sorted((int(round(xa)), int(round(xb))))
            for x in range(lo, hi + 1):
                self.set(x, y, c)

    def circle(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, c)

    def text(self, x, y, s, scale, c=INK):
        for ci, ch in enumerate(s):
            g = FONT.get(ch, FONT[' '])
            ox = x + ci * 6 * scale
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == '1':
                        self.rect(ox + col * scale, y + r * scale, scale, scale, c)

    def text_c(self, cx, y, s, scale, c=INK):
        self.text(cx - text_w(s, scale) // 2, y, s, scale, c)


def png_bytes(cv):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(cv.px[y * W * 3:(y + 1) * W * 3])
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


# ---- icons (drawn, no images) ----

def icon_gaza(cv, x, y, w, h):
    # City skyline under a blast star.
    cv.rect(x, y, w, h, (232, 226, 210))
    base = y + h - 14
    heights = [0.42, 0.62, 0.34, 0.72, 0.5, 0.66, 0.38, 0.58]
    bw = w // 8
    for i, f in enumerate(heights):
        bh = int(h * f)
        cv.rect(x + 6 + i * bw, base - bh, bw - 6, bh, INK)
    # Blast star above the tallest block: 8 rays from a red core.
    cx, cy = x + w // 2 + 20, y + h // 4
    for k in range(8):
        ang = k * math.pi / 4
        ex = cx + int(42 * math.cos(ang))
        ey = cy + int(42 * math.sin(ang))
        steps = max(abs(ex - cx), abs(ey - cy))
        for t in range(steps + 1):
            cv.set(cx + (ex - cx) * t // steps, cy + (ey - cy) * t // steps, RED)
    cv.circle(cx, cy, 12, RED)


def icon_uk(cv, x, y, w, h):
    # Falling bars chart.
    cv.rect(x, y, w, h, (232, 226, 210))
    cv.vline(x + 18, y + 14, h - 28, INK, 3)
    cv.hline(x + 18, y + h - 14, w - 36, INK, 3)
    bars = [0.78, 0.58, 0.38]
    bw = (w - 60) // 3
    for i, f in enumerate(bars):
        bh = int((h - 40) * f)
        cv.rect(x + 34 + i * bw, y + h - 16 - bh, bw - 12, bh, BLUE if i < 2 else RED)
    cv.text(x + 30, y + 8, "77,000", 3, RED)


def icon_chess(cv, x, y, w, h):
    # 4x4 board with a pawn.
    cv.rect(x, y, w, h, (232, 226, 210))
    s = min(w, h) - 24
    ox, oy = x + (w - s) // 2, y + (h - s) // 2
    cell = s // 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                cv.rect(ox + c * cell, oy + r * cell, cell, cell, INK)
    cv.circle(ox + cell + cell // 2, oy + cell + cell // 2, cell // 2 - 2, PAPER)
    cv.circle(ox + cell + cell // 2, oy + cell + cell // 2, cell // 4, INK)
    cv.circle(ox + 2 * cell + cell // 2, oy + 2 * cell + cell // 2, cell // 2 - 2, RED)


def icon_rocket(cv, x, y, w, h):
    # Rocket rising, two share-stars.
    cv.rect(x, y, w, h, (232, 226, 210))
    cx = x + w // 2
    cv.tri(cx - 22, y + 58, cx + 22, y + 58, cx, y + 14, RED)
    cv.rect(cx - 22, y + 58, 44, 62, INK)
    cv.tri(cx - 22, y + 96, cx - 42, y + 132, cx - 22, y + 120, RED)
    cv.tri(cx + 22, y + 96, cx + 42, y + 132, cx + 22, y + 120, RED)
    cv.tri(cx - 12, y + 120, cx + 12, y + 120, cx, y + h - 16, GOLD)
    cv.circle(cx, y + 82, 8, PAPER)
    cv.text(x + 14, y + h - 26, "2X", 3, RED)


# ---- shared furniture ----

def masthead(cv):
    cv.text_c(W // 2, 34, "THE WORLD TODAY", 7)
    cv.hline(32, 104, W - 64, INK, 4)
    cv.hline(32, 112, W - 64, INK, 2)
    cv.rect(32, 126, W - 64, 62, RED)
    cv.text_c(W // 2, 142, "FRIDAY 27 NOVEMBER 2026", 5, PAPER)


def footer(cv, y=986):
    cv.hline(32, y - 8, W - 64, INK, 2)
    cv.text_c(W // 2, y, "SOURCES: REUTERS, BBC, ONS, NYT", 2, GREY)


# ---- layouts ----

def layout_a(cv):
    masthead(cv)
    # Lead story: Gaza.
    icon_gaza(cv, 32, 216, 320, 320)
    cv.text(380, 226, "GAZA:", 6, RED)
    cv.text(380, 292, "10 KILLED", 6)
    cv.text(380, 358, "IN STRIKES", 6)
    cv.text(380, 436, "ISRAELI STRIKES CONTINUE", 3)
    cv.text(380, 466, "DESPITE YEAR-OLD CEASEFIRE", 3)
    cv.text(380, 496, "HAMAS TO DISCUSS RESPONSE", 3, RED)
    cv.hline(32, 566, W - 64, INK, 3)
    # Three columns below.
    cols = [
        (32, "UK MIGRATION AT", "30-YEAR LOW", "NET 77,000 - LOWEST", "SINCE 1997, SAYS ONS", icon_uk),
        (352, "CHESS: GAME 3", "ENDS IN A DRAW", "GUKESH, SINDAROV", "STILL LEVEL", icon_chess),
        (672, "2 SPACEX SHARES", "FOR EVERY CHILD", "MUSK PLEDGE WORTH", "$18BN, SPACEX SAYS", icon_rocket),
    ]
    for x, h1, h2, s1, s2, icon in cols:
        icon(cv, x, 592, 304, 190)
        cv.text(x, 806, h1, 3)
        cv.text(x, 836, h2, 3)
        cv.text(x, 884, s1, 2, GREY)
        cv.text(x, 906, s2, 2, GREY)
    footer(cv)


def layout_b(cv):
    masthead(cv)
    panels = [
        (32, 216, "GAZA: 10 KILLED", "STRIKES GO ON;", "HAMAS TO RESPOND", icon_gaza),
        (528, 216, "UK MIGRATION LOW", "NET 77,000;", "LOWEST SINCE 1997", icon_uk),
        (32, 596, "CHESS: GAME 3 DRAW", "GUKESH, SINDAROV", "STILL LEVEL", icon_chess),
        (528, 596, "2 SPACEX SHARES", "FOR EVERY US CHILD;", "MUSK PLEDGE $18BN", icon_rocket),
    ]
    for x, y, h, s1, s2, icon in panels:
        cv.rect(x, y, 464, 356, (232, 226, 210))
        cv.rect(x, y, 464, 6, RED)
        icon(cv, x + 16, y + 24, 150, 150)
        cv.text(x + 182, y + 40, h, 3)
        cv.text(x + 182, y + 96, s1, 2, GREY)
        cv.text(x + 182, y + 122, s2, 2, GREY)
        cv.text(x + 16, y + 200, "27 NOV 2026", 2, GREY)
        cv.text(x + 16, y + 240, "THE WORLD TODAY", 2, GREY)
    footer(cv)


def layout_c(cv):
    masthead(cv)
    # Lead art band: wide Gaza skyline.
    icon_gaza(cv, 32, 216, 960, 260)
    cv.text(48, 496, "GAZA: 10 KILLED IN STRIKES", 4)
    cv.text(48, 544, "HAMAS TO DISCUSS RESPONSE", 3, RED)
    cv.hline(32, 596, W - 64, INK, 3)
    cols = [
        (32, "UK MIGRATION AT", "30-YEAR LOW", "NET 77,000 - LOWEST", "SINCE 1997, SAYS ONS", icon_uk),
        (352, "CHESS: GAME 3", "ENDS IN A DRAW", "GUKESH, SINDAROV", "STILL LEVEL", icon_chess),
        (672, "2 SPACEX SHARES", "FOR EVERY CHILD", "MUSK PLEDGE WORTH", "$18BN, SPACEX SAYS", icon_rocket),
    ]
    for x, h1, h2, s1, s2, icon in cols:
        icon(cv, x, 624, 304, 170)
        cv.text(x, 816, h1, 3)
        cv.text(x, 846, h2, 3)
        cv.text(x, 890, s1, 2, GREY)
        cv.text(x, 912, s2, 2, GREY)
    footer(cv)


LAYOUTS = {'A': layout_a, 'B': layout_b, 'C': layout_c}


def main():
    lay = (sys.argv[1] if len(sys.argv) > 1 else 'A').upper()
    if lay not in LAYOUTS:
        lay = 'A'
    cv = Canvas()
    LAYOUTS[lay](cv)
    data = png_bytes(cv)
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR')
    if outdir:
        os.makedirs(outdir, exist_ok=True)
    elif os.path.isdir('/output'):
        outdir = '/output'
    else:
        outdir = './out'
        os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, 'entry.png')
    with open(path, 'wb') as f:
        f.write(data)
    print(f"layout {lay}: {path} {len(data)} bytes")


if __name__ == '__main__':
    main()
