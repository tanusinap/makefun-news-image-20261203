"""The World in One Day - Thursday 3 December 2026.

Draws one newspaper-style image summing up the day's world news and
writes it to /output/entry.png (or argv[1]). Pure standard library:
no Pillow, no network, no randomness, fully deterministic.
"""

import os
import struct
import sys
import zlib

W = 1024
H = 1024

CREAM = (244, 236, 216)
PAPER = (250, 244, 228)
INK = (26, 26, 26)
RED = (192, 32, 32)
DARKRED = (150, 24, 24)
GREY = (110, 104, 90)
OCEAN = (198, 220, 235)
LAND = (232, 211, 168)
LANDBORDER = (205, 180, 135)
WHITE = (255, 255, 255)
BLACK = (10, 10, 10)


# ---------------------------------------------------------------- font
# A 5x7 bitmap font, written from scratch for this entry. Each glyph is
# seven rows of five bits, "1" is a filled pixel. Advance is six units.

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00010", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "01010", "11111", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}


def text_width(text, scale):
    return len(text) * 6 * scale


def wrap_words(text, max_px, scale):
    """Split text into lines of whole words fitting max_px."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_px:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg) * (w * h))
        self.clip = (0, 0, w, h)

    def set_clip(self, x0, y0, x1, y1):
        self.clip = (x0, y0, x1, y1)

    def clear_clip(self):
        self.clip = (0, 0, self.w, self.h)

    def _clamp_rect(self, x, y, w, h):
        cx0, cy0, cx1, cy1 = self.clip
        x0 = max(x, cx0, 0)
        y0 = max(y, cy0, 0)
        x1 = min(x + w, cx1, self.w)
        y1 = min(y + h, cy1, self.h)
        if x1 <= x0 or y1 <= y0:
            return None
        return (x0, y0, x1, y1)

    def pixel(self, x, y, color):
        cx0, cy0, cx1, cy1 = self.clip
        if x < cx0 or x >= cx1 or y < cy0 or y >= cy1:
            return
        if x < 0 or x >= self.w or y < 0 or y >= self.h:
            return
        i = (y * self.w + x) * 3
        self.buf[i] = color[0]
        self.buf[i + 1] = color[1]
        self.buf[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        box = self._clamp_rect(x, y, w, h)
        if box is None:
            return
        x0, y0, x1, y1 = box
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def border(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x0, x1, y, color, t=1):
        if x1 < x0:
            x0, x1 = x1, x0
        self.fill_rect(x0, y, x1 - x0 + 1, t, color)

    def vline(self, x, y0, y1, color, t=1):
        if y1 < y0:
            y0, y1 = y1, y0
        self.fill_rect(x, y0, t, y1 - y0 + 1, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.pixel(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - dx, cx + dx, cy + dy, color)

    def ring(self, cx, cy, r, color):
        steps = max(24, r * 6)
        for i in range(steps):
            a = 2 * 3.14159265 * i / steps
            x = int(cx + r * _cos(a))
            y = int(cy + r * _sin(a))
            self.pixel(x, y, color)

    def fill_poly(self, pts, color):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0 = max(min(ys), 0)
        y1 = min(max(ys), self.h - 1)
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= y < y2p) or (y2p <= y < y1p):
                    if y2p != y1p:
                        x = x1 + (y - y1p) * (x2 - x1) / (y2p - y1p)
                        xs.append(x)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(xs[k]), int(xs[k + 1]), y, color)

    def poly_line(self, pts, color):
        for i in range(len(pts) - 1):
            self.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], color)

    def glyph(self, ch, x, y, color, scale, bold):
        rows = FONT.get(ch)
        if rows is None:
            rows = FONT["?"]
        off = max(1, scale // 2) if bold else 0
        for r in range(7):
            row = rows[r]
            for c in range(5):
                if row[c] == "1":
                    self.fill_rect(x + c * scale, y + r * scale,
                                   scale, scale, color)
                    if bold:
                        self.fill_rect(x + c * scale + off, y + r * scale,
                                       scale, scale, color)

    def text(self, x, y, s, color, scale=1, bold=False):
        cx = x
        for ch in s:
            self.glyph(ch, cx, y, color, scale, bold)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, color, scale=1, bold=False):
        w = text_width(s, scale)
        return self.text(cx - w // 2, y, s, color, scale, bold)


def _cos(a):
    return 1 - a * a / 2 + a ** 4 / 24 - a ** 6 / 720


def _sin(a):
    return a - a ** 3 / 6 + a ** 5 / 120 - a ** 7 / 5040


# ---------------------------------------------------------------- png

def _chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data +
            struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def write_png(path, cv):
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 6)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
           _chunk(b"IDAT", comp) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- stories
# All facts from the day's reporting; every line below is paraphrased
# in my own words for this image.

LEADS = [
    {
        "kicker": "MAURITANIA - NOUADHIBOU",
        "headline": "MIGRANT BOAT SINKS, 224 DEAD",
        "body": ("A boat carrying 395 people from Senegal to the Canary "
                 "Islands went down off Nouadhibou on 1 December. At least "
                 "224 died and 171 survived, one of the deadliest wrecks "
                 "on the Atlantic route to Europe."),
        "source": "BBC",
        "scene": "boat",
    },
    {
        "kicker": "UNITED STATES - WASHINGTON",
        "headline": "SENATE PASSES EPSTEIN FILES BILL",
        "body": ("The Senate voted unanimously to force the release of more "
                 "files on Jeffrey Epstein. The bill now awaits the "
                 "president's signature after the House passed its own "
                 "version."),
        "source": "AP",
        "scene": "capitol",
    },
    {
        "kicker": "UKRAINE - KHARKIV",
        "headline": "RUSSIA HITS UKRAINE; 25 KILLED",
        "body": ("Russian missiles and drones struck across Ukraine on "
                 "2 December, killing 25 and damaging the German embassy "
                 "in Kyiv. A strike on Kharkiv's central bus station "
                 "killed six at morning rush hour."),
        "source": "BBC",
        "scene": "strike",
    },
]

MEDIUMS = [
    {
        "kicker": "UNITED STATES - WASHINGTON",
        "headline": "TRUMP SEEKS $1.5TN DEFENCE BUDGET",
        "body": ("The president urged Congress to pass a $1.5 trillion "
                 "defence budget, citing Chinese military spending above "
                 "$4 trillion."),
        "scene": "bars",
    },
    {
        "kicker": "NORTH KOREA - BEIJING",
        "headline": "KIM ENDS FIRST CHINA STATE VISIT",
        "body": ("Kim Jong Un ended his first state visit to China and "
                 "headed home by special train, as Xi Jinping pledged "
                 "unwavering support."),
        "scene": "train",
    },
    {
        "kicker": "UNITED STATES - PENTAGON",
        "headline": "PENTAGON: CHINA TESTED SPACE WEAPON",
        "body": ("The Pentagon confirmed China tested a space weapon in "
                 "October able to strike other satellites in low orbit "
                 "without leaving a debris cloud."),
        "scene": "satellite",
    },
    {
        "kicker": "CHINA - BEIJING",
        "headline": "NVIDIA'S TOP SERVERS REACH CHINA FIRMS",
        "body": ("Three Chinese firms linked to Huang Le obtained servers "
                 "with Nvidia's most advanced AI chips despite US export "
                 "curbs; grey-market B300s fetch 110 million yuan."),
        "scene": "chip",
    },
    {
        "kicker": "INDIA - NEW DELHI",
        "headline": "LOK SABHA PASSES BILL 363-166",
        "body": ("India's lower house passed delimitation and women's "
                 "reservation bills, paving the way for a 33% quota for "
                 "women and 850 seats in parliament."),
        "scene": "parliament",
    },
    {
        "kicker": "MARKETS - GLOBAL",
        "headline": "DOW WINS SEVENTH DAY IN A ROW",
        "body": ("The Dow rose 0.63% for a seventh straight session, its "
                 "longest run since May 2025, as tech fell. Gold hit "
                 "$3,692; Bitcoin slid below $60,000."),
        "scene": "chart",
    },
    {
        "kicker": "STRAIT OF HORMUZ",
        "headline": "TWO TANKERS HIT BY MINES, ABLAZE",
        "body": ("Iran's Revolutionary Guard navy said two oil tankers "
                 "struck mines and caught fire in the Strait of Hormuz "
                 "overnight; Brent rose to $95.43."),
        "scene": "tanker",
    },
    {
        "kicker": "ENGLAND - LONDON",
        "headline": "ARSENAL HELD; LEAD CUT TO FOUR",
        "body": ("Arsenal drew 1-1 at Brentford on a late Ouattara "
                 "equaliser, cutting their Premier League lead to four "
                 "points. Manchester City beat Leeds 2-0."),
        "scene": "football",
    },
]

BRIEFS = [
    "US - SCHUMER WINS LEADER VOTE 38-12",
    "US - SUPREME COURT HEARS AR-15 CASE",
    "OHIO - VOTE FLIPS ON 2,567 BALLOTS",
    "ALASKA - HOUSE SEAT WON BY 53 VOTES",
    "PERU - CANDIDATE SHOT, SURVIVES",
    "POLAND - THREE RUSSIAN MISSILES HIT",
    "NIGERIA - BANDITS KILL MORE THAN 40",
    "MICHAEL CAINE DIES AT 93",
    "FRANCE - POVERTY AT 20-YEAR HIGH",
    "UK - OPENAI PASSES TOUGHEST CYBER TEST",
    "GEORGIA - GOOGLE PLANS $17BN DATA CAMPUS",
    "MLB OWNERS BEGIN LOCKOUT OVER CAP",
    "NFL - BEARS BEAT LIONS 39-35",
    "US HALTS IMMIGRATION FROM 19 NATIONS",
    "TRUMP WARNS DRUG-SMUGGLING NATIONS",
    "US - VENEZUELA WAR-POWERS VOTE READIED",
    "PUTIN TALKS FIVE HOURS WITH US ENVOY",
    "NATO SPLIT ON DOWNING RUSSIAN MISSILES",
    "UK SUMMONS CHINA AMBASSADOR",
    "DUTCH PM: US ASML PLAN 'UNWISE'",
    "KUWAIT - RADAR MISSED KILLER DRONE",
    "JEFF DEAN STARTUP RAISES $1.2 BILLION",
    "NHS BACKS AI HEART-RISK TOOL",
    "EX-ASSAD AIDE HELD OVER SARIN ATTACK",
    "UAE QUITS US-LED SUDAN PEACE TALKS",
    "GUKESH DRAWS GAME 7; SINDAROV LEADS",
    "SALESFORCE SLIDES 11% ON GUIDANCE",
    "HARRY DENIED EXTRA POLICE PROTECTION",
    "TRIBUTES POUR IN FOR BUFFETT, 96",
]

TIMELINE = [
    ("OVERNIGHT", "SALESFORCE SLIDES 11% AFTER GUIDANCE MISS"),
    ("MORNING", "KHARKIV MOURNS; UKRAINE TOLL AT 25"),
    ("MIDDAY", "RAJYA SABHA DEBATES DELIMITATION BILL"),
    ("AFTERNOON", "UK SUMMONS CHINESE AMBASSADOR"),
    ("EVENING", "ARSENAL HELD 1-1 AT BRENTFORD"),
    ("NIGHT", "BEARS BEAT LIONS 39-35 ON FINAL PLAY"),
]

REGIONS = [
    ("ASIA", 4), ("EUROPE", 11), ("AMERICAS", 17), ("AFRICA", 3),
    ("MIDDLE EAST", 3), ("OCEANIA", 0), ("GLOBAL", 2),
]

MAP_PLACES = [
    (1, "NOUADHIBOU"), (2, "WASHINGTON"), (3, "KYIV"), (4, "BEIJING"),
    (5, "NEW DELHI"), (6, "LONDON"), (7, "PARIS"), (8, "BERLIN"),
    (9, "RIYADH"), (10, "HORMUZ"), (11, "GENEVA"), (12, "WARSAW"),
]

MAP_DOTS = {
    1: (305, 48), 2: (138, 34), 3: (372, 14), 4: (522, 20),
    5: (445, 36), 6: (312, 8), 7: (326, 18), 8: (348, 22),
    9: (398, 42), 10: (428, 40), 11: (340, 12), 12: (358, 8),
}

CONTINENTS = [
    [(18, 12), (60, 4), (110, 2), (150, 6), (175, 12), (168, 22),
     (150, 28), (138, 36), (128, 50), (108, 64), (88, 60), (72, 46),
     (48, 36), (28, 26), (16, 18)],
    [(192, 4), (212, 2), (222, 8), (208, 14), (194, 12)],
    [(148, 54), (172, 48), (192, 54), (198, 66), (186, 84), (170, 80),
     (156, 66)],
    [(298, 30), (330, 22), (365, 24), (388, 32), (392, 44), (372, 58),
     (352, 76), (330, 72), (312, 54), (300, 42)],
    [(312, 6), (338, 2), (362, 6), (372, 12), (358, 20), (336, 22),
     (318, 16)],
    [(378, 8), (440, 2), (510, 2), (570, 6), (605, 12), (590, 24),
     (560, 32), (520, 38), (480, 42), (440, 38), (410, 32), (388, 22),
     (378, 14)],
    [(498, 44), (512, 42), (520, 48), (506, 50)],
    [(528, 48), (542, 46), (548, 52), (534, 54)],
    [(535, 58), (580, 52), (608, 58), (600, 72), (565, 78), (540, 70)],
    [(303, 10), (310, 8), (314, 16), (307, 20)],
    [(585, 18), (592, 16), (596, 26), (588, 30)],
    [(392, 62), (398, 60), (400, 72), (394, 74)],
]


# ---------------------------------------------------------------- scenes

def _sky_bands(cv, x, y, w, h, colors):
    n = len(colors)
    for i, col in enumerate(colors):
        y0 = y + h * i // n
        y1 = y + h * (i + 1) // n
        cv.fill_rect(x, y0, w, y1 - y0, col)


def scene_boat(cv, x, y, w, h):
    cv.set_clip(x, y, x + w, y + h)
    _sky_bands(cv, x, y, w, h,
               [(255, 214, 150), (240, 170, 110), (90, 110, 160),
                (28, 58, 108), (22, 48, 92)])
    cv.disc(x + w - 52, y + 26, 13, (255, 238, 180))
    cv.fill_rect(x, y + h - 26, w, 26, (18, 42, 84))
    for wx in range(0, w, 34):
        cv.hline(x + wx, x + wx + 18, y + h - 14, (200, 220, 240), 2)
        cv.hline(x + wx + 12, x + wx + 28, y + h - 6, (160, 190, 220), 2)
    hx = x + w // 2 - 46
    hy = y + h - 52
    cv.fill_poly([(hx, hy + 22), (hx + 92, hy + 22), (hx + 80, hy + 34),
                  (hx + 12, hy + 34)], (12, 12, 16))
    cv.vline(hx + 46, hy - 22, hy + 22, (12, 12, 16), 3)
    cv.fill_poly([(hx + 49, hy - 20), (hx + 49, hy + 8),
                  (hx + 78, hy + 8)], (244, 240, 225))
    cv.fill_poly([(hx + 43, hy - 12), (hx + 43, hy + 8),
                  (hx + 24, hy + 8)], (220, 60, 50))
    cv.clear_clip()


def scene_capitol(cv, x, y, w, h):
    cv.set_clip(x, y, x + w, y + h)
    _sky_bands(cv, x, y, w, h,
               [(36, 52, 96), (30, 44, 84), (24, 36, 70)])
    for sx in range(0, w, 26):
        cv.disc(x + sx + 8, y + 12 + (sx % 3) * 7, 1, (255, 255, 255))
    bx = x + w // 2 - 78
    by = y + h - 34
    cv.fill_rect(bx, by, 156, 34, (238, 234, 222))
    cv.fill_rect(bx - 8, by - 6, 172, 6, (220, 216, 204))
    for i in range(6):
        cv.fill_rect(bx + 12 + i * 26, by - 34, 8, 34, (250, 246, 236))
    cv.fill_rect(bx + 4, by - 40, 148, 6, (238, 234, 222))
    cx = x + w // 2
    cv.fill_rect(cx - 26, by - 40, 52, 6, (250, 246, 236))
    cv.disc(cx, by - 40, 24, (250, 246, 236))
    cv.fill_rect(cx - 24, by - 46, 48, 8, (250, 246, 236))
    cv.fill_rect(cx - 2, by - 62, 4, 16, (250, 246, 236))
    cv.disc(cx, by - 64, 3, (220, 60, 50))
    cv.clear_clip()


def scene_strike(cv, x, y, w, h):
    cv.set_clip(x, y, x + w, y + h)
    _sky_bands(cv, x, y, w, h,
               [(24, 18, 48), (18, 14, 38), (14, 10, 30)])
    cv.disc(x + w - 40, y + 20, 9, (235, 228, 200))
    heights = [46, 70, 54, 84, 62, 76, 50]
    bx = x + 6
    for i, bh in enumerate(heights):
        bw = (w - 12) // 7
        cv.fill_rect(bx + i * bw, y + h - bh, bw - 3, bh, (8, 8, 14))
        for wy in range(y + h - bh + 8, y + h - 8, 12):
            cv.fill_rect(bx + i * bw + 3, wy, 3, 4, (255, 210, 110))
    ex = x + w // 2 + 30
    ey = y + 34
    cv.disc(ex, ey, 12, (255, 190, 60))
    cv.disc(ex, ey, 6, (255, 240, 160))
    for a in range(8):
        ang = 3.14159265 * a / 4
        x2 = int(ex + 26 * _cos(ang))
        y2 = int(ey + 26 * _sin(ang))
        cv.line(ex, ey, x2, y2, (255, 160, 40))
    cv.disc(x + w // 2 - 44, y + 26, 7, (120, 118, 122))
    cv.disc(x + w // 2 - 30, y + 22, 5, (140, 138, 142))
    cv.clear_clip()


def scene_bars(cv, x, y, w, h):
    cv.set_clip(x, y, x + w, y + h)
    cv.fill_rect(x, y, w, h, (250, 246, 236))
    cv.hline(x + 8, x + w - 8, y + h - 8, (60, 60, 60), 2)
    bars = [18, 26, 34]
    bw = 26
    gap = (w - 16 - 3 * bw) // 4
    for i, bh in enumerate(bars):
        bx = x + 8 + gap + i * (bw + gap)
        col = RED if i == 2 else (90, 110, 130)
        cv.fill_rect(bx, y + h - 8 - bh, bw, bh, col)
    cv.clear_clip()


def scene_train(cv, x, y, w, h):
    cv.set_clip(x, y, x + w, y + h)
    _sky_bands(cv, x, y, w, h,
               [(24, 68, 46), (18, 54, 36), (14, 44, 30)])
    cv.disc(x + 30, y + 14, 8, (240, 230, 190))
    ty = y + h // 2 - 6
    cv.fill_rect(x + 10, ty, w - 20, 22, (150, 44, 36))
    cv.fill_rect(x + 10, ty, w - 20, 6, (120, 32, 26))
    for i in range(7):
        cv.fill_rect(x + 20 + i * 28, ty + 8, 16, 9, (255, 220, 130))
    cv.fill_rect(x + 10, ty + 22, w - 20, 4, (20, 20, 20))
    ry = y + h - 12
    cv.hline(x, x + w - 1, ry, (200, 200, 200), 2)
    cv.hline(x, x + w - 1, ry + 6, (200, 200, 200), 2)
    for tx in range(0, w, 16):
        cv.vline(x + tx, ry, ry + 6, (160, 160, 160), 2)
    cv.clear_clip()


def scene_satellite(cv, x, y, w, h):
    cv.set_clip(x, y, x + w, y + h)
    cv.fill_rect(x, y, w, h, (8, 10, 22))
    for i, (sx, sy) in enumerate([(20, 10), (60, 26), (180, 8), (210, 30),
                                  (120, 12), (40, 40), (200, 44)]):
        cv.disc(x + sx, y + sy, 1, (255, 255, 255))
    cx = x + w // 2
    cy = y + h // 2
    cv.ring(cx, cy, 30, (120, 140, 180))
    cv.fill_rect(cx - 34, cy - 7, 24, 14, (60, 110, 190))
    cv.fill_rect(cx + 10, cy - 7, 24, 14, (60, 110, 190))
    cv.fill_rect(cx - 10, cy - 9, 20, 18, (200, 200, 205))
    cv.fill_rect(cx - 4, cy - 9, 8, 18, (140, 140, 150))
    cv.fill_rect(cx + 8, cy + 2, 26, 3, (220, 220, 220))
    cv.disc(cx + 36, cy + 3, 3, (255, 220, 120))
    cv.clear_clip()


def scene_chip(cv, x, y, w, h):
    cv.set_clip(x, y, x + w, y + h)
    cv.fill_rect(x, y, w, h, (18, 78, 48))
    for tx in range(0, w, 22):
        cv.vline(x + tx, y, y + h - 1, (30, 100, 62), 1)
    cx = x + w // 2
    cy = y + h // 2
    for i in range(-2, 3):
        cv.fill_rect(cx - 34, cy + i * 9 - 2, 6, 4, (220, 190, 90))
        cv.fill_rect(cx + 28, cy + i * 9 - 2, 6, 4, (220, 190, 90))
        cv.fill_rect(cx + i * 9 - 2, cy - 34, 4, 6, (220, 190, 90))
        cv.fill_rect(cx + i * 9 - 2, cy + 28, 4, 6, (220, 190, 90))
    cv.fill_rect(cx - 28, cy - 28, 56, 56, (12, 12, 14))
    cv.border(cx - 28, cy - 28, 56, 56, (220, 190, 90), 2)
    cv.fill_rect(cx - 14, cy - 14, 28, 28, (40, 90, 70))
    cv.text(cx - 9, cy - 4, "AI", (220, 240, 200), 1, True)
    cv.clear_clip()


def scene_parliament(cv, x, y, w, h):
    cv.set_clip(x, y, x + w, y + h)
    _sky_bands(cv, x, y, w, h,
               [(190, 220, 240), (210, 228, 240), (226, 236, 244)])
    bx = x + w // 2 - 84
    by = y + h - 16
    cv.fill_rect(bx, by - 22, 168, 22, (178, 118, 78))
    cv.fill_rect(bx - 6, by - 26, 180, 4, (150, 96, 60))
    for i in range(7):
        cv.fill_rect(bx + 10 + i * 24, by - 44, 7, 22, (196, 138, 92))
    cv.fill_rect(bx + 4, by - 48, 160, 4, (178, 118, 78))
    cx = x + w // 2
    cv.disc(cx, by - 48, 20, (196, 138, 92))
    cv.fill_rect(cx - 20, by - 48, 40, 4, (178, 118, 78))
    cv.fill_rect(cx - 1, by - 66, 2, 18, (120, 80, 50))
    cv.fill_rect(cx + 1, by - 66, 10, 3, (220, 120, 50))
    cv.fill_rect(cx + 1, by - 63, 10, 3, (250, 246, 236))
    cv.fill_rect(cx + 1, by - 60, 10, 3, (30, 120, 60))
    cv.clear_clip()


def scene_chart(cv, x, y, w, h):
    cv.set_clip(x, y, x + w, y + h)
    cv.fill_rect(x, y, w, h, (250, 246, 236))
    for gy in range(y + 8, y + h - 6, 12):
        cv.hline(x + 6, x + w - 6, gy, (220, 216, 204), 1)
    pts = [(x + 10, y + h - 14), (x + 46, y + h - 22), (x + 82, y + h - 18),
           (x + 118, y + h - 30), (x + 154, y + h - 26), (x + 190, y + h - 40),
           (x + w - 12, y + 12)]
    cv.poly_line(pts, (30, 130, 70))
    for px, py in pts:
        cv.disc(px, py, 2, (30, 130, 70))
    cv.line(x + w - 22, y + 16, x + w - 12, y + 12, (30, 130, 70))
    cv.line(x + w - 12, y + 22, x + w - 12, y + 12, (30, 130, 70))
    cv.clear_clip()


def scene_tanker(cv, x, y, w, h):
    cv.set_clip(x, y, x + w, y + h)
    _sky_bands(cv, x, y, w, h,
               [(250, 190, 110), (240, 140, 80), (60, 70, 110),
                (28, 48, 88), (20, 40, 78)])
    cv.disc(x + w - 46, y + 18, 11, (255, 226, 150))
    cv.fill_rect(x, y + h - 18, w, 18, (16, 36, 70))
    hx = x + 18
    hy = y + h - 30
    cv.fill_poly([(hx, hy), (hx + w - 36, hy), (hx + w - 44, hy + 12),
                  (hx + 8, hy + 12)], (14, 14, 16))
    cv.fill_rect(hx + w - 76, hy - 16, 26, 16, (240, 238, 230))
    cv.fill_rect(hx + w - 76, hy - 26, 10, 10, (200, 60, 40))
    cv.disc(hx + w - 71, hy - 30, 4, (120, 118, 122))
    cv.disc(hx + 70, hy - 6, 7, (255, 140, 40))
    cv.disc(hx + 70, hy - 6, 3, (255, 220, 120))
    for wx in range(0, w, 30):
        cv.hline(x + wx, x + wx + 16, y + h - 8, (170, 200, 230), 2)
    cv.clear_clip()


def scene_football(cv, x, y, w, h):
    cv.set_clip(x, y, x + w, y + h)
    cv.fill_rect(x, y, w, h, (46, 128, 62))
    for sy in range(y, y + h, 12):
        cv.fill_rect(x, sy, w, 6, (52, 138, 68))
    cv.hline(x, x + w - 1, y + h // 2, (255, 255, 255), 2)
    cv.ring(x + w // 2, y + h // 2, 14, (255, 255, 255))
    cv.border(x + 4, y + h // 2 - 18, 4, 36, (255, 255, 255), 2)
    cv.border(x + w - 8, y + h // 2 - 18, 4, 36, (255, 255, 255), 2)
    bx = x + w // 2 + 34
    by = y + h // 2 - 12
    cv.disc(bx, by, 8, (255, 255, 255))
    cv.disc(bx - 2, by - 2, 2, (20, 20, 20))
    cv.disc(bx + 3, by + 3, 1, (20, 20, 20))
    cv.clear_clip()


SCENES = {
    "boat": scene_boat,
    "capitol": scene_capitol,
    "strike": scene_strike,
    "bars": scene_bars,
    "train": scene_train,
    "satellite": scene_satellite,
    "chip": scene_chip,
    "parliament": scene_parliament,
    "chart": scene_chart,
    "tanker": scene_tanker,
    "football": scene_football,
}


# ---------------------------------------------------------------- layout

MARGIN = 14
CW = W - 2 * MARGIN


def draw_map(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, OCEAN)
    cv.border(x, y, w, h, INK, 1)
    for poly in CONTINENTS:
        shifted = [(x + px, y + py) for px, py in poly]
        cv.fill_poly(shifted, LAND)
        cv.poly_line(shifted + [shifted[0]], LANDBORDER)
    for num, (dx, dy) in MAP_DOTS.items():
        cx = x + dx
        cy = y + dy
        cv.disc(cx, cy, 7, RED)
        label = str(num)
        tw = text_width(label, 1)
        cv.text(cx - tw // 2, cy - 3, label, WHITE, 1, True)


def draw_legend(cv, x, y, w):
    cv.text(x, y, "MAP - WHERE IT HAPPENED", RED, 1, True)
    col_w = w // 2
    for i, (num, name) in enumerate(MAP_PLACES):
        col = 0 if i < 6 else 1
        row = i % 6
        ix = x + col * col_w
        iy = y + 14 + row * 13
        cv.text(ix, iy, str(num), RED, 1, True)
        cv.text(ix + 14, iy, name, INK, 1, False)


def draw_timeline(cv, x, y, w):
    cv.text(x, y, "TIMELINE - UTC", RED, 1, True)
    col_w = w // 3
    for i, (when, what) in enumerate(TIMELINE):
        col = i % 3
        row = i // 3
        sx = x + col * col_w
        sy = y + 14 + row * 24
        cv.text(sx, sy, when, RED, 1, True)
        lines = wrap_words(what, col_w - 12, 1)
        for li, line in enumerate(lines[:2]):
            cv.text(sx, sy + 10 + li * 9, line, INK, 1, False)


def draw_lead(cv, x, y, w, lead):
    cv.text(x, y, lead["kicker"], RED, 1, True)
    iy = y + 12
    ih = 118
    cv.border(x, iy, w, ih, INK, 1)
    SCENES[lead["scene"]](cv, x + 1, iy + 1, w - 2, ih - 2)
    hy = iy + ih + 6
    lines = wrap_words(lead["headline"], w, 3)
    for li, line in enumerate(lines[:2]):
        cv.text(x, hy + li * 24, line, INK, 3, True)
    by = hy + 50
    blines = wrap_words(lead["body"], w, 1)
    for li, line in enumerate(blines[:5]):
        cv.text(x, by + li * 9, line, INK, 1, False)
    cv.text(x, by + 5 * 9 + 4, lead["source"], GREY, 1, True)


def draw_medium(cv, x, y, w, item):
    cv.text(x, y, item["kicker"], RED, 1, True)
    iy = y + 12
    ih = 48
    cv.border(x, iy, w, ih, INK, 1)
    SCENES[item["scene"]](cv, x + 1, iy + 1, w - 2, ih - 2)
    hy = iy + ih + 4
    lines = wrap_words(item["headline"], w, 2)
    for li, line in enumerate(lines[:2]):
        cv.text(x, hy + li * 16, line, INK, 2, True)
    by = hy + 34
    blines = wrap_words(item["body"], w, 1)
    for li, line in enumerate(blines[:4]):
        cv.text(x, by + li * 9, line, INK, 1, False)


def draw_briefs(cv, x, y, w):
    col_w = (w - 3 * 8) // 4
    per_col = [8, 8, 7, 6]
    idx = 0
    for c in range(4):
        cx = x + c * (col_w + 8)
        for r in range(per_col[c]):
            item = BRIEFS[idx]
            idx += 1
            by = y + r * 11
            cv.fill_poly([(cx + 3, by), (cx + 7, by + 4), (cx + 3, by + 8),
                          (cx - 1, by + 4)], RED)
            text = item
            while text_width(text, 1) > col_w - 12 and len(text) > 4:
                text = text[:-1]
            cv.text(cx + 10, by, text, INK, 1, True)


def build():
    cv = Canvas(W, H, CREAM)
    # masthead
    title = "THE WORLD IN ONE DAY"
    cv.text_center(W // 2, 10, title, INK, 8, False)
    # date row
    cv.text(MARGIN, 78, "THURSDAY 3 DECEMBER 2026", INK, 3, True)
    cv.fill_rect(924, 74, 86, 26, RED)
    cv.text_center(967, 81, "3 DEC", WHITE, 2, True)
    cv.fill_rect(MARGIN, 104, CW, 2, RED)
    # ticker
    ticker = "BOAT TOLL 224 - EPSTEIN FILES BILL PASSES - RUSSIA HITS UKRAINE"
    cv.text_center(W // 2, 112, ticker, RED, 2, True)
    # region counts
    parts = []
    for name, n in REGIONS:
        parts.append(name + " " + str(n))
    strip = "   ".join(parts)
    cv.text_center(W // 2, 130, strip, INK, 2, True)
    cv.fill_rect(MARGIN, 148, CW, 1, INK)
    # map band + legend
    draw_map(cv, MARGIN, 152, 660, 88)
    draw_legend(cv, 690, 154, 320)
    # timeline
    draw_timeline(cv, MARGIN, 248, CW)
    cv.fill_rect(MARGIN, 310, CW, 1, INK)
    # leads
    lead_w = (CW - 2 * 9) // 3
    for i, lead in enumerate(LEADS):
        lx = MARGIN + i * (lead_w + 9)
        draw_lead(cv, lx, 318, lead_w, lead)
    # mediums, two rows of four
    med_w = (CW - 3 * 8) // 4
    for i, item in enumerate(MEDIUMS):
        row = i // 4
        col = i % 4
        mx = MARGIN + col * (med_w + 8)
        my = 572 if row == 0 else 718
        draw_medium(cv, mx, my, med_w, item)
    # briefs heading
    cv.text(MARGIN, 864, "MORE NEWS - AROUND THE WORLD IN BRIEF", RED, 2,
            True)
    cv.fill_rect(MARGIN, 882, CW, 2, RED)
    draw_briefs(cv, MARGIN, 890, CW)
    # footer
    cv.fill_rect(MARGIN, 986, CW, 1, INK)
    cv.text(MARGIN, 992,
            "SOURCES: REUTERS, AP, BBC, AL JAZEERA, BLOOMBERG - 40 STORIES",
            INK, 1, False)
    cv.text_center(W // 2, 1008,
                   "THE WORLD IN ONE DAY - THURSDAY 3 DECEMBER 2026",
                   INK, 1, False)
    return cv


def main(argv):
    out = argv[1] if len(argv) > 1 else "/output/entry.png"
    folder = os.path.dirname(out)
    if folder:
        os.makedirs(folder, exist_ok=True)
    cv = build()
    write_png(out, cv)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
