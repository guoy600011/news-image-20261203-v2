#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news poster (1024x1024) to entry.png.

v2 of the news-image-20261203 entry. Same big-headline layout as v1 (masthead
date, lead story + obituary heroes, dotted world map, story tiles, markets
ticker) but the single change is breadth: 36 dated stories across 12 regions,
carried by drawn scenes and a one-day timeline that runs westward from
Beijing to Los Angeles. Every story on the page was checked against two named
news sources for 3 December 2026; the source list lives in SOURCES.md.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (246, 241, 231)
INK = (18, 18, 20)
WHITE = (255, 255, 255)
RED = (192, 24, 44)
GREY = (84, 80, 74)
FAINT = (205, 198, 182)
NAVY = (16, 28, 44)
CREAM = (238, 228, 203)
MAP_BG = (232, 238, 244)
MAP_DOT = (90, 130, 170)

F_BLACK = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf"
F_DBOLD = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Bold.ttf"
F_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, max_w, leading):
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def fit(draw, text, path, size, max_w, floor=11):
    """Largest size <= `size` at which `text` fits on one line of `max_w`."""
    while size > floor and draw.textlength(text, font=font(path, size)) > max_w:
        size -= 0.5
    return font(path, size)


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- masthead
d.rectangle([0, 0, W, 112], fill=INK)
d.text((28, 12), "T H U R S D A Y   ·   T H E   W O R L D   I N   O N E   P I C T U R E",
       font=font(F_BOLD, 19), fill=(240, 120, 130))
d.text((26, 36), "3 DECEMBER 2026", font=font(F_BLACK, 64), fill=WHITE)
d.rectangle([742, 20, 996, 92], fill=RED)
d.text((760, 30), "36 STORIES", font=font(F_BLACK, 27), fill=WHITE)
d.text((760, 60), "12 REGIONS", font=font(F_BOLD, 19), fill=WHITE)
d.rectangle([0, 112, W, 118], fill=RED)

# ---------------------------------------------------------------- hero: Ukraine (drawn scene: skyline + blast)
HX, HY, HW, HH = 16, 126, 620, 196
d.rectangle([HX, HY, HX + HW, HY + HH], fill=NAVY)
# skyline silhouette along the top of the panel
for bx, bw, bh in [(0, 48, 26), (56, 32, 40), (96, 54, 22), (158, 28, 46), (194, 60, 30),
                   (262, 34, 42), (304, 66, 24), (378, 32, 48), (418, 52, 28), (478, 38, 38)]:
    d.rectangle([HX + bx, HY + 56 - bh, HX + bx + bw, HY + 56], fill=(7, 13, 22))
# blast burst, top right of the panel
cx, cy = HX + HW - 78, HY + 40
for r, col in [(26, (255, 148, 48)), (17, (255, 190, 84)), (8, (255, 226, 150))]:
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
for a in range(0, 360, 30):
    x2 = cx + 36 * math.cos(math.radians(a))
    y2 = cy + 36 * math.sin(math.radians(a))
    d.line([cx, cy, x2, y2], fill=(255, 148, 48), width=3)
d.text((HX + 20, HY + 66), "RUSSIA'S STRIKES KILL 25", font=font(F_BLACK, 40), fill=WHITE)
d.text((HX + 20, HY + 110), "ACROSS UKRAINE", font=font(F_BLACK, 40), fill=WHITE)
d.text((HX + 20, HY + 158),
       "German embassy damaged in Kyiv; 90+ hurt. NATO allies meet in Brussels.",
       font=font(F_REG, 18), fill=(205, 216, 228))
d.rectangle([HX + 20, HY + 186, HX + 140, HY + 188], fill=RED)

# ---------------------------------------------------------------- hero: Buffett (drawn scene: silhouette portrait)
BX, BY, BW, BH = 652, 126, 356, 196
d.rectangle([BX, BY, BX + BW, BY + BH], fill=CREAM)
d.rectangle([BX, BY, BX + BW, BY + 8], fill=RED)
# simple portrait silhouette: head, shoulders, tie
px, py = BX + BW - 78, BY + 62
d.ellipse([px - 34, py - 34, px + 34, py + 34], fill=(58, 52, 44))
d.pieslice([px - 58, py + 22, px + 58, py + 110], 180, 360, fill=(58, 52, 44))
d.polygon([(px - 10, py + 30), (px + 10, py + 30), (px, py + 72)], fill=RED)
d.text((BX + 18, BY + 18), "OBITUARY", font=font(F_BOLD, 16), fill=RED)
d.text((BX + 14, BY + 36), "96", font=font(F_BLACK, 100), fill=INK)
d.text((BX + 18, BY + 140), "WARREN BUFFETT", font=font(F_BLACK, 28), fill=INK)
d.text((BX + 18, BY + 170), "DIES AT 96", font=font(F_BLACK, 22), fill=INK)

# ---------------------------------------------------------------- world map strip (dots rasterised from land boxes)
MX, MY, MW, MH = 16, 330, 992, 118
d.rectangle([MX, MY, MX + MW, MY + MH], fill=MAP_BG)
d.text((MX + 16, MY + 7), "WHERE IT HAPPENED", font=font(F_BOLD, 15), fill=(31, 78, 121))

# land as (lon_min, lon_max, lat_min, lat_max) boxes; rasterised to dots.
LAND = [
    (-168, -140, 58, 71), (-140, -60, 49, 70), (-58, -20, 60, 76),
    (-125, -66, 25, 49), (-118, -86, 14, 32), (-92, -77, 7, 15),
    (-79, -34, -5, 11), (-73, -35, -20, -5), (-72, -53, -55, -20),
    (-10, 40, 36, 70), (-5, 3, 50, 59),
    (-18, 35, 15, 35), (-18, 51, -5, 15), (12, 40, -35, -5), (35, 51, -12, 12),
    (43, 50, -25, -12),
    (26, 60, 12, 42), (43, 63, 24, 39), (68, 89, 8, 35), (89, 105, 20, 29),
    (97, 141, 50, 77), (60, 135, 42, 60), (75, 135, 20, 53), (127, 142, 31, 45),
    (95, 141, -11, 7), (129, 146, -9, -1),
    (113, 154, -39, -11), (166, 178, -47, -34),
]
CELL = 7
cols = int((MW - 24) / CELL)
rows = int((MH - 34) / CELL)
ox, oy = MX + 12, MY + 30


def land_at(lon, lat):
    return any(a <= lon <= b and c <= lat <= e for a, b, c, e in LAND)


for ri in range(rows):
    lat = 78 - (ri + 0.5) * (135 / rows)
    for ci in range(cols):
        lon = -180 + (ci + 0.5) * (360 / cols)
        if land_at(lon, lat):
            x = ox + ci * CELL
            y = oy + ri * CELL
            d.ellipse([x, y, x + CELL * 0.62, y + CELL * 0.62], fill=MAP_DOT)


def pin(lon, lat):
    x = ox + (lon + 180) / 360 * cols * CELL
    y = oy + (78 - lat) / 135 * rows * CELL
    d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=RED, outline=WHITE, width=2)


for lon, lat in [(30, 50), (-96, 41), (-77, 39), (116, 40), (47, 25), (15, -4),
                 (-16, 18), (-118, 34), (77, 29), (147, -9), (4, 51), (37, -1)]:
    pin(lon, lat)

# ---------------------------------------------------------------- one-day timeline, westward
TX0, TY0, TW0 = 16, 456, 992
d.text((TX0, TY0), "ONE DAY, AROUND THE WORLD", font=font(F_BOLD, 15), fill=(31, 78, 121))
d.text((TX0 + 640, TY0), "FROM BEIJING'S MORNING TO LOS ANGELES' NIGHT",
       font=font(F_BOLD, 13), fill=GREY)
line_y = TY0 + 34
d.line([TX0 + 8, line_y, TX0 + TW0 - 8, line_y], fill=(31, 78, 121), width=3)
NODES = [
    ("BEIJING", "XI–KIM SUMMIT"), ("DELHI", "INDIA BILL"), ("RIYADH", "MISSILE DEBRIS"),
    ("KYIV", "STRIKES KILL 25"), ("BRUSSELS", "NATO WARNING"),
    ("WASHINGTON", "EPSTEIN BILL"), ("LOS ANGELES", "RECORD STORM"),
]
step = (TW0 - 32) / (len(NODES) - 1)
for i, (city, tag) in enumerate(NODES):
    nx = TX0 + 16 + i * step
    d.ellipse([nx - 7, line_y - 7, nx + 7, line_y + 7], fill=RED, outline=WHITE, width=2)
    cf = fit(d, city, F_BOLD, 13.5, 128)
    tw = d.textlength(city, font=cf)
    cx = min(max(nx - tw / 2, TX0), TX0 + TW0 - tw)
    d.text((cx, line_y + 11), city, font=cf, fill=INK)
    tf = fit(d, tag, F_REG, 12, 128)
    tw = d.textlength(tag, font=tf)
    tx = min(max(nx - tw / 2, TX0), TX0 + TW0 - tw)
    d.text((tx, line_y + 27), tag, font=tf, fill=GREY)

# ---------------------------------------------------------------- story tiles: 24 tiles, 4 x 6
CAT = {
    "JUSTICE": (70, 84, 102), "POLITICS": (31, 78, 121), "TECH": (14, 124, 123),
    "HEALTH": (46, 125, 50), "CONFLICT": (179, 32, 44), "MIGRATION": (199, 91, 18),
    "DISASTER": (199, 91, 18), "CLIMATE": (47, 127, 196), "SCIENCE": (106, 74, 158),
    "SPORT": (161, 44, 107), "ENERGY": (120, 72, 20), "ECONOMY": (31, 78, 121),
}
TILES = [
    ("US · JUSTICE", "JUSTICE", "SENATE VOTES TO RELEASE EPSTEIN FILES"),
    ("EAST ASIA · POLITICS", "POLITICS", "XI BACKS KIM IN BEIJING SUMMIT"),
    ("US · TECH", "TECH", "NVIDIA CHIEF FACES CONGRESS"),
    ("AFRICA · HEALTH", "HEALTH", "EBOLA VACCINE TRIAL BEGINS IN CONGO"),
    ("MIDEAST · CONFLICT", "CONFLICT", "MISSILE DEBRIS INJURES 4 IN RIYADH"),
    ("AFRICA · MIGRATION", "MIGRATION", "100+ FEARED DEAD OFF MAURITANIA"),
    ("US · DISASTER", "DISASTER", "RECORD STORM FLOODS CALIFORNIA"),
    ("EUROPE · POLITICS", "POLITICS", "RUBIO: UKRAINE WAR COULD SPREAD"),
    ("US · JUSTICE", "JUSTICE", "SUPREME COURT WEIGHS AR-15 BANS"),
    ("EAST ASIA · TENSIONS", "CONFLICT", "CHINA FLIES PATROLS NEAR JAPAN"),
    ("SOUTH ASIA · POLITICS", "POLITICS", "INDIA PASSES SEAT-EXPANSION BILL"),
    ("OCEANIA · POLITICS", "POLITICS", "PNG REJECTS BOUGAINVILLE VOTE"),
    ("EUROPE · NOBEL", "POLITICS", "NORWAY OUSTS NOBEL PRIZE CHAIR"),
    ("MIDEAST · POLITICS", "POLITICS", "US CLEARS SYRIA FOR MILITARY AID"),
    ("SOUTH ASIA · DISASTER", "DISASTER", "NEPAL FLOOD TOLL RISES TO 5,366"),
    ("LATAM · JUSTICE", "JUSTICE", "BOLIVIA COUP GENERAL JAILED 15 YEARS"),
    ("AFRICA · POLITICS", "POLITICS", "UAE QUITS SUDAN PEACE GROUP"),
    ("EAST ASIA · SPACE", "SCIENCE", "PENTAGON: CHINA TESTED SPACE WEAPON"),
    ("MIDEAST · DISASTER", "DISASTER", "GAZA STORM FLOODS 20,000 TENTS"),
    ("SPACE · SCIENCE", "SCIENCE", "GAIA MAPS BILLIONS OF STARS"),
    ("UK · SPORT", "SPORT", "HAALAND'S 100TH HOME GOAL"),
    ("AFRICA · SPORT", "SPORT", "HAKIMI TOPS AFRICA'S AWARDS"),
    ("US · JUSTICE", "JUSTICE", "FORT HOOD EXECUTION CLEARED"),
    ("AFRICA · ENERGY", "ENERGY", "KENYA STARTS PUMPING OIL"),
]
GX, GY, TW, TH, GAPX, GAPY = 16, 532, 239, 62, 12, 6
for i, (chip, cat, head) in enumerate(TILES):
    x = GX + (i % 4) * (TW + GAPX)
    y = GY + (i // 4) * (TH + GAPY)
    d.rectangle([x, y, x + TW, y + TH], fill=WHITE)
    d.rectangle([x, y, x + TW, y + 6], fill=CAT[cat])
    d.text((x + 9, y + 11), chip, font=font(F_BOLD, 11.5), fill=CAT[cat])
    text_block(d, (x + 9, y + 28), head, font(F_DBOLD, 15.5), INK, TW - 16, 18)

# ---------------------------------------------------------------- in brief (10 more stories)
IY = 942
d.rectangle([16, IY, 92, IY + 24], fill=RED)
d.text((24, IY + 3), "IN BRIEF", font=font(F_BOLD, 14), fill=WHITE)
briefs = ("Papua unrest kills 17  ·  Ressa testifies at Duterte's ICC trial  ·  "
          "Pope condemns West Bank church attacks  ·  Bennett rejects Eisenkot government  ·  "
          "El Salvador mass trial: 500+ suspects  ·  Haiti troops retake Carrefour  ·  "
          "Sánchez accused of obstructing probes  ·  November was record warm  ·  "
          "MLB owners lock out players  ·  UNESCO lists Chinese cuisine")
bs = 14.5
while bs > 11.5 and len(wrap(d, briefs, font(F_REG, bs), 900)) > 2:
    bs -= 0.5
text_block(d, (102, IY - 1), briefs, font(F_REG, bs), INK, 900, 19)

# ---------------------------------------------------------------- markets ticker
KY = 976
d.rectangle([0, KY, W, H], fill=INK)
d.text((28, KY + 15), "MARKETS", font=font(F_BLACK, 20), fill=(240, 120, 130))
d.text((168, KY + 17),
       "S&P 500 7,401  ·  FTSE 100 10,924  ·  BRENT $92.46  ·  US 10-YEAR 5.08%  ·  BITCOIN $56,168",
       font=font(F_BOLD, 18), fill=WHITE)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out)
print("saved", out)
