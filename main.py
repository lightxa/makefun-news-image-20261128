"""news-image-20261128: one front page summing up Saturday 28 November 2026.

Draws a dense 1024x1024 newspaper front page with pure stdlib Python:
no network, no fonts on disk, no third-party code. The picture is built
from a small 5x7 bitmap font (glyphs stored as 7 five-bit rows) and flat
vector shapes, with a light deterministic paper grain so the page reads
as a printed front page, then encoded as PNG with zlib. Fully
deterministic: the same bytes on every run.

Stories used (all verified as happening or first reported on 28 Nov 2026):
 1. Kunar, Afghanistan: blast at a mining-explosives depot beside a
    middle school in Asadabad kills 7 students, injures up to 99.
 2. Russia-Ukraine: record drone night. Russia says 1,246 Ukrainian
    drones shot down, 400+ toward Moscow (record claim, unverified);
    Ukraine says Russia launched 162, 141 downed or suppressed; Kyiv
    proposes a Black Sea ceasefire for food exports, Moscow silent.
 3. Saudi Arabia: Houthi cruise missile aimed at Riyadh intercepted;
    third weapon type fired at the kingdom in 72 hours.
 4. Gaza: Israeli strike kills two MSF staff outside a Gaza City
    clinic late Friday; MSF staff killed in Gaza now 17.
 5. Victoria, Australia: conservatives win a landslide state election,
    ending 12 years of Labor; Carroll concedes to Wilson.
 6. Taiwan: local elections in 22 cities and counties plus a
    referendum on reversing the nuclear-free policy, as China sends
    33 warplanes and 8 warships around the island.
 7. Germany: Bundestag passes a record 556 billion euro budget for
    2027, 317 to 260, with 210.4 billion euro in new borrowing.
 8. Kenya: Mombasa court finds cult leader Paul Mackenzie guilty of
    the manslaughter of 123 followers in the Shakahola fasting deaths.
Also today: Spain votes Sunday in a snap election (PP ahead in final
polls); a Peruvian military helicopter crashes in the VRAEM valley,
killing 8; Uganda begins Africa's first mRNA Ebola vaccine trial
(Bundibugyo strain); US forces disable the ship Pacific Archer in
the Gulf of Oman.
12 stories, 9 regions: Central Asia, East Asia, Eastern Europe,
Western Europe, Middle East, Oceania, Africa, South America,
North America.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (24, 24, 22)
RED = (176, 32, 32)
DARKRED = (128, 20, 20)
BLUE = (31, 78, 121)
SKY = (38, 68, 110)
GOLD = (214, 158, 46)
GREY = (110, 108, 100)
LIGHT = (232, 226, 212)
WHITE = (255, 255, 255)
GREEN = (46, 110, 64)

# ------------------------------------------------------------------ font
# Glyphs: 5 columns x 7 rows. Each row is an int; bit 4 is the leftmost
# pixel, bit 0 the rightmost. Uppercase only (front-page style).
def _g(*rows):
    return tuple(int(r, 2) for r in rows)

FONT = {
    "A": _g("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": _g("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": _g("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": _g("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": _g("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": _g("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": _g("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": _g("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": _g("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": _g("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": _g("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": _g("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": _g("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": _g("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": _g("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": _g("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": _g("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": _g("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": _g("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": _g("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": _g("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": _g("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": _g("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": _g("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": _g("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": _g("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": _g("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": _g("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": _g("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": _g("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": _g("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": _g("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": _g("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": _g("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": _g("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": _g("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": _g("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": _g("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": _g("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": _g("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": _g("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": _g("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": _g("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": _g("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": _g("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": _g("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": _g("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": _g("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "?": _g("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "!": _g("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "&": _g("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "\u2022": _g("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
}

# ------------------------------------------------------------------ canvas
# Pixel buffer: bytearray of RGB triples, row-major.
buf = bytearray(W * H * 3)


def _hash(x, y):
    # Deterministic integer hash for the paper grain.
    v = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    v ^= v >> 13
    v = (v * 1274126177) & 0xFFFFFFFF
    v ^= v >> 16
    return v


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = color


def rect(x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            buf[i], buf[i + 1], buf[i + 2] = color


def hline(x, y, w, color):
    rect(x, y, w, 1, color)


def vline(x, y, h, color):
    rect(x, y, 1, h, color)


def line(x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def disc(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                px(xx, yy, color)


def tri(x0, y0, x1, y1, x2, y2, color):
    # Filled triangle by scanlines.
    ys = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = ys
    def edge(xa, ya, xb, yb, y):
        if yb == ya:
            return xa
        return xa + (xb - xa) * (y - ya) / (yb - ya)
    for y in range(ay, cy + 1):
        if y < by:
            xa = edge(ax, ay, bx, by, y)
            xb = edge(ax, ay, cx, cy, y)
        else:
            xa = edge(bx, by, cx, cy, y)
            xb = edge(ax, ay, cx, cy, y)
        for x in range(int(min(xa, xb)), int(max(xa, xb)) + 1):
            px(x, y, color)


# ------------------------------------------------------------------ text
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color):
    cx = x
    for ch in s:
        glyph = FONT.get(ch.upper(), FONT["?"])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def text_center(y, s, scale, color):
    draw_text((W - text_w(s, scale)) // 2, y, s, scale, color)


def wrap(s, max_chars):
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(x, y, s, scale, color, max_chars, leading=None, max_lines=None):
    if leading is None:
        leading = 9 * scale
    lines = wrap(s, max_chars)
    if max_lines is not None:
        lines = lines[:max_lines]
    for ln in lines:
        draw_text(x, y, ln, scale, color)
        y += leading
    return y


# ------------------------------------------------------------------ PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += _chunk(b"IHDR", ihdr)
    data += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    data += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)


# ------------------------------------------------------------------ scenes
def burst(cx, cy, r, core, mid, tip):
    # Starburst: radiating spikes with a bright core.
    import math
    for k in range(16):
        a = k * math.pi / 8
        a2 = a + math.pi / 16
        tri(cx, cy,
            cx + int(r * math.cos(a)), cy + int(r * math.sin(a)),
            cx + int(r * 0.45 * math.cos(a2)), cy + int(r * 0.45 * math.sin(a2)),
            tip)
    disc(cx, cy, int(r * 0.42), mid)
    disc(cx, cy, int(r * 0.22), core)


def draw_school_scene(x, y, w, h):
    # Asadabad school beside the depot: dusk sky, schoolhouse, blast.
    rect(x, y, w, h, (233, 214, 178))
    rect(x, y + h - 46, w, 46, (168, 140, 96))
    rect(x, y + h - 46, w, 3, (120, 96, 62))
    # school building
    bx, by, bw, bh = x + 24, y + h - 132, 150, 86
    rect(bx, by, bw, bh, (250, 244, 228))
    tri(bx - 8, by, bx + bw // 2, by - 34, bx + bw + 8, by, (176, 32, 32))
    rect(bx, by, bw, 4, INK)
    for wx in range(4):
        rect(bx + 14 + wx * 34, by + 16, 20, 22, (31, 78, 121))
    rect(bx + bw // 2 - 13, by + 52, 26, 34, (90, 60, 30))
    # depot shed, small, right of school
    rect(x + w - 96, y + h - 108, 72, 62, (140, 120, 84))
    tri(x + w - 102, y + h - 108, x + w - 60, y + h - 132, x + w - 18, y + h - 108,
         (90, 70, 50))
    # blast above the depot
    burst(x + w - 60, y + 62, 58, (255, 226, 120), (240, 140, 40), (214, 90, 30))
    burst(x + w - 118, y + 92, 30, (255, 226, 120), (240, 140, 40), (214, 90, 30))
    # smoke puffs
    for sx, sy, sr in ((x + 90, y + 46, 18), (x + 130, y + 30, 24),
                       (x + 178, y + 48, 16), (x + w - 150, y + 34, 20)):
        disc(sx, sy, sr, (120, 116, 108))
        disc(sx + 8, sy - 6, sr - 6, (140, 136, 128))
    # ground line and border
    rect(x, y, w, 3, INK)
    rect(x, y + h - 3, w, 3, INK)
    rect(x, y, 3, h, INK)
    rect(x + w - 3, y, 3, h, INK)


def draw_drone(cx, cy, s, color):
    # Small quadcopter silhouette.
    rect(cx - 3 * s, cy - s, 6 * s, 2 * s, color)
    rect(cx - 6 * s, cy - 2 * s, 2 * s, s, color)
    rect(cx + 4 * s, cy - 2 * s, 2 * s, s, color)
    rect(cx - 6 * s, cy + s, 2 * s, s, color)
    rect(cx + 4 * s, cy + s, 2 * s, s, color)
    line(cx - 7 * s, cy - 3 * s, cx - 3 * s, cy - 3 * s, color)
    line(cx + 3 * s, cy - 3 * s, cx + 7 * s, cy - 3 * s, color)
    line(cx - 7 * s, cy + 2 * s, cx - 3 * s, cy + 2 * s, color)
    line(cx + 3 * s, cy + 2 * s, cx + 7 * s, cy + 2 * s, color)


def draw_drone_scene(x, y, w, h):
    # Night sky over a city, drones crossing it.
    rect(x, y, w, h, SKY)
    rect(x, y + h - 34, w, 34, (20, 30, 48))
    for bx in range(6):
        bh = 14 + (bx * 7) % 18
        rect(x + 8 + bx * 44, y + h - 34 - bh, 30, bh, (16, 24, 40))
        for wy in range(0, bh - 6, 8):
            rect(x + 14 + bx * 44, y + h - 30 - wy, 4, 4, GOLD)
    # stars
    for sx, sy in ((30, 18), (90, 34), (150, 14), (210, 30), (250, 16), (60, 60),
                   (180, 56), (240, 52), (120, 70)):
        px(x + sx, y + sy, GOLD)
        px(x + sx + 1, y + sy, GOLD)
    # dashed flight paths
    for d in range(0, w - 20, 14):
        px(x + d, y + 96, (255, 226, 120))
        px(x + d + 1, y + 96, (255, 226, 120))
    for d in range(0, w - 20, 14):
        px(x + w - d, y + 104, (255, 226, 120))
        px(x + w - d - 1, y + 104, (255, 226, 120))
    draw_drone(x + 70, y + 92, 3, (10, 14, 22))
    draw_drone(x + 180, y + 100, 4, (10, 14, 22))
    draw_drone(x + 245, y + 66, 2, (10, 14, 22))
    # interception flashes
    burst(x + 130, y + 92, 14, (255, 226, 120), (240, 140, 40), (214, 90, 30))
    burst(x + 215, y + 104, 11, (255, 226, 120), (240, 140, 40), (214, 90, 30))
    rect(x, y, w, 3, INK)
    rect(x, y + h - 3, w, 3, INK)
    rect(x, y, 3, h, INK)
    rect(x + w - 3, y, 3, h, INK)


# ------------------------------------------------------------------ layout
MX = 24
CW = W - 2 * MX


def grain():
    # Light deterministic paper grain on the whole page.
    for y in range(H):
        for x in range(W):
            d = (_hash(x, y) % 5) - 2
            if d:
                i = (y * W + x) * 3
                for c in range(3):
                    v = buf[i + c] + d
                    buf[i + c] = 0 if v < 0 else (255 if v > 255 else v)


def card(x, y, w, h, kicker, headline, body):
    rect(x, y, w, h, (255, 253, 247))
    rect(x, y, w, 2, RED)
    rect(x, y + h - 1, w, 1, GREY)
    tx = x + 10
    ty = y + 10
    draw_text(tx, ty, kicker, 2, RED)
    ty += 18
    ty = para(tx, ty, headline, 2, INK, (w - 20) // 12, leading=17,
              max_lines=2)
    ty += 2
    para(tx, ty, body, 2, (58, 56, 50), (w - 20) // 12, leading=16,
         max_lines=5)


def build():
    rect(0, 0, W, H, PAPER)
    # Masthead
    text_center(14, "THE WORLD IN ONE DAY", 5, INK)
    hline(MX, 58, CW, INK)
    hline(MX, 61, CW, INK)
    # Date band: the day, large and unmistakable.
    rect(MX, 70, CW, 46, RED)
    text_center(79, "SATURDAY 28 NOVEMBER 2026", 4, WHITE)
    text_center(124,
                "12 STORIES  \u2022  9 REGIONS  \u2022  ONE DAY OF WORLD NEWS",
                2, INK)
    hline(MX, 146, CW, INK)

    # ---- Lead story: Kunar school blast
    y = 158
    draw_text(MX, y, "AFGHANISTAN  \u2022  LEAD STORY", 2, RED)
    draw_text(MX, y + 20, "BLAST BESIDE SCHOOL", 3, INK)
    draw_text(MX, y + 44, "KILLS 7 PUPILS", 3, INK)
    draw_text(MX, y + 68, "IN KUNAR", 3, RED)
    para(MX, y + 102,
         "An explosion at a mining-explosives depot beside a middle "
         "school in Asadabad killed 7 students and injured up to 99.",
         2, (58, 56, 50), 46, leading=17)
    draw_text(MX, y + 161, "ASADABAD, KUNAR PROVINCE", 2, GREY)
    draw_school_scene(616, y, 384, 200)
    draw_text(616, y + 206, "THE DEPOT STOOD BESIDE THE SCHOOL", 2, GREY)

    # ---- Second story: drone war
    y = 382
    hline(MX, y, CW, INK)
    y += 12
    draw_drone_scene(MX, y, 300, 120)
    draw_text(MX, y + 126, "DRONES OVER THE NIGHT SKY", 2, GREY)
    tx = 348
    draw_text(tx, y, "UKRAINE  \u2022  RUSSIA", 2, RED)
    draw_text(tx, y + 20, "RECORD DRONE NIGHT", 3, INK)
    draw_text(tx, y + 44, "OVER RUSSIA AND UKRAINE", 3, INK)
    para(tx, y + 78,
         "Russia says its air defences shot down 1,246 Ukrainian "
         "drones overnight, including 400+ toward Moscow, a record "
         "claim not independently verified. Ukraine says Russia "
         "launched 162 drones, 141 shot down or suppressed. Kyiv "
         "proposed a Black Sea ceasefire for food exports; Moscow "
         "has not replied.",
         2, (58, 56, 50), 54, leading=17)

    # ---- Six story cards, 3 across x 2 down
    y = 584
    hline(MX, y, CW, INK)
    y += 10
    cw, ch, gap = 320, 150, 8
    stories = [
        ("SAUDI ARABIA", "CRUISE MISSILE AT RIYADH STOPPED",
         "Saudi defences stopped a Houthi missile aimed at Riyadh, "
         "the third weapon type fired in 72 hours."),
        ("GAZA", "STRIKE KILLS TWO MSF STAFF",
         "An Israeli strike killed two MSF staff outside a Gaza "
         "clinic. MSF deaths in Gaza now total 17."),
        ("VICTORIA, AUSTRALIA", "LANDSLIDE ENDS 12 YEARS OF LABOR",
         "Conservatives won a landslide in Victoria, ending 12 "
         "years of Labor. Carroll conceded to Wilson."),
        ("TAIWAN", "TAIWAN VOTES AS WARPLANES CIRCLE",
         "Taiwan voted in local elections in 22 cities and counties "
         "as China sent 33 warplanes and 8 warships."),
        ("GERMANY", "RECORD 556 BILLION EURO BUDGET",
         "Bundestag passed a record 556 billion euro budget for "
         "2027 by 317 to 260, with 210.4 billion euro in new "
         "borrowing."),
        ("KENYA", "CULT LEADER GUILTY OVER 123 DEATHS",
         "A Mombasa court found cult leader Paul Mackenzie guilty "
         "over the manslaughter of 123 followers in the Shakahola "
         "deaths."),
    ]
    for i, (kick, head, body) in enumerate(stories):
        cx = MX + (i % 3) * (cw + gap)
        cy = y + (i // 3) * (ch + gap)
        card(cx, cy, cw, ch, kick, head, body)

    # ---- Also today: the four remaining verified stories, one row
    y = 912
    hline(MX, y, CW, INK)
    y += 10
    draw_text(MX, y, "ALSO TODAY", 2, RED)
    y += 22
    briefs = [
        ("SPAIN", "Spain votes Sunday; People's Party ahead in polls."),
        ("PERU", "Military helicopter crash in the VRAEM valley kills 8."),
        ("UGANDA", "Uganda begins first mRNA Ebola vaccine trial in Africa."),
        ("GULF OF OMAN", "US forces stop the Palau-flagged Pacific Archer."),
    ]
    bw = (CW - 3 * gap) // 4
    for i, (kick, txt) in enumerate(briefs):
        bx = MX + i * (bw + gap)
        draw_text(bx, y, kick, 2, RED)
        para(bx, y + 18, txt, 2, (58, 56, 50), (bw - 10) // 12,
             leading=16, max_lines=3)

    grain()


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    build()
    write_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
