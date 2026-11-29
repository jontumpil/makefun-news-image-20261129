"""Renderer for the Sunday 29 November 2026 front page.

Pure standard library: a small RGB canvas, a hand-made 5x7 bitmap
font (each glyph stamped exactly once), simple shape drawing for the
scenes, a dot-matrix world map, and a PNG encoder built on zlib and
struct.  Everything is deterministic: fixed layout, fixed colours,
no clocks and no randomness.
"""

import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (247, 242, 231)
PAPER_DARK = (232, 222, 198)
INK = (24, 24, 28)
GREY = (96, 92, 84)
RED = (164, 32, 28)
BLUE = (30, 70, 140)
GREEN = (28, 110, 60)
GOLD = (176, 128, 20)
LIGHT = (255, 252, 244)


class Canvas:
    """A flat RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = colour[0]
            self.px[i + 1] = colour[1]
            self.px[i + 2] = colour[2]

    def rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, colour)

    def frame(self, x, y, w, h, colour, t=1):
        for k in range(t):
            self.rect(x + k, y + k, w - 2 * k, 1, colour)
            self.rect(x + k, y + h - 1 - k, w - 2 * k, 1, colour)
            self.rect(x + k, y + k, 1, h - 2 * k, colour)
            self.rect(x + w - 1 - k, y + k, 1, h - 2 * k, colour)

    def line(self, x0, y0, x1, y1, colour, t=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            for dx in range(t):
                for dy in range(t):
                    self.set(x + dx, y + dy, colour)

    def circle(self, cx, cy, r, colour, fill=False):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if fill and d2 <= r * r:
                    self.set(xx, yy, colour)
                elif not fill and r * r - 2 * r <= d2 <= r * r + 2 * r:
                    self.set(xx, yy, colour)

    def tri(self, x, y, w, h, colour):
        for row in range(h):
            span = w * (row + 1) // h
            for xx in range(x + (w - span) // 2, x + (w + span) // 2):
                self.set(xx, y + row, colour)


def encode_png(canvas):
    """Encode the canvas as a deterministic PNG byte string."""
    raw = bytearray()
    row_bytes = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        start = y * row_bytes
        raw.extend(canvas.px[start:start + row_bytes])

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------- font
# 5x7 glyphs, one string per row, '#' = ink.  Each glyph is drawn once.

_FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("####.", "#..##", "#...#", "#...#", "#...#", "#..##", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
}

_FONT.update({
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".##..", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".#.#."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#.##", "#..##"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
})


def draw_text(cv, x, y, text, colour=INK, scale=1):
    """Draw one line of text; every glyph is stamped exactly once."""
    cx = x
    for ch in text.upper():
        glyph = _FONT.get(ch, _FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "#":
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, colour)
        cx += 6 * scale
    return cx


def text_width(text, scale=1):
    return len(text) * 6 * scale


def wrap(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if len(trial) <= max_chars:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_block(cv, x, y, text, colour, scale, max_chars, line_gap=9, max_lines=99):
    lines = wrap(text, max_chars)[:max_lines]
    for i, line in enumerate(lines):
        draw_text(cv, x, y + i * line_gap * scale, line, colour, scale)
    return y + len(lines) * line_gap * scale


# -------------------------------------------------------------- scenes
# Small hand-drawn scenes: simple shapes inside a w x h box at (x, y).

def scene(cv, kind, x, y, w=64, h=40):
    cv.rect(x, y, w, h, LIGHT)
    cv.frame(x, y, w, h, GREY)
    cx = x + w // 2
    base = y + h - 6
    if kind == "ballot":
        cv.rect(x + 14, base - 16, 36, 16, BLUE)
        cv.rect(x + 20, base - 20, 24, 5, PAPER_DARK)
        cv.line(x + 26, y + 6, x + 38, base - 22, INK)
        cv.rect(x + 24, y + 4, 16, 10, LIGHT)
        cv.frame(x + 24, y + 4, 16, 10, RED)
    elif kind == "flags":
        for i, col in enumerate((RED, BLUE, GREEN)):
            fx = x + 10 + i * 18
            cv.line(fx, y + 6, fx, base, INK)
            cv.rect(fx, y + 6, 12, 8, col)
    elif kind == "parliament":
        cv.tri(x + 12, y + 6, 40, 10, GOLD)
        for i in range(4):
            cv.rect(x + 14 + i * 10, y + 16, 4, 14, INK)
        cv.rect(x + 10, base - 2, 44, 3, INK)
    elif kind == "building":
        cv.rect(x + 12, y + 8, 16, 24, GREY)
        cv.rect(x + 34, y + 14, 18, 18, BLUE)
        for r in range(3):
            for c in range(2):
                cv.rect(x + 16 + c * 7, y + 12 + r * 7, 4, 4, GOLD)
    elif kind == "school":
        cv.rect(x + 14, y + 16, 36, 16, PAPER_DARK)
        cv.tri(x + 10, y + 8, 44, 9, RED)
        cv.rect(x + 28, y + 22, 8, 10, INK)
        cv.line(x + 32, y + 2, x + 32, y + 8, INK)
        cv.rect(x + 32, y + 2, 9, 5, RED)
    elif kind == "clinic":
        cv.rect(x + 12, y + 10, 40, 22, LIGHT)
        cv.frame(x + 12, y + 10, 40, 22, INK)
        cv.rect(cx - 3, y + 14, 6, 14, RED)
        cv.rect(cx - 7, y + 18, 14, 6, RED)
    elif kind == "ship":
        cv.rect(x + 8, base - 10, 48, 8, INK)
        cv.rect(x + 26, base - 18, 12, 8, RED)
        cv.rect(x + 14, base - 15, 8, 5, BLUE)
        for i in range(4):
            cv.line(x + 8 + i * 13, base + 2, x + 14 + i * 13, base + 2, BLUE)
    elif kind == "chart":
        cv.line(x + 10, base, x + 54, base, INK)
        cv.line(x + 10, y + 6, x + 10, base, INK)
        pts = [(12, base - 4), (24, base - 8), (34, base - 12), (46, base - 22), (54, y + 8)]
        for a, b in zip(pts, pts[1:]):
            cv.line(a[0], a[1], b[0], b[1], RED, 2)
    elif kind == "drone":
        cv.rect(cx - 12, y + 14, 24, 6, INK)
        cv.line(x + 8, y + 10, x + 56, y + 10, GREY)
        for fx in (x + 8, x + 52):
            cv.line(fx, y + 6, fx + 4, y + 6, INK)
            cv.line(fx, y + 14, fx + 4, y + 14, INK)
        cv.circle(cx, base - 4, 3, BLUE)
    elif kind == "balloon":
        cv.circle(cx, y + 14, 10, RED, fill=True)
        cv.line(cx - 4, y + 23, cx, base, INK)
        cv.line(cx + 4, y + 23, cx, base, INK)
        cv.rect(cx - 4, base - 4, 8, 5, GOLD)
    elif kind == "storm":
        cv.circle(x + 18, y + 12, 7, GREY, fill=True)
        cv.circle(x + 28, y + 10, 9, GREY, fill=True)
        cv.circle(x + 40, y + 12, 7, GREY, fill=True)
        for i in range(4):
            sx = x + 14 + i * 11
            cv.line(sx, y + 22, sx - 3, base, BLUE)
    elif kind == "plane":
        cv.line(x + 8, base - 8, x + 56, base - 16, INK, 2)
        cv.tri(x + 40, base - 22, 14, 8, BLUE)
        cv.rect(x + 10, base - 12, 10, 6, RED)
        for i in range(4):
            cv.circle(x + 22 + i * 8, base - 13, 1, GOLD, fill=True)
    elif kind == "trophy":
        cv.rect(cx - 9, y + 6, 18, 14, GOLD)
        cv.line(cx - 9, y + 10, cx - 15, y + 8, GOLD, 2)
        cv.line(cx + 9, y + 10, cx + 15, y + 8, GOLD, 2)
        cv.rect(cx - 2, y + 20, 4, 6, GOLD)
        cv.rect(cx - 8, base - 4, 16, 4, INK)
    elif kind == "ball":
        cv.circle(cx, y + 18, 11, INK)
        cv.circle(cx, y + 18, 4, LIGHT, fill=True)
        cv.line(x + 8, base, x + 56, base, GREEN, 2)
    elif kind == "wave":
        for r in range(3):
            for i in range(4):
                cv.line(x + 8 + i * 13, y + 12 + r * 8, x + 14 + i * 13, y + 8 + r * 8, BLUE, 2)
                cv.line(x + 14 + i * 13, y + 8 + r * 8, x + 20 + i * 13, y + 12 + r * 8, BLUE, 2)
    elif kind == "satellite":
        cv.rect(cx - 6, y + 14, 12, 10, GREY)
        cv.rect(cx - 22, y + 12, 14, 14, BLUE)
        cv.rect(cx + 8, y + 12, 14, 14, BLUE)
        cv.line(cx, y + 24, cx, base - 4, RED)
        cv.circle(cx, base - 3, 2, RED, fill=True)
    elif kind == "gavel":
        cv.line(x + 16, base - 6, x + 40, y + 10, GOLD, 3)
        cv.rect(x + 36, y + 6, 12, 8, INK)
        cv.rect(x + 12, base - 4, 30, 3, INK)
    elif kind == "tree":
        cv.rect(cx - 2, y + 20, 4, 12, INK)
        cv.circle(cx, y + 14, 10, GREEN, fill=True)
        cv.circle(cx - 9, y + 19, 6, GREEN, fill=True)
        cv.circle(cx + 9, y + 19, 6, GREEN, fill=True)
    elif kind == "boat":
        cv.tri(x + 28, y + 4, 16, 16, RED)
        cv.rect(x + 12, base - 8, 40, 6, INK)
        cv.line(x + 8, base + 2, x + 56, base + 2, BLUE, 2)
    else:  # "sun" fallback
        cv.circle(cx, y + 18, 8, GOLD, fill=True)
        for a in range(8):
            import math
            dx = int(13 * math.cos(a * 0.785))
            dy = int(13 * math.sin(a * 0.785))
            cv.line(cx + dx, y + 18 + dy, cx + dx, y + 18 + dy, GOLD, 2)


# ------------------------------------------------------------ world map
_CONTINENTS = (
    (7, 4, 6, 3),    # North America
    (12, 11, 3, 4),  # South America
    (24, 3, 3, 2),   # Europe
    (26, 9, 4, 4),   # Africa
    (36, 4, 8, 3),   # Asia
    (38, 8, 3, 2),   # Southeast Asia
    (43, 13, 4, 2),  # Oceania
)

_REGION_SPOTS = {
    "North America": (6, 4), "Central America": (8, 7),
    "South America": (12, 11), "Western Europe": (23, 3),
    "Southern Europe": (24, 5), "Eastern Europe": (27, 4),
    "Middle East": (30, 6), "Central Asia": (33, 5),
    "East Asia": (40, 4), "Southeast Asia": (38, 8),
    "West Africa": (23, 9), "Central Africa": (26, 10),
    "East Africa": (29, 10), "Southern Africa": (26, 13),
    "Africa": (27, 9), "Oceania": (43, 13),
}


def draw_map(cv, x, y, stories):
    draw_text(cv, x, y, "WHERE IT HAPPENED - WORLD MAP", INK, 1)
    top = y + 12
    counts = {}
    for rec in stories:
        counts[rec[1]] = counts.get(rec[1], 0) + 1
    for (ccx, ccy, rx, ry) in _CONTINENTS:
        for row in range(ccy - ry, ccy + ry + 1):
            for col in range(ccx - rx, ccx + rx + 1):
                dx = (col - ccx) / float(rx + 1)
                dy = (row - ccy) / float(ry + 1)
                if dx * dx + dy * dy <= 1.0:
                    cv.rect(x + col * 6, top + row * 6, 4, 4, PAPER_DARK)
    for region, n in sorted(counts.items()):
        spot = _REGION_SPOTS.get(region)
        if spot is None:
            continue
        mx = x + spot[0] * 6
        my = top + spot[1] * 6
        cv.rect(mx - 2, my - 2, 8, 8, RED)
        draw_text(cv, mx + 8, my - 2, str(n), RED, 1)
    draw_text(cv, x, top + 16 * 6 + 6,
              "RED SQUARE + NUMBER = STORIES FROM THAT REGION", GREY, 1)


# -------------------------------------------------------------- layout

_SCENE_KINDS = (
    "ballot", "flags", "parliament", "building", "school", "clinic",
    "parliament", "ship", "chart", "drone", "balloon", "storm",
    "plane", "trophy",
)
_SCENE_CAPS = (
    "SPAIN VOTES TODAY", "TAIWAN COUNT ENDS", "NZ COALITION TALKS",
    "VICTORIA CHANGES HANDS", "MYANMAR STRIKES", "GAZA CLINIC FUNERALS",
    "ISRAEL UNITY TALKS", "HORMUZ TANKERS AFIRE", "RIAL AT RECORD LOW",
    "UKRAINE DRONE CLAIM", "MACY'S PARADE AT 100", "US STORMS CUT POWER",
    "WINGS CLIP AT REAGAN", "WALES ROUT JAPAN",
)
_SCENE_STORY_IDX = (0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 13, 14, 15, 24)


def build_page(stories):
    n_stories, n_regions, n_fields = len(stories), 0, 0
    regs = set()
    flds = set()
    for rec in stories:
        regs.add(rec[1])
        flds.add(rec[2])
    n_regions, n_fields = len(regs), len(flds)

    cv = Canvas(WIDTH, HEIGHT, PAPER)
    cv.frame(2, 2, WIDTH - 4, HEIGHT - 4, INK, 2)

    # masthead
    title = "THE SUNDAY WORLD GAZETTE"
    draw_text(cv, (WIDTH - text_width(title, 3)) // 2, 10, title, INK, 3)
    date = "SUNDAY 29 NOVEMBER 2026"
    draw_text(cv, (WIDTH - text_width(date, 2)) // 2, 38, date, RED, 2)
    sub = "%d STORIES - %d REGIONS - %d FIELDS - EVERY STORY DATED 29 NOVEMBER 2026" % (
        n_stories, n_regions, n_fields)
    draw_text(cv, (WIDTH - text_width(sub, 1)) // 2, 66, sub, GREY, 1)
    cv.rect(10, 78, WIDTH - 20, 2, INK)

    # lead stories: first, second and fifth stories get the big boxes
    lead_idx = (0, 1, 4)
    for k, idx in enumerate(lead_idx):
        rec = stories[idx]
        bx = 10 + k * 338
        cv.frame(bx, 86, 330, 104, INK)
        cv.rect(bx, 86, 330, 14, PAPER_DARK)
        draw_text(cv, bx + 6, 90, "LEAD - " + rec[2].upper(), RED, 1)
        draw_block(cv, bx + 6, 104, rec[0].upper(), INK, 1, 52, 9, 2)
        draw_block(cv, bx + 6, 124, rec[6], GREY, 1, 52, 9, 4)
        draw_text(cv, bx + 6, 176, (rec[1] + " - " + rec[3] + " - " + rec[4]).upper(), BLUE, 1)

    # scene gallery: two rows of seven hand-drawn scenes
    gy = 198
    draw_text(cv, 10, gy, "THE DAY IN PICTURES - SCENES FROM SUNDAY'S STORIES", INK, 1)
    for r in range(2):
        for c in range(7):
            k = r * 7 + c
            cell_x = 10 + c * 144
            cell_y = gy + 12 + r * 62
            scene(cv, _SCENE_KINDS[k], cell_x + 38, cell_y, 64, 40)
            cap = _SCENE_CAPS[k]
            draw_text(cv, cell_x + (144 - text_width(cap, 1)) // 2, cell_y + 44, cap, INK, 1)
            draw_text(cv, cell_x + (144 - text_width("SCENE " + str(k + 1), 1)) // 2,
                      cell_y + 53, "SCENE " + str(k + 1), GREY, 1)

    # story grid: four columns, eleven rows
    grid_y = 344
    cv.rect(10, grid_y - 6, WIDTH - 20, 2, INK)
    draw_text(cv, 10, grid_y, "ALL OF SUNDAY'S NEWS - HEADLINE AND KEY FACT", INK, 1)
    top = grid_y + 12
    for i, rec in enumerate(stories):
        col = i % 4
        row = i // 4
        cx0 = 10 + col * 253
        cy0 = top + row * 42
        cv.frame(cx0, cy0, 247, 38, PAPER_DARK)
        draw_block(cv, cx0 + 4, cy0 + 3, rec[0].upper(), INK, 1, 39, 8, 2)
        draw_block(cv, cx0 + 4, cy0 + 20, rec[6], GREY, 1, 39, 8, 2)

    # bottom band: map, timeline, date check
    band_y = top + 11 * 42 + 8
    cv.rect(10, band_y - 4, WIDTH - 20, 2, INK)
    draw_map(cv, 10, band_y + 4, stories)

    tx = 330
    draw_text(cv, tx, band_y + 4, "SUNDAY BY THE HOUR (UTC)", INK, 1)
    events = sorted(stories, key=lambda r: (r[5], r[0]))[:13]
    for j, rec in enumerate(events):
        label = "%02d:00 %s" % (rec[5], rec[0].upper())
        if len(label) > 52:
            label = label[:52].rsplit(" ", 1)[0]
        draw_text(cv, tx, band_y + 18 + j * 10, label, GREY, 1)

    dx = 690
    draw_text(cv, dx, band_y + 4, "DATE CHECK", RED, 1)
    check_lines = (
        "EVERY STORY ON THIS PAGE IS",
        "DATED SUNDAY 29 NOVEMBER 2026,",
        "AS REPORTED BY ITS SOURCE.",
        "",
        "SOURCES: REUTERS, BBC NEWS, AL",
        "JAZEERA, CNA, NZ HERALD, NZ",
        "POLICE, AFP AND ABC VIA EIN,",
        "MEDIARELEASE AUSTRALIA.",
        "",
        "CONFIRMED = OFFICIAL OR MULTI-",
        "WIRE. REPORTED = SINGLE SOURCE,",
        "PRINTED AS REPORTED, NO HYPE.",
        "",
        "%d STORIES - %d REGIONS" % (n_stories, n_regions),
        "%d FIELDS OF NEWS" % n_fields,
    )
    for j, line in enumerate(check_lines):
        draw_text(cv, dx, band_y + 18 + j * 10, line, INK, 1)

    foot = "THE SUNDAY WORLD GAZETTE - COMPILED FROM WIRE REPORTING OF 29 NOVEMBER 2026 - ONE PAGE, THE WHOLE DAY"
    draw_text(cv, (WIDTH - text_width(foot, 1)) // 2, HEIGHT - 14, foot, GREY, 1)
    return encode_png(cv)
