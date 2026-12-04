#!/usr/bin/env python3
"""THE WORLD IN ONE PAGE - Thursday 3 December 2026.

Draws a one-page newspaper front page summing up the world news of
Thursday 3 December 2026. Pure standard library only: a hand-written
5x7 bitmap font and a from-scratch PNG encoder (zlib + struct). No
network, no timestamps, no randomness: two runs write byte-identical
PNGs.
"""
import os
import struct
import zlib

W, H = 1024, 1024
M = 34  # margin
PAPER = (248, 244, 233)
INK = (20, 20, 20)
RED = (140, 29, 24)
GREY = (110, 105, 95)
LIGHT_RULE = (180, 172, 155)

# --- hand-written 5x7 bitmap font -------------------------------------
# Each glyph is 7 rows of 5 characters: '#' is ink, '.' is blank.
# Lowercase letters sit on the baseline (row 6); descenders for g, j,
# p, q, y, ',' and ';' use rows 5-6.
FONT = {
    ' ': [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    '!': ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    '"': [".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."],
    '$': ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    '%': ["#...#", "#..#.", "...#.", "..#..", ".#...", ".#..#", "#...#"],
    '&': [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "'": ["..#..", "..#..", ".....", ".....", ".....", ".....", "....."],
    '(': ["...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"],
    ')': ["##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."],
    ',': [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    '-': [".....", ".....", ".....", ".###.", ".....", ".....", "....."],
    '.': [".....", ".....", ".....", ".....", ".....", ".....", ".##.."],
    '/': ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    '0': [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    '1': ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    '2': [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    '3': [".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."],
    '4': ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    '5': ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    '6': [".###.", "#...#", "#....", "####.", "#...#", "#...#", ".###."],
    '7': ["#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."],
    '8': [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    '9': [".###.", "#...#", "#...#", ".####", "....#", "#...#", ".###."],
    ':': [".....", ".##..", ".....", ".##..", ".....", ".##..", "....."],
    ';': [".....", ".##..", ".....", ".##..", ".##..", ".##..", ".#..."],
    '?': [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    'A': [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'B': ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    'C': [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    'D': ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    'E': ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    'F': ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    'G': [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    'H': ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'I': [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    'J': ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    'K': ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    'L': ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    'M': ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    'N': ["#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"],
    'O': [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'P': ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    'Q': [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    'R': ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    'S': [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    'T': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    'U': ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'V': ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    'W': ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    'X': ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    'Y': ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    'Z': ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    'a': [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    'b': ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    'c': [".....", ".....", ".###.", "#....", "#....", "#...#", ".###."],
    'd': ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    'e': [".....", ".....", ".###.", "#...#", "####.", "#....", ".###."],
    'f': ["..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."],
    'g': [".....", ".....", ".####", "#...#", "#...#", ".####", "....#"],
    'h': ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    'i': ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    'j': ["...#.", ".....", "..##.", "...#.", "...#.", "...#.", "##..."],
    'k': ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."],
    'l': [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    'm': [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    'n': [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    'o': [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    'p': [".....", ".....", "####.", "#...#", "#...#", "####.", "#...."],
    'q': [".....", ".....", ".####", "#...#", "#...#", ".####", "....#"],
    'r': [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    's': [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    't': [".#...", ".#...", "####.", ".#...", ".#...", ".#..#", "..##."],
    'u': [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
    'v': [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    'w': [".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."],
    'x': [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    'y': [".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"],
    'z': [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
    '·': [".....", ".....", ".##..", ".##..", ".....", ".....", "....."],
    '—': [".....", ".....", ".....", "#####", ".....", ".....", "....."],
}

# Advance width per glyph, in font units (ink width + 1 spacing unit).
ADV = {}
for _ch, _rows in FONT.items():
    _right = -1
    for _row in _rows:
        for _c, _v in enumerate(_row):
            if _v == '#':
                _right = max(_right, _c)
    ADV[_ch] = _right + 2
ADV[' '] = 3


def text_width(text, scale):
    """Pixel width of text at the given scale."""
    if not text:
        return 0
    return (sum(ADV.get(ch, 5) for ch in text) - 1) * scale


def wrap(text, max_w, scale):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    """Plain RGB canvas backed by a bytearray."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def fill_rect(self, x, y, w, h, color):
        x0 = max(x, 0)
        y0 = max(y, 0)
        x1 = min(x + w, self.w)
        y1 = min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * self.w + x0) * 3
            self.px[off:off + len(row)] = row

    def hline(self, x0, x1, y, weight, color):
        self.fill_rect(x0, y, x1 - x0, weight, color)

    def vline(self, x, y0, y1, weight, color):
        self.fill_rect(x, y0, weight, y1 - y0, color)


def draw_text(cv, x, y, text, scale, color):
    pen = x
    for ch in text:
        rows = FONT.get(ch)
        if rows is not None:
            for r in range(7):
                row = rows[r]
                for c in range(5):
                    if row[c] == '#':
                        cv.fill_rect(pen + c * scale, y + r * scale,
                                     scale, scale, color)
        pen += ADV.get(ch, 5) * scale


def png_bytes(cv):
    """Encode the canvas as a PNG (filter 0, zlib level 6)."""
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


SUMMARY = (
    "The Senate votes unanimously to let victims and states sue for "
    "withheld Epstein records, sending the bill to President Trump — "
    "who has not said if he will sign."
)

STORIES = [
    ("ASIA  ·  CHINA",
     "XI AND KIM VOW CLOSER TIES IN BEIJING",
     "Kim Jong Un arrives in Beijing for his first state visit to "
     "China in 15 years; the two leaders agree to deepen cooperation."),
    ("EUROPE  ·  UKRAINE",
     "RUSSIA POUNDS KYIV; EMBASSY HIT, 19 DEAD",
     "A heavy Russian strike damages a foreign embassy in the "
     "Ukrainian capital and kills 19 people, Kyiv says."),
    ("AFRICA  ·  MIGRATION",
     "224 MIGRANTS DEAD AS BOAT CAPSIZES",
     "At least 224 people are reported dead after a migrant boat "
     "capsizes off the coast of Mauritania."),
    ("ASIA  ·  INDIA",
     "INDIA VOTES TO EXPAND ITS PARLIAMENT",
     "The Lok Sabha passes bills to raise the house to 850 seats "
     "and reserve a third of them for women."),
    ("AMERICAS  ·  WEATHER",
     "STORMS FLOOD SOUTHERN CALIFORNIA",
     "Extreme rainfall brings floods and mudslides across Southern "
     "California; emergency warnings are issued."),
    ("AMERICAS  ·  HAITI",
     "HAITI OPENS HOSPITAL, BEATS BACK GANGS",
     "A new public hospital opens in Port-au-Prince, hailed as a "
     "triumph over the gangs that crippled the city."),
    ("MIDDLE EAST  ·  SYRIA",
     "TRUMP AUTHORISES MILITARY AID TO SYRIA",
     "The US president signs off on military aid for Syria as "
     "Washington redraws its role in the region."),
    ("SPORT  ·  FOOTBALL",
     "HAALAND HITS 100 HOME GOALS FOR CITY",
     "Erling Haaland reaches a century of home goals as "
     "Manchester City return to winning ways."),
]

MARKETS_LABEL = "MARKETS — WED 2 DEC CLOSE"
MARKETS = ("Sensex -852 to 83,630  ·  Nifty 25,670  ·  Brent crude above $96  "
           "·  Yen past 160 per dollar")


def double_rule(cv, y, x0, x1):
    cv.hline(x0, x1, y, 3, INK)
    cv.hline(x0, x1, y + 5, 1, INK)


def main():
    cv = Canvas(W, H, PAPER)
    x0, x1 = M, W - M
    inner = x1 - x0

    # --- masthead ------------------------------------------------------
    double_rule(cv, 26, x0, x1)
    mast = "THE WORLD IN ONE PAGE"
    draw_text(cv, (W - text_width(mast, 7)) // 2, 38, mast, 7, INK)

    # --- dateline ------------------------------------------------------
    draw_text(cv, x0, 106, "THURSDAY, 3 DECEMBER 2026", 2, INK)
    right = "WORLD EDITION  ·  ONE DAY, ONE PAGE"
    draw_text(cv, x1 - text_width(right, 2), 106, right, 2, GREY)
    cv.hline(x0, x1, 132, 2, INK)

    # --- headline ------------------------------------------------------
    draw_text(cv, x0, 146, "UNITED STATES  ·  CONGRESS", 2, RED)
    draw_text(cv, x0, 166, "SENATE PASSES SECOND", 7, INK)
    draw_text(cv, x0, 222, "EPSTEIN FILES BILL", 7, INK)
    sy = 280
    for line in wrap(SUMMARY, inner, 3)[:3]:
        draw_text(cv, x0, sy, line, 3, INK)
        sy += 28
    cv.hline(x0, x1, 364, 2, INK)

    # --- story grid: 2 columns x 4 rows -------------------------------
    col_w = (inner - 28) // 2
    row_h = 130
    grid_y = 374
    for i, (kicker, title, body) in enumerate(STORIES):
        cx = x0 + (i % 2) * (col_w + 28)
        cy = grid_y + (i // 2) * row_h
        draw_text(cv, cx, cy, kicker, 2, RED)
        ty = cy + 18
        for line in wrap(title, col_w, 3)[:2]:
            draw_text(cv, cx, ty, line, 3, INK)
            ty += 25
        by = cy + 70
        for line in wrap(body, col_w, 2)[:3]:
            draw_text(cv, cx, by, line, 2, INK)
            by += 20
        if i % 2 == 0:
            cv.vline(cx + col_w + 14, cy + 4, cy + row_h - 18, 1, LIGHT_RULE)
    for r in range(1, 4):
        ry = grid_y + r * row_h - 4
        cv.hline(x0, x1, ry, 1, LIGHT_RULE)

    # --- markets -------------------------------------------------------
    cv.hline(x0, x1, 902, 2, INK)
    draw_text(cv, x0, 912, MARKETS_LABEL, 2, RED)
    lw = text_width(MARKETS_LABEL, 2)
    my = 912
    for line in wrap(MARKETS, inner - lw - 12, 2)[:2]:
        draw_text(cv, x0 + lw + 12, my, line, 2, INK)
        my += 22

    # --- footer --------------------------------------------------------
    cv.hline(x0, x1, 958, 1, INK)
    foot = "THE WORLD IN ONE PAGE  ·  THURSDAY 3 DECEMBER 2026"
    draw_text(cv, (W - text_width(foot, 2)) // 2, 970, foot, 2, GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png_bytes(cv))


if __name__ == "__main__":
    main()
