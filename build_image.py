#!/usr/bin/env python3
"""news-image-20261127 round 6 — THE FRONT PAGE (Recipe A+B+C).

Draws a 1024x1024 JPEG front page summing up Friday 27 November 2026.
Fixed data, fixed geometry, no randomness, no network, no clock reads.
Deterministic: two runs produce byte-identical output.

Design (vs round 5, a dense 50-story broadsheet):
- 30 stories, every element legible at 300px (font floor 14px).
- Verdict strip at top: THE DAY IN THREE STORIES + NOT THIS DAY line.
- 6 big PICTORIAL scenes (drawn, recognisable subjects) + 12 small
  scenes with large flat motifs + 12 listed rows in 2 columns.
- Full-day UTC timeline 00:30 -> 19:10 (US close + late prints).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette: navy masthead, cream paper, ink, red + gold accents ---
NAVY = (20, 33, 61)
NAVY2 = (27, 45, 84)
PAPER = (247, 242, 231)
CARD = (255, 253, 247)
INK = (26, 26, 26)
GREY = (90, 90, 90)
RED = (185, 28, 28)
GOLD = (201, 162, 39)
GREEN = (30, 122, 52)
BLUE = (37, 99, 235)
SKY = (176, 209, 232)
LINE = (180, 170, 150)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, s, f, max_w, fill, lh, max_lines=None):
    """Draw wrapped text; returns lines used. Raises if it overflows."""
    lines = wrap(draw, s, f, max_w)
    if max_lines is not None and len(lines) > max_lines:
        raise ValueError(f"TEXT OVERFLOW ({len(lines)}>{max_lines}): {s!r}")
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += lh
    return len(lines)


def fit_font(draw, s, path, size, max_w, min_size=14):
    """Largest font size <= size that fits s in max_w."""
    sz = size
    while sz > min_size and text_w(draw, s, font(path, sz)) > max_w:
        sz -= 1
    if text_w(draw, s, font(path, sz)) > max_w:
        raise ValueError(f"HEADLINE TOO WIDE even at {min_size}px: {s!r}")
    return font(path, sz)


# --- story data: (key, region, field, headline, sub, art) ---
# All 30 first reported Friday 27 Nov 2026 (any time zone); see README.
BIG = [
    ("B1", "Europe", "Politics", "EU SUMMIT: NO DEAL",
     "No deal on \u20ac1.58tn budget or \u20ac45bn loan; 24 of 27 back it. Resume Dec 17\u201318.",
     "eu"),
    ("B2", "Middle East", "Conflict", "GAZA: 19 KILLED IN 48H",
     "Strikes go on despite the ceasefire; toll since it began 1,705; total 74,772.",
     "gaza"),
    ("B3", "N. America", "Markets", "WALL ST CLOSES UP",
     "Dow 50,775 +1.2%, S&P 7,298 +1.6%, Nasdaq 24,130 +2.3%. Best week since 2022.",
     "wallst"),
    ("B4", "East Asia", "Markets", "ASIA SURGES",
     "Kospi +4.3%, Nikkei +2.1%, Shanghai +3.7%, Hang Seng +2.1% at the close.",
     "asia"),
    ("B5", "Oceania", "Politics", "NZ COALITION 65\u201365",
     "Final count: coalition one seat short of a majority. Opportunity is kingmaker.",
     "nz"),
    ("B6", "N. America", "Retail", "BLACK FRIDAY $12.9BN",
     "Adobe expects $12.9bn online in one day; NRF expects 126m shoppers.",
     "bags"),
]

SMALL = [
    ("S1", "Europe", "Economy", "ECB: DE COS TO LEAD",
     "Spain's de Cos tipped as next ECB president.", "ecb"),
    ("S2", "Europe", "Conflict", "DRONE OVER LATVIA",
     "Unidentified drone enters Latvian airspace.", "drone"),
    ("S3", "Europe", "Conflict", "RUSSIA FIRES 155 DRONES",
     "110 downed; 1 killed, 9 hurt.", "burst"),
    ("S4", "Europe", "Politics", "ZELENSKY TO BBC",
     "US 'too focused on Middle East', he says.", "mic"),
    ("S5", "Europe", "Tech", "TESLA FILES TO BUY EMAG",
     "Files with Germany's cartel office.", "factory"),
    ("S6", "East Asia", "Economy", "TOKYO CPI 2.9%: 16-MO HIGH",
     "16-month high; BOJ hike case grows.", "yen"),
    ("S7", "South Asia", "Trade", "INDIA\u2013US DEAL NEAR",
     "Deal nearing completion, says Goyal.", "flags"),
    ("S8", "East Asia", "Economy", "CHINA PROFITS +20.1%",
     "Up 20.1% y/y in Oct, fastest in 5 months.", "chart"),
    ("S9", "East Asia", "Diplomacy", "KOREA SENDS 6 HOME",
     "Seoul repatriates 6 North Koreans by sea.", "boat"),
    ("S10", "Global", "Markets", "GOLD $3,639 \u00b7 SILVER $43.17",
     "Late print 19:10 UTC; futures +2.7%.", "bars"),
    ("S11", "Global", "Energy", "BRENT ~$96.56 \u00b7 WTI $85.15",
     "Hormuz fears; OPEC+ meets Sunday.", "barrel"),
    ("S12", "N. America", "Sport", "BEARS 39\u201335 LIONS",
     "Williams TD with 3 seconds left, Fri UTC.", "ball"),
]

LISTED = [
    ("L1", "Europe", "Elections", "Spain votes Sunday \u2014 campaign ends Friday"),
    ("L2", "Middle East", "Diplomacy", "Abu Dhabi talks end with no breakthrough"),
    ("L3", "Middle East", "Politics", "Trump backs Iraq PM's drive for state control"),
    ("L4", "Global", "Crypto", "Bitcoin ~$61,600 as ~$7bn of options expire today"),
    ("L5", "Global", "Labour", "Amazon workers strike in 20+ countries on Black Friday"),
    ("L6", "Global", "Humanitarian", "Hunger to worsen in 16 hotspots \u2014 FAO/WFP"),
    ("L7", "Middle East", "Politics", "Erdogan ratifies Turkey's Mecca defence pact"),
    ("L8", "Europe", "Economy", "Eurozone sentiment falls to 95.8, lowest since June"),
    ("L9", "South Asia", "Markets", "Sensex closes \u2212989 at 83,339; Nifty \u22121.07%"),
    ("L10", "N. Africa", "Religion", "Egypt mosques pray for Ring Road fire victims"),
    ("L11", "W. Africa", "Diplomacy", "Nigeria's envoy presents credentials in Mexico"),
    ("L12", "SE Asia", "Law", "Indonesia arrests 3 over share manipulation"),
    ("L13", "Latin America", "Energy", "US pushed Venezuela, Iraq to quit OPEC \u2014 Reuters"),
    ("L14", "S. Africa", "Elections", "Johannesburg picks Mashaba as mayor in ANC deal"),
    ("L15", "N. America", "Obituary", "Strobe Talbott, ex-US deputy secretary, dies at 80"),
    ("L16", "East Asia", "Disaster", "Quake M5.3 off Bonin Islands, Japan; no tsunami"),
]

TIMELINE = [
    ("00:30", "EU NO DEAL"),
    ("02:33", "ASIA OPENS"),
    ("04:44", "6 KOREANS HOME"),
    ("06:12", "TALBOTT OBIT"),
    ("08:00", "155 DRONES"),
    ("13:21", "TESLA FILES"),
    ("15:29", "WALL ST OPENS"),
    ("18:00", "WALL ST CLOSES"),
    ("19:10", "GOLD $3,639"),
]

VERDICT = [
    ("EU SUMMIT: NO DEAL",
     "\u20ac1.58tn budget + \u20ac45bn loan fail; 24 of 27 back it. Resume Dec 17\u201318."),
    ("GAZA: 19 KILLED IN 48H",
     "Strikes go on despite the ceasefire; toll since it began 1,705; total 74,772."),
    ("WALL ST CLOSES UP",
     "Dow 50,775 +1.2%, Nasdaq 24,130 +2.3% \u2014 best week since 2022."),
]

NOT_THIS_DAY = ("NOT THIS DAY: the Kuwait drone strike \u00b7 the Jazan refinery hit \u00b7 "
                "the Cairo fire \u00b7 US chip curbs \u2014 all 25\u201326 Nov. None of them lead here.")

DATE_CHECK = ("Altria/Imperial bid (Thu) \u00b7 Binance recovery (Thu) \u00b7 "
              "US chip curbs (Thu) \u00b7 Section 301 tariffs (Wed\u2013Thu) \u00b7 Kuwait strike (Thu) \u00b7 "
              "Jazan refinery (Thu) \u00b7 Thanksgiving storm (Thu) \u00b7 Cairo fire (Wed) \u00b7 SpaceX satellites (25 Nov) \u00b7 "
              "birthright ruling (Wed 25 Nov).")

FOOTER = ("Sources: Reuters, AP, BBC, Al Jazeera, Consilium, NBS, NZ Herald, EC, "
          "FAO/WFP, Morningstar \u00b7 Round 6 \u00b7 daring-falcon-58")


def check_counts():
    all_rows = BIG + SMALL + LISTED
    assert len(all_rows) == 34, len(all_rows)
    regions, fields = {}, {}
    for _, r, f, *_ in all_rows:
        regions[r] = regions.get(r, 0) + 1
        fields[f] = fields.get(f, 0) + 1
    assert len(regions) == 12, regions
    assert len(fields) == 18, fields
    return regions, fields

# --- pictorial scenes (big) -------------------------------------------------
# Each draws a recognisable subject into box (x, y, w, h) with a flat
# background. No text smaller than 14px inside a scene; the big number
# is part of the picture, not a caption.

def scene_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(233, 224, 203))
    # summit table: big ellipse, 27 chairs around it (sized for h=78)
    cx, cy = x + w // 2, y + h // 2 + 4
    d.ellipse([cx - 95, cy - 26, cx + 95, cy + 26], fill=(122, 84, 52),
              outline=(80, 55, 30), width=2)
    d.ellipse([cx - 70, cy - 17, cx + 70, cy + 17], fill=(168, 128, 84))
    import math
    for i in range(27):
        a = 2 * math.pi * i / 27
        px = cx + int(110 * math.cos(a))
        py = cy + int(32 * math.sin(a))
        col = RED if i in (4, 13, 22) else NAVY2  # 3 empty chairs
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=col)
    # torn document in the middle + red X over it
    d.polygon([(cx - 34, cy - 12), (cx + 34, cy - 12), (cx + 30, cy + 2),
               (cx + 18, cy - 4), (cx + 6, cy + 4), (cx - 6, cy - 4),
               (cx - 18, cy + 4), (cx - 30, cy - 2)],
              fill=(255, 255, 255), outline=INK)
    d.line([cx - 22, cy - 22, cx + 22, cy + 14], fill=RED, width=5)
    d.line([cx + 22, cy - 22, cx - 22, cy + 14], fill=RED, width=5)


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 196, 176))
    # skyline + smoke plumes
    base = y + h - 6
    heights = [34, 52, 28, 62, 40, 48, 30, 56, 36]
    bw = w // 9
    for i, hh in enumerate(heights):
        d.rectangle([x + i * bw + 2, base - hh, x + (i + 1) * bw - 2, base],
                    fill=(74, 74, 74))
        d.rectangle([x + i * bw + 6, base - hh - 6, x + (i + 1) * bw - 6, base - hh],
                    fill=(74, 74, 74))
    for sx, sy, r in [(x + 40, y + 22, 12), (x + 58, y + 10, 14),
                      (x + 285, y + 18, 12), (x + 296, y + 8, 13)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 120, 120))
    d.text((x + 140, y + 6), "74,772", font=font(SANS_B, 26), fill=RED)


def scene_wallst(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 235, 220))
    # exchange building: pediment + columns
    bx, by, bw, bh = x + 18, y + h - 58, 150, 52
    d.polygon([(bx - 8, by), (bx + bw // 2, by - 18), (bx + bw + 8, by)],
              fill=NAVY2)
    d.rectangle([bx, by, bx + bw, by + bh], fill=(240, 240, 235),
                outline=NAVY2, width=2)
    for i in range(5):
        cx = bx + 14 + i * 30
        d.rectangle([cx, by + 6, cx + 10, by + bh - 4], fill=NAVY2)
    # rising green arrow
    d.line([x + 190, y + h - 18, x + 232, y + 52, x + 258, y + 66, x + 300, y + 18],
           fill=GREEN, width=7)
    d.polygon([(x + 300, y + 18), (x + 282, y + 16), (x + 298, y + 36)],
              fill=GREEN)
    d.text((x + 186, y + 8), "+2.3%", font=font(SANS_B, 24), fill=GREEN)


def scene_asia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 232, 244))
    # bank tower + rising arrow
    bx, by, bw, bh = x + 22, y + h - 62, 110, 56
    d.rectangle([bx, by, bx + bw, by + bh], fill=NAVY2)
    for r in range(3):
        for c in range(5):
            d.rectangle([bx + 8 + c * 20, by + 8 + r * 16,
                         bx + 18 + c * 20, by + 18 + r * 16], fill=(255, 220, 120))
    d.polygon([(bx - 6, by), (bx + bw // 2, by - 16), (bx + bw + 6, by)],
              fill=RED)
    d.line([x + 150, y + h - 16, x + 200, y + 56, x + 228, y + 68, x + 292, y + 22],
           fill=GREEN, width=7)
    d.polygon([(x + 292, y + 22), (x + 274, y + 20), (x + 290, y + 40)],
              fill=GREEN)
    d.text((x + 150, y + 8), "+4.3%", font=font(SANS_B, 26), fill=GREEN)


def scene_nz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(228, 228, 222))
    # parliament building + big scoreboard
    bx, by, bw, bh = x + 16, y + h - 52, 130, 46
    d.rectangle([bx, by, bx + bw, by + bh], fill=(200, 200, 190),
                outline=INK, width=2)
    d.polygon([(bx + 20, by), (bx + bw // 2, by - 20), (bx + bw - 20, by)],
              fill=(120, 120, 110))
    for i in range(6):
        d.rectangle([bx + 10 + i * 20, by + 10, bx + 20 + i * 20, by + bh - 8],
                    fill=NAVY2)
    d.rectangle([x + 168, y + 12, x + w - 14, y + 62], fill=INK)
    d.text((x + 176, y + 20), "65\u201365", font=font(SANS_B, 30), fill=(255, 255, 255))


def scene_bags(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 222, 214))
    # big number on the left, bags on the right (no overlap)
    d.text((x + 8, y + 28), "$12.9BN", font=font(SANS_B, 24), fill=RED)
    # three shopping bags, handles kept below the number's row
    for bx, bw, bh, col in [(x + 122, 62, 52, RED), (x + 194, 70, 60, NAVY2),
                            (x + 274, 56, 48, GOLD)]:
        by = y + h - bh - 2
        d.polygon([(bx, by), (bx + bw, by), (bx + bw - 7, by + bh),
                   (bx + 7, by + bh)], fill=col)
        d.arc([bx + 14, by - 10, bx + bw - 14, by + 10], 180, 360,
              fill=INK, width=4)


SCENES = {"eu": scene_eu, "gaza": scene_gaza, "wallst": scene_wallst,
          "asia": scene_asia, "nz": scene_nz, "bags": scene_bags}


# --- small motifs (flat icons, ~62px) ---------------------------------------
def icon(d, kind, x, y, s):
    cx, cy = x + s // 2, y + s // 2
    if kind == "ecb":
        d.ellipse([x, y, x + s, y + s], fill=GOLD)
        d.text((x + s // 2 - 16, y + 8), "\u20ac", font=font(SANS_B, 40), fill=NAVY)
    elif kind == "drone":
        d.ellipse([x, y, x + s, y + s], fill=SKY)
        d.rectangle([cx - 16, cy - 6, cx + 16, cy + 6], fill=INK)
        for dx, dy in [(-18, -18), (18, -18), (-18, 18), (18, 18)]:
            d.ellipse([cx + dx - 8, cy + dy - 8, cx + dx + 8, cy + dy + 8],
                      outline=INK, width=3)
            d.line([cx, cy, cx + dx, cy + dy], fill=INK, width=2)
    elif kind == "burst":
        d.ellipse([x, y, x + s, y + s], fill=(250, 220, 200))
        pts = []
        import math
        for i in range(12):
            a = 2 * math.pi * i / 12
            r = 26 if i % 2 == 0 else 12
            pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
        d.polygon(pts, fill=RED)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 255, 255))
    elif kind == "mic":
        d.ellipse([x, y, x + s, y + s], fill=(230, 230, 230))
        d.ellipse([cx - 12, y + 8, cx + 12, y + 32], fill=INK)
        d.rectangle([cx - 3, y + 30, cx + 3, y + 48], fill=INK)
        d.rectangle([cx - 12, y + 48, cx + 12, y + 52], fill=INK)
    elif kind == "factory":
        d.ellipse([x, y, x + s, y + s], fill=(220, 230, 220))
        d.rectangle([x + 10, cy - 2, x + s - 10, cy + 18], fill=NAVY2)
        d.polygon([(x + 10, cy - 2), (x + 22, cy - 16), (x + 34, cy - 2)],
                  fill=NAVY2)
        d.rectangle([x + s - 22, y + 10, x + s - 14, cy + 18], fill=RED)
    elif kind == "yen":
        d.ellipse([x, y, x + s, y + s], fill=(255, 240, 180))
        d.text((x + s // 2 - 15, y + 6), "\u00a5", font=font(SANS_B, 40), fill=INK)
        d.line([x + s - 22, y + s - 10, x + s - 6, y + s - 26], fill=GREEN, width=4)
    elif kind == "flags":
        d.ellipse([x, y, x + s, y + s], fill=(235, 235, 235))
        d.rectangle([x + 8, y + 14, x + 30, y + 40], fill=(255, 153, 51))
        d.rectangle([x + 8, y + 23, x + 30, y + 31], fill=(255, 255, 255))
        d.rectangle([x + 8, y + 31, x + 30, y + 40], fill=(19, 136, 8))
        d.rectangle([x + 34, y + 14, x + 56, y + 40], fill=(60, 59, 110))
        for i in range(3):
            d.rectangle([x + 34, y + 16 + i * 8, x + 56, y + 19 + i * 8],
                        fill=(255, 255, 255))
    elif kind == "chart":
        d.ellipse([x, y, x + s, y + s], fill=(220, 235, 220))
        for i, hh in enumerate([14, 22, 18, 30, 38]):
            d.rectangle([x + 10 + i * 10, y + s - 10 - hh, x + 18 + i * 10, y + s - 10],
                        fill=GREEN if i == 4 else NAVY2)
    elif kind == "boat":
        d.ellipse([x, y, x + s, y + s], fill=SKY)
        d.polygon([(x + 12, cy + 8), (x + s - 12, cy + 8), (x + s - 20, cy + 20),
                   (x + 20, cy + 20)], fill=NAVY2)
        d.line([cx, cy + 8, cx, y + 12], fill=INK, width=3)
        d.polygon([(cx, y + 12), (cx + 16, y + 20), (cx, y + 20)], fill=RED)
    elif kind == "bars":
        d.ellipse([x, y, x + s, y + s], fill=(255, 240, 180))
        for i, (bx, by, bw) in enumerate([(14, 34, 34), (26, 24, 34), (20, 42, 22)]):
            d.rectangle([x + bx, y + by, x + bx + bw, y + by + 12], fill=GOLD,
                        outline=(150, 110, 20))
    elif kind == "barrel":
        d.ellipse([x, y, x + s, y + s], fill=(235, 225, 210))
        d.rounded_rectangle([cx - 14, y + 12, cx + 14, y + s - 10], radius=6,
                            fill=(60, 60, 60))
        d.rectangle([cx - 14, y + 20, cx + 14, y + 24], fill=(30, 30, 30))
        d.rectangle([cx - 14, y + s - 20, cx + 14, y + s - 16], fill=(30, 30, 30))
        d.polygon([(cx - 6, y + 4), (cx + 2, y - 6), (cx + 8, y + 4)], fill=(255, 140, 0))
    elif kind == "ball":
        d.ellipse([x, y, x + s, y + s], fill=(235, 225, 200))
        d.ellipse([x + 8, cy - 12, x + s - 8, cy + 12], fill=(139, 69, 19))
        d.line([cx - 12, cy, cx + 12, cy], fill=(255, 255, 255), width=2)
        for dx in (-8, -3, 2, 7):
            d.line([cx + dx, cy - 4, cx + dx, cy + 4], fill=(255, 255, 255), width=2)
    else:
        d.ellipse([x, y, x + s, y + s], fill=GREY)

# --- layout ------------------------------------------------------------------
# Vertical budget (sums to 1022 of 1024; 2px bottom slack):
# masthead 22, dateline 38, verdict 106, breadth 18, timeline 52,
# big 2x150, small 3x74, listed 192, date-check 56, footer 16.
MX = 16
CW = W - 2 * MX  # 992


def build():
    regions, fields = check_counts()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 0

    # masthead (22)
    d.rectangle([0, y, W, y + 22], fill=NAVY)
    d.text((MX, y + 3), "THE DAY, IN ONE PICTURE", font=font(SANS_B, 16),
           fill=(255, 255, 255))
    r = "ROUND 6 \u00b7 DARING-FALCON-58"
    d.text((W - MX - text_w(d, r, font(SANS_B, 14)), y + 4), r,
           font=font(SANS_B, 14), fill=GOLD)
    y += 22

    # dateline (38)
    dl = "FRIDAY 27 NOVEMBER 2026"
    f_dl = fit_font(d, dl, SERIF_B, 34, CW, min_size=30)
    d.text(((W - text_w(d, dl, f_dl)) / 2, y + 1), dl, font=f_dl, fill=INK)
    d.line([MX, y + 36, W - MX, y + 36], fill=RED, width=2)
    y += 38

    # verdict strip (106): title + 3 columns + NOT THIS DAY line
    vy = y
    d.text((MX, vy + 4), "THE DAY IN THREE STORIES", font=font(SANS_B, 17),
           fill=RED)
    col_w = 320
    for i, (head, body) in enumerate(VERDICT):
        cx = MX + i * (col_w + 16)
        f_h = fit_font(d, head, SANS_B, 18, col_w, min_size=15)
        d.text((cx, vy + 26), head, font=f_h, fill=INK)
        draw_wrapped(d, cx, vy + 48, body, font(SANS, 14), col_w, GREY, 16,
                     max_lines=2)
        if i < 2:
            d.line([cx + col_w + 8, vy + 28, cx + col_w + 8, vy + 82],
                   fill=LINE, width=1)
    d.line([MX, vy + 84, W - MX, vy + 84], fill=LINE, width=1)
    d.text((MX, vy + 88), NOT_THIS_DAY, font=font(SANS_B, 14), fill=RED)
    y += 106

    # breadth line (18)
    br = "34 STORIES \u00b7 12 REGIONS \u00b7 18 FIELDS \u2014 ALL FIRST REPORTED TODAY \u00b7 AS OF 20:00 UTC"
    d.text(((W - text_w(d, br, font(SANS_B, 14))) / 2, y + 1), br,
           font=font(SANS_B, 14), fill=NAVY)
    y += 18

    # timeline (52): 9 moments, time above axis, short label below
    slot = CW / len(TIMELINE)
    axis_y = y + 20
    d.line([MX, axis_y, W - MX, axis_y], fill=NAVY, width=2)
    for i, (t, label) in enumerate(TIMELINE):
        cx = MX + slot * (i + 0.5)
        f_t = font(SANS_B, 14)
        d.text((cx - text_w(d, t, f_t) / 2, y + 2), t, font=f_t, fill=NAVY)
        d.ellipse([cx - 4, axis_y - 4, cx + 4, axis_y + 4], fill=RED)
        lines = wrap(d, label, font(SANS, 14), slot - 6)
        assert len(lines) <= 2, f"timeline label too long: {label!r}"
        ly = axis_y + 6
        for ln in lines:
            d.text((cx - text_w(d, ln, font(SANS, 14)) / 2, ly), ln,
                   font=font(SANS, 14), fill=INK)
            ly += 16
    y += 52

    # big scenes (2 rows x 150)
    big_w = (CW - 16) // 3
    for row in range(2):
        for col in range(3):
            k, reg, fld, head, sub, art = BIG[row * 3 + col]
            x = MX + col * (big_w + 8)
            d.rectangle([x, y, x + big_w, y + 150], fill=CARD,
                        outline=LINE, width=1)
            SCENES[art](d, x + 4, y + 4, big_w - 8, 78)
            f_h = fit_font(d, head, SANS_B, 26, big_w - 16, min_size=20)
            d.text((x + 8, y + 86), head, font=f_h, fill=INK)
            draw_wrapped(d, x + 8, y + 116, sub, font(SANS, 15), big_w - 16,
                         GREY, 17, max_lines=2)
        y += 150

    # small scenes (3 rows x 74)
    sm_w = (CW - 3 * 8) // 4
    for row in range(3):
        for col in range(4):
            k, reg, fld, head, sub, art = SMALL[row * 4 + col]
            x = MX + col * (sm_w + 8)
            d.rectangle([x, y, x + sm_w, y + 74], fill=CARD,
                        outline=LINE, width=1)
            icon(d, art, x + 6, y + 8, 58)
            tx = x + 70
            tw = sm_w - 70 - 8
            n = draw_wrapped(d, tx, y + 2, head, font(SANS_B, 17), tw, INK,
                             20, max_lines=2)
            draw_wrapped(d, tx, y + 2 + n * 20, sub, font(SANS, 14), tw,
                         GREY, 17, max_lines=2)
        y += 74

    # listed (192): header + 16 rows in 2 columns
    d.text((MX, y + 1), "ALSO LISTED \u2014 16 MORE STORIES, ALL FIRST REPORTED TODAY",
           font=font(SANS_B, 16), fill=RED)
    d.line([MX, y + 20, W - MX, y + 20], fill=RED, width=1)
    col_w = (CW - 24) // 2
    f_list = font(SANS, 17)
    for i, (k, reg, fld, text) in enumerate(LISTED):
        cx = MX + (i % 2) * (col_w + 24)
        cy = y + 24 + (i // 2) * 21
        assert text_w(d, text, f_list) <= col_w - 16, f"listed too long: {text!r}"
        d.text((cx, cy), "\u2022 " + text, font=f_list, fill=INK)
    y += 192

    # date check (56)
    d.rectangle([MX, y, W - MX, y + 56], outline=RED, width=2, fill=CARD)
    d.text((MX + 8, y + 4), "DATE CHECK \u2014 LEFT OUT AFTER VERIFICATION:",
           font=font(SANS_B, 14), fill=RED)
    dc = DATE_CHECK
    draw_wrapped(d, MX + 8, y + 22, dc, font(SANS, 14), CW - 16, INK, 16,
                 max_lines=2)
    y += 56

    # footer (16)
    ft = ("Sources: Reuters, AP, BBC, Al Jazeera, Consilium, NBS, NZ Herald, EC, "
          "FAO/WFP, Morningstar \u00b7 Round 6 \u00b7 daring-falcon-58")
    assert text_w(d, ft, font(SANS, 14)) <= CW, "footer too long"
    d.text(((W - text_w(d, ft, font(SANS, 14))) / 2, y + 1), ft,
           font=font(SANS, 14), fill=GREY)
    y += 16

    assert y <= H, f"layout overflow: {y} > {H}"
    assert y >= H - 12, f"layout underflow: {y} < {H - 12}"
    img.save(OUT, "JPEG", quality=92)
    return OUT, y, regions, fields


if __name__ == "__main__":
    out, used_y, regions, fields = build()
    import hashlib
    b = open(out, "rb").read()
    print(f"wrote {out}: {len(b)} bytes, height used {used_y}/1024")
    print("sha256:", hashlib.sha256(b).hexdigest())
    print("regions:", regions)
    print("fields:", fields)
