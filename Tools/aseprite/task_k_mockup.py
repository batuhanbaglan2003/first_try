# Görev K: 6 Bekçi (Warden) için tasarım taslakları (Seçenek A ve B)
# Referans tarz: GuardianDasher ("Delici") — kalın koyu gövde paneli, ortada beyaz elmas göz çekirdeği,
# simetrik beyaz-gri zırh plakaları, kopuk parça ve dağınık piksel yok.
#
# Çıktı: docs/mockups/K/bekci_taslak.png
#   - Tek sayfa, koyu zemin (#0B0C12), ana görseller 8x büyütülmüş
#   - En solda bir kez Delici referansı (36x36) + altında 1x
#   - 6 satır: Runner (36x36), Shooter (36x36), Exploder (36x36), Summoner (36x36), Shielder (48x48), Prism (48x48)
#   - Her satırda: Normal düşman (8x + 1x) | Seçenek A (8x + 1x) | Seçenek B (8x + 1x)
#
# Kullanım: python Tools/aseprite/task_k_mockup.py
# Not: Sadece docs/mockups/K/bekci_taslak.png üretir; Assets/ altına dokunmaz.

import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, compose, outlined, png
import enemies2_gen as e2
from task_i_guardians import _gd_frame

OUT_DIR = os.path.join(ROOT, "docs", "mockups", "K")
OUT_PNG = os.path.join(OUT_DIR, "bekci_taslak.png")

# Kesin 4 renkli Bekçi paleti (yarı saydam piksel yok)
PAL4 = {
    "O": (0x14, 0x16, 0x1F),  # #14161F koyu / çerçeve
    "E": (0x14, 0x16, 0x1F),  # #14161F koyu gövde paneli
    "S": (0x8A, 0x8F, 0xA8),  # #8A8FA8 koyu gri
    "L": (0xC9, 0xCC, 0xD9),  # #C9CCD9 açık gri
    "W": (0xF2, 0xF2, 0xF2),  # #F2F2F2 beyaz
}

BG = (0x0B, 0x0C, 0x12)        # #0B0C12 koyu zemin
CARD_BG = (0x10, 0x12, 0x1B)   # hücre içi hafif ton ayrımı
BORDER = (0x24, 0x28, 0x3B)    # ince çerçeve
TEXT_MAIN = (0xF2, 0xF2, 0xF2)
TEXT_SUB = (0xC9, 0xCC, 0xD9)
TEXT_DIM = (0x8A, 0x8F, 0xA8)

rect = e2.rect
disc = e2.disc
poly = e2.poly
put = e2.put
volume = e2.volume


# ============================================================================
# Çizim yardımcıları
# ============================================================================
def ellipse_fill(px, cx, cy, rx, ry, c="W"):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px[(x, y)] = c


def diamond_core(px, cx, cy, rx=4, ry=4):
    """Delici ailesinin ortak imzası: koyu panel içinde beyaz elmas + koyu gözbebeği + sağ parlama."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if abs(x - cx) / float(rx) + abs(y - cy) / float(ry) <= 1.0:
                px[(x, y)] = "W"
    # Gözbebeği (sağa bakan yön vurgusuyla parlama sağda)
    pr = 1 if min(rx, ry) >= 4 else 0
    rect(px, cx - pr, cy - pr, cx + pr, cy + pr, "E")
    if pr >= 1:
        px[(cx + pr, cy)] = "W"
    else:
        px[(cx + 1, cy)] = "W"


def finalize(w, h, px):
    """Tek gövdeye 1px koyu kontur ve hacim tonlaması uygular, kanvasa kırpar."""
    out = volume(outlined(px))
    return {(x, y): c for (x, y), c in out.items() if 0 <= x < w and 0 <= y < h}


def validate_sprite(name, w, h, px):
    """Boyut, 4 renk, tek parça bağlılık (kopuk parça yok) ve tekil piksel kontrolü."""
    if not px:
        raise ValueError(f"{name}: boş sprite")
    for (x, y), c in px.items():
        if not (0 <= x < w and 0 <= y < h):
            raise ValueError(f"{name}: sınır dışı piksel ({x},{y}) -> {w}x{h}")
        if c not in PAL4:
            raise ValueError(f"{name}: izin verilmeyen renk '{c}'")
    # 4-yönlü bağlılık: tüm pikseller tek bileşende olmalı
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
    # İç piksellerde tek başına kalmış (komşusuz) dağınık piksel kontrolü
    strays = []
    for (x, y), c in px.items():
        if c == "O":
            continue
        deg = sum(
            1 for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if (x + ox, y + oy) in px and px[(x + ox, y + oy)] != "O"
        )
        if deg == 0:
            strays.append((x, y))
    if strays:
        raise ValueError(f"{name}: tek başına kalmış iç piksel: {strays[:5]}")


# ============================================================================
# 1. RUNNER BEKÇİSİ (36x36) — Kapüşonlu/vizörlü ağır koşucu
# ============================================================================
def runner_a():
    """Seçenek A: Zırhlı Hücumcu — kubbe kapüşon-miğfer, koyu göğüs panelinde elmas göz, ön kol bıçağı."""
    px = {}
    # Kalın zırhlı bacaklar
    rect(px, 9, 25, 13, 32, "S")
    rect(px, 10, 26, 12, 28, "L")
    rect(px, 8, 31, 14, 33, "S")
    rect(px, 20, 25, 24, 32, "L")
    rect(px, 20, 27, 25, 29, "W")
    rect(px, 20, 32, 26, 33, "S")

    # Kalın koyu gövde paneli + elmas göz çekirdeği
    rect(px, 10, 15, 24, 25, "E")
    rect(px, 9, 15, 11, 25, "L")
    rect(px, 10, 24, 24, 25, "S")
    diamond_core(px, 18, 20, 4, 4)

    # Gövdeye bağlı omuz plakası ve öne uzanan kol bıçağı
    poly(px, [(6, 13), (13, 13), (13, 21), (7, 20)], "W")
    rect(px, 7, 19, 12, 20, "S")
    rect(px, 23, 19, 28, 22, "L")
    poly(px, [(27, 18), (34, 20), (27, 23)], "W")
    rect(px, 27, 22, 31, 22, "S")

    # Kapüşonlu/kubbeli Runner miğferi + vizör yarığı (gövdeye bitişik)
    ellipse_fill(px, 18.0, 10.0, 7.5, 5.5, "W")
    poly(px, [(12, 5), (19, 2), (21, 5)], "L")
    rect(px, 11, 10, 25, 11, "S")
    rect(px, 15, 11, 25, 14, "E")
    rect(px, 19, 12, 24, 13, "W")
    return finalize(36, 36, px)


def runner_b():
    """Seçenek B: Kama-Miğferli Avcı — arkaya yatık kama kapüşon, sabit zırhlı pelerin plakası, elmas göğüs."""
    px = {}
    # Gövdeye bağlı açılı sırt pelerin-zırh plakası
    poly(px, [(3, 24), (11, 14), (14, 25), (5, 29)], "L")
    poly(px, [(4, 25), (10, 18), (11, 25), (6, 28)], "S")

    # Bacaklar
    rect(px, 10, 25, 13, 33, "S")
    rect(px, 9, 32, 14, 33, "S")
    rect(px, 21, 24, 25, 33, "W")
    rect(px, 21, 26, 25, 29, "L")
    rect(px, 21, 32, 27, 33, "S")

    # Koyu gövde paneli + üst/alt simetrik göğüs zırhı + elmas çekirdek
    poly(px, [(11, 14), (25, 15), (24, 25), (11, 25)], "E")
    rect(px, 11, 14, 25, 16, "W")
    rect(px, 11, 23, 24, 25, "L")
    diamond_core(px, 19, 19, 4, 3)

    # İleri uzanan zırhlı pençe-kol
    rect(px, 24, 19, 32, 22, "W")
    rect(px, 24, 21, 31, 22, "S")
    rect(px, 31, 18, 33, 23, "L")

    # Arkaya yatık kama kapüşon-miğfer + keskin vizör
    poly(px, [(7, 9), (16, 4), (26, 7), (27, 14), (11, 14)], "W")
    poly(px, [(8, 9), (16, 4), (24, 7), (15, 8)], "L")
    rect(px, 17, 9, 26, 13, "E")
    rect(px, 21, 10, 25, 11, "W")
    return finalize(36, 36, px)


# ============================================================================
# 2. SHOOTER BEKÇİSİ (36x36) — Namlulu ağır nişancı
# ============================================================================
def shooter_a():
    """Seçenek A: Çift Raylı Ağır Taret — 3 zırhlı ayak, koyu gövde + elmas çekirdek, çift raylı top."""
    px = {}
    # 3 sağlam zırhlı ayak
    for lx, col in ((6, "S"), (14, "L"), (22, "W")):
        rect(px, lx, 25, lx + 3, 32, col)
        rect(px, lx - 1, 31, lx + 4, 33, "S")

    # Kalın koyu gövde + üst kubbe & alt taban zırh plakaları
    rect(px, 6, 10, 24, 26, "E")
    poly(px, [(6, 11), (10, 5), (21, 5), (25, 11)], "W")
    rect(px, 11, 4, 20, 6, "L")
    rect(px, 4, 11, 7, 24, "L")
    rect(px, 5, 23, 25, 26, "L")
    rect(px, 5, 25, 25, 26, "S")
    diamond_core(px, 15, 17, 4, 4)

    # Gövdeye doğrudan bağlı çift raylı ağır namlu
    rect(px, 21, 12, 25, 22, "L")
    rect(px, 22, 13, 24, 21, "S")
    rect(px, 24, 13, 34, 15, "W")
    rect(px, 24, 15, 34, 15, "L")
    rect(px, 24, 19, 34, 21, "W")
    rect(px, 24, 21, 34, 21, "S")
    rect(px, 25, 16, 32, 18, "E")
    rect(px, 26, 17, 33, 17, "W")
    return finalize(36, 36, px)


def shooter_b():
    """Seçenek B: Kuşatma Topçusu — paletli ağır taban, açılı zırhlı kule, kalın tek kuşatma namlusu."""
    px = {}
    # Paletli ağır taban
    rect(px, 4, 26, 27, 33, "S")
    rect(px, 6, 28, 25, 31, "E")
    for wx in (8, 14, 20):
        rect(px, wx, 29, wx + 2, 30, "L")
    rect(px, 4, 25, 27, 27, "L")

    # Açılı koyu gövde + eğimli arka zırh + üst nişan kulesi
    poly(px, [(5, 13), (9, 9), (22, 9), (24, 13), (24, 25), (5, 25)], "E")
    poly(px, [(3, 14), (8, 9), (10, 11), (6, 24), (3, 24)], "W")
    rect(px, 9, 6, 20, 10, "W")
    rect(px, 12, 4, 17, 6, "L")
    diamond_core(px, 14, 17, 4, 4)

    # Kalın ağız frenli tek kuşatma namlusu
    rect(px, 21, 13, 26, 21, "L")
    rect(px, 25, 14, 33, 20, "W")
    rect(px, 25, 16, 32, 17, "L")
    rect(px, 25, 19, 33, 20, "S")
    rect(px, 31, 13, 34, 21, "L")
    rect(px, 33, 15, 34, 19, "E")
    return finalize(36, 36, px)


# ============================================================================
# 3. EXPLODER BEKÇİSİ (36x36) — Şişen zırhlı patlayıcı
# ============================================================================
def exploder_a():
    """Seçenek A: Basınçlı Çekirdek Kazanı — sekizgen koyu kazan, yan zırh kemerleri, kaynaklı kısa fitil."""
    px = {}
    # Sağlam kısa ayaklar
    rect(px, 9, 28, 13, 33, "S")
    rect(px, 8, 32, 14, 33, "S")
    rect(px, 22, 28, 26, 33, "L")
    rect(px, 21, 32, 27, 33, "S")

    # Sekizgen koyu basınç gövdesi
    poly(px, [(12, 9), (24, 9), (29, 14), (29, 25), (24, 30), (12, 30), (7, 25), (7, 14)], "E")

    # Simetrik yan muhafaza plakaları + üst/alt basınç kemeri
    poly(px, [(5, 14), (10, 9), (11, 13), (10, 26), (10, 30), (5, 25)], "W")
    poly(px, [(5, 21), (10, 21), (10, 30), (5, 25)], "L")
    poly(px, [(26, 9), (31, 14), (31, 25), (26, 30), (25, 26), (26, 13)], "W")
    poly(px, [(26, 21), (31, 21), (31, 25), (26, 30)], "S")
    rect(px, 10, 9, 26, 11, "L")
    rect(px, 10, 28, 26, 30, "S")

    # Büyük parlayan beyaz elmas çekirdek
    diamond_core(px, 18, 19, 5, 5)

    # Gövdeye doğrudan bağlı kalın ateşleme bacası + alev tepesi
    rect(px, 14, 7, 22, 9, "L")
    rect(px, 16, 4, 20, 7, "S")
    poly(px, [(18, 1), (22, 4), (18, 6), (14, 4)], "W")
    return finalize(36, 36, px)


def exploder_b():
    """Seçenek B: Zırhlı Mayın Devi — üst/alt kavrayan kaburga kapakları, yan mayın çıkıntıları, fünye başlığı."""
    px = {}
    # Geniş ağır bacaklar
    rect(px, 8, 27, 13, 33, "S")
    rect(px, 7, 32, 14, 33, "S")
    rect(px, 22, 27, 27, 33, "L")
    rect(px, 21, 32, 28, 33, "S")

    # Yuvarlak koyu çekirdek haznesi
    disc(px, 18.0, 19.0, 10.5, "E")

    # Delici tarzı üst ve alt simetrik zırh çeneleri
    poly(px, [(7, 13), (13, 8), (23, 8), (29, 13), (26, 15), (10, 15)], "W")
    rect(px, 11, 13, 25, 14, "L")
    poly(px, [(7, 25), (10, 23), (26, 23), (29, 25), (23, 30), (13, 30)], "L")
    rect(px, 10, 27, 26, 29, "S")

    # Gövdeye bağlı yan mayın mahmuzları
    rect(px, 4, 17, 7, 21, "L")
    rect(px, 4, 20, 7, 21, "S")
    rect(px, 29, 17, 32, 21, "W")
    rect(px, 29, 20, 32, 21, "L")

    # Elmas göz çekirdeği
    diamond_core(px, 19, 19, 4, 4)

    # Gövdeye kaynaklı kalın fünye başlığı
    rect(px, 15, 5, 21, 8, "L")
    rect(px, 16, 2, 20, 5, "W")
    rect(px, 17, 3, 19, 4, "E")
    return finalize(36, 36, px)


# ============================================================================
# 4. SUMMONER BEKÇİSİ (36x36) — Çağıran zırhlı yayın/yuva bekçisi
# ============================================================================
def summoner_a():
    """Seçenek A: Çift Antenli Yayın Kulesi — zırhlı CRT kasa, gövdeye bağlı yan yavru kapsülleri, V-anten."""
    px = {}
    # Sağlam ayaklar ve taban kaidesi
    rect(px, 8, 29, 12, 33, "S")
    rect(px, 23, 29, 27, 33, "S")
    rect(px, 7, 27, 28, 29, "L")

    # Zırhlı CRT ekran kasası
    rect(px, 6, 10, 29, 28, "W")
    rect(px, 6, 10, 8, 27, "L")
    rect(px, 6, 26, 29, 28, "S")
    rect(px, 9, 12, 26, 25, "E")
    diamond_core(px, 18, 18, 5, 4)

    # İki yana doğrudan cıvatalı zırhlı yavru yuvaları (kopuk değil!)
    rect(px, 2, 15, 6, 23, "L")
    rect(px, 3, 17, 5, 21, "E")
    rect(px, 3, 18, 4, 20, "W")

    rect(px, 29, 15, 33, 23, "W")
    rect(px, 30, 17, 32, 21, "E")
    rect(px, 31, 18, 32, 20, "W")

    # Gövdeye bağlı kalın simetrik V-anten kulesi
    rect(px, 13, 8, 22, 10, "L")
    poly(px, [(14, 9), (16, 9), (10, 3), (8, 4)], "W")
    rect(px, 8, 2, 10, 4, "W")
    poly(px, [(19, 9), (21, 9), (27, 4), (25, 3)], "W")
    rect(px, 25, 2, 27, 4, "W")
    return finalize(36, 36, px)


def summoner_b():
    """Seçenek B: Zırhlı Cübbe Kovanı — yere oturan ağır cübbe-sütun, CRT göğüs + elmas, bitişik yan yuvalar."""
    px = {}
    # Geniş, yere sağlam basan zırhlı cübbe kaidesi
    poly(px, [(8, 23), (27, 23), (30, 33), (5, 33)], "L")
    rect(px, 5, 31, 30, 33, "S")
    rect(px, 14, 23, 21, 32, "E")
    rect(px, 17, 25, 18, 31, "W")

    # Üst zırhlı kapüşon-kasa gövdesi + koyu ekran paneli
    poly(px, [(6, 11), (11, 7), (24, 7), (29, 11), (27, 24), (8, 24)], "W")
    rect(px, 10, 11, 25, 22, "E")
    diamond_core(px, 18, 16, 4, 4)

    # Gövdenin yanlarına kaynamış 2 yavru çıkış haznesi
    rect(px, 3, 18, 8, 25, "L")
    rect(px, 4, 20, 7, 23, "E")
    rect(px, 5, 21, 6, 22, "W")

    rect(px, 27, 18, 32, 25, "W")
    rect(px, 28, 20, 31, 23, "E")
    rect(px, 29, 21, 30, 22, "W")

    # Bağlı sinyal kulesi tepeliği
    rect(px, 14, 5, 21, 7, "L")
    rect(px, 16, 2, 19, 5, "W")
    return finalize(36, 36, px)


# ============================================================================
# 5. SHIELDER BEKÇİSİ (48x48) — Ağır kalkanlı şövalye
# ============================================================================
def shielder_a():
    """Seçenek A: Kale Duvarı Bekçisi — ağır şövalye + elmas göğüs çekirdeği, kolla bağlı dev perçinli duvar-kalkan."""
    px = {}
    # Ağır zırhlı şövalye bacakları
    rect(px, 10, 34, 15, 43, "S")
    rect(px, 9, 42, 16, 44, "S")
    rect(px, 20, 34, 25, 43, "L")
    rect(px, 20, 36, 25, 38, "W")
    rect(px, 20, 42, 27, 44, "S")

    # Koyu şövalye gövde paneli + omuz zırhı + elmas çekirdek
    rect(px, 9, 16, 26, 35, "E")
    rect(px, 6, 15, 12, 34, "L")
    poly(px, [(5, 14), (14, 13), (15, 21), (6, 21)], "W")
    rect(px, 9, 32, 26, 35, "S")
    diamond_core(px, 18, 24, 5, 5)

    # Gövdeye bitişik ağır şövalye miğferi + arkaya bağlı sorguç
    rect(px, 10, 6, 25, 16, "W")
    rect(px, 12, 4, 23, 6, "L")
    poly(px, [(6, 7), (12, 4), (13, 9), (7, 11)], "L")
    rect(px, 15, 9, 25, 13, "E")
    rect(px, 19, 10, 24, 12, "W")

    # Gövdeye kalın kol köprüsüyle bağlı dev perçinli duvar-kalkan
    rect(px, 24, 21, 29, 28, "S")
    rect(px, 28, 9, 43, 42, "W")
    rect(px, 30, 11, 41, 40, "L")
    rect(px, 28, 40, 43, 42, "S")
    rect(px, 33, 14, 38, 37, "E")
    poly(px, [(35, 21), (39, 25), (35, 29), (31, 25)], "W")
    # 2x2 sağlam perçinler (tek piksel yok)
    for rx, ry in ((30, 12), (39, 12), (30, 38), (39, 38)):
        rect(px, rx, ry, rx + 1, ry + 1, "E")
    return finalize(48, 48, px)


def shielder_b():
    """Seçenek B: Koçbaşı Kalkanlısı — gövdeyle tek blok kaynaşmış kama uçlu dev kalkan ve bütünleşik şövalye zırhı."""
    px = {}
    # Ağır bacaklar
    rect(px, 9, 35, 15, 44, "S")
    rect(px, 8, 42, 16, 44, "S")
    rect(px, 22, 35, 28, 44, "L")
    rect(px, 21, 42, 30, 44, "S")

    # Ana koyu çekirdek gövdesi + dev sırt/omuz zırh kabuğu
    poly(px, [(8, 14), (14, 10), (28, 10), (30, 36), (8, 36)], "E")
    poly(px, [(4, 16), (12, 9), (26, 9), (27, 14), (11, 16), (9, 34), (4, 32)], "W")
    rect(px, 4, 28, 9, 33, "S")
    rect(px, 9, 33, 29, 36, "S")

    # Üste gömülü şövalye miğfer kulesi
    rect(px, 13, 5, 26, 12, "W")
    rect(px, 18, 7, 26, 10, "E")
    rect(px, 21, 8, 25, 9, "W")

    # Göğüs elmas göz çekirdeği
    diamond_core(px, 19, 23, 5, 5)

    # Gövdeye doğrudan kaynaşmış öne sivrilen kama duvar-kalkan
    poly(px, [(27, 10), (38, 10), (45, 25), (38, 42), (27, 42)], "W")
    poly(px, [(29, 25), (44, 25), (38, 41), (29, 41)], "L")
    rect(px, 27, 39, 39, 42, "S")
    rect(px, 31, 13, 35, 38, "E")
    rect(px, 33, 19, 34, 32, "W")
    return finalize(48, 48, px)


# ============================================================================
# 6. PRISM BEKÇİSİ (48x48) — Çok yüzlü zırhlı kristal
# ============================================================================
def prism_a():
    """Seçenek A: Zırhlı Kristal Monolit — uzun sekizgen koyu kristal, iki yanda bağlı Delici kanat plakaları."""
    px = {}
    # Merkez koyu kristal monolit
    poly(px, [(24, 4), (34, 16), (34, 32), (24, 44), (14, 32), (14, 16)], "E")

    # İki yanda gövdeye doğrudan bağlı simetrik beyaz-gri zırh plakaları
    poly(px, [(7, 16), (16, 8), (17, 14), (14, 24), (17, 34), (16, 40), (7, 32)], "L")
    poly(px, [(7, 16), (16, 8), (17, 14), (14, 24)], "W")
    poly(px, [(41, 16), (32, 8), (31, 14), (34, 24), (31, 34), (32, 40), (41, 32)], "W")
    poly(px, [(41, 32), (32, 40), (31, 34), (34, 24)], "S")

    # Üst ve alt kristal zırh başlıkları (bağlı)
    poly(px, [(24, 2), (30, 10), (24, 13), (18, 10)], "W")
    poly(px, [(24, 46), (30, 38), (24, 35), (18, 38)], "L")

    # Büyük merkez elmas göz çekirdeği
    diamond_core(px, 24, 24, 6, 7)
    return finalize(48, 48, px)


def prism_b():
    """Seçenek B: Çok Yüzlü Prizma Kulesi — geniş baklava kristal, üst/alt zırh kemerleri, sağa bakan odak ucu."""
    px = {}
    # Geniş koyu baklava kristal çekirdeği
    poly(px, [(24, 5), (38, 18), (38, 30), (24, 43), (10, 30), (10, 18)], "E")

    # Üst ve alt simetrik kalın zırh kemerleri
    poly(px, [(10, 18), (24, 4), (38, 18), (33, 18), (24, 10), (15, 18)], "W")
    poly(px, [(10, 30), (24, 44), (38, 30), (33, 30), (24, 38), (15, 30)], "L")

    # Sol dengeleyici zırh + sağa uzanan odaklama prizma ucu (kopuk kıymık yok!)
    poly(px, [(5, 20), (12, 17), (12, 31), (5, 28)], "L")
    rect(px, 5, 26, 12, 28, "S")
    poly(px, [(35, 17), (45, 24), (35, 31)], "W")
    rect(px, 36, 23, 42, 25, "E")
    rect(px, 37, 24, 43, 24, "W")

    # Büyük merkez elmas göz çekirdeği
    diamond_core(px, 24, 24, 6, 6)
    return finalize(48, 48, px)


# ============================================================================
# Basit 3x5 piksel yazı tipi ve sayfa düzenleyici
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
    "/": ["001", "001", "010", "100", "100"], ".": ["000", "000", "000", "000", "010"],
    " ": ["000", "000", "000", "000", "000"],
}
TR_MAP = str.maketrans("ÇĞİÖŞÜçğıöşü", "CGIOSUCGIOSU")


def fill_rect(buf, W, H, x0, y0, x1, y1, col):
    r, g, b = col
    y0c, y1c = max(0, y0), min(H, y1)
    x0c, x1c = max(0, x0), min(W, x1)
    if x0c >= x1c or y0c >= y1c:
        return
    span = bytes([r, g, b]) * (x1c - x0c)
    s0, s1 = x0c * 3, x1c * 3
    for y in range(y0c, y1c):
        buf[y][s0:s1] = span


def draw_box(buf, W, H, x0, y0, x1, y1, col):
    fill_rect(buf, W, H, x0, y0, x1, y0 + 1, col)
    fill_rect(buf, W, H, x0, y1 - 1, x1, y1, col)
    fill_rect(buf, W, H, x0, y0, x0 + 1, y1, col)
    fill_rect(buf, W, H, x1 - 1, y0, x1, y1, col)


def draw_text(buf, W, H, x, y, text, col=TEXT_MAIN, scale=3):
    s = text.translate(TR_MAP).upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    fill_rect(buf, W, H, cx + gx * scale, y + gy * scale,
                              cx + (gx + 1) * scale, y + (gy + 1) * scale, col)
        cx += 4 * scale


def blit_sprite(buf, W, H, ox, oy, px, scale):
    for (x, y), c in px.items():
        col = PAL4.get(c, PAL4["O"])
        fill_rect(buf, W, H, ox + x * scale, oy + y * scale,
                  ox + (x + 1) * scale, oy + (y + 1) * scale, col)


def normal_enemies():
    return {
        "Runner":   (24, 24, e2.volume(e2.runner(0))),
        "Shooter":  (24, 24, {**e2.volume(e2.shooter("idle0")), **e2.shooter_gun()}),
        "Exploder": (24, 24, e2.volume(e2.exploder("walk0"))),
        "Summoner": (24, 24, e2.volume(e2.summoner("idle0"))),
        "Shielder": (32, 32, e2.volume(e2.shielder(0))),
        "Prism":    (32, 32, e2.volume(e2.prism(0))),
    }


def build_sheet():
    normals = normal_enemies()
    delici_ref = _gd_frame("idle0")

    rows = [
        ("RUNNER",   36, 36, normals["Runner"],   "A: ZIRHLI HUCUMCU",    runner_a(),   "B: KAMA-MIGFERLI AVCI", runner_b()),
        ("SHOOTER",  36, 36, normals["Shooter"],  "A: CIFT RAYLI TARET",  shooter_a(),  "B: KUSATMA TOPCUSU",    shooter_b()),
        ("EXPLODER", 36, 36, normals["Exploder"], "A: BASINCLI KAZAN",    exploder_a(), "B: ZIRHLI MAYIN DEVI",  exploder_b()),
        ("SUMMONER", 36, 36, normals["Summoner"], "A: YAYIN KULESI",      summoner_a(), "B: ZIRHLI CUBBE",       summoner_b()),
        ("SHIELDER", 48, 48, normals["Shielder"], "A: KALE DUVARI",       shielder_a(), "B: KOCBASI KALKAN",     shielder_b()),
        ("PRISM",    48, 48, normals["Prism"],    "A: KRISTAL MONOLIT",   prism_a(),    "B: PRIZMA KULESI",      prism_b()),
    ]

    # Doğrulama: 4 renk, sınırlar, tek bağlı parça, dağınık piksel yok
    for rname, w, h, _, la, spa, lb, spb in rows:
        validate_sprite(f"{rname}_{la}", w, h, spa)
        validate_sprite(f"{rname}_{lb}", w, h, spb)

    S = 8  # 8 kat büyütme
    margin = 32
    gap = 24
    c0_w, c1_w, c2_w, c3_w = 320, 296, 424, 424
    c0_x = margin
    c1_x = c0_x + c0_w + gap
    c2_x = c1_x + c1_w + gap
    c3_x = c2_x + c2_w + gap
    W = c3_x + c3_w + margin

    header_h = 74
    row_hs = [392 if h == 36 else 496 for _, _, h, _, _, _, _, _ in rows]
    H = header_h + sum(row_hs) + 24

    row_bg = bytearray(bytes(BG) * W)
    buf = [bytearray(row_bg) for _ in range(H)]

    # Üst başlık ve sütun başlıkları
    draw_text(buf, W, H, margin, 16, "BEKCI (WARDEN) TASLAKLARI - 8X + 1X ONIZLEME", TEXT_MAIN, scale=3)
    draw_text(buf, W, H, c0_x + 8, 48, "REFERANS (DELICI)", TEXT_SUB, scale=2)
    draw_text(buf, W, H, c1_x + 8, 48, "NORMAL DUSMAN (8X)", TEXT_SUB, scale=2)
    draw_text(buf, W, H, c2_x + 8, 48, "SECENEK A (8X + 1X)", TEXT_SUB, scale=2)
    draw_text(buf, W, H, c3_x + 8, 48, "SECENEK B (8X + 1X)", TEXT_SUB, scale=2)

    # En solda bir kez Delici referansı (ilk satırın hizasında)
    ref_y = header_h
    ref_h = row_hs[0]
    fill_rect(buf, W, H, c0_x, ref_y, c0_x + c0_w, ref_y + ref_h - 12, CARD_BG)
    draw_box(buf, W, H, c0_x, ref_y, c0_x + c0_w, ref_y + ref_h - 12, BORDER)
    draw_text(buf, W, H, c0_x + 12, ref_y + 10, "DELICI (36X36)", TEXT_MAIN, scale=2)
    rx8 = c0_x + (c0_w - 36 * S) // 2
    ry8 = ref_y + 30
    blit_sprite(buf, W, H, rx8, ry8, delici_ref, S)
    # 1x Delici
    rx1 = c0_x + (c0_w - 36) // 2
    ry1 = ry8 + 36 * S + 14
    draw_box(buf, W, H, rx1 - 2, ry1 - 2, rx1 + 38, ry1 + 38, BORDER)
    blit_sprite(buf, W, H, rx1, ry1, delici_ref, 1)
    draw_text(buf, W, H, rx1 + 46, ry1 + 14, "1X", TEXT_DIM, scale=2)

    # 6 Bekçi satırı
    cur_y = header_h
    for idx, (rname, w, h, (nw, nh, npx), la, spa, lb, spb) in enumerate(rows):
        rh = row_hs[idx]
        box_h = rh - 12

        # Sol sütunda (satır 1..5) satır adı etiketi
        if idx > 0:
            draw_text(buf, W, H, c0_x + 12, cur_y + 20, f"{rname} BEKCISI", TEXT_MAIN, scale=3)
            draw_text(buf, W, H, c0_x + 12, cur_y + 48, f"BOYUT: {w}X{h}", TEXT_DIM, scale=2)
            draw_text(buf, W, H, c0_x + 12, cur_y + 68, f"NORMAL: {nw}X{nh}", TEXT_DIM, scale=2)

        # Sütun 1: Normal düşman (aynı 8x ölçekte, alt hizalı)
        fill_rect(buf, W, H, c1_x, cur_y, c1_x + c1_w, cur_y + box_h, CARD_BG)
        draw_box(buf, W, H, c1_x, cur_y, c1_x + c1_w, cur_y + box_h, BORDER)
        draw_text(buf, W, H, c1_x + 12, cur_y + 10, f"{rname} ({nw}X{nh})", TEXT_SUB, scale=2)
        nx8 = c1_x + (c1_w - nw * S) // 2
        ny8 = cur_y + 30 + (h - nh) * S  # Bekçiyle taban hizalı
        blit_sprite(buf, W, H, nx8, ny8, npx, S)
        nx1 = c1_x + (c1_w - nw) // 2
        ny1 = cur_y + 30 + h * S + 14 + (h - nh) // 2
        draw_box(buf, W, H, nx1 - 2, ny1 - 2, nx1 + nw + 2, ny1 + nh + 2, BORDER)
        blit_sprite(buf, W, H, nx1, ny1, npx, 1)

        # Sütun 2 ve 3: Seçenek A ve Seçenek B (8x + altında 1x)
        for col_x, col_w, label, sp in ((c2_x, c2_w, la, spa), (c3_x, c3_w, lb, spb)):
            fill_rect(buf, W, H, col_x, cur_y, col_x + col_w, cur_y + box_h, CARD_BG)
            draw_box(buf, W, H, col_x, cur_y, col_x + col_w, cur_y + box_h, BORDER)
            draw_text(buf, W, H, col_x + 12, cur_y + 10, label, TEXT_MAIN, scale=2)
            sx8 = col_x + (col_w - w * S) // 2
            sy8 = cur_y + 30
            blit_sprite(buf, W, H, sx8, sy8, sp, S)
            # 1x küçük önizleme
            sx1 = col_x + (col_w - w) // 2
            sy1 = sy8 + h * S + 14
            draw_box(buf, W, H, sx1 - 2, sy1 - 2, sx1 + w + 2, sy1 + h + 2, BORDER)
            blit_sprite(buf, W, H, sx1, sy1, sp, 1)
            draw_text(buf, W, H, sx1 + w + 10, sy1 + h // 2 - 4, "1X", TEXT_DIM, scale=2)

        cur_y += rh

    os.makedirs(OUT_DIR, exist_ok=True)
    png(OUT_PNG, W, H, buf)
    print(f"OK: {OUT_PNG} ({W}x{H})")


if __name__ == "__main__":
    build_sheet()
