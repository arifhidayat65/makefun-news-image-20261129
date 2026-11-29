#!/usr/bin/env python3
"""Draw entry.png: a one-day world-news front page for Sunday 29 Nov 2026.

Renders a 1024x1024 PNG with PIL primitives only (no downloaded assets):
a navy masthead naming the day, three featured stories, a dot world map
with the story regions marked, a UTC timeline of the day, and a three
column grid of 44 dated stories across 10 regions, closed by a date
check and a source line. All 44 stories were verified against 29 Nov
2026 roundups; see NEWS.md.

Run:  python3 gen_image.py            (writes entry.png next to this file)
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
REGULAR = os.path.join(FONT_DIR, "DejaVuSans.ttf")

W, H = 1024, 1024
NAVY = (16, 36, 62)
NAVY2 = (24, 52, 84)
GOLD = (232, 184, 75)
GOLD_BG = (250, 240, 210)
PAPER = (244, 241, 234)
CARD = (255, 255, 255)
INK = (24, 28, 36)
MUTED = (84, 90, 100)
BORDER = (216, 210, 196)
MAP_LAND = (120, 140, 160)
MAP_SEA = (226, 234, 240)

# (region, accent, [(place, headline), ...]) — grid stories only;
# the three featured stories live in the top strip, not the grid.
REGIONS = [
    ("EUROPE", (31, 97, 141), [
        ("ALBANIA", "Violence in Tirana as protesters demand PM Rama quit"),
        ("GEORGIA", "Thousands rally in Tbilisi for pro-European course"),
        ("GERMANY", "Black-ice alert as wintry rain hits first Advent Sunday"),
        ("EUROPE", "EU gave 91,615 first permits to US citizens in 2025, most since 2013"),
        ("UKRAINE", "Drones hit an oil refinery and two sites deep inside Russia"),
    ]),
    ("MIDDLE EAST", (192, 57, 43), [
        ("ISRAEL", "Netanyahu offers Eisenkot first turn as PM in unity deal"),
        ("ISRAEL", "Eisenkot rejects the unity bid after two-hour talks"),
        ("GAZA", "Israeli strikes kill eight Palestinians"),
        ("GAZA", "Israeli minister backs death penalty for a Palestinian"),
        ("WEST BANK", "Settlers attack a Spanish journalist filming an assault"),
        ("YEMEN", "Saudi coalition intercepts two Houthi missiles"),
        ("PALESTINE", "Eight European states urge the PA to organise elections"),
    ]),
    ("AFRICA", (176, 118, 28), [
        ("SUDAN", "Army seizes Samsour in Blue Nile from the RSF"),
        ("GUINEA-BISSAU", "Election delayed"),
        ("EGYPT", "Driver held over Cairo tanker crash that killed 31"),
        ("DR CONGO", "Rebel coalition threatens radio station, vows to vet broadcasts"),
    ]),
    ("SOUTH ASIA", (108, 52, 131), [
        ("PAKISTAN", "Karachi building collapse death toll rises to 15"),
        ("INDIA", "Police use water cannons on Meta office protest"),
        ("BANGLADESH", "386 arrested in 24 hours as troops patrol streets"),
    ]),
    ("EAST ASIA", (14, 124, 107), [
        ("TAIWAN", "Voters abolish the nuclear-free homeland policy"),
        ("TAIWAN", "Chiang Wan-an holds Taipei as the KMT keeps the capital"),
        ("CHINA", "Beijing renews reunification call after Taiwan vote"),
        ("CHINA", "Beijing warns Japan over South China Sea disputes"),
        ("CHINA", "Chinese firms installed Nvidia Blackwell chips in Shanghai"),
    ]),
    ("SOUTHEAST ASIA", (21, 101, 160), [
        ("PHILIPPINES", "ICC opens murder trial of ex-president Duterte"),
        ("MYANMAR", "Jets bomb rebel-held areas, nearly 50 killed"),
        ("SINGAPORE", "PM Wong: Jensen Huang case belongs to Washington"),
    ]),
    ("OCEANIA", (46, 125, 50), [
        ("AUSTRALIA", "Four teenagers die in Queensland car crash"),
        ("NEW ZEALAND", "Wetland fire burns in Southland"),
    ]),
    ("NORTH AMERICA", (123, 36, 28), [
        ("MEXICO", "DEA tip lines are interference, Sheinbaum says"),
        ("PUERTO RICO", "Protesters march in San Juan over cost of living"),
        ("NEW YORK", "Macy's centennial parade steps off two days late"),
        ("BRITAIN", "US forces down six drones over a British air base"),
        ("WASHINGTON", "US dismisses Iran's Hormuz claims as lies"),
        ("WASHINGTON", "Pentagon denies Iran used Starlink to target US troops"),
    ]),
    ("LATIN AMERICA", (142, 68, 173), [
        ("ARGENTINA", "World court rejects bid to halt UK oil work off Falklands"),
        ("COSTA RICA", "Bars a UN special rapporteur from its territory"),
        ("VENEZUELA", "Lifts its ban on the opposition"),
        ("PERU", "Helicopter crash reported"),
    ]),
    ("WORLD", (90, 90, 90), [
        ("WORLD", "Amazon workers strike in 20 countries"),
        ("MEXICO CITY", "49ers beat the Vikings in the Mexico City game"),
    ]),
]

FEATURED = [
    ("1", "SPAIN VOTES",
     "Snap election: far right may enter government",
     "Spaniards vote in an early general election that could bring the far right into national government."),
    ("2", "EL NINO FLOODS",
     "34 die in Ecuador as floods hit Peru too",
     "Heavy El Nino rains flood coastal cities from Ecuador into northern Peru; 34 deaths reported in Ecuador."),
    ("3", "EBOLA TRIAL",
     "Uganda starts Africa's first mRNA Ebola trial",
     "Africa's first trial of an mRNA vaccine against the Bundibugyo Ebola strain begins in Uganda."),
]

# (hour_utc, short label) — times as reported by the live feeds, UTC.
# Six events, chosen for spacing; all six are also grid stories.
TIMELINE = [
    (8.00, "Spain votes"),
    (14.03, "Macy's parade"),
    (20.02, "Falklands bid"),
    (20.48, "Unity deal"),
    (22.67, "Myanmar raid"),
    (23.90, "Drones downed"),
]

# Rough equirectangular world map, 68 x 26 cells ('#' = land).
WORLD_MAP = [
    "    ###   ###      #      ##################          ",
    "   ##### ######## ##     ####################         ",
    "  ###### ##########      ###################          ",
    "   #####  ########  ###  ##################           ",
    "    ####   ######   #### #################            ",
    "     ###    #####    ###  ###############             ",
    "     ##      ####    ##   #############  ###           ",
    "      #      ###     #    ###########    ##            ",
    "            ###     ##    ##########     #             ",
    "   ###      ##      #     #########                    ",
    "  ####      #            ######  ##                    ",
    "  ###                     ####   ###                   ",
    "   ##                     ###    ##                    ",
    "   #       ##             ##     #                     ",
    "          ###              #                           ",
    "         ####      ##                                   ",
    "        #####      ###                                  ",
    "       ######      ##                                   ",
    "       #####        #   ####                            ",
    "      ######         #  ######                          ",
    "      #####           # #######                         ",
    "      ####             #######                          ",
    "      ###              #######                          ",
    "      ##                #####                          ",
    "      #                  ##                             ",
    "                         #                              ",
]

# (map column, map row) dots for the story regions.
MAP_DOTS = [
    (32, 7), (37, 5), (38, 10), (38, 13), (45, 9),
    (55, 9), (55, 12), (50, 11), (60, 21), (13, 10),
    (18, 8), (17, 13), (21, 20),
]

STORY_COUNT = 3 + sum(len(s) for _, _, s in REGIONS)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap to max_width; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_story(draw, x, y, width, place, headline, accent, fnt, lh=14):
    """One grid story: bold coloured place, then the headline; returns height."""
    full = place + " — " + headline
    lines = wrap(draw, full, fnt, width)
    # Re-draw with the place part bold: measure the place token first.
    place_text = place + " — "
    pw = draw.textlength(place_text, font=font(BOLD, fnt.size))
    cy = y
    first = True
    for line in lines:
        if first:
            draw.text((x, cy), place_text, font=font(BOLD, fnt.size), fill=accent)
            rest = line[len(place_text):] if line.startswith(place_text) else line
            # wrap() may have split inside the place token; fall back to plain.
            if line.startswith(place_text):
                draw.text((x + pw, cy), rest, font=fnt, fill=INK)
            else:
                draw.text((x, cy), line, font=fnt, fill=INK)
            first = False
        else:
            draw.text((x, cy), line, font=fnt, fill=INK)
        cy += lh
    return cy - y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------
    d.rectangle([0, 0, W, 86], fill=NAVY)
    d.rectangle([0, 86, W, 89], fill=GOLD)
    d.text((14, 10), "THE WORLD IN ONE IMAGE", font=font(BOLD, 15), fill=GOLD)
    d.text((14, 32), "SUNDAY 29 NOVEMBER 2026", font=font(BOLD, 34), fill=(255, 255, 255))
    count = f"{STORY_COUNT} DATED STORIES · 10 REGIONS"
    d.text((W - 14 - d.textlength(count, font=font(BOLD, 15)), 14),
           count, font=font(BOLD, 15), fill=GOLD)
    d.text((W - 14 - d.textlength("ALL EVENTS OF 29 NOV 2026", font=font(REGULAR, 12)), 40),
           "ALL EVENTS OF 29 NOV 2026", font=font(REGULAR, 12), fill=(200, 210, 225))

    # ---- Featured top 3 -------------------------------------------
    fx, fw, gap = 12, 322, 11
    fy, fh = 96, 104
    for i, (num, kicker, head, detail) in enumerate(FEATURED):
        x = fx + i * (fw + gap)
        d.rounded_rectangle([x, fy, x + fw, fy + fh], radius=8, fill=CARD,
                            outline=BORDER, width=1)
        d.ellipse([x + 10, fy + 10, x + 34, fy + 34], fill=GOLD)
        d.text((x + 22, fy + 22), num, font=font(BOLD, 15), fill=NAVY,
               anchor="mm")
        d.text((x + 42, fy + 12), kicker, font=font(BOLD, 12), fill=NAVY)
        for j, line in enumerate(wrap(d, head, font(BOLD, 15), fw - 20)):
            d.text((x + 10, fy + 38 + j * 18), line, font=font(BOLD, 15), fill=INK)
        det = wrap(d, detail, font(REGULAR, 11), fw - 20)
        for j, line in enumerate(det[:2]):
            d.text((x + 10, fy + 76 + j * 13), line, font=font(REGULAR, 11),
                   fill=MUTED)

    # ---- Map + timeline band --------------------------------------
    d.rounded_rectangle([12, 206, 1012, 316], radius=8, fill=CARD,
                        outline=BORDER, width=1)
    # Map (left)
    mx, my = 48, 212
    cell = 3.4
    d.text((mx, my), "STORY MAP — 10 REGIONS", font=font(BOLD, 10), fill=MUTED)
    for r, row in enumerate(WORLD_MAP):
        for c, ch in enumerate(row):
            if ch == "#":
                d.rectangle([mx + c * cell, my + 14 + r * cell,
                             mx + (c + 1) * cell - 0.6, my + 14 + (r + 1) * cell - 0.6],
                            fill=MAP_LAND)
    for (c, r) in MAP_DOTS:
        cx, cy = mx + c * cell + cell / 2, my + 14 + r * cell + cell / 2
        d.ellipse([cx - 3.4, cy - 3.4, cx + 3.4, cy + 3.4], fill=GOLD,
                  outline=NAVY, width=1)
    d.text((mx, 302), "●  =  STORY LOCATION", font=font(REGULAR, 9), fill=MUTED)
    d.line([(340, 214), (340, 308)], fill=BORDER, width=1)
    # Timeline (right)
    tx0, tx1, ty = 372, 1000, 258
    d.text((tx0, 214), "29 NOVEMBER IN UTC — AS REPORTED", font=font(BOLD, 10),
           fill=MUTED)
    d.line([(tx0, ty), (tx1, ty)], fill=BORDER, width=2)
    for h in (0, 6, 12, 18, 24):
        x = tx0 + (tx1 - tx0) * h / 24
        d.line([(x, ty - 4), (x, ty + 4)], fill=MUTED, width=1)
        d.text((x, ty + 8), f"{h:02d}:00", font=font(REGULAR, 9), fill=MUTED,
               anchor="mt")
    # Labels alternate above/below; the label centre is clamped inside the
    # band and a leader line joins it to its dot when they differ.
    for i, (hour, label) in enumerate(TIMELINE):
        x = tx0 + (tx1 - tx0) * hour / 24
        d.ellipse([x - 4, ty - 4, x + 4, ty + 4], fill=NAVY)
        above = i % 2 == 0
        ly = ty - 32 if above else ty + 22
        lx = min(max(x, 410), 968)
        if abs(lx - x) > 10:
            d.line([(x, ty - 6 if above else ty + 6), (lx, ly + 12)],
                   fill=MUTED, width=1)
        d.text((lx, ly), f"{int(hour):02d}:{int(round((hour % 1) * 60)):02d}",
               font=font(BOLD, 9), fill=NAVY, anchor="mt")
        d.text((lx, ly + 11), label, font=font(REGULAR, 9), fill=INK,
               anchor="mt")

    # ---- Story grid, three columns --------------------------------
    cols = [[0, 1, 2], [3, 4, 5, 6], [7, 8, 9]]
    col_x = [12, 352, 692]
    col_w = 320
    y0 = 322
    f_story = font(REGULAR, 11)
    for ci, members in enumerate(cols):
        x = col_x[ci]
        y = y0
        for ri in members:
            name, accent, stories = REGIONS[ri]
            d.rectangle([x, y, x + col_w, y + 24], fill=accent)
            d.text((x + 8, y + 5), name, font=font(BOLD, 12), fill=(255, 255, 255))
            cnt = str(len(stories))
            d.text((x + col_w - 8 - d.textlength(cnt, font=font(BOLD, 12)), y + 5),
                   cnt, font=font(BOLD, 12), fill=(255, 255, 255))
            y += 30
            for place, headline in stories:
                y += draw_story(d, x + 2, y, col_w - 4, place, headline,
                                accent, f_story, lh=13)
                y += 5
            y += 6
        print(f"column {ci} bottom: {y}")

    # ---- Footer: date check + sources ------------------------------
    d.rectangle([0, 950, W, 986], fill=GOLD_BG)
    check = ("DATE CHECK — SUNDAY 29 NOVEMBER 2026:  Spain votes today  ·  "
             "Taiwan ends nuclear-free  ·  Uganda Ebola trial starts  ·  "
             "El Nino floods kill 34")
    d.text((12, 960), check, font=font(BOLD, 12), fill=NAVY)
    d.text((12, 992),
           "Sources (all 29 Nov 2026): Al Jazeera · Reuters via Rappler · AP · AFP · USGS · Algenom Daily Briefing · "
           "TFI News · DailyWorld · Asia Daily · BrookNews. Every story happened or was first reported on 29 Nov 2026.",
           font=font(REGULAR, 9), fill=MUTED)

    img.save(os.path.join(HERE, "entry.png"), optimize=True)
    print(f"wrote entry.png: {os.path.getsize(os.path.join(HERE, 'entry.png'))} bytes, "
          f"{STORY_COUNT} stories")


if __name__ == "__main__":
    main()
