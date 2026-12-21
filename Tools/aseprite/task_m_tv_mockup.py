"""Görev M: TV kasası tasarımı — 3 seçenekli 1x (640x360) taslak sayfası.

Kullanım:
  python Tools/aseprite/task_m_tv_mockup.py
  python Tools/aseprite/task_m_tv_mockup.py <oyun_karesi.png> <cikti.png>

Varsayılan girdi : docs/mockups/CRT/oyun_karesi.png
Varsayılan çıktı : docs/mockups/M/tv_kasasi.png
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, png  # noqa: E402
from crt_mockup import curved, fit_scale, read_png  # noqa: E402

# Referans çözünürlük ve değişmez düzen (sol-alt köşeden kesirler)
W, H = 640, 360

# Ekran ağzı: x 0.03-0.97, y 0.17-0.965
SX = round(0.03 * W)           # 19
SX1 = round(0.97 * W)          # 621
SCW = SX1 - SX                 # 602
SY = round((1.0 - 0.965) * H)  # 13
SY1 = round((1.0 - 0.17) * H)  # 299
SCH = SY1 - SY                 # 286

# Alt panel: x 0.03-0.97, y 0.02-0.15
PX = round(0.03 * W)           # 19
PX1 = round(0.97 * W)          # 621
PW = PX1 - PX                  # 602
PY = round((1.0 - 0.15) * H)   # 306
PY1 = round((1.0 - 0.02) * H)  # 353
PH = PY1 - PY                  # 47

# Oyun renkleri (docs/tasks/M-tv-kasasi.md)
RED = (0xFF, 0x4D, 0x5E)
BLUE = (0x4D, 0xA6, 0xFF)
YEL = (0xFF, 0xD8, 0x4D)
GRN = (0x5C, 0xE0, 0x7A)
WHITE = (0xF2, 0xF2, 0xF2)
LIGHT_GREY = (0xC9, 0xCC, 0xD9)
GREY = (0x8A, 0x8F, 0xA8)
DARK_OUT = (0x0E, 0x10, 0x18)

# 3x5 / 4x5 kompakt piksel yazı tipi (başlıklar ve örnek arayüz sayıları için)
FONT = {
    "A": ["010", "101", "111", "101", "101"],
    "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"],
    "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"],
    "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"],
    "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"],
    "J": ["001", "001", "001", "101", "010"],
    "K": ["101", "101", "110", "101", "101"],
    "L": ["100", "100", "100", "100", "111"],
    "M": ["10001", "11011", "10101", "10001", "10001"],
    "N": ["1001", "1101", "1011", "1001", "1001"],
    "O": ["010", "101", "101", "101", "010"],
    "P": ["110", "101", "110", "100", "100"],
    "Q": ["010", "101", "101", "111", "011"],
    "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"],
    "W": ["10001", "10001", "10101", "11011", "10001"],
    "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"],
    "Z": ["111", "001", "010", "100", "111"],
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
    ":": ["0", "1", "0", "1", "0"],
    "-": ["000", "000", "111", "000", "000"],
    "+": ["000", "010", "111", "010", "000"],
    "(": ["01", "10", "10", "10", "01"],
    ")": ["10", "01", "01", "01", "10"],
    "'": ["1", "1", "0", "0", "0"],
    ".": ["0", "0", "0", "0", "1"],
    "/": ["001", "001", "010", "100", "100"],
}


def clamp_rgb(r, g, b):
    return (max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b))))


def mix(c1, c2, t):
    return clamp_rgb(
        c1[0] + (c2[0] - c1[0]) * t,
        c1[1] + (c2[1] - c1[1]) * t,
        c1[2] + (c2[2] - c1[2]) * t,
    )


def scale_col(c, f):
    return clamp_rgb(c[0] * f, c[1] * f, c[2] * f)


def canvas(w, h, c):
    return [[c] * w for _ in range(h)]


def put(dst, x, y, c):
    if 0 <= y < len(dst) and 0 <= x < len(dst[0]):
        dst[y][x] = c


def rect(dst, x0, y0, w, h, c):
    H0, W0 = len(dst), len(dst[0])
    x_start = max(0, x0)
    x_end = min(W0, x0 + w)
    y_start = max(0, y0)
    y_end = min(H0, y0 + h)
    for y in range(y_start, y_end):
        row = dst[y]
        for x in range(x_start, x_end):
            row[x] = c


def frame(dst, x0, y0, w, h, c):
    rect(dst, x0, y0, w, 1, c)
    rect(dst, x0, y0 + h - 1, w, 1, c)
    rect(dst, x0, y0, 1, h, c)
    rect(dst, x0 + w - 1, y0, 1, h, c)


def bevel_rect(dst, x0, y0, w, h, hi, lo):
    """Üst/sol parlak, alt/sağ gölge 1 px pahlı çerçeve."""
    rect(dst, x0, y0, w, 1, hi)
    rect(dst, x0, y0, 1, h, hi)
    rect(dst, x0, y0 + h - 1, w, 1, lo)
    rect(dst, x0 + w - 1, y0, 1, h, lo)


def rrect(dst, x0, y0, w, h, r, c):
    H0, W0 = len(dst), len(dst[0])
    r2 = r * r
    for y in range(max(0, y0), min(H0, y0 + h)):
        dy = max(y0 + r - y, 0, y - (y0 + h - 1 - r))
        row = dst[y]
        for x in range(max(0, x0), min(W0, x0 + w)):
            dx = max(x0 + r - x, 0, x - (x0 + w - 1 - r))
            if dx * dx + dy * dy <= r2:
                row[x] = c


def text(dst, s, x, y, c, k=2):
    for ch in s.upper():
        g = FONT.get(ch)
        if g:
            for gy, line in enumerate(g):
                for gx, bit in enumerate(line):
                    if bit == "1":
                        rect(dst, x + gx * k, y + gy * k, k, k, c)
            x += (len(g[0]) + 1) * k
        else:
            x += 3 * k


def blit(dst, src, ox, oy):
    for y, row in enumerate(src):
        drow = dst[oy + y]
        for x, c in enumerate(row):
            drow[ox + x] = c


# ---------------------------------------------------------------------------
# Ekran ağzı: bombeli görüntü + derin gömülü cam kenarı (iç gölge + kalın kenar)
# ---------------------------------------------------------------------------
def build_screen_mask(scr):
    """Ekran ağzının bombeli maskesi + kenar mesafesi (iç/dış gölge için)."""
    h = len(scr)
    w = len(scr[0])
    # Yuvarlak köşe kırpması + bombeli sınır
    r = 16
    r2 = r * r
    mask = [[False] * w for _ in range(h)]
    for y in range(h):
        dy = max(r - y, 0, y - (h - 1 - r))
        srow = scr[y]
        mrow = mask[y]
        for x in range(w):
            if srow[x] is None:
                continue
            dx = max(r - x, 0, x - (w - 1 - r))
            if dx * dx + dy * dy <= r2:
                mrow[x] = True
    return mask


def blit_crt_screen(dst, scr, mask, rim_dark, rim_mid, rim_hi, rim_outer):
    """Bombeli oyun karesini derin gömülü cam çerçevesiyle (SX, SY) içine yerleştirir."""
    # 1) Dış gömme yuvası (4 px kalın pahlı yuva; alt panelle çakışmaz)
    rrect(dst, SX - 4, SY - 4, SCW + 8, SCH + 8, 19, rim_outer)
    rrect(dst, SX - 3, SY - 3, SCW + 6, SCH + 6, 18, rim_mid)
    rrect(dst, SX - 2, SY - 2, SCW + 4, SCH + 4, 17, rim_dark)
    # Alt ve sağ iç kenar yansıması (ışık üst-soldan gelir)
    for x in range(SX + 14, SX1 - 14):
        put(dst, x, SY1 + 2, rim_hi)
        put(dst, x, SY - 3, rim_dark)
    for y in range(SY + 14, SY1 - 14):
        put(dst, SX1 + 2, y, rim_hi)
        put(dst, SX - 3, y, rim_dark)

    # 2) Ekran ağzı içi: siyah cam boşluğu + bombeli görüntü + iç gölge
    rrect(dst, SX - 1, SY - 1, SCW + 2, SCH + 2, 17, (8, 9, 13))
    for y in range(SCH):
        mrow = mask[y]
        srow = scr[y]
        drow = dst[SY + y]
        for x in range(SCW):
            if not mrow[x]:
                continue
            col = srow[x]
            # Kenara yakın piksellere derinlik veren iç gölge (camın kasaya gömülme hissi)
            # Üst ve sol kenarda daha belirgin (3 px), alt ve sağda hafif (2 px)
            top_edge = y < 3 or not mask[y - 3][x]
            left_edge = x < 3 or not mask[y][x - 3]
            near1 = (
                y == 0 or y == SCH - 1 or x == 0 or x == SCW - 1
                or not mask[y - 1][x] or not mask[y + 1][x]
                or not mask[y][x - 1] or not mask[y][x + 1]
            )
            near2 = (
                y < 2 or y >= SCH - 2 or x < 2 or x >= SCW - 2
                or not mask[y - 2][x] or not mask[y + 2][x]
                or not mask[y][x - 2] or not mask[y][x + 2]
            )
            if near1:
                col = scale_col(col, 0.42 if (top_edge or left_edge) else 0.62)
            elif near2:
                col = scale_col(col, 0.70 if (top_edge or left_edge) else 0.85)
            elif top_edge or left_edge:
                col = scale_col(col, 0.88)

            # Sol-üst cam köşesinde çok ince 1 px yansıma parıltısı
            if 5 <= y <= 13 and 8 <= x <= 26 and abs((x - 8) + (y - 5) * 2 - 14) <= 1:
                col = mix(col, (220, 232, 255), 0.14)

            drow[SX + x] = col


# ---------------------------------------------------------------------------
# Alt panel örnek arayüzü (okunurluk testi: can barı + atılma + 4 sayaç + 3 kart)
# ---------------------------------------------------------------------------
def draw_heart(dst, x, y):
    rows = [
        "..OO...OO..",
        ".ORRO.ORRO.",
        "ORHROORRRRO",
        "ORRRRRRRRRO",
        "ORRRRRRRRRO",
        ".ORRRRRRRO.",
        "..ORRRRRO..",
        "...ORRRO...",
        "....ORO....",
        ".....O.....",
    ]
    pal = {"O": DARK_OUT, "R": RED, "H": (0xFF, 0xB8, 0xC0)}
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != ".":
                put(dst, x + i, y + j, pal[ch])


def draw_dash_icon(dst, x, y):
    # 16x16 atılma ikonu (beyaz/açık gri çift ok, sade koyu yuva)
    rect(dst, x, y, 16, 16, (18, 20, 28))
    frame(dst, x, y, 16, 16, GREY)
    rect(dst, x + 1, y + 1, 14, 1, (32, 35, 48))
    glyph = [
        "..LL...WW...",
        "...LL...WW..",
        "....LL...WW.",
        ".....LL...WW",
        ".....LL...WW",
        "....LL...WW.",
        "...LL...WW..",
        "..LL...WW...",
    ]
    pal = {"W": WHITE, "L": LIGHT_GREY}
    for j, r in enumerate(glyph):
        for i, ch in enumerate(r):
            if ch != ".":
                put(dst, x + 2 + i, y + 4 + j, pal[ch])


def draw_weapon_card(dst, x, y, selected, weapon_kind):
    # 26x34 silah kartı
    cw, ch = 26, 34
    border = WHITE if selected else GREY
    inner_bg = (22, 24, 34) if selected else (16, 17, 24)
    rect(dst, x - 1, y - 1, cw + 2, ch + 2, DARK_OUT)
    rect(dst, x, y, cw, ch, border)
    rect(dst, x + 1, y + 1, cw - 2, ch - 2, inner_bg)
    # Kart üst şeridi
    rect(dst, x + 2, y + 2, cw - 4, 4, (44, 48, 66) if selected else (28, 30, 42))
    # Silah silueti (beyaz/açık gri; seçilide kırmızı vurgu)
    hi = WHITE if selected else LIGHT_GREY
    mid = RED if selected else GREY
    if weapon_kind == 0:
        # Pompalı silueti
        rect(dst, x + 5, y + 14, 15, 3, hi)
        rect(dst, x + 7, y + 17, 8, 2, mid)
        rect(dst, x + 5, y + 17, 3, 5, hi)
    elif weapon_kind == 1:
        # Tüfek / darbeli silah silueti
        rect(dst, x + 4, y + 13, 17, 3, hi)
        rect(dst, x + 17, y + 12, 4, 5, mid)
        rect(dst, x + 9, y + 16, 4, 4, hi)
        rect(dst, x + 5, y + 16, 3, 6, hi)
    else:
        # Keskin nişancı silueti
        rect(dst, x + 3, y + 15, 19, 2, hi)
        rect(dst, x + 8, y + 12, 7, 2, mid)
        rect(dst, x + 5, y + 17, 4, 4, hi)
    # Alt mini çubuk (seçili kart göstergesi)
    if selected:
        rect(dst, x + 5, y + ch - 5, cw - 10, 2, WHITE)
    else:
        rect(dst, x + 7, y + ch - 5, cw - 14, 1, (54, 58, 76))


def draw_sample_hud(dst):
    """Alt panel (PX..PX1, PY..PY1) içine örnek arayüz öğelerini çizer."""
    # 1) Solda can barı (~150 px) ve atılma ikonu
    hx, hy = PX + 10, PY + 18
    draw_heart(dst, hx, hy)
    bx, by, bw, bh = hx + 15, hy, 114, 10
    rect(dst, bx - 1, by - 1, bw + 2, bh + 2, DARK_OUT)
    frame(dst, bx, by, bw, bh, (86, 92, 114))
    rect(dst, bx + 1, by + 1, bw - 2, bh - 2, (12, 13, 19))
    fill_w = int((bw - 4) * 0.74)
    rect(dst, bx + 2, by + 2, fill_w, bh - 4, WHITE)
    rect(dst, bx + 2, by + bh - 3, fill_w, 1, LIGHT_GREY)
    draw_dash_icon(dst, bx + bw + 9, PY + 15)

    # 2) Ortada 4 renk sayacı
    counters = [(RED, "124"), (BLUE, "117"), (YEL, "119"), (GRN, "116")]
    cx0 = 216
    stride = 56
    for i, (col, num) in enumerate(counters):
        cx = cx0 + i * stride
        cy = PY + 18
        rect(dst, cx - 1, cy - 1, 11, 11, DARK_OUT)
        rect(dst, cx, cy, 9, 9, col)
        rect(dst, cx + 1, cy + 1, 3, 2, mix(col, WHITE, 0.45))
        text(dst, num, cx + 13, cy, col, 2)

    # 3) Sağda 3 silah kartı (26x34, yelpaze ~140 px alan)
    draw_weapon_card(dst, 476, PY + 8, selected=False, weapon_kind=0)
    draw_weapon_card(dst, 514, PY + 5, selected=True, weapon_kind=1)
    draw_weapon_card(dst, 552, PY + 8, selected=False, weapon_kind=2)


# ---------------------------------------------------------------------------
# SEÇENEK A: 80'ler Ahşap Kaplamalı TV (Koyu Ceviz + Krom Şerit)
# ---------------------------------------------------------------------------
def render_option_a(scr, mask):
    WOOD_DARK = (30, 19, 14)
    WOOD_BASE = (46, 30, 22)
    WOOD_MID = (58, 38, 27)
    WOOD_HI = (72, 49, 35)
    WOOD_DEEP = (22, 14, 10)
    CHROME_HI = (196, 202, 212)
    CHROME_MID = (138, 144, 156)
    CHROME_LO = (74, 78, 88)
    PANEL_BG = (16, 15, 19)

    img = canvas(W, H, WOOD_BASE)

    # Pürüzsüz yatay ceviz damarları (deterministik, gürültüsüz)
    for y in range(H):
        row = img[y]
        band = math.sin(y * 0.22) * 0.5 + math.sin(y * 0.07 + 1.2) * 0.5
        for x in range(W):
            wave = math.sin(x * 0.018 + y * 0.04) * 0.35 + band
            if wave > 0.55:
                row[x] = WOOD_HI
            elif wave > 0.15:
                row[x] = WOOD_MID
            elif wave < -0.45:
                row[x] = WOOD_DARK

    # Dış kasa pahı (üst/sol sıcak ışık, alt/sağ koyu gölge)
    rect(img, 0, 0, W, 2, WOOD_HI)
    rect(img, 0, 0, 2, H, WOOD_MID)
    rect(img, 0, H - 2, W, 2, WOOD_DEEP)
    rect(img, W - 2, 0, 2, H, WOOD_DEEP)

    # İnce krom dış çıta (3 px içeride)
    frame(img, 3, 3, W - 6, H - 6, CHROME_LO)
    rect(img, 3, 3, W - 6, 1, CHROME_HI)
    rect(img, 3, 3, 1, H - 6, CHROME_MID)

    # Yan ahşap yanaklarda retro detaylar: solda ince hoparlör ızgarası, sağda kanal düğmeleri + kehribar güç LED'i
    for sy in range(44, 260, 5):
        rect(img, 6, sy, 8, 2, WOOD_DEEP)
        rect(img, 6, sy + 2, 8, 1, WOOD_HI)
    # Sağ yanak: 2 küçük krom çevirme düğmesi + güç ışığı
    for ky in (238, 264):
        rrect(img, 625, ky, 10, 10, 4, WOOD_DEEP)
        rrect(img, 626, ky + 1, 8, 8, 3, CHROME_MID)
        rect(img, 628, ky + 2, 4, 2, CHROME_HI)
        rect(img, 629, ky + 4, 2, 4, WOOD_DEEP)
    # Kehribar güç ışığı (sağ alt yanak)
    rect(img, 627, 326, 7, 7, WOOD_DEEP)
    rect(img, 628, 327, 5, 5, (140, 86, 28))
    rect(img, 629, 328, 3, 3, (242, 178, 72))
    put(img, 629, 328, (255, 232, 168))

    # Ekran ağzı (ince krom çerçeve + koyu gömülü iç yuva)
    rrect(img, SX - 5, SY - 5, SCW + 10, SCH + 10, 20, CHROME_MID)
    blit_crt_screen(
        img, scr, mask,
        rim_dark=(16, 14, 17),
        rim_mid=(32, 29, 34),
        rim_hi=(68, 64, 72),
        rim_outer=(24, 18, 16),
    )

    # Alt panel: koyu füme akrilik zemin + ince krom çerçeve + sağ uçta sade hoparlör şeridi
    rect(img, PX - 2, PY - 2, PW + 4, PH + 4, CHROME_LO)
    bevel_rect(img, PX - 1, PY - 1, PW + 2, PH + 2, CHROME_MID, CHROME_HI)
    rect(img, PX, PY, PW, PH, PANEL_BG)
    # Panel üstünde hafif iç gölge
    rect(img, PX, PY, PW, 2, (10, 9, 12))
    # Panelin en sağında çok ince dekoratif hoparlör/düğme süsü (kartları bozmadan)
    for gy in range(PY + 10, PY1 - 9, 4):
        rect(img, PX1 - 24, gy, 16, 1, (34, 32, 38))
        rect(img, PX1 - 24, gy + 1, 16, 1, (10, 9, 12))

    # Alt dudakta küçük krom marka rozeti
    rect(img, W // 2 - 18, H - 5, 36, 3, CHROME_LO)
    rect(img, W // 2 - 17, H - 4, 34, 1, CHROME_HI)

    draw_sample_hud(img)
    return img


# ---------------------------------------------------------------------------
# SEÇENEK B: Koyu Antrasit Plastik (İnce Kabartma Çizgiler, Köşelerde Vida, Güç Işığı)
# ---------------------------------------------------------------------------
def draw_screw(dst, cx, cy):
    """5x5 gömülü metal vida."""
    rrect(dst, cx - 3, cy - 3, 7, 7, 3, (16, 17, 23))
    rrect(dst, cx - 2, cy - 2, 5, 5, 2, (70, 74, 88))
    put(dst, cx - 1, cy - 1, (118, 124, 142))
    # Yıldız/yarıklı baş
    rect(dst, cx - 1, cy, 3, 1, (26, 28, 36))
    rect(dst, cx, cy - 1, 1, 3, (26, 28, 36))


def render_option_b(scr, mask):
    BODY = (34, 36, 44)
    BODY_HI = (54, 58, 70)
    BODY_MID = (43, 46, 56)
    BODY_LO = (23, 25, 32)
    GROOVE = (17, 18, 24)
    PANEL_BG = (15, 16, 22)

    img = canvas(W, H, BODY)

    # Dış pahlı kalıp kenarı
    rect(img, 0, 0, W, 2, BODY_HI)
    rect(img, 0, 0, 2, H, BODY_MID)
    rect(img, 0, H - 2, W, 2, BODY_LO)
    rect(img, W - 2, 0, 2, H, BODY_LO)

    # İnce kabartma panel çizgileri (endüstriyel monitör kalıp dikişleri)
    frame(img, 3, 3, W - 6, H - 6, GROOVE)
    bevel_rect(img, 4, 4, W - 8, H - 8, BODY_MID, BODY_LO)

    # Üst ve yanlarda simetrik havalandırma / kabartma olukları
    for x in range(110, 240, 8):
        rect(img, x, 2, 5, 2, GROOVE)
        rect(img, x, 4, 5, 1, BODY_HI)
    for x in range(400, 530, 8):
        rect(img, x, 2, 5, 2, GROOVE)
        rect(img, x, 4, 5, 1, BODY_HI)
    for y in range(60, 140, 6):
        rect(img, 6, y, 7, 2, GROOVE)
        rect(img, 6, y + 2, 7, 1, BODY_MID)
        rect(img, W - 13, y, 7, 2, GROOVE)
        rect(img, W - 13, y + 2, 7, 1, BODY_MID)

    # Yatay gövde birleşim oluğu (ekran ile alt panel arası)
    rect(img, 5, SY1 + 3, W - 10, 1, GROOVE)
    rect(img, 5, SY1 + 4, W - 10, 1, BODY_HI)

    # 4 köşede gömülü vida
    draw_screw(img, 9, 8)
    draw_screw(img, W - 10, 8)
    draw_screw(img, 9, H - 12)
    draw_screw(img, W - 10, H - 12)

    # Sağ altta güç ışığı + küçük gömülü güç düğmesi
    rect(img, 625, 314, 9, 10, GROOVE)
    rect(img, 626, 315, 7, 8, BODY_MID)
    rect(img, 627, 316, 5, 1, BODY_HI)
    # Yeşil güç LED'i (ince hale)
    rect(img, 626, 328, 7, 7, (16, 30, 22))
    rect(img, 627, 329, 5, 5, (42, 130, 70))
    rect(img, 628, 330, 3, 3, GRN)
    put(img, 628, 330, (200, 255, 214))

    # Alt panel: gömülü sade koyu antrasit yuva + çok hafif bölge ayırıcılar
    rect(img, PX - 2, PY - 2, PW + 4, PH + 4, GROOVE)
    bevel_rect(img, PX - 1, PY - 1, PW + 2, PH + 2, BODY_LO, BODY_HI)
    rect(img, PX, PY, PW, PH, PANEL_BG)
    rect(img, PX, PY, PW, 2, (10, 11, 16))
    # Can / Sayaç / Kartlar arası silik teknik çizgiler (okunurluğu destekler)
    for dx in (202, 454):
        rect(img, dx, PY + 7, 1, PH - 14, (28, 30, 40))
        rect(img, dx + 1, PY + 7, 1, PH - 14, (11, 12, 17))

    # Ekran ağzı: derin kademeli antrasit çerçeve
    blit_crt_screen(
        img, scr, mask,
        rim_dark=(14, 15, 21),
        rim_mid=(26, 28, 36),
        rim_hi=(60, 64, 78),
        rim_outer=(20, 22, 29),
    )

    draw_sample_hud(img)
    return img


# ---------------------------------------------------------------------------
# SEÇENEK C: Atari Kabini Havası (Koyu Kasa + İnce 4 Renkli Neon Şerit + Kontrol Paneli)
# ---------------------------------------------------------------------------
def draw_neon_segment_v(dst, x, y0, y1, col):
    """1 px parlak neon çekirdek + 1 px yumuşak koyu ışıma (dikey)."""
    glow = mix((20, 21, 30), col, 0.28)
    for y in range(y0, y1):
        put(dst, x - 1, y, glow)
        put(dst, x, y, col)
        put(dst, x + 1, y, glow)


def draw_neon_segment_h(dst, x0, x1, y, col):
    """1 px parlak neon çekirdek + 1 px yumuşak koyu ışıma (yatay)."""
    glow = mix((20, 21, 30), col, 0.28)
    for x in range(x0, x1):
        put(dst, x, y - 1, glow)
        put(dst, x, y, col)
        put(dst, x, y + 1, glow)


def render_option_c(scr, mask):
    CAB_DARK = (16, 17, 25)
    CAB_BASE = (22, 24, 35)
    CAB_MID = (32, 35, 50)
    CAB_HI = (48, 52, 74)
    DECK_BG = (14, 15, 22)
    DECK_LIP = (40, 44, 62)

    img = canvas(W, H, CAB_BASE)

    # Dış kabin kenarı (T-molding hissi)
    rect(img, 0, 0, W, 2, CAB_HI)
    rect(img, 0, 0, 2, H, CAB_MID)
    rect(img, 0, H - 2, W, 2, CAB_DARK)
    rect(img, W - 2, 0, 2, H, CAB_DARK)

    # Üstte ince 4 renkli neon şerit (oyunun önüne geçmeyen 1 px parlak çizgi, 4 eşit parça)
    seg_w = (SCW - 24) // 4
    sx_neon = SX + 12
    for i, col in enumerate((RED, BLUE, YEL, GRN)):
        x0 = sx_neon + i * seg_w + 4
        x1 = sx_neon + (i + 1) * seg_w - 4
        draw_neon_segment_h(img, x0, x1, 4, col)

    # Sol ve sağ kabin kenarlarında ince dikey neon şeritler (üst yarı kırmızı/mavi, alt yarı sarı/yeşil)
    draw_neon_segment_v(img, 5, 28, 148, RED)
    draw_neon_segment_v(img, 5, 158, 280, BLUE)
    draw_neon_segment_v(img, W - 6, 28, 148, YEL)
    draw_neon_segment_v(img, W - 6, 158, 280, GRN)

    # Kabin içi köşe destek plakaları (perçinli koyu metal)
    for bx, by in ((2, 2), (W - 14, 2)):
        rect(img, bx, by, 12, 8, CAB_MID)
        bevel_rect(img, bx, by, 12, 8, CAB_HI, CAB_DARK)
        put(img, bx + 2, by + 2, CAB_DARK)
        put(img, bx + 9, by + 2, CAB_DARK)

    # Alt bölüm: atari kontrol paneli (eğimli metal üst dudak + koyu panel yüzeyi + yan mini tuşlar)
    # Ekran ile kontrol paneli arası eğimli metal şerit
    rect(img, 2, SY1 + 2, W - 4, 2, CAB_DARK)
    rect(img, 2, SY1 + 4, W - 4, 2, DECK_LIP)
    rect(img, 2, SY1 + 6, W - 4, 1, CAB_HI)

    # Kontrol paneli gövdesi
    rect(img, PX - 2, PY - 2, PW + 4, PH + 4, CAB_DARK)
    bevel_rect(img, PX - 1, PY - 1, PW + 2, PH + 2, CAB_HI, CAB_DARK)
    rect(img, PX, PY, PW, PH, DECK_BG)
    # Kontrol paneli üst kenarında ince yansıma ve alt kenarda hafif gölge
    rect(img, PX, PY, PW, 1, (24, 27, 40))
    rect(img, PX, PY1 - 2, PW, 2, (9, 10, 15))
    # Kontrol paneli köşe cıvataları (panelin dört köşesinde 2x2)
    for rx, ry in ((PX + 2, PY + 2), (PX1 - 4, PY + 2), (PX + 2, PY1 - 4), (PX1 - 4, PY1 - 4)):
        rect(img, rx, ry, 2, 2, (56, 60, 82))
        put(img, rx + 1, ry + 1, CAB_DARK)

    # Sol yanakta küçük jeton yuvası süsü, sağ yanakta 2 küçük arcade servis düğmesi
    rect(img, 5, 316, 9, 26, CAB_DARK)
    frame(img, 5, 316, 9, 26, CAB_MID)
    rect(img, 9, 321, 2, 10, (70, 74, 96))
    rect(img, 7, 335, 5, 4, (120, 38, 46))
    put(img, 8, 336, RED)

    for by, col in ((318, BLUE), (332, GRN)):
        rrect(img, 626, by, 8, 8, 3, CAB_DARK)
        rrect(img, 627, by + 1, 6, 6, 2, mix(CAB_MID, col, 0.55))
        rect(img, 628, by + 2, 2, 2, col)

    # Ekran ağzı: koyu füme arcade cam yuvası
    blit_crt_screen(
        img, scr, mask,
        rim_dark=(10, 11, 17),
        rim_mid=(20, 22, 33),
        rim_hi=(50, 55, 78),
        rim_outer=(13, 14, 21),
    )

    draw_sample_hud(img)
    return img


def main():
    default_src = os.path.join(ROOT, "docs", "mockups", "CRT", "oyun_karesi.png")
    default_out = os.path.join(ROOT, "docs", "mockups", "M", "tv_kasasi.png")
    src_path = sys.argv[1] if len(sys.argv) > 1 else default_src
    out_path = sys.argv[2] if len(sys.argv) > 2 else default_out

    sw, sh, src = read_png(src_path)
    scr = curved(src, sw, sh, SCW, SCH, fit_scale())
    mask = build_screen_mask(scr)

    panels = [
        ("A) 80'LER AHSAP KAPLAMALI TV (CEVIZ + KROM)", render_option_a(scr, mask)),
        ("B) KOYU ANTRASIT PLASTIK (KABARTMA + VIDA + GUC ISIGI)", render_option_b(scr, mask)),
        ("C) ATARI KABINI (KOYU KASA + NEON SERIT + KONTROL PANELI)", render_option_c(scr, mask)),
    ]

    PAD, TITLE = 16, 20
    OW = W + PAD * 2
    OH = PAD + len(panels) * (TITLE + H + PAD)
    page = canvas(OW, OH, (14, 15, 22))

    y = PAD
    for title, p in panels:
        text(page, title, PAD, y + 2, WHITE, 2)
        blit(page, p, PAD, y + TITLE)
        y += TITLE + H + PAD

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    png(out_path, OW, OH, [[v for c in row for v in c] for row in page])
    print("OK", out_path, OW, OH)


if __name__ == "__main__":
    main()
