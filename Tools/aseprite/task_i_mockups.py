# Görev I (Bölüm 1): Taslak PNG üreticisi
# Çıktılar:
#   docs/mockups/I/guardian_opt1-3.png
#   docs/mockups/I/moves_opt1-3.png
#   docs/mockups/I/bullets_opt1-2.png
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PAL, ROOT, compose, outlined, png, shift
import enemies2_gen as e2

OUT_DIR = os.path.join(ROOT, "docs", "mockups", "I")
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Basit 3x5 piksel yazı tipi (etiketler için)
# ---------------------------------------------------------------------------
FONT = {
    'A': ["010","101","111","101","101"], 'B': ["110","101","110","101","110"],
    'C': ["011","100","100","100","011"], 'D': ["110","101","101","101","110"],
    'E': ["111","100","110","100","111"], 'F': ["111","100","110","100","100"],
    'G': ["011","100","101","101","011"], 'H': ["101","101","111","101","101"],
    'I': ["111","010","010","010","111"], 'J': ["001","001","001","101","010"],
    'K': ["101","101","110","101","101"], 'L': ["100","100","100","100","111"],
    'M': ["101","111","111","101","101"], 'N': ["110","101","101","101","101"],
    'O': ["010","101","101","101","010"], 'P': ["110","101","110","100","100"],
    'Q': ["010","101","101","111","001"], 'R': ["110","101","110","101","101"],
    'S': ["011","100","010","001","110"], 'T': ["111","010","010","010","010"],
    'U': ["101","101","101","101","111"], 'V': ["101","101","101","101","010"],
    'W': ["101","101","111","111","101"], 'X': ["101","101","010","101","101"],
    'Y': ["101","101","010","010","010"], 'Z': ["111","001","010","100","111"],
    '0': ["111","101","101","101","111"], '1': ["010","110","010","010","111"],
    '2': ["110","001","010","100","111"], '3': ["110","001","010","001","110"],
    '4': ["101","101","111","001","001"], '5': ["111","100","110","001","110"],
    '6': ["011","100","111","101","111"], '7': ["111","001","010","010","010"],
    '8': ["111","101","111","101","111"], '9': ["111","101","111","001","110"],
    '-': ["000","000","111","000","000"], '+': ["000","010","111","010","000"],
    ':': ["000","010","000","010","000"], '/': ["001","001","010","100","100"],
    '(': ["010","100","100","100","010"], ')': ["010","001","001","001","010"],
    '.': ["000","000","000","000","010"], ' ': ["000","000","000","000","000"],
}

TR_MAP = str.maketrans("ÇĞİÖŞÜçğıöşü", "CGIOSUCGIOSU")

def make_canvas(w, h, checker=True):
    c0, c1 = (0x14, 0x17, 0x26), (0x1A, 0x1E, 0x30)
    bg = (0x11, 0x13, 0x20)
    if not checker:
        return [[bg for _ in range(w)] for _ in range(h)]
    return [[c0 if ((x // 8 + y // 8) % 2 == 0) else c1 for x in range(w)] for y in range(h)]

def draw_rect_rgb(canvas, x0, y0, x1, y1, col):
    h, w = len(canvas), len(canvas[0])
    for y in range(max(0, y0), min(h, y1 + 1)):
        for x in range(max(0, x0), min(w, x1 + 1)):
            canvas[y][x] = col

def draw_box_rgb(canvas, x0, y0, x1, y1, col):
    h, w = len(canvas), len(canvas[0])
    for x in range(max(0, x0), min(w, x1 + 1)):
        if 0 <= y0 < h: canvas[y0][x] = col
        if 0 <= y1 < h: canvas[y1][x] = col
    for y in range(max(0, y0), min(h, y1 + 1)):
        if 0 <= x0 < w: canvas[y][x0] = col
        if 0 <= x1 < w: canvas[y][x1] = col

def draw_text(canvas, x, y, text, col=(0xE6, 0xE8, 0xF5)):
    s = text.translate(TR_MAP).upper()
    h, w = len(canvas), len(canvas[0])
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    px, py = cx + gx, y + gy
                    if 0 <= px < w and 0 <= py < h:
                        canvas[py][px] = col
        cx += 4

def tint_col(c, tint):
    col = PAL[c]
    if c in ('O', 'E'):
        return col
    return tuple(v * t // 255 for v, t in zip(col, tint))

def blit(canvas, ox, oy, px, tint=(255, 255, 255), hot_white=False):
    """hot_white=True: 'W' tam beyaz parlak çekirdek olarak kalır, 'L' ve 'S' renkle boyanır (neon mermi önizlemesi)."""
    h, w = len(canvas), len(canvas[0])
    for (x, y), c in px.items():
        dx, dy = ox + x, oy + y
        if 0 <= dx < w and 0 <= dy < h:
            if hot_white and c == 'W':
                # Beyaz çekirdeğe çok hafif renk dokunuşu (neon bloom hissi)
                canvas[dy][dx] = tuple(min(255, int(215 + t * 0.16)) for t in tint)
            elif hot_white and c == 'L':
                canvas[dy][dx] = tint
            elif hot_white and c == 'S':
                canvas[dy][dx] = tuple(int(t * 0.62) for t in tint)
            else:
                canvas[dy][dx] = tint_col(c, tint)

def save_scaled(path, canvas, scale=3):
    h, w = len(canvas), len(canvas[0])
    rows = []
    for row in canvas:
        line = []
        for p in row:
            line += list(p) * scale
        for _ in range(scale):
            rows.append(line)
    png(path, w * scale, h * scale, rows)

# Yardımcılar
rect = e2.rect
disc = e2.disc
poly = e2.poly
put = e2.put
shade_left = e2.shade_left
volume = e2.volume

def clamp(px, w, h):
    return {(x, y): c for (x, y), c in px.items() if 0 <= x < w and 0 <= y < h}

# ============================================================================
# 1. GUARDIAN MOCKUP: guardian_opt1-3.png
# ============================================================================

# --- Seçenek 1: Ağır Zırhlı Şövalye (Mecha-Knight / Siege Plating) ---
def g_runner_opt1():
    cape = {}
    poly(cape, [(5, 16), (13, 16), (4, 32), (1, 29)], 'S')
    put(cape, [(4, 24), (3, 27), (2, 29)], 'L')
    px = {}
    # Kalın zırhlı bacaklar ve dizlikler
    rect(px, 10, 26, 14, 33, 'S')
    rect(px, 9, 32, 15, 34, 'S')
    rect(px, 21, 25, 25, 33, 'W')
    rect(px, 21, 27, 25, 29, 'L')  # diz plakası
    rect(px, 21, 32, 27, 34, 'S')
    # Geniş zırhlı göğüs + parlak çekirdek
    rect(px, 10, 16, 25, 26, 'W')
    rect(px, 10, 24, 25, 26, 'S')
    rect(px, 16, 18, 21, 22, 'E')  # çekirdek yuvası
    rect(px, 17, 19, 20, 21, 'W')  # parlayan çekirdek
    # Dev dikenli omuzluklar (arka ve ön)
    poly(px, [(6, 14), (13, 13), (14, 20), (7, 20)], 'L')
    put(px, [(7, 12), (8, 13), (10, 11), (10, 12)], 'W')  # omuz dikenleri
    poly(px, [(22, 13), (30, 14), (29, 20), (22, 20)], 'W')
    put(px, [(27, 11), (27, 12), (29, 12)], 'W')
    # Ön kol / zırhlı eldiven (bıçaklı)
    rect(px, 24, 20, 31, 23, 'W')
    rect(px, 28, 19, 33, 24, 'L')
    put(px, [(34, 21), (34, 22)], 'W')
    shade_left(px, 2)
    # Köşeli savaş miğferi + çift boynuz + tek yarık vizör
    head = {}
    poly(head, [(12, 6), (24, 6), (26, 15), (11, 15)], 'W')
    rect(head, 11, 10, 26, 11, 'S')  # miğfer kaşı
    rect(head, 14, 11, 25, 14, 'E')  # koyu vizör
    rect(head, 18, 12, 24, 13, 'W')  # parlak tek göz şeridi
    # Boynuzlar / sorguç
    poly(head, [(11, 7), (7, 2), (14, 5)], 'W')
    poly(head, [(24, 7), (28, 2), (21, 5)], 'W')
    rect(head, 17, 3, 19, 6, 'L')
    shade_left(head, 1)
    return volume(compose(36, 36, cape, px, head))

def g_shooter_opt1():
    body = {}
    # Ağır 3 zırhlı tank ayağı
    for lx in (6, 16, 26):
        rect(body, lx, 26, lx + 3, 32, 'S')
        rect(body, lx - 1, 31, lx + 4, 33, 'S')
        rect(body, lx, 27, lx + 2, 28, 'L')
    # Zırhlı gövde + yan kalkan kanatları
    rect(body, 6, 11, 28, 26, 'W')
    rect(body, 6, 23, 28, 26, 'S')
    poly(body, [(3, 13), (7, 10), (7, 25), (3, 23)], 'L')  # sol zırh kanadı
    poly(body, [(28, 10), (31, 13), (31, 23), (28, 25)], 'L')
    # Üst taret kulesi
    rect(body, 10, 6, 24, 11, 'W')
    rect(body, 12, 4, 22, 6, 'L')
    # Koyu vizör + 3 optik lens
    rect(body, 10, 14, 25, 18, 'E')
    rect(body, 13, 15, 22, 17, 'W')
    put(body, [(16, 15), (16, 16), (19, 15), (19, 16)], 'E')
    # Perçinler
    for rx in (8, 26):
        put(body, [(rx, 12), (rx, 21)], 'S')
    shade_left(body, 2)
    # Çift raylı ağır top (Gun katmanı)
    gun = {}
    rect(gun, 18, 14, 33, 17, 'W')
    rect(gun, 18, 19, 33, 22, 'W')
    rect(gun, 18, 17, 29, 19, 'S')
    rect(gun, 22, 13, 25, 23, 'L')  # namlu kelepçesi
    rect(gun, 32, 13, 34, 23, 'L')
    put(gun, [(34, 15), (34, 16), (34, 20), (34, 21)], 'E')
    return volume(compose(36, 36, body, gun))

# --- Seçenek 2: Bozuk Çekirdek / Siber-Kafes (Glitch-Core / Floating Armor) ---
def g_runner_opt2():
    px = {}
    # İnce enerjili bacaklar + havada duran dizlik
    rect(px, 11, 26, 13, 33, 'S')
    rect(px, 22, 26, 24, 33, 'W')
    rect(px, 21, 32, 26, 34, 'S')
    rect(px, 10, 32, 14, 34, 'S')
    # Açık siber-kafes gövde: ortada çok parlak elmas çekirdek
    poly(px, [(12, 16), (24, 16), (22, 26), (14, 26)], 'E')
    poly(px, [(18, 17), (22, 21), (18, 25), (14, 21)], 'W')  # dev elmas çekirdek
    # Kaburga zırh çerçeveleri (ayrık his)
    rect(px, 11, 16, 14, 24, 'L')
    rect(px, 22, 16, 25, 24, 'W')
    # Havada süzülen köşeli omuz plakaları
    poly(px, [(4, 13), (9, 11), (10, 17), (5, 18)], 'W')
    poly(px, [(26, 12), (32, 14), (30, 19), (25, 17)], 'W')
    # Pençeli enerji kolu
    poly(px, [(24, 21), (33, 19), (34, 22), (26, 24)], 'W')
    put(px, [(34, 18), (34, 23)], 'L')
    # Baş: kırık maskeli kafa + tepede süzülen 3 parçalı hale
    poly(px, [(13, 7), (23, 7), (25, 14), (12, 14)], 'W')
    rect(px, 14, 9, 24, 13, 'E')
    put(px, [(19, 10), (20, 10), (21, 10), (22, 10), (20, 11), (21, 11)], 'W')  # x-benzeri parlak çekirdek göz
    halo = {}
    rect(halo, 11, 3, 14, 4, 'W')
    rect(halo, 16, 1, 20, 3, 'W')
    rect(halo, 22, 3, 25, 4, 'W')
    # Arkada glitch izi
    gl = {(3, 21): 'W', (4, 21): 'L', (2, 25): 'S', (5, 27): 'W'}
    return volume(compose(36, 36, px, halo, gl))

def g_shooter_opt2():
    px = {}
    # Altında süzülen enerji halkası (ayaksız/uçan siber nöbetçi!)
    rect(px, 10, 30, 25, 31, 'W')
    rect(px, 13, 32, 22, 33, 'L')
    put(px, [(8, 29), (27, 29)], 'L')
    # Altıgen dış kafes + merkez çekirdek
    poly(px, [(11, 8), (24, 8), (29, 17), (24, 26), (11, 26), (6, 17)], 'W')
    poly(px, [(13, 11), (22, 11), (25, 17), (22, 23), (13, 23), (10, 17)], 'E')
    disc(px, 17.5, 17.0, 4.0, 'W')  # büyük parlak göz/çekirdek
    rect(px, 17, 16, 18, 18, 'E')
    put(px, [(18, 16)], 'W')
    # Üst/yan süzülen stabilizatör kanatları
    poly(px, [(14, 2), (21, 2), (19, 6), (16, 6)], 'W')
    poly(px, [(2, 12), (5, 10), (5, 24), (2, 22)], 'L')
    # Çatallı plazma hızlandırıcı top (Gun)
    gun = {}
    rect(gun, 19, 13, 33, 15, 'W')
    rect(gun, 19, 19, 33, 21, 'W')
    rect(gun, 21, 16, 31, 18, 'E')
    for bx in (22, 26, 30):
        rect(gun, bx, 16, bx + 1, 18, 'W')  # ortada parlayan ark bobinleri
    return volume(compose(36, 36, px, gun))

# --- Seçenek 3: Retro Konsol Donanımı / CRT-Sentinel ---
def g_runner_opt3():
    px = {}
    # Ağır piston bacaklar
    rect(px, 10, 26, 14, 33, 'S')
    rect(px, 21, 26, 25, 33, 'W')
    rect(px, 9, 32, 15, 34, 'S')
    rect(px, 20, 32, 27, 34, 'S')
    # Perçinli kasa gövde + LED barları
    rect(px, 9, 16, 26, 26, 'W')
    rect(px, 9, 24, 26, 26, 'S')
    rect(px, 12, 18, 23, 22, 'L')
    # 3 güç LED'i
    for lx in (14, 17, 20):
        rect(px, lx, 19, lx + 1, 21, 'E')
        put(px, [(lx, 19)], 'W')
    # Soğutucu ızgara omuzlar (heat-sink fins)
    for oy in (15, 17, 19):
        rect(px, 5, oy, 8, oy, 'W')
        rect(px, 27, oy, 30, oy, 'W')
    # Kol: küt mekanik tokmak
    rect(px, 26, 21, 32, 24, 'W')
    rect(px, 30, 20, 33, 25, 'L')
    shade_left(px, 2)
    # Köşeli CRT monitör baş + çift anten + tarama çizgili ekran
    head = {}
    rect(head, 10, 5, 25, 15, 'W')
    rect(head, 11, 6, 24, 14, 'L')
    rect(head, 12, 7, 23, 13, 'E')
    # Ekranda parlak kızgın kaşlı gözler + scanline
    rect(head, 15, 9, 17, 10, 'W')
    rect(head, 20, 9, 22, 10, 'W')
    put(head, [(14, 12), (16, 12), (18, 12), (20, 12), (22, 12)], 'S')
    # Çift anten
    rect(head, 12, 1, 13, 4, 'S'); put(head, [(12, 1)], 'W')
    rect(head, 22, 1, 23, 4, 'S'); put(head, [(22, 1)], 'W')
    return volume(compose(36, 36, px, head))

def g_shooter_opt3():
    px = {}
    # Paletli/tırtıllı ağır taban
    rect(px, 6, 27, 29, 33, 'S')
    rect(px, 8, 28, 27, 32, 'E')
    for wx in (10, 15, 20, 25):
        rect(px, wx, 29, wx + 2, 31, 'L')
    # Arcade kabini / CRT kule gövde
    rect(px, 7, 7, 27, 26, 'W')
    rect(px, 7, 23, 27, 26, 'S')
    rect(px, 9, 9, 25, 20, 'L')
    rect(px, 10, 10, 24, 19, 'E')
    # Ekranda nişangâh (crosshair)
    rect(px, 16, 11, 17, 18, 'W')
    rect(px, 12, 14, 21, 15, 'W')
    rect(px, 15, 13, 18, 16, 'E')
    put(px, [(16, 14), (17, 14)], 'W')
    # Üstte uyarı lambası
    rect(px, 15, 4, 19, 6, 'W')
    put(px, [(17, 3)], 'W')
    shade_left(px, 2)
    # Döner 4 namlulu gatling + mermi tamburu (Gun)
    gun = {}
    rect(gun, 18, 15, 23, 22, 'L')  # tambur
    rect(gun, 22, 15, 34, 16, 'W')
    rect(gun, 22, 18, 34, 19, 'W')
    rect(gun, 22, 21, 34, 22, 'S')
    rect(gun, 26, 14, 27, 23, 'L')
    rect(gun, 31, 14, 32, 23, 'L')
    return volume(compose(36, 36, px, gun))

def build_guardian_mockup():
    # Normal düşman (24x24) + 3 seçenek (36x36), oyun ölçeğinde yan yana.
    # Üstte beyaz/gri asıl sprite, altta oyun renkleriyle (Kırmızı Runner, Mavi Shooter) önizleme.
    W = 264
    # Bölme çizgileri (metinden önce)
    c2 = make_canvas(W, 224, checker=True)
    for cx in (50, 118, 186):
        draw_rect_rgb(c2, cx, 14, cx, 220, (0x2A, 0x2E, 0x45))

    draw_text(c2, 6, 4, "BEKCI TASLAKLARI (OYUN OLCEGI: NORMAL 24X24 VS BEKCI 36X36)", (0xF2, 0xF2, 0xF2))

    cols = [
        ("NORMAL", 8),
        ("OPT 1: ZIRHLI", 56),
        ("OPT 2: CEKIRDEK", 124),
        ("OPT 3: CRT-MEKA", 192),
    ]
    for label, cx in cols:
        draw_text(c2, cx, 16, label, (0xC9, 0xCC, 0xD9))

    n_run = e2.runner(0)
    n_sht = {**e2.shooter('idle0'), **e2.shooter_gun()}

    runners = [n_run, g_runner_opt1(), g_runner_opt2(), g_runner_opt3()]
    shooters = [n_sht, g_shooter_opt1(), g_shooter_opt2(), g_shooter_opt3()]
    xs = [12, 62, 130, 198]

    # Satır 1: Runner (beyaz)
    draw_text(c2, 6, 26, "RUNNER (BEYAZ)", (0x8A, 0x8F, 0xA8))
    for i, sp in enumerate(runners):
        oy = 46 if i == 0 else 34
        blit(c2, xs[i], oy, sp, (255, 255, 255))

    # Satır 2: Runner (Kırmızı oyun rengi)
    draw_text(c2, 6, 74, "RUNNER (KIRMIZI)", (0xE4, 0x3B, 0x44))
    for i, sp in enumerate(runners):
        oy = 94 if i == 0 else 82
        blit(c2, xs[i], oy, sp, (0xE4, 0x3B, 0x44))

    # Satır 3: Shooter (beyaz)
    draw_text(c2, 6, 122, "SHOOTER (BEYAZ)", (0x8A, 0x8F, 0xA8))
    for i, sp in enumerate(shooters):
        oy = 142 if i == 0 else 130
        blit(c2, xs[i], oy, sp, (255, 255, 255))

    # Satır 4: Shooter (Mavi oyun rengi)
    draw_text(c2, 6, 168, "SHOOTER (MAVI)", (0x3B, 0x7D, 0xDD))
    for i, sp in enumerate(shooters):
        oy = 190 if i == 0 else 178
        blit(c2, xs[i], oy, sp, (0x3B, 0x7D, 0xDD))

    path = os.path.join(OUT_DIR, "guardian_opt1-3.png")
    save_scaled(path, c2, scale=4)
    print("wrote", path)


# ============================================================================
# 2. MOVES MOCKUP: moves_opt1-3.png
#    Runner: ref + lunge(2) + death(4)
#    Shooter: ref + warn(2) + death(4)
# ============================================================================

def runner_lunge_opt1(step):
    """Opt 1 (Keskin Arcade): 0=çömelip kurulma + parlak göz, 1=öne fırlama + keskin beyaz hilal izi."""
    px = {}
    if step == 0:
        # Geriye çömelmiş, dizler bükülü, miğfer ibiği ve çift göz korunur
        rect(px, 6, 19, 8, 22, 'S'); rect(px, 12, 19, 14, 22, 'W')
        rect(px, 7, 15, 14, 20, 'W'); rect(px, 7, 19, 14, 20, 'S')
        rect(px, 4, 16, 6, 18, 'S')
        e2.helmet_dome(px, 10, 9)
        rect(px, 9, 4, 10, 6, 'L')  # ibik
        rect(px, 4, 10, 16, 15, 'W'); rect(px, 6, 11, 15, 15, 'E')
        put(px, [(10, 13), (11, 13), (13, 13), (14, 13)], 'W')
        return compose(24, 24, px)
    else:
        # İleri atılma + önde parlak keskin darbe hilali + arkada hız çizgileri
        rect(px, 5, 17, 9, 20, 'S')
        rect(px, 9, 12, 17, 17, 'W'); rect(px, 9, 16, 17, 17, 'S')
        rect(px, 16, 12, 20, 14, 'W')
        e2.helmet_dome(px, 15, 7)
        rect(px, 13, 2, 14, 4, 'L')  # ibik
        rect(px, 9, 8, 20, 12, 'W'); rect(px, 12, 9, 19, 12, 'E')
        put(px, [(14, 10), (15, 10), (17, 10), (18, 10)], 'W')
        res = compose(24, 24, px)
        for p in [(21, 7), (22, 8), (23, 9), (23, 10), (23, 11), (22, 12), (21, 13), (22, 10)]:
            res[p] = 'W'
        for p in [(1, 11), (2, 11), (3, 11), (2, 14), (3, 14), (4, 14), (1, 17), (2, 17)]:
            res[p] = 'W' if p[0] > 1 else 'L'
        return clamp(res, 24, 24)

def runner_death_opt1(step):
    """Opt 1 (Keskin Arcade): öne yuvarlanıp net parçalara ayrılma."""
    if step == 0:
        # Sert darbe: öne eğilme + darbe yıldızı
        px = {}
        rect(px, 8, 18, 10, 22, 'S'); rect(px, 13, 18, 15, 22, 'W')
        rect(px, 9, 13, 17, 18, 'W')
        e2.helmet_dome(px, 15, 8)
        rect(px, 10, 9, 20, 13, 'W'); rect(px, 13, 10, 19, 13, 'E')
        res = compose(24, 24, px)
        for p in [(6, 9), (7, 10), (5, 10), (6, 11), (4, 8), (8, 8)]: res[p] = 'W'
        return clamp(res, 24, 24)
    elif step == 1:
        # Öne yuvarlanma, miğfer fırlıyor
        h_px = {}
        e2.helmet_dome(h_px, 17, 10, 4.5, 3.8)
        rect(h_px, 14, 11, 20, 14, 'E')
        b_px = {}
        rect(b_px, 7, 14, 14, 19, 'W'); rect(b_px, 7, 18, 14, 19, 'S')
        rect(b_px, 4, 16, 6, 19, 'S')
        return compose(24, 24, b_px, h_px)
    elif step == 2:
        # 4-5 net katı parçaya bölünme
        p1 = {(17, 16): 'W', (18, 16): 'W', (19, 16): 'L', (18, 17): 'S', (17, 17): 'E'}
        p2 = {(9, 17): 'W', (10, 17): 'W', (11, 17): 'L', (10, 18): 'S'}
        p3 = {(5, 14): 'L', (6, 14): 'S'}
        p4 = {(14, 11): 'W', (15, 11): 'L'}
        p5 = {(12, 20): 'S', (13, 20): 'S'}
        res = compose(24, 24, p1, p2, p3, p4, p5)
        put(res, [(8, 12), (20, 12), (14, 18)], 'W')
        return clamp(res, 24, 24)
    else:
        # Neredeyse boş: 3-4 küçük parça
        return {(6, 19): 'S', (11, 20): 'L', (17, 19): 'S', (19, 20): 'O'}

def runner_lunge_opt2(step):
    """Opt 2 (Glitch / Bozuk Konsol): yatay tarama kayması ve dijital yankı."""
    base = e2.runner(1)
    if step == 0:
        # Çömelme + yatay glitch dilimleri
        out = {}
        for (x, y), c in base.items():
            if c == 'O': continue
            dx = -2 if (y // 3) % 2 == 0 else 0
            out[(x + dx, min(23, y + 2))] = 'W' if (y == 10 and x > 10) else c
        res = clamp(outlined(out), 24, 24)
        for sx in (3, 4, 19, 20): res[(sx, 11)] = 'W'
        return res
    else:
        # Öne uzanma + arkada piksel yankısı (afterimage)
        out = {}
        for (x, y), c in base.items():
            if c == 'O': continue
            out[(min(22, x + 3 + (1 if y < 13 else 0)), y)] = c
        res = clamp(outlined(out), 24, 24)
        # Arkada yatay glitch şeritleri
        for gy, gx0, gx1 in [(8, 2, 7), (11, 1, 8), (14, 3, 9), (17, 2, 6)]:
            for gx in range(gx0, gx1):
                if (gx, gy) not in res:
                    res[(gx, gy)] = 'W' if (gx + gy) % 2 == 0 else 'S'
        return clamp(res, 24, 24)

def runner_death_opt2(step):
    """Opt 2 (Glitch / Bozuk Konsol): tarama çizgisi yırtılması -> piksel küplere dağılma."""
    base = e2.runner(0)
    if step == 0:
        out = {}
        for (x, y), c in base.items():
            if c == 'O': continue
            band = (y // 4) % 3
            dx = [-2, 3, -1][band]
            out[(x + dx, y)] = 'W' if band == 1 and c != 'E' else c
        return clamp(outlined(out), 24, 24)
    elif step == 1:
        out = {}
        for (x, y), c in base.items():
            if c == 'O': continue
            if (x // 2 + y // 2) % 2 == 0:
                dx = (x - 10) // 2 + (2 if y < 12 else -1)
                dy = (y - 12) // 3 + 2
                out[(x + dx, y + dy)] = 'W' if (x + y) % 3 == 0 else c
        return clamp(outlined(out), 24, 24)
    elif step == 2:
        # 2x2 piksel blokları savruluyor
        res = {}
        for bx, by, col in [(4, 13, 'W'), (9, 10, 'L'), (15, 12, 'W'), (19, 16, 'L'),
                            (7, 19, 'S'), (13, 18, 'W'), (18, 20, 'S')]:
            rect(res, bx, by, bx + 1, by + 1, col)
        return clamp(res, 24, 24)
    else:
        return {(5, 16): 'L', (12, 19): 'W', (18, 18): 'S', (14, 21): 'S'}

def runner_lunge_opt3(step):
    """Opt 3 (Sert Fiziksel): abartılı geriye yaslanma -> yatay torpido atılışı + toz bulutu."""
    px = {}
    if step == 0:
        # İyice geriye yaslanmış, ayak önde frenliyor, baş aşağıda
        rect(px, 5, 18, 7, 22, 'S'); rect(px, 12, 19, 15, 22, 'W')
        rect(px, 5, 13, 12, 19, 'W'); rect(px, 5, 18, 12, 19, 'S')
        e2.helmet_dome(px, 8, 8)
        rect(px, 3, 9, 13, 13, 'W'); rect(px, 6, 10, 12, 13, 'E')
        put(px, [(9, 11), (11, 11)], 'W')
        return compose(24, 24, px)
    else:
        # Tam yatay uçan torpido gövde + arkada toz bulutu
        rect(px, 7, 11, 16, 16, 'W'); rect(px, 7, 15, 16, 16, 'S')
        rect(px, 4, 13, 7, 15, 'S')  # geride uçan bacaklar
        e2.helmet_dome(px, 18, 10, 4.8, 4.0)
        rect(px, 15, 11, 22, 14, 'E')
        rect(px, 18, 12, 22, 13, 'W')
        dust = {}
        disc(dust, 3.5, 19.5, 2.2, 'L')
        disc(dust, 6.0, 20.5, 1.6, 'W')
        return compose(24, 24, dust, px)

def runner_death_opt3(step):
    """Opt 3 (Sert Fiziksel): ağır darbe, havada takla, yere çarpıp dağılma."""
    if step == 0:
        # Darbe anı gövde geriye yamulur, ayaklar yerden kesilir
        px = {}
        rect(px, 9, 17, 11, 21, 'S'); rect(px, 13, 16, 15, 20, 'W')
        rect(px, 7, 10, 14, 17, 'W')
        e2.helmet_dome(px, 9, 5)
        rect(px, 4, 6, 14, 10, 'W'); rect(px, 7, 7, 13, 10, 'E')
        return compose(24, 24, px)
    elif step == 1:
        # Havada yan yatmış yuvarlanma
        px = {}
        rect(px, 7, 12, 15, 17, 'W'); rect(px, 7, 16, 15, 17, 'S')
        e2.helmet_dome(px, 17, 12, 4.2, 3.6)
        rect(px, 14, 13, 20, 16, 'E')
        rect(px, 4, 11, 7, 14, 'S')
        return compose(24, 24, px)
    elif step == 2:
        # Yere serilmiş gövde + kenara yuvarlanan miğfer + toz
        p1 = {}; rect(p1, 5, 18, 13, 21, 'L'); rect(p1, 5, 20, 13, 21, 'S')
        p2 = {}; rect(p2, 16, 17, 20, 21, 'W'); rect(p2, 17, 19, 20, 21, 'E')
        res = compose(24, 24, p1, p2)
        put(res, [(4, 16), (14, 16), (21, 16)], 'L')
        return clamp(res, 24, 24)
    else:
        return {(7, 20): 'S', (8, 20): 'S', (17, 20): 'L', (18, 20): 'S'}

# --- Shooter warn(2) + death(4) ---
def shooter_warn_opt1(step):
    """Opt 1 (Keskin Arcade): gövde çöker, namlu ucunda keskin yıldız parlaması."""
    body = e2.shooter('idle1')
    gun = e2.shooter_gun()
    res = {**body, **gun}
    if step == 0:
        for p in [(21, 12), (22, 11), (22, 13), (23, 12)]: res[p] = 'W'
        for x in range(15, 22): res[(x, 12)] = 'W'
    else:
        # Parlak + yıldız parlaması
        for x in range(13, 23): res[(x, 12)] = 'W'
        for p in [(22, 9), (22, 10), (22, 11), (22, 13), (22, 14), (22, 15),
                  (20, 12), (21, 12), (23, 12), (21, 11), (23, 11), (21, 13), (23, 13)]:
            res[p] = 'W'
    return clamp(res, 24, 24)

def shooter_death_opt1(step):
    """Opt 1: silah düşer, gövde çöker ve parçalara ayrılır."""
    if step == 0:
        body = shift(e2.shooter('fire'), -1, 0)
        gun = {}
        rect(gun, 14, 15, 21, 17, 'W'); rect(gun, 14, 17, 21, 17, 'S')
        return clamp({**body, **compose(24, 24, gun)}, 24, 24)
    elif step == 1:
        # Gövde çatlayıp çöker, silah yerde
        b1 = {}; rect(b1, 5, 14, 11, 21, 'W'); rect(b1, 5, 19, 11, 21, 'S')
        b2 = {}; rect(b2, 13, 15, 18, 21, 'L'); rect(b2, 13, 19, 18, 21, 'S')
        g = {}; rect(g, 15, 20, 22, 22, 'W')
        res = compose(24, 24, b1, b2, g)
        put(res, [(12, 12), (10, 10), (14, 11)], 'W')
        return clamp(res, 24, 24)
    elif step == 2:
        p1 = {}; rect(p1, 6, 19, 10, 21, 'S')
        p2 = {}; rect(p2, 12, 20, 16, 21, 'L')
        p3 = {}; rect(p3, 18, 20, 22, 21, 'S')
        res = compose(24, 24, p1, p2, p3)
        put(res, [(9, 16), (15, 17)], 'W')
        return clamp(res, 24, 24)
    else:
        return {(7, 21): 'S', (13, 21): 'L', (20, 21): 'S'}

def shooter_warn_opt2(step):
    """Opt 2 (Glitch): namlu ucuna çekilen piksel şarjı + kilit köşeleri."""
    res = {**e2.shooter('idle0'), **e2.shooter_gun()}
    if step == 0:
        for p in [(19, 9), (23, 9), (19, 15), (23, 15)]: res[p] = 'W'
        res[(22, 12)] = 'W'
    else:
        for p in [(20, 10), (22, 10), (20, 14), (22, 14), (21, 11), (21, 13), (22, 12), (23, 12)]:
            res[p] = 'W'
        for x in range(9, 16): res[(x, 14)] = 'W'
    return clamp(res, 24, 24)

def shooter_death_opt2(step):
    """Opt 2 (Glitch): kısa devre + silah düşerken tarama çizgileriyle çözülme."""
    if step == 0:
        b = e2.shooter('fire')
        out = {}
        for (x, y), c in b.items():
            if c == 'O': continue
            out[(x + (-1 if (y // 3) % 2 == 0 else 1), y)] = c
        g = {}; rect(g, 14, 16, 21, 18, 'L')
        res = compose(24, 24, out, g)
        put(res, [(8, 8), (16, 7), (12, 6)], 'W')
        return clamp(res, 24, 24)
    elif step == 1:
        res = {}
        for y in range(13, 22, 2):
            for x in range(6, 19):
                if (x + y) % 3 != 0: res[(x, y)] = 'W' if y < 17 else 'L'
        rect(res, 16, 20, 22, 21, 'S')
        return clamp(outlined(res), 24, 24)
    elif step == 2:
        res = {}
        for bx, by, col in [(6, 19, 'S'), (10, 17, 'W'), (14, 19, 'L'), (19, 20, 'S'), (12, 14, 'L')]:
            rect(res, bx, by, bx + 1, by + 1, col)
        return clamp(res, 24, 24)
    else:
        return {(8, 20): 'S', (14, 18): 'W', (19, 21): 'S'}

def shooter_warn_opt3(step):
    """Opt 3 (Sert Fiziksel): bacaklar açılır, namlu ucunda büyüyen plazma küresi."""
    res = {**e2.shooter('idle1'), **e2.shooter_gun()}
    if step == 0:
        disc(res, 22.0, 12.0, 1.5, 'W')
        for x in range(17, 22): res[(x, 12)] = 'W'
    else:
        disc(res, 22.0, 12.0, 2.5, 'L')
        disc(res, 22.0, 12.0, 1.5, 'W')
        for x in range(13, 22): res[(x, 12)] = 'W'
    return clamp(res, 24, 24)

def shooter_death_opt3(step):
    """Opt 3 (Sert Fiziksel): sert geri savrulma, silah uçup yere çakılır, kubbe ezilir."""
    if step == 0:
        b = shift(e2.shooter('fire'), -2, 0)
        g = {}; poly(g, [(16, 13), (22, 17), (21, 19), (15, 15)], 'W')
        return clamp({**b, **compose(24, 24, g)}, 24, 24)
    elif step == 1:
        dome = {}; rect(dome, 5, 15, 18, 21, 'W'); rect(dome, 5, 19, 18, 21, 'S')
        rect(dome, 9, 16, 14, 18, 'E')
        g = {}; rect(g, 16, 20, 23, 22, 'L')
        return compose(24, 24, dome, g)
    elif step == 2:
        wreck = {}; rect(wreck, 5, 19, 16, 22, 'S'); rect(wreck, 7, 19, 14, 20, 'L')
        g = {}; rect(g, 18, 21, 22, 22, 'S')
        res = compose(24, 24, wreck, g)
        put(res, [(9, 16), (11, 15), (12, 17)], 'L')  # duman
        return clamp(res, 24, 24)
    else:
        return {(8, 21): 'S', (11, 21): 'S', (19, 21): 'S', (11, 17): 'L'}

def build_moves_mockup():
    # 7 karelik şerit: REF | SALDIRI 1-2 | OLUM 1-4  (her hücre 26px)
    W, H = 248, 228
    c = make_canvas(W, H, checker=True)
    draw_text(c, 6, 4, "SALDIRI VE OLUM KARELERI (3 FARKLI TARZ, 24X24)", (0xF2, 0xF2, 0xF2))

    headers = [("REF", 52), ("ATK1", 80), ("ATK2", 108), ("D1", 138), ("D2", 166), ("D3", 194), ("D4", 222)]
    for lbl, hx in headers:
        draw_text(c, hx + 2, 15, lbl, (0xC9, 0xCC, 0xD9))

    ref_r = e2.runner(0)
    ref_s = {**e2.shooter('idle0'), **e2.shooter_gun()}

    rows = [
        ("OPT1 RUN", (0xE4, 0x3B, 0x44), [ref_r, runner_lunge_opt1(0), runner_lunge_opt1(1),
                                          runner_death_opt1(0), runner_death_opt1(1), runner_death_opt1(2), runner_death_opt1(3)]),
        ("OPT1 SHT", (0x3B, 0x7D, 0xDD), [ref_s, shooter_warn_opt1(0), shooter_warn_opt1(1),
                                          shooter_death_opt1(0), shooter_death_opt1(1), shooter_death_opt1(2), shooter_death_opt1(3)]),
        ("OPT2 RUN", (0xE4, 0x3B, 0x44), [ref_r, runner_lunge_opt2(0), runner_lunge_opt2(1),
                                          runner_death_opt2(0), runner_death_opt2(1), runner_death_opt2(2), runner_death_opt2(3)]),
        ("OPT2 SHT", (0x3B, 0x7D, 0xDD), [ref_s, shooter_warn_opt2(0), shooter_warn_opt2(1),
                                          shooter_death_opt2(0), shooter_death_opt2(1), shooter_death_opt2(2), shooter_death_opt2(3)]),
        ("OPT3 RUN", (0xE4, 0x3B, 0x44), [ref_r, runner_lunge_opt3(0), runner_lunge_opt3(1),
                                          runner_death_opt3(0), runner_death_opt3(1), runner_death_opt3(2), runner_death_opt3(3)]),
        ("OPT3 SHT", (0x3B, 0x7D, 0xDD), [ref_s, shooter_warn_opt3(0), shooter_warn_opt3(1),
                                          shooter_death_opt3(0), shooter_death_opt3(1), shooter_death_opt3(2), shooter_death_opt3(3)]),
    ]
    opt_titles = [
        (24, "OPT 1: KESKIN ARCADE (HILAL + KATI PARCALAR)"),
        (92, "OPT 2: GLITCH / KONSOL (TARAMA YIRTILMASI)"),
        (160, "OPT 3: SERT FIZIKSEL (TORPIDO + AGIR ENKAZ)"),
    ]
    for ty, title in opt_titles:
        draw_text(c, 6, ty, title, (0xF4, 0xC4, 0x30))

    ys = [33, 61, 101, 129, 169, 197]
    xs = [50, 78, 106, 136, 164, 192, 220]
    for ri, (label, tint, frames) in enumerate(rows):
        oy = ys[ri]
        draw_text(c, 6, oy + 9, label, tint)
        for fi, fr in enumerate(frames):
            draw_box_rgb(c, xs[fi] - 1, oy - 1, xs[fi] + 24, oy + 24, (0x25, 0x2A, 0x40))
            blit(c, xs[fi], oy, fr, tint)

    # Ayırıcılar (sadece kare blokları arasında, başlıkların üstünden geçmez)
    for y0, y1 in ((32, 85), (100, 153), (168, 221)):
        draw_rect_rgb(c, 76, y0, 76, y1, (0x3A, 0x3F, 0x5C))
        draw_rect_rgb(c, 133, y0, 133, y1, (0x3A, 0x3F, 0x5C))

    path = os.path.join(OUT_DIR, "moves_opt1-3.png")
    save_scaled(path, c, scale=4)
    print("wrote", path)


# ============================================================================
# 3. BULLETS MOCKUP: bullets_opt1-2.png
#    13 silah: mermi + vuruş efekti, 2 seçenek, koyu zemin üstünde silah renkleriyle
# ============================================================================

COL_W = (0xF2, 0xF2, 0xF2)
COL_R = (0xE4, 0x3B, 0x44)
COL_B = (0x3B, 0x7D, 0xDD)
COL_Y = (0xF4, 0xC4, 0x30)
COL_G = (0x3F, 0xBF, 0x5F)

def bullet_single(opt, f):
    # 6x3, sağa bakar
    px = {}
    if opt == 1:  # Parlak neon çekirdek
        rect(px, 1, 1, 5, 1, 'W')
        put(px, [(0, 1), (2, 0), (3, 0), (4, 0), (2, 2), (3, 2), (4, 2)], 'L')
        if f == 1: put(px, [(0, 1), (5, 0), (5, 2)], 'S')
    else:  # Konturlu retro kapsül
        rect(px, 1, 0, 4, 2, 'L'); rect(px, 2, 1, 4, 1, 'W')
        put(px, [(5, 1)], 'W' if f == 0 else 'L')
        put(px, [(0, 1)], 'O'); put(px, [(1, 0), (1, 2)], 'S')
    return px

def hit_single(opt, f):
    # 12x12, play(3)
    px = {}
    if opt == 1:
        if f == 0:
            disc(px, 6, 6, 3.0, 'L'); disc(px, 6, 6, 1.8, 'W')
        elif f == 1:
            for d in range(1, 5):
                for ox, oy in ((d, 0), (-d, 0), (0, d), (0, -d)):
                    px[(6 + ox, 6 + oy)] = 'W' if d <= 2 else 'L'
            for ox, oy in ((3, 3), (-3, 3), (3, -3), (-3, -3)): px[(6 + ox, 6 + oy)] = 'L'
        else:
            for ox, oy in ((5, 0), (-5, 0), (0, 5), (0, -5), (4, 4), (-4, -4), (4, -4), (-4, 4)):
                px[(6 + ox, 6 + oy)] = 'S'
    else:
        if f == 0:
            rect(px, 4, 4, 7, 7, 'W'); px = clamp(outlined(px), 12, 12)
        elif f == 1:
            for ox, oy in ((3, 0), (-3, 0), (0, 3), (0, -3), (2, 2), (-2, -2), (2, -2), (-2, 2)):
                rect(px, 5 + ox, 5 + oy, 6 + ox, 6 + oy, 'L')
            rect(px, 5, 5, 6, 6, 'W')
            px = clamp(outlined(px), 12, 12)
        else:
            for p in [(2, 3), (9, 2), (10, 8), (3, 9)]: px[p] = 'L'
    return clamp(px, 12, 12)

def bullet_triple(opt, f):
    # 6x3 ok/kama biçimli
    px = {}
    if opt == 1:
        put(px, [(0, 0), (0, 2), (1, 0), (1, 2), (2, 0), (2, 2), (3, 0), (3, 2)], 'L')
        rect(px, 1, 1, 5, 1, 'W')
        if f == 1: put(px, [(4, 0), (4, 2)], 'S')
    else:
        rect(px, 1, 0, 3, 2, 'L'); rect(px, 2, 1, 5, 1, 'W')
        put(px, [(0, 0), (0, 2)], 'O'); put(px, [(4, 0), (4, 2)], 'S')
    return px

def bullet_auto(opt, f):
    # 6x3 ince hızlı tracer
    px = {}
    if opt == 1:
        rect(px, 0, 1, 5, 1, 'W')
        put(px, [(0, 1), (1, 1)], 'L' if f == 0 else 'S')
        put(px, [(4, 0), (4, 2)], 'L')
    else:
        rect(px, 0, 1, 5, 1, 'L'); rect(px, 3, 1, 5, 1, 'W')
        put(px, [(2, 0), (3, 0), (2, 2), (3, 2)], 'O')
    return px

def hit_auto(opt, f):
    # 8x8, play(2)
    px = {}
    if f == 0:
        rect(px, 3, 3, 4, 4, 'W')
        for p in [(2, 3), (5, 3), (3, 2), (3, 5)]: px[p] = 'L'
        if opt == 2: px = clamp(outlined(px), 8, 8)
    else:
        for p in [(1, 2), (6, 1), (6, 6), (2, 6)]: px[p] = 'L' if opt == 1 else 'S'
    return px

def bullet_sniper(opt, f):
    # 12x2 uzun delici iğne
    px = {}
    if opt == 1:
        rect(px, 0, 0, 11, 1, 'L')
        rect(px, 3, 0, 11, 0, 'W'); rect(px, 6, 1, 10, 1, 'W')
        if f == 1: put(px, [(0, 0), (1, 1)], 'S')
    else:
        rect(px, 0, 0, 11, 1, 'S')
        rect(px, 2, 0, 10, 0, 'W'); rect(px, 7, 1, 11, 1, 'L')
        put(px, [(0, 0), (0, 1)], 'O')
    return px

def hit_sniper(opt, f):
    # 16x16, play(4): delip geçen çizgi
    px = {}
    if f == 0:
        rect(px, 1, 7, 14, 8, 'W')
        rect(px, 6, 4, 9, 11, 'L')
        rect(px, 7, 6, 8, 9, 'W')
    elif f == 1:
        rect(px, 0, 7, 15, 8, 'L')
        rect(px, 2, 7, 13, 7, 'W')
        for d in (3, 5):
            put(px, [(8, 7 - d), (8, 8 + d)], 'W' if d == 3 else 'L')
    elif f == 2:
        for x in range(1, 15, 2): px[(x, 7)] = 'L'
        put(px, [(8, 2), (8, 13), (5, 5), (11, 10)], 'S')
    else:
        put(px, [(2, 7), (13, 7), (8, 1), (8, 14)], 'S')
    if opt == 2 and f < 2:
        px = clamp(outlined(px), 16, 16)
    return clamp(px, 16, 16)

def bullet_shotgun(opt, f):
    # 5x5 iri saçma
    px = {}
    if opt == 1:
        disc(px, 2.5, 2.5, 2.2, 'L')
        rect(px, 1, 1, 3, 3, 'W')
        if f == 1: put(px, [(0, 2), (4, 2)], 'W')
    else:
        rect(px, 1, 1, 3, 3, 'L'); put(px, [(1, 1), (2, 1), (1, 2)], 'W')
        px = clamp(outlined(px), 5, 5)
    return px

def bullet_ice(opt, f):
    # 6x3 buz kristali
    px = {}
    put(px, [(0, 1), (1, 0), (1, 2), (2, 0), (2, 2), (3, 0), (3, 2), (4, 1), (5, 1)], 'L')
    rect(px, 1, 1, 4, 1, 'W')
    if f == 1: put(px, [(2, 0), (3, 2)], 'W')
    if opt == 2:
        put(px, [(0, 0), (0, 2), (4, 0), (4, 2)], 'O')
    return px

def hit_ice(opt, f):
    # 16x16, play(4): kırılan buz kristalleri
    px = {}
    if f == 0:
        poly(px, [(8, 2), (13, 8), (8, 13), (3, 8)], 'L')
        poly(px, [(8, 4), (11, 8), (8, 11), (5, 8)], 'W')
    elif f == 1:
        # 4 kırık buz parçası dışa saçılır
        for ox, oy in [(-3, -3), (3, -3), (-3, 3), (3, 3)]:
            rect(px, 7 + ox, 7 + oy, 8 + ox, 8 + oy, 'W')
            px[(8 + ox + (1 if ox > 0 else -1), 8 + oy)] = 'L'
    elif f == 2:
        for ox, oy in [(-5, -4), (5, -5), (-5, 5), (5, 4), (0, -6), (0, 6)]:
            px[(7 + ox, 7 + oy)] = 'W'; px[(8 + ox, 7 + oy)] = 'L'
    else:
        for p in [(2, 3), (13, 2), (3, 13), (13, 12)]: px[p] = 'S'
    if opt == 2 and f < 2:
        px = clamp(outlined(px), 16, 16)
    return clamp(px, 16, 16)

def bullet_flame(opt, f):
    # 8x8, fly(4): büyüyüp sönen alev
    px = {}
    r = [2.2, 3.2, 3.6, 2.4][f]
    disc(px, 4.0, 4.0, r, 'L' if f < 3 else 'S')
    if f < 3:
        disc(px, 4.5, 4.0, max(1.0, r - 1.3), 'W')
    put(px, [(1, 3 + (f % 2)), (0, 4)], 'S')
    if opt == 2 and f < 3:
        px = clamp(outlined(px), 8, 8)
    return clamp(px, 8, 8)

def bullet_lightning(opt, f):
    # 12x4, fly(3): titreşen ark parçası
    px = {}
    ys = [
        [2, 2, 1, 1, 2, 2, 3, 2, 1, 1, 2, 2],
        [1, 2, 2, 3, 2, 1, 1, 2, 2, 3, 2, 1],
        [2, 1, 1, 2, 3, 2, 2, 1, 2, 2, 1, 2],
    ][f]
    for x, y in enumerate(ys):
        px[(x, y)] = 'W'
        if y > 0: px[(x, y - 1)] = 'L' if opt == 1 else 'S'
    return px

def hit_lightning(opt, f):
    # 16x16, play(3): elektrik çakması
    px = {}
    if f == 0:
        disc(px, 8, 8, 2.5, 'W')
        for pts in [[(8, 8), (5, 4), (3, 2)], [(8, 8), (11, 5), (14, 3)],
                    [(8, 8), (5, 11), (2, 13)], [(8, 8), (12, 11), (14, 14)]]:
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                for t in range(5):
                    x = x0 + (x1 - x0) * t // 4
                    y = y0 + (y1 - y0) * t // 4
                    px[(x, y)] = 'W' if t < 3 else 'L'
    elif f == 1:
        for p in [(4, 3), (5, 4), (11, 3), (12, 4), (3, 12), (4, 11), (12, 12), (11, 11), (8, 2), (8, 13)]:
            px[p] = 'W' if (p[0] + p[1]) % 2 == 0 else 'L'
    else:
        for p in [(2, 2), (13, 3), (3, 13), (14, 13)]: px[p] = 'S'
    return clamp(px, 16, 16)

def bullet_boomerang(opt, f):
    # 8x8, spin(4)
    px = {}
    shapes = [
        [(1, 1), (2, 1), (3, 1), (4, 2), (5, 3), (5, 4), (4, 5), (3, 6), (2, 6)],
        [(6, 1), (6, 2), (6, 3), (5, 4), (4, 5), (3, 5), (2, 4), (1, 3), (1, 2)],
        [(6, 6), (5, 6), (4, 6), (3, 5), (2, 4), (2, 3), (3, 2), (4, 1), (5, 1)],
        [(1, 6), (1, 5), (1, 4), (2, 3), (3, 2), (4, 2), (5, 3), (6, 4), (6, 5)],
    ][f]
    for i, p in enumerate(shapes):
        px[p] = 'W' if i in (3, 4, 5) else 'L'
    if opt == 2:
        px = clamp(outlined(px), 8, 8)
    return px

def bullet_bomb(opt, f):
    # 6x6 yuvarlak bomba
    px = {}
    if opt == 1:
        disc(px, 3.0, 3.0, 2.5, 'L')
        rect(px, 2, 2, 3, 3, 'W')
        if f == 1: put(px, [(5, 1), (4, 0)], 'W')
    else:
        rect(px, 1, 1, 4, 4, 'L')
        put(px, [(2, 2), (3, 2)], 'W'); put(px, [(1, 4), (4, 4)], 'S')
        px = clamp(outlined(px), 6, 6)
        if f == 1: px[(5, 0)] = 'W'
    return clamp(px, 6, 6)

def bullet_rocket(opt, f):
    # 8x4 roket + egzoz alevi
    px = {}
    rect(px, 2, 1, 6, 2, 'W' if opt == 1 else 'L')
    put(px, [(7, 1), (7, 2)], 'W')
    put(px, [(2, 0), (3, 0), (2, 3), (3, 3)], 'S')
    # Egzoz alevi
    if f == 0:
        put(px, [(0, 1), (1, 1), (1, 2)], 'W')
    else:
        put(px, [(0, 2), (1, 1), (1, 2), (0, 1)], 'L')
    if opt == 2:
        put(px, [(4, 1), (5, 1)], 'W'); put(px, [(4, 0), (5, 0), (4, 3), (5, 3)], 'O')
    return clamp(px, 8, 4)

def bullet_mines(opt, f):
    # 8x8, idle(2): yanıp sönen ışık
    px = {}
    rect(px, 1, 2, 6, 5, 'L'); rect(px, 2, 1, 5, 6, 'L')
    rect(px, 2, 2, 5, 5, 'S')
    rect(px, 3, 3, 4, 4, 'W' if f == 1 else 'E')
    if opt == 2:
        px = clamp(outlined(px), 8, 8)
    return px

def beam_laser(opt, f):
    # 16x6 yatay döşenebilir
    px = {}
    rect(px, 0, 1, 15, 4, 'L')
    rect(px, 0, 2, 15, 3, 'W')
    # Akan enerji düğümleri (döşenebilir)
    off = f * 5
    for x in range(16):
        if (x + off) % 8 < 2:
            px[(x, 0)] = 'L' if opt == 1 else 'S'
            px[(x, 5)] = 'L' if opt == 1 else 'S'
        if opt == 2 and (x + off) % 4 == 0:
            px[(x, 1)] = 'S'; px[(x, 4)] = 'S'
    return px

def hit_explosion(opt, f):
    # 32x32, play(5) patlama
    px = {}
    cx, cy = 16.0, 16.0
    if opt == 1:  # Neon şok dalgası + parlak çekirdek
        if f == 0:
            disc(px, cx, cy, 7.0, 'L'); disc(px, cx, cy, 4.5, 'W')
        elif f == 1:
            disc(px, cx, cy, 12.0, 'L'); disc(px, cx, cy, 8.0, 'W')
        elif f == 2:
            # Halka açılır
            for y in range(32):
                for x in range(32):
                    d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                    if 10.5 <= d <= 14.5: px[(x, y)] = 'W' if d > 12.5 else 'L'
                    elif 5.0 <= d <= 7.0 and (x + y) % 2 == 0: px[(x, y)] = 'L'
        elif f == 3:
            for y in range(32):
                for x in range(32):
                    d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                    if 13.0 <= d <= 15.2 and ((x // 2 + y // 2) % 2 == 0):
                        px[(x, y)] = 'L'
        else:
            for ang in range(0, 360, 45):
                r = 14.0
                px[(int(cx + math.cos(math.radians(ang)) * r), int(cy + math.sin(math.radians(ang)) * r))] = 'S'
    else:  # Retro konturlu bulut patlaması
        if f == 0:
            disc(px, cx, cy, 6.5, 'W')
            px = clamp(outlined(px), 32, 32)
        elif f == 1:
            for ox, oy, r in [(0, 0, 8), (-6, -4, 5), (6, -3, 5), (-5, 5, 5), (5, 5, 5)]:
                disc(px, cx + ox, cy + oy, r, 'L')
            disc(px, cx, cy, 6.0, 'W')
            px = clamp(outlined(px), 32, 32)
        elif f == 2:
            for ox, oy, r in [(-8, -5, 5), (8, -4, 5), (-7, 6, 5), (7, 6, 5), (0, -8, 4), (0, 8, 4)]:
                disc(px, cx + ox, cy + oy, r, 'S')
                disc(px, cx + ox, cy + oy, r - 2, 'L')
            px = clamp(outlined(px), 32, 32)
        elif f == 3:
            for ox, oy, r in [(-10, -6, 3), (10, -5, 3), (-9, 8, 3), (9, 7, 3)]:
                disc(px, cx + ox, cy + oy, r, 'S')
            px = clamp(outlined(px), 32, 32)
        else:
            for p in [(5, 9), (26, 10), (7, 23), (24, 22)]: px[p] = 'S'
    return clamp(px, 32, 32)

def hit_flame(opt, f):
    # 12x12, play(3): kıvılcım saçılması
    px = {}
    if f == 0:
        disc(px, 6, 6, 2.5, 'W')
        for p in [(3, 4), (9, 3), (8, 9), (3, 9)]: px[p] = 'L'
    elif f == 1:
        for p in [(2, 3), (3, 3), (9, 2), (10, 3), (9, 9), (2, 8), (6, 1), (6, 10)]:
            px[p] = 'W' if (p[0] + p[1]) % 2 == 0 else 'L'
    else:
        for p in [(1, 2), (10, 2), (10, 10), (2, 10), (6, 11)]: px[p] = 'S'
    if opt == 2 and f == 0:
        px = clamp(outlined(px), 12, 12)
    return clamp(px, 12, 12)

def hit_laser(opt, f):
    # 12x12, play(3): yanık noktası (sıcak halka + köz)
    px = {}
    if f == 0:
        disc(px, 6, 6, 3.2, 'L'); disc(px, 6, 6, 1.8, 'W')
    elif f == 1:
        for y in range(12):
            for x in range(12):
                d = math.hypot(x + 0.5 - 6, y + 0.5 - 6)
                if 2.2 <= d <= 3.6: px[(x, y)] = 'W' if opt == 1 else 'L'
        px[(6, 6)] = 'W'
    else:
        for p in [(5, 5), (6, 5), (5, 6), (6, 6), (4, 6), (7, 5)]: px[p] = 'S'
    if opt == 2 and f == 0:
        px = clamp(outlined(px), 12, 12)
    return clamp(px, 12, 12)

def build_bullets_mockup():
    # 13 silah satır satır, sol yarı OPT 1 (NEON), sağ yarı OPT 2 (KONTURLU RETRO)
    weapons = [
        ("TEK ATIS",  COL_W, 6, 3, bullet_single,   12, hit_single,    [0, 1, 2]),
        ("UCLU ATIS", COL_R, 6, 3, bullet_triple,   12, hit_single,    [0, 1, 2]),
        ("TARAMALI",  COL_Y, 6, 3, bullet_auto,      8, hit_auto,      [0, 1]),
        ("SNIPER",    COL_B,12, 2, bullet_sniper,   16, hit_sniper,    [0, 1, 2, 3]),
        ("POMPALI",   COL_R, 5, 5, bullet_shotgun,  12, hit_single,    [0, 1, 2]),
        ("BUZ",       COL_B, 6, 3, bullet_ice,      16, hit_ice,       [0, 1, 2, 3]),
        ("ALEV",      COL_R, 8, 8, bullet_flame,    12, hit_flame,     [0, 1, 2]),
        ("SIMSEK",    COL_Y,12, 4, bullet_lightning,16, hit_lightning, [0, 1, 2]),
        ("BUMERANG",  COL_Y, 8, 8, bullet_boomerang,12, hit_single,    [0, 1, 2]),
        ("LAZER",     COL_B,16, 6, beam_laser,      12, hit_laser,     [0, 1, 2]),
        ("BOMBA",     COL_G, 6, 6, bullet_bomb,     32, hit_explosion, [0, 1, 2, 3]),
        ("ROKET",     COL_G, 8, 4, bullet_rocket,   32, hit_explosion, [0, 1, 2, 3]),
        ("MAYIN",     COL_G, 8, 8, bullet_mines,    32, hit_explosion, [0, 1, 2, 3]),
    ]

    W = 416
    H = 24 + 10 * 20 + 3 * 36 + 8
    c = make_canvas(W, H, checker=False)
    draw_text(c, 6, 4, "13 SILAH MERMI VE VURUS EFEKTI (KOYU ZEMIN + SILAH RENKLERI)", (0xF2, 0xF2, 0xF2))
    draw_text(c, 52, 14, "OPT 1: PARLAK NEON CEKIRDEK", (0xF4, 0xC4, 0x30))
    draw_text(c, 236, 14, "OPT 2: KONTURLU RETRO", (0xC9, 0xCC, 0xD9))
    draw_rect_rgb(c, 230, 12, 230, H - 4, (0x2A, 0x2E, 0x45))

    y = 24
    for name, col, bw, bh, bfn, hs, hfn, hframes in weapons:
        rh = 36 if hs == 32 else 20
        draw_rect_rgb(c, 4, y, W - 5, y + rh - 2, (0x16, 0x19, 0x28))
        draw_text(c, 6, y + rh // 2 - 2, name, col)

        for opt, base_x in ((1, 52), (2, 236)):
            hot = (opt == 1)
            bx = base_x
            for bf in (0, 1):
                sp = bfn(opt, bf)
                blit(c, bx, y + (rh - bh) // 2, sp, col, hot_white=hot)
                bx += max(bw + 4, 14)
            hx = base_x + 44
            step_x = 32 if hs == 32 else (hs + 4)
            for hf in hframes:
                hsp = hfn(opt, hf)
                blit(c, hx, y + (rh - hs) // 2, hsp, col, hot_white=hot)
                hx += step_x

        y += rh

    path = os.path.join(OUT_DIR, "bullets_opt1-2.png")
    save_scaled(path, c, scale=3)
    print("wrote", path)


if __name__ == "__main__":
    build_guardian_mockup()
    build_moves_mockup()
    build_bullets_mockup()
