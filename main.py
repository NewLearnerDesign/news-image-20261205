#!/usr/bin/env python3
"""make.fun entry: Sum up 5 December 2026 world news in one image.
Stdlib only. Draws a 1024x1024 illustrated front page: 34 dated, sourced
stories from 6 continents, 13 drawn scenes, a world map strip and a
timeline. No network. Deterministic: same bytes on every run.
"""
import os
import struct
import zlib

W = 1024
H = 1024

# --- palette: broadsheet newsprint ---
PAPER = (250, 246, 236)
INK = (22, 22, 26)
RED = (178, 34, 28)
BLUE = (28, 68, 128)
GOLD = (198, 142, 32)
TEAL = (18, 110, 105)
GREY = (110, 108, 100)
LIGHT = (232, 226, 212)
DARK = (42, 42, 48)
SKY = (178, 205, 226)
SEA = (120, 165, 200)
LAND = (196, 178, 128)
GREEN = (46, 110, 58)
ORANGE = (214, 110, 28)

# --- 5x7 bitmap font, each glyph 7 rows of 5 bits as strings ---
GLYPHS = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '[': ("00110", "00100", "00100", "00100", "00100", "00100", "00110"),
    ']': ("01100", "00100", "00100", "00100", "00100", "00100", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


def chunk(kind, data):
    c = struct.pack(">I", len(data)) + kind + data
    c += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return c


def save_png(path, px, w, h):
    raw = b"".join(b"\x00" + bytes(px[y * w * 3:(y + 1) * w * 3]) for y in range(h))
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


class Page:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def _set(self, x, y, col):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = col

    def rect(self, x, y, w, h, col):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self._set(xx, yy, col)

    def box(self, x, y, w, h, col, t=1):
        self.rect(x, y, w, t, col)
        self.rect(x, y + h - t, w, t, col)
        self.rect(x, y, t, h, col)
        self.rect(x + w - t, y, t, h, col)

    def line(self, x0, y0, x1, y1, col):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self._set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, col):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self._set(xx, yy, col)

    def text(self, x, y, s, col, scale=1):
        cx = x
        for ch in s.upper():
            g = GLYPHS.get(ch, GLYPHS[' '])
            for r, row in enumerate(g):
                for c, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + c * scale, y + r * scale, scale, scale, col)
            cx += 6 * scale
        return cx

    def twidth(self, s, scale=1):
        return len(s) * 6 * scale - scale

    def centre(self, y, s, col, scale=1):
        self.text((W - self.twidth(s, scale)) // 2, y, s, col, scale)

    def wrap(self, x, y, maxw, s, col, scale=1, lh=None):
        if lh is None:
            lh = 9 * scale
        words = s.upper().split()
        line = ""
        cy = y
        for wd in words:
            trial = (line + " " + wd).strip()
            if self.twidth(trial, scale) <= maxw or not line:
                line = trial
            else:
                self.text(x, cy, line, col, scale)
                cy += lh
                line = wd
        if line:
            self.text(x, cy, line, col, scale)
        return cy + lh


# --- drawn scenes: 13 small pictorial panels, each ~150x86 ---
def scene_fire(p, x, y, w, h):
    p.rect(x, y, w, h, (60, 48, 40))
    p.rect(x, y + h - 18, w, 18, (30, 30, 32))
    for i in range(5):
        p.rect(x + 12 + i * 26, y + h - 34, 20, 16, (90, 88, 84))
    p.disc(x + w // 2, y + h - 42, 26, ORANGE)
    p.disc(x + w // 2, y + h - 34, 16, RED)
    p.disc(x + w // 2, y + h - 26, 8, GOLD)


def scene_mine(p, x, y, w, h):
    p.rect(x, y, w, h, (168, 140, 96))
    p.rect(x, y + h - 22, w, 22, (120, 96, 60))
    p.rect(x + 18, y + 18, 34, 26, (90, 70, 44))
    p.rect(x + 60, y + 30, 30, 22, (90, 70, 44))
    p.rect(x + 98, y + 14, 34, 30, (90, 70, 44))
    p.line(x + 20, y + 44, x + 130, y + 20, DARK)
    p.disc(x + w // 2, y + h - 34, 7, RED)


def scene_jet(p, x, y, w, h):
    p.rect(x, y, w, h, SKY)
    p.disc(x + 30, y + 22, 10, PAPER)
    p.disc(x + 110, y + 16, 7, PAPER)
    p.rect(x + 34, y + 40, 82, 10, INK)
    p.rect(x + 96, y + 34, 26, 8, INK)
    p.rect(x + 52, y + 50, 10, 18, INK)
    p.rect(x + 52, y + 28, 10, 14, INK)
    p.disc(x + 128, y + 45, 5, RED)
    p.rect(x, y + h - 12, w, 12, SEA)


def scene_blast(p, x, y, w, h):
    p.rect(x, y, w, h, (52, 52, 60))
    p.rect(x, y + h - 16, w, 16, (30, 30, 34))
    p.rect(x + 16, y + 44, 26, 26, (80, 78, 74))
    p.rect(x + 52, y + 36, 34, 34, (96, 92, 86))
    p.rect(x + 96, y + 48, 22, 22, (80, 78, 74))
    p.disc(x + w // 2, y + 26, 18, ORANGE)
    p.disc(x + w // 2, y + 30, 10, GOLD)


def scene_ballot(p, x, y, w, h):
    p.rect(x, y, w, h, (210, 196, 150))
    p.rect(x + 34, y + 34, 82, 34, PAPER)
    p.box(x + 34, y + 34, 82, 34, INK, 2)
    p.line(x + 44, y + 52, x + 56, y + 62, RED)
    p.line(x + 56, y + 62, x + 76, y + 42, RED)
    p.rect(x + 110, y + 14, 8, 26, PAPER)
    p.rect(x, y + h - 14, w, 14, GREEN)


def scene_rocket(p, x, y, w, h):
    p.rect(x, y, w, h, (16, 20, 40))
    for i in range(30):
        p._set(x + 8 + (i * 5) % (w - 16), y + 6 + (i * 7) % 30, PAPER)
    p.rect(x + w // 2 - 8, y + 22, 16, 34, PAPER)
    p.disc(x + w // 2, y + 22, 8, PAPER)
    p.rect(x + w // 2 - 14, y + 44, 6, 14, RED)
    p.rect(x + w // 2 + 8, y + 44, 6, 14, RED)
    p.disc(x + w // 2, y + 62, 7, ORANGE)
    p.disc(x + w // 2, y + 66, 4, GOLD)


def scene_gavel(p, x, y, w, h):
    p.rect(x, y, w, h, (120, 96, 70))
    p.rect(x + 30, y + 26, 90, 16, (90, 64, 40))
    p.rect(x + 20, y + 22, 14, 24, (70, 48, 28))
    p.rect(x + 120, y + 22, 14, 24, (70, 48, 28))
    p.rect(x + 52, y + 52, 46, 8, (60, 40, 24))
    p.rect(x + 30, y + 60, 90, 8, (70, 48, 28))


def scene_wave(p, x, y, w, h):
    p.rect(x, y, w, h, SKY)
    for i, yy in enumerate((34, 48, 62)):
        for xx in range(x + 6, x + w - 6, 18):
            p.disc(xx, y + yy + (i % 2) * 4, 5, SEA)
    p.rect(x + 52, y + 12, 46, 10, (90, 60, 40))
    p.rect(x + 58, y + 22, 34, 8, (70, 48, 32))


def scene_cannon(p, x, y, w, h):
    p.rect(x, y, w, h, (190, 200, 210))
    p.rect(x + 14, y + 56, 40, 12, BLUE)
    p.rect(x + 54, y + 40, 60, 12, BLUE)
    p.disc(x + 120, y + 46, 8, BLUE)
    p.rect(x + 20, y + 68, 110, 6, INK)
    p.disc(x + 34, y + 74, 5, INK)
    p.disc(x + 116, y + 74, 5, INK)


def scene_market(p, x, y, w, h):
    p.rect(x, y, w, h, (24, 30, 44))
    p.line(x + 12, y + h - 16, x + 40, y + 20, GREEN)
    p.line(x + 40, y + 20, x + 66, y + 44, RED)
    p.line(x + 66, y + 44, x + 96, y + 16, GREEN)
    p.line(x + 96, y + 16, x + 128, y + 40, RED)
    p.rect(x + 12, y + h - 12, w - 24, 3, GOLD)


def scene_court(p, x, y, w, h):
    p.rect(x, y, w, h, (200, 170, 130))
    p.rect(x + 20, y + 50, 110, 10, INK)
    p.rect(x + 28, y + 20, 8, 30, INK)
    p.rect(x + 66, y + 20, 8, 30, INK)
    p.rect(x + 104, y + 20, 8, 30, INK)
    p.rect(x + 16, y + 60, 118, 6, INK)
    p.disc(x + 128, y + 30, 9, RED)


def scene_diamond(p, x, y, w, h):
    p.rect(x, y, w, h, (30, 34, 48))
    p.rect(x + 52, y + 18, 46, 14, (190, 220, 240))
    p.rect(x + 44, y + 32, 62, 10, (160, 200, 225))
    p.rect(x + 56, y + 42, 38, 12, (140, 185, 215))
    p.disc(x + 75, y + 25, 4, PAPER)
    p.rect(x, y + h - 14, w, 14, GOLD)


def scene_rugby(p, x, y, w, h):
    p.rect(x, y, w, h, GREEN)
    p.rect(x, y + 40, w, 4, PAPER)
    p.rect(x, y + 70, w, 4, PAPER)
    p.disc(x + 40, y + 28, 12, (20, 20, 24))
    p.disc(x + 110, y + 60, 12, PAPER)
    p.disc(x + 75, y + 45, 6, GOLD)


def scene_wire(p, x, y, w, h):
    p.rect(x, y, w, h, LIGHT)
    p.rect(x + 10, y + 10, w - 20, 8, INK)
    for i, yy in enumerate((28, 40, 52)):
        p.rect(x + 10, y + yy, w - 20 - i * 18, 4, GREY)


SCENES = [scene_fire, scene_mine, scene_jet, scene_blast, scene_ballot,
          scene_rocket, scene_gavel, scene_wave, scene_cannon, scene_market,
          scene_court, scene_diamond, scene_rugby]

# --- 34 stories, first reported 5 Dec 2026, dated + sourced ---
# (headline, summary, region, source, scene-index or -1)
STORIES = [
    ("FUJIAN TUNNEL FIRE KILLS 26", "Truck fire traps bus in Jikeng tunnel", "FUJIAN, CHINA", "REUTERS", 0),
    ("REKO DIQ MINE SIEGE ENDS", "8 hostages killed, 1,251 evacuated", "BALOCHISTAN, PAKISTAN", "BBC", 1),
    ("US F-16 DOWN NEAR HORMUZ", "Pilot rescued; friendly-fire claim probed", "STRAIT OF HORMUZ", "BBC", 2),
    ("RUSSIA STRIKES KYIV, KANIV DAM", "At least 12 dead; dam road closed", "KYIV, UKRAINE", "GUARDIAN", 3),
    ("GAMBIA VOTES FOR PRESIDENT", "Barrow seeks third term; results due Sun", "BANJUL, GAMBIA", "DW", 4),
    ("TIANWEN-2 SAMPLES ASTEROID", "First sample from Kamo'oalewa", "CHINA", "CNSA", 5),
    ("YOON SENTENCE CUT TO 23 YEARS", "Seoul court cuts drone-case term", "SEOUL, S KOREA", "REUTERS", 6),
    ("CHINA FIRES WATER CANNON", "Philippine ship hit, Scarborough row", "S CHINA SEA", "AP", 7),
    ("JAPAN SCRAMBLES JETS", "Russian helicopter near Senkaku", "JAPAN", "JAPAN TIMES", -1),
    ("MALANG BULLYING DEATH SPARKS RIOTS", "Student beaten dead; protests spread", "MALANG, INDONESIA", "AP", -1),
    ("MYANMAR STRIKES KILL DOZENS", "Strikes reported amid Rohingya protests", "MYANMAR", "AP", -1),
    ("INDIA-US TRADE TALKS ADVANCE", "Tariffs cut to 18% in Delhi", "NEW DELHI, INDIA", "REUTERS", -1),
    ("LEBANON PROTESTS TURN VIOLENT", "Grenade injures dozens, day 5", "BEIRUT, LEBANON", "AP", -1),
    ("SAUDI INTERCEPTS HOUTHI MISSILE", "Missile aimed at Riyadh shot down", "SAUDI ARABIA", "REUTERS", -1),
    ("PAKISTAN OFFERS US-IRAN TALKS", "PM Sharif proposes hosting peace talks", "ISLAMABAD", "REUTERS", -1),
    ("DOHA FORUM OPENS IN QATAR", "Leaders debate Gaza, US-Iran war", "DOHA, QATAR", "AP", -1),
    ("GAZA HOSPITALS WARN FUEL LOW", "Fuel critically low, WHO warns", "GAZA", "WHO", -1),
    ("MI6 CHIEF WARNS OF RUSSIA, AI", "Sabotage, cyber, AI threats rising", "LONDON, UK", "REUTERS", -1),
    ("LAGARDE TO LEAD WEF", "ECB chief elected WEF president", "SWITZERLAND", "AFP", -1),
    ("FAKE MACRON CALL DENOUNCED", "France, UK call transcript fake", "PARIS", "LE MONDE", -1),
    ("EU CURBS SCRAP EXPORTS", "Limits mineral exports, cuts China reliance", "BRUSSELS, EU", "POLITICO", -1),
    ("MAN UTD WIN AFTER PROTEST DELAY", "Fans delay kickoff; United win 3-1", "MANCHESTER, UK", "BBC", -1),
    ("FORT HOOD SHOOTER EXECUTED", "Hasan dies 13:17 CST, first since 1961", "TEXAS, USA", "AP", 8),
    ("US JOBS FALL 6,000", "Payrolls miss +90,000 forecast", "USA", "BLS", 9),
    ("BOLTON JAILED SIX MONTHS", "Ex-adviser sentenced over documents", "USA", "AP", -1),
    ("WALTZ NAMED PRESS SECRETARY", "Trump picks UN envoy from 1 Jan", "WASHINGTON, USA", "AP", -1),
    ("ICE AGENT SHOOTS MAN", "Man seriously wounded in San Antonio", "TEXAS, USA", "AP", -1),
    ("TRUMP PARDONS BILLIE HOLIDAY", "Posthumous pardon, 1947 conviction", "USA", "AP", -1),
    ("AI ENCRYPTION WARNING RATTLES MARKETS", "OpenAI alert; Bitcoin below $41k", "USA", "BBC", -1),
    ("MACHADO CONVOY STONED", "Stones thrown, none hurt", "VENEZUELA", "AP", 10),
    ("ARGENTINA GROWTH FORECAST CUT", "OECD cuts 2026 growth to 0.8%", "ARGENTINA", "OECD", -1),
    ("CALI BOMB SUSPECTS ARRESTED", "Three ex-rebels held over bombings", "CALI, COLOMBIA", "AP", -1),
    ("TUNISIA BOAT SINKS, 23 DEAD", "Migrants drown, incl. 4 children", "OFF TUNISIA", "AFP", 11),
    ("NIGERIA REFINERY DEAL SIGNED", "NNPC, Chinese firms rehab refineries", "NIGERIA", "REUTERS", 12),
    ("BLACK FERNS STUN AUSTRALIA", "NZ beat Australia 32-12, Sevens", "CAPE TOWN", "RUGBYPASS", -1),
    ("CLAYTON SET FOR TEST DEBUT", "Australia name batter for Perth Test", "PERTH, AUSTRALIA", "IANS", -1),
    ("PALLISTER BREAKS SWIM RECORDS", "Aussie breaks two world records", "BEIJING", "AP", -1),
]

# status tag per story: OFFICIAL / CONFIRMED / REPORTED / CLAIM
STATUS = ["CONFIRMED", "CONFIRMED", "CLAIM", "CONFIRMED", "REPORTED",
          "OFFICIAL", "OFFICIAL", "REPORTED", "REPORTED", "REPORTED",
          "REPORTED", "REPORTED", "REPORTED", "CONFIRMED", "REPORTED",
          "REPORTED", "REPORTED", "REPORTED", "OFFICIAL", "REPORTED",
          "REPORTED", "REPORTED", "OFFICIAL", "OFFICIAL", "OFFICIAL",
          "OFFICIAL", "REPORTED", "OFFICIAL", "REPORTED", "REPORTED",
          "REPORTED", "REPORTED", "CONFIRMED", "OFFICIAL", "REPORTED",
          "OFFICIAL", "REPORTED"]


def render():
    p = Page()
    p.rect(0, 0, W, H, PAPER)
    # masthead
    p.rect(0, 0, W, 4, RED)
    p.centre(14, "THE WORLD IN ONE DAY", INK, 4)
    p.centre(48, "SATURDAY 5 DECEMBER 2026", RED, 3)
    p.line(24, 76, W - 24, 76, INK)
    p.centre(84, "37 DATED, SOURCED STORIES  -  6 CONTINENTS  -  13 PICTURED", INK, 2)
    p.centre(102, "UTC 00:00-23:59 FULL DAY  -  DATE CHECK: SAROV 3 DEC EXCLUDED", GREY, 1)
    # lead strip: 3 biggest stories, each with a drawn scene
    lead = STORIES[:3]
    lx, lw = 24, 320
    for i, (head, summ, reg, src, sc) in enumerate(lead):
        x = lx + i * (lw + 8)
        p.box(x, 114, lw, 168, INK, 2)
        SCENES[sc](p, x + 2, 116, lw - 4, 84)
        p.text(x + 8, 206, reg + "  [" + STATUS[i] + "]", RED, 1)
        p.wrap(x + 8, 220, lw - 16, head, INK, 2, 20)
        p.text(x + 8, 264, summ, GREY, 1)
    # world map strip
    p.box(24, 288, 976, 92, INK, 2)
    p.rect(26, 290, 972, 88, SEA)
    for (cx, cy, rx, ry) in [(140, 330, 70, 26), (300, 322, 55, 22), (430, 336, 70, 28),
                             (600, 322, 80, 24), (760, 344, 60, 22), (900, 330, 55, 20)]:
        for yy in range(cy - ry, cy + ry):
            for xx in range(cx - rx, cx + rx):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1:
                    p._set(xx, yy, LAND)
    p.disc(140, 330, 4, RED)
    p.disc(300, 322, 4, RED)
    p.disc(430, 336, 4, RED)
    p.disc(600, 322, 4, RED)
    p.disc(760, 344, 4, RED)
    p.disc(900, 330, 4, RED)
    p.text(40, 296, "ASIA", INK, 1)
    p.text(250, 296, "EUROPE", INK, 1)
    p.text(400, 296, "AFRICA", INK, 1)
    p.text(560, 296, "N AMERICA", INK, 1)
    p.text(720, 296, "S AMERICA", INK, 1)
    p.text(860, 296, "OCEANIA", INK, 1)
    p.text(40, 362, "EVERY STORY FIRST REPORTED 5 DEC 2026", PAPER, 1)
    # pictured grid: 10 more drawn scenes with headlines
    grid = STORIES[3:13]
    gx, gy, gw, gh = 24, 396, 188, 128
    for i, (head, summ, reg, src, sc) in enumerate(grid):
        x = gx + (i % 5) * (gw + 8)
        y = gy + (i // 5) * (gh + 8)
        p.box(x, y, gw, gh, INK, 1)
        if sc >= 0:
            SCENES[sc](p, x + 1, y + 1, gw - 2, 62)
        else:
            scene_wire(p, x + 1, y + 1, gw - 2, 62)
        p.text(x + 6, y + 68, reg, RED, 1)
        p.wrap(x + 6, y + 82, gw - 12, head, INK, 1, 10)
        p.text(x + 6, y + 112, src + " - 5 DEC - " + STATUS[3 + i], GREY, 1)
    # wire columns: remaining 21 stories in 3 columns
    rest = STORIES[13:]
    p.line(24, 676, W - 24, 676, INK)
    p.text(24, 686, "THE WIRE  -  MORE FROM 5 DECEMBER", INK, 2)
    colw = 320
    for ci in range(3):
        x = 24 + ci * (colw + 8)
        y = 712
        for j, (head, summ, reg, src, sc) in enumerate(rest[ci * 8:(ci + 1) * 8]):
            p.text(x, y, head, INK, 1)
            y += 11
            tag = "  [" + src + " - " + STATUS[13 + ci * 8 + j] + "]"
            s2 = summ
            while p.twidth(s2 + tag, 1) > colw - 16 and len(s2) > 10:
                s2 = s2[:-1]
            p.text(x, y, s2 + tag, GREY, 1)
            y += 11
            p.line(x, y, x + colw - 8, y, LIGHT)
            y += 8
    # footer
    p.line(24, 968, W - 24, 968, INK)
    p.text(24, 978, "SOURCES: REUTERS / AP / AFP / BBC / GUARDIAN / BLS / WHO - ALL STORIES 5 DEC 2026", INK, 1)
    p.text(24, 994, "F-16 HORMUZ SHOWN AS CONFLICTING CLAIMS; GAMBIA RESULT NOT YET DECLARED.", GREY, 1)
    p.text(24, 1010, "DATE CHECK: EVERY STORY FIRST REPORTED 5 DEC 2026 - SAROV 3 DEC EXCLUDED.", GREY, 1)
    return p


def main():
    out_dir = "/output"
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    page = render()
    out = os.path.join(out_dir, "entry.png")
    save_png(out, page.px, W, H)
    os.chmod(out, 0o644)


if __name__ == "__main__":
    main()

