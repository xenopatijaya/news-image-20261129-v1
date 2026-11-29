#!/usr/bin/env python3
"""Draw THE WORLD front page for Sunday 29 November 2026.

Build-time only: renders entry.png (1024x1024) from the verified story
list below. Deterministic: no clock, no randomness, no network.
Run: python3 draw.py
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"

PAPER = (245, 239, 227)
PANEL = (255, 253, 247)
INK = (26, 36, 51)
NAVY = (30, 58, 95)
NAVY_DARK = (18, 38, 66)
RED = (166, 30, 34)
GREY = (107, 107, 102)
RULE = (201, 194, 178)
TINT = (238, 241, 244)
SEA = (220, 232, 236)
LAND = (216, 196, 154)
GREEN = (74, 124, 60)
YELLOW = (200, 230, 74)

_font_cache = {}


def font(size, bold=False, serif=False):
    key = (size, bold, serif)
    if key not in _font_cache:
        if serif:
            name = "DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"
        else:
            name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        _font_cache[key] = ImageFont.truetype(FONT_DIR + name, size)
    return _font_cache[key]


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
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


def fit_lines(draw, text, size, max_w, max_lines, bold=False, serif=False):
    """Wrap text; if it overflows max_lines, shrink font until it fits."""
    while size > 9:
        f = font(size, bold=bold, serif=serif)
        lines = wrap(draw, text, f, max_w)
        if len(lines) <= max_lines:
            return lines, f
        size -= 1
    f = font(9, bold=bold, serif=serif)
    return wrap(draw, text, f, max_w), f


def soft_panel(img, box, fill, radius=6, shadow=10):
    """Rounded panel with a soft drop shadow, drawn onto img (RGBA)."""
    x0, y0, x1, y1 = box
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], radius=radius,
                         fill=(0, 0, 0, 70))
    layer = layer.filter(ImageFilter.GaussianBlur(4))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, radius=radius, fill=fill + (255,),
                        outline=RULE + (255,), width=1)
    return d


def rule(d, x0, y, x1, color, width=1):
    d.line([(x0, y), (x1, y)], fill=color, width=width)


# ---------------------------------------------------------------- pictograms
def pic_ballot(d, x, y, w, h):
    """Ballot box with a ballot paper and a red seal."""
    bx, by = x + int(w * 0.08), y + int(h * 0.28)
    bw, bh = int(w * 0.52), int(h * 0.60)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=4, fill=NAVY)
    d.rectangle([bx + 6, by - 8, bx + bw - 6, by + 2], fill=NAVY_DARK)
    d.line([(bx + bw // 3, by - 3), (bx + 2 * bw // 3, by - 3)],
           fill=PAPER, width=3)
    px, py = bx + bw // 4, by - int(h * 0.26)
    d.rectangle([px, py, px + int(w * 0.30), by + 2], fill=(255, 255, 255),
                outline=GREY)
    d.line([(px + 6, py + 12), (px + 12, py + 18), (px + 24, py + 4)],
           fill=RED, width=3)
    cx, cy = x + int(w * 0.82), y + int(h * 0.62)
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=RED)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=(255, 255, 255), width=2)


def pic_tennis(d, x, y, w, h):
    """Tennis ball with seams, plus a round-headed racket."""
    cx, cy, r = x + int(w * 0.30), y + h // 2, int(h * 0.34)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YELLOW,
              outline=(140, 160, 40), width=2)
    d.arc([cx - r, cy - r, cx + r, cy + r], start=300, end=60,
          fill=(255, 255, 255), width=4)
    d.arc([cx - r, cy - r, cx + r, cy + r], start=120, end=240,
          fill=(255, 255, 255), width=4)
    # round racket head with a grid of strings, handle below
    s = int(h * 0.75)
    rx, ry = x + int(w * 0.66), y + (h - s) // 2
    d.ellipse([rx, ry, rx + s, ry + s], outline=INK, width=3)
    d.line([(rx + s // 3, ry + 3), (rx + s // 3, ry + s - 3)], fill=INK,
           width=1)
    d.line([(rx + 2 * s // 3, ry + 3), (rx + 2 * s // 3, ry + s - 3)],
           fill=INK, width=1)
    d.line([(rx + 3, ry + s // 3), (rx + s - 3, ry + s // 3)], fill=INK,
           width=1)
    d.line([(rx + 3, ry + 2 * s // 3), (rx + s - 3, ry + 2 * s // 3)],
           fill=INK, width=1)
    d.line([(rx + s // 2, ry + s), (rx + s // 2, y + h - 2)], fill=INK,
           width=4)


def pic_cricket(d, x, y, w, h):
    """Stumps, red ball, and a bat."""
    sx = x + int(w * 0.12)
    for i in range(3):
        d.rectangle([sx + i * 9, y + int(h * 0.30), sx + i * 9 + 5,
                     y + int(h * 0.82)], fill=(210, 180, 120))
    d.rectangle([sx, y + int(h * 0.26), sx + 23, y + int(h * 0.30)],
                fill=(210, 180, 120))
    bx, by = x + int(w * 0.44), y + int(h * 0.14)
    d.rounded_rectangle([bx, by, bx + int(w * 0.16), by + int(h * 0.62)],
                        radius=4, fill=(222, 196, 140), outline=(150, 120, 70))
    d.rectangle([bx + 4, by - int(h * 0.10), bx + int(w * 0.16) - 4, by],
                fill=(180, 140, 80))
    cx, cy, r = x + int(w * 0.78), y + int(h * 0.62), int(h * 0.20)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    d.arc([cx - r, cy - r, cx + r, cy + r], start=200, end=340,
          fill=(255, 255, 255), width=2)


def pic_strait(d, x, y, w, h):
    """Two shores with a strait between them and a crossing arrow."""
    d.polygon([(x + 4, y + 8), (x + int(w * 0.34), y + 4),
               (x + int(w * 0.40), y + h - 6), (x + 4, y + h - 8)],
              fill=NAVY)
    d.polygon([(x + int(w * 0.62), y + 12), (x + w - 4, y + 6),
               (x + w - 4, y + h - 10), (x + int(w * 0.58), y + h - 4)],
              fill=RED)
    d.line([(x + int(w * 0.36), y + h // 2), (x + int(w * 0.60), y + h // 2)],
           fill=INK, width=3)
    ax, ay = x + int(w * 0.60), y + h // 2
    d.polygon([(ax, ay - 6), (ax, ay + 6), (ax + 10, ay)], fill=INK)
    d.ellipse([x + int(w * 0.44), y + int(h * 0.14) - 7,
               x + int(w * 0.44) + 14, y + int(h * 0.14) + 7], fill=(255, 255, 255),
              outline=RED, width=2)
    d.text((x + int(w * 0.44) + 4, y + int(h * 0.14) - 6), "!",
           font=font(11, bold=True), fill=RED)


def pic_chess(d, x, y, w, h):
    """A 4x4 board with a rook and a pawn."""
    s = min(w, h) // 5
    ox, oy = x + (w - 4 * s) // 2, y + (h - 4 * s) // 2
    for r in range(4):
        for c in range(4):
            col = NAVY if (r + c) % 2 == 0 else (240, 234, 220)
            d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s,
                         oy + (r + 1) * s], fill=col)
    rx, ry = ox + s // 2, oy + s // 2
    d.rectangle([rx - 6, ry - 2, rx + 6, ry + 10], fill=(255, 255, 255),
                outline=INK)
    d.rectangle([rx - 8, ry - 8, rx + 8, ry - 2], fill=(255, 255, 255),
                outline=INK)
    px, py = ox + 3 * s + s // 2, oy + 3 * s + s // 2
    d.ellipse([px - 5, py - 8, px + 5, py + 2], fill=INK)
    d.polygon([(px - 7, py + 10), (px + 7, py + 10), (px + 3, py + 2),
               (px - 3, py + 2)], fill=INK)


def pic_olive(d, x, y, w, h):
    """An olive branch: stem, leaves, two olives."""
    d.line([(x + 6, y + h - 8), (x + w - 8, y + 8)], fill=GREEN, width=3)
    for i in range(4):
        t = (i + 1) / 5.0
        lx = x + 6 + int((w - 14) * t)
        ly = y + h - 8 - int((h - 16) * t)
        d.polygon([(lx, ly), (lx - 12, ly - 12), (lx + 2, ly - 18)],
                  fill=GREEN)
        d.polygon([(lx, ly), (lx + 12, ly + 2), (lx + 16, ly + 12)],
                  fill=(90, 140, 70))
    d.ellipse([x + int(w * 0.62) - 6, y + int(h * 0.30) - 6,
               x + int(w * 0.62) + 6, y + int(h * 0.30) + 6], fill=(40, 70, 40))
    d.ellipse([x + int(w * 0.78) - 6, y + int(h * 0.52) - 6,
               x + int(w * 0.78) + 6, y + int(h * 0.52) + 6], fill=(40, 70, 40))


PICTOGRAMS = {
    "ballot": pic_ballot,
    "tennis": pic_tennis,
    "cricket": pic_cricket,
    "strait": pic_strait,
    "chess": pic_chess,
    "olive": pic_olive,
}


# ------------------------------------------------------------------- stories
HERO = {
    "kicker": "SPAIN DECIDES",
    "headline": "Spain votes in a snap election that could end eight years of Sanchez",
    "deck": "38.6 million voters choose all 350 Congress seats; 176 for a majority. "
            "Polls put Feijoo's PP just ahead of the Socialists, with Vox - near 17% - "
            "poised to enter government for the first time.",
    "facts": "Polls 09:00-20:00 CET  |  First results ~21:00 CET  |  Turnout seen near 75%",
    "pic": "ballot",
}

LEADS3 = [
    {"kicker": "DAVIS CUP FINAL - BOLOGNA", "pic": "tennis",
     "headline": "Alcaraz leads Spain into a final rematch with Italy",
     "deck": "Spain beat Britain 2-0 on Saturday. The final is today, 15:00; "
             "Ferrer's last tie in charge."},
    {"kicker": "CHRISTCHURCH - DAY 3", "pic": "cricket",
     "headline": "Jurel's 88 saves India; New Zealand lead by 110",
     "deck": "India 246 all out after Jamieson's 4 for 69. New Zealand 29 for 1; "
             "Akash Deep out, concussed."},
    {"kicker": "BEIJING RESPONDS", "pic": "strait",
     "headline": "China: 'reunification cannot be stopped' after vote",
     "deck": "Beijing speaks after the vote: DPP doubled its counties, lost Taipei; "
             "nuclear vote passed."},
]

LEADS2 = [
    {"kicker": "GENEVA - GAME 5", "pic": "chess",
     "headline": "Gukesh and Sindarov, dead level at 2-2, play Game 5 today",
     "deck": "Four straight draws; Game 4 ended in 34 moves. Sindarov has White "
             "at 15:00 CET."},
    {"kicker": "UNITY TALKS", "pic": "olive",
     "headline": "Netanyahu offers Eisenkot the premiership first in a rotation",
     "deck": "Eisenkot invites Netanyahu to talks today; a vote is planned for "
             "6 December."},
]

NUMBERS = [
    ("38.6m", "Spaniards eligible to vote"),
    ("110", "New Zealand's first-innings lead"),
    ("13", "killed in the Jharkhand crash"),
    ("47%", "of measles cases in SE Asia"),
    ("15", "Alcaraz's winning streak"),
]

# (number, region, headline, detail)
BRIEFS = [
    (7, "ASIA", "WHO: measles gaps in SE Asia",
     "Region holds 47% of global cases, WHO says."),
    (8, "MIDDLE EAST", "Iran 'used Starlink' to hit US forces",
     "Report says Tehran ran attacks over Musk's network."),
    (9, "MIDDLE EAST", "Iran warns Iraq on Trump",
     "Tehran: don't become Trump's 'instrument' at border."),
    (10, "N. AMERICA", "UN's Albanese lands in Mexico",
     "Arrives after Costa Rica denied her entry."),
    (11, "EUROPE", "Turkey warns over BrahMos sale",
     "Ankara raises Cyprus missile deal at the UN council."),
    (12, "N. AMERICA", "Iowa blast: water is safe",
     "EPA finds no lead after ammunition-plant blast."),
    (13, "ASIA", "13 pilgrims die in Jharkhand crash",
     "Scorpio hits a truck at 2am on way to Rajrappa."),
    (14, "ASIA", "Police clear Meta protest",
     "Water cannon used outside Meta's India offices."),
    (15, "ASIA", "Sonia Gandhi 'on 1980 voter roll'",
     "Police tell court she was listed before citizenship."),
    (16, "ASIA", "AAP: delimitation 'keeps BJP 25 years'",
     "Opposition attacks the seat-redrawing bill."),
    (17, "S. AMERICA", "SEBIT rocket targets today",
     "Korea's Innospace retries from Brazil's Alcantara."),
    (18, "MIDDLE EAST", "Settlers torch West Bank cars",
     "Four villages hit before dawn; no injuries reported."),
    (19, "MIDDLE EAST", "Russell on pole in Qatar",
     "Champion Antonelli alongside for today's Grand Prix."),
    (20, "AFRICA", "Rwanda 8th for 2026 growth",
     "Ranked among the world's fastest-growing economies."),
    (21, "ASIA", "Akasa extends Saudi suspensions",
     "Jeddah out to 10 Jan, Riyadh to 31 Jan 2027."),
    (22, "ASIA", "Haryana 'honeytrap' probe",
     "India to ask Thai police about a gang-war trap."),
    (23, "ASIA", "Top exam passer 'cheated by AI'",
     "Korea's top tax-accountant candidate confesses."),
    (24, "ASIA", "H5N9 found at Naju duck farm",
     "Avian flu confirmed in South Korea."),
    (25, "TECH", "GTA 6: physical sales mapped",
     "UK, Spain and France lead launch-week discs."),
    (26, "SCIENCE", "Earth's core carbon 'from space'",
     "Outer solar system may have supplied it, study says."),
    (27, "SCIENCE", "Dinosaurs 'ate differently'",
     "New work rethinks how predators fed."),
    (28, "AFRICA", "ANC mayoral picks in a mess",
     "Councils voted before the process finished."),
]

DATE_CHECK = [
    "LA quake M5.0 - Sat 28 Nov",
    "Drone-war 1,246 claim - Sat 28 Nov",
    "Nvidia chip halt - 26-27 Nov",
    "Kremenchuk school strike - Fri 27 Nov",
    "Pant's WTC sixes record - Sat 28 Nov",
    "WWE Survivor Series - Sat 28 Nov",
    "Real Madrid 1-2 Alaves - Sat 28 Nov",
    "Bronson Reed dies, 38 - Fri 27 Nov",
    "Hormuz tanker mine claims - 27-28 Nov",
    "Taiwan vote, Victoria, Kunar, Game 4 - Sat 28 Nov",
]

TIMELINE = [
    ("02:00 IST", "Jharkhand crash kills 13"),
    ("09:00 CET", "Spain polls open"),
    ("14:30 BRT", "SEBIT launch target"),
    ("15:00 CET", "Davis Cup final + Chess Game 5"),
    ("20:00 CET", "Spain polls close"),
    ("21:00 CET", "First Spain results"),
]

# map pins: (number, label, map-x, map-y) in a 360x78 map space
MAP_PINS = [
    (1, "Madrid", 150, 24),
    (2, "Bologna", 188, 19),
    (3, "Geneva", 170, 12),
    (4, "Christchurch", 328, 70),
    (5, "Taipei", 298, 32),
    (6, "Jerusalem", 192, 36),
    (7, "Kigali", 204, 56),
]

CONTINENTS = [
    [(30, 10), (75, 5), (108, 10), (100, 22), (84, 27), (70, 38), (50, 34), (32, 22)],
    [(80, 42), (104, 40), (116, 51), (102, 70), (88, 67), (78, 53)],
    [(150, 20), (172, 10), (196, 8), (208, 16), (196, 26), (176, 25), (162, 22), (150, 26)],
    [(172, 37), (204, 34), (220, 43), (208, 64), (190, 70), (176, 53)],
    [(212, 10), (296, 5), (356, 13), (364, 29), (326, 40), (288, 35), (256, 42), (226, 30), (212, 19)],
    [(316, 62), (340, 59), (346, 67), (324, 70)],
]


def draw_map(d, ox, oy):
    for poly in CONTINENTS:
        pts = [(ox + x, oy + y) for x, y in poly]
        d.polygon(pts, fill=LAND, outline=(180, 160, 120))
    d.ellipse([ox + 352, oy + 68, ox + 358, oy + 74], fill=LAND,
              outline=(180, 160, 120))
    for num, _label, px, py in MAP_PINS:
        cx, cy = ox + px, oy + py
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        t = str(num)
        tw = d.textlength(t, font=font(8, bold=True))
        d.text((cx - tw / 2, cy - 5), t, font=font(8, bold=True),
               fill=(255, 255, 255))


def lead_block(d, box, story, art_h=52, head_size=16, deck_size=11):
    """One lead card: pictogram strip on top, kicker, headline, deck."""
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y0 + art_h], fill=TINT)
    PICTOGRAMS[story["pic"]](d, x0 + 8, y0 + 4, x1 - x0 - 16, art_h - 8)
    tx = x0 + 12
    tw = x1 - x0 - 24
    ky = y0 + art_h + 8
    d.text((tx, ky), story["kicker"], font=font(11, bold=True), fill=RED)
    hy = ky + 16
    lines, hf = fit_lines(d, story["headline"], head_size, tw, 2,
                          bold=True, serif=True)
    for ln in lines:
        d.text((tx, hy), ln, font=hf, fill=INK)
        hy += hf.size + 5
    dy = hy + 2
    dlines = wrap(d, story["deck"], font(deck_size), tw)
    for ln in dlines[:2]:
        d.text((tx, dy), ln, font=font(deck_size), fill=(60, 60, 58))
        dy += deck_size + 3


def main():
    img = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(img)

    # ---------------------------------------------------------------- masthead
    d.text((24, 30), "EST. 13 NOV 2026", font=font(11), fill=GREY)
    tag = "PRICE: ONE DAY"
    d.text((1000 - d.textlength(tag, font=font(11)), 30), tag,
           font=font(11), fill=GREY)
    title = "THE WORLD"
    tw = d.textlength(title, font=font(58, bold=True, serif=True))
    d.text(((W - tw) / 2, 14), title, font=font(58, bold=True, serif=True),
           fill=NAVY_DARK)
    date_line = "SUNDAY 29 NOVEMBER 2026  -  28 STORIES FROM 7 REGIONS"
    dw = d.textlength(date_line, font=font(14, bold=True))
    d.text(((W - dw) / 2, 86), date_line, font=font(14, bold=True), fill=INK)
    rule(d, 24, 108, 1000, NAVY, 3)
    rule(d, 24, 113, 1000, RED, 1)

    # -------------------------------------------------------------------- hero
    soft_panel(img, (24, 122, 1000, 292), PANEL)
    d = ImageDraw.Draw(img)
    d.text((44, 134), HERO["kicker"], font=font(13, bold=True), fill=RED)
    lines = wrap(d, HERO["headline"], font(26, bold=True, serif=True), 596)
    hy = 152
    for ln in lines:
        d.text((44, hy), ln, font=font(26, bold=True, serif=True), fill=INK)
        hy += 32
    dy = 222
    for ln in wrap(d, HERO["deck"], font(13), 596):
        d.text((44, dy), ln, font=font(13), fill=(60, 60, 58))
        dy += 16
    d.text((44, 276), HERO["facts"], font=font(12, bold=True), fill=NAVY)
    d.rectangle([656, 134, 658, 280], fill=RULE)
    pic_ballot(d, 676, 140, 300, 140)

    # ------------------------------------------------------- row of three leads
    cols3 = [(24, 336), (348, 660), (672, 1000)]
    for (x0, x1), story in zip(cols3, LEADS3):
        soft_panel(img, (x0, 302, x1, 452), PANEL)
        d = ImageDraw.Draw(img)
        lead_block(d, (x0, 302, x1, 452), story, art_h=48, head_size=16,
                   deck_size=11)

    # ------------------------------------------- row of two leads + numbers
    soft_panel(img, (24, 462, 336, 596), PANEL)
    soft_panel(img, (348, 462, 660, 596), PANEL)
    d = ImageDraw.Draw(img)
    lead_block(d, (24, 462, 336, 596), LEADS2[0], art_h=38, head_size=16,
               deck_size=11)
    lead_block(d, (348, 462, 660, 596), LEADS2[1], art_h=38, head_size=16,
               deck_size=11)
    d.rounded_rectangle([672, 462, 1000, 596], radius=6, fill=NAVY)
    d.text((692, 474), "BY THE NUMBERS", font=font(12, bold=True),
           fill=(255, 255, 255))
    ny = 494
    for value, label in NUMBERS:
        d.text((692, ny), value, font=font(20, bold=True, serif=True),
               fill=(255, 255, 255))
        d.text((770, ny + 5), label, font=font(10, bold=False), fill=(210, 220, 235))
        ny += 19

    # ------------------------------------------------------------------ briefs
    d.text((24, 606), "THE DAY IN BRIEF", font=font(12, bold=True), fill=INK)
    right = "22 STORIES  -  7 REGIONS"
    d.text((1000 - d.textlength(right, font=font(11)), 607), right,
           font=font(11), fill=GREY)
    rule(d, 24, 626, 1000, INK, 1)
    cols = [(24, 340), (352, 668), (680, 1000)]
    groups = [BRIEFS[0:8], BRIEFS[8:15], BRIEFS[15:22]]
    for (x0, x1), group in zip(cols, groups):
        by = 636
        for num, region, head, detail in group:
            line1 = "%d - %s - %s" % (num, region, head)
            f1 = font(11, bold=True)
            if d.textlength(line1, font=f1) > x1 - x0:
                f1 = font(10, bold=True)
            d.text((x0, by), line1, font=f1, fill=INK)
            d.text((x0, by + 14), detail, font=font(10), fill=(60, 60, 58))
            by += 28
        if x1 < 1000:
            d.line([(x1 + 6, 636), (x1 + 6, 860)], fill=RULE, width=1)

    # -------------------------------------------------------------- bottom band
    rule(d, 24, 868, 1000, INK, 1)
    # map
    d.text((24, 876), "WHERE IT HAPPENED", font=font(11, bold=True), fill=INK)
    d.rectangle([24, 894, 400, 972], fill=SEA, outline=RULE)
    draw_map(d, 32, 894)
    d.text((24, 978), "1 Madrid  -  2 Bologna  -  3 Geneva  -  4 Christchurch",
           font=font(9), fill=GREY)
    d.text((24, 992), "5 Taipei  -  6 Jerusalem  -  7 Kigali",
           font=font(9), fill=GREY)
    # date check
    d.text((412, 876), "DATE CHECK - NOT 29 NOVEMBER", font=font(11, bold=True),
           fill=RED)
    dy = 894
    for item in DATE_CHECK:
        d.text((412, dy), "- " + item, font=font(10), fill=(60, 60, 58))
        dy += 11
    # timeline
    d.text((712, 876), "THE DAY IN TIME", font=font(11, bold=True), fill=INK)
    ty = 894
    for when, what in TIMELINE:
        d.text((712, ty), when, font=font(11, bold=True), fill=NAVY)
        d.text((806, ty), what, font=font(11), fill=(60, 60, 58))
        ty += 16

    foot = "THE WORLD  -  Sunday 29 November 2026  -  28 stories  -  7 regions  -  Compiled from wire reports  -  make.fun news-image-20261129"
    fw = d.textlength(foot, font=font(10))
    d.text(((W - fw) / 2, 1012), foot, font=font(10), fill=GREY)

    out = img.convert("RGB")
    out.save("entry.png", format="PNG")
    data = open("entry.png", "rb").read()
    print("entry.png %d bytes md5 %s" % (len(data), hashlib.md5(data).hexdigest()))


if __name__ == "__main__":
    main()
