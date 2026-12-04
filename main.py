#!/usr/bin/env python3
"""THE WORLD IN ONE IMAGE - self-contained 4 December 2026 front page."""
import os
import zlib
import struct

W = H = 1024
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

NAVY = (22, 34, 58)
INK = (28, 30, 36)
RED = (190, 40, 40)
WHITE = (255, 255, 255)
PAPER = (247, 243, 233)
GREY = (110, 110, 110)

CANVAS = bytearray(W * H * 3)


def fill_paper(color=PAPER):
    row = bytes(color) * W
    for y in range(H):
        CANVAS[y * W * 3:(y + 1) * W * 3] = row


def rect(x, y, w, h, color):
    if w <= 0 or h <= 0:
        return
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        CANVAS[i:i + len(row)] = row


def circle(cx, cy, r, color):
    r2 = r * r
    for yy in range(cy - r, cy + r + 1):
        if yy < 0 or yy >= H:
            continue
        dx = int((r2 - (yy - cy) ** 2) ** 0.5)
        rect(cx - dx, yy, 2 * dx + 1, 1, color)


def poly(points, color):
    ys = [p[1] for p in points]
    for yy in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(int(xs[i]), yy, int(xs[i + 1]) - int(xs[i]) + 1, 1, color)


FONT_SRC = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001",
    "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111",
    "3": "11111 00010 00100 00010 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    ".": "00000 00000 00000 00000 00000 01100 01100",
    ",": "00000 00000 00000 00000 01100 00100 01000",
    ":": "00000 01100 01100 00000 01100 01100 00000",
    ";": "00000 01100 01100 00000 01100 00100 01000",
    "!": "00100 00100 00100 00100 00100 00000 00100",
    "?": "01110 10001 00001 00010 00100 00000 00100",
    "'": "00100 00100 01000 00000 00000 00000 00000",
    "-": "00000 00000 00000 11111 00000 00000 00000",
    "/": "00001 00001 00010 00100 01000 10000 10000",
    "(": "00010 00100 01000 01000 01000 00100 00010",
    ")": "01000 00100 00010 00010 00010 00100 01000",
    "%": "11001 11010 00010 00100 01000 01011 10011",
    "&": "01100 10010 10100 01000 10101 10010 01101",
    "+": "00000 00100 00100 11111 00100 00100 00000",
    "=": "00000 00000 11111 00000 11111 00000 00000",
    "$": "00100 01111 10100 01110 00101 11110 00100",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}
assert all(len(v.split()) == 7 and all(len(r) == 5 for r in v.split())
           for v in FONT_SRC.values()), "bad glyph row"
FONT = {k: [int(row, 2) for row in v.split()] for k, v in FONT_SRC.items()}


def text_width(s, scale=1):
    return len(s) * 6 * scale - scale if s else 0


def draw_text(x, y, s, scale=1, color=INK):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT["?"])
        for ry, bits in enumerate(glyph):
            for rx in range(5):
                if bits & (1 << (4 - rx)):
                    rect(cx + rx * scale, y + ry * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def wrap(text, max_w, scale=1):
    lines = []
    cur = ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def shrink_wrap(text, max_w, max_lines, scale=1):
    """Best wrap at the largest scale fitting max_lines lines inside max_w."""
    for sc in range(scale, 0, -1):
        lines = wrap(text, max_w, sc)
        if len(lines) <= max_lines and all(text_width(l, sc) <= max_w for l in lines):
            return lines, sc
    kept, used = [], 0
    for word in text.split():
        add = text_width(word, 1) + (6 if kept else 0)
        if used + add > max_w:
            break
        kept.append(word)
        used += add
    return [" ".join(kept) or text[:1]], 1


def scene_ukraine(x, y, w, h):
    rect(x, y, w, h, (70, 90, 120))
    for bx, bw, bh in [(0.02, 0.10, 0.55), (0.13, 0.08, 0.72), (0.22, 0.11, 0.48),
                       (0.34, 0.09, 0.64), (0.44, 0.12, 0.40), (0.72, 0.10, 0.60),
                       (0.84, 0.14, 0.50)]:
        tx = x + int(bx * w)
        ty = y + int(h - bh * h)
        rect(tx, ty, int(bw * w), int(bh * h), (50, 62, 86))
        for wy in range(ty + 4, y + h - 4, 9):
            for wx in range(3, int(bw * w) - 4, 8):
                rect(tx + wx, wy, 3, 4, (240, 210, 120))
    fx = x + int(0.60 * w)
    fy = y + int(0.34 * h)
    for r, c in [(18, (255, 150, 40)), (12, (255, 205, 60)), (6, (255, 245, 200))]:
        circle(fx, fy, r, c)
    p = (18, 40, 70)
    rect(fx, fy, 4, h - int(0.34 * h) - 2, p)
    rect(fx, fy, int(0.14 * w), 3, p)
    rect(fx + 2, fy + 4, int(0.12 * w), int(0.15 * h), (40, 90, 170))
    rect(fx + 2, fy + 4 + int(0.075 * h), int(0.12 * w), int(0.075 * h), (250, 200, 40))
    rect(x + 6, y + 18, 3, int(0.62 * h), (25, 25, 25))
    rect(x + 6, y + 18, 14, 2, (25, 25, 25))
    rect(x + 8, y + 20, 10, int(0.22 * h), (30, 30, 30))


def scene_russia(x, y, w, h):
    rect(x, y, w, h, (95, 105, 120))
    for bx in (0.10, 0.42, 0.68):
        cx = x + int(bx * w) + 22
        by = y + int(0.52 * h)
        rect(cx - 20, by, 40, y + h - by, (170, 172, 178))
        rect(cx - 15, by - 4, 30, 6, (150, 152, 160))
        for t in range(0, 34, 4):
            rect(cx - 14 + t, by + 6, 2, 3, (130, 130, 140))
    fx = x + int(0.42 * w) + 22
    for r, c in [(16, (230, 70, 40)), (10, (255, 140, 40)), (5, (255, 225, 120))]:
        circle(fx, y + int(0.58 * h), r, c)
    sx = x + int(0.79 * w)
    sy = y + int(0.38 * h)
    circle(sx, sy, 15, (180, 190, 205))
    circle(sx, sy, 15, (250, 240, 90))
    circle(sx, sy, 12, (250, 240, 90))
    for rr in (6, 11):
        rect(sx - rr, sy - rr, 2 * rr, 2 * rr, (95, 105, 120))
        rect(sx - rr + 2, sy - rr + 2, 2 * rr - 4, 2 * rr - 4, (250, 240, 90))
    rect(x, y + h - 12, w, 12, (60, 70, 60))


def scene_indonesia(x, y, w, h):
    rect(x, y, w, h, (52, 104, 156))
    poly([(x + 8, y + 30), (x + 52, y + 20), (x + 78, y + 38), (x + 68, y + 56),
          (x + 38, y + 50), (x + 12, y + 44)], (88, 142, 72))
    poly([(x + 90, y + 36), (x + 136, y + 28), (x + 162, y + 46), (x + 146, y + 58),
          (x + 104, y + 54)], (88, 142, 72))
    poly([(x + 166, y + 18), (x + 206, y + 24), (x + 218, y + 44), (x + 192, y + 52),
          (x + 168, y + 40)], (80, 134, 66))
    poly([(x + 54, y + 62), (x + 116, y + 58), (x + 148, y + 70), (x + 126, y + 76),
          (x + 64, y + 74)], (74, 128, 62))
    for i in range(9):
        px = x + 18 + i * 22
        py = y + h - 14 - (i % 2) * 5
        circle(px, py - 14, 5, (44, 36, 32))
        rect(px - 4, py - 10, 8, 12, (44, 36, 32))
    sx = x + w - 56
    for r, c in [(22, (96, 96, 104)), (16, (128, 128, 136)), (10, (164, 164, 172))]:
        circle(sx, y + 28, r, c)


def scene_lebanon(x, y, w, h):
    rect(x, y, w, h, (140, 160, 190))
    for bx, bw, bh, c in [(0.02, 0.12, 0.42, (74, 86, 110)), (0.16, 0.10, 0.30, (60, 76, 104)),
                          (0.30, 0.12, 0.52, (84, 98, 122)), (0.50, 0.10, 0.36, (62, 80, 108)),
                          (0.68, 0.11, 0.48, (78, 94, 118))]:
        rect(x + int(bx * w), y + h - int(bh * h), int(bw * w), int(bh * h), c)
    dx = x + int(0.88 * w)
    rect(dx - 9, y + h - 40, 18, 40, (228, 228, 222))
    circle(dx, y + h - 48, 19, (236, 236, 228))
    rect(dx - 1, y + h - 76, 2, 12, (200, 180, 80))
    circle(dx, y + h - 78, 3, (220, 190, 80))
    px = x + 10
    rect(px, y + 8, 3, int(0.66 * h), (60, 50, 30))
    for i, c in enumerate([(240, 190, 40), (240, 190, 40), (120, 170, 70)]):
        rect(px + 3, y + 10 + i * 6, 30, 5, c)
    for i in range(3):
        circle(px + 8 + i * 12, y + h - 22, 5, (40, 35, 30))
        rect(px + 4 + i * 12, y + h - 18, 8, 14, (40, 35, 30))


def scene_gaza(x, y, w, h):
    rect(x, y, w, h, (110, 124, 138))
    for i, bx in enumerate([0.05, 0.32, 0.58]):
        tx = x + int(bx * w)
        ty = y + int(0.36 * h) + (i % 2) * 6
        base = y + int(0.66 * h)
        poly([(tx - 25, base), (tx, ty), (tx + 25, base)], (228, 218, 202))
        for k in range(3):
            rect(tx - 18, base + 4 + k * 5, 36, 2, (208, 196, 180))
        rect(tx - 1, ty - 5, 2, 9, (120, 110, 100))
    rect(x, y + int(0.66 * h), w, h - int(0.66 * h), (84, 110, 152))
    for i in range(0, w, 3):
        rect(x + i, y + int(0.72 * h), 1, int(0.10 * h), (190, 214, 238))
    hx = x + w - 36
    hy = y + 34
    rect(hx - 21, hy + 2, 42, 7, (62, 72, 118))
    circle(hx, hy, 17, (62, 72, 118))
    circle(hx - 18, hy + 3, 9, (62, 72, 118))
    circle(hx + 18, hy + 3, 9, (62, 72, 118))
    circle(hx - 8, hy - 3, 3, (240, 240, 240))
    circle(hx + 8, hy - 3, 3, (240, 240, 240))


def scene_iran(x, y, w, h):
    rect(x, y, w, h, (120, 135, 160))
    rect(x, y + int(0.62 * h), w, h - int(0.62 * h), (40, 80, 130))
    for i in range(6):
        rect(x + i * 4, y + int(0.70 * h) + i, w - i * 8, 2, (150, 190, 225))
    tx = x + 18
    ty = y + int(0.42 * h)
    rect(tx, ty, 104, int(0.28 * h), (80, 70, 70))
    rect(tx, ty, 104, 6, (180, 50, 40))
    poly([(tx + 8, ty), (tx + 8, y + int(0.34 * h)), (tx + 96, y + int(0.38 * h)),
          (tx + 96, ty)], (95, 85, 85))
    rect(tx + 16, ty + 12, 72, 10, (140, 150, 165))
    bxs = x + int(0.76 * w)
    poly([(bxs, y + int(0.46 * h)), (bxs + 58, y + int(0.46 * h)),
          (bxs + 68, y + int(0.62 * h)), (bxs - 10, y + int(0.62 * h))], (58, 64, 72))
    rect(bxs + 18, y + int(0.36 * h), 22, int(0.12 * h), (82, 90, 98))
    for k in range(3):
        rect(bxs + 20 + k * 6, y + int(0.30 * h), 2, 8, (50, 50, 50))
    gx = x + w - 66
    gy = y + 16
    poly([(gx, gy + 6), (gx + 28, gy + 28), (gx + 20, gy + 52), (gx + 8, gy + 32)],
         (206, 52, 42))
    rect(gx - 10, gy + 6, 10, 2, (206, 52, 42))
    rect(gx + 28, gy + 28, 14, 2, (206, 52, 42))
    poly([(gx + 30, gy + 28), (gx + 44, gy + 24), (gx + 44, gy + 32)], (206, 52, 42))


def scene_korea(x, y, w, h):
    rect(x, y, w, h, (120, 140, 175))
    base = y + int(0.80 * h)
    for cx in (0.16, 0.38, 0.60):
        px = x + int(cx * w)
        rect(px - 17, base - 72, 34, 72, (238, 234, 224))
        for k in range(4):
            rect(px - 13 + k * 8, base - 72, 3, 72, (220, 214, 200))
        poly([(px - 21, base - 72), (px, base - 86), (px + 21, base - 72)], (222, 216, 204))
    gx = x + int(0.78 * w)
    rect(gx, base - 26, 34, 6, (196, 156, 78))
    rect(gx + 28, base - 34, 20, 6, (196, 156, 78))
    rect(gx, base - 26, 6, 26, (196, 156, 78))
    dx = x + w - 40
    dy = y + 22
    rect(dx - 16, dy, 32, 6, (40, 46, 54))
    rect(dx - 4, dy + 6, 8, 8, (40, 46, 54))
    rect(dx - 30, dy + 10, 12, 3, (40, 46, 54))
    rect(dx + 18, dy + 10, 12, 3, (40, 46, 54))
    rect(dx - 2, dy + 14, 4, 8, (40, 46, 54))


def scene_tech(x, y, w, h):
    rect(x, y, w, h, (70, 70, 88))
    for i in range(5):
        cx = x + 28 + i * 28
        rect(cx - 8, y + 16, 16, h - 30, (215, 210, 198))
        for k in range(3):
            rect(cx - 10, y + 24 + k * 6, 20, 2, (185, 180, 170))
        rect(cx - 13, y + 10, 26, 6, (200, 195, 183))
    chipx = x + w - 78
    chipy = y + 26
    rect(chipx, chipy, 46, 46, (30, 30, 36))
    rect(chipx + 8, chipy + 8, 30, 30, (100, 190, 140))
    for k in range(4):
        rect(chipx - 8, chipy + 8 + k * 10, 8, 3, (220, 200, 120))
        rect(chipx + 46, chipy + 8 + k * 10, 8, 3, (220, 200, 120))
    lx = x + 16
    ly = y + h - 42
    rect(lx + 5, ly + 13, 18, 16, (240, 200, 60))
    circle(lx + 14, ly + 13, 9, (240, 200, 60))
    rect(lx + 11, ly + 10, 6, 6, (72, 72, 88))
    rect(lx + 12, ly + 29, 4, 8, (200, 210, 220))


SCENES = [scene_ukraine, scene_russia, scene_indonesia, scene_lebanon,
          scene_gaza, scene_iran, scene_korea, scene_tech]


LEADS = [
    ("UKRAINE", (155, 40, 40),
     "KYIV MOURNS ON DAY OF RUSSIAN STRIKES",
     "Ukraine said it hit the Sverdlov munitions plant and other military targets."),
    ("RUSSIA", (90, 60, 140),
     "SAROV NUCLEAR BLAST KILLS FIVE STAFF",
     "Officials: powder charge self-detonated; radiation normal, no public threat."),
    ("INDONESIA", (30, 110, 70),
     "AT LEAST 62 DEAD IN PAPUA RIOTS",
     "National police said Friday the toll rose over days of unrest."),
    ("LEBANON", (150, 110, 20),
     "HEZBOLLAH RAGE DAY HITS AIRPORT",
     "Grenade and gun attack near Beirut airport injured three soldiers."),
    ("GAZA", (30, 80, 150),
     "STORM FLOODS CAMPS AS FORCE MOVES IN",
     "Up to 500 stabilisation troops due in 60 days, first in Rafah; aid urged."),
    ("IRAN", (20, 80, 90),
     "BLOCKADE COSTS IRAN $33 BILLION",
     "CENTCOM gave the oil figure as Trump backed new Israeli strikes on Iran."),
    ("KOREA", (120, 30, 100),
     "YOON SENTENCE CUT TO 23 YEARS",
     "Appeal court reduced the martial law and North Korea drone case term."),
    ("TECH", (60, 60, 60),
     "SENATORS REBUKE NVIDIA CHIEF",
     "Both parties pressed Jensen Huang over the spy-link and China chip cases."),
]

BRIEFS = [
    ("INDIA", "At least 15 dead in Odisha from suspected fake liquor"),
    ("CANADA", "Anand urges continued support for Ukraine"),
    ("USA", "Judge orders release of Princeton PhD student held by ICE"),
    ("CLIMATE", "WMO: strong El Nino expected into 2027"),
    ("AUSTRALIA", "Court: Woolworths misled shoppers with fake discounts"),
    ("KOREA", "North nearing first nuclear-powered submarine, reports say"),
    ("INDIA", "Starlink clears security hurdle for launch, reports say"),
    ("VENEZUELA", "Exiled opposition leader Gonzalez returns home"),
    ("GERMANY", "Sends representative to Taipei, defying Beijing"),
    ("SOMALIA", "Crisis deepens over Somaliland and Puntland claims"),
    ("ETHIOPIA", "Amendment could keep Abiy in power until 2039"),
    ("GAZA", "80 British MPs demand urgent humanitarian aid action"),
    ("USA", "AI accord signers meet Trump administration officials"),
    ("VATICAN", "Panel faults Church help for abuse survivors again"),
    ("NATO", "Russia expands military sites near Finland, imagery shows"),
    ("POLAND", "Army chief warns NATO lacks enough air defence"),
    ("MIGRATION", "TikTok removes Senegal boat-crossing content"),
    ("HAITI", "Salvadoran troops help secure Carrefour facilities"),
    ("CLIMATE", "IMO talks end with no shipping carbon price deal"),
    ("CANADA", "Carney unveils clean-energy incentives, oil pipeline"),
    ("USA", "Democrats gain 260th House seat, biggest majority since 1990"),
    ("AI", "Gates warns weekly major cyberattacks are coming"),
    ("HUNGARY", "Orban government accused of spying on critics"),
    ("SOMALIA", "Cholera cases hit yearly high after floods"),
    ("SPORT", "San Sebastian pulls out of 2030 World Cup hosting"),
    ("ECONOMY", "OECD raises 2026 global growth forecast to 3.2%"),
    ("TURKEY", "Magnitude 5.5 quake shakes north, no injuries reported"),
]


def draw_tag(x, y, label, color, fg=WHITE):
    w = text_width(label, 1) + 10
    rect(x, y, w, 11, color)
    draw_text(x + 5, y + 2, label, 1, fg)
    return w


def draw_masthead():
    rect(0, 0, W, 104, NAVY)
    title = "THE WORLD IN ONE IMAGE"
    sc = 6
    draw_text((W - text_width(title, sc)) // 2, 6, title, sc, WHITE)
    date = "FRIDAY 4 DECEMBER 2026"
    dsc = 4
    draw_text((W - text_width(date, dsc)) // 2, 52, date, dsc, (250, 220, 120))
    sub = "35 STORIES - 6 REGIONS"
    draw_text((W - text_width(sub, 1)) // 2, 88, sub, 1, (210, 218, 232))
    rect(0, 102, W, 2, RED)


def draw_panel(x, y, w, h, lead, idx):
    tag, color, headline, caption = lead
    rect(x, y, w, h, WHITE)
    scene_h = 92
    SCENES[idx](x + 3, y + 3, w - 6, scene_h)
    draw_tag(x + 6, y + 3 + scene_h - 15, tag, color)
    tx = x + 7
    ty = y + scene_h + 10
    lines, sc = shrink_wrap(headline, w - 14, 2, 2)
    for line in lines:
        draw_text(tx, ty, line, sc, INK)
        ty += 7 * sc + 4
    ty += 3
    clines, csc = shrink_wrap(caption, w - 14, 2, 1)
    for line in clines:
        draw_text(tx, ty, line, csc, (80, 80, 86))
        ty += 9
    rect(x, y, w, 2, color)
    rect(x, y + h - 2, w, 2, NAVY)
    rect(x, y, 2, h, NAVY)
    rect(x + w - 2, y, 2, h, NAVY)


def draw_briefs():
    top = 560
    rect(16, top, W - 32, 2, NAVY)
    draw_text(16, top + 7, "ALSO ON FRIDAY 4 DECEMBER 2026", 2, NAVY)
    rect(16, top + 27, W - 32, 1, GREY)
    col_x = [16, 516]
    col_w = 480
    y0 = top + 34
    pitch = float((960 - y0) // 13)
    for i, (tag, fact) in enumerate(BRIEFS):
        col = 0 if i < 14 else 1
        row = i if i < 14 else i - 14
        x = col_x[col]
        y = int(y0 + row * pitch)
        draw_text(x, y, tag + " -", 1, RED)
        off = text_width(tag + " - ", 1)
        cap = fact
        while cap and text_width(cap, 1) > col_w - off:
            cap = cap[:-1]
        draw_text(x + off, y, cap, 1, INK)


def draw_footer():
    rect(0, 976, W, H - 976, NAVY)
    rect(0, 976, W, 1, RED)
    line = "SOURCES: REUTERS - AP - BBC - AFP - 4 DECEMBER 2026"
    draw_text((W - text_width(line, 1)) // 2, 992, line, 1, (238, 240, 246))
    draw_text(16, 992, "VOL. 2026 - NO. 338", 1, (170, 180, 200))


def render():
    fill_paper()
    draw_masthead()
    xs = [16 + i * 253 for i in range(4)]
    ys = [112, 336]
    for i, lead in enumerate(LEADS):
        draw_panel(xs[i % 4], ys[i // 4], 241, 216, lead, i)
    draw_briefs()
    draw_footer()


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += CANVAS[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + \
            struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    render()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, "entry.png")
    data = png_bytes()
    with open(path, "wb") as f:
        f.write(data)
    print("wrote", path, len(data), "bytes")


if __name__ == "__main__":
    main()
