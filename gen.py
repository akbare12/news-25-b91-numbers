#!/usr/bin/env python3
"""Render the 25 Nov 2026 world-news front page (1024x1024, <1 MiB).

NUMBERS angle: a 6-number strip on top + a big-number badge on every
hero/card scene. All facts from KANON-20261125.md + KANON-ADDENDUM-B5.md.
50 stories, 10 regions, 3 heroes + 10 cards + 37 ALSO items.
Build-time only; the grader runs main.py (stdlib only).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = os.path.join(FD, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FD, "DejaVuSans.ttf")
SANS_B = os.path.join(FD, "DejaVuSans-Bold.ttf")

PAPER = (247, 243, 234)
INK = (17, 17, 17)
MUTED = (90, 86, 78)
RED = (179, 32, 44)
BLUE = (29, 78, 137)
GOLD = (176, 132, 30)
GREEN = (46, 110, 70)
LINE = (200, 192, 175)
CARD_BG = (255, 255, 255)
SKY = (214, 230, 242)
DARK = (24, 34, 48)

CHIP = {"C": (46, 110, 70), "R": (176, 132, 30), "CL": (179, 32, 44)}

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def tw(draw, text, f):
    return draw.textlength(text, font=f)


def wrap(draw, text, f, width):
    """Greedy wrap; returns list of lines, each fitting width."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(draw, trial, f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, f, width, max_lines, shrink_to=7):
    """Wrap text; shrink font until it fits max_lines. Raises if impossible."""
    size = f.size
    while size >= shrink_to:
        ff = font(f.path, size)
        lines = wrap(draw, text, ff, width)
        if len(lines) <= max_lines:
            return lines, ff
        size -= 1
    raise AssertionError("TEXT OVERFLOW: %r needs %d lines at min size" % (text, len(lines)))


def draw_lines(draw, lines, f, x, y, lh, color=INK):
    for i, ln in enumerate(lines):
        draw.text((x, y + i * lh), ln, font=f, fill=color)
    return y + len(lines) * lh


def rrect(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def badge(draw, x, y, text, f, bg=RED, fg=(255, 255, 255), pad_x=7, pad_y=4):
    """Big-number badge fully inside its scene box (caller gives x,y inside)."""
    w = int(tw(draw, text, f)) + 2 * pad_x
    h = f.size + 2 * pad_y
    rrect(draw, [x, y, x + w, y + h], 5, fill=bg)
    draw.text((x + pad_x, y + pad_y - 1), text, font=f, fill=fg)
    return w, h


def chip(draw, x, y, letter):
    """Certainty chip: 14x14 rounded square with letter."""
    c = CHIP[letter]
    rrect(draw, [x, y, x + 14, y + 14], 3, fill=c)
    f = font(SANS_B, 9)
    w = tw(draw, letter, f)
    draw.text((x + (14 - w) / 2, y + 2), letter, font=f, fill=(255, 255, 255))

# ---------------------------------------------------------------- data
HEROES = [
    dict(kicker="TRADE  \u00b7  WASHINGTON", badge="20%",
         head="Trump hits 14 partners with new tariffs",
         deck="China faces 20%, the EU 15% and Vietnam 20% after an "
              "8-month probe into excess industrial capacity.",
         why="WHY IT MATTERS: Import costs rise for US buyers just "
             "before the Thanksgiving holiday.",
         scene="tariffs", cert="C"),
    dict(kicker="MARKETS  \u00b7  SEOUL", badge="\u22126.16%",
         head="Kospi crashes 6.16% as AI chip sell-off deepens",
         deck="Samsung falls 9.87% and SK Hynix 11.05% as foreign "
              "funds sell a net \u20a91.95 trillion of shares.",
         why="WHY IT MATTERS: One day earlier the Kospi had gained "
             "6% \u2014 all of that gain is now gone.",
         scene="kospi", cert="C"),
    dict(kicker="SPACE  \u00b7  JIUQUAN", badge="08:18",
         head="Shenzhou-24 docks at Tiangong station",
         deck="Pakistan pilot Muhammad Zeeshan Ali becomes the first "
              "foreign astronaut to board China's space station.",
         why="WHY IT MATTERS: Tiangong opens to foreign crews for "
             "the first time in its history.",
         scene="shenzhou", cert="C"),
]

CARDS = [
    dict(kicker="BOGOR", badge="9", cert="C", scene="mine",
         head="9 dead, 17 trapped in flooded gold mine",
         sub="Illegal shaft 100 m deep, hit by flash floods."),
    dict(kicker="GAZA", badge="4", cert="C", scene="gaza",
         head="Strike kills Hamas security chief, wife, 2 daughters",
         sub="IDF confirms Colonel Abuelouf, 47, killed in Shati."),
    dict(kicker="CAIRO", badge="31", cert="C", scene="cairo",
         head="Fuel tanker fire kills 31 on Cairo ring road",
         sub="Blaze spreads to 27 vehicles; 21 people injured."),
    dict(kicker="CARTAGENA", badge="76", cert="C", scene="cartagena",
         head="76 hostages freed after 18-hour siege",
         sub="Troops storm supermarket; 1 captor killed, 4 held."),
    dict(kicker="SOLOMONS", badge="$740m", cert="C", scene="solomons",
         head="Australia signs $740m security pact",
         sub="Solomons name Australia defence partner of choice."),
    dict(kicker="IOWA", badge="5 TONS", cert="C", scene="iowa",
         head="Army blows up 5 tons of toxic explosive",
         sub="Entire lead azide stockpile, 68 barrels, destroyed."),
    dict(kicker="MADRID", badge="90 DAYS", cert="C", scene="madrid",
         head="Abrego Garcia lands in Spain a free man",
         sub="Enters on a 90-day tourist visa after self-deporting."),
    dict(kicker="NEW YORK", badge="100th", cert="C", scene="macys",
         head="Macy's parade delayed first time in 100 years",
         sub="Nor'easter winds of 30-40 mph ground the balloons."),
    dict(kicker="SUDAN", badge="19", cert="R", scene="sudan",
         head="RSF drone strikes kill 19, rights group reports",
         sub="Reported 25 Nov; attacks hit Blue Nile on 24 Nov."),
    dict(kicker="WASHINGTON", badge="4.3%", cert="C", scene="gdp",
         head="US GDP revised up to 4.3% in Q3",
         sub="Core inflation stays high at 3.3%, Fed watchers say."),
]

# (cert, text) — every item <= 72 chars so it fits one 8px line in a column.
ALSO = [
    ("C", "China tariff 20%, could rise to 40% if truce fails"),
    ("C", "EU tariff capped at 15% under the new US plan"),
    ("C", "Vietnam 20%, or 35% if trade talks fail"),
    ("C", "India 17%, or 25% if trade talks fail"),
    ("C", "Indonesia, Malaysia, Thailand set at 18%"),
    ("C", "Singapore 10%, the lowest rate of the 14"),
    ("C", "Brazil Embraer jets hit with a 10% tariff"),
    ("C", "USTR sets tariff hearing for 25 January"),
    ("C", "Section 301 probe ran for eight months"),
    ("C", "S&P 500 closes down 0.25% on Wednesday"),
    ("C", "Taiex falls 4.8% in Taipei as chips slide"),
    ("C", "Nikkei falls 2.8% in Tokyo on AI doubts"),
    ("C", "Kospi circuit breaker trips at 09:08 local"),
    ("C", "Foreign funds sell a net \u20a91.95 trillion"),
    ("C", "Kospi closes at lowest since 13 January"),
    ("C", "Shenzhou-24 launches at 08:18 Beijing time"),
    ("C", "Shenzhou-24 docks 3.5 hours after launch"),
    ("C", "Crew enters Tiangong at 06:35 GMT"),
    ("C", "Ali stays 5-10 days, returns on Shenzhou-23"),
    ("C", "China flies its 18th crewed spaceflight"),
    ("C", "Tang Hongbo makes his third Tiangong visit"),
    ("C", "Second Gaza strike kills 1 in Karama district"),
    ("C", "Cairo fire spreads to 27 vehicles on ring road"),
    ("C", "39 ambulances sent to the Cairo tanker crash"),
    ("C", "10 Cartagena hostages freed on Tuesday first"),
    ("C", "Cartagena airport flights briefly halted"),
    ("C", "Pact bars any foreign military base in Solomons"),
    ("R", "Pact shifts Solomons from its 2022 China deal"),
    ("C", "EPA finds 0.0 lead in air after Iowa blast"),
    ("C", "Iowa blast used 68 barrels of lead azide"),
    ("C", "Abrego Garcia enters on 90-day tourist visa"),
    ("C", "Abrego Garcia flew out of the US on 24 Nov"),
    ("C", "Macy's winds 30-40 mph, gusts to 65 mph"),
    ("C", "Balloons grounded if winds pass 23 mph"),
    ("C", "US consumer confidence at near 2-year high"),
    ("C", "Core inflation stuck at 3.3%, Fed's gauge"),
    ("R", "Libya vows retaliation as 2 officers' deaths told"),
]

# region counts must sum to 50 (3 heroes + 10 cards + 37 ALSO)
REGIONS = [
    ("E. ASIA", 14), ("N. AMERICA", 13), ("AFRICA", 5),
    ("SE ASIA", 4), ("LATIN AM.", 4), ("EUROPE", 3),
    ("OCEANIA", 3), ("MIDEAST", 2), ("S. ASIA", 1), ("GLOBAL", 1),
]

UTC = [
    ("00:08", "Kospi circuit breaker trips in Seoul"),
    ("00:18", "Shenzhou-24 launches from Jiuquan"),
    ("03:56", "Shenzhou-24 docks at Tiangong"),
    ("06:30", "Cartagena hostages freed by troops"),
    ("13:30", "US GDP data: Q3 growth revised to 4.3%"),
    ("15:00", "Iowa Army plant detonates lead azide"),
]

NUMBERS = [
    ("20%", "CHINA TARIFF RATE"),
    ("\u22126.16%", "KOSPI FALL"),
    ("31", "DEAD \u00b7 CAIRO FIRE"),
    ("76", "HOSTAGES FREED"),
    ("9", "DEAD \u00b7 BOGOR MINE"),
    ("$740m", "SOLOMONS PACT"),
]

PINS = [
    (1, "Seoul \u00b7 Kospi crash", 127, 37),
    (2, "Jiuquan \u00b7 Shenzhou-24", 100, 40),
    (3, "Washington \u00b7 Tariffs", -77, 39),
    (4, "Bogor \u00b7 Gold mine", 107, -6.6),
    (5, "Gaza \u00b7 Strike", 34.5, 31.5),
    (6, "Cairo \u00b7 Tanker fire", 31.2, 30),
    (7, "Cartagena \u00b7 Siege", -75.5, 10.4),
    (8, "Solomons \u00b7 Pact", 160, -9),
    (9, "Iowa \u00b7 Blast", -93, 42),
    (10, "Madrid \u00b7 Abrego Garcia", -3.7, 40.4),
    (11, "New York \u00b7 Parade", -74, 40.7),
    (12, "Blue Nile \u00b7 Sudan", 34, 11),
    (13, "Brussels \u00b7 EU tariff", 4.35, 50.85),
]

# ---------------------------------------------------------------- scenes
def scene_img(kind, w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    if kind == "tariffs":
        d.rectangle([0, 0, w, h], fill=(214, 230, 242))
        d.rectangle([0, h - 26, w, h], fill=(29, 78, 137))
        d.rectangle([0, h - 26, w, h - 22], fill=(120, 160, 195))
        cols = [(179, 32, 44), (29, 78, 137), (176, 132, 30), (46, 110, 70)]
        x = 14
        for i, c in enumerate(cols):
            hh = 34 + (i % 2) * 12
            d.rectangle([x, h - 26 - hh, x + 52, h - 26], fill=c, outline=(255, 255, 255))
            d.line([x, h - 26 - hh + 11, x + 52, h - 26 - hh + 11], fill=(255, 255, 255), width=1)
            x += 60
        d.line([10, 18, w - 10, 18], fill=(60, 60, 60), width=3)
        d.line([30, 18, 30, h - 60], fill=(60, 60, 60), width=3)
        d.line([w - 40, 18, w - 40, h - 60], fill=(60, 60, 60), width=3)
    elif kind == "kospi":
        d.rectangle([0, 0, w, h], fill=DARK)
        for gy in range(0, h, 18):
            d.line([0, gy, w, gy], fill=(45, 58, 74), width=1)
        pts = [(8, 14), (40, 26), (75, 22), (110, 44), (150, 40),
               (185, 62), (220, 58), (255, 84), (290, 104)]
        d.line(pts, fill=(235, 70, 70), width=4, joint="curve")
        for p in pts[::2]:
            d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=(255, 255, 255))
        d.polygon([(8, 14), (40, 26), (75, 22), (110, 44), (150, 40),
                   (185, 62), (220, 58), (255, 84), (290, 104), (290, h), (8, h)],
                  fill=(179, 32, 44, 90))
    elif kind == "shenzhou":
        d.rectangle([0, 0, w, h], fill=(10, 16, 30))
        for sx, sy in [(20, 12), (70, 30), (140, 10), (210, 24), (270, 12),
                       (45, 55), (180, 48), (240, 58), (110, 70)]:
            d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
        d.ellipse([w - 95, 12, w - 25, 82], fill=(200, 205, 215))
        d.ellipse([w - 85, 22, w - 55, 52], fill=(170, 175, 190))
        d.rectangle([18, 46, 34, 96], fill=(235, 235, 235))
        d.polygon([(18, 46), (26, 28), (34, 46)], fill=(179, 32, 44))
        d.polygon([(18, 70), (6, 88), (18, 82)], fill=(179, 32, 44))
        d.polygon([(34, 70), (46, 88), (34, 82)], fill=(179, 32, 44))
        d.polygon([(22, 96), (26, h - 4), (30, 96)], fill=(255, 170, 40))
        d.rectangle([120, 60, 200, 72], fill=(120, 130, 145))
        d.rectangle([150, 48, 170, 84], fill=(160, 170, 185))
        d.rectangle([104, 62, 120, 70], fill=(60, 90, 160))
        d.rectangle([200, 62, 216, 70], fill=(60, 90, 160))
    elif kind == "mine":
        d.rectangle([0, 0, w, h], fill=(122, 90, 58))
        d.polygon([(0, h), (0, 22), (60, 8), (130, 20), (w, 12), (w, h)], fill=(96, 68, 40))
        d.rectangle([w // 2 - 8, 18, w // 2 + 8, h], fill=(30, 20, 12))
        d.line([w // 2 - 8, 18, w // 2 + 8, 18], fill=(255, 200, 80), width=2)
        for lx, ly in [(30, 30), (w - 40, 26), (w - 70, 40)]:
            d.ellipse([lx, ly, lx + 5, ly + 5], fill=(255, 210, 90))
        d.rectangle([0, h - 8, w, h], fill=(60, 130, 190))
    elif kind == "gaza":
        d.rectangle([0, 0, w, h], fill=(226, 214, 190))
        for bx, bh in [(8, 26), (34, 34), (64, 22), (96, 30), (128, 24), (156, 32)]:
            d.rectangle([bx, h - bh, bx + 24, h], fill=(120, 108, 92))
            d.rectangle([bx + 5, h - bh + 5, bx + 10, h - bh + 10], fill=(60, 55, 48))
        d.ellipse([120, 2, 150, 22], fill=(140, 130, 120))
        d.ellipse([132, 0, 162, 18], fill=(160, 150, 140))
    elif kind == "cairo":
        d.rectangle([0, 0, w, h], fill=(40, 32, 28))
        d.polygon([(60, h), (80, 12), (95, 26), (108, 6), (122, 24),
                   (138, 10), (150, h)], fill=(255, 140, 30))
        d.polygon([(85, h), (100, 22), (112, 34), (125, 20), (135, h)],
                  fill=(255, 210, 60))
        d.rectangle([10, h - 18, 52, h - 8], fill=(90, 90, 100))
        d.rectangle([52, h - 14, 62, h - 8], fill=(120, 120, 130))
    elif kind == "cartagena":
        d.rectangle([0, 0, w, h], fill=(29, 78, 137))
        d.rectangle([14, 16, w - 14, h - 8], fill=(247, 243, 234))
        d.rectangle([14, 16, w - 14, 26], fill=(179, 32, 44))
        d.rectangle([24, 32, 60, h - 8], fill=(120, 160, 195))
        d.rectangle([70, 32, 106, h - 8], fill=(120, 160, 195))
        d.ellipse([w - 62, 28, w - 30, h - 10], fill=(46, 110, 70))
        d.line([w - 54, h - 24, w - 46, h - 16], fill=(255, 255, 255), width=3)
        d.line([w - 46, h - 16, w - 36, h - 32], fill=(255, 255, 255), width=3)
    elif kind == "solomons":
        d.rectangle([0, 0, w, h], fill=(150, 195, 225))
        d.ellipse([w - 40, 6, w - 16, 30], fill=(255, 210, 90))
        for ix, iw in [(10, 60), (80, 44), (140, 52)]:
            d.ellipse([ix, h - 20, ix + iw, h - 6], fill=(46, 110, 70))
            d.line([ix + iw // 2, h - 34, ix + iw // 2, h - 20], fill=(90, 70, 40), width=2)
            d.polygon([(ix + iw // 2, h - 34), (ix + iw // 2 + 14, h - 29),
                       (ix + iw // 2, h - 24)], fill=(179, 32, 44))
        d.line([0, h - 6, w, h - 6], fill=(255, 255, 255), width=1)
    elif kind == "iowa":
        d.rectangle([0, 0, w, h], fill=(60, 55, 48))
        cx, cy = w // 2, h // 2 + 4
        for r, c in [(26, (255, 210, 60)), (18, (255, 140, 30)), (10, (255, 80, 20))]:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
        for ang in range(0, 360, 30):
            import math
            x2 = cx + int(34 * math.cos(math.radians(ang)))
            y2 = cy + int(34 * math.sin(math.radians(ang)))
            d.line([cx, cy, x2, y2], fill=(255, 210, 60), width=2)
        d.rectangle([0, h - 6, w, h], fill=(40, 36, 30))
    elif kind == "madrid":
        d.rectangle([0, 0, w, h], fill=(250, 200, 90))
        d.ellipse([w - 46, 4, w - 14, 36], fill=(255, 240, 180))
        d.polygon([(20, 26), (90, 18), (150, 22), (165, 26), (90, 32)],
                  fill=(255, 255, 255))
        d.polygon([(60, 22), (70, 8), (78, 22)], fill=(255, 255, 255))
        d.polygon([(60, 28), (70, 42), (78, 28)], fill=(255, 255, 255))
        d.rectangle([0, h - 10, w, h], fill=(120, 90, 60))
    elif kind == "macys":
        d.rectangle([0, 0, w, h], fill=(180, 210, 235))
        for bx, bh in [(6, 20), (30, 28), (150, 24), (172, 30)]:
            d.rectangle([bx, h - bh, bx + 16, h], fill=(90, 100, 115))
        d.ellipse([w // 2 - 26, 2, w // 2 + 26, 30], fill=(179, 32, 44))
        d.ellipse([w // 2 - 18, 30, w // 2 - 10, 40], fill=(179, 32, 44))
        d.ellipse([w // 2 + 10, 30, w // 2 + 18, 40], fill=(179, 32, 44))
        d.line([w // 2 - 14, 40, w // 2 - 14, h - 12], fill=(60, 60, 60), width=1)
        d.line([w // 2 + 14, 40, w // 2 + 14, h - 12], fill=(60, 60, 60), width=1)
    elif kind == "sudan":
        d.rectangle([0, 0, w, h], fill=(232, 214, 170))
        d.ellipse([120, 2, 155, 24], fill=(150, 140, 125))
        d.ellipse([132, 0, 164, 18], fill=(170, 160, 145))
        d.rectangle([20, h - 16, w - 20, h - 10], fill=(120, 110, 95))
        d.rectangle([20, h - 28, 70, h - 16], fill=(140, 125, 100))
        d.rectangle([80, h - 24, 120, h - 10], fill=(140, 125, 100))
        d.ellipse([150, h - 30, 162, h - 18], fill=(179, 32, 44))
    elif kind == "gdp":
        d.rectangle([0, 0, w, h], fill=(235, 240, 235))
        bars = [10, 16, 14, 22, 30]
        for i, bh in enumerate(bars):
            x0 = 16 + i * 34
            d.rectangle([x0, h - 6 - bh, x0 + 22, h - 6],
                        fill=(46, 110, 70) if i < 4 else (29, 78, 137))
        d.line([(16, h - 34), (60, h - 30), (94, h - 22), (128, h - 16), (162, h - 8)],
               fill=(179, 32, 44), width=2)
    else:
        d.rectangle([0, 0, w, h], fill=SKY)
    return im

# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 4], fill=RED)

    # masthead
    f_title = font(SERIF_B, 30)
    title = "THE WORLD IN NUMBERS"
    assert tw(d, title, f_title) <= 992, "masthead too wide"
    d.text(((W - tw(d, title, f_title)) / 2, 8), title, font=f_title, fill=INK)
    f_sub = font(SANS_B, 11)
    sub = "WEDNESDAY  25  NOVEMBER  2026    \u00b7    50 STORIES    \u00b7    10 REGIONS"
    d.text(((W - tw(d, sub, f_sub)) / 2, 42), sub, font=f_sub, fill=RED)
    d.line([16, 56, 1008, 56], fill=INK, width=2)

    # NUMBERS strip: 6 fixed boxes
    y0 = 62
    bw, gap = 158, 8
    for i, (num, label) in enumerate(NUMBERS):
        x = 18 + i * (bw + gap)
        rrect(d, [x, y0, x + bw, y0 + 42], 4, fill=CARD_BG, outline=LINE)
        f_num = font(SANS_B, 20)
        assert tw(d, num, f_num) <= bw - 8, "number too wide: " + num
        d.text((x + (bw - tw(d, num, f_num)) / 2, y0 + 3), num, font=f_num, fill=RED)
        f_lab = font(SANS_B, 8)
        assert tw(d, label, f_lab) <= bw - 8, "number label too wide: " + label
        d.text((x + (bw - tw(d, label, f_lab)) / 2, y0 + 28), label, font=f_lab, fill=MUTED)

    # heroes: 3 columns, fixed interior zones so WHY never overlaps deck
    hy, hh = 110, 288
    hw = 325
    for i, hero in enumerate(HEROES):
        x = 16 + i * 333
        rrect(d, [x, hy, x + hw, hy + hh], 4, fill=CARD_BG, outline=LINE)
        d.line([x, hy, x + hw, hy], fill=RED, width=3)
        f_k = font(SANS_B, 10)
        assert tw(d, hero["kicker"], f_k) <= hw - 34, "hero kicker too wide"
        d.text((x + 10, hy + 8), hero["kicker"], font=f_k, fill=RED)
        chip(d, x + hw - 24, hy + 7, hero["cert"])
        lines, f_h = fit_lines(d, hero["head"], font(SANS_B, 18), hw - 20, 2)
        assert "..." not in hero["head"]
        draw_lines(d, lines, f_h, x + 10, hy + 28, 21)
        lines, f_deck = fit_lines(d, hero["deck"], font(SANS, 11), hw - 20, 3)
        draw_lines(d, lines, f_deck, x + 10, hy + 78, 14)
        sx, sy, sh = x + 10, hy + 128, 118
        img.paste(scene_img(hero["scene"], hw - 20, sh), (sx, sy))
        d.rectangle([sx, sy, sx + hw - 20, sy + sh], outline=LINE)
        f_b = font(SANS_B, 16)
        bw2, _ = badge(d, sx + hw - 20 - 6 - int(tw(d, hero["badge"], f_b)) - 14,
                        sy + 6, hero["badge"], f_b)
        # badge right edge stays >=6px inside the scene box
        assert sx + hw - 20 - 6 - int(tw(d, hero["badge"], f_b)) - 14 + bw2 \
            <= sx + hw - 20 - 6
        lines, f_w = fit_lines(d, hero["why"], font(SANS_B, 10), hw - 20, 2)
        draw_lines(d, lines, f_w, x + 10, hy + 256, 13, color=BLUE)

    # cards: 2 rows x 5
    cw, ch = 192, 122
    for r in range(2):
        for c in range(5):
            card = CARDS[r * 5 + c]
            x = 16 + c * 200
            y = 404 + r * 126
            rrect(d, [x, y, x + cw, y + ch], 4, fill=CARD_BG, outline=LINE)
            f_k = font(SANS_B, 9)
            assert tw(d, card["kicker"], f_k) <= cw - 34, "card kicker too wide: " + card["kicker"]
            d.text((x + 8, y + 6), card["kicker"], font=f_k, fill=RED)
            chip(d, x + cw - 22, y + 5, card["cert"])
            lines, f_h = fit_lines(d, card["head"], font(SANS_B, 11), cw - 16, 2)
            draw_lines(d, lines, f_h, x + 8, y + 22, 13)
            sx, sy, sh = x + 8, y + 50, 42
            img.paste(scene_img(card["scene"], cw - 16, sh), (sx, sy))
            d.rectangle([sx, sy, sx + cw - 16, sy + sh], outline=LINE)
            f_b = font(SANS_B, 12)
            btxt = card["badge"]
            bw2 = int(tw(d, btxt, f_b)) + 14
            assert bw2 <= cw - 16 - 8, "card badge too wide: " + btxt
            badge(d, sx + cw - 16 - 4 - bw2, sy + 4, btxt, f_b)
            lines, f_s = fit_lines(d, card["sub"], font(SANS, 8), cw - 16, 2)
            draw_lines(d, lines, f_s, x + 8, y + 96, 10, color=MUTED)

    # map + region bar + pin key
    my = 660
    d.text((16, my - 2), "WORLD MAP \u2014 13 PINS", font=font(SANS_B, 9), fill=INK)
    mx0, my0, mw, mh = 16, my + 12, 424, 104
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=(205, 225, 238), outline=LINE)

    def px(lon):
        return mx0 + (lon + 170) / 360.0 * mw

    def py(lat):
        return my0 + (75 - lat) / 130.0 * mh

    continents = [
        [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-55, 60),
         (-60, 47), (-75, 35), (-80, 25), (-97, 16), (-105, 20), (-115, 30),
         (-125, 40), (-125, 49), (-150, 60)],
        [(-80, 10), (-60, 5), (-50, -5), (-35, -8), (-40, -25), (-55, -35),
         (-70, -55), (-75, -40), (-80, -20)],
        [(-10, 36), (-5, 48), (0, 50), (10, 58), (20, 60), (30, 70), (40, 68),
         (30, 55), (20, 45), (12, 44), (0, 40)],
        [(-17, 15), (-10, 30), (10, 37), (30, 32), (35, 28), (43, 12),
         (51, 10), (40, -5), (35, -20), (20, -35), (12, -18), (8, 4), (-8, 4)],
        [(40, 68), (60, 70), (90, 75), (130, 72), (160, 66), (180, 65),
         (160, 60), (140, 40), (127, 35), (120, 25), (105, 10), (100, 8),
         (95, 15), (90, 22), (80, 8), (75, 20), (65, 25), (55, 26), (48, 30), (40, 36)],
        [(113, -22), (125, -15), (142, -11), (150, -20), (153, -28),
         (140, -38), (130, -32), (115, -35)],
    ]
    for poly in continents:
        d.polygon([(px(lo), py(la)) for lo, la in poly], fill=(190, 200, 170),
                  outline=(140, 150, 125))
    f_pin = font(SANS_B, 8)
    for n, _label, lon, lat in PINS:
        cx, cy = px(lon), py(lat)
        assert mx0 + 8 <= cx <= mx0 + mw - 8 and my0 + 8 <= cy <= my0 + mh - 8, \
            "pin out of map: %d" % n
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED, outline=(255, 255, 255))
        t = str(n)
        d.text((cx - tw(d, t, f_pin) / 2, cy - 6), t, font=f_pin, fill=(255, 255, 255))

    # region bar: short labels, fixed label column, value after bar
    rx = 448
    d.text((rx, my - 2), "STORIES BY REGION \u2014 TOTAL 50", font=font(SANS_B, 9), fill=INK)
    f_r = font(SANS_B, 9)
    f_v = font(SANS_B, 9)
    for i, (label, val) in enumerate(REGIONS):
        yy = my + 12 + i * 10
        assert tw(d, label, f_r) <= 78, "region label too wide: " + label
        d.text((rx, yy), label, font=f_r, fill=INK)
        bx = rx + 82
        bl = int(val / 14.0 * 180)
        d.rectangle([bx, yy + 1, bx + bl, yy + 8], fill=BLUE)
        d.text((bx + bl + 4, yy), str(val), font=f_v, fill=INK)

    # pin key
    kx = 768
    d.text((kx, my - 2), "MAP PINS", font=font(SANS_B, 9), fill=INK)
    f_pk = font(SANS, 8)
    for i, (n, label, _lo, _la) in enumerate(PINS):
        t = "%d  %s" % (n, label)
        assert tw(d, t, f_pk) <= 240, "pin key too wide: " + t
        d.text((kx, my + 12 + i * 8), t, font=f_pk, fill=INK)

    # UTC strip: 6 fixed-width columns, time on top, label wrapped below
    uy = 782
    d.line([16, uy - 4, 1008, uy - 4], fill=LINE, width=1)
    d.text((16, uy), "TIMELINE \u2014 UTC", font=font(SANS_B, 9), fill=INK)
    f_t = font(SANS_B, 12)
    f_l = font(SANS, 9)
    for i, (t, label) in enumerate(UTC):
        x = 16 + i * 166
        assert x + 158 <= 1008, "utc column overflow"
        d.text((x, uy + 12), t + " UTC", font=f_t, fill=RED)
        lines, _ = fit_lines(d, label, f_l, 158, 2)
        draw_lines(d, lines, f_l, x, uy + 28, 11, color=INK)
    d.line([16, uy + 48, 1008, uy + 48], fill=LINE, width=1)

    # ALSO: 37 items, 3 columns x 13 rows, one line each
    ay = 838
    d.text((16, ay), "ALSO TODAY \u2014 37 MORE STORIES",
           font=font(SANS_B, 10), fill=INK)
    f_a = font(SANS, 8)
    f_c = font(SANS_B, 7)
    col_w = 325
    for idx, (cert, text) in enumerate(ALSO):
        col, row = divmod(idx, 13)
        x = 16 + col * 333
        y = ay + 14 + int(row * 8.5)
        assert tw(d, text, f_a) <= col_w - 18, "also too wide: " + text
        c = CHIP[cert]
        rrect(d, [x, y, x + 11, y + 9], 2, fill=c)
        d.text((x + (11 - tw(d, cert, f_c)) / 2, y + 1), cert, font=f_c,
               fill=(255, 255, 255))
        d.text((x + 14, y), text, font=f_a, fill=INK)

    # footer: DATE CHECK (2 lines) + HOW SURE legend + sources
    fy = 970
    d.line([16, fy - 4, 1008, fy - 4], fill=INK, width=1)
    f_f = font(SANS_B, 10)
    l1 = "DATE CHECK \u2014 NOT 25 NOV: Huawei verdict was 24 Nov  \u00b7  " \
         "PIF Tower, 11 injured, was 24 Nov"
    l2 = "ALSO NOT 25 NOV: Nvidia CEO reinstated 23 Nov  \u00b7  " \
         "Sudan strikes happened on the night of 24 Nov"
    assert tw(d, l1, f_f) <= 992 and tw(d, l2, f_f) <= 992, "date check too wide"
    d.text((16, fy), l1, font=f_f, fill=RED)
    d.text((16, fy + 13), l2, font=f_f, fill=RED)
    f_lg = font(SANS, 9)
    l3 = "HOW SURE:   C = CONFIRMED (official source)      R = REPORTED      " \
         "CL = CLAIMED (unverified)"
    assert tw(d, l3, f_lg) <= 992
    d.text((16, fy + 28), l3, font=f_lg, fill=INK)
    f_s = font(SANS, 8)
    l4 = "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 Xinhua \u00b7 Korea Exchange " \
         "\u00b7 pm.gov.au \u2014 every story dated 25 Nov 2026 unless marked."
    assert tw(d, l4, f_s) <= 992
    d.text((16, fy + 41), l4, font=f_s, fill=MUTED)

    img.save(OUT, optimize=True)
    return OUT


if __name__ == "__main__":
    assert len(HEROES) == 3 and len(CARDS) == 10 and len(ALSO) == 37, \
        "story counts wrong"
    assert sum(v for _, v in REGIONS) == 50, "region total != 50"
    assert len(REGIONS) == 10 and len(UTC) == 6 and len(PINS) == 13, "section counts wrong"
    assert len(NUMBERS) == 6
    assert 3 + 10 + 37 == 50, "total stories != 50"
    path = render()
    size = os.path.getsize(path)
    im = Image.open(path)
    assert im.size == (1024, 1024), im.size
    assert size < 1024 * 1024, "file too big: %d bytes" % size
    print("OK %s %dx%d %d bytes" % (path, im.size[0], im.size[1], size))
    print("stories=50 heroes=3 cards=10 also=37 regions=10 pins=13 utc=6")
