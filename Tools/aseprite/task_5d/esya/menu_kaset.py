# Ana menünün oyundaki çizimleri (C taslağının özenlisi) -> Assets/Resources
#  MenuTable.png 480x270 masa   MenuConsole.png 2 kare 480x90 (yuvanın arkası, önü)   MenuTapes.png 4 kare 104x112: devam, yeni, ayarlar, çıkış
#  MenuTitle.png oyunun adı. Kaset adlarını oyun yazar (iki dil).
# python -B Tools/aseprite/task_5d/esya/menu_kaset.py <geçici klasör> <oda png klasörü> [önizleme.png]
import math, random, struct, sys, zlib
sys.path[:0] = ['Tools/aseprite', 'Tools/aseprite/task_5d']
from menuler import X, mix, HUE
from m5x7 import yaz, en
O, W, K = '10121E', 'FFFFFF', '000000'
class T: # saydam tuval
    def __init__(s, w, h): s.w, s.h, s.a = w, h, {}
    def p(s, x, y, k, a=1):
        x, y = int(x), int(y)
        if not (0 <= x < s.w and 0 <= y < s.h): return
        o = s.a.get((x, y))
        if a >= 1: s.a[x, y] = (*X(k), 255)
        elif o: s.a[x, y] = (*mix(o[:3], k, a), max(o[3], int(a * 255)))
        else: s.a[x, y] = (*X(k), int(a * 255))
    def r(s, x, y, w, h, k, a=1): [s.p(x + i, y + j, k, a) for j in range(int(h)) for i in range(int(w))]
    def yuv(s, x, y, w, h, k, r=3, a=1):
        for j in range(h):
            b = min(j, h - 1 - j); i = max(0, int(r - math.sqrt(max(0, r * r - (r - b - .5) ** 2)) + .5)) if b < r else 0; s.r(x + i, y + j, w - 2 * i, 1, k(j / max(1, h - 1)) if callable(k) else k, a)
    def disk(s, cx, cy, r, k, a=1): [s.p(x, y, k(x - cx, y - cy) if callable(k) else k, a) for y in range(int(cy - r - 1), int(cy + r + 2)) for x in range(int(cx - r - 1), int(cx + r + 2)) if math.hypot(x - cx, y - cy) <= r]
def png(ad, w, h, a):
    raw = b''.join(b'\0' + b''.join(bytes(a.get((x, y), (0, 0, 0, 0))) for x in range(w)) for y in range(h)); ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(ad, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 9)) + ch(b'IEND', b''))
def masa():
    t = T(480, 270); rnd = random.Random(4); y = 0; tablet = []
    while y < 270: h = rnd.choice((36, 40, 44)); tablet.append((y, h)); y += h
    for n, (y0, h) in enumerate(tablet): # her tahtanın kendi tonu, dalgalı damarı ve budağı var
        kok = mix(('8A5838', '7E4E32', '91603E', '84543A')[n % 4], '6A4030', rnd.random() * .2); bx, by = rnd.randrange(40, 440), y0 + h * .5; f = rnd.uniform(0, 9)
        for y in range(y0, min(270, y0 + h)):
            for x in range(480):
                d = math.hypot((x - bx) / 3.4, y - by); egri = 9 * math.exp(-d / 7) * (1 if y > by else -1)
                g = math.sin((y - y0 + egri) * 1.15 + 1.6 * math.sin(x / 71 + f) + .7 * math.sin(x / 23 + f * 2)); k = mix(kok, '5A3424', .3 if g > .72 else .12 if g > .35 else 0)
                if g < -.8: k = mix(k, 'C08A5C', .16)
                if d < 3.2: k = mix('4A2A1E', '6A4030', d / 3.2)
                t.p(x, y, k)
        t.r(0, y0, 480, 1, 'B47C52', .45); t.r(0, y0 + h - 2, 480, 1, K, .22); t.r(0, y0 + h - 1, 480, 1, '2A1610')
        ek = rnd.randrange(60, 420)
        for x in (ek,): t.r(x, y0 + 1, 1, h - 2, '2A1610', .8); t.r(x + 1, y0 + 1, 1, h - 2, 'B47C52', .35)
        for x in (ek - 6, ek + 7):
            for yy in (y0 + 7, y0 + h - 9): t.disk(x, yy, 1.5, '3A2018'); t.p(x - 1, yy - 1, 'A8784E')
    for (x, y), v in list(t.a.items()): # lambanın ışığı: ortada sıcak, kenarda koyu (basamaklı)
        d = math.hypot((x - 240) / 300, (y - 110) / 190); a = round(max(0, 1 - d) * 7) / 7; t.a[x, y] = (*mix(mix(v[:3], 'FFD890', a * .34), '140C1C', min(.55, max(0, d - .75) * .9)), 255)
    # sol üstte kupa, sağ üstte çizim defteri ve kalem (kenardan taşar)
    t.disk(26, 30, 27, K, .3); t.disk(22, 24, 27, O); t.disk(22, 24, 26, lambda a, b: 'D8DCE8' if a + b < -8 else 'B4BACC'); t.disk(22, 24, 21, O); t.disk(22, 24, 20, lambda a, b: '6A3E2A' if a - b > -4 else '7E4E34'); t.disk(15, 17, 5, 'A87450', .6)
    t.yuv(45, 18, 14, 13, O, 5); t.yuv(46, 19, 12, 11, 'C4CADA', 4); t.yuv(46, 22, 8, 5, O, 2)
    ters = lambda a, b: ((a - 418 - .16 * b) / 1.0256, (b + .16 * (a - 418)) / 1.0256) # ekrandan kâğıda
    for b in range(80):
        for a in range(410, 480):
            x, y = ters(a - 4, b - 5)
            if x >= 0 and y < 61.5: t.p(a, b, K, .3)
    for b in range(80):
        for a in range(410, 480):
            x, y = ters(a, b)
            if x >= 0 and y < 61.5: t.p(a, b, O if x < 1.2 or y > 60.3 else 'E89A9A' if 9 <= x < 10 else 'B8C8DC' if (y + 14) % 9 < 1 else 'EFE6D0')
    for y in range(-6, 60, 7): t.disk(420 + 3 + y * .16, y, 1.4, '3A3440')
    q = lambda x, y: (418 + x + y * .16, y - x * .16) # çocuğun ev çizimi
    def ciz(a, b, k):
        n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1]))); [t.r(*q(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), 2, 2, k) for i in range(n + 1)]
    for a, b, k in (((20, 26), (20, 48), 'C0504A'), ((20, 48), (44, 48), 'C0504A'), ((44, 48), (44, 26), 'C0504A'), ((16, 27), (32, 12), '4A72B8'), ((32, 12), (48, 27), '4A72B8'), ((29, 48), (29, 36), '4E8A58'), ((29, 36), (36, 36), '4E8A58'), ((36, 36), (36, 48), '4E8A58')): ciz(a, b, k)
    for gol in (1, 0):
        for b in range(50): # kalem
            for a in range(385, 445):
                da, db = a - 394 - 3 * gol, b - 8 - 4 * gol; i, j = da * .8 + db * .6, -da * .6 + db * .8
                if 0 <= i <= 46 and abs(j) <= min(3.4, (47 - i) / 2.4): t.p(a, b, K, .3) if gol else t.p(a, b, O if abs(j) > min(2.5, (47 - i) / 2.4 - .8) or i < 1 else 'D87A80' if i < 6 else 'C8CCD8' if i < 9 else '2A2430' if i > 42 else 'E8C8A0' if i > 37 else 'F0C050' if j < -.6 else 'C89028')
    return t
SLOT = 188, 104 # yuvanın solu ve eni
def konsol(): # iki kat: yuvanın arkası kasetin altında, önü üstünde kalır
    t = T(480, 90); g = lambda q: mix('DAD5C6', 'A8A294', q)
    t.yuv(20, 8, 446, 90, K, 10, .35); t.yuv(14, 2, 452, 96, O, 9); t.yuv(15, 3, 450, 60, 'CFCABB', 8); t.yuv(15, 3, 450, 34, lambda q: mix('E6E2D4', 'CFCABB', q), 8); t.r(23, 4, 434, 1, 'FBF8EE'); t.r(16, 10, 1, 27, 'F4F0E4'); t.r(463, 10, 1, 27, 'A8A294')
    t.r(15, 28, 8, 9, 'CFCABB'); t.r(457, 28, 8, 9, 'CFCABB'); t.r(16, 28, 1, 9, 'F4F0E4'); t.r(463, 28, 1, 9, 'A8A294'); t.r(15, 37, 450, 1, 'F8F4E8'); t.r(15, 38, 450, 60, 'BDB7A8'); [t.r(15, 38 + j, 450, 1, mix('C6C0B1', '8E887B', j / 52)) for j in range(52)]; t.r(15, 70, 450, 1, '6E695E'); t.r(15, 71, 450, 1, 'D4CFC0')
    x, w = SLOT; t.yuv(x - 8, 8, w + 16, 25, 'B4AE9F', 4); t.yuv(x - 7, 9, w + 14, 23, 'C4BEAF', 4); t.r(x - 4, 31, w + 8, 1, 'F4F0E4'); t.yuv(x - 3, 12, w + 6, 16, O, 3); t.yuv(x - 2, 13, w + 4, 14, lambda q: mix('0A0A12', '2A1C22', q), 2); t.r(x + 6, 24, w - 12, 1, '6A4A3A')
    for i in range(12): # iki yanda havalandırma
        for sx in (44, 330): xx = sx + i * 9; t.yuv(xx, 11, 5, 20, '7E786B', 2); t.r(xx + 1, 13, 2, 16, '3E3A36'); t.r(xx + 5, 13, 1, 17, 'F8F4E8')
    for i, a in ((0, 'b'), (1, 'r')): # basmalı düğmeler
        xx = 40 + i * 50; t.yuv(xx - 1, 45, 42, 18, O, 3); t.yuv(xx, 46, 40, 16, '35313F', 3); t.yuv(xx + 1, 46, 38, 11, lambda q: mix('6A6578', '4C485A', q), 2); t.r(xx + 3, 47, 34, 1, '8E899E'); t.r(xx + 15, 51, 10, 2, mix(HUE[a], '4C485A', .25))
    t.yuv(148, 50, 9, 8, O, 2) # ışığı oyun yakar (149, 51: 7x6)
    t.yuv(149, 51, 7, 6, '5A2A30', 1)
    for i in range(2): # kol yuvaları
        xx = 330 + i * 46; t.yuv(xx - 1, 43, 38, 22, O, 5); t.yuv(xx, 44, 36, 20, '3E3A48', 5); t.yuv(xx + 2, 46, 32, 16, '1A1822', 4); [t.p(xx + 7 + q * 4, 51 + (q % 2) * 5, 'D8B060') or t.p(xx + 8 + q * 4, 51 + (q % 2) * 5, 'F4DC98') for q in range(6)]
    for q, k in enumerate('rbyg'): t.yuv(208 + q * 17, 50, 13, 8, mix(HUE[k], K, .55), 2); t.yuv(208 + q * 17, 50, 13, 7, mix(HUE[k], '8A857A', .2), 2); t.r(210 + q * 17, 51, 8, 1, mix(HUE[k], W, .5))
    ark, on = {}, {}
    for (x_, y_), v in t.a.items(): (on if y_ > 24 or not (x - 2 <= x_ < x + w + 2) and y_ > 14 else ark).__setitem__((x_, y_), v)
    return ark, on, t.a
def ay(t, cx, cy, r): t.disk(cx, cy, r, 'FFF0C0'); t.disk(cx + r * .5, cy - r * .35, r * .8, '26346E')
def resim(t, i, x, y, w, h):
    if i == 0: # akşam, ışığı yanan ev ve ona giden yol
        for j in range(h): q = j / h * 5; n = min(4, int(q)); [t.p(x + a, y + j, ('4A5AA8', '7A6AB0', 'C0789C', 'EC9A7C', 'F8C47C')[min(4, n + (q - n > .6 and (a + j) % 2 == 0))]) for a in range(w)]
        t.disk(x + 60, y + 27, 9, 'FFE8A8')
        for a in range(w): b = int(26 + 3 * math.sin(a / 9) + 2 * math.sin(a / 5 + 1)); t.r(x + a, y + b, 1, h - b, '3A5E58'); b = int(31 + 2 * math.sin(a / 13 + 2)); t.r(x + a, y + b, 1, h - b, '2C4A44')
        for j in range(9): t.r(x + 24 - j, y + 11 + j, 2 * j + 2, 1, 'A8444A' if j % 3 else '8A343C')
        t.r(x + 17, y + 20, 16, 13, 'E8D8B8'); t.r(x + 30, y + 20, 3, 13, 'C4B090'); t.r(x + 23, y + 25, 5, 8, '6A3A2A'); t.r(x + 18, y + 22, 4, 4, 'FFE070'); t.r(x + 29, y + 22, 3, 4, 'FFE070'); t.r(x + 29, y + 9, 3, 6, '6A4A4A'); [t.r(x + 24 + j, y + 33 + j, 4 + j, 1, 'C8A878') for j in range(max(0, h - 33))]
        cx, cy = x + 57, y + 20; t.disk(cx, cy, 11, O); t.disk(cx, cy, 10, lambda a, b: '5ED88C' if a + b < -4 else '3CB46C'); [t.r(cx - 3, cy - 5 + j, min(j, 10 - j) + 3, 1, 'FFF8E4') for j in range(11)]
    elif i == 1: # kapıya gelen paket
        for j in range(h): t.r(x, y + j, w, 1, mix('8CC4F0', 'D8F0F8', j / h))
        t.r(x, y + 30, w, h - 30, '9A7452'); t.r(x, y + 30, w, 1, 'C09870'); [t.r(x + a, y + 33 + (a // 19) % 2 * 3, 12, 1, '7E5C40') for a in range(0, w - 10, 19)]
        for a in range(12): n = a * math.pi / 6; [t.p(x + 38 + math.cos(n) * d * 1.5, y + 17 + math.sin(n) * d, 'FFF8D8', .75) for d in range(15, 26)]
        t.r(x + 20, y + 12, 38, 24, O); t.r(x + 21, y + 13, 36, 22, 'C8945A'); t.r(x + 21, y + 13, 36, 6, 'E0B078'); t.r(x + 50, y + 19, 7, 16, 'A87442'); t.r(x + 21, y + 18, 36, 1, '94643A'); t.r(x + 35, y + 13, 8, 22, 'EAD8A8'); t.r(x + 35, y + 18, 8, 1, 'BCA878'); t.r(x + 24, y + 26, 8, 6, 'F4EEDC'); t.r(x + 25, y + 28, 6, 1, '8A7A6A'); t.r(x + 25, y + 30, 4, 1, '8A7A6A')
        for a, b in ((10, 9), (66, 12), (62, 4)): t.r(x + a - 2, y + b, 5, 1, W); t.r(x + a, y + b - 2, 1, 5, W)
    elif i == 2: # televizyonun ayar paneli
        t.r(x, y, w, h, '4A4658'); [t.r(x, y + j, w, 1, mix('6C6880', '3E3A4C', j / h)) for j in range(h)]; t.r(x, y, w, 1, '9A96AE')
        for n, an in ((0, -2.2), (1, -.7)):
            cx, cy = x + 12 + n * 21, y + 19; [t.p(cx + math.cos(a * .52) * 10.6, cy + math.sin(a * .52) * 10.6, 'C8C4D8') for a in range(-8, 3)]; t.disk(cx + 1, cy + 2, 8, K, .35); t.disk(cx, cy, 8, O); t.disk(cx, cy, 7, lambda a, b: 'E0DCEC' if a + b < -6 else 'B0ACC0' if a + b < 3 else '8A869C'); t.disk(cx, cy, 5, 'C8C4D8'); [t.r(cx + math.cos(an) * d, cy + math.sin(an) * d, 2, 2, 'E8505A') for d in range(2, 7)]
        for n, (v, k) in enumerate(((16, 'r'), (7, 'y'), (12, 'g'))): yy = y + 9 + n * 10; t.r(x + 45, yy, 22, 3, O); t.r(x + 46, yy + 1, v, 1, HUE[k]); t.r(x + 45 + v, yy - 3, 5, 9, O); t.r(x + 46 + v, yy - 2, 3, 7, 'EDE6D4')
    else: # gece, aralık kapıdan sızan ışık
        [t.r(x, y + j, w, 1, mix('1C2658', '3A4A88', j / h)) for j in range(h)]; ay(t, x + 14, y + 11, 6)
        for a, b in ((27, 6), (8, 25), (30, 19), (68, 7), (72, 20)): t.p(x + a, y + b, 'E8ECFF')
        t.r(x, y + 33, w, h - 33, '1E2A3E'); t.r(x + 37, y + 4, 25, 30, O); t.r(x + 38, y + 5, 23, 29, 'E8D8B8'); t.r(x + 40, y + 7, 19, 27, 'FFE49A'); [t.r(x + 40, y + 7 + j, 19, 1, mix('FFF4C8', 'F8C060', j / 27)) for j in range(27)]
        [t.r(x + 40 + a, y + 7 + a // 3, 1, 27 - a // 3, 'A8444A' if a % 5 else '84323A') for a in range(9)]; t.r(x + 46, y + 21, 2, 2, 'F0D070'); [t.r(x + 40 - j * 2, y + 34 + j, 19 + j * 4, 1, 'F0C878', .7) for j in range(max(0, h - 34))]
        cx, cy = x + 52, y + 20; [t.r(cx - 3, cy - 1, 9, 3, 'FFF8E4') or t.r(cx + 6 + q, cy - 4 + q, 1, 9 - 2 * q, 'FFF8E4') for q in range(5)]
def kaset(i):
    t = T(104, 112); k = HUE['gbyr'[i]]; a = mix(k, '2A2838', .34); w, h = 96, 106; x, y = 4, 2; L = mix(a, W, .3); D = mix(a, K, .32); DD = mix(a, K, .55)
    # gövde: omuzları girintili, altta daralan ağız
    t.yuv(x - 1, y - 1, w + 2, 90, O, 5); t.r(x + 6, y + 84, w - 12, 23, O); t.yuv(x, y, w, 88, lambda q: mix(mix(a, W, .08), mix(a, K, .08), q), 4); t.r(x + 7, y + 84, w - 14, 21, a)
    t.r(x + 4, y, w - 8, 1, mix(a, W, .6)); t.r(x + 2, y + 1, w - 4, 1, L); t.r(x, y + 4, 1, 80, mix(a, W, .45)); t.r(x + 1, y + 4, 1, 80, L); t.r(x + w - 2, y + 4, 2, 80, D); t.r(x + 3, y + 87, w - 6, 1, DD)
    for s in (0, 1): # iki yanda tutma yivleri
        for j in range(9): xx = x + 3 if s == 0 else x + w - 9; t.r(xx, y + 26 + j * 6, 6, 2, DD); t.r(xx, y + 28 + j * 6, 6, 1, L)
    for q in range(13): xx = x + 16 + q * 5; t.r(xx, y + 5, 2, 7, DD); t.r(xx + 2, y + 5, 1, 7, L)
    for xx in (x + 7, x + w - 8): t.disk(xx, y + 8, 2.6, DD); t.disk(xx, y + 8, 1.8, 'B0B4C4'); t.r(xx - 1, y + 8, 3, 1, '5A5E70')
    # etiket: girintili, üstünde resim, altta adın yazılacağı kâğıt
    t.yuv(x + 11, y + 16, 74, 66, DD, 4); t.r(x + 14, y + 82, 68, 1, L); t.yuv(x + 12, y + 17, 72, 64, O, 3); t.yuv(x + 13, y + 18, 70, 62, 'F0E6CC', 3)
    r = T(74, 39); resim(r, i, 0, 0, 74, 39); [t.p(x + 14 + a, y + 19 + b, v[:3]) for (a, b), v in r.a.items() if 2 <= a < 70 or a < 68]
    t.r(x + 13, y + 57, 70, 1, O); t.r(x + 13, y + 58, 70, 2, k); t.r(x + 13, y + 61, 70, 1, k); t.r(x + 15, y + 79, 66, 1, 'CDBF9C')
    for j in range(38): t.p(x + 14 + 52 + (37 - j) // 3, y + 19 + j, W, .28); t.p(x + 14 + 53 + (37 - j) // 3, y + 19 + j, W, .28); t.p(x + 14 + 57 + (37 - j) // 3, y + 19 + j, W, .18) if j < 37 else 0
    # altta temas uçları
    t.r(x + 10, y + 92, w - 20, 13, '1A1822'); t.r(x + 10, y + 92, w - 20, 1, DD)
    for q in range(12): xx = x + 13 + q * 6; t.r(xx, y + 94, 4, 11, 'C89A40'); t.r(xx, y + 94, 1, 11, 'F4D488'); t.r(xx + 3, y + 94, 1, 11, '8A6424')
    t.r(x + 7, y + 88, w - 14, 2, D); [t.r(x + w // 2 - 4 + j, y + 85 + j // 2 if 0 else y + 84 + j, 9 - 2 * j, 1, DD) for j in range(4)]
    return t.a
def baslik(ad):
    w = en(ad) * 4 + 16; t = T(w, 46); q = [5]
    for kat in range(3): # gölge, kenar, renk
        q[0] = 5
        for n, ch in enumerate(ad):
            k = HUE['rbyg'[(n - ad[:n].count(' ')) % 4]]
            if kat == 0: [yaz(lambda u, v: t.r(q[0] + u * 4 + a + 1, 4 + v * 4 + b + 5, 4, 4, '1A0E12'), ch, 0, 0) for a in range(-2, 3) for b in range(-2, 3)]
            elif kat == 1: [yaz(lambda u, v: t.r(q[0] + u * 4 + a, 4 + v * 4 + b, 4, 4, O), ch, 0, 0) for a in range(-2, 3) for b in range(-2, 4)]
            else:
                P = set(); yaz(lambda u, v: P.add((u, v)), ch, 0, 0)
                for u, v in P:
                    for b in range(4): t.r(q[0] + u * 4, 4 + v * 4 + b, 4, 1, mix(k, W, max(0, .5 - (v * 4 + b) * .02)) if v < 6 else mix(k, K, .06 * (v - 5)))
                    if (u, v - 1) not in P: t.r(q[0] + u * 4, 4 + v * 4, 4, 1, mix(k, W, .75))
                    if (u, v + 1) not in P: t.r(q[0] + u * 4, 7 + v * 4, 4, 1, mix(k, K, .3))
            q[0] += (en(ch) + 1) * 4
    return w, t.a
if __name__ == '__main__':
    R = 'Assets/Resources/'; M = masa(); A, B, hep = konsol(); png(R + 'MenuTable.png', 480, 270, M.a); png(R + 'MenuConsole.png', 960, 90, {**A, **{(x + 480, y): v for (x, y), v in B.items()}})
    KS = [kaset(i) for i in range(4)]; png(R + 'MenuTapes.png', 416, 112, {(x + i * 104, y): v for i, k in enumerate(KS) for (x, y), v in k.items()}); bw, bt = baslik('CHROMA RUSH'); png(R + 'MenuTitle.png', bw, 46, bt)
    if len(sys.argv) > 3: # önizleme, 3 kat
        a = dict(M.a)
        def koy(px, dx, dy):
            for (x, y), v in px.items():
                if v[3] and 0 <= y + dy < 270: a[x + dx, y + dy] = (*(mix(a[x + dx, y + dy][:3], v[:3], v[3] / 255)), 255)
        koy(bt, 240 - bw // 2, 10); koy(A, 0, 186)
        for i, k in enumerate(KS):
            X0, Y0 = 20 + i * 112, 66 - 8 * (i == 0); koy({q: (0, 0, 0, 90) for q in k}, X0 + 5, Y0 + 6 + 5 * (i == 0)); koy(k, X0, Y0); yaz(lambda u, v: a.__setitem__((X0 + 52 - en(('Devam et', 'Yeni oyun', 'Ayarlar', 'Çıkış')[i]) // 2 + u, Y0 + 66 + v), (*X('2C2430'), 255)), ('Devam et', 'Yeni oyun', 'Ayarlar', 'Çıkış')[i], 0, 0)
        koy(B, 0, 186); png(sys.argv[3], 1440, 810, {(x * 3 + i, y * 3 + j): v for (x, y), v in a.items() for i in range(3) for j in range(3)})
