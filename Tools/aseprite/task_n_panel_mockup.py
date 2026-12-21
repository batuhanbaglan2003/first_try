"""Görev N: TV'li CRT modunda alt panel arayüzü taslak sayfası (4 görünüm, 640x360, 1x).

Kullanım:
    python Tools/aseprite/task_n_panel_mockup.py

Girdiler:
    Assets/Resources/CrtBezelB1.png          (640x360 RGBA TV kasası)
    docs/mockups/CRT/oyun_karesi.png         (ekran ağzına yerleştirilecek oyun karesi)

Çıktı:
    docs/mockups/N/tv_panel.png              (Arena A, Arena B, Hub A, Hub B alt alta)
"""
import math
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, png  # noqa: E402

BEZEL_PATH = os.path.join(ROOT, "Assets", "Resources", "CrtBezelB1.png")
SCREEN_PATH = os.path.join(ROOT, "docs", "mockups", "CRT", "oyun_karesi.png")
OUT_PATH = os.path.join(ROOT, "docs", "mockups", "N", "tv_panel.png")

W, H = 640, 360
# Panel ölçüsü (sol-alttan x 0.03-0.97, y 0.02-0.15 -> üst-soldan y 306..353)
PX, PY, PW, PH = 19, 306, 602, 47

# Görev renkleri
RED = (0xFF, 0x4D, 0x5E)     # #FF4D5E
BLUE = (0x4D, 0xA6, 0xFF)    # #4DA6FF
YEL = (0xFF, 0xD8, 0x4D)     # #FFD84D
GRN = (0x5C, 0xE0, 0x7A)     # #5CE07A
WHITE = (0xF2, 0xF2, 0xF2)   # #F2F2F2
GREY = (0x8A, 0x8F, 0xA8)    # #8A8FA8
DARK = (0x14, 0x16, 0x1F)    # #14161F

# Donanım / LED ara tonları (kasa ve cam derinliği için)
DEEP = (0x0B, 0x0C, 0x12)
BAY_BG = (0x10, 0x12, 0x1A)
SEL_BG = (0x1D, 0x21, 0x30)
FRAME_LO = (0x26, 0x2A, 0x3B)
FRAME_HI = (0x48, 0x4E, 0x6A)
DIM_LED = (0x23, 0x27, 0x36)
DIM_RED = (0x3D, 0x1B, 0x24)
DIM_BLUE = (0x1B, 0x29, 0x40)
DIM_YEL = (0x3B, 0x33, 0x1C)
DIM_GRN = (0x1A, 0x34, 0x25)
KNOB_DARK = (0x1B, 0x1E, 0x2A)
KNOB_MID = (0x2D, 0x32, 0x45)
KNOB_HI = (0x5A, 0x61, 0x7F)


# ============================================================================
# PNG RGBA okuyucu (std-lib, tüm filtreler + RGB/RGBA/Gray/Indexed)
# ============================================================================
def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def read_png_rgba(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Geçersiz PNG: {path}")
    pos = 8
    w = h = 0
    bit_depth = 8
    color_type = 6
    plte = b""
    trns = b""
    idat = bytearray()
    while pos < len(data):
        ln, = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if ctype == b"IHDR":
            w, h, bit_depth, color_type = struct.unpack(">IIBB", chunk[:10])
        elif ctype == b"PLTE":
            plte = chunk
        elif ctype == b"tRNS":
            trns = chunk
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break
    if bit_depth != 8:
        raise ValueError(f"Desteklenmeyen bit derinliği ({bit_depth}): {path}")
    bpp_map = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
    bpp = bpp_map[color_type]
    raw = zlib.decompress(bytes(idat))
    stride = w * bpp
    rows = []
    prev = bytearray(stride)
    idx = 0
    for _ in range(h):
        ftype = raw[idx]
        line = bytearray(raw[idx + 1:idx + 1 + stride])
        idx += 1 + stride
        if ftype == 1:
            for x in range(bpp, stride):
                line[x] = (line[x] + line[x - bpp]) & 255
        elif ftype == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif ftype == 3:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif ftype == 4:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x - bpp] if x >= bpp else 0
                line[x] = (line[x] + _paeth(a, b, c)) & 255
        elif ftype != 0:
            raise ValueError(f"Bilinmeyen PNG filtresi: {ftype}")

        row = []
        if color_type == 6:
            for x in range(0, stride, 4):
                row.append((line[x], line[x + 1], line[x + 2], line[x + 3]))
        elif color_type == 2:
            for x in range(0, stride, 3):
                row.append((line[x], line[x + 1], line[x + 2], 255))
        elif color_type == 4:
            for x in range(0, stride, 2):
                v = line[x]
                row.append((v, v, v, line[x + 1]))
        elif color_type == 0:
            for x in range(stride):
                v = line[x]
                row.append((v, v, v, 255))
        elif color_type == 3:
            for x in range(stride):
                pi = line[x]
                r, g, b = plte[pi * 3:pi * 3 + 3]
                a = trns[pi] if pi < len(trns) else 255
                row.append((r, g, b, a))
        rows.append(row)
        prev = line
    return w, h, rows


# ============================================================================
# Zemin oluşturma: CrtBezelB1 + oyun_karesi
# ============================================================================
def build_base_frame():
    bw, bh, bezel = read_png_rgba(BEZEL_PATH)
    sw, sh, screen = read_png_rgba(SCREEN_PATH)
    if (bw, bh) != (W, H):
        raise ValueError(f"Beklenen kasa boyutu {W}x{H}, gelen {bw}x{bh}")

    # Saydam ekran ağzının sınırlarını bul
    min_x, min_y, max_x, max_y = W, H, 0, 0
    for y in range(H):
        for x in range(W):
            if bezel[y][x][3] < 250:
                if x < min_x: min_x = x
                if x > max_x: max_x = x
                if y < min_y: min_y = y
                if y > max_y: max_y = y
    if min_x >= max_x or min_y >= max_y:
        min_x, min_y, max_x, max_y = 0, 0, W - 1, H - 1
    ow = max(1, max_x - min_x + 1)
    oh = max(1, max_y - min_y + 1)

    out = [[(0, 0, 0)] * W for _ in range(H)]
    for y in range(H):
        bz_row = bezel[y]
        out_row = out[y]
        for x in range(W):
            r, g, b, a = bz_row[x]
            if a == 255:
                out_row[x] = (r, g, b)
            else:
                sx = min(sw - 1, max(0, (x - min_x) * sw // ow))
                sy = min(sh - 1, max(0, (y - min_y) * sh // oh))
                sr, sg, sb, _ = screen[sy][sx]
                # Hafif CRT tarama çizgisi
                if y & 1:
                    sr = (sr * 238) >> 8
                    sg = (sg * 238) >> 8
                    sb = (sb * 238) >> 8
                if a == 0:
                    out_row[x] = (sr, sg, sb)
                else:
                    ia = 255 - a
                    out_row[x] = (
                        (r * a + sr * ia) // 255,
                        (g * a + sg * ia) // 255,
                        (b * a + sb * ia) // 255,
                    )
    return out


def clone_frame(frame):
    return [row[:] for row in frame]


# ============================================================================
# Temel piksel çizim yardımcıları
# ============================================================================
def put_px(dst, x, y, c):
    if 0 <= y < len(dst) and 0 <= x < len(dst[0]):
        dst[y][x] = c


def rect(dst, x0, y0, w, h, c):
    H0, W0 = len(dst), len(dst[0])
    y_start = max(0, y0)
    y_end = min(H0, y0 + h)
    x_start = max(0, x0)
    x_end = min(W0, x0 + w)
    for y in range(y_start, y_end):
        row = dst[y]
        for x in range(x_start, x_end):
            row[x] = c


def hline(dst, x0, y, w, c):
    rect(dst, x0, y, w, 1, c)


def vline(dst, x, y0, h, c):
    rect(dst, x, y0, 1, h, c)


def box(dst, x0, y0, w, h, border, fill=None):
    if fill is not None:
        rect(dst, x0 + 1, y0 + 1, w - 2, h - 2, fill)
    hline(dst, x0, y0, w, border)
    hline(dst, x0, y0 + h - 1, w, border)
    vline(dst, x0, y0, h, border)
    vline(dst, x0 + w - 1, y0, h, border)


def inset_bay(dst, x0, y0, w, h, bg=BAY_BG, border=FRAME_LO, hi=None):
    """Gömülü donanım bölmesi: koyu cam zemin + ince çerçeve."""
    box(dst, x0, y0, w, h, border, bg)
    if hi is not None:
        hline(dst, x0 + 1, y0 + h - 1, w - 2, hi)


def draw_bitmap(dst, rows, ox, oy, cmap):
    for j, line in enumerate(rows):
        for i, ch in enumerate(line):
            col = cmap.get(ch)
            if col is not None:
                put_px(dst, ox + i, oy + j, col)


def circle_fill(dst, cx, cy, r, c):
    r2 = r * r
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx = x - cx
            dy = y - cy
            if dx * dx + dy * dy <= r2:
                put_px(dst, x, y, c)


def circle_ring(dst, cx, cy, r_out, r_in, c):
    ro2, ri2 = r_out * r_out, r_in * r_in
    for y in range(int(cy - r_out) - 1, int(cy + r_out) + 2):
        for x in range(int(cx - r_out) - 1, int(cx + r_out) + 2):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if ri2 <= d2 <= ro2:
                put_px(dst, x, y, c)


# ============================================================================
# Piksel yazı tipleri + 7-segment LED rakamlar
# ============================================================================
FONT_3X5 = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "7": ["111", "001", "001", "010", "010"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "111"],
    "A": ["010", "101", "111", "101", "101"],
    "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"],
    "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"],
    "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"],
    "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"],
    "K": ["101", "101", "110", "101", "101"],
    "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"],
    "N": ["111", "101", "101", "101", "101"],
    "O": ["111", "101", "101", "101", "111"],
    "P": ["111", "101", "111", "100", "100"],
    "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"],
    "Y": ["101", "101", "010", "010", "010"],
    "Z": ["111", "001", "010", "100", "111"],
    "-": ["000", "000", "111", "000", "000"],
    "+": ["000", "010", "111", "010", "000"],
    ":": ["0", "1", "0", "1", "0"],
    ".": ["0", "0", "0", "0", "1"],
    "/": ["001", "001", "010", "100", "100"],
    "|": ["1", "1", "1", "1", "1"],
    " ": ["00", "00", "00", "00", "00"],
}

# Başlıklar için okunaklı 5x7 piksel yazı tipi (2x ölçekte kullanılır)
FONT_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    ":": ["000", "010", "010", "000", "010", "010", "000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "|": ["010", "010", "010", "010", "010", "010", "010"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def text_tiny(dst, s, x, y, c):
    cx = x
    for ch in s.upper():
        g = FONT_3X5.get(ch, FONT_3X5[" "])
        for gy, row in enumerate(g):
            for gx, bit in enumerate(row):
                if bit == "1":
                    put_px(dst, cx + gx, y + gy, c)
        cx += len(g[0]) + 1
    return cx - x - 1


def text_title(dst, s, x, y, c, scale=2):
    cx = x
    for ch in s.upper():
        g = FONT_5X7.get(ch, FONT_5X7[" "])
        for gy, row in enumerate(g):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(dst, cx + gx * scale, y + gy * scale, scale, scale, c)
        cx += (len(g[0]) + 1) * scale


# 7-segment haritası: a(üst), b(sağ-üst), c(sağ-alt), d(alt), e(sol-alt), f(sol-üst), g(orta)
SEG_MAP = {
    "0": "abcdef",
    "1": "bc",
    "2": "abged",
    "3": "abgcd",
    "4": "fgbc",
    "5": "afgcd",
    "6": "afgecd",
    "7": "abc",
    "8": "abcdefg",
    "9": "abcdfg",
    "-": "g",
    " ": "",
}


def seg_digit_sm(dst, ch, x, y, on_col, off_col=DIM_LED):
    """5x9 piksel 7-segment LED rakam."""
    active = SEG_MAP.get(ch, "")
    segs = {
        "a": (x + 1, y, 3, 1),
        "b": (x + 4, y + 1, 1, 3),
        "c": (x + 4, y + 5, 1, 3),
        "d": (x + 1, y + 8, 3, 1),
        "e": (x, y + 5, 1, 3),
        "f": (x, y + 1, 1, 3),
        "g": (x + 1, y + 4, 3, 1),
    }
    for k, (sx, sy, sw, sh) in segs.items():
        rect(dst, sx, sy, sw, sh, on_col if k in active else off_col)


def seg_number_sm(dst, s, x, y, on_col, off_col=DIM_LED, gap=2):
    cx = x
    for ch in s:
        seg_digit_sm(dst, ch, cx, y, on_col, off_col)
        cx += 5 + gap
    return cx - x - gap


def seg_digit_lg(dst, ch, x, y, on_col, off_col=DIM_LED):
    """8x15 piksel kalın 7-segment LED rakam (Hub merkez ekranı için)."""
    active = SEG_MAP.get(ch, "")
    segs = {
        "a": (x + 1, y, 6, 2),
        "b": (x + 6, y + 2, 2, 5),
        "c": (x + 6, y + 8, 2, 5),
        "d": (x + 1, y + 13, 6, 2),
        "e": (x, y + 8, 2, 5),
        "f": (x, y + 2, 2, 5),
        "g": (x + 1, y + 7, 6, 1),
    }
    for k, (sx, sy, sw, sh) in segs.items():
        rect(dst, sx, sy, sw, sh, on_col if k in active else off_col)


def seg_number_lg(dst, s, x, y, on_col, off_col=DIM_LED, gap=3):
    cx = x
    for ch in s:
        seg_digit_lg(dst, ch, cx, y, on_col, off_col)
        cx += 8 + gap
    return cx - x - gap


# ============================================================================
# Oyun ikonları (tamamen piksel sanat, böcek/örümcek yok)
# ============================================================================
# 9x9 Orb ikonları: kırmızı üçgen, mavi damla, sarı elmas, yeşil kare
ORB_ICONS = {
    "red": [
        "....X....",
        "...XXX...",
        "...XXX...",
        "..XXHXX..",
        "..XXXXX..",
        ".XXXXXXX.",
        ".XXXXXXX.",
        "XXXXXXXXX",
        ".........",
    ],
    "blue": [
        "....X....",
        "...XXX...",
        "..XXHXX..",
        ".XXHXXXX.",
        ".XXXXXXX.",
        ".XXXXXXX.",
        "..XXXXX..",
        "...XXX...",
        ".........",
    ],
    "yellow": [
        "....X....",
        "...XXX...",
        "..XXHXX..",
        ".XXHXXXX.",
        "XXXXXXXXX",
        ".XXXXXXX.",
        "..XXXXX..",
        "...XXX...",
        "....X....",
    ],
    "green": [
        ".........",
        ".XXXXXXX.",
        ".XHHXXXX.",
        ".XHXXXXX.",
        ".XXXXXXX.",
        ".XXXXXXX.",
        ".XXXXXXX.",
        ".XXXXXXX.",
        ".........",
    ],
}


def _brighten(c, add=50):
    return tuple(min(255, v + add) for v in c)


def draw_orb_icon(dst, kind, x, y, col):
    draw_bitmap(dst, ORB_ICONS[kind], x, y, {"X": col, "H": _brighten(col, 65)})


def draw_heart_11x10(dst, x, y, col=RED):
    rows = [
        ".XXX...XXX.",
        "XXHXX.XXXXX",
        "XHHXXXXXXXX",
        "XXXXXXXXXXX",
        "XXXXXXXXXXX",
        ".XXXXXXXXX.",
        "..XXXXXXX..",
        "...XXXXX...",
        "....XXX....",
        ".....X.....",
    ]
    draw_bitmap(dst, rows, x, y, {"X": col, "H": WHITE})


def draw_mini_tv(dst, x, y):
    """16x14 küçük TV ikonu (ekranda sade çocuk yüzü)."""
    rows = [
        "....G......G....",
        ".....G....G.....",
        ".GGGGGGGGGGGGGG.",
        "GLLLLLLLLLLLLLLG",
        "GLDDDDDDDDDDDLBG",
        "GLDDHHHHHHDDDLGG",
        "GLDDHWWWWHDDBGGG",
        "GLDDHWDWDHDDLGGG",
        "GLDDHWWWWHDDBGGG",
        "GLDDHHWWHHDDLGGG",
        "GLDDDDDDDDDDDLGG",
        "GLLLLLLLLLLLLLLG",
        ".GGGGGGGGGGGGGG.",
        "................",
    ]
    draw_bitmap(dst, rows, x, y, {
        "G": GREY, "L": WHITE, "D": DEEP, "H": FRAME_HI,
        "W": WHITE, "B": RED,
    })


def draw_dash_icon_12x12(dst, x, y, col=WHITE, bg=DEEP):
    """12x12 kompakt atılma (çift ok >>) göstergesi."""
    rows = [
        "..GGGGGGGG..",
        ".GDDDDDDDDG.",
        "GDDWWDDWWDDG",
        "GDDDWWDDWWDG",
        "GDDDDWWDDWWG",
        "GDDDDDWWDDWG",
        "GDDDDDWWDDWG",
        "GDDDDWWDDWWG",
        "GDDDWWDDWWDG",
        "GDDWWDDWWDDG",
        ".GDDDDDDDDG.",
        "..GGGGGGGG..",
    ]
    draw_bitmap(dst, rows, x, y, {"G": FRAME_HI, "D": bg, "W": col})


# 5 silah için 14x8 piksel ikonlar (tabanca, pompalı, otomatik, roket, lazer)
WEAPON_ICONS = [
    # 1: Tekli / Tabanca
    [
        "..............",
        "...WWWWWWWWW..",
        "..WWWWWWWWWW..",
        "..WWGGGG......",
        "..WWW.........",
        "..WW..........",
        "..............",
        "..............",
    ],
    # 2: Pompalı
    [
        "..............",
        ".WWWWWWWWWWWW.",
        "WWWWWWWWWWWW..",
        "WWW..GGGG.....",
        "WW............",
        "..............",
        "..............",
        "..............",
    ],
    # 3: Otomatik / SMG
    [
        "....WWWW......",
        ".WWWWWWWWWWWW.",
        ".WWWWWWWWWWW..",
        "..WW.WW.GG....",
        "..WW.WW.......",
        ".....WW.......",
        "..............",
        "..............",
    ],
    # 4: Roketatar
    [
        "......GGGG....",
        ".WWWWWWWWWWWW.",
        "GWWWWWWWWWWWWG",
        ".WWWWWWWWWWWW.",
        "....WW..WW....",
        "...WW....WW...",
        "..............",
        "..............",
    ],
    # 5: Lazer / Nişancı
    [
        "......WW......",
        "WWWWWWWWWWWWWW",
        "WWWGGGGWWWW...",
        "WW............",
        "..............",
        "..............",
        "..............",
        "..............",
    ],
]


def draw_weapon_icon(dst, idx, x, y, selected=False):
    cmap = {"W": WHITE if selected else GREY, "G": GREY if selected else FRAME_HI}
    draw_bitmap(dst, WEAPON_ICONS[idx], x, y, cmap)


def draw_knob(dst, cx, cy, r=9, angle_deg=-40):
    """Retro CRT çevirme düğmesi."""
    circle_fill(dst, cx, cy, r + 1, DEEP)
    circle_ring(dst, cx, cy, r, r - 1.3, FRAME_HI)
    circle_fill(dst, cx, cy, r - 1.5, KNOB_MID)
    circle_fill(dst, cx - 1, cy - 1, r - 3.2, KNOB_DARK)
    rad = math.radians(angle_deg)
    for t in range(2, r - 1):
        px = int(round(cx + math.cos(rad) * t))
        py = int(round(cy + math.sin(rad) * t))
        put_px(dst, px, py, WHITE)


# ============================================================================
# 1. ARENA A: Üç Bölmeli Konsol (Sol: Can+Atılma | Orta: 4 Sayaç 2x2 | Sağ: 5 Silah)
# ============================================================================
def render_arena_a(base):
    img = clone_frame(base)
    # Panel iç sınırları: x=19..620, y=306..352
    # --- SOL BÖLME: Can + Atılma (x=23..206, y=309..349, 184x41) ---
    inset_bay(img, 23, 309, 184, 41, BAY_BG, FRAME_LO)
    draw_mini_tv(img, 28, 315)
    # 6 bölmeli gömülü LED can barı (x=48, y=315, 114x11)
    box(img, 48, 315, 114, 11, FRAME_HI, DEEP)
    seg_w = 17
    for i in range(6):
        sx = 50 + i * (seg_w + 1)
        if i < 4:
            rect(img, sx, 317, seg_w, 7, WHITE)
            hline(img, sx, 323, seg_w, GREY)
        elif i == 4:
            rect(img, sx, 317, seg_w // 2, 7, WHITE)
            rect(img, sx + seg_w // 2, 317, seg_w - seg_w // 2, 7, DIM_LED)
        else:
            rect(img, sx, 317, seg_w, 7, DIM_LED)
    # Can sayısı LED (150)
    seg_number_sm(img, "150", 168, 316, WHITE, DIM_LED, gap=2)
    # İnce ayraç
    hline(img, 48, 329, 152, FRAME_LO)
    # Kompakt atılma göstergesi (12x12 ikon + 8 LED dolum çubuğu)
    draw_dash_icon_12x12(img, 48, 333, WHITE, DEEP)
    box(img, 64, 335, 98, 8, FRAME_LO, DEEP)
    for i in range(8):
        rect(img, 66 + i * 12, 337, 10, 4, WHITE if i < 8 else DIM_LED)
    # Küçük hazır LED noktası
    rect(img, 168, 336, 6, 6, WHITE)
    box(img, 167, 335, 8, 8, FRAME_HI)

    # --- ORTA BÖLME: 4 Renk Sayacı 2x2 LED Hücreler (x=212..395, y=309..349, 184x41) ---
    inset_bay(img, 212, 309, 184, 41, BAY_BG, FRAME_LO)
    counters = [
        ("red", RED, DIM_RED, "124", 0, 0),
        ("blue", BLUE, DIM_BLUE, "117", 1, 0),
        ("yellow", YEL, DIM_YEL, "119", 0, 1),
        ("green", GRN, DIM_GRN, "116", 1, 1),
    ]
    for kind, col, dim_c, val, gx, gy in counters:
        cx = 217 + gx * 89
        cy = 313 + gy * 18
        box(img, cx, cy, 85, 15, FRAME_LO, DEEP)
        vline(img, cx + 1, cy + 1, 13, col)
        draw_orb_icon(img, kind, cx + 14, cy + 3, col)
        seg_number_sm(img, val, cx + 34, cy + 3, col, dim_c, gap=3)

    # --- SAĞ BÖLME: 5 Silah Yuvası Sıra Hâlinde (x=401..616, y=309..349, 216x41) ---
    inset_bay(img, 401, 309, 216, 41, BAY_BG, FRAME_LO)
    weapons = [
        ("1", "---", False),
        ("2", "18", True),   # seçili
        ("3", "64", False),
        ("4", "06", False),
        ("5", "12", False),
    ]
    for i, (key, ammo, sel) in enumerate(weapons):
        sx = 406 + i * 42
        sy = 312
        sw, sh = 38, 35
        box(img, sx, sy, sw, sh, WHITE if sel else FRAME_HI, SEL_BG if sel else DEEP)
        if sel:
            hline(img, sx + 1, sy + 1, sw - 2, WHITE)
            rect(img, sx + sw - 5, sy + 4, 2, 2, WHITE)
        else:
            rect(img, sx + sw - 5, sy + 4, 2, 2, FRAME_LO)
        text_tiny(img, key, sx + 3, sy + 3, WHITE if sel else GREY)
        draw_weapon_icon(img, i, sx + 12, sy + 12, selected=sel)
        # Mermi sayısı altta ortalı
        aw = len(ammo) * 4 - 1
        text_tiny(img, ammo, sx + (sw - aw) // 2, sy + 27, WHITE if sel else GREY)

    return img


# ============================================================================
# 2. ARENA B: Tek Şerit LED Panel (Kompakt Yatay Dizilim)
# ============================================================================
def render_arena_b(base):
    img = clone_frame(base)
    # --- CAN MODÜLÜ (x=23..169, y=310..348, 147x39) ---
    inset_bay(img, 23, 310, 147, 39, BAY_BG, FRAME_LO)
    draw_heart_11x10(img, 29, 315, RED)
    seg_number_sm(img, "150", 46, 315, WHITE, DIM_LED, gap=2)
    # Sağ üstte küçük 2'li zırh/kalkan LED noktası (nötr beyaz/gri)
    rect(img, 144, 316, 8, 4, WHITE)
    rect(img, 155, 316, 8, 4, GREY)
    # Geniş 12 dilimli beyaz LED bar altta
    box(img, 28, 331, 136, 12, FRAME_HI, DEEP)
    for i in range(12):
        bx = 30 + i * 11
        lit = i < 9
        rect(img, bx, 333, 9, 8, WHITE if lit else DIM_LED)
        if lit:
            hline(img, bx, 340, 9, GREY)

    # --- ATILMA TUŞU / GÖSTERGESİ (x=174..204, y=310..348, 31x39) ---
    inset_bay(img, 174, 310, 31, 39, BAY_BG, FRAME_HI)
    draw_dash_icon_12x12(img, 184, 314, WHITE, DEEP)
    # Altta 4 küçük LED bar (dolum)
    for i in range(4):
        rect(img, 179 + i * 6, 332, 4, 11, WHITE)

    # --- 4 RENK SAYACI TEK SATIRDA (x=209..414, y=310..348, 206x39) ---
    inset_bay(img, 209, 310, 206, 39, BAY_BG, FRAME_LO)
    row_counters = [
        ("red", RED, DIM_RED, "124"),
        ("blue", BLUE, DIM_BLUE, "117"),
        ("yellow", YEL, DIM_YEL, "119"),
        ("green", GRN, DIM_GRN, "116"),
    ]
    for i, (kind, col, dim_c, val) in enumerate(row_counters):
        cx = 213 + i * 50
        cy = 313
        box(img, cx, cy, 48, 33, FRAME_LO, DEEP)
        rect(img, cx + 1, cy + 1, 46, 2, col)
        draw_orb_icon(img, kind, cx + 19, cy + 6, col)
        seg_number_sm(img, val, cx + 14, cy + 19, col, dim_c, gap=2)

    # --- 5 SİLAH TUŞU (x=419..616, y=310..348, 198x39) ---
    inset_bay(img, 419, 310, 198, 39, BAY_BG, FRAME_LO)
    weapons = [
        ("1", "---", False),
        ("2", "18", False),
        ("3", "64", True),   # seçili
        ("4", "06", False),
        ("5", "12", False),
    ]
    for i, (key, ammo, sel) in enumerate(weapons):
        sx = 423 + i * 39
        sy = 313
        sw, sh = 36, 33
        # Fiziksel tuş hissi: seçili olan parlak çerçeveli ve üst LED şeritli
        box(img, sx, sy, sw, sh, WHITE if sel else FRAME_HI, SEL_BG if sel else DARK)
        if sel:
            rect(img, sx + 1, sy + 1, sw - 2, 3, WHITE)
        else:
            hline(img, sx + 1, sy + sh - 2, sw - 2, DEEP)
        text_tiny(img, key, sx + 3, sy + 6, WHITE if sel else GREY)
        draw_weapon_icon(img, i, sx + 11, sy + 11, selected=sel)
        # Mermi sayısı koyu alt hapta
        rect(img, sx + 3, sy + 23, sw - 6, 7, DEEP)
        aw = len(ammo) * 4 - 1
        text_tiny(img, ammo, sx + (sw - aw) // 2, sy + 24, WHITE if sel else GREY)

    return img


# ============================================================================
# 3. HUB A: Ortada Büyük LED Sayaçlar + Yanlarda TV Kontrolleri (CH / VOL)
# ============================================================================
def render_hub_a(base):
    img = clone_frame(base)
    # --- SOL TV KONTROLÜ: Kanal Ekranı + Kanal Tuşları + Ayar Düğmesi (x=23..149) ---
    inset_bay(img, 23, 310, 127, 39, BAY_BG, FRAME_LO)
    # Kanal camı (CH 04)
    box(img, 28, 315, 50, 29, FRAME_HI, DEEP)
    text_tiny(img, "CH", 32, 318, GREY)
    seg_number_sm(img, "04", 46, 326, WHITE, DIM_LED, gap=2)
    # İki küçük fiziksel kanal düğmesi (yukarı / aşağı)
    for bi, by in enumerate((315, 331)):
        box(img, 83, by, 15, 13, FRAME_HI, DARK)
        hline(img, 84, by + 1, 13, FRAME_LO)
        # Küçük üçgen ok
        if bi == 0:
            put_px(img, 90, by + 4, GREY)
            hline(img, 89, by + 5, 3, GREY)
            hline(img, 88, by + 6, 5, GREY)
        else:
            hline(img, 88, by + 5, 5, GREY)
            hline(img, 89, by + 6, 3, GREY)
            put_px(img, 90, by + 7, GREY)
    # Çevirme düğmesi
    draw_knob(img, 124, 329, r=11, angle_deg=-55)

    # --- ORTA: Geniş Füme Cam + Büyük 8x15 LED Sayaçlar (x=155..484, 330x41) ---
    inset_bay(img, 155, 309, 330, 41, DEEP, FRAME_HI)
    hline(img, 156, 310, 328, FRAME_LO)  # üst cam yansıması
    hub_counters = [
        ("red", RED, DIM_RED, "124"),
        ("blue", BLUE, DIM_BLUE, "117"),
        ("yellow", YEL, DIM_YEL, "119"),
        ("green", GRN, DIM_GRN, "116"),
    ]
    for i, (kind, col, dim_c, val) in enumerate(hub_counters):
        sx = 160 + i * 81
        if i > 0:
            vline(img, sx - 3, 314, 31, FRAME_LO)
        # Üstte ince renkli durum çizgisi
        rect(img, sx + 2, 313, 72, 2, col)
        # İkon + büyük 8x15 LED rakam
        draw_orb_icon(img, kind, sx + 12, 325, col)
        seg_number_lg(img, val, sx + 26, 321, col, dim_c, gap=3)

    # --- SAĞ TV KONTROLÜ: Ses Barı + Düğmeler (x=490..616, 127x39) ---
    inset_bay(img, 490, 310, 127, 39, BAY_BG, FRAME_LO)
    text_tiny(img, "VOL", 496, 315, GREY)
    # 9 basamaklı yükselen ses LED çubukları
    box(img, 495, 323, 60, 21, FRAME_LO, DEEP)
    for i in range(9):
        bh = 4 + (i * 11) // 8
        bx = 499 + i * 6
        by = 341 - bh
        lit = i < 6
        rect(img, bx, by, 4, bh, WHITE if lit else DIM_LED)
    # İki küçük ses tuşu (- / +)
    box(img, 560, 315, 16, 13, FRAME_HI, DARK)
    text_tiny(img, "+", 566, 319, GREY)
    box(img, 560, 331, 16, 13, FRAME_HI, DARK)
    text_tiny(img, "-", 566, 335, GREY)
    # Sağ kenarda dikey havalandırma yarıkları
    for j in range(6):
        hline(img, 584, 316 + j * 5, 25, DEEP)
        hline(img, 584, 317 + j * 5, 25, FRAME_LO)

    return img


# ============================================================================
# 4. HUB B: Ortada 4 Tüp LED Modülü + Solda Hoparlör Izgarası / Sağda Düğmeler
# ============================================================================
def render_hub_b(base):
    img = clone_frame(base)
    # --- SOL: Klasik CRT Hoparlör Izgarası + Sinyal LED'i (x=23..163, 141x39) ---
    inset_bay(img, 23, 310, 141, 39, BAY_BG, FRAME_LO)
    for row_i in range(6):
        sy = 315 + row_i * 5
        for col_i in range(3):
            sx = 29 + col_i * 34
            rect(img, sx, sy, 30, 2, DEEP)
            hline(img, sx, sy + 2, 30, FRAME_LO)
    # Sinyal LED'i (AV)
    box(img, 134, 315, 24, 29, FRAME_LO, DEEP)
    rect(img, 143, 321, 6, 4, GRN)
    text_tiny(img, "AV", 142, 332, GREY)

    # --- ORTA: 4 Bağımsız LED Sayaç Modülü (x=169..470, 302x41) ---
    inset_bay(img, 169, 309, 302, 41, BAY_BG, FRAME_LO)
    modules = [
        ("red", RED, DIM_RED, "124", 4),
        ("blue", BLUE, DIM_BLUE, "117", 3),
        ("yellow", YEL, DIM_YEL, "119", 4),
        ("green", GRN, DIM_GRN, "116", 3),
    ]
    for i, (kind, col, dim_c, val, pips) in enumerate(modules):
        mx = 173 + i * 74
        my = 313
        box(img, mx, my, 70, 33, FRAME_HI, DEEP)
        # Renkli üst LED şeridi
        rect(img, mx + 2, my + 2, 66, 2, col)
        # İkon + 5x9 LED sayı
        draw_orb_icon(img, kind, mx + 7, my + 9, col)
        seg_number_sm(img, val, mx + 24, my + 9, col, dim_c, gap=3)
        # Alt kısımda 4'lü süs/seviye çizgisi (istatistik değil, görsel ritim)
        for p in range(4):
            rect(img, mx + 7 + p * 14, my + 25, 11, 3, col if p < pips else dim_c)

    # --- SAĞ: İki Çevirme Düğmesi + Ön Panel Girişleri (x=476..616, 141x39) ---
    inset_bay(img, 476, 310, 141, 39, BAY_BG, FRAME_LO)
    draw_knob(img, 502, 329, r=11, angle_deg=-120)
    draw_knob(img, 536, 329, r=11, angle_deg=35)
    # 3 ön panel jak halkası (nötr gri/beyaz, oyun renkleriyle karışmaz)
    box(img, 560, 315, 51, 29, FRAME_LO, DEEP)
    for j in range(3):
        jx = 570 + j * 15
        circle_ring(img, jx, 329, 5, 3, GREY)
        circle_fill(img, jx, 329, 2, DARK)

    return img


# ============================================================================
# Taslak sayfasını birleştir (4 görünüm alt alta, başlıkları üstte)
# ============================================================================
def main():
    base = build_base_frame()
    views = [
        ("1 ARENA A - UC BOLMELI KONSOL", render_arena_a(base)),
        ("2 ARENA B - TEK SERIT LED PANEL", render_arena_b(base)),
        ("3 HUB A - BUYUK LED SAYAC + TV KONTROL", render_hub_a(base)),
        ("4 HUB B - HOPARLOR + 4 MODUL + DUGMELER", render_hub_b(base)),
    ]

    pad = 16
    title_h = 22
    out_w = W + pad * 2
    out_h = pad + len(views) * (title_h + H + pad)
    page = [[DARK] * out_w for _ in range(out_h)]

    y = pad
    for title, view in views:
        text_title(page, title, pad, y + 2, WHITE, scale=2)
        y += title_h
        for vy in range(H):
            page[y + vy][pad:pad + W] = view[vy]
        y += H + pad

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    png(OUT_PATH, out_w, out_h, [[c for px in row for c in px] for row in page])
    print("OK", OUT_PATH, out_w, out_h)


if __name__ == "__main__":
    main()
