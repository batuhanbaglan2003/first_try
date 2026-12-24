# 6. paketin taslakları: silah ve gelişim menüsü (ikişer yön), TV'de tur sonucu, zincirli arcade makinesi.
# python Tools/aseprite/task_5d/esya/menuler.py <geçici klasör> <oda png klasörü> → docs/mockups/5d/menu/
import math, os, random, sys
sys.path.insert(0, 'Tools/aseprite')
from sahne_ortak import sheet
from donus import load
from maskot import save
from task_p_panel_mockup import FONT_5X7 as F
SRC, D = sys.argv[2], 'docs/mockups/5d/menu/'; os.makedirs(D, exist_ok=True)
X = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(h, str) else h
mix = lambda a, b, t: tuple(int(p + (q - p) * t) for p, q in zip(X(a), X(b)))
O, CREAM, HUE = '16121C', 'FFF1D0', dict(r='E8505A', b='4E8CF0', y='F0BC38', g='48C478')
G = {**F, 'J': ['00111', '00010', '00010', '00010', '10010', '10010', '01100'], 'X': ['10001', '01010', '00100', '00100', '00100', '01010', '10001'], '%': ['11001', '11010', '00010', '00100', '01000', '01011', '10011'], '.': ['00000'] * 6 + ['00100'], ',': ['00000'] * 5 + ['00100', '01000'], '>': ['00000', '00100', '00010', '11111', '00010', '00100', '00000'], '!': ['00100'] * 5 + ['00000', '00100'], '?': ['01110', '10001', '00001', '00110', '00100', '00000', '00100']}
MARK = {'Ç': ('C', [(2, 7), (1, 8)]), 'Ş': ('S', [(2, 7), (1, 8)]), 'Ü': ('U', [(1, -2), (3, -2)]), 'Ö': ('O', [(1, -2), (3, -2)]), 'İ': ('I', [(2, -2)]), 'Ğ': ('G', [(1, -2), (2, -2), (3, -2)])}
class C:
    def __init__(s, w, h, bg): s.w, s.h, s.a = w, h, [[X(bg)] * w for _ in range(h)]
    def p(s, x, y, k):
        if 0 <= y < s.h and 0 <= x < s.w: s.a[int(y)][int(x)] = X(k)
    def r(s, x, y, w, h, k): [s.p(x + i, y + j, k) for j in range(int(h)) for i in range(int(w))]
    def fr(s, x, y, w, h, k): s.r(x, y, w, 1, k); s.r(x, y + h - 1, w, 1, k); s.r(x, y, 1, h, k); s.r(x + w - 1, y, 1, h, k)
    def box(s, x, y, w, h, k): s.r(x + 1, y, w - 2, h, O); s.r(x, y + 1, w, h - 2, O); s.r(x + 1, y + 1, w - 2, h - 2, k); s.r(x + 1, y + 1, w - 2, 1, mix(k, 'FFFFFF', .25)); s.r(x + 1, y + h - 2, w - 2, 1, mix(k, '000000', .3))
    def sh(s, x, y, w, h, t, k='000000'): [s.p(x + i, y + j, mix(s.a[int(y + j)][int(x + i)], k, t)) for j in range(h) for i in range(w) if 0 <= y + j < s.h and 0 <= x + i < s.w]
    def t(s, m, x, y, k=CREAM, al=0, z=1): # al: 0 sol, 1 orta, 2 sağ
        W = len(m) * 6 * z - z; x = int(x - (0, W / 2, W)[al])
        for ch in m:
            b, ex = MARK.get(ch, (ch, [])); q = [(i, j) for j, r in enumerate(G[b]) for i, v in enumerate(r) if v == '1'] + ex
            [s.r(x + i * z, y + j * z, z, z, k) for i, j in q]; x += 6 * z
    def d(s, d_, x, y, z=1, f=lambda v: v): [s.r(x + i * z, y + j * z, z, z, f(v)) for (i, j), v in d_.items()]
    def grain(s, x, y, w, h, k, seed=0): # tahta
        rnd = random.Random(seed); s.r(x, y, w, h, k)
        for _ in range(w * h // 90): a, b = rnd.randrange(w), rnd.randrange(h); s.r(x + a, y + b, min(rnd.randrange(5, 22), w - a), 1, mix(k, rnd.choice(('000000', '000000', 'FFFFFF')), .1))
def tone(h): # oyundaki gibi: gri × renk
    h = X(h); return lambda v: (22, 18, 28) if sum(v) < 150 else tuple(int(min(255, a * b / 255 * .8 + a * a / 255 * .25)) for a, b in zip(v, h))
def trim(d): a, b = min(x for x, _ in d), min(y for _, y in d); return {(x - a, y - b): v for (x, y), v in d.items()}
dim = lambda d: (max(x for x, _ in d) + 1, max(y for _, y in d) + 1)
GUN = [trim(f) for f in sheet('Weapons', 16)[:13]]; UP = [trim(f) for f in sheet('UpgradeIcons', 16)]; ORB = [trim(f) for f in sheet('OrbIcons', 9)]
KS = 'rbyg'; orb = lambda c, i, x, y, on=1: c.d(ORB[i], x, y, 1, tone(HUE[KS[i]]) if on else lambda v: mix(tone(HUE[KS[i]])(v), '404048', .6))
def gun(c, i, k, cx, cy, z, f=None): w, h = dim(GUN[i]); c.d(GUN[i], cx - w * z // 2, cy - h * z // 2, z, f or tone(HUE[k]))
def price(c, i, n, x, y, ok=1, ink=None): orb(c, i, x, y - 1, ok); c.t(str(n), x + 11, y, ink or (CREAM if ok else '8A8690'))
def pips(c, x, y, n, m, k, bg='3A3440'): [(c.r(x + i * 9, y, 7, 5, O), c.r(x + i * 9 + 1, y + 1, 5, 3, k if i < n else bg)) for i in range(m)]
WAL = (0, 87, 54, 53)
def wallet(c, x, y, k=CREAM, gap=38): [price(c, i, n, x + i * gap, y, 1, k) for i, n in enumerate(WAL)]
OWN = {1: 1, 2: 1, 3: 0}; EQ = {1}; COST = (60, 150, 500, 1500); SEL = 1
def state(r, col): i = 1 + r * 4 + col; return i, (i in (1, 2, 3, 5, 6)), (i in (1, 2, 3)) # örnek kayıt: numara, açık, turada
def paper(c, x, y, w, h, k='EFE3C6'):
    c.sh(x + 2, y + 3, w, h, .45); c.r(x, y, w, h, k); rnd = random.Random(w); [c.p(x + rnd.randrange(w), y + rnd.randrange(h), mix(k, '806040', .18)) for _ in range(w * h // 60)]; c.r(x, y, w, 1, 'FFF8E4'); c.r(x, y + h - 1, w, 1, 'BFAE88'); c.r(x + w - 1, y, 1, h, 'D2C39E')
INK, SOFT = '2C2430', '7A6A60'
def detail(c, x, y, w): # seçili silahın kartı (Üçlü Atış)
    gun(c, 1, 'r', x + w // 2, y + 25, 4); c.t('ÜÇLÜ ATIŞ', x + w // 2, y + 53, 'A8303A', 1, 1); c.t('DAR YELPAZE,', x + w // 2, y + 70, SOFT, 1); c.t('YAKINDA SERT', x + w // 2, y + 82, SOFT, 1); c.r(x + 8, y + 96, w - 16, 1, 'BFAE88')
    for n, (a, l, m, q) in enumerate((('HASAR', 1, 3, 200), ('HIZ', 0, 3, 50), ('VERİM', 0, 2, 150))): yy = y + 106 + n * 22; c.t(a, x + 8, yy, INK); pips(c, x + 46, yy + 1, l, m, HUE['r'], 'CDBE9A'); price(c, 0, q, x + w - 40, yy, 1, INK)
    c.box(x + 10, y + 175, w - 20, 17, 'A8303A'); c.t('TURADA', x + w // 2, y + 180, CREAM, 1)
# ---- A: sandığın içi
def silah_a():
    c = C(480, 270, '1C1A26'); c.grain(0, 0, 480, 270, '3A2C30', 1); [c.r(0, y, 480, 1, '2A2026') for y in range(34, 270, 45)]; c.sh(0, 0, 480, 270, .25)
    c.sh(12, 12, 310, 256, .5); c.r(6, 6, 312, 256, O); c.grain(7, 7, 310, 254, '3E6A98', 2); c.r(7, 7, 310, 1, '7CA8D0'); c.r(7, 259, 310, 2, '28486C'); c.r(17, 17, 290, 234, O); c.r(18, 18, 288, 232, '5A3C2A')
    for x, y in ((6, 6), (303, 6), (6, 247), (303, 247)): c.box(x, y, 15, 15, 'C89A48'); [c.p(x + a, y + b, '6E4C1C') for a in (3, 11) for b in (3, 11)]
    c.box(150, 252, 24, 13, 'C89A48'); c.r(160, 256, 4, 5, O)
    for col, k in enumerate(KS):
        for r in range(4):
            x, y = 22 + col * 71, 22 + r * 57; f = mix(HUE[k], '18141E', .74); c.r(x, y, 67, 53, mix(f, '000000', .45)); c.r(x + 2, y + 3, 65, 50, f); rnd = random.Random(col * 9 + r); [c.p(x + 2 + rnd.randrange(65), y + 3 + rnd.randrange(50), mix(f, 'FFFFFF', .06)) for _ in range(260)]
            cx, cy = x + 34, y + 23; i, own, eq = state(r, col)
            if r == 3: c.d(GUN[(12, 2, 9, 7)[col]], cx - 24, cy - 9, 3, lambda v: mix(f, '000000', .3)); continue
            if own: c.d(GUN[i], cx - dim(GUN[i])[0] * 3 // 2 + 1, cy - 8, 3, lambda v: mix(f, '000000', .5)); gun(c, i, k, cx, cy, 3)
            else: gun(c, i, k, cx, cy, 3, lambda v: mix(f, '000000', .5 if sum(v) > 150 else .7)); n = COST[r + 1] if r else 200; ok = WAL[col] >= n; w = 11 + len(str(n)) * 6; price(c, col, n, cx - w // 2, y + 41, ok)
            if eq: c.box(cx - 15, y + 40, 30, 10, 'D8AC58'); c.r(cx - 12, y + 44, 24, 2, mix(HUE[k], '000000', .1))
            if i == SEL: [c.r(x + a, y + b, w, h, CREAM) for a, b, w, h in ((0, 0, 12, 2), (0, 0, 2, 12), (55, 0, 12, 2), (65, 0, 2, 12), (0, 51, 12, 2), (0, 41, 2, 12), (55, 51, 12, 2), (65, 41, 2, 12))]
    paper(c, 330, 14, 140, 208); c.r(392, 9, 16, 12, 'D8D0B8'); c.sh(392, 9, 16, 12, .1); detail(c, 330, 18, 140)
    c.box(330, 236, 140, 20, '241E2A'); wallet(c, 338, 243, CREAM, 33); return c
# ---- B: televizyon kanalı, silahı canlı gösterir
def screen(w=480, h=270):
    c = C(w, h, '141A30')
    for y in range(h):
        for x in range(w): d = math.hypot((x - w / 2) / w * 2, (y - h / 2) / h * 2); c.a[y][x] = mix('2A3458', '10142A', min(1, d * .8))
    return c
def scan(c): [c.sh(0, y, c.w, 1, .16) for y in range(0, c.h, 3)]
def silah_b():
    c = screen()
    for n, k in enumerate(KS): on = n == 0; x = 14 + n * 74; c.r(x, 10, 70, 18, mix(HUE[k], '141A30', .35 if on else .78)); c.r(x, 27, 70, 2, HUE[k] if on else mix(HUE[k], '141A30', .5)); c.t(('KIRMIZI', 'MAVİ', 'SARI', 'YEŞİL')[n], x + 35, 16, CREAM if on else mix(HUE[k], '141A30', .15), 1)
    c.r(14, 36, 292, 128, '0C1020'); c.fr(14, 36, 292, 128, '3C4870')
    for y in range(37, 163):
        for x in range(15, 305): c.p(x, y, '1E2236' if (x // 16 + y // 16) % 2 else '1A1E30')
    pl = trim(sheet('Player', 16)[0]) if True else {}; c.d(pl, 44, 82, 2); gun(c, 1, 'r', 84, 102, 2)
    bl = trim(sheet('BulletTriple', 16)[0]); [c.d(bl, 104 + q * 40, 98 + a * (q * 9 + 5), 2, tone(HUE['r'])) for q in range(3) for a in (-1, 0, 1)]
    en = trim(sheet('Runner', 16)[0]); [c.d(en, x, y, 2, tone(HUE['r'])) for x, y in ((222, 42), (256, 102))]; [c.r(236 + a, 110 + b, 3, 3, 'FFF0C0') for a, b in ((14, -6), (20, 0), (12, 4))]
    for r in range(4):
        x, y = 14 + r * 74, 172; i, own, eq = state(r, 0); c.r(x, y, 70, 64, '10162C' if r else '34263E'); c.fr(x, y, 70, 64, CREAM if r == 0 else mix(HUE['r'], '141A30', .35 if own else .7))
        if r == 3: c.t('?', x + 35, y + 26, '4A5478', 1, 1); continue
        gun(c, i, 'r', x + 35, y + 24, 3, None if own else lambda v: '0A0E1C' if sum(v) < 150 else '39415F')
        if eq: c.r(x + 1, y + 58, 68, 5, HUE['r'])
        elif own: pass
        else: price(c, 0, 1500, x + 18, y + 47, 0)
        if own and not eq: c.r(x + 27, y + 50, 16, 2, '6A7498')
    c.r(316, 10, 150, 226, '10162C'); c.fr(316, 10, 150, 226, HUE['r']); gun(c, 1, 'r', 391, 38, 4); c.t('ÜÇLÜ ATIŞ', 391, 66, 'FF8A90', 1); c.t('DAR YELPAZE,', 391, 82, 'A8B0D0', 1); c.t('YAKINDA SERT', 391, 94, 'A8B0D0', 1); c.r(326, 110, 130, 1, '3C4870')
    for n, (a, l, m, q) in enumerate((('HASAR', 1, 3, 200), ('HIZ', 0, 3, 50), ('VERİM', 0, 2, 150))): yy = 122 + n * 24; c.t(a, 326, yy); pips(c, 366, yy + 1, l, m, HUE['r'], '2A3458'); price(c, 0, q, 424, yy)
    c.r(326, 208, 130, 18, HUE['r']); c.t('TURADA', 391, 214, CREAM, 1); wallet(c, 156, 250, CREAM, 46); scan(c); return c
# ---- gelişim A: kitaplığın rafı
INFO = (('CAN', 'r', '110', 1, 5, 200), ('HIZ', 'g', '+%10', 1, 3, 300), ('ÇEKİM', 'y', '+0.5', 1, 3, 200), ('ATILMA', 'b', '0', 0, 2, 150), ('KALKAN', None, '1', 1, 3, 400))
def poly(c, pts, k, ln=True):
    for y in range(min(p[1] for p in pts), max(p[1] for p in pts) + 1):
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y) != (y1 <= y): xs.append(x0 + (y - y0) / (y1 - y0) * (x1 - x0))
        xs.sort(); [c.r(round(a), y, round(b) - round(a) + 1, 1, k) for a, b in zip(xs[::2], xs[1::2])]
def esya(c, n, cx, b): # rafa konan eşyalar; b: rafın üstü
    c.sh(cx - 27, b - 3, 54, 4, .4)
    if n == 0: # ilk yardım kutusu
        c.r(cx - 9, b - 46, 18, 7, O); c.r(cx - 7, b - 44, 14, 5, '6E4A48'); c.box(cx - 28, b - 41, 56, 41, 'B8434A'); c.r(cx - 27, b - 27, 54, 2, '7E262E'); c.r(cx - 25, b - 38, 50, 2, 'DC7A78'); c.r(cx - 27, b - 8, 54, 7, '96303A'); [c.box(cx + a, b - 30, 7, 8, 'D8C48C') for a in (-20, 13)]; c.r(cx - 10, b - 35, 20, 20, 'EDE4D4'); c.r(cx - 3, b - 33, 6, 16, 'B02A34'); c.r(cx - 8, b - 28, 16, 6, 'B02A34')
    if n == 1: # spor ayakkabı
        poly(c, [(cx - 29, b - 32), (cx - 9, b - 35), (cx - 1, b - 23), (cx + 18, b - 17), (cx + 29, b - 9), (cx + 29, b), (cx - 29, b)], O); poly(c, [(cx - 27, b - 30), (cx - 10, b - 33), (cx - 3, b - 21), (cx + 17, b - 15), (cx + 26, b - 8), (cx - 27, b - 8)], '3E9462'); poly(c, [(cx - 27, b - 16), (cx - 12, b - 14), (cx - 6, b - 8), (cx - 27, b - 8)], '2C6E48'); poly(c, [(cx + 12, b - 16), (cx + 18, b - 14), (cx + 26, b - 8), (cx + 10, b - 8)], 'E8E2D4')
        c.r(cx - 25, b - 29, 14, 3, '1E3C2C'); c.r(cx - 28, b - 7, 56, 5, 'EFE9DA'); c.r(cx - 28, b - 3, 56, 2, 'B8AE9C'); [c.r(cx - 6 + i * 5, b - 23 + i * 2, 6, 2, 'F4EEE0') for i in range(4)]; [c.r(cx - 20 + i, b - 12 - i // 2, 2, 2, 'EFE9DA') for i in range(14)]; c.r(cx - 25, b - 24, 2, 14, '64B884')
    if n == 2: # mıknatıs
        for y in range(-46, 1):
            for x in range(-24, 25):
                d = math.hypot(x, y + 23) if y < -22 else abs(x)
                if 8 <= d <= 23: e = d > 21.5 or d < 9.5 or y > -1; tip = y > -12; c.p(cx + x, b + y, O if e else mix('D8DCE0' if tip else 'D8A02C', 'FFFFFF' if x < -14 and x > -19 else '000000', .35 if -19 < x < -14 else .25 if x > 16 or 9 < x < 13 else 0)); y == -12 and not e and c.p(cx + x, b + y, O)
    if n == 3: # kaykay, rafa dayalı
        for i in range(56): x = cx - 28 + i; q = 5 - (i if i < 6 else 55 - i if i > 49 else 6) * 5 // 6 if i < 6 or i > 49 else 0; c.r(x, b - 18 - q, 1, 8, O); c.r(x, b - 17 - q, 1, 3, '3E70B8' if i % 14 > 3 else '6EA0DC'); c.r(x, b - 14 - q, 1, 3, 'C89A60')
        for a in (-17, 17): c.r(cx + a - 6, b - 11, 12, 4, '8C929C'); c.r(cx + a - 6, b - 10, 12, 10, O); c.r(cx + a - 5, b - 9, 10, 8, 'E8DCC0'); c.r(cx + a - 2, b - 6, 4, 3, '6E6A70'); c.r(cx + a - 6, b - 10, 1, 1, '2A2024')
    if n == 4: # tahta oyuncak kalkan, dört renk
        W = lambda y: 22 if y < 24 else 22 - (y - 24) ** 1.32 / 3.6
        for y in range(49):
            w = max(0, W(y)); 
            for x in range(-24, 25):
                if abs(x) <= w + 1.5: k = 'r' if x < 0 and y < 22 else 'b' if y < 22 else 'y' if x < 0 else 'g'; z = mix(HUE[k], '3A2A2C', .32); c.p(cx + x, b - 49 + y, O if abs(x) > w + .4 or y < 1 else 'A87848' if abs(x) > w - 3 or y < 4 or abs(x) < 2 or 20 < y < 24 else mix(z, 'FFFFFF', .14) if x < -12 else z)
        [c.r(cx - 3 + a, b - 31 + e, 6 - 2 * a, 1, 'E0C080') for a in range(1) for e in range(7)]
def gelisim_a():
    c = C(480, 270, '2A1C1C'); c.grain(0, 0, 480, 270, '6E4630', 5); c.r(10, 0, 460, 270, O); c.grain(12, 0, 456, 270, '3A2622', 6); [c.sh(12, y, 456, 1, .5 * (1 - y / 26)) for y in range(26)]
    rnd = random.Random(8); x = 18 # üst raf: kitaplar
    while x < 456:
        w, h = rnd.randrange(7, 14), rnd.randrange(22, 33); 
        if x + w > 462: break
        k = rnd.choice(('7E3A3C', '3C5A7A', '8A6A34', '476A4C', '6A4C6A', 'A89878', '4A4450')); c.box(x, 36 - h, w, h, k); c.r(x + 2, 36 - h + 5, w - 4, 2, mix(k, 'FFE8B0', .5)); c.r(x + 2, 29, w - 4, 1, mix(k, 'FFE8B0', .3)); x += w if rnd.random() < .93 else w + 16
    def raf(y): c.r(10, y, 460, 9, O); c.grain(10, y + 1, 460, 7, '9A6640', y); c.r(10, y + 1, 460, 1, 'C89464'); [c.sh(12, y + 9 + q, 456, 1, .4 * (1 - q / 12)) for q in range(12)]
    raf(36); s = 0
    for q in range(75): [c.sh(18 + s * 90 + 26 - q * 26 // 75 - e * 3, 47 + q, 32 + q * 52 // 75 + e * 6, 1, .07, 'FFD890') for e in range(3)] # seçilinin üstüne ışık
    raf(122)
    for n, (a, k, v, l, m, pr) in enumerate(INFO):
        x = 18 + n * 90; cx = x + 42; h = HUE.get(k, 'C8CCD8'); esya(c, n, cx, 122); paper(c, x + 2, 134, 80, 62, 'F6EACC' if n == s else 'D8CAA8'); c.t(a, cx, 141, mix(h, '201820', .45), 1); w = m * 9 - 2; pips(c, cx - w // 2, 154, l, m, h, 'B8AA88')
        c.r(x + 10, 164, 64, 1, 'BFAE88')
        if k: i = KS.index(k); w = 11 + len(str(pr)) * 6; price(c, i, pr, cx - w // 2, 176, 1, INK if WAL[i] >= pr else '8A7C68')
        else: [orb(c, i, cx - 34 + i * 10, 175) for i in range(4)]; c.t(str(pr), cx + 14, 176, '8A7C68')
        if n == s: [c.r(x + p, 132 + q, w_, h_, 'B8434A') for p, q, w_, h_ in ((0, 0, 10, 2), (0, 0, 2, 10), (74, 0, 10, 2), (82, 0, 2, 10), (0, 64, 10, 2), (0, 56, 2, 10), (74, 64, 10, 2), (82, 56, 2, 10))]
    raf(206); c.box(18, 224, 280, 34, '241A1C'); c.t('CAN', 30, 231, HUE['r']); c.t('110 > 120', 30, 244); c.t('ARENADAKİ CANIN', 112, 238, 'B8A890'); c.box(310, 224, 152, 34, '241A1C'); wallet(c, 320, 237, CREAM, 36); return c
# ---- gelişim B: defter, çocuğun kendi çizimi
def gelisim_b():
    c = C(480, 270, '3A2A28'); c.grain(0, 0, 480, 270, '6A4632', 9); [c.r(0, y, 480, 1, '4E3426') for y in range(40, 270, 52)]; c.sh(0, 0, 480, 270, .22); c.sh(22, 14, 444, 250, .5); c.box(14, 6, 452, 254, '3E5A80')
    for x in (20, 241): c.r(x, 11, 219, 243, 'F2E8D0'); [c.r(x, y, 219, 1, 'CBD4DC') for y in range(31, 250, 14)]; c.r(x + (208 if x == 20 else 24), 11, 1, 243, 'E0A8A0') if x != 20 else None
    [c.sh(233 + q, 11, 1, 243, .3 * (1 - abs(q - 7) / 8)) for q in range(15)]; [c.r(237, 24 + q * 30, 6, 3, '8A9098') for q in range(8)]
    rnd = random.Random(4)
    def ln(x0, y0, x1, y1, k, t=2): n = int(max(abs(x1 - x0), abs(y1 - y0), 1)); [c.r(x0 + (x1 - x0) * i / n + (rnd.random() < .15), y0 + (y1 - y0) * i / n, t, t, k) for i in range(n + 1)]
    def blob(x, y, a, b, k, dk): [c.p(x + i, y + j, dk if (i / a) ** 2 + (j / b) ** 2 > .82 else k if (i + j) % 5 else 'F2E8D0') for j in range(-b, b + 1) for i in range(-a, a + 1) if (i / a) ** 2 + (j / b) ** 2 <= 1.03]
    x, y = 128, 72
    for a in range(0, 628, 3): (a // 30) % 2 or c.r(x + 62 * math.cos(a / 100), 134 + 104 * math.sin(a / 100), 2, 2, 'A8ACBC') # kalkan: çevresindeki halka
    [ln(x - 17 + i, y + 48 + i % 3, x - 17 + i, y + 94, 'E08838', 1) for i in range(35) if i % 4]; ln(x - 18, y + 26, x + 17, y + 26, 'B05E20'); ln(x - 18, y + 26, x - 18, y + 95, 'B05E20'); ln(x + 17, y + 26, x + 17, y + 95, 'B05E20'); ln(x - 18, y + 95, x + 17, y + 95, 'B05E20'); [ln(x - 16 + i, y + 28, x - 16 + i, y + 48, 'E08838', 1) for i in range(33) if i % 4]
    blob(x, y, 26, 25, 'F2CCA4', '8A5A3C'); [ln(x - 25 + i, y - 8 - (i * (50 - i)) ** .5 * .5, x - 25 + i + 3, y - 14 + rnd.randrange(8), '6A4630', 2) for i in range(0, 50, 2)]; [c.r(x + a, y + 2, 4, 6, '2C2430') for a in (-11, 8)]; ln(x - 6, y + 14, x + 6, y + 14, 'A84840'); ln(x - 20, y + 34, x - 46, y + 54, 'E08838', 4); ln(x + 18, y + 34, x + 44, y + 54, 'E08838', 4); blob(x - 48, y + 58, 5, 5, 'F2CCA4', '8A5A3C'); blob(x + 48, y + 58, 5, 5, 'F2CCA4', '8A5A3C')
    [ln(x + a, y + 97, x + a * 1.2, y + 138, '4A5A78', 5) for a in (-12, 8)]; blob(x - 17, y + 144, 12, 6, '4EA870', '245C38'); blob(x + 17, y + 144, 12, 6, '4EA870', '245C38')
    c.d(UP[0], x - 8, y + 42, 1, tone(HUE['r'])); [ln(x + 58 + q * 5, y + 50 - q, x + 58 + q * 5, y + 64 + q, 'D8A020') for q in range(3)]; [ln(30, y + 112 + q * 10, 74 - q * 6, y + 112 + q * 10, '4E78D0') for q in range(3)]
    for n, (a, k, v, l, m, pr) in enumerate(INFO):
        yy = 22 + n * 45; h = HUE.get(k, '9098B0'); s = n == 0; s and (c.r(270, yy - 5, 184, 39, 'FFF0A8'), c.fr(270, yy - 5, 184, 39, 'D8B040')); c.d(UP[n], 275, yy + 4, 1, tone(h)); c.t(a, 298, yy + 2, mix(h, '201820', .4)); pips(c, 298, yy + 18, l, m, h, 'D8CCB0')
        c.t(('110 > 120', '%10 > %20', '0.5 > 1.0', '0 > 0.15', '1 > 2')[n], 446, yy + 2, INK, 2)
        if k: i = KS.index(k); w = 11 + len(str(pr)) * 6; price(c, i, pr, 446 - w, yy + 17, 1, INK if WAL[i] >= pr else '9A8E80')
        else: [orb(c, i, 384 + i * 10, yy + 16) for i in range(4)]; c.t(str(pr), 446, yy + 17, '9A8E80', 2)
    wallet(c, 40, 238, INK, 46); return c
# ---- TV: tur sonucu
def tup(c, n, x, y, fill, got, ghost=0, seed=0): # saydam kaset: içi orb dolar. fill 0..1 dolu, ghost: karıncalanıp giden kısım
    k = KS[n]; w, h = 30, 72; c.r(x, y, w, h, O); c.r(x + 1, y + 1, w - 2, h - 2, mix(HUE[k], '20202C', .35)); c.r(x + 1, y + 1, w - 2, 1, mix(HUE[k], 'FFFFFF', .4)); c.r(x + 3, y + 10, w - 6, h - 14, '0E1222'); rnd = random.Random(n + seed * 7); c.r(x + 6, y + 3, w - 12, 5, 'EDE4D0')
    for r in range(9):
        for q in range(4):
            t = (r + 1) / 9; xx, yy = x + 4 + q * 6 - (r % 2), y + h - 10 - r * 6
            if t <= fill: c.d(ORB[n], xx - 1, yy, 1, tone(HUE[k])) if False else (c.r(xx, yy, 5, 5, mix(HUE[k], '000000', .35)), c.r(xx + 1, yy, 3, 4, HUE[k]), c.p(xx + 1, yy + 1, 'FFFFFF'))
            elif t <= ghost: [c.p(xx + a, yy + b, rnd.choice(('E8E8F0', '8A8A98', '3A3A48', '0E1222', '0E1222'))) for a in range(5) for b in range(5)]
    c.sh(x + 4, y + 11, 2, h - 17, .25, 'FFFFFF'); got is not None and c.t(str(got), x + 15, y + h + 7, CREAM, 1)
def sonuc(title, fills, nums, ghost=(0,) * 4, fall=0, snow=0, spark=0, seed=0):
    c = screen(160, 130); rnd = random.Random(seed + 3); c.t(title, 80, 11, CREAM, 1) if title else None
    for n in range(4): tup(c, n, 10 + n * 37, 28, fills[n], nums[n], ghost[n], seed)
    if fall: [(c.r(14 + n * 37 + rnd.randrange(18), 2 + rnd.randrange(24), 4, 4, HUE[KS[n]])) for n in range(4) for _ in range(5 if fills[n] else 0)]
    if spark: [(c.r(25 + n * 37 + a, 22 + b, 1 + (a == 0) * 0, 1, 'FFFFFF')) for n in range(4) for a, b in ((0, -2), (0, 0), (0, 2), (-2, 0), (2, 0), (-1, 0), (1, 0), (0, -1), (0, 1))]
    for _ in range(int(snow * 26)): y = rnd.randrange(130); [c.p(x, y, mix(c.a[y][x], rnd.choice(('FFFFFF', '606070', '000000')), .55)) for x in range(160) if rnd.random() < .7]
    if snow: y = rnd.randrange(30, 90); c.a[y:y + 9] = [r[-6:] + r[:-6] for r in c.a[y:y + 9]]
    scan(c); [c.p(x if a else 159 - x, y if b else 129 - y, '0A0A12') for a in (0, 1) for b in (0, 1) for x in range(6) for y in range(6) if (6 - x) ** 2 + (6 - y) ** 2 > 40]; return c
FU, N = (1, .67, .45, .78), (62, 41, 28, 47); pt = lambda t: [a * t for a in FU]; nn = lambda t: [round(a * t) for a in N]
kac = [sonuc('', pt(.35), nn(.35), fall=1), sonuc('', pt(.7), nn(.7), fall=1, seed=1), sonuc('KAÇTIN', FU, N, seed=2), sonuc('KAÇTIN', FU, N, spark=1, seed=3)]
ol = [sonuc('', FU, N, seed=4), sonuc('', pt(.75), nn(.75), FU, snow=1, seed=5), sonuc('SİNYAL KOPTU', pt(.4), nn(.45), FU, snow=.4, seed=6), sonuc('SİNYAL KOPTU', pt(.32), [-(-a * 3 // 10) for a in N], seed=7)]
# ---- arcade makinesi
class I(C):
    def __init__(s, a): s.a = [r[:] for r in a]; s.h, s.w = len(a), len(a[0])
SAL = load(f'{SRC}/EvSalon.png'); ox, oy = 6, 14; KES = [[(30, 28, 38) if False else SAL[y][x] for x in range(ox, ox + 92)] for y in range(oy, oy + 104)]
def halka(c, x, y, yatay): # zincirin bir halkası
    if yatay: c.r(x - 3, y - 2, 7, 5, O); c.r(x - 2, y - 1, 5, 3, 'A8AEB8'); c.r(x - 1, y, 3, 1, O); c.r(x - 2, y - 1, 5, 1, 'DCE2E8')
    else: c.r(x - 2, y - 2, 5, 5, O); c.r(x - 1, y - 1, 3, 3, '7C828E'); c.r(x - 1, y - 1, 3, 1, 'A8AEB8')
def zincir(c, x0, y0, x1, y1, bel=5):
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 4.4)); [halka(c, round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n + bel * 4 * (i / n) * (1 - i / n)), i % 2 == 0) for i in list(range(1, n + 1, 2)) + list(range(0, n + 1, 2))]
def kilit(c, x, y, acik=0): c.r(x - 5, y - 9 - acik * 3, 11, 10, O); c.r(x - 4, y - 8 - acik * 3, 9, 9, 'B8BEC8'); c.r(x - 2, y - 6 - acik * 3, 5, 8, O); acik and c.r(x + 3, y - 3, 4, 4, '2A2430'); c.box(x - 8, y, 17, 14, 'C8983C'); c.r(x - 7, y + 1, 15, 2, 'F0CC78'); c.r(x - 1, y + 5, 3, 3, O); c.r(x, y + 7, 1, 4, O)
SCR = (28 - ox, 49 - oy, 28, 21)
def makine(dx=0, kapali=1, zin=1, isik=0):
    c = I(KES); mach = {(x, y): KES[y][x] for y in range(29 - oy, 108 - oy) for x in range(19 - ox, 64 - ox)}
    if kapali: x, y, w, h = SCR; [mach.__setitem__((i, j), mix('10141E', '5A6478', .35 if (i - j) % 17 in (0, 1, 2) and i - x > 5 else 0)) for i in range(x, x + w) for j in range(y, y + h)]; [mach.__setitem__(q, mix(v, '2A2838', .42)) for q, v in mach.items() if 33 - oy <= q[1] <= 44 - oy and sum(v) > 200]
    if dx: [c.p(x, y, KES[y][x - 14 if False else 66 - ox + x % 3]) for y in range(29 - oy, 108 - oy) for x in (19 - ox, 63 - ox)]
    c.d(mach, dx, 0)
    if zin == 1: X_ = lambda x: x - ox + dx; zincir(c, X_(20), 45 - oy, X_(63), 90 - oy, 2); zincir(c, X_(63), 45 - oy, X_(20), 90 - oy, 2); kilit(c, X_(42), 66 - oy)
    if zin == 2: zincir(c, 22 - ox, 98 - oy, 50 - ox, 107 - oy, 3); zincir(c, 44 - ox, 109 - oy, 72 - ox, 104 - oy, 3); kilit(c, 62 - ox, 95 - oy, 1)
    if dx: s = 1 if dx > 0 else -1; [c.r(a, b, 2, 1, 'FFF0B0') for a, b in ((11, 20), (8, 26), (62, 22), (65, 30), (12, 70), (61, 72))]
    if isik: [c.p(x, y, mix(c.a[y][x], '78A0FF', max(0, .35 * (1 - math.hypot(x - 36, (y - 45) * .9) / 52)))) for y in range(c.h) for x in range(c.w)]
    return c
import subprocess
from sandik import rgba, ASE
subprocess.run([ASE, '-b', '--layer', 'Arcade', '--layer', 'ArcadeGlow', '--layer', 'ArcadeScreenGlow', 'Assets/Art/Aseprite/EvSalon.aseprite', '--save-as', sys.argv[1] + '/dolap.png'], capture_output=True)
DOLAP = trim({(x, y): v[:3] for y, q in enumerate(rgba(sys.argv[1] + '/dolap.png')) for x, v in enumerate(q) if v[3] > 128})
def kanal(lock): # TV'de arcade kanalı
    c = screen(160, 130); d = DOLAP; f = (lambda v: mix(v, '1A2038', .55)) if lock else (lambda v: v); c.d(d, 58, 30, 1, f)
    if lock: zincir(c, 54, 44, 108, 94, 3); zincir(c, 108, 44, 54, 94, 3); kilit(c, 81, 66)
    c.t('ARCADE', 80, 13, '8A90A8' if lock else CREAM, 1); [c.r(x + s * i - (s < 0), 60 + i, 1, 9 - 2 * i, CREAM) for x, s in ((150, 1), (10, -1)) for i in range(5)]; [c.r(70 + q * 8, 119, 4, 3, CREAM if q == 2 else '4A5478') for q in range(3)]; scan(c); return c
BG = (24, 22, 30)
def sat(fr, g=4): h = max(f.h for f in fr); return [sum((([BG] * g + (f.a[j] if j < f.h else [BG] * f.w)) for f in fr), []) + [BG] * g for j in range(h)]
def yaz(rows, path, k): W = max(len(r[0]) for r in rows); out = [[BG] * W for _ in range(4)]; [out.extend([l + [BG] * (W - len(l)) for l in r] + [[BG] * W] * 4) for r in rows]; save([[tuple(map(int, p)) for p in r] for r in out], D + path, k)
if __name__ == '__main__':
    for f, n in ((silah_a, '1_silah_A_sandik'), (silah_b, '2_silah_B_kanal'), (gelisim_a, '3_gelisim_A_raf'), (gelisim_b, '4_gelisim_B_defter')): save(f().a, f'{D}{n}.png', 3)
    yaz([sat(kac), sat(ol)], '5_tur_sonucu_tv.png', 3)
    yaz([sat([makine(), makine(-1), makine(1), makine(0, 1, 2), makine(0, 0, 0, 1)])], '6_arcade_salonda.png', 4); yaz([sat([kanal(1), kanal(0)])], '7_arcade_tvde.png', 4)
