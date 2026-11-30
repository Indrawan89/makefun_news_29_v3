#!/usr/bin/env python3
"""news-image-20261129 variant 3: region-grid poster.

Renders THE WORLD TODAY for Sunday 29 November 2026: 41 stories in a
10-region grid, a lead feature, a dotted world map with numbered pins,
a UTC timeline and a footer date-check audit. Pure Python 3 stdlib:
own 5x7 bitmap font, own drawing primitives, own PNG encoder.
Deterministic: same bytes on every run.
"""
import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, written for this poster. Rows are 5-bit strings.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "~": ("00000", "00000", "00000", "01101", "10010", "00000", "00000"),
}


def text_width(text, scale):
    """Pixel width of text at the given integer scale."""
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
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
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color):
        for xx in range(x, x + w):
            self.set(xx, y, color)

    def vline(self, x, y, h, color):
        for yy in range(y, y + h):
            self.set(x, yy, color)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color):
        for a in range(360):
            import math
            x = cx + int(round(r * math.cos(math.radians(a))))
            y = cy + int(round(r * math.sin(math.radians(a))))
            self.set(x, y, color)

    def text(self, x, y, s, scale, color):
        """Draw text; returns the x just past the last glyph."""
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 6 * scale
                continue
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, x0, x1, y, s, scale, color):
        w = text_width(s, scale)
        self.text(x0 + (x1 - x0 - w) // 2, y, s, scale, color)


# ---------------------------------------------------------------- PNG
def png_bytes(canvas):
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- palette
PAPER = bytes((247, 243, 232))
INK = bytes((26, 26, 26))
NAVY = bytes((20, 38, 74))
RED = bytes((156, 43, 46))
WHITE = bytes((255, 255, 255))
GREY = bytes((90, 90, 86))
LIGHT = bytes((232, 226, 210))
MIDGREY = bytes((120, 116, 108))
MAPDOT = bytes((40, 62, 92))
GOLD = bytes((176, 124, 24))

REGION_COLORS = [
    bytes((156, 43, 46)),    # 1 Middle East
    bytes((31, 78, 121)),    # 2 Ukraine & E Europe
    bytes((39, 103, 73)),    # 3 Western Europe
    bytes((151, 90, 22)),    # 4 Africa
    bytes((109, 40, 217)),   # 5 South Asia
    bytes((176, 58, 91)),    # 6 East Asia
    bytes((14, 116, 144)),   # 7 SE Asia & Oceania
    bytes((51, 65, 85)),     # 8 North America
    bytes((194, 65, 12)),    # 9 Latin America
    bytes((190, 24, 93)),    # 10 Global
]

# ---------------------------------------------------------------- data
# Every story happened or was first reported on Sunday 29 Nov 2026.
# Titles fit one line at scale 2 inside a grid cell; summaries fit one
# line at scale 1. Counts are asserted in main() before rendering.
LEAD_TITLE = ["PAKISTAN SENDS TROOPS TO SAUDI ARABIA",
              "AS HOUTHI ATTACKS CONTINUE"]
LEAD_BODY = ("Pakistan's military said Sunday it will send troops to help "
             "defend the kingdom against Houthi attacks - the first "
             "deployment under the defence pact signed with Saudi Arabia "
             "and Turkey in August. No troop numbers, timing or duration "
             "were given. Houthi envoys offered a ceasefire via Oman.")

REGIONS = [
    ("MIDDLE EAST", [
        ("IRAN: TWO TANKERS HIT MINES IN HORMUZ",
         "US blockade continues; Tehran warns ships off unauthorised routes"),
        ("ISRAEL APPROVES PILOT GAZA FORCE",
         "Stabilisation force to deploy under US plan; Hamas disarmament next"),
        ("EISENKOT ENDS TALKS WITH NETANYAHU",
         "Ex-army chief rejects rotating premiership offer; no new talks set"),
        ("IRAN RIAL HITS RECORD LOW",
         "Dollar passes 3m rials; central bank says it is ready to intervene"),
    ]),
    ("UKRAINE & E. EUROPE", [
        ("RUSSIAN STRIKES KILL 10 IN UKRAINE",
         "Girl, 14, pulled alive from rubble in Zaporizhzhia"),
        ("ZELENSKYY OPEN TO FRONT-LINE TRUCE",
         "Says he is ready for a ceasefire along the front; Putin wants more"),
        ("TBILISI RALLIES FOR EU PATH",
         "Tens of thousands march on EU-bid halt anniversary"),
        ("ESTONIA TO SHUT LAST RUSSIA BUS LINK",
         "Crossing closes Dec 1; queues form at Narva as families split"),
    ]),
    ("WESTERN EUROPE", [
        ("SPAIN'S RIGHT WINS MAJORITY",
         "PP 133, Socialists 115, Vox 52; Sanchez concedes after 'sad night'"),
        ("SWISS EASE ARMS EXPORTS, BAN FIREWORKS",
         "Voters back sales to 36 Western states and a ban on loud fireworks"),
        ("BELGIUM HALTS GOOGLE AI DATA CENTRE",
         "Court calls construction illegal as backlash over data centres grows"),
        ("TIRANA PROTESTS TURN VIOLENT AGAIN",
         "Students clash with police for a second day; 30 hurt, 3 arrested"),
    ]),
    ("AFRICA", [
        ("SUDAN DRONE STRIKES KILL 14",
         "Civilians killed in West Kordofan; army drones blamed by monitors"),
        ("UGANDA TRIALS MRNA EBOLA VACCINE",
         "First African trial of a vaccine against the Bundibugyo strain"),
        ("DANGOTE REFINERY PLANS HUGE IPO",
         "Listing could value it near $47bn, Africa's biggest market debut"),
        ("MASHABA ELECTED JOHANNESBURG MAYOR",
         "Wins in a deal with the ANC after years of unstable coalitions"),
    ]),
    ("SOUTH ASIA", [
        ("KUNAR BLAST TOLL: 10 PUPILS DEAD",
         "110 wounded at school near explosives depot; negligence blamed"),
        ("TWO DEAD IN BANGLADESH CLASHES",
         "Awami League men killed ahead of ex-PM Hasina's promised return"),
        ("11 MINERS ABDUCTED, KILLED IN PAKISTAN",
         "Gunmen seize coal miners in Kohlu, Balochistan; no claim made"),
        ("PAKISTAN ASTRONAUT RETURNS FROM SPACE",
         "Second Pakistani in space lands after flying on a Chinese mission"),
    ]),
    ("EAST ASIA", [
        ("TAIWAN: DPP GAINS, KMT HOLDS TAIPEI",
         "Voters also end the nuclear-free policy in a referendum"),
        ("CHINA: REUNIFICATION CAN'T BE STOPPED",
         "Beijing responds to Taiwan vote; Taipei urges dialogue"),
        ("JAPAN BIRTHS RISE AFTER 11 YEARS",
         "First rise in over a decade; more 2024 marriages seen behind it"),
        ("SIGNS KIM MAY VISIT CHINA IN DECEMBER",
         "Seoul says a trip is possible but unconfirmed; timing unclear"),
    ]),
    ("SE ASIA & OCEANIA", [
        ("MYANMAR STRIKES KILL 60, HIT WEDDING",
         "Raids over days hit a wedding, market and school, monitors say"),
        ("DUTERTE ICC TRIAL OPENS MONDAY",
         "Ex-president, 81, faces crimes-against-humanity charges"),
        ("BOY RESCUED FROM 30M BOREHOLE",
         "Twelve-year-old freed after three hours trapped in Indonesia"),
        ("LAOS LEAVES POOREST-NATIONS LIST",
         "Graduates from UN least-developed category after long campaign"),
    ]),
    ("NORTH AMERICA", [
        ("OPENAI COUNTERSUES APPLE",
         "Accuses Apple of stealing trade secrets via an ex-employee"),
        ("SPACEX DENIES IRAN USED STARLINK",
         "Calls Washington Post report 'patently false'; demands retraction"),
        ("US BUILDS 10% OF POWER LINES NEEDED",
         "Grid build lags AI and data-centre demand, study warns"),
        ("HACKERS REACH US AIR FORCE CLOUD",
         "Military says Cloud One platform secured; hack not denied"),
    ]),
    ("LATIN AMERICA", [
        ("EL NINO FLOODS HIT PERU, ECUADOR",
         "34 dead in Ecuador since late August; more rain forecast"),
        ("HONDURAS BUS CRASH KILLS NINE",
         "Bus falls into ravine near Siguatepeque; 28 hurt"),
        ("COSTA RICA BARS UN RAPPORTEUR",
         "Albanese held at airport, now in Mexico; rights groups object"),
        ("PALMEIRAS WIN COPA LIBERTADORES",
         "Beat Estudiantes 1-0 for a fourth South American crown"),
    ]),
    ("GLOBAL: MARKETS, TECH & SPORT", [
        ("STOCKS RALLY; OIL FAR BELOW HIGHS",
         "Shanghai +3.73%, S&P +1.6%; Brent $90.84, down 21% on month"),
        ("WEBB FINDS NEAR-PRISTINE GALAXY",
         "Light from 13bn years ago offers clues to the first stars"),
        ("ITALY WIN DAVIS CUP AGAIN",
         "Beat Spain 2-1 in Bologna for a fourth straight title"),
        ("ANTONELLI WINS QATAR GRAND PRIX",
         "Beat teammate Russell in Lusail; offered him the win"),
    ]),
]

# Dotted world map: land spans per row, 64 columns x 32 rows.
# Row 0 is far-north (lat ~75N); hand-drawn equirectangular outline.
LAND = [
    [(2, 4), (9, 15), (22, 26), (33, 56)],
    [(2, 7), (8, 20), (21, 27), (30, 33), (34, 58)],
    [(3, 7), (9, 21), (22, 26), (29, 29), (31, 34), (35, 60)],
    [(5, 8), (9, 22), (23, 25), (31, 31), (32, 36), (37, 61)],
    [(9, 21), (31, 32), (33, 39), (40, 62)],
    [(9, 20), (32, 40), (41, 62)],
    [(10, 20), (31, 40), (41, 62)],
    [(10, 20), (31, 39), (41, 61)],
    [(10, 20), (31, 38), (39, 60)],
    [(11, 20), (29, 43), (44, 58)],
    [(12, 19), (29, 40), (41, 44), (45, 56)],
    [(13, 17), (29, 41), (42, 44), (46, 50), (51, 55)],
    [(13, 16), (29, 41), (42, 44), (47, 49), (50, 54)],
    [(14, 17), (30, 41), (42, 43), (47, 48), (49, 53)],
    [(15, 17), (30, 40), (47, 48), (49, 52)],
    [(18, 24), (31, 40), (49, 51)],
    [(18, 25), (32, 39), (49, 54)],
    [(18, 25), (32, 38), (49, 56)],
    [(19, 25), (33, 38), (50, 56)],
    [(19, 25), (33, 37), (51, 55), (53, 58)],
    [(19, 24), (33, 36), (52, 59)],
    [(19, 24), (33, 36), (52, 59)],
    [(19, 23), (33, 35), (52, 58)],
    [(19, 23), (33, 35), (52, 58)],
    [(19, 22), (34, 35), (53, 57), (62, 62)],
    [(19, 22), (54, 56), (62, 63)],
    [(19, 21), (62, 63)],
    [(19, 21)],
    [(19, 20)],
    [(19, 20)],
    [(19, 19)],
    [],
]

# (lon, lat) of the numbered pins, one per region, in region order.
PINS = [
    (47, 25),    # 1 Riyadh - Middle East
    (31, 50),    # 2 Kyiv - Ukraine & E Europe
    (-4, 40),    # 3 Madrid - Western Europe
    (32, 16),    # 4 Khartoum - Africa
    (71, 35),    # 5 Kunar - South Asia
    (121, 25),   # 6 Taipei - East Asia
    (96, 17),    # 7 Yangon - SE Asia & Oceania
    (-77, 39),   # 8 Washington - North America
    (-80, -2),   # 9 Guayaquil - Latin America
    (0, 51),     # 10 London - Global
]

TIMELINE = [
    ("~12:00 UTC", "SWISS VOTE: ARMS EXPORTS EASED"),
    ("14:25 UTC", "PAKISTAN: TROOPS TO SAUDI ARABIA (AP)"),
    ("~15:30 UTC", "QATAR GP: ANTONELLI WINS"),
    ("~21:00 UTC", "SPAIN: RIGHT WINS, SANCHEZ CONCEDES"),
]

AUDIT = ("DATE CHECK: 41/41 STORIES HAPPENED OR WERE FIRST REPORTED ON "
         "SUNDAY 29 NOVEMBER 2026. REJECTED ON DATE GROUNDS (14): MACY'S "
         "PARADE 28 NOV; FRANCE RECESSION 27 NOV; SHAKAHOLA VERDICT 27 NOV; "
         "CPTPP TALKS 28 NOV; PALESTINE ELECTION CALL 28 NOV; ITALY-UKRAINE "
         "LIBYA ROW 28 NOV; SAAB RADAR ORDER 28 NOV; UKRAINE REFINERY "
         "STRIKES 28 NOV; LA QUAKE 28 NOV; FALKLANDS RULING 28 NOV; UNITED "
         "FIDELITY CLOSURE 27 NOV; VICTORIA RESULT 28 NOV; BINANCE HACK "
         "28 NOV; RUSSIA 1,246-DRONE CLAIM 28 NOV.")
SOURCES = ("SOURCES: AP, REUTERS, BBC, THE GUARDIAN, AL JAZEERA, AFP, PBS, "
           "FRANCE 24, YONHAP, SCMP, NPR. NEWS-IMAGE-20261129.")


# ---------------------------------------------------------------- layout
def render():
    total = 1 + sum(len(stories) for _, stories in REGIONS)
    assert total == 41, "story count %d != 41" % total
    assert len(REGIONS) == 10, "region count != 10"
    cell_inner = 504 - 16
    for name, stories in REGIONS:
        assert len(stories) == 4, "%s has %d stories" % (name, len(stories))
        for title, summary in stories:
            assert text_width(title, 2) <= cell_inner, "title too wide: %s" % title
            assert text_width(summary, 1) <= cell_inner, "summary too wide: %s" % summary
    for line in LEAD_TITLE:
        assert text_width(line, 3) <= 960, "lead line too wide: %s" % line

    c = Canvas(W, H, PAPER)

    # ---- masthead
    c.rect(0, 0, W, 58, NAVY)
    c.text(16, 12, "THE WORLD TODAY", 4, WHITE)
    c.text(16, 40, "SUNDAY 29 NOVEMBER 2026", 2, GOLD)
    right = "41 STORIES  -  10 REGIONS"
    c.text(W - 16 - text_width(right, 2), 14, right, 2, WHITE)
    c.text(W - 16 - text_width("ONE DAY, THE WHOLE WORLD", 1), 40,
           "ONE DAY, THE WHOLE WORLD", 1, WHITE)

    # ---- lead feature
    ly = 62
    c.rect(8, ly, W - 16, 118, WHITE)
    c.rect(8, ly, W - 16, 118, INK)  # placeholder overwritten below
    c.rect(9, ly + 1, W - 18, 116, WHITE)
    c.rect(16, ly + 10, text_width("LEAD", 2) + 16, 18, RED)
    c.text(24, ly + 13, "LEAD", 2, WHITE)
    c.text(16, ly + 34, LEAD_TITLE[0], 3, INK)
    c.text(16, ly + 60, LEAD_TITLE[1], 3, RED)
    body = wrap_text(LEAD_BODY, 992, 1)
    assert len(body) <= 2, "lead body wraps to %d lines" % len(body)
    for i, line in enumerate(body):
        c.text(16, ly + 90 + i * 11, line, 1, INK)

    # ---- region grid: 2 cols x 5 rows
    gx, gy = 8, 184
    cw, chh, gap = 504, 124, 8
    for idx, (name, stories) in enumerate(REGIONS):
        col, row = idx % 2, idx // 2
        x = gx + col * (cw + gap)
        y = gy + row * (chh + 6)
        color = REGION_COLORS[idx]
        c.rect(x, y, cw, chh, WHITE)
        c.rect(x, y, cw, 18, color)
        c.text(x + 8, y + 3, "%d  %s" % (idx + 1, name), 2, WHITE)
        cnt = "4 STORIES"
        c.text(x + cw - 8 - text_width(cnt, 1), y + 5, cnt, 1, WHITE)
        for j, (title, summary) in enumerate(stories):
            sy = y + 24 + j * 25
            c.text(x + 8, sy, title, 2, INK)
            c.text(x + 8, sy + 15, summary, 1, GREY)

    # ---- map band
    my = 832
    c.rect(8, my, W - 16, 104, WHITE)
    c.text(16, my + 6, "WHERE IT HAPPENED", 2, NAVY)
    mx, mw, mh = 16, 620, 76
    my0 = my + 22
    # Dots on even rows only: 16 dotted rows over 76 px, so the dots
    # stay dots instead of merging into vertical streaks.
    for r, spans in enumerate(LAND):
        if r % 2:
            continue
        cy = my0 + int((r // 2 + 0.5) * mh / 16)
        for a, b in spans:
            for col in range(a, b + 1):
                cx = mx + int((col + 0.5) * mw / 64)
                c.rect(cx - 1, cy - 1, 3, 3, MAPDOT)
    for i, (lon, lat) in enumerate(PINS):
        px = mx + int((lon + 180) / 360 * mw)
        py = my0 + int((75 - lat) / 135 * mh)
        c.disc(px, py, 7, RED)
        c.ring(px, py, 7, WHITE)
        num = str(i + 1)
        c.text(px - text_width(num, 1) // 2, py - 3, num, 1, WHITE)

    # ---- timeline panel (right of map)
    tx = 656
    c.vline(tx - 8, my + 8, 88, LIGHT)
    c.text(tx, my + 6, "THE DAY IN UTC", 2, NAVY)
    for i, (t, ev) in enumerate(TIMELINE):
        yy = my + 28 + i * 13
        c.text(tx, yy, t, 1, RED)
        c.text(tx + 78, yy, ev, 1, INK)
    c.text(tx, my + 84, "AT A GLANCE: 41 STORIES - 10 REGIONS", 1, GREY)

    # ---- footer: date-check audit + sources
    fy = 944
    c.rect(0, fy - 4, W, 2, NAVY)
    lines = wrap_text(AUDIT, 992, 1)
    assert len(lines) <= 5, "audit wraps to %d lines" % len(lines)
    for i, line in enumerate(lines):
        c.text(16, fy + 4 + i * 11, line, 1, INK)
    c.text(16, fy + 4 + len(lines) * 11 + 4, SOURCES, 1, GREY)
    return c


def main():
    canvas = render()
    data = png_bytes(canvas)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(
        os.path.abspath(__file__))
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s" % path)
    print("bytes: %d" % len(data))
    print("sha256: %s" % hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
