#!/usr/bin/env python3
"""Generate entry.png for make.fun bounty news-image-20261129 (v2).

Front-page redesign: masthead + dateline, one dominant lead story
(Spain election) with a large hero headline, three supporting stories
in columns below, thin rules, region tags, per-story sources, footer.

Deterministic: no timestamps, no randomness, no network.
Run:  python3 gen_image.py   (writes entry.png next to this file)
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 46

# ---- palette: warm newsprint, ink, one restrained accent per region ----
PAPER = (250, 246, 236)
INK = (27, 26, 23)
MUTED = (107, 103, 94)
HAIRLINE = (216, 210, 196)
RED = (166, 35, 28)      # Europe
GREEN = (31, 107, 58)    # Middle East
BLUE = (29, 78, 158)     # Ukraine
PURPLE = (107, 63, 160)  # Africa

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Word-wrap text to lines that fit max_w (by pixel width)."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_tracked(draw, cx, y, text, fnt, fill, tracking=6):
    """Draw text centered on cx with extra tracking between characters."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + tracking


def draw_ballot(d, cx, cy, color, s=1.0):
    """Ballot box with a check mark, centered at (cx, cy). s = scale."""
    bw, bh = int(180 * s), int(150 * s)
    x0, y0 = cx - bw // 2, cy - bh // 2
    x1, y1 = x0 + bw, y0 + bh
    # box outline
    d.rectangle([x0, y0, x1, y1], outline=color, width=int(7 * s))
    # slot just inside the top edge of the box
    d.line([(x0 + 36, y0 + 16), (x1 - 36, y0 + 16)],
           fill=color, width=int(6 * s))
    # check mark inside the box
    d.line([(x0 + 34, y0 + bh // 2 + 6), (x0 + 72, y0 + bh - 34),
            (x1 - 32, y0 + 40)],
           fill=color, width=int(11 * s), joint="curve")


def draw_shield(d, cx, cy, color, s=1.0):
    """Shield outline with a check, centered at (cx, cy)."""
    w, h = int(52 * s), int(60 * s)
    x0, y0 = cx - w // 2, cy - h // 2
    pts = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + int(26 * s)),
           (cx, y0 + h), (x0, y0 + int(26 * s))]
    d.line(pts + [pts[0]], fill=color, width=int(5 * s), joint="curve")
    d.line([(x0 + 12, y0 + int(28 * s)), (x0 + 22, y0 + int(38 * s)),
            (x0 + 40, y0 + int(16 * s))],
           fill=color, width=int(5 * s), joint="curve")


def draw_peace(d, cx, cy, color, s=1.0):
    """Peace symbol: circle with vertical + two diagonal bars."""
    r = int(28 * s)
    wdt = int(5 * s)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=wdt)
    d.line([(cx, cy - r), (cx, cy + r)], fill=color, width=wdt)
    d.line([(cx, cy), (cx - int(r * 0.72), cy + int(r * 0.72))],
           fill=color, width=wdt)
    d.line([(cx, cy), (cx + int(r * 0.72), cy + int(r * 0.72))],
           fill=color, width=wdt)


def draw_cross(d, cx, cy, color, s=1.0):
    """Medical cross inside a circle."""
    r = int(28 * s)
    wdt = int(5 * s)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=wdt)
    t = int(11 * s)  # cross bar thickness
    l = int(17 * s)  # cross half-length
    d.rectangle([cx - t // 2, cy - l, cx + t // 2, cy + l], fill=color)
    d.rectangle([cx - l, cy - t // 2, cx + l, cy + t // 2], fill=color)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN

    # ---------- masthead ----------
    f_mast = font(SERIF, 66)
    d.text((W // 2, 30), "THE WORLD IN ONE DAY", font=f_mast,
           fill=INK, anchor="ma")

    # dateline, letterspaced, flanked by hairlines
    f_date = font(SANS_BOLD, 19)
    draw_tracked(d, W // 2, 112, "SUNDAY, 29 NOVEMBER 2026",
                 f_date, INK, tracking=5)
    mid_y = 122
    left_rule_end = W // 2 - 250
    right_rule_start = W // 2 + 250
    d.line([(x0, mid_y), (left_rule_end, mid_y)], fill=HAIRLINE, width=2)
    d.line([(right_rule_start, mid_y), (x1, mid_y)], fill=HAIRLINE, width=2)

    # double rule under the masthead
    d.line([(x0, 148), (x1, 148)], fill=INK, width=3)
    d.line([(x0, 156), (x1, 156)], fill=INK, width=1)

    # ---------- lead story: Spain (hero) ----------
    hero_top = 176
    hero_bottom = 556
    text_w = 620  # left text column width
    d.text((x0, hero_top), "EUROPE  ·  ELECTION", font=font(SANS_BOLD, 17),
           fill=RED)

    f_head = font(SERIF, 56)
    head_lines = wrap(d, "Spain swings right as Sánchez concedes defeat",
                      f_head, text_w)
    y = hero_top + 34
    for line in head_lines:
        d.text((x0, y), line, font=f_head, fill=INK)
        y += 66
    # thin red accent under the headline
    d.line([(x0, y + 8), (x0 + 120, y + 8)], fill=RED, width=4)

    f_sub = font(SANS, 21)
    sub_lines = wrap(
        d,
        "PP wins 132 seats, Vox 52; the right-wing bloc takes 186 of "
        "350. Sánchez ends eight years in power.",
        f_sub, text_w)
    y += 26
    for line in sub_lines:
        d.text((x0, y), line, font=f_sub, fill=(58, 55, 48))
        y += 29

    d.text((x0, hero_bottom - 26), "Sources: Reuters · CNN",
           font=font(SANS_BOLD, 15), fill=MUTED)

    # vertical hairline + large ballot icon on the right (clear of text)
    d.line([(694, hero_top + 4), (694, hero_bottom - 4)],
           fill=HAIRLINE, width=2)
    draw_ballot(d, 836, 370, RED, s=1.15)

    # ---------- divider ----------
    d.line([(x0, 574), (x1, 574)], fill=INK, width=2)
    d.line([(x0, 580), (x1, 580)], fill=INK, width=1)

    # ---------- supporting stories: three columns ----------
    cols = [
        dict(x=x0, color=GREEN, tag="MIDDLE EAST  ·  SECURITY",
             icon=draw_shield,
             head="Pakistan sends troops to defend Saudi Arabia",
             body="Deployment announced Sunday under the Mecca defence "
                  "pact, as Houthi attacks on the kingdom grow.",
             src="Sources: Reuters · Al Jazeera"),
        dict(x=362, color=BLUE, tag="UKRAINE  ·  DIPLOMACY",
             icon=draw_peace,
             head="Zelenskyy offers a front-line ceasefire",
             body="Kyiv ready to freeze the war on the current front "
                  "line — “a very big compromise”. Abu Dhabi talks stall.",
             src="Sources: Anadolu Agency · Al Jazeera"),
        dict(x=678, color=PURPLE, tag="AFRICA  ·  HEALTH",
             icon=draw_cross,
             head="Ebola deaths pass 6,000 in DR Congo",
             body="6,025 dead and 12,254 cases in the country’s "
                  "deadliest outbreak. No approved vaccine for the strain.",
             src="Sources: AP · Reuters"),
    ]
    col_w = 300
    col_top = 600
    col_bottom = 918
    # vertical hairlines between columns
    for vx in (352, 668):
        d.line([(vx, col_top + 4), (vx, col_bottom - 4)],
               fill=HAIRLINE, width=2)

    f_tag = font(SANS_BOLD, 14)
    f_col_head = font(SERIF, 26)
    f_col_body = font(SANS, 16)
    for c in cols:
        cx = c["x"]
        # icon top-left, tag to its right, vertically centred on the icon
        c["icon"](d, cx + 28, col_top + 28, c["color"], s=1.0)
        d.text((cx + 64, col_top + 20), c["tag"], font=f_tag,
               fill=c["color"])
        # headline
        y = col_top + 72
        for line in wrap(d, c["head"], f_col_head, col_w):
            d.text((cx, y), line, font=f_col_head, fill=INK)
            y += 33
        # body
        y += 10
        for line in wrap(d, c["body"], f_col_body, col_w):
            d.text((cx, y), line, font=f_col_body, fill=(58, 55, 48))
            y += 22
        # source line pinned near the bottom of the column
        d.text((cx, col_bottom - 24), c["src"],
               font=font(SANS_BOLD, 13), fill=MUTED)

    # ---------- footer ----------
    d.line([(x0, 934), (x1, 934)], fill=INK, width=1)
    d.text((W // 2, 948), "All events of Sunday, 29 November 2026 · make.fun",
           font=font(SANS_BOLD, 15), fill=MUTED, anchor="ma")
    d.text((W // 2, 972),
           "Sources: Reuters · CNN · Al Jazeera · AP · Anadolu Agency",
           font=font(SANS, 13), fill=MUTED, anchor="ma")

    img.save(OUT, format="PNG")
    print(f"wrote {OUT}: {os.path.getsize(OUT)} bytes, {W}x{H} PNG")


if __name__ == "__main__":
    main()
