"""Pure-stdlib front-page renderer for THE WORLD IN ONE DAY, 29 Nov 2026.

Draws a 1024x1024 newspaper page into a deterministic PNG: a 5x7 bitmap
font, simple vector shapes for the 12 drawn scenes, a dot-matrix world map,
a local-time timeline, a DATE CHECK box, and four dense story columns.
No network, no third-party code, no writes outside the caller's output path.
"""

import struct
import unicodedata
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (17, 17, 17)
GREY = (90, 86, 78)
RED = (163, 30, 34)
BLUE = (31, 78, 121)
TEAL = (14, 110, 110)
GOLD = (176, 132, 30)
SKY = (174, 205, 224)
SEA = (46, 110, 150)
SAND = (226, 205, 160)
GREEN = (46, 125, 50)
LIGHT = (238, 232, 218)
RULE = (150, 142, 128)

REGION_COLORS = {
    "Western Europe": BLUE,
    "Eastern Europe": (110, 40, 90),
    "Middle East": RED,
    "East Asia": TEAL,
    "South Asia": (190, 90, 20),
    "Southeast Asia": GREEN,
    "Africa": (120, 80, 20),
    "North America": (40, 60, 140),
    "Latin America": (0, 130, 90),
    "Oceania": (0, 120, 160),
    "Global": GREY,
}

# 5x7 bitmap font: each glyph is 7 rows, each row a 5-bit value (bit 4 = left).
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "*": (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    "_": (0, 0, 0, 0, 0, 0, 0x1F),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "[": (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    "]": (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
}

FONT.update({
    "a": (0, 0, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1E),
    "c": (0, 0, 0x0E, 0x11, 0x10, 0x11, 0x0E),
    "d": (0x01, 0x01, 0x0D, 0x13, 0x11, 0x11, 0x0F),
    "e": (0, 0, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    "g": (0, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x11),
    "i": (0x04, 0, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0, 0, 0x1A, 0x15, 0x15, 0x15, 0x15),
    "n": (0, 0, 0x16, 0x19, 0x11, 0x11, 0x11),
    "o": (0, 0, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0, 0, 0x1E, 0x11, 0x1E, 0x10, 0x10),
    "q": (0, 0, 0x0D, 0x13, 0x0F, 0x01, 0x01),
    "r": (0, 0, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0, 0, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    "u": (0, 0, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0, 0, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0, 0, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "x": (0, 0, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0, 0, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0, 0, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    "\u2022": (0, 0x04, 0x0E, 0x0E, 0x0E, 0x04, 0),
    "x": (0, 0, 0x11, 0x0A, 0x04, 0x0A, 0x11),
})


def normalize(text):
    """Strip accents and map punctuation to glyphs the font carries."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    table = {
        "\u2014": "-", "\u2013": "-", "\u2019": "'", "\u2018": "'",
        "\u201c": '"', "\u201d": '"', "\u00b7": "\u2022",
        "\u00d7": "x", "\u00b0": "o", "\u2026": "...",
    }
    return "".join(table.get(c, c) for c in text)


class Canvas:
    """An RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            if yy < 0 or yy >= self.h:
                continue
            base = (yy * self.w + max(x, 0)) * 3
            span = min(x + w, self.w) - max(x, 0)
            if span > 0:
                self.px[base:base + span * 3] = bytes(color) * span

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d2 <= r * r:
                    self.set(xx, yy, color)
                elif not fill and abs(d2 - r * r) <= r:
                    self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, color)


def png_bytes(canvas):
    """Encode the canvas as a deterministic PNG (filter 0, level 9)."""
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def text_width(text, scale=1, pitch=6):
    """Pixel width of text at the given scale and pitch."""
    return len(normalize(text)) * pitch * scale


def draw_text(cv, x, y, text, color, scale=1, bold=False, pitch=6):
    """Draw text once, left-aligned, single pass. Returns width used."""
    text = normalize(text)
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            cx += pitch * scale
            continue
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    for sy in range(scale):
                        for sx in range(scale):
                            cv.set(cx + col * scale + sx, y + row * scale + sy, color)
                            if bold:
                                cv.set(cx + col * scale + sx + 1,
                                       y + row * scale + sy, color)
        cx += pitch * scale
    return cx - x


def draw_text_centered(cv, cx, y, text, color, scale=1, bold=False):
    draw_text(cv, cx - text_width(text, scale) // 2, y, text, color, scale, bold)


def wrap_text(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    words = normalize(text).split()
    lines = []
    cur = ""
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(cv, x, y, text, color, max_chars, line_h=7, scale=1, bold=False,
                 pitch=6):
    """Draw wrapped text, one pass, no re-stamping. Returns lines drawn."""
    lines = wrap_text(text, max_chars)
    for i, line in enumerate(lines):
        draw_text(cv, x, y + i * line_h, line, color, scale, bold, pitch)
    return len(lines)


# ---------------------------------------------------------------- scenes

def scene_ballot(cv, x, y, w, h):
    """Spain: ballot box with red-yellow-red stripes and a ballot."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 12, w, 12, (120, 160, 90))
    bx, by, bw, bh = x + w // 2 - 34, y + h - 42, 68, 30
    cv.rect(bx, by, bw, bh, (250, 248, 240))
    cv.rect(bx, by, bw, 6, RED)
    cv.rect(bx, by + 6, bw, 6, GOLD)
    cv.rect(bx, by + 12, bw, 6, RED)
    cv.rect(bx + 14, by - 2, 40, 5, INK)
    cv.rect(bx + 24, by - 8, 20, 10, (255, 255, 255))
    cv.line(bx + 24, by - 8, bx + 44, by - 8, INK)
    cv.line(bx + 44, by - 8, bx + 44, by + 2, INK)
    cv.line(bx + 24, by - 8, bx + 24, by + 2, INK)
    cv.line(bx + 28, by - 5, bx + 40, by + 1, RED)
    cv.line(bx + 40, by - 5, bx + 28, by + 1, RED)


def scene_taipei(cv, x, y, w, h):
    """Taiwan: Taipei 101-style tower and ballot slip."""
    cv.rect(x, y, w, h, (200, 220, 235))
    cv.circle(x + w - 26, y + 12, 8, GOLD)
    for i, bw in enumerate((10, 14, 18, 22, 26)):
        by = y + h - 14 - i * 9
        cv.rect(x + w // 2 - bw // 2, by, bw, 8, TEAL)
    cv.rect(x + w // 2 - 2, y + h - 62, 4, 10, INK)
    for bx in (x + 8, x + w - 40):
        cv.rect(bx, y + h - 26, 22, 14, (120, 130, 140))
    cv.rect(x + 8, y + h - 12, w - 16, 2, INK)
    cv.rect(x + w // 2 - 30, y + 8, 18, 12, (255, 255, 255))
    cv.line(x + w // 2 - 27, y + 17, x + w // 2 - 16, y + 11, RED)
    cv.line(x + w // 2 - 16, y + 11, x + w // 2 - 14, y + 18, RED)


def scene_tanker(cv, x, y, w, h):
    """Hormuz: oil tanker on waves beside a spiked naval mine."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 16, w, 16, SEA)
    cv.hline(x + 6, y + h - 10, w - 12, (255, 255, 255))
    cv.hline(x + 20, y + h - 6, w - 40, (255, 255, 255))
    hx, hy, hw = x + 14, y + h - 42, w - 60
    cv.rect(hx, hy, hw, 18, (60, 60, 60))
    cv.rect(hx + hw - 22, hy - 14, 18, 14, (250, 248, 240))
    cv.rect(hx + 6, hy - 10, 10, 10, RED)
    cv.line(hx + 6, hy - 10, hx + 16, hy - 10, INK)
    mx, my = x + w - 26, y + 16
    cv.circle(mx, my, 9, INK)
    for dx, dy in ((-11, 0), (11, 0), (0, -11), (0, 11), (-8, -8), (8, -8), (-8, 8), (8, 8)):
        cv.line(mx, my, mx + dx, my + dy, INK)
    cv.circle(mx, my, 3, RED)


def scene_pagoda(cv, x, y, w, h):
    """Myanmar: pagoda silhouette with smoke columns."""
    cv.rect(x, y, w, h, (240, 220, 190))
    cv.rect(x, y + h - 12, w, 12, (110, 140, 80))
    px = x + w // 2
    cv.triangle(px - 26, y + h - 12, px + 26, y + h - 12, px, y + 8, GOLD)
    cv.rect(px - 18, y + h - 30, 36, 18, GOLD)
    cv.rect(px - 2, y + 2, 4, 8, GOLD)
    for sx, sy in ((x + 16, y + 12), (x + w - 22, y + 18)):
        cv.circle(sx, sy, 7, (120, 120, 120))
        cv.circle(sx + 4, sy + 8, 9, (120, 120, 120))
        cv.circle(sx - 2, sy + 16, 6, (140, 140, 140))


def scene_city(cv, x, y, w, h):
    """Gaza: city skyline at dusk with a white flag of truce."""
    cv.rect(x, y, w, h, (235, 200, 170))
    cv.circle(x + w - 24, y + 12, 8, GOLD)
    heights = (26, 40, 32, 48, 36, 22)
    bw = w // 6
    for i, hh in enumerate(heights):
        cv.rect(x + i * bw + 2, y + h - 12 - hh, bw - 4, hh, (70, 70, 80))
        cv.rect(x + i * bw + 6, y + h - 12 - hh + 6, 3, 3, GOLD)
        cv.rect(x + i * bw + 6, y + h - 12 - hh + 14, 3, 3, GOLD)
    cv.rect(x + w - 40, y + 6, 2, 26, INK)
    cv.rect(x + w - 40, y + 6, 22, 10, (255, 255, 255))
    cv.rect(x, y + h - 12, w, 12, (90, 90, 90))


def scene_rugby(cv, x, y, w, h):
    """France v South Africa: rugby ball and posts on green."""
    cv.rect(x, y, w, h, (140, 180, 110))
    cv.rect(x, y + h - 8, w, 8, (110, 160, 90))
    cv.vline(x + w // 2 - 26, y + 4, 20, (255, 255, 255))
    cv.vline(x + w // 2 + 26, y + 4, 20, (255, 255, 255))
    cv.hline(x + w // 2 - 26, y + 22, 52, (255, 255, 255))
    cx, cy = x + w // 2, y + h // 2 + 2
    for dy in range(-7, 8):
        span = int(13 * (1 - (dy / 9.0) ** 2) ** 0.5) if abs(dy) < 9 else 0
        cv.hline(cx - span, cy + dy, span * 2, (250, 240, 220))
    cv.line(cx - 12, cy, cx + 12, cy, RED)
    cv.line(cx - 4, cy - 5, cx - 4, cy + 5, RED)
    cv.line(cx + 4, cy - 5, cx + 4, cy + 5, RED)


def scene_quake(cv, x, y, w, h):
    """Kamchatka: mountain, crack, and seismograph zigzag."""
    cv.rect(x, y, w, h, (210, 220, 230))
    cv.triangle(x + 6, y + h - 8, x + w // 2, y + h - 8, x + w // 4, y + 6, (90, 100, 110))
    cv.triangle(x + w // 2, y + h - 8, x + w - 6, y + h - 8, x + 3 * w // 4, y + 12, (120, 130, 140))
    cv.triangle(x + w // 4 - 8, y + 14, x + w // 4 + 8, y + 14, x + w // 4, y + 6, (255, 255, 255))
    cv.line(x + 4, y + h - 10, x + w // 3, y + h - 16, INK)
    cv.line(x + w // 3, y + h - 16, x + w // 2, y + h - 6, INK)
    cv.line(x + w // 2, y + h - 6, x + 2 * w // 3, y + h - 12, INK)
    pts = [(x + 4, y + h // 2), (x + w // 4, y + h // 2), (x + w // 4 + 6, y + h // 2 - 8),
           (x + w // 4 + 12, y + h // 2 + 8), (x + w // 4 + 18, y + h // 2 - 5),
           (x + w // 4 + 24, y + h // 2), (x + w - 6, y + h // 2)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.line(ax, ay, bx, by, RED)


def scene_virus(cv, x, y, w, h):
    """Ebola: spiked virus particle on a pale field."""
    cv.rect(x, y, w, h, (225, 235, 225))
    cx, cy = x + w // 2, y + h // 2
    for dx, dy in ((-14, -8), (14, -8), (-14, 8), (14, 8), (0, -17), (0, 17), (-17, 0), (17, 0)):
        cv.line(cx, cy, cx + dx, cy + dy, GREEN)
        cv.circle(cx + dx, cy + dy, 2, GREEN)
    cv.circle(cx, cy, 12, (40, 140, 60))
    cv.circle(cx - 4, cy - 4, 3, (20, 90, 40))
    cv.circle(cx + 5, cy + 3, 2, (20, 90, 40))


def scene_football(cv, x, y, w, h):
    """NFL: American football and goalpost under floodlights."""
    cv.rect(x, y, w, h, (30, 60, 110))
    cv.vline(x + 10, y + 4, 16, (255, 255, 255))
    cv.vline(x + w - 10, y + 4, 16, (255, 255, 255))
    cv.hline(x + 10, y + 18, w - 20, (255, 255, 255))
    cv.rect(x, y + h - 8, w, 8, (40, 120, 60))
    cx, cy = x + w // 2, y + h // 2 + 4
    for dy in range(-6, 7):
        span = int(16 * (1 - (dy / 8.0) ** 2) ** 0.5) if abs(dy) < 8 else 0
        cv.hline(cx - span, cy + dy, span * 2, (150, 90, 40))
    cv.line(cx - 10, cy, cx + 10, cy, (255, 255, 255))
    for dx in (-6, -2, 2, 6):
        cv.vline(cx + dx, cy - 3, 6, (255, 255, 255))


def scene_rain(cv, x, y, w, h):
    """Thailand: storm cloud, rain, and flood water."""
    cv.rect(x, y, w, h, (190, 205, 225))
    cx, cy = x + w // 2, y + 10
    cv.circle(cx - 12, cy, 9, (90, 100, 115))
    cv.circle(cx, cy - 3, 11, (90, 100, 115))
    cv.circle(cx + 12, cy, 9, (90, 100, 115))
    cv.rect(cx - 22, cy, 44, 8, (90, 100, 115))
    for dx in (-18, -9, 0, 9, 18):
        cv.line(cx + dx, cy + 12, cx + dx - 2, cy + 20, BLUE)
    cv.rect(x, y + h - 10, w, 10, SEA)
    cv.hline(x + 6, y + h - 6, w - 12, (255, 255, 255))
    cv.rect(x + 6, y + h - 16, 16, 6, (150, 90, 40))
    cv.triangle(x + 6, y + h - 16, x + 22, y + h - 16, x + 14, y + h - 22, (150, 90, 40))


def scene_ski(cv, x, y, w, h):
    """Skiing: slope, gates, and a skier."""
    cv.rect(x, y, w, h, (220, 230, 240))
    cv.triangle(x, y + h, x + w, y + 6, x + w, y + h, (255, 255, 255))
    cv.triangle(x, y + h, x + w // 2, y + 4, x + w // 2, y + h, (200, 215, 230))
    for gx, gy in ((x + w // 3, y + 12), (x + 2 * w // 3, y + 20)):
        cv.vline(gx, gy, 10, RED)
        cv.rect(gx, gy, 8, 4, RED)
    sx, sy = x + w // 2 + 6, y + h // 2 + 4
    cv.circle(sx, sy - 8, 3, INK)
    cv.line(sx, sy - 5, sx - 2, sy + 2, INK)
    cv.line(sx - 2, sy + 2, sx - 6, sy + 8, INK)
    cv.line(sx - 2, sy + 2, sx + 4, sy + 8, INK)
    cv.line(sx, sy - 4, sx + 6, sy - 1, INK)
    cv.line(sx - 6, sy + 9, sx + 8, sy + 10, INK)


def scene_shop(cv, x, y, w, h):
    """Black Friday: shopping bag with a percent tag."""
    cv.rect(x, y, w, h, (250, 235, 200))
    bx, by, bw, bh = x + w // 2 - 16, y + 8, 32, h - 14
    cv.rect(bx, by, bw, bh, RED)
    cv.line(bx + 8, by, bx + 8, by - 4, INK)
    cv.line(bx + bw - 8, by, bx + bw - 8, by - 4, INK)
    cv.line(bx + 8, by - 4, bx + bw - 8, by - 4, INK)
    cv.circle(bx + bw - 6, by + bh - 8, 9, GOLD)
    draw_text(cv, bx + bw - 11, by + bh - 12, "%", INK, 1, True)
    cv.rect(x, y + h - 6, w, 6, (120, 90, 40))


SCENE_DRAW = {
    "ballot": scene_ballot,
    "taipei": scene_taipei,
    "tanker": scene_tanker,
    "pagoda": scene_pagoda,
    "city": scene_city,
    "rugby": scene_rugby,
    "quake": scene_quake,
    "virus": scene_virus,
    "football": scene_football,
    "rain": scene_rain,
    "ski": scene_ski,
    "shop": scene_shop,
}

# Coarse dot-matrix world map, 56 columns x 15 rows.
WORLD_MAP = [
    "                                                        ",
    "      xxxx   xxxxxxxx    xxxxxxxxxx    xxxx   xxxx     ",
    "   xxxxxxxxx xxxxxxxxxx xxxxxxxxxxxxx xxxxxxxxxxxxx    ",
    "    xxxxxxx   xxxxxxx    xxxxxxxxxx    xxxxxxxxxx      ",
    "     xxxxx     xxxx  x    xxxxxxxx      xxxxxxxx       ",
    "      xxx       xx  xxx    xxxxxx        xxxx  xx      ",
    "       x        x    x      xxxx          xx    x      ",
    "   xxxx  xxxx        x      xxx    xxxx   x     xx     ",
    "    xxxxxxxxxx      xx       xx   xxxxxx  xx    x      ",
    "     xxxxxxxx       x        x    xxxxx   x            ",
    "      xxxxxx        x             xxx    x            ",
    "       xxxx                             xx            ",
    "        xx                              x             ",
    "        x                                              ",
    "                                                       ",
]

# Region marker positions on the map grid (col, row), roughly placed.
REGION_MARKERS = {
    "Western Europe": (25, 3),
    "Eastern Europe": (29, 2),
    "Middle East": (32, 4),
    "East Asia": (43, 4),
    "South Asia": (38, 5),
    "Southeast Asia": (42, 7),
    "Africa": (28, 8),
    "North America": (9, 4),
    "Latin America": (14, 9),
    "Oceania": (48, 10),
    "Global": (21, 1),
}


def draw_map(cv, x, y):
    """Dot-matrix world map with one red marker per region."""
    for row, line in enumerate(WORLD_MAP):
        for col, ch in enumerate(line):
            if ch == "x":
                cv.rect(x + col * 5, y + row * 2, 2, 2, (120, 115, 105))
    for region, (col, row) in REGION_MARKERS.items():
        mx = x + col * 5
        my = y + row * 2
        cv.rect(mx - 1, my - 1, 4, 4, RED)


def draw_timeline(cv, stories):
    """Local-time timeline of the day's key moments."""
    y0 = 48
    draw_text(cv, 8, y0, "THE DAY IN LOCAL TIME", GREY, 1, True)
    cv.hline(8, y0 + 11, W - 16, RULE)
    ticks = __import__("stories").TIMELINE
    for i, (t, label) in enumerate(ticks):
        cx = 170 + i * (1008 - 170) // (len(ticks) - 1)
        cv.rect(cx - 2, y0 + 9, 5, 5, RED)
        draw_text(cv, cx - 15, y0, t, INK, 1, True)
        lx = cx - text_width(label, 1) // 2
        lx = max(8, min(lx, W - 8 - text_width(label, 1)))
        draw_text(cv, lx, y0 + 15, label, GREY, 1)


def draw_hero(cv, stories):
    """Two rows of drawn scenes: 5 hero cards, then 7 small scenes."""
    heroes = [s for s in stories.SCENES if s["hero"]]
    small = [s for s in stories.SCENES if not s["hero"]]
    # Row A: hero cards.
    cw, gap = 198, 6
    x0 = (W - (5 * cw + 4 * gap)) // 2
    for i, scene in enumerate(heroes):
        x = x0 + i * (cw + gap)
        cv.rect(x, 72, cw, 70, LIGHT)
        cv.rect(x, 72, cw, 1, RULE)
        cv.rect(x, 141, cw, 1, RULE)
        SCENE_DRAW[scene["kind"]](cv, x + 2, 74, cw - 4, 50)
        lines = wrap_text(scene["caption"], 32)
        for j, line in enumerate(lines[:2]):
            draw_text(cv, x + 4, 126 + j * 7, line, INK, 1, True)
    # Row B: small scenes.
    sw = 140
    x0 = (W - (7 * sw + 6 * gap)) // 2
    for i, scene in enumerate(small):
        x = x0 + i * (sw + gap)
        SCENE_DRAW[scene["kind"]](cv, x, 146, sw, 22)
        draw_text(cv, x, 169, scene["caption"], INK, 1)


def draw_story(cv, x, y, w, story):
    """One story block. Returns the height used."""
    color = REGION_COLORS.get(story["region"], GREY)
    cv.rect(x, y, 4, 60, color)
    tx = x + 8
    head_lines = wrap_text(story["headline"], 40)
    hy = y
    for line in head_lines[:2]:
        draw_text(cv, tx, hy, line, INK, 1, True)
        hy += 7
    sy = hy + 1
    n = draw_wrapped(cv, tx, sy, story["summary"], INK, 50, line_h=7, pitch=5)
    meta = "%s | %s | %s" % (story["region"].upper(), story["source"].upper(),
                             story["tag"])
    draw_text(cv, tx, sy + n * 7 + 1, meta, GREY, 1, pitch=5)
    return (sy + n * 7 + 1 + 7) - y + 2


def render():
    """Build the whole front page and return PNG bytes."""
    import stories

    cv = Canvas(W, H, PAPER)
    # Masthead.
    cv.rect(0, 0, W, 46, INK)
    draw_text_centered(cv, W // 2, 6, stories.META["title"], PAPER, 3, True)
    sub = "%s: %s" % (stories.META["date_line"], stories.META["subtitle"])
    draw_text_centered(cv, W // 2, 31, sub, (220, 215, 200), 1)
    cv.hline(0, 46, W, RED)
    cv.hline(0, 47, W, RED)
    draw_timeline(cv, stories)
    draw_hero(cv, stories)
    # Body: four columns, twelve stories each.
    col_w = 247
    col_x = [8, 261, 514, 767]
    y_top = 180
    y_bottom = 972
    for c in range(4):
        y = y_top
        for story in stories.STORIES[c * 12:(c + 1) * 12]:
            used = draw_story(cv, col_x[c], y, col_w, story)
            y += used
        if y > y_bottom:
            raise SystemExit("column %d overflows by %d px" % (c, y - y_bottom))
    # Footer: map, region key, date check.
    cv.hline(0, 975, W, RULE)
    draw_map(cv, 8, 978)
    draw_text(cv, 8, 1012, "WORLD MAP - 11 REGIONS MARKED", GREY, 1)
    regions = sorted({s["region"] for s in stories.STORIES})
    for i, region in enumerate(regions):
        rx = 310 + (i // 6) * 175
        ry = 980 + (i % 6) * 7
        cv.rect(rx, ry + 1, 5, 5, REGION_COLORS[region])
        draw_text(cv, rx + 8, ry, region.upper(), INK, 1)
    bx = 670
    cv.rect(bx, 978, 346, 42, LIGHT)
    cv.rect(bx, 978, 346, 1, INK)
    cv.rect(bx, 1019, 346, 1, INK)
    cv.rect(bx, 978, 1, 42, INK)
    cv.rect(bx + 345, 978, 1, 42, INK)
    draw_text(cv, bx + 6, 981, "DATE CHECK", RED, 1, True)
    note = ("All 48 stories happened or were first reported on Sunday "
            "29 November 2026. CONFIRMED = verified by the named source. "
            "REPORTED = claimed, not yet independently verified.")
    draw_wrapped(cv, bx + 6, 989, note, INK, 54, line_h=7)
    return png_bytes(cv)


if __name__ == "__main__":
    import sys

    data = render()
    sys.stdout.buffer.write(data)
