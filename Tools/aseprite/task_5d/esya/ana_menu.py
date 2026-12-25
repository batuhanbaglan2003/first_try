# 18. paketin ana menü taslakları → docs/mockups/5d/anamenu/ . python -B .../ana_menu.py <geçici klasör> <oda png klasörü> <evonu_duz.png>
import math, os, random, sys
sys.path[:0] = ['Tools/aseprite', 'Tools/aseprite/task_5d']
from sahne_ortak import sheet
from menuler import C, X, mix, HUE
from donus import load
from maskot import save
from m5x7 import yaz, en
D = 'docs/mockups/5d/anamenu/'; os.makedirs(D, exist_ok=True)
O, LIGHT = '10121E', 'F4EEDC'; AD = 'OYUNUN ADI'; SEC = ('Devam et', 'Yeni oyun', 'Ayarlar', 'Çıkış')
def yz(c, m, x, y, k=LIGHT, al=0, z=1, g=None): # m5x7, büyütmeli
    x = int(x - (0, en(m) * z / 2, en(m) * z)[al])
    if g: yaz(lambda a, b: c.r(x + a * z + z, y + b * z + z, z, z, g), m, 0, 0)
    yaz(lambda a, b: c.r(x + a * z, y + b * z, z, z, k(b) if callable(k) else k), m, 0, 0)
def yuv(c, x, y, w, h, k, r=3):
    for j in range(h):
        b = min(j, h - 1 - j); i = max(0, int(r - math.sqrt(max(0, r * r - (r - b) ** 2)) + .5)) if b < r else 0
        c.r(x + i, y + j, w - 2 * i, 1, k(j / h) if callable(k) else k)
def baslik(c, x, y, z, al=1): # dört renkli isim; gerçek ad belli olunca değişecek
    W = en(AD) * z; x = int(x - (0, W / 2, W)[al]); q = [x]
    for n, ch in enumerate(AD):
        k = HUE['rbyg'[(n - (n > 6)) % 4]]
        for a, b in [(i, j) for i in range(-2, 4) for j in range(-2, 5)]: yaz(lambda u, v: c.r(q[0] + u * z + a, y + v * z + b, z, z, O), ch, 0, 0)
        q.append(q.pop(0)); q[0] += (en(ch) + 1) * z
    q[0] = x
    for n, ch in enumerate(AD):
        k = HUE['rbyg'[(n - (n > 6)) % 4]]; yaz(lambda u, v: c.r(q[0] + u * z, y + v * z, z, z, mix(k, 'FFFFFF', max(0, .55 - v * .06))), ch, 0, 0); q[0] += (en(ch) + 1) * z
def ok(c, x, y, k=LIGHT): [c.r(x + i, y + i, 1, 9 - 2 * i, k) for i in range(5)]
def isik(c, cx, cy, rx, ry, k, a):
    for y in range(max(0, cy - ry), min(c.h, cy + ry)):
        for x in range(max(0, cx - rx), min(c.w, cx + rx)):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d < 1: c.p(x, y, mix(c.a[y][x], k, a * round((1 - d) * 6) / 6))
def resim(c, px, x0): [c.p(x, y, px[y][x + x0]) for y in range(c.h) for x in range(c.w)]
def cik(c, ad): save([[tuple(map(int, p)) for p in r] for r in c.a], D + ad, 3); print(ad)
# ---- A: odadaki televizyonun yakını, menü ekranın içinde
def a():
    c = C(480, 270, '4C7078')
    for x in range(0, 480, 12): c.r(x, 0, 6, 270, '54787E')
    c.r(0, 232, 480, 38, '7A4A30'); c.grain(0, 234, 480, 36, '8A5636', 4); c.r(0, 232, 480, 2, O); c.r(0, 234, 480, 2, 'B47848')
    isik(c, 240, 110, 300, 190, '8CB8F0', .32)
    x, y, w, h = 56, 6, 368, 230; c.sh(x + 5, y + h, w, 5, .45)
    yuv(c, x - 2, y - 2, w + 4, h + 4, O, 12); yuv(c, x, y, w, h, lambda t: mix('6C6C82', '3A3A4C', t), 11); yuv(c, x + 3, y + 2, w - 6, 3, '9A9AB2', 2)
    sx, sy, sw, sh = x + 24, y + 12, 268, 192; yuv(c, sx - 6, sy - 6, sw + 12, sh + 12, '1C1C28', 14); yuv(c, sx - 1, sy - 1, sw + 2, sh + 2, O, 13)
    # ekran: gün batımı şeritleri, altta odanın kapısından çıkan dört kablo
    ic = set(); yuv(type('q', (), {'r': lambda s, a, b, w_, h_, k: [ic.add((a + i, b)) for i in range(w_)]})(), sx, sy, sw, sh, 0, 12)
    g = ['2A3C8C', '3450A8', '3E6CC0', '4C8CD0', '6AACD8']
    for (a_, b_) in ic:
        t = (b_ - sy) / sh * 4.99; n = int(t); f = t - n; c.p(a_, b_, g[min(4, n + (f > .5 and (a_ + b_) % 2 == 0))])
    for (a_, b_) in ic: # sağ alt köşede dört renkli yay
        d = 118 - math.hypot(a_ - sx - sw - 4, b_ - sy - sh - 4)
        if 0 <= d < 44: k = HUE['rbyg'[int(d // 11)]]; c.p(a_, b_, mix(k, 'FFFFFF', .35) if d % 11 < 1.5 else mix(k, '000000', .28) if d % 11 > 9.5 else k)
    baslik(c, sx + sw // 2, sy + 12, 4)
    for i, m in enumerate(SEC):
        yy = sy + 78 + i * 25
        if i == 0: c.r(sx + 14, yy - 1, 128, 21, LIGHT); ok(c, sx + 20, yy + 5, '27368A'); yz(c, m, sx + 32, yy - 4, '27368A', 0, 2)
        else: yz(c, m, sx + 32, yy - 4, LIGHT, 0, 2, '1E2C6C')
    for (a_, b_) in ic:
        v = c.a[b_][a_]
        if (b_ - sy) % 3 == 2: v = mix(v, '000022', .16)
        d = max(abs(a_ - sx - sw / 2) / (sw / 2), abs(b_ - sy - sh / 2) / (sh / 2)); c.a[b_][a_] = mix(v, '0A0A28', max(0, d - .86) * 2.6)
    for i in range(26): c.p(sx + 9 + i, sy + 6 + (2 if i < 3 else 0), 'D8ECFF')
    # sağ kumanda sütunu
    kx = sx + sw + 13; kw = x + w - kx - 8; yuv(c, kx, sy - 4, kw, sh + 8, O, 4); yuv(c, kx + 1, sy - 3, kw - 2, sh + 6, '2C2C3A', 4)
    for n, yy in enumerate((sy + 20, sy + 60)):
        cx = kx + kw // 2
        for j in range(-15, 16):
            for i in range(-15, 16):
                d = math.hypot(i, j)
                if d < 15.2: c.p(cx + i, yy + j, O if d > 14 else '8E8EA4' if d > 11 and i + j < 0 else '5E5E74' if d > 11 else '74748C')
        an = -1.9 if n == 0 else -.6
        for t in range(3, 13): c.r(cx + math.cos(an) * t, yy + math.sin(an) * t, 2, 2, LIGHT if t > 5 else '4A4A5E')
    for j in range(9): c.r(kx + 8, sy + 90 + j * 6, kw - 16, 3, '14141E'); c.r(kx + 8, sy + 92 + j * 6, kw - 16, 1, '46465A')
    for i, k in enumerate('rbyg'): c.box(kx + 6 + (i % 2) * 18, sy + 150 + (i // 2) * 14, 15, 11, HUE[k])
    c.r(kx + kw // 2 - 2, sy + 184, 5, 4, '5CF08C')
    for i, k in enumerate('rbyg'): c.r(x + 150 + i * 9, y + h - 13, 6, 4, mix(HUE[k], '3A3A4C', .25))
    # iki yanda kasetler ve konsol
    for i, k in enumerate(('3E6A98', 'A8444A', '4E8A58', 'C89A40')): c.box(4 + (i % 2) * 3, 217 - i * 17, 44, 17, k); c.r(12 + (i % 2) * 3, 222 - i * 17, 28, 7, 'E9E0C8'); c.r(15 + (i % 2) * 3, 225 - i * 17, 16, 1, '8A7A6A')
    c.box(430, 204, 60, 30, 'B4B0A4'); c.r(436, 209, 44, 6, '2A1C22'); c.r(436, 224, 14, 4, '5A5650'); c.r(456, 224, 4, 4, 'E8505A'); c.box(446, 184, 28, 24, 'D8A930'); c.r(451, 190, 18, 9, 'E9E0C8')
    cik(c, 'A_televizyon.png')
# ---- B: evin önü akşamüstü, menü gökyüzünde
def b():
    px = load(sys.argv[3], 1); c = C(480, 270, O); [c.p(x, y, px[y][636 + x if x < 318 else 954 - abs((x - 318 + 74) % 148 - 74)]) for y in range(270) for x in range(480)]
    for y in range(270): # sağ taraf yazı için biraz koyulaşır
        for x in range(200, 480): t = min(1, (x - 200) / 160); c.p(x, y, mix(c.a[y][x], '1A2444', .42 * t * t * (3 - 2 * t)))
    for y in range(94, 128): # içeride televizyon açık: camın sarı ışığı maviye döner
        for x in range(44, 80):
            v = c.a[y][x]
            if v[0] > 200 and v[1] > 150 and v[2] < 175: c.p(x, y, mix('5E9CF0', 'E8F4FF', (v[2] - 60) / 130 if v[2] > 60 else 0))
    baslik(c, 352, 16, 4)
    for i, m in enumerate(SEC):
        yy = 92 + i * 25
        if i == 0: ok(c, 292, yy + 7, 'F0BC38')
        [yz(c, m, 306 + a, yy + b, O, 0, 2) for a in (-1, 0, 1, 2) for b in (-1, 0, 1, 2)]; yz(c, m, 306, yy, 'FFD878' if i == 0 else LIGHT, 0, 2)
    cik(c, 'B_evin_onu.png')
# ---- C: her seçenek bir kaset, seçilen konsola iner
def c_():
    c = C(480, 270, '7A4A30'); c.grain(0, 0, 480, 270, '80503A', 6); [c.r(0, y, 480, 1, '5C3826') for y in range(30, 270, 48)]
    isik(c, 240, 120, 330, 210, 'FFE0A0', .25); baslik(c, 240, 8, 4)
    # konsol
    c.sh(4, 212, 474, 60, .4); yuv(c, 8, 202, 464, 80, O, 8); yuv(c, 9, 203, 462, 80, lambda t: mix('CFCABC', '938E84', t), 7); c.r(16, 204, 448, 1, 'F0ECE0')
    for i in range(14): c.r(344 + i * 8, 214, 4, 20, '8A857A'); c.r(347 + i * 8, 214, 1, 20, 'E0DCD0')
    c.box(26, 246, 30, 14, '4A4658'); c.box(64, 246, 30, 14, '4A4658'); [c.r(410 + q * 12, 248, 8, 5, mix(HUE['rbyg'[q]], '8A857A', .3)) for q in range(4)]; c.r(106, 251, 5, 4, 'E8505A')
    for i, (m, k) in enumerate(zip(SEC, 'gbyr')):
        s = i == 0; x = 26 + i * 112; y = 108 if s else 66; h = 92; K = mix(HUE[k], '20202C', .18 if s else .38); w = 92
        if s: isik(c, x + 46, y + 46, 82, 76, 'FFF0B0', .55)
        c.sh(x + 5, y + 6, w, h, .4 if not s else .2)
        yuv(c, x - 1, y - 1, w + 2, h + 2, O, 4); yuv(c, x, y, w, h, K, 4); c.r(x + 4, y, w - 8, 2, mix(K, 'FFFFFF', .4)); c.r(x, y + 4, 2, h - 8, mix(K, 'FFFFFF', .22)); c.r(x + w - 2, y + 4, 2, h - 8, mix(K, '000000', .3))
        [c.r(x + 8 + q * 5, y + 5, 2, 7, mix(K, '000000', .35)) for q in range(16)]
        c.r(x + 6, y + 17, w - 12, 54, O); c.r(x + 7, y + 18, w - 14, 52, 'EDE3C8'); c.r(x + 7, y + 58, w - 14, 6, HUE[k]); c.r(x + 7, y + 66, w - 14, 2, HUE[k])
        yz(c, m, x + w // 2, y + 41, '2C2430', 1, 1); cx, cy = x + w // 2, y + 31; ink = mix(HUE[k], '000000', .25)
        if i == 0: [c.r(cx - 6 + q * 2, cy - 8 + q, 2, 17 - 2 * q, ink) for q in range(9)]
        elif i == 1: c.r(cx - 2, cy - 8, 5, 17, ink); c.r(cx - 8, cy - 2, 17, 5, ink)
        elif i == 2: [(c.r(cx - 10, cy - 7 + q * 6, 21, 2, ink), c.r(cx - 6 + (q * 7) % 13, cy - 9 + q * 6, 4, 6, ink)) for q in range(3)]
        else: c.r(cx - 7, cy - 9, 11, 18, ink); c.r(cx - 5, cy - 7, 7, 14, 'EDE3C8'); c.r(cx - 1, cy - 1, 11, 3, ink); [c.r(cx + 6 + q, cy - 4 + q, 1, 9 - 2 * q, ink) for q in range(5)]
        [c.r(x + 14 + q * 8, y + h - 8, 5, 7, 'D8B060') for q in range(8)]
    yuv(c, 22, 207, 100, 14, O, 3); c.r(26, 210, 92, 8, '2A1C22')
    cik(c, 'C_kasetler.png')
a(); b(); c_()
