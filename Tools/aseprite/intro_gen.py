# Açılış sinematik kareleri (GDD 1.1): 96x64 gerçek düşük çözünürlüklü piksel art,
# siyah ekranda ortalı küçük pencere + altta oyun kodunun göstereceği yazı için.
# Kurallar: GDD 14.2 paleti, kare içinde yazı yok, kenarlardan en az 4 px boşluk (x:4..91, y:4..59).
# Kullanım:
#   python Tools/aseprite/intro_gen.py --preview <klasor>
#   python Tools/aseprite/intro_gen.py
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ASEPRITE, ART, png

W, H = 96, 64
M = 4  # her kenardan en az 4 piksel boşluk

# GDD 14.2 paleti
BG   = (0x0B, 0x0B, 0x12)  # arka plan
INK  = (0x14, 0x16, 0x1F)  # kontur
D1   = (0x1C, 0x20, 0x33)  # koyu zemin
D2   = (0x2A, 0x2E, 0x45)  # orta koyu
D3   = (0x3A, 0x3F, 0x5C)  # duvar / TV kasası
G1   = (0x6B, 0x71, 0x94)  # orta gri / saç parlak
G2   = (0x8A, 0x8F, 0xA8)  # gölge gri
G3   = (0xC9, 0xCC, 0xD9)  # açık gri
WHT  = (0xF2, 0xF2, 0xF2)  # beyaz
HAIR = (0x4A, 0x4F, 0x6E)  # saç
SKIN = (0xE8, 0xC0, 0xA4)  # ten açık
SKN2 = (0xC2, 0x90, 0x74)  # ten gölge
CHEK = (0xE8, 0xA0, 0xA8)  # yanak

RED  = (0xE4, 0x3B, 0x44)  # Kırmızı tüp
REDD = (0x9C, 0x22, 0x2C)
BLU  = (0x3B, 0x7D, 0xDD)  # Mavi tüp
BLUD = (0x24, 0x4E, 0x94)
YEL  = (0xF4, 0xC4, 0x30)  # Sarı tüp
YELD = (0xB8, 0x88, 0x1C)
GRN  = (0x3F, 0xBF, 0x5F)  # Yeşil tüp
GRND = (0x24, 0x7A, 0x3E)


class Pix:
    def __init__(self, w=W, h=H, bg=BG):
        self.w, self.h = w, h
        self.buf = bytearray(bg) * (w * h)

    def px(self, x, y, c):
        x, y = int(x), int(y)
        if M <= x < self.w - M and M <= y < self.h - M:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def rect(self, x0, y0, x1, y1, c):
        x0, y0 = max(M, int(x0)), max(M, int(y0))
        x1, y1 = min(self.w - 1 - M, int(x1)), min(self.h - 1 - M, int(y1))
        for y in range(y0, y1 + 1):
            r = y * self.w * 3
            for x in range(x0, x1 + 1):
                i = r + x * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def box(self, x0, y0, x1, y1, c):
        self.rect(x0, y0, x1, y0, c)
        self.rect(x0, y1, x1, y1, c)
        self.rect(x0, y0, x0, y1, c)
        self.rect(x1, y0, x1, y1, c)

    def line(self, x0, y0, x1, y1, c):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy: err += dy; x0 += sx
            if e2 <= dx: err += dx; y0 += sy

    def stamp(self, grid, ox, oy, pal, outline=INK):
        pts = {}
        for j, row in enumerate(grid):
            for i, ch in enumerate(row):
                if ch != '.' and ch in pal:
                    pts[(ox + i, oy + j)] = pal[ch]
        if outline is not None:
            for (x, y) in pts:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + dx, y + dy) not in pts:
                        self.px(x + dx, y + dy, outline)
        for (x, y), c in pts.items():
            self.px(x, y, c)

    def rows(self):
        s = self.w * 3
        return [self.buf[y * s:(y + 1) * s] for y in range(self.h)]


def draw_crt_tv(p, x0, y0, x1, y1, f, mode="bars"):
    """
    2., 3., 4. (ve 5.) karelerde birebir aynı antenli tüplü TV:
    gri kasa, sağda hoparlör+düğme+kırmızı LED paneli, üstte V tavşan-kulak anten.
    mode:
      - 'bars'  : beyaz zemin + 4 renkli bozuk dikey şeritler (Kare 2)
      - 'flash' : bembeyaz parlama + kenarlarda 4 renk karlanma (Kare 3)
      - 'vortex': bembeyaz parlama + 4 renk kıvılcım karlanması (Kare 4)
      - 'snow'  : koyu gri/beyaz karlanma (Kare 5)
    """
    bw = x1 - x0 + 1
    bh = y1 - y0 + 1
    cx = (x0 + x1) // 2

    # Üstte iki tavşan-kulak anten (en az y=4 boşluğuna uyar)
    ant_h = min(9, max(5, y0 - M))
    ant_span = max(8, bw // 4)
    p.line(cx - 3, y0 - 1, cx - 3 - ant_span, y0 - ant_h, G1)
    p.px(cx - 3 - ant_span, y0 - ant_h, WHT)
    p.line(cx + 3, y0 - 1, cx + 3 + ant_span, y0 - ant_h, G1)
    p.px(cx + 3 + ant_span, y0 - ant_h, WHT)
    p.rect(cx - 5, y0 - 2, cx + 5, y0, D2)
    p.box(cx - 5, y0 - 2, cx + 5, y0, INK)

    # Gri TV kasası
    p.rect(x0, y0, x1, y1, D3)
    p.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 2, G1)  # üst ışık
    p.rect(x0 + 1, y1 - 2, x1 - 1, y1 - 1, D2)  # alt gölge
    p.box(x0, y0, x1, y1, INK)

    # Sağ kontrol paneli (hoparlör ızgarası + döner düğme + kırmızı LED)
    panel_w = max(7, bw // 6)
    px0 = x1 - panel_w - 2
    px1 = x1 - 3
    py0 = y0 + 4
    py1 = y1 - 4
    p.rect(px0, py0, px1, py1, D1)
    # Hoparlör çizgileri
    sp_end = py0 + (py1 - py0) // 2
    for hy in range(py0 + 2, sp_end, 3):
        p.line(px0 + 1, hy, px1 - 1, hy, INK)
    # Döner düğme
    ky = sp_end + 3
    if ky + 3 < py1 - 4:
        p.rect(px0 + 2, ky, px1 - 2, ky + 3, G1)
        p.box(px0 + 2, ky, px1 - 2, ky + 3, INK)
    # Kırmızı güç LED'i (kareye göre yanıp söner)
    led_c = RED if (f % 2 == 0 or mode != "snow") else REDD
    p.rect(px0 + 2, py1 - 4, px1 - 2, py1 - 2, led_c)

    # Ekran camı koordinatları
    ex0 = x0 + 4
    ey0 = y0 + 4
    ex1 = px0 - 3
    ey1 = y1 - 4
    ew = ex1 - ex0 + 1
    eh = ey1 - ey0 + 1

    if mode == "bars":
        p.rect(ex0, ey0, ex1, ey1, WHT)
        for y in range(ey0, ey1 + 1, 2):
            p.line(ex0, y, ex1, y, G3)
        colors = (RED, BLU, YEL, GRN)
        for idx, col in enumerate(colors):
            bx = ex0 + int((idx + 0.5) * ew / 4.0) - 1
            for y in range(ey0, ey1 + 1):
                jit = 0
                if ((y + f * 9 + idx * 5) % 13) < 3:
                    jit = 2 if ((y + f) % 2 == 0) else -2
                p.rect(max(ex0, bx + jit), y, min(ex1, bx + jit + 2), y, col)
        # Tarayan parlak beyaz bant
        sy = ey0 + 4 + (f * max(5, eh // 3)) % max(1, eh - 4)
        p.rect(ex0, sy, ex1, min(ey1, sy + 2), WHT)

    elif mode in ("flash", "vortex"):
        # Bembeyaz parlama + 4 renkli karlanma noktaları (pencere/çubuk YOK!)
        p.rect(ex0, ey0, ex1, ey1, WHT)
        colors = (RED, BLU, YEL, GRN)
        for y in range(ey0, ey1 + 1):
            if y % 3 == (f % 3):
                p.line(ex0, y, ex1, y, G3)
            for x in range(ex0, ex1 + 1):
                # Kenarlara yakın yerlerde 4 renkli karlanma titreşir
                edge = (x - ex0 < 4) or (ex1 - x < 4) or (y - ey0 < 4) or (ey1 - y < 4)
                hsh = (x * 19 + y * 37 + f * 23) % 29
                if edge and hsh < 4:
                    p.px(x, y, colors[hsh])
                elif mode == "vortex" and hsh == 7:
                    p.px(x, y, colors[(x + y + f) % 4])

    elif mode == "snow":
        p.rect(ex0, ey0, ex1, ey1, D1)
        colors = (RED, BLU, YEL, GRN)
        for y in range(ey0, ey1 + 1):
            for x in range(ex0, ex1 + 1):
                v = (x * 17 + y * 31 + f * 13) % 11
                if v == 0: p.px(x, y, WHT)
                elif v in (2, 3): p.px(x, y, G2)
                elif v == 5 and ((x + y + f) % 7 == 0):
                    p.px(x, y, colors[(x + f) % 4])

    p.box(ex0 - 1, ey0 - 1, ex1 + 1, ey1 + 1, INK)
    return (ex0, ey0, ex1, ey1)


# ============================================================================
# KARE 1 — SARI KASET TAKILIYOR (96x64, 2 kare)
#   - 4 renkli yarım yırtık kaset etiketi (kırmızı, mavi, sarı, yeşil)
#   - Kola bağlı, parmakları kaseti kavrayan SKIN/SKN2 iki tonlu eller
#   - Kenarlardan >= 4px boşluk
# ============================================================================
def panel1(f):
    p = Pix(W, H, BG)
    # Koyu masa/zemin şeridi (kenarlara değmez)
    p.rect(6, 40, 89, 59, D1)

    # Retro konsol gövdesi
    p.rect(12, 36, 83, 57, G3)
    p.rect(12, 47, 83, 57, G2)
    p.rect(12, 43, 83, 45, RED)
    p.rect(25, 38, 70, 41, INK)      # kaset yuvası
    p.box(12, 36, 83, 57, INK)
    p.line(13, 47, 82, 47, INK)
    # Ön portlar + yanıp sönen kırmızı güç LED'i
    p.rect(17, 50, 23, 54, D2); p.box(17, 50, 23, 54, INK)
    p.rect(26, 50, 32, 54, D2); p.box(26, 50, 32, 54, INK)
    p.rect(73, 50, 78, 53, RED if f == 1 else REDD); p.box(73, 50, 78, 53, INK)

    # Sarı kaset (f=0 biraz yukarıda, f=1 tık diye yuvada)
    dy = 0 if f == 0 else 4
    kx0, ky0, kx1, ky1 = 28, 12 + dy, 67, 38 + dy
    p.rect(kx0, ky0, kx1, ky1, YEL)
    p.rect(kx0, ky0, kx1, ky0 + 2, WHT)   # üst parlaklık
    p.rect(kx1 - 3, ky0, kx1, ky1, YELD)  # sağ gölge
    # Yan oluklar
    for gy in (ky0 + 5, ky0 + 8, ky0 + 11):
        p.line(kx0 + 2, gy, kx0 + 5, gy, YELD)
        p.line(kx1 - 5, gy, kx1 - 2, gy, YELD)

    # KASET ETİKETİ: 4 renk şerit (kırmızı, mavi, sarı, yeşil) + SAĞ ALT YARIM YIRTIK!
    lx0, ly0, lx1, ly1 = kx0 + 8, ky0 + 6, kx1 - 8, ky1 - 7
    # Yırtık sınırı: her satırda etiketin sağda bittiği x (aşağı indikçe sola kırık yırtık!)
    tear_cuts = [0, 0, 1, 0, 3, 5, 4, 8, 10, 9, 13, 15, 14, 17]
    for row_i, y in enumerate(range(ly0, ly1 + 1)):
        cut = tear_cuts[min(row_i, len(tear_cuts) - 1)]
        rx = lx1 - cut
        if rx < lx0 + 2:
            continue
        # Beyaz etiket tabanı
        p.rect(lx0, y, rx, y, WHT)
        # İç 4 renk şerit (üstten alta: kırmızı, mavi, sarı, yeşil)
        if ly0 + 1 <= y <= ly1 - 1:
            if row_i <= 3: c_band = RED
            elif row_i <= 6: c_band = BLU
            elif row_i <= 9: c_band = YEL
            else: c_band = GRN
            if rx - 1 >= lx0 + 1:
                p.rect(lx0 + 1, y, rx - 1, y, c_band)
        # Yırtık kenar beyaz kâğıt kıvrımı
        if cut > 0:
            p.px(rx, y, WHT)
            p.px(rx + 1, y, YELD)
    # Etiketin sağlam kalan sol & üst çerçevesi
    p.line(lx0, ly0, lx1, ly0, INK)
    p.line(lx0, ly0, lx0, ly1, INK)
    p.line(lx0, ly1, lx1 - tear_cuts[-1], ly1, INK)
    p.box(kx0, ky0, kx1, ky1, INK)

    # KOLA BAĞLI, PARMAKLARI KASETİ KAVRAYAN İKİ TONLU (SKIN/SKN2) ELLER
    # Kenarlardan >= 4px içeride başlar (x=6..32 ve x=63..89)
    left_arm_hand = [
        "....................ssssss...",
        "..................sssssssss..",
        "........RRRR....sssSSssssss..",
        ".....RRRRRRRssssssSSsssssss..",
        "....WWWWWWWWssssssSSsssssss..",
        "...BBBBBBBBBsssssSSsssssss...",
        "...BBBBBBBB..ssssSSssssss....",
        "....BBBBBB....SSSSSSSSss.....",
    ]
    right_arm_hand = [r[::-1] for r in left_arm_hand]
    hpal = {'R': RED, 'W': WHT, 'B': D3, 's': SKIN, 'S': SKN2}
    p.stamp(left_arm_hand, 4, 15 + dy, hpal, outline=INK)
    p.stamp(right_arm_hand, 63, 15 + dy, hpal, outline=INK)

    # Kasetin kenarını tutan başparmak uçları (kasetin üstünde, kavramayı netleştirir)
    p.rect(kx0 + 1, 19 + dy, kx0 + 4, 21 + dy, SKIN)
    p.line(kx0 + 1, 21 + dy, kx0 + 4, 21 + dy, SKN2)
    p.box(kx0, 18 + dy, kx0 + 5, 22 + dy, INK)

    p.rect(kx1 - 4, 19 + dy, kx1 - 1, 21 + dy, SKIN)
    p.line(kx1 - 4, 21 + dy, kx1 - 1, 21 + dy, SKN2)
    p.box(kx1 - 5, 18 + dy, kx1, 22 + dy, INK)

    # f=1'de "klik" parlama çizgileri
    if f == 1:
        for x0, y0, x1, y1 in [(20, 34, 16, 31), (20, 39, 16, 40), (75, 34, 79, 31), (75, 39, 79, 40)]:
            p.line(x0, y0, x1, y1, WHT)
    return p


# ============================================================================
# KARE 2 — TÜPLÜ TV PARLIYOR (96x64, 3 kare — referans TV tasarımı)
# ============================================================================
def panel2(f):
    p = Pix(W, H, BG)
    draw_crt_tv(p, 14, 13, 81, 56, f, mode="bars")
    return p


# ============================================================================
# KARE 3 — ODA IŞIKLA DOLUYOR (96x64, 3 kare)
#   - Birebir AYNI antenli tüplü TV (sağda/arkada), ekran bembeyaz parlama + 4 renk karlanma
#   - Çocuk TV'nin önünde yerde oturuyor, arkadan koyu siluet + beyaz rim light
#   - Kafa, saç, boyun, omuzlar, bağdaş/oturuş net okunuyor (koni yok!)
# ============================================================================
def panel3(f):
    p = Pix(W, H, BG)

    # Hafif zemin çizgisi (oda derinliği)
    p.rect(6, 46, 89, 59, D1)
    p.line(6, 46, 89, 46, D2)

    # Birebir AYNI antenli tüplü TV (biraz sağda, çocuğun karşısında)
    ex0, ey0, ex1, ey1 = draw_crt_tv(p, 34, 13, 89, 48, f, mode="flash")

    # Ekrandan sola/öne yayılan titreşen ışık huzmeleri
    rays = [
        (ex0 - 1, ey0 + 2, 8, 8 + f, G2),
        (ex0 - 1, ey0 + 12, 6, 20, D3),
        (ex0 - 1, ey1 - 6, 8, 44 - f, D3),
        (ex0 - 1, ey1, 12, 56, G2),
    ]
    for rx0, ry0, rx1, ry1, rc in rays:
        p.line(rx0, ry0, rx1, ry1, rc)

    # ÇOCUK: TV'nin önünde yerde oturuyor, arkadan koyu siluet + keskin beyaz RIM LIGHT!
    # Kafa, dağınık saç, boyun, omuzlar, kollar ve oturan gövde ayrı ayrı net okunur!
    kid_back = [
        ".....kk.kk.kk.......",
        "....kkkkkkkkkW......",
        "...kkkkkkkkkkkW.....",
        "..kkkkkkkkkkkkkW....",
        "..kkkkkkkkkkkkkW....",
        "..kkkkkkkkkkkkkW....",
        "...kkkkkkkkkkkW.....",
        "....kkkkkkkkkW......",
        "......kkkkkkW.......",
        "....kkkkkkkkkkW.....",
        "..kkkkkkkkkkkkkkW...",
        ".kkkkkkkkkkkkkkkkW..",
        ".kkk.kkkkkkkkk.kkW..",
        ".kkk.kkkkkkkkk.kkW..",
        ".kk..kkkkkkkkk..kW..",
        ".....kkkkkkkkkW.....",
        "...kkkkkkkkkkkkkW...",
        "..kkkkkkkkkkkkkkkW..",
        "..kkkkkkkkkkkkkkkW..",
    ]
    kpal = {'k': INK, 'W': WHT}
    # Sol kenara ince koyu gri dış çizgi, sağ kenar zaten WHT rim light
    p.stamp(kid_back, 10, 39, kpal, outline=D2)
    # Sağ (TV'ye bakan) kenarda rim light'ı 1px daha belirgin tut
    for j, row in enumerate(kid_back):
        for i, ch in enumerate(row):
            if ch == 'W':
                p.px(10 + i, 39 + j, WHT)
                if i > 0 and row[i - 1] == 'k':
                    p.px(10 + i - 1, 39 + j, G2)

    # Yerde parlayan 4 renkli küçük ışık kıvılcımları (TV ışığı zemine vuruyor)
    for idx, (sx, sy, sc) in enumerate([(34, 54, RED), (46, 52, BLU), (60, 55, YEL), (74, 53, GRN)]):
        p.rect(sx, sy - ((f + idx) % 2), sx + 1, sy - ((f + idx) % 2), sc)
    return p


# ============================================================================
# KARE 4 — ÇOCUK EKRANA ÇEKİLİYOR (96x64, 3 kare)
#   - Sağda birebir AYNI antenli tüplü TV (gri kasa, sağda düğme paneli, 2 anten)
#   - Soldan sağa uzayarak çekilen okunur çocuk (kafa, gövde, kollar, bacaklar)
#   - Etrafından ekrana akan 4 renkli pikseller
# ============================================================================
def panel4(f):
    p = Pix(W, H, BG)

    # Sağda birebir AYNI antenli tüplü TV (kompakt boyut, tüm detaylar aynı!)
    ex0, ey0, ex1, ey1 = draw_crt_tv(p, 52, 14, 90, 52, f, mode="vortex")

    # TV ekranından sola doğru çekim çizgileri
    for y0, y1, col in [(ey0, 8, G2), (ey0 + 10, 20, D3), (ey1 - 10, 44, D3), (ey1, 56, G2)]:
        p.line(ex0 - 1, y0, 6 + f * 2, y1, col)

    # AYNI ÇOCUK — ekrana doğru yatay uzanmış (kafa, saç, gövde, iki kol, iki bacak net!)
    kid_pull = [
        "...............kkkkk..............",
        "..............kkkkkkkW............",
        ".............kkkkkkkkkW...........",
        ".............kkkkkkkkkW....WWWW...",
        "..............kkkkkkkWW..WW.......",
        ".....kkkk.....kkkkkkWWWW..........",
        "..kkkkkkkkkkkkkkkkkkW.............",
        ".kkkkkk..kkkkkkkkkkkkWWW..........",
        ".........kkkkkkkkkkkkkkkWW........",
        ".......kkkkkkkkkkkkkkkkkW.........",
        "....kkkkkk......kkkkk.............",
        "..kkkkk...........kkkk............",
    ]
    kpal = {'k': INK, 'W': WHT}
    ox = 12 + f * 2
    oy = 26 + (0 if f != 1 else -1)
    p.stamp(kid_pull, ox, oy, kpal, outline=G2)
    # TV'ye bakan beyaz parıltıyı koru
    for j, row in enumerate(kid_pull):
        for i, ch in enumerate(row):
            if ch == 'W':
                p.px(ox + i, oy + j, WHT)

    # Çocuğun etrafından TV ekranına doğru akan 4 renkli pikseller
    stream_dots = [
        (8, 16, 2, RED), (14, 46, 2, BLU), (22, 18, 2, YEL), (26, 48, 2, GRN),
        (36, 20, 2, RED), (38, 42, 2, BLU), (42, 24, 3, YEL), (44, 38, 2, GRN),
        (32, 34, 2, WHT), (46, 30, 2, WHT), (48, 44, 2, RED), (46, 18, 2, BLU),
    ]
    for idx, (dx0, dy0, sz, col) in enumerate(stream_dots):
        step = (f * 5 + idx * 3) % 14
        x = min(ex0 - 2, dx0 + step)
        y = dy0 + (1 if (idx % 2 == 0 and f == 1) else 0)
        p.rect(x, y, x + sz - 1, y + sz - 1, col)
    return p


# ============================================================================
# KARE 5 — SAHTE ODADA UYANIŞ (96x64, 3 kare)
#   - Oyun karakteri (beyaz gövde, kırmızı atkı) odanın ortasında yerde, yeni uyanmış
#   - Arka duvarda pikselli & hafif titreşimli tuhaf pencere + karlı TV ("bir şeyler tuhaf")
#   - Kenarlardan >= 4px boşluk
# ============================================================================
def panel5(f):
    p = Pix(W, H, BG)

    # Oda arka duvarı ve damalı zemini (x:6..89, y:6..59 — kenarlara değmez!)
    p.rect(6, 6, 89, 36, D1)
    for y in range(37, 60):
        for x in range(6, 90):
            c = D2 if (((x // 7) + (y // 5)) % 2 == 0) else D1
            p.px(x, y, c)
    p.line(6, 36, 89, 36, D3)
    p.box(6, 6, 89, 59, D2)

    # SOL ARKA DUVARDA PİKSELLİ & TİTREŞİMLİ TUHAF PENCERE!
    # Normal gece gökyüzü yerine kare piksel bloklarına bozulmuş, karelerde 1px kayan pencere
    wx0, wy0, wx1, wy1 = 12, 10, 32, 28
    jit_x = 1 if f == 1 else 0
    p.rect(wx0, wy0, wx1, wy1, INK)
    # Pikselli gökyüzü blokları (hafif bozuk/titreşimli)
    win_cols = (BLUD, D2, D3, BLU)
    for gy in range(wy0 + 1, wy1, 3):
        row_shift = jit_x if ((gy // 3) % 2 == 0) else 0
        for gx in range(wx0 + 1, wx1, 3):
            c = win_cols[((gx + gy) // 3 + f) % 4]
            p.rect(max(wx0 + 1, gx + row_shift), gy, min(wx1 - 1, gx + 1 + row_shift), min(wy1 - 1, gy + 1), c)
    # Pencere içinde tek tük kayan tuhaf renk pikselleri
    p.px(wx0 + 5 + jit_x, wy0 + 5, YEL)
    p.px(wx0 + 14 - jit_x, wy0 + 11, RED if f != 2 else GRN)
    # Pencere çerçevesi + artısı (bir çizgisi hafif kayık — "bir şeyler tuhaf" hissi!)
    p.line(wx0, wy0 + 9, wx1, wy0 + 9, D3)
    p.line(wx0 + 10 + (1 if f == 2 else 0), wy0, wx0 + 10, wy1, D3)
    p.box(wx0, wy0, wx1, wy1, G1)

    # SAĞ ARKA KÖŞEDE AYNI ANTENLİ TÜPLÜ TV (karıncalı!)
    draw_crt_tv(p, 58, 15, 85, 36, f, mode="snow")

    # ODANIN ORTASINDA YERDE, YENİ UYANMIŞ OYUN KARAKTERİ (beyaz gövde + kırmızı atkı)
    # f=0,2: yerde hafif oturup doğrulmuş, şaşkın nokta gözlerle etrafa bakıyor
    # f=1: 1px nefes/göz kırpma hareketi
    eye = 'E' if f != 1 else 'L'
    hero_wake = [
        "...HHHHHH...",
        "..HHhhHHHH..",
        ".HHHHHHHHHH.",
        ".HWHHWWWHWH.",
        ".WWWWWWWWWW.",
        f".W{eye}WWWWWW{eye}W.",
        ".WpWWWWWWpW.",
        "..LWWWWWWL..",
        "..RRRRRRRR..",
        ".RRRRWWWW...",
        "RRR..WWWW...",
        "....WWWWWW..",
        "...WWSSSSWW.",
    ]
    hpal = {'H': HAIR, 'h': G1, 'W': WHT, 'L': G3, 'S': G2, 'E': INK, 'p': CHEK, 'R': RED}
    hx, hy = 41, 41 + (1 if f == 2 else 0)
    # Yerde gölge
    p.rect(hx - 1, hy + 13, hx + 12, hy + 14, INK)
    p.stamp(hero_wake, hx, hy, hpal, outline=INK)

    # Oda köşesinde hafif titreyen 2 glitch pikseli (sahte oda ipucu)
    if f == 1:
        p.rect(24, 46, 26, 46, BLU)
        p.rect(68, 48, 70, 48, RED)
    elif f == 2:
        p.rect(22, 46, 24, 46, GRN)
        p.rect(70, 48, 71, 48, YEL)
    return p


def export_aseprite(name, png_paths, ms=280):
    out = os.path.join(ART, name + ".aseprite")
    L = [
        "local first = Image{ fromFile = [[%s]] }" % png_paths[0],
        "local spr = Sprite(first.width, first.height, ColorMode.RGB)",
        "spr.layers[1].name = 'Body'",
        "spr:newCel(spr.layers[1], 1, first, Point(0, 0))",
        "spr.frames[1].duration = %f" % (ms / 1000.0),
    ]
    for i, path in enumerate(png_paths[1:], start=2):
        L.append("spr:newEmptyFrame()")
        L.append("do local img = Image{ fromFile = [[%s]] }; spr:newCel(spr.layers[1], %d, img, Point(0, 0)) end" % (path, i))
        L.append("spr.frames[%d].duration = %f" % (i, ms / 1000.0))
    L.append("do local t = spr:newTag(1, %d); t.name = 'loop' end" % len(png_paths))
    L.append("spr:saveAs([[%s]])" % out)
    lua = os.path.join(os.environ.get("TEMP", "."), "gen_%s.lua" % name)
    open(lua, 'w', encoding='utf-8').write("\n".join(L) + "\n")
    subprocess.run([ASEPRITE, "-b", "--script", lua], check=True)
    return out


def main():
    preview_only = "--preview" in sys.argv
    out_dir = os.path.join(os.environ.get("TEMP", "."), "intro_panels")
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        out_dir = sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)

    panels = [
        ("IntroPanel1", panel1, 2, 420),
        ("IntroPanel2", panel2, 3, 180),
        ("IntroPanel3", panel3, 3, 240),
        ("IntroPanel4", panel4, 3, 180),
        ("IntroPanel5", panel5, 3, 340),
    ]
    for name, fn, nframes, ms in panels:
        paths = []
        for f in range(nframes):
            pix = fn(f)
            path = os.path.join(out_dir, f"{name}_f{f}.png")
            png(path, W, H, pix.rows())
            paths.append(path)
        print(f"Rendered {name}: {nframes} frames ({W}x{H})")
        if not preview_only:
            ase = export_aseprite(name, paths, ms=ms)
            print(f"Exported {ase}")


if __name__ == "__main__":
    main()
