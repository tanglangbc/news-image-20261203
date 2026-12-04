#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - 3 December 2026.

Draws a one-page newspaper front page (1024x1024 PNG) summing up six
world-news stories first reported on Thursday 3 December 2026.

Pure Python standard library. Deterministic: the same input always
produces byte-identical output (no timestamps, no randomness, fixed
zlib level). Run:  python3 main.py   ->  writes entry.png next to
this file (or to $MAKEFUN_OUTPUT_DIR/entry.png when set).
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (251, 247, 236)   # warm newsprint
INK = (17, 17, 17)
PANEL = (255, 255, 255)
GREY = (110, 110, 105)
RED = (176, 42, 30)
BLUE = (31, 58, 110)
GREEN = (34, 110, 64)
GOLD = (176, 124, 16)
TEAL = (14, 110, 110)
PLUM = (110, 42, 96)

# ---------------------------------------------------------------- font
# Hand-drawn 5x7 bitmap glyphs, one row per string, '#' = ink.
GLYPHS = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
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
    '0': ("01110", "10011", "10101", "11001", "10001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00010", "00100", "00100", "00100"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "00000", "00100"),
    ',': ("00000", "00000", "00000", "00000", "00000", "00100", "00100"),
    "'": ("00100", "00100", "00000", "00000", "00000", "00000", "00000"),
    ':': ("00000", "00100", "00000", "00000", "00000", "00100", "00000"),
    ';': ("00000", "00100", "00000", "00000", "00100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("10001", "10010", "00010", "00100", "01000", "01001", "10001"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01110", "10001", "10100", "01000", "10101", "10010", "01101"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "01010", "00100", "11111", "00100", "01010", "00000"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10000", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    'q': ("00000", "00000", "01111", "10001", "01111", "00001", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10001", "01111"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "11011", "10001"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
}

CHAR_W = 6  # 5 glyph columns + 1 spacing column


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def draw_char(img, x, y, ch, scale, color):
    glyph = GLYPHS.get(ch, GLYPHS['?'])
    for r, row in enumerate(glyph):
        for c, bit in enumerate(row):
            if bit == '1':
                fill_rect(img, x + c * scale, y + r * scale, scale, scale, color)


def draw_text(img, x, y, text, scale, color):
    """Draw one line; returns the x just past the last glyph."""
    cx = x
    for ch in text:
        draw_char(img, cx, y, ch, scale, color)
        cx += CHAR_W * scale
    return cx


def draw_text_centred(img, cx, y, text, scale, color):
    draw_text(img, cx - text_width(text, scale) // 2, y, text, scale, color)


def wrap_text(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
def new_canvas():
    img = bytearray(PAPER * W * H)
    return img


def put(img, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        img[i], img[i + 1], img[i + 2] = color


def fill_rect(img, x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            img[i], img[i + 1], img[i + 2] = color


def rect_outline(img, x, y, w, h, color, t=1):
    fill_rect(img, x, y, w, t, color)
    fill_rect(img, x, y + h - t, w, t, color)
    fill_rect(img, x, y, t, h, color)
    fill_rect(img, x + w - t, y, t, h, color)


def hline(img, x, y, w, color, t=1):
    fill_rect(img, x, y, w, t, color)


def fill_circle(img, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                put(img, xx, yy, color)


def draw_line(img, x0, y0, x1, y1, color):
    """Bresenham line."""
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        put(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


# ---------------------------------------------------------------- pictograms
def pict_document(img, x, y, s, color):
    # a sheet of paper with folded corner and three text lines
    rect_outline(img, x + 6, y + 2, s - 12, s - 4, color, 3)
    fill_rect(img, x + s - 20, y + 2, 14, 14, color)
    fill_rect(img, x + s - 20, y + 2, 14, 14, PAPER)
    draw_line(img, x + s - 20, y + 16, x + s - 6, y + 2, color)
    for i, yy in enumerate((y + 22, y + 34, y + 46)):
        fill_rect(img, x + 14, yy, s - 28 - (10 if i == 2 else 0), 4, color)


def pict_star(img, x, y, s, color):
    cx, cy, r = x + s // 2, y + s // 2, s // 2 - 4
    pts = []
    for i in range(10):
        ang = -90 + i * 36
        import math
        rr = r if i % 2 == 0 else r // 2
        pts.append((cx + int(rr * math.cos(math.radians(ang))),
                    cy + int(rr * math.sin(math.radians(ang)))))
    for i in range(10):
        draw_line(img, pts[i][0], pts[i][1], pts[(i + 1) % 10][0],
                  pts[(i + 1) % 10][1], color)
    fill_circle(img, cx, cy, r // 3, color)


def pict_car(img, x, y, s, color):
    # side view: body, cabin, two wheels
    fill_rect(img, x + 6, y + s // 2, s - 12, s // 4, color)
    fill_rect(img, x + s // 4, y + s // 4, s // 2, s // 4, color)
    fill_rect(img, x + s // 4 + 6, y + s // 4 + 6, s // 2 - 12, s // 6, PAPER)
    fill_circle(img, x + s // 4, y + 3 * s // 4, s // 10, INK)
    fill_circle(img, x + 3 * s // 4, y + 3 * s // 4, s // 10, INK)
    fill_circle(img, x + s // 4, y + 3 * s // 4, s // 22, PAPER)
    fill_circle(img, x + 3 * s // 4, y + 3 * s // 4, s // 22, PAPER)


def pict_wheat(img, x, y, s, color):
    # three stalks of wheat
    for dx, top in ((-22, 10), (0, 2), (22, 10)):
        cx = x + s // 2 + dx
        draw_line(img, cx, y + s - 6, cx, y + top + 16, color)
        for k in range(3):
            gy = y + top + k * 12
            fill_circle(img, cx - 7, gy, 5, color)
            fill_circle(img, cx + 7, gy, 5, color)
        fill_circle(img, cx, y + top, 6, color)


def pict_cross(img, x, y, s, color):
    # hospital cross on a shield-ish square
    rect_outline(img, x + 4, y + 4, s - 8, s - 8, color, 3)
    fill_rect(img, x + s // 2 - 7, y + 14, 14, s - 28, color)
    fill_rect(img, x + 14, y + s // 2 - 7, s - 28, 14, color)


def pict_parliament(img, x, y, s, color):
    # classical building: pediment, columns, steps
    cx = x + s // 2
    for i in range(3):
        draw_line(img, cx - s // 2 + 8 + i * 2, y + 16 + i * 2,
                  cx + s // 2 - 8 - i * 2, y + 16 + i * 2, color)
    # pediment triangle
    draw_line(img, x + 8, y + 24, cx, y + 8, color)
    draw_line(img, cx, y + 8, x + s - 8, y + 24, color)
    hline(img, x + 8, y + 24, s - 16, color, 3)
    for k in range(4):
        colx = x + 14 + k * (s - 28) // 3
        fill_rect(img, colx - 3, y + 28, 6, s - 52, color)
    hline(img, x + 8, y + s - 24, s - 16, color, 3)
    hline(img, x + 4, y + s - 16, s - 8, color, 3)


PICTOGRAMS = {
    'document': pict_document,
    'star': pict_star,
    'car': pict_car,
    'wheat': pict_wheat,
    'cross': pict_cross,
    'parliament': pict_parliament,
}

# ---------------------------------------------------------------- stories
# All six stories were first reported on Thursday 3 December 2026.
STORIES = [
    dict(kicker="WASHINGTON", color=RED, pict='document', source="AP",
         headline="EPSTEIN FILES BILL HEADS TO TRUMP",
         body="The Senate passed a bill letting states and victims sue for "
              "the release of Jeffrey Epstein records. The measure, approved "
              "by the House on Tuesday, now goes to President Trump, who has "
              "not said if he will sign it. Survivors have pressed for months "
              "for the full files to be made public."),
    dict(kicker="MIDDLE EAST", color=BLUE, pict='star', source="AP",
         headline="TRUMP CLEARS MILITARY AID FOR SYRIA",
         body="President Trump authorised US military assistance to Syria, "
              "a further step in Washington's reset with Damascus after "
              "years of war, sanctions and broken ties. The move follows "
              "the lifting of restrictions and new talks on security, "
              "trade and rebuilding the war-torn country."),
    dict(kicker="CLIMATE & BUSINESS", color=GREEN, pict='car', source="REUTERS",
         headline="UK ELECTRIC CARS HIT RECORD SHARE",
         body="Battery electrics took 34.3 percent of new UK car sales in "
              "November, a record monthly share, as 55,104 new electric "
              "cars hit the road. Electrics were the most popular fuel type "
              "for a second month running, and Tesla led the market again."),
    dict(kicker="AFRICA & AID", color=GOLD, pict='wheat', source="AL JAZEERA",
         headline="FAMINE ALARMS FLASH RED, UN WARNS",
         body="The United Nations warned millions face acute hunger in "
              "Somalia, South Sudan and Sudan, with famine warnings "
              "flashing red and urgent action needed now. The UN chief "
              "called for funds and access as conflict and drought drive "
              "the crisis deeper across the region."),
    dict(kicker="CARIBBEAN", color=TEAL, pict='cross', source="AP",
         headline="HAITI OPENS NEW PUBLIC HOSPITAL",
         body="Haiti opened a new public hospital in a rare bright spot "
              "for a country battered by gang violence, a major triumph "
              "for its health system and its people. The opening comes as "
              "a record 1.5 million people have been displaced by the "
              "crisis gripping the Caribbean nation."),
    dict(kicker="ASIA", color=PLUM, pict='parliament', source="AFP",
         headline="INDIA VOTES TO EXPAND PARLIAMENT",
         body="Indian lawmakers voted to expand parliament, backing a "
              "larger house as the opposition decried the overhaul and "
              "warned of its cost and its timing. The bill reshapes the "
              "chamber that serves the world's largest democracy, with "
              "more seats to match a growing population."),
]


# ---------------------------------------------------------------- layout
def draw_masthead(img):
    rect_outline(img, 8, 8, W - 16, H - 16, INK, 3)
    draw_text_centred(img, W // 2, 30, "THE WORLD IN ONE DAY", 4, INK)
    hline(img, 40, 84, W - 80, INK, 2)
    draw_text_centred(img, W // 2, 96, "THURSDAY 3 DECEMBER 2026", 2, RED)
    draw_text(img, 40, 96, "SIX STORIES", 1, GREY)
    draw_text(img, W - 40 - text_width("PRICE: ONE DAY", 1), 96,
              "PRICE: ONE DAY", 1, GREY)
    hline(img, 40, 122, W - 80, INK, 3)


def draw_panel(img, x, y, w, h, story):
    fill_rect(img, x, y, w, h, PANEL)
    rect_outline(img, x, y, w, h, INK, 2)
    pad = 16
    # kicker strip
    fill_rect(img, x, y, w, 26, story['color'])
    draw_text(img, x + pad, y + 9, story['kicker'], 1, PANEL)
    # headline, two lines max, full panel width
    max_chars = (w - 2 * pad) // (CHAR_W * 2)
    lines = wrap_text(story['headline'], max_chars)
    hy = y + 40
    for line in lines[:2]:
        draw_text(img, x + pad, hy, line, 2, INK)
        hy += 17
    hline(img, x + pad, y + 78, w - 2 * pad, story['color'], 2)
    # body, full width
    body_max = (w - 2 * pad) // CHAR_W
    blines = wrap_text(story['body'], body_max)
    by = y + 90
    for line in blines[:6]:
        draw_text(img, x + pad, by, line, 1, INK)
        by += 11
    # bottom row: pictogram box on the left, source lines on the right
    icon = 96
    iy = y + h - 116
    rect_outline(img, x + pad - 6, iy - 6, icon + 12, icon + 12,
                 story['color'], 2)
    PICTOGRAMS[story['pict']](img, x + pad, iy, icon, story['color'])
    tx = x + pad + icon + 24
    draw_text(img, tx, iy + 30, "SOURCE: " + story['source'], 1, INK)
    draw_text(img, tx, iy + 48, "3 DECEMBER 2026", 1, GREY)
    draw_text(img, tx, iy + 66, "THE WORLD IN ONE DAY", 1, GREY)
    draw_text(img, x + w - pad - text_width("PAGE 1", 1), y + h - 24,
              "PAGE 1", 1, GREY)


def draw_front_page():
    img = new_canvas()
    draw_masthead(img)
    cols, rows = 2, 3
    gx, gy = 24, 134
    gw = (W - 2 * gx - 12) // cols
    gh = (H - gy - 24 - 2 * 12) // rows
    for i, story in enumerate(STORIES):
        cx = gx + (i % cols) * (gw + 12)
        cy = gy + (i // cols) * (gh + 12)
        draw_panel(img, cx, cy, gw, gh, story)
    return img


# ---------------------------------------------------------------- png
def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def encode_png(img):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)  # filter: none
        raw += img[yy * stride:(yy + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    img = draw_front_page()
    data = encode_png(img)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))


if __name__ == "__main__":
    main()
