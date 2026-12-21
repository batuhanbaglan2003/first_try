"""Görev P: TV'li CRT modunda alt panel arayüzü, ikinci tur taslak sayfası (3 görünüm, 640x360, 1x).

Kullanım:
    python Tools/aseprite/task_p_panel_mockup.py

Girdiler:
    Assets/Resources/CrtBezelB1.png          (640x360 RGBA TV kasası)
    docs/mockups/CRT/oyun_karesi.png         (ekran ağzına yerleştirilecek oyun karesi)

Çıktı:
    docs/mockups/P/tv_panel_v2.png           (A, B, C alt alta)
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
OUT_PATH = os.path.join(ROOT, "docs", "mockups", "P", "tv_panel_v2.png")

W, H = 640, 360
# Panel ölçüsü (sol-alttan x 0.03-0.97, y 0.02-0.15 -> üst-soldan x 19..620, y 306..352 = 602x47)
PX, PY, PW, PH = 19, 306, 602, 47

# Görev paleti
RED = (0xFF, 0x4D, 0x5E)       # #FF4D5E
BLUE = (0x4D, 0xA6, 0xFF)      # #4DA6FF
YEL = (0xFF, 0xD8, 0x4D)       # #FFD84D
GRN = (0x5C, 0xE0, 0x7A)       # #5CE07A
WHITE = (0xF2, 0xF2, 0xF2)     # #F2F2F2
SILVER = (0xC9, 0xCC, 0xD9)    # #C9CCD9
GREY = (0x8A, 0x8F, 0xA8)      # #8A8FA8
DARK = (0x14, 0x16, 0x1F)      # #14161F

# Kasa ve donanım ara tonları (CrtBezelB1.png grileriyle uyumlu)
DEEP = (0x0A, 0x0B, 0x11)
PANEL_BG = (0x10, 0x12, 0x1A)
BAY_BG = (0x15, 0x18, 0x23)
KEY_BG = (0x1C, 0x20, 0x2E)
SEL_BG = (0x24, 0x29, 0x3B)
FRAME_LO = (0x26, 0x2B, 0x3C)
FRAME_MID = (0x38, 0x3E, 0x54)
FRAME_HI = (0x54, 0x5B, 0x78)
DIM_LED = (0x21, 0x25, 0x34)

# Analog VU kadran tonları
METER_BG = (0x17, 0x19, 0x20)
METER_GLARE = (0x24, 0x28, 0x35)
METER_ARC = (0x32, 0x37, 0x47)
RED_DARK = (0x9C, 0x26, 0x34)

# Yeşil fosfor VFD tonları
VFD_BG = (0x08, 0x12, 0x0D)
VFD_GLARE = (0x12, 0x24, 0x1B)
VFD_OFF = (0x13, 0x29, 0x1D)
VFD_MID = (0x32, 0x94, 0x50)
VFD_HI = (0x9E, 0xF5, 0xB3)
VFD_KEY_BG = (0x14, 0x1E, 0x1A)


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

    min_x, min_y, max_x, max_y = W, H, 0, 0
    for y in range(H):
        for x in range(W):
            if bezel[y][x][3] < 250:
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y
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
    h0, w0 = len(dst), len(dst[0])
    y_start = max(0, y0)
    y_end = min(h0, y0 + h)
    x_start = max(0, x0)
    x_end = min(w0, x0 + w)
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


def bevel_box(dst, x0, y0, w, h, top_c, bot_c, fill=None):
    """3B kabartma ya da çökük çerçeve."""
    if fill is not None:
        rect(dst, x0 + 1, y0 + 1, w - 2, h - 2, fill)
    hline(dst, x0, y0, w, top_c)
    vline(dst, x0, y0, h, top_c)
    hline(dst, x0, y0 + h - 1, w, bot_c)
    vline(dst, x0 + w - 1, y0, h, bot_c)


def draw_line(dst, x0, y0, x1, y1, c):
    """Bresenham piksel çizgisi."""
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_px(dst, x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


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


def draw_bitmap(dst, rows, ox, oy, cmap):
    for j, line in enumerate(rows):
        for i, ch in enumerate(line):
            col = cmap.get(ch)
            if col is not None:
                put_px(dst, ox + i, oy + j, col)


def draw_screw(dst, x, y):
    """3x3 küçük kasa vidası."""
    rect(dst, x, y, 3, 3, FRAME_LO)
    put_px(dst, x, y, FRAME_HI)
    put_px(dst, x + 1, y + 1, DEEP)


def clear_panel_backplate(img):
    """CrtBezelB1.png'deki eski 3 bölmeli ince çizgileri kapatıp temiz 2 bölmeli taban açar."""
    rect(img, PX + 1, PY + 1, PW - 2, PH - 2, PANEL_BG)
    hline(img, PX + 1, PY + 1, PW - 2, DEEP)
    hline(img, PX + 1, PY + PH - 2, PW - 2, FRAME_LO)
    # Orta ayraç şeridi (x=272) + iki küçük vida
    vline(img, 271, PY + 3, PH - 6, DEEP)
    vline(img, 272, PY + 3, PH - 6, FRAME_LO)
    draw_screw(img, 271, PY + 4)
    draw_screw(img, 271, PY + PH - 7)


# ============================================================================
# Piksel yazı tipleri + 7-segment LED/VFD rakamlar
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
    ">": ["100", "010", "001", "010", "100"],
    ":": ["0", "1", "0", "1", "0"],
    "/": ["001", "001", "010", "100", "100"],
    " ": ["00", "00", "00", "00", "00"],
}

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
    "(": ["001", "010", "100", "100", "100", "010", "001"],
    ")": ["100", "010", "001", "001", "001", "010", "100"],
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


def text_tiny_width(s):
    if not s:
        return 0
    return sum(len(FONT_3X5.get(ch, FONT_3X5[" "])[0]) + 1 for ch in s.upper()) - 1


def text_title(dst, s, x, y, c, scale=2):
    cx = x
    for ch in s.upper():
        g = FONT_5X7.get(ch, FONT_5X7[" "])
        for gy, row in enumerate(g):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(dst, cx + gx * scale, y + gy * scale, scale, scale, c)
        cx += (len(g[0]) + 1) * scale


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
    """5x9 piksel 7-segment rakam."""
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


def seg_digit_lg(dst, ch, x, y, on_col, off_col=VFD_OFF, hi_col=None):
    """8x15 piksel kalın 7-segment VFD/LED rakam."""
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
        if k in active:
            rect(dst, sx, sy, sw, sh, on_col)
            if hi_col is not None and k in ("a", "f", "b"):
                put_px(dst, sx, sy, hi_col)
        else:
            rect(dst, sx, sy, sw, sh, off_col)


def seg_number_lg(dst, s, x, y, on_col, off_col=VFD_OFF, gap=3, hi_col=None):
    cx = x
    for ch in s:
        seg_digit_lg(dst, ch, cx, y, on_col, off_col, hi_col=hi_col)
        cx += 8 + gap
    return cx - x - gap


# ============================================================================
# Silah ve TV ikonları (18x10 keskin piksel sanat, böcek/örümcek yok)
# ============================================================================
WEAPON_ICONS_18X10 = [
    # 1: Tekli / Tabanca
    [
        "..................",
        "....HHHHHHHHHH....",
        "...WWWWWWWWWWWW...",
        "...WWWWWGGGGWW....",
        "...WWWW.G.........",
        "...WWW............",
        "..WWWW............",
        "..WWW.............",
        "..................",
        "..................",
    ],
    # 2: Pompalı
    [
        "..................",
        "....HHHHHHHHHHHH..",
        "..WWWWWWWWWWWWWWW.",
        ".WWWWWWWWGGGGGGG..",
        ".WWWW..WW.........",
        "WWWW..............",
        "WWW...............",
        "..................",
        "..................",
        "..................",
    ],
    # 3: Otomatik / SMG
    [
        "......HHHH........",
        "..HHHHHHHHHHHHHH..",
        ".WWWWWWWWWWWWWWWW.",
        ".WWWWWWWWGGGGWW...",
        "..WWW..WW..GG.....",
        "..WW...WW.........",
        ".......WWW........",
        ".......WW.........",
        "..................",
        "..................",
    ],
    # 4: Roketatar
    [
        ".......GGGG.......",
        "..HHHHHHHHHHHHHH..",
        ".GWWWWWWWWWWWWWWG.",
        "GGWWWWWWWWWWWWWWGG",
        ".GWWWWWWWWWWWWWWG.",
        ".....WWW...WWW....",
        "....WWW.....WWW...",
        "..................",
        "..................",
        "..................",
    ],
    # 5: Lazer / Nişancı
    [
        ".......HHHH.......",
        "......WW..WW......",
        ".HHHHHHHHHHHHHHHH.",
        "WWWWWWWWWWWWWWWWWW",
        "WWWWGGGGGGGGWWWW..",
        "WWW.....GG........",
        "WW................",
        "..................",
        "..................",
        "..................",
    ],
]

ANTENNA_ICON_11X9 = [
    ".W.......W.",
    "..W.....W..",
    "...W...W...",
    "....W.W....",
    "...GGGGG...",
    "..GGGGGGG..",
    ".GDDDDDDDG.",
    ".GGGGGGGGG.",
    "...........",
]


def draw_weapon_icon(dst, idx, x, y, selected=False, accent=None):
    if selected:
        cmap = {
            "H": WHITE,
            "W": accent if accent is not None else SILVER,
            "G": GREY,
        }
    else:
        cmap = {
            "H": SILVER,
            "W": GREY,
            "G": FRAME_HI,
        }
    draw_bitmap(dst, WEAPON_ICONS_18X10[idx], x, y, cmap)


# ============================================================================
# SAĞ BÖLME: 5 Silah Yuvası (3 ayrı TV düğmesi yorumu)
# ============================================================================
def draw_weapon_keys_mechanical(img, selected_idx=1, show_ammo=True):
    """Seçenek A: 3B mekanik TV kanal tuşları (basılı seçili tuş + altta mermi penceresi)."""
    bevel_box(img, 275, 309, 342, 41, FRAME_LO, FRAME_MID, BAY_BG)
    weapons = [
        ("1", "---"),
        ("2", "18"),
        ("3", "64"),
        ("4", "06"),
        ("5", "12"),
    ]
    for i, (key, ammo) in enumerate(weapons):
        sel = (i == selected_idx)
        sx = 280 + i * 67
        sy = 311
        sw, sh = 64, 37
        if sel:
            # Basılı mekanik tuş: üstten gölge, alttan ışık, parlak LED çubuk
            bevel_box(img, sx, sy, sw, sh, DEEP, WHITE, SEL_BG)
            box(img, sx + 1, sy + 1, sw - 2, sh - 2, WHITE)
            rect(img, sx + 16, sy + 3, 32, 3, YEL)
            hline(img, sx + 17, sy + 3, 30, WHITE)
        else:
            # Çıkıntılı mekanik tuş
            bevel_box(img, sx, sy, sw, sh, FRAME_HI, DEEP, KEY_BG)
            hline(img, sx + 1, sy + sh - 2, sw - 2, FRAME_LO)
            rect(img, sx + 16, sy + 3, 32, 3, DEEP)
            hline(img, sx + 17, sy + 4, 30, DIM_LED)

        # Sol üstte küçük kanal / tuş numarası
        text_tiny(img, key, sx + 5, sy + 4, WHITE if sel else GREY)
        # Ortada keskin silah ikonu
        draw_weapon_icon(img, i, sx + (sw - 18) // 2, sy + (11 if show_ammo else 14), selected=sel)

        if show_ammo:
            # Altta gömülü mermi penceresi
            box(img, sx + 12, sy + 24, sw - 24, 9, FRAME_MID if sel else FRAME_LO, DEEP)
            aw = text_tiny_width(ammo)
            text_tiny(img, ammo, sx + (sw - aw) // 2, sy + 26, WHITE if sel else GREY)
        else:
            hline(img, sx + 14, sy + 31, sw - 28, FRAME_HI if sel else FRAME_LO)


def draw_weapon_keys_vfd_arcade(img, selected_idx=2):
    """Seçenek B: Arcade modu (mermi sayısı yok) — yeşil fosfor LED şeritli düz TV tuşları."""
    bevel_box(img, 275, 309, 342, 41, FRAME_LO, FRAME_HI, DEEP)
    for i in range(5):
        sel = (i == selected_idx)
        sx = 280 + i * 67
        sy = 311
        sw, sh = 64, 37
        bg = VFD_KEY_BG if sel else PANEL_BG
        border = GRN if sel else FRAME_LO
        box(img, sx, sy, sw, sh, border, bg)

        # Üstte TV kanal LED şeridi
        if sel:
            rect(img, sx + 2, sy + 2, sw - 4, 3, GRN)
            hline(img, sx + 3, sy + 2, sw - 6, VFD_HI)
        else:
            rect(img, sx + 2, sy + 2, sw - 4, 2, VFD_OFF)

        # Sol üstte küçük tuş numarası (01..05)
        text_tiny(img, f"{i + 1}", sx + 5, sy + 8, VFD_HI if sel else GREY)
        # Sağ üstte minik durum noktası
        rect(img, sx + sw - 8, sy + 8, 3, 3, GRN if sel else VFD_OFF)

        # Mermi sayısı olmadığı için ikon ortada ferah durur
        draw_weapon_icon(
            img, i, sx + (sw - 18) // 2, sy + 14,
            selected=sel, accent=VFD_HI if sel else None,
        )

        # Altta ince dokunsal tuş çizgisi (TV ön panel şeridi)
        hline(img, sx + 10, sy + sh - 5, sw - 20, VFD_MID if sel else FRAME_LO)
        hline(img, sx + 16, sy + sh - 3, sw - 32, VFD_OFF if sel else DEEP)


def draw_weapon_keys_broadcast(img, selected_idx=3, show_ammo=True):
    """Seçenek C: Üstte kesintisiz füme cam LED şeridi + altta 5 kanal seçici tuş (mermili)."""
    bevel_box(img, 275, 309, 342, 41, FRAME_LO, FRAME_MID, BAY_BG)
    # Üstte boydan boya füme LED şerit yuvası
    box(img, 280, 311, 332, 7, FRAME_HI, DEEP)
    weapons = [
        ("1", "---"),
        ("2", "18"),
        ("3", "64"),
        ("4", "06"),
        ("5", "12"),
    ]
    for i, (key, ammo) in enumerate(weapons):
        sel = (i == selected_idx)
        sx = 280 + i * 67
        sw = 64

        # Üst cam şeritte her kanal için LED göstergesi
        if i > 0:
            vline(img, sx - 2, 312, 5, FRAME_LO)
        led_x = sx + 22
        if sel:
            rect(img, led_x, 313, 20, 3, RED)
            hline(img, led_x + 1, 313, 18, WHITE)
        else:
            rect(img, led_x, 313, 20, 3, DIM_LED)

        # Altta fiziksel seçici tuş (y=320..347, 64x28)
        ky, kh = 320, 28
        if sel:
            bevel_box(img, sx, ky, sw, kh, WHITE, FRAME_HI, SEL_BG)
            hline(img, sx + 1, ky + 1, sw - 2, SILVER)
        else:
            bevel_box(img, sx, ky, sw, kh, FRAME_MID, DEEP, KEY_BG)

        # Sol üstte numara, ortada ikon, altta mermi
        text_tiny(img, key, sx + 4, ky + 3, WHITE if sel else GREY)
        draw_weapon_icon(img, i, sx + (sw - 18) // 2, ky + 4, selected=sel)

        if show_ammo:
            rect(img, sx + 10, ky + 18, sw - 20, 7, DEEP)
            aw = text_tiny_width(ammo)
            text_tiny(img, ammo, sx + (sw - aw) // 2, ky + 19, WHITE if sel else GREY)


# ============================================================================
# SEÇENEK A: Analog İbreli VU / Sinyal Göstergesi + LED Atılma + Mekanik Kanal Tuşları
# ============================================================================
def render_option_a(base):
    img = clone_frame(base)
    clear_panel_backplate(img)

    # --- SOL BÖLME (x=23..269, y=309..349) ---
    bevel_box(img, 23, 309, 247, 41, FRAME_LO, FRAME_MID, BAY_BG)

    # 1) Analog VU/Sinyal kadranı (x=26..165, y=311..347, 140x37)
    box(img, 26, 311, 140, 37, FRAME_HI, METER_BG)
    box(img, 27, 312, 138, 35, DEEP)
    hline(img, 29, 313, 134, METER_GLARE)  # üst cam parıltısı

    # Kadran sol-üst etiketi
    text_tiny(img, "HP", 32, 316, GREY)

    # Yarım daire ölçek yayı (merkez cx=90, cy=344, açı -155°..-25°)
    cx, cy = 90, 344
    r_arc = 26
    for deg in range(-155, -24, 2):
        rad = math.radians(deg)
        px = int(round(cx + math.cos(rad) * r_arc))
        py = int(round(cy + math.sin(rad) * r_arc))
        # Sol bölge (az can) kırmızı, orta sarı, sağ beyaz/yeşil
        if deg < -125:
            col = RED
        elif deg < -95:
            col = YEL
        else:
            col = SILVER
        put_px(img, px, py, col)
        # İç gölge yayı
        px2 = int(round(cx + math.cos(rad) * (r_arc - 1)))
        py2 = int(round(cy + math.sin(rad) * (r_arc - 1)))
        put_px(img, px2, py2, col if deg < -125 else METER_ARC)

    # Kadran çentikleri (7 ana çentik)
    for ti in range(7):
        deg = -155 + ti * (130.0 / 6.0)
        rad = math.radians(deg)
        x0 = cx + math.cos(rad) * (r_arc - 4)
        y0 = cy + math.sin(rad) * (r_arc - 4)
        x1 = cx + math.cos(rad) * r_arc
        y1 = cy + math.sin(rad) * r_arc
        tcol = RED if ti <= 1 else (YEL if ti == 2 else WHITE)
        draw_line(img, x0, y0, x1, y1, tcol)

    # İbre: 120 / 150 (%80 -> -51°)
    hp_ratio = 120.0 / 150.0
    needle_deg = -155.0 + hp_ratio * 130.0
    nrad = math.radians(needle_deg)
    nx = cx + math.cos(nrad) * (r_arc - 3)
    ny = cy + math.sin(nrad) * (r_arc - 3)
    draw_line(img, cx + 1, cy, nx + 1, ny, DEEP)  # gölge
    draw_line(img, cx, cy, nx, ny, RED)
    # Metal ibre eksen kapağı
    circle_fill(img, cx, cy, 3, FRAME_HI)
    circle_fill(img, cx, cy, 1.5, SILVER)

    # Kadran sağında küçük gömülü sayısal ekran ("120")
    box(img, 134, 326, 27, 15, FRAME_LO, DEEP)
    seg_number_sm(img, "120", 137, 329, WHITE, DIM_LED, gap=2)
    text_tiny(img, "150", 142, 316, FRAME_HI)

    # 2) Atılma LED Modülü (x=170..266, y=311..347, 97x37)
    bevel_box(img, 170, 311, 97, 37, FRAME_LO, FRAME_HI, PANEL_BG)
    text_tiny(img, "DSH", 176, 316, GREY)
    # Sağ üstte küçük hazır pilot LED'i
    box(img, 249, 315, 11, 7, FRAME_MID, DEEP)
    rect(img, 251, 317, 7, 3, GRN)
    put_px(img, 252, 317, VFD_HI)

    # 5'li gömülü donanım LED yuvası (hepsi dolu = hazır)
    box(img, 175, 326, 87, 16, FRAME_HI, DEEP)
    for i in range(5):
        lx = 180 + i * 16
        ly = 329
        box(img, lx, ly, 13, 10, FRAME_MID, WHITE)
        hline(img, lx + 1, ly + 1, 11, WHITE)
        hline(img, lx + 1, ly + 8, 11, SILVER)
        put_px(img, lx + 2, ly + 2, WHITE)

    # --- SAĞ BÖLME: Mekanik TV kanal tuşları (Normal tur, mermili) ---
    draw_weapon_keys_mechanical(img, selected_idx=1, show_ammo=True)
    return img


# ============================================================================
# SEÇENEK B: Yeşil Fosfor VFD Segment Ekran + Arcade Kanal Tuşları (Mermisiz)
# ============================================================================
def render_option_b(base):
    img = clone_frame(base)
    clear_panel_backplate(img)

    # --- SOL BÖLME: Geniş gömülü cam VFD ekran (x=23..269, y=309..349) ---
    bevel_box(img, 23, 309, 247, 41, FRAME_HI, DEEP, BAY_BG)
    # Füme cam çerçeve (x=26..266, y=311..347, 241x37)
    box(img, 26, 311, 241, 37, FRAME_MID, VFD_BG)
    box(img, 27, 312, 239, 35, DEEP)
    hline(img, 29, 313, 235, VFD_GLARE)  # üst cam yansıması

    # Sol kısım: "HP" + büyük 8x15 yeşil fosfor 7-segment "150"
    text_tiny(img, "HP", 34, 315, VFD_MID)
    seg_number_lg(img, "150", 34, 323, GRN, VFD_OFF, gap=3, hi_col=VFD_HI)

    # Cam içi ince dikey ayraç
    vline(img, 82, 315, 29, VFD_OFF)

    # Sağ-üst: 12 dilimli yeşil fosfor dolum çubuğu (150/150 dolu)
    for i in range(12):
        bx = 90 + i * 14
        by = 316
        rect(img, bx, by, 11, 10, GRN)
        hline(img, bx, by, 11, VFD_HI)
        # VFD tarama çizgisi dokusu
        for sy in range(by + 2, by + 10, 2):
            hline(img, bx, sy, 11, VFD_MID)
    # Alt ölçek çentikleri
    for tick in (0, 4, 8, 12):
        tx = 90 + tick * 14 - (2 if tick == 12 else 0)
        vline(img, tx, 327, 2, VFD_MID)

    # Cam içi yatay ayraç
    hline(img, 88, 331, 172, VFD_OFF)

    # Sağ-alt: Atılma VFD dolum göstergesi (dolmakta: 5/8)
    text_tiny(img, "DSH", 90, 337, VFD_MID)
    for i in range(8):
        bx = 112 + i * 14
        lit = i < 5
        rect(img, bx, 336, 11, 7, GRN if lit else VFD_OFF)
        if lit:
            hline(img, bx, 336, 11, VFD_HI)
            hline(img, bx, 339, 11, VFD_MID)
    # Sağda küçük sarı "CHG" dolum göstergesi
    box(img, 228, 335, 31, 9, VFD_MID, DEEP)
    text_tiny(img, "CHG", 238, 337, YEL)
    rect(img, 231, 338, 3, 3, YEL)

    # --- SAĞ BÖLME: Arcade modu (mermi sayısı yok) ---
    draw_weapon_keys_vfd_arcade(img, selected_idx=2)
    return img


# ============================================================================
# SEÇENEK C: Anten "SİNYAL" Çubukları + "REC" Lambası + Yayın Kanal Seçici
# ============================================================================
def render_option_c(base):
    img = clone_frame(base)
    clear_panel_backplate(img)

    # --- SOL BÖLME (x=23..269, y=309..349) ---
    bevel_box(img, 23, 309, 247, 41, FRAME_LO, FRAME_MID, BAY_BG)

    # 1) SİNYAL (Can) modülü (x=26..182, y=311..347, 157x37)
    box(img, 26, 311, 157, 37, FRAME_HI, DEEP)
    box(img, 27, 312, 155, 35, PANEL_BG)
    hline(img, 29, 313, 151, FRAME_LO)

    # Sol taraf: küçük anten ikonu + "SIG" + 5x9 sayısal değer ("110")
    draw_bitmap(img, ANTENNA_ICON_11X9, 32, 315, {"W": WHITE, "G": GREY, "D": DEEP})
    text_tiny(img, "SIG", 46, 317, GREY)
    seg_number_sm(img, "110", 33, 331, WHITE, DIM_LED, gap=2)

    # Sağ taraf: 8 kademeli yükselen sinyal çubuğu (110/150 -> 6 çubuk yanık)
    base_y = 343
    for i in range(8):
        bx = 74 + i * 13
        bh = 6 + i * 3  # 6..27 px
        by = base_y - bh + 1
        lit = i < 6
        if lit:
            if i == 0:
                col, top_c = RED, WHITE
            elif i == 1:
                col, top_c = YEL, WHITE
            else:
                col, top_c = SILVER, WHITE
            rect(img, bx, by, 10, bh, col)
            hline(img, bx, by, 10, top_c)
            vline(img, bx + 9, by + 1, bh - 1, GREY if i >= 2 else col)
        else:
            box(img, bx, by, 10, bh, FRAME_LO, DEEP)

    # 2) "REC" Lambası tarzı Atılma Modülü (x=187..266, y=311..347, 80x37)
    bevel_box(img, 187, 311, 80, 37, FRAME_LO, FRAME_HI, PANEL_BG)

    # Yuvarlak krom çerçeveli kırmızı REC / pilot lambası (merkez 209, 329)
    lx, ly = 209, 329
    circle_fill(img, lx, ly, 12, DEEP)
    circle_ring(img, lx, ly, 11, 9, FRAME_HI)
    circle_ring(img, lx, ly, 10, 9.2, GREY)
    put_px(img, lx - 7, ly - 7, WHITE)
    circle_fill(img, lx, ly, 8, DEEP)
    circle_fill(img, lx, ly, 7, RED)
    # Alt yarım gölge + sol-üst cam parıltısı
    for dy in range(2, 7):
        for dx in range(-6, 7):
            if dx * dx + dy * dy <= 49 and dx * dx + (dy - 1) * (dy - 1) > 20:
                put_px(img, lx + dx, ly + dy, RED_DARK)
    rect(img, lx - 4, ly - 4, 2, 2, WHITE)
    put_px(img, lx - 2, ly - 5, WHITE)

    # Lambanın sağında "DSH" + 3'lü dolum LED'i (hazır)
    text_tiny(img, "DSH", 232, 316, WHITE)
    for i in range(3):
        px = 228 + i * 11
        box(img, px, 326, 9, 8, FRAME_MID, RED)
        hline(img, px + 1, 327, 7, WHITE)
    # Alt süs havalandırma çizgisi
    hline(img, 228, 339, 31, DEEP)
    hline(img, 228, 340, 31, FRAME_LO)

    # --- SAĞ BÖLME: Yayın konsolu kanal seçici (Normal tur, mermili) ---
    draw_weapon_keys_broadcast(img, selected_idx=3, show_ammo=True)
    return img


# ============================================================================
# Taslak sayfasını birleştir (3 görünüm alt alta, üstlerinde başlık)
# ============================================================================
def main():
    base = build_base_frame()
    views = [
        ("A - ANALOG VU IBRELI + KANAL TUSLARI (MERMILI)", render_option_a(base)),
        ("B - YESIL FOSFOR VFD + DOKUNMATIK TUS (ARCADE)", render_option_b(base)),
        ("C - ANTEN SINYAL CUBUGU + REC LAMBA (MERMILI)", render_option_c(base)),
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
