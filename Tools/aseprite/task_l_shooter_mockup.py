# Görev L: GuardianShooter (Nişancı Bekçisi) yeniden tasarım taslakları (Seçenek A, B, C)
# Referans: normal Shooter (24x24, Shooter.aseprite) + Bekçi ailesi imzası
# (koyu gövde paneli + beyaz elmas çekirdek, 1px #14161F kontur, sol üstten gölge, 4 renk).
#
# Çıktı: docs/mockups/L/nisanci_bekci_taslak.png
#   - 3 seçenek (A, B, C), 36x36, yan görünüş (sağa bakar), 8x büyük (+ altta 1x önizleme)
#   - Koyu zemin, solda normal Shooter aynı 8x ölçekte (taban hizalı)
#
# Kullanım:
#   python Tools/aseprite/task_l_shooter_mockup.py
#
# Not: Asıl .aseprite dosyasına dokunmaz; sadece taslak PNG'yi üretir.

import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, outlined, png
import enemies2_gen as e2

OUT_DIR = os.path.join(ROOT, "docs", "mockups", "L")
OUT_PNG = os.path.join(OUT_DIR, "nisanci_bekci_taslak.png")

# Kesin 4 renkli Bekçi paleti (yarı saydam piksel yok)
PAL4 = {
    "O": (0x14, 0x16, 0x1F),  # #14161F koyu kontur
    "E": (0x14, 0x16, 0x1F),  # #14161F koyu gövde paneli
    "S": (0x8A, 0x8F, 0xA8),  # #8A8FA8 koyu gri (gölge)
    "L": (0xC9, 0xCC, 0xD9),  # #C9CCD9 açık gri (ara ton)
    "W": (0xF2, 0xF2, 0xF2),  # #F2F2F2 beyaz (ışık / parlama)
}

BG = (0x0B, 0x0C, 0x12)
CARD_BG = (0x10, 0x12, 0x1B)
BORDER = (0x24, 0x28, 0x3B)
TEXT_MAIN = (0xF2, 0xF2, 0xF2)
TEXT_SUB = (0xC9, 0xCC, 0xD9)
TEXT_DIM = (0x8A, 0x8F, 0xA8)

rect = e2.rect
disc = e2.disc
poly = e2.poly
volume = e2.volume


# ============================================================================
# Ortak çizim, gölgeleme ve doğrulama yardımcıları
# ============================================================================
def ellipse_fill(px, cx, cy, rx, ry, c="W"):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px[(x, y)] = c


def diamond_core(px, cx, cy, rx=4, ry=4):
    """Bekçi ailesinin ortak imzası: koyu panel içinde beyaz elmas + sağa bakan gözbebeği."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if abs(x - cx) / float(rx) + abs(y - cy) / float(ry) <= 1.0:
                px[(x, y)] = "W"
    pr = 1 if min(rx, ry) >= 4 else 0
    rect(px, cx - pr, cy - pr, cx + pr, cy + pr, "E")
    px[(cx + (pr if pr >= 1 else 1), cy)] = "W"


def shade_directional(img):
    """Tek yönlü hacim (ışık sol üstten): alt ve sağ kenarlarda W->L, L->S geçişi."""
    out = volume(img)
    body = lambda q: q in img and img[q] != "O"
    for (x, y), c in img.items():
        if c == "L":
            if not body((x, y + 1)) and body((x, y - 1)):
                out[(x, y)] = "S"
            elif not body((x + 1, y)) and not body((x, y + 1)):
                out[(x, y)] = "S"
    return out


def finalize(w, h, px):
    """1px #14161F koyu kontur ve sol-üst ışıklı hacim uygular."""
    out = shade_directional(outlined(px))
    return {(x, y): c for (x, y), c in out.items() if 0 <= x < w and 0 <= y < h}


def validate_sprite(name, w, h, px):
    """Boyut, 4 renk, tek bağlı gövde ve 1px koyu dış kontur doğrulaması."""
    if not px:
        raise ValueError(f"{name}: boş sprite")
    for (x, y), c in px.items():
        if not (0 <= x < w and 0 <= y < h):
            raise ValueError(f"{name}: sınır dışı piksel ({x},{y})")
        if c not in PAL4:
            raise ValueError(f"{name}: izin verilmeyen renk '{c}'")

    visited = set()
    start = next(iter(px))
    q = collections.deque([start])
    visited.add(start)
    while q:
        x, y = q.popleft()
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (x + ox, y + oy)
            if nb in px and nb not in visited:
                visited.add(nb)
                q.append(nb)
    if len(visited) != len(px):
        raise ValueError(f"{name}: kopuk parça tespit edildi ({len(visited)}/{len(px)} bağlı)")

    for (x, y), c in px.items():
        if c == "O":
            continue
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + ox, y + oy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in px:
                raise ValueError(f"{name}: ({x},{y}) yanında koyu kontur eksik")


# ============================================================================
# Seçenek A: KUBBE TOPÇU — Normal Nişancı'nın kubbe + iki ayak siluetinin
# ağır zırhlı, dengeli ve gövdeye gömülü namlulu Bekçi evrimi
# ============================================================================
def option_a():
    px = {}

    # İki geniş, ağır zırhlı yürüyücü ayağı (dengeli açık duruş)
    poly(px, [(8, 24), (13, 24), (11, 32), (6, 32)], "S")
    rect(px, 5, 31, 12, 33, "S")
    rect(px, 7, 26, 10, 29, "L")

    poly(px, [(16, 24), (21, 24), (23, 32), (18, 32)], "L")
    rect(px, 17, 31, 24, 33, "S")
    rect(px, 18, 26, 21, 29, "W")

    # Alt kalça / gövde kemeri
    rect(px, 7, 23, 22, 26, "S")
    rect(px, 8, 23, 21, 24, "L")

    # Normal Nişancı'dan tanınan ama zırhlı/ağır kubbe gövde
    ellipse_fill(px, 14.5, 16.5, 9.8, 8.8, "W")
    # Kubbe alt-sağ zırh kemeri
    poly(px, [(5, 19), (24, 19), (23, 24), (6, 24)], "L")
    rect(px, 6, 22, 23, 24, "S")

    # Arka üst zırhlı hedefleme anten kanadı (normal Nişancı anteninin ağır hali)
    poly(px, [(4, 9), (7, 4), (11, 5), (10, 11), (5, 12)], "L")
    poly(px, [(5, 8), (7, 4), (10, 5), (8, 9)], "W")

    # Koyu çekirdek haznesi + beyaz elmas göz çekirdeği
    poly(px, [(7, 13), (11, 10), (20, 10), (23, 14), (23, 22), (7, 22)], "E")
    diamond_core(px, 14, 16, 4, 4)

    # Gövdeye yapışık kavisli namlu yatağı (mantlet) + bütünleşik ağır enerji namlusu
    poly(px, [(19, 12), (24, 13), (25, 21), (19, 22)], "L")
    rect(px, 19, 12, 23, 14, "W")
    rect(px, 19, 20, 24, 22, "S")

    # Namlu gövdesi (gövde hattından doğal uzanır, alt/üst zırh kılıflı)
    rect(px, 23, 14, 33, 20, "W")
    rect(px, 23, 19, 33, 20, "S")
    rect(px, 23, 16, 32, 18, "E")
    rect(px, 24, 17, 31, 17, "W")
    # Eğimli namlu ağzı ve soğutma çentiği
    rect(px, 27, 14, 28, 15, "L")
    rect(px, 31, 13, 34, 21, "L")
    rect(px, 31, 13, 33, 15, "W")
    rect(px, 31, 19, 34, 21, "S")
    rect(px, 33, 15, 34, 19, "E")

    return finalize(36, 36, px)


# ============================================================================
# Seçenek B: GÖZCÜ KULE — Öne eğimli zırhlı siperlikli gövde, sırt denge
# reaktörü ve yanaktan kesintisiz uzanan çift kanatlı raylı namlu
# ============================================================================
def option_b():
    px = {}

    # Ağır iki bacaklı zırhlı kaide (düşük ağırlık merkezi)
    rect(px, 6, 25, 11, 32, "S")
    rect(px, 4, 31, 12, 33, "S")
    rect(px, 7, 26, 10, 28, "L")

    rect(px, 18, 25, 23, 32, "L")
    rect(px, 17, 31, 25, 33, "S")
    rect(px, 18, 26, 22, 28, "W")

    # Alt zırh köprüsü
    rect(px, 8, 23, 22, 26, "S")

    # Arka denge reaktörü / zırh kamburu (namluyu siluet olarak dengeler)
    poly(px, [(3, 14), (8, 9), (11, 10), (11, 24), (4, 24)], "L")
    poly(px, [(3, 14), (8, 9), (10, 11), (6, 16)], "W")
    rect(px, 4, 21, 10, 24, "S")
    rect(px, 5, 15, 7, 19, "E")
    rect(px, 6, 16, 6, 18, "W")

    # Öne eğimli koyu gövde paneli + elmas çekirdek
    poly(px, [(8, 10), (22, 10), (24, 14), (23, 24), (8, 24)], "E")
    rect(px, 8, 22, 23, 24, "S")
    diamond_core(px, 15, 17, 4, 4)

    # Üstte tehditkâr eğimli zırh siperliği / başlık (normal Nişancı kubbesinin sertleşmiş hali)
    poly(px, [(6, 11), (11, 6), (22, 7), (25, 12), (9, 12)], "W")
    poly(px, [(12, 6), (17, 4), (21, 7)], "L")
    rect(px, 9, 11, 24, 12, "L")

    # Gövdeye gömülü zırhlı namlu yatağı + kesintisiz raylı namlu
    poly(px, [(19, 13), (25, 13), (25, 22), (19, 22)], "L")
    rect(px, 20, 14, 24, 21, "S")

    # Üst ve alt eğimli ray kılıfları (gövdeden kopuk değil, siperlikle hizalı)
    poly(px, [(22, 13), (33, 14), (34, 16), (22, 16)], "W")
    poly(px, [(22, 19), (34, 19), (32, 21), (22, 21)], "L")
    rect(px, 22, 20, 32, 21, "S")
    # Merkez enerji oluğu
    rect(px, 23, 16, 33, 18, "E")
    rect(px, 23, 17, 32, 17, "W")

    return finalize(36, 36, px)


# ============================================================================
# Seçenek C: DEMİR BATARYA — Yere sağlam oturan geniş zırhlı kuşatma kaidesi,
# alçak avcı kubbe taret ve gövdenin ön yarısından doğan kalın kuşatma topu
# ============================================================================
def option_c():
    px = {}

    # Geniş, ağır, yere oturan zırhlı kuşatma kaidesi (ince ayaklar yok)
    poly(px, [(4, 28), (7, 25), (24, 25), (27, 28), (27, 33), (4, 33)], "L")
    rect(px, 4, 30, 27, 33, "S")
    rect(px, 7, 25, 24, 27, "W")
    # Kaide alt oyuğu ve iki ağır denge takozu
    rect(px, 6, 28, 25, 31, "E")
    rect(px, 7, 29, 12, 31, "L")
    rect(px, 19, 29, 24, 31, "W")
    rect(px, 14, 29, 17, 30, "S")

    # Kalın döner taret boynu
    rect(px, 8, 22, 23, 25, "S")

    # Alçak, öne basık zırhlı taret gövdesi
    poly(px, [(5, 16), (9, 9), (21, 10), (25, 14), (24, 23), (6, 23)], "E")
    # Arka eğimli kalın zırh plakası
    poly(px, [(4, 16), (9, 9), (12, 10), (8, 23), (5, 23)], "W")
    rect(px, 5, 19, 9, 23, "L")
    # Üst zırh çatısı + geri yatık çift sensör sorgucu
    poly(px, [(9, 9), (21, 10), (23, 12), (9, 12)], "W")
    poly(px, [(7, 10), (9, 5), (14, 6), (16, 10)], "L")
    rect(px, 9, 5, 12, 7, "W")

    # Koyu taret yüzünde beyaz elmas çekirdek
    diamond_core(px, 14, 17, 4, 4)

    # Gövdenin ön yarısıyla bütünleşik kalın kuşatma topu
    rect(px, 19, 13, 25, 22, "L")
    rect(px, 20, 14, 24, 21, "S")
    rect(px, 23, 14, 31, 21, "W")
    rect(px, 23, 16, 31, 18, "L")
    rect(px, 23, 19, 31, 21, "S")
    # Yan soğutma yarığı
    rect(px, 25, 17, 29, 18, "E")
    rect(px, 26, 17, 28, 17, "W")
    # Geniş namlu freni / ağız bileziği
    rect(px, 30, 13, 34, 22, "L")
    rect(px, 30, 13, 33, 15, "W")
    rect(px, 30, 20, 34, 22, "S")
    rect(px, 33, 15, 34, 20, "E")
    px[(33, 17)] = "W"

    return finalize(36, 36, px)


# ============================================================================
# 3x5 piksel yazı tipi ve PNG sayfa düzenleyici
# ============================================================================
FONT = {
    "A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"], "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"], "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"], "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"], "J": ["001", "001", "001", "101", "010"],
    "K": ["101", "101", "110", "101", "101"], "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"], "N": ["110", "101", "101", "101", "101"],
    "O": ["010", "101", "101", "101", "010"], "P": ["110", "101", "110", "100", "100"],
    "Q": ["010", "101", "101", "111", "001"], "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"], "V": ["101", "101", "101", "101", "010"],
    "W": ["101", "101", "111", "111", "101"], "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"], "Z": ["111", "001", "010", "100", "111"],
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["110", "001", "010", "100", "111"], "3": ["110", "001", "010", "001", "110"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "110", "001", "110"],
    "6": ["011", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "110"],
    "-": ["000", "000", "111", "000", "000"], ":": ["000", "010", "000", "010", "000"],
    "(": ["010", "100", "100", "100", "010"], ")": ["010", "001", "001", "001", "010"],
    "+": ["000", "010", "111", "010", "000"], " ": ["000", "000", "000", "000", "000"],
}
TR_MAP = str.maketrans("ÇĞİÖŞÜçğıöşü", "CGIOSUCGIOSU")


def fill_rect(buf, W, H, x0, y0, x1, y1, col):
    y0c, y1c = max(0, y0), min(H, y1)
    x0c, x1c = max(0, x0), min(W, x1)
    if x0c >= x1c or y0c >= y1c:
        return
    span = bytes(col) * (x1c - x0c)
    s0, s1 = x0c * 3, x1c * 3
    for y in range(y0c, y1c):
        buf[y][s0:s1] = span


def draw_box(buf, W, H, x0, y0, x1, y1, col):
    fill_rect(buf, W, H, x0, y0, x1, y0 + 1, col)
    fill_rect(buf, W, H, x0, y1 - 1, x1, y1, col)
    fill_rect(buf, W, H, x0, y0, x0 + 1, y1, col)
    fill_rect(buf, W, H, x1 - 1, y0, x1, y1, col)


def draw_text(buf, W, H, x, y, text, col=TEXT_MAIN, scale=2):
    s = text.translate(TR_MAP).upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    fill_rect(
                        buf, W, H,
                        cx + gx * scale, y + gy * scale,
                        cx + (gx + 1) * scale, y + (gy + 1) * scale,
                        col,
                    )
        cx += 4 * scale


def blit_sprite(buf, W, H, ox, oy, px, scale):
    for (x, y), c in px.items():
        col = PAL4.get(c, PAL4["O"])
        fill_rect(
            buf, W, H,
            ox + x * scale, oy + y * scale,
            ox + (x + 1) * scale, oy + (y + 1) * scale,
            col,
        )


def build_mockup():
    normal_shooter = {**e2.volume(e2.shooter("idle0")), **e2.shooter_gun()}
    opt_a = option_a()
    opt_b = option_b()
    opt_c = option_c()

    validate_sprite("Secenek_A", 36, 36, opt_a)
    validate_sprite("Secenek_B", 36, 36, opt_b)
    validate_sprite("Secenek_C", 36, 36, opt_c)

    S = 8  # 8 kat büyütme
    margin = 28
    gap = 20
    header_h = 68

    cards = [
        ("NORMAL SHOOTER", "24X24 (REFERANS)", 24, 24, normal_shooter, 248),
        ("A: KUBBE TOPCU", "36X36 - AGIR YURUYUCU", 36, 36, opt_a, 344),
        ("B: GOZCU KULE", "36X36 - RAYLI ZIRHLI", 36, 36, opt_b, 344),
        ("C: DEMIR BATARYA", "36X36 - KUSATMA KAIDESI", 36, 36, opt_c, 344),
    ]

    W = margin * 2 + sum(c[5] for c in cards) + gap * (len(cards) - 1)
    card_h = 424
    H = header_h + card_h + margin

    row_bg = bytearray(bytes(BG) * W)
    buf = [bytearray(row_bg) for _ in range(H)]

    draw_text(buf, W, H, margin, 16, "NISANCI BEKCISI (GUARDIANSHOOTER) - YENI TASLAK (8X)", TEXT_MAIN, scale=3)
    draw_text(buf, W, H, margin, 44, "YAN GORUNUS, 36X36, 4 RENK, KOYU KONTUR + ELMAS CEKIRDEK", TEXT_DIM, scale=2)

    cur_x = margin
    for title, subtitle, sw, sh, sp, cw in cards:
        cy = header_h
        fill_rect(buf, W, H, cur_x, cy, cur_x + cw, cy + card_h, CARD_BG)
        draw_box(buf, W, H, cur_x, cy, cur_x + cw, cy + card_h, BORDER)
        draw_text(buf, W, H, cur_x + 12, cy + 12, title, TEXT_MAIN, scale=2)
        draw_text(buf, W, H, cur_x + 12, cy + 28, subtitle, TEXT_DIM, scale=2)

        # 8x önizleme (36x36 tabanına hizalı, böylece 24x24 normal ile ölçek farkı net görülür)
        sx8 = cur_x + (cw - sw * S) // 2
        sy8 = cy + 52 + (36 - sh) * S
        blit_sprite(buf, W, H, sx8, sy8, sp, S)

        # 1x gerçek boyut önizleme
        sx1 = cur_x + (cw - sw) // 2
        sy1 = cy + 52 + 36 * S + 20 + (36 - sh) // 2
        draw_box(buf, W, H, sx1 - 2, sy1 - 2, sx1 + sw + 2, sy1 + sh + 2, BORDER)
        blit_sprite(buf, W, H, sx1, sy1, sp, 1)
        draw_text(buf, W, H, sx1 + sw + 10, sy1 + sh // 2 - 4, "1X", TEXT_DIM, scale=2)

        cur_x += cw + gap

    os.makedirs(OUT_DIR, exist_ok=True)
    png(OUT_PNG, W, H, buf)
    print(f"OK: {OUT_PNG} ({W}x{H})")


if __name__ == "__main__":
    build_mockup()
