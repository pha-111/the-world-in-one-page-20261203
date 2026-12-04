#!/usr/bin/env python3
"""THE WORLD IN ONE PAGE - Thursday 3 December 2026.

Draws a one-page newspaper front page summing up the world news of
Thursday 3 December 2026. Standard library + Pillow only, no network,
no timestamps, no randomness: two runs write byte-identical PNGs.
"""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 34  # margin
PAPER = (248, 244, 233)
INK = (20, 20, 20)
RED = (140, 29, 24)
GREY = (110, 105, 95)
LIGHT_RULE = (180, 172, 155)

FONTS = Path(__file__).resolve().parent / "fonts"
SERIF = str(FONTS / "NotoSerif-Regular.ttf")
SERIF_BOLD = str(FONTS / "NotoSerif-Bold.ttf")
SERIF_ITALIC = str(FONTS / "NotoSerif-Italic.ttf")
SANS_BOLD = str(FONTS / "NotoSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_size(draw, text, path, start, max_w):
    """Largest size <= start at which text fits max_w."""
    size = start
    while size > 10:
        fnt = font(path, size)
        if draw.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 2
    return font(path, 10)


def rule(draw, y, x0, x1, weight=2):
    draw.line([(x0, y), (x1, y)], fill=INK, width=weight)


def double_rule(draw, y, x0, x1):
    draw.line([(x0, y), (x1, y)], fill=INK, width=3)
    draw.line([(x0, y + 5), (x1, y + 5)], fill=INK, width=1)


def draw_story(draw, x, y, w, kicker, title, body, title_size=23, body_size=16):
    f_kick = font(SANS_BOLD, 14)
    f_title = font(SERIF_BOLD, title_size)
    f_body = font(SERIF, body_size)
    draw.text((x, y), kicker, font=f_kick, fill=RED)
    ty = y + 20
    for line in wrap(draw, title, f_title, w)[:2]:
        draw.text((x, ty), line, font=f_title, fill=INK)
        ty += title_size + 4
    by = ty + 2
    for line in wrap(draw, body, f_body, w)[:2]:
        draw.text((x, by), line, font=f_body, fill=INK)
        by += body_size + 6


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    x0, x1 = M, W - M
    inner = x1 - x0

    # --- masthead ------------------------------------------------------
    double_rule(draw, 26, x0, x1)
    f_mast = fit_size(draw, "THE WORLD IN ONE PAGE", SERIF_BOLD, 64, inner)
    tw = draw.textlength("THE WORLD IN ONE PAGE", font=f_mast)
    draw.text(((W - tw) / 2, 38), "THE WORLD IN ONE PAGE", font=f_mast, fill=INK)

    # --- dateline ------------------------------------------------------
    f_date = font(SANS_BOLD, 18)
    date = "THURSDAY, 3 DECEMBER 2026"
    draw.text((x0, 108), date, font=f_date, fill=INK)
    right = "WORLD EDITION  ·  ONE DAY, ONE PAGE"
    rw = draw.textlength(right, font=f_date)
    draw.text((x1 - rw, 108), right, font=f_date, fill=GREY)
    rule(draw, 134, x0, x1, 2)

    # --- headline ------------------------------------------------------
    f_kick = font(SANS_BOLD, 16)
    draw.text((x0, 148), "UNITED STATES  ·  CONGRESS", font=f_kick, fill=RED)
    f_head = fit_size(draw, "SENATE PASSES SECOND", SERIF_BOLD, 62, inner)
    draw.text((x0, 172), "SENATE PASSES SECOND", font=f_head, fill=INK)
    draw.text((x0, 172 + 62), "EPSTEIN FILES BILL", font=f_head, fill=INK)
    f_sum = font(SERIF_ITALIC, 21)
    summary = (
        "The Senate votes unanimously to let victims and states sue for "
        "withheld Epstein records, sending the bill to President Trump — "
        "who has not said if he will sign."
    )
    sy = 300
    for line in wrap(draw, summary, f_sum, inner)[:2]:
        draw.text((x0, sy), line, font=f_sum, fill=INK)
        sy += 27
    rule(draw, 356, x0, x1, 2)

    # --- story grid: 2 columns x 4 rows -------------------------------
    stories = [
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
    col_w = (inner - 28) // 2
    row_h = 132
    grid_y = 366
    for i, (kicker, title, body) in enumerate(stories):
        cx = x0 + (i % 2) * (col_w + 28)
        cy = grid_y + (i // 2) * row_h
        draw_story(draw, cx, cy, col_w, kicker, title, body)
        if i % 2 == 0:
            draw.line([(cx + col_w + 14, cy + 4), (cx + col_w + 14, cy + row_h - 18)],
                      fill=LIGHT_RULE, width=1)
        if i // 2 < 3:
            pass
    # horizontal rules between rows
    for r in range(1, 4):
        ry = grid_y + r * row_h - 12
        draw.line([(x0, ry), (x1, ry)], fill=LIGHT_RULE, width=1)

    # --- markets -------------------------------------------------------
    rule(draw, 906, x0, x1, 2)
    f_mk = font(SANS_BOLD, 15)
    f_mkt = font(SERIF, 16)
    label = "MARKETS — WED 2 DEC CLOSE   "
    draw.text((x0, 920), label, font=f_mk, fill=RED)
    lw = draw.textlength(label, font=f_mk)
    markets = ("Sensex -852 to 83,630  ·  Nifty 25,670  ·  Brent crude above $96  "
               "·  Yen past 160 per dollar")
    draw.text((x0 + lw, 920), markets, font=f_mkt, fill=INK)

    # --- footer --------------------------------------------------------
    rule(draw, 954, x0, x1, 1)
    f_foot = font(SANS_BOLD, 12)
    foot = "THE WORLD IN ONE PAGE  ·  THURSDAY 3 DECEMBER 2026"
    fw = draw.textlength(foot, font=f_foot)
    draw.text(((W - fw) / 2, 966), foot, font=f_foot, fill=GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
