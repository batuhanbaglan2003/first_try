# Açılış, ev önü (5d): akşamüstü, gerçek dünya. python Tools/aseprite/task_5d/esya/ev_onu.py → docs/mockups/5d/acilis/ev_onu.png
import math, os, random, sys
import tv2
from tv2 import C, X, png
from kose import board, WD, O
W, H, UP = 400, 270, 14 # UP: bütün çizim bu kadar aşağıda, üstte gök kalır
OUT = 'docs/mockups/5d/acilis/'
EM = set() # kendi ışığı olan pikseller: akşam karartmaz
BAY = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
bay = lambda x, y: (BAY[y % 4][x % 4] + .5) / 16
class CC(C): # üstüne çizilen piksel ışık kaynağı olmaktan çıkar
    def p(s, x, y, c): super().p(x, y + UP, c); EM.discard((int(x), int(y) + UP))
    def mix(s, x, y, c, a): super().mix(x, y + UP, c, a)
    def mul(s, x, y, k): super().mul(x, y + UP, k)
def canvas(): tv2.W, tv2.H = W, H; return CC()
def em(c, x, y, w, h, k):
    for j in range(h):
        for i in range(w): c.p(x + i, y + j, k); EM.add((x + i, y + j + UP))
def box(c, x, y, w, h, k, hi=None, lo=None):
    c.r(x - 1, y - 1, w + 2, h + 2, O); c.r(x, y, w, h, k)
    if hi: c.r(x, y, w, 1, hi); c.r(x, y, 1, h, hi)
    if lo: c.r(x, y + h - 1, w, 1, lo); c.r(x + w - 1, y, 1, h, lo)
def shadow(c, cx, cy, rx, ry, a=.42):
    for j in range(-ry, ry + 1):
        for i in range(-rx, rx + 1):
            q = (i / rx) ** 2 + (j / ry) ** 2
            if q <= 1: c.mix(cx + i, cy + j, '1E1634', a if q < .62 else a * .5)
# ---- gök: bantlar arası noktalı geçiş, ince bulutlar, uzak mahalle
SKY = ['4A4C78', '5E5482', '7A5C84', '9A6680', 'BC7672', 'D88C66', 'E8A868', 'F2C27C']
def sky(c):
    for y in range(-UP, 126):
        t = min(len(SKY) - 1.01, (y + UP) / 122 * (len(SKY) - 1))
        for x in range(W):
            n = int(t); f = t - n; c.p(x, y, SKY[n + (1 if (f - .5) * 2.2 + .5 > bay(x, y) else 0)]); EM.add((x, y + UP))
    rnd = random.Random(3)
    for x, y, l, k in ((18, 17, 58, 'C98488'), (30, 21, 72, 'E8A07C'), (312, 11, 60, 'A8708A'), (322, 15, 70, 'D89080'), (0, 40, 46, 'F0B47C'), (344, 36, 56, 'F0B47C')):
        for i in range(l):
            e = min(i, l - 1 - i); h = 1 if e < 7 else 2 if e < 16 else 3
            c.r(x + i, y - h + 1, 1, h, k); [EM.add((x + i, y - j + UP)) for j in range(h)]
    for x, y in ((14, 6), (66, 9), (334, 5), (384, 20), (92, 3), (366, 8)): em(c, x, y, 1, 1, 'E8E0F0')
    for x, w, h, k in ((-6, 44, 26, 0), (34, 34, 36, 1), (312, 40, 34, 1), (350, 56, 27, 0)): # uzak evler, silüet
        b = 118; a = '54466E' if k else '463C62'; c.r(x, b - h, w, h, a)
        for j in range(11): c.r(x - 3 + j * w // 24, b - h - 1 - j, w + 6 - 2 * (j * w // 24), 1, '3C3458' if k else '342E50')
        for q in ((6, 9), (w - 12, 9), (6, 21)):
            if rnd.random() < .7: em(c, x + q[0], b - h + q[1] - 4, 4, 5, 'F0B860')
# ---- çatı: sıra sıra kiremit
def roof(c, x0, x1, y0, y1, seed=2):
    rnd = random.Random(seed); T = [('A85A48', 'C87A5C', '7C3E3C'), ('9C5044', 'BC6E56', '743A3A'), ('B2644C', 'D48662', '844440')]; tones = {}
    for y in range(y0, y1):
        k = (y - y0) / (y1 - y0); a, b = round(x0 + 22 * (1 - k)), round(x1 - 22 * (1 - k)); n, j = divmod(y - y0, 6)
        for x in range(a, b):
            i = (x + (4 if n % 2 else 0)) % 8; m = (x + (4 if n % 2 else 0)) // 8; t = tones.setdefault((n, m), rnd.choice(T))
            v = t[0]
            if j == 0: v = t[2]
            elif j == 1: v = t[1] if 1 <= i <= 5 else t[0]
            if i == 7 or (j == 5 and i in (0, 6)): v = t[2]
            c.p(x, y, v)
        c.p(a - 1, y, O); c.p(a - 2, y, O); c.p(b, y, O); c.p(b + 1, y, O)
    box(c, x0 + 20, y0 - 3, x1 - x0 - 40, 4, '8C4840', 'C87A5C', '6A3436'); [c.r(x, y0 - 3, 1, 4, '6A3436') for x in range(x0 + 30, x1 - 24, 10)] # mahya
    box(c, x0 - 4, y1, x1 - x0 + 8, 4, 'D8CDB8', 'F0E8D4', '9A8E88') # oluk
    for x in range(x0 - 4, x1 + 4):
        for j in range(7): c.mix(x, y1 + 5 + j, '1E1634', .5 - j * .06)
# ---- duvar: sıva, dipte taş, köşede ahşap
def wall(c, x0, x1, y0, y1):
    rnd = random.Random(8); c.r(x0 - 1, y0, x1 - x0 + 2, y1 - y0 + 1, O); c.r(x0, y0, x1 - x0, y1 - y0, 'D2BE9C')
    for _ in range(34): # sıva dalgası: kısa yatay izler
        x, y, l = rnd.randrange(x0 + 8, x1 - 20), rnd.randrange(y0 + 6, y1 - 16), rnd.randrange(4, 11); k = rnd.choice(('DECCAC', 'C4AE8E')); c.r(x, y, l, 1, k); c.r(x + 2, y + 1, l - 3, 1, k)
    y = y1 - 13; c.r(x0, y - 1, x1 - x0, 1, 'EADCC0')
    for n in range(2):
        x = x0 - (5 if n else 0)
        while x < x1:
            w = rnd.choice((9, 11, 13)); a, b = max(x, x0), min(x + w, x1); k = rnd.choice(('8E8288', '9A8C8C', '847880'))
            if b > a: c.r(a, y + n * 7, b - a, 6, k); c.r(a, y + n * 7, b - a, 1, 'B4A6A0'); c.r(b - 1, y + n * 7, 1, 6, '5C5264'); 
            x += w
        c.r(x0, y + n * 7 + 6, x1 - x0, 1, '5C5264')
    for x in (x0, x1 - 7): board(c, x, y0, 7, y1 - y0, 'b', 5); c.r(x, y0, 1, y1 - y0, WD['hi']); c.r(x + (7 if x == x0 else -1), y0, 1, y1 - y0, O)
def window(c, m, y): # 34x36, içeride sıcak ışık, perdeler çocuğun odasındaki gibi
    x = m - 17
    for s in (-1, 1): # kepenk
        a = x - 13 if s < 0 else x + 36; box(c, a, y, 11, 36, '4E6E70', '7C9C98', '36504E'); [c.r(a + 2, y + 3 + j * 3, 7, 1, '36504E' if j != 5 else '4E6E70') for j in range(11)]; [c.r(a + 2, y + 4 + j * 3, 7, 1, '6A8C8A') for j in range(10) if j not in (4, 5)]
    box(c, x, y, 34, 36, 'E8DCC4', 'FFF6E0', 'A89C94')
    for j in range(30):
        for i in range(28):
            k = 1 - math.hypot((i - 14) / 20, (j - 8) / 26); em(c, x + 3 + i, y + 3 + j, 1, 1, 'FFE6A0' if k + bay(i, j) * .3 > .82 else 'F8C870' if k + bay(i, j) * .3 > .45 else 'E8A050')
    for j in range(30): # toplanmış perde
        w = 9 - (j // 4 if j < 18 else 4 - (j - 18) // 6)
        for s in range(w):
            k = 'C26A54' if s % 3 == 1 else 'A04E48' if s % 3 else '84403E'; em(c, x + 3 + s, y + 3 + j, 1, 1, k); em(c, x + 30 - s, y + 3 + j, 1, 1, k)
    em(c, x + 3, y + 3, 28, 2, '84403E')
    c.r(x + 16, y + 2, 2, 32, 'E8DCC4'); c.r(x + 2, y + 17, 30, 2, 'E8DCC4')
    b = y + 38; box(c, x - 3, b, 40, 8, WD['a'], WD['hi'], WD['c']); rnd = random.Random(m) # çiçeklik
    for i in range(0, 38, 2): c.r(x - 2 + i, b - 3 - rnd.randrange(3), 3, 5, rnd.choice(('4C7650', '5E8C58', '3A5E46')))
    for i in range(0, 38, 5): k = rnd.choice((('E07868', 'F8B098'), ('F0C868', 'FFF0B0'), ('E8E0F0', 'FFFFFF'))); q = b - 5 - rnd.randrange(3); c.r(x - 1 + i, q, 3, 3, k[0]); c.p(x + i, q, k[1]); c.p(x + i, q + 1, 'C88830')
DX, DB = 200, 134 # kapının ortası ve eşik satırı
def door(c, op=0): # 32x54 ahşap kapı, içeriden açılır; op 0-3
    x, y = DX - 16, DB - 54
    box(c, x - 4, y - 4, 40, 58, 'E8DCC4', 'FFF6E0', 'A89C94'); c.r(x - 1, y - 1, 34, 55, O)
    if op: # içeride antre: sıcak ışık
        for j in range(54):
            for i in range(32): em(c, x + i, y + j, 1, 1, 'FFDC94' if j < 36 and abs(i - 16) < 11 - bay(i, j) * 4 else 'E8A85C' if j < 38 else 'B8784C')
        em(c, x, y + 38, 32, 1, '8A5840')
    w = [32, 24, 14, 6][op]
    c.r(x, y, w + (1 if op else 0), 54, O); c.r(x, y, w, 54, '6E3E3A'); c.r(x, y, w, 1, 'A8685A'); c.r(x, y, 1, 54, 'A8685A'); c.r(x + w - 1, y, 1, 54, '4A282C')
    if op < 2:
        k = w / 32
        for a, b, u, v in ((4, 22, 10, 12), (18, 22, 10, 12), (4, 38, 10, 12), (18, 38, 10, 12)): p = x + round(a * k); q = max(2, round(u * k)); c.r(p, y + b, q, v, '4A282C'); c.r(p + 1, y + b + 1, q - 1, v - 1, '7E4A42'); c.r(p + 1, y + b + 1, q - 1, 1, '5A3234')
        for j in range(14): # yarım daire cam
            h = 14 - j; n = round(math.sqrt(max(0, 196 - (14 - j) ** 2)) * k * .86)
            m = x + round(16 * k); c.r(m - n - 1, y + 4 + j, 2 * n + 2, 1, O); em(c, m - n, y + 4 + j, 2 * n, 1, 'F8C870' if j > 5 else 'FFE6A0')
        c.r(x + round(16 * k) - 1, y + 4, 2, 15, '6E3E3A'); c.r(x + round(3 * k), y + 18, round(26 * k), 1, O)
        c.r(x + w - 5, y + 34, 3, 4, O); c.r(x + w - 5, y + 34, 2, 3, 'E8C060')
def porch(c): # sundurma ve basamak
    x = DX
    for s in (-1, 1): # payandalar
        for j in range(12): c.r(x + s * (22 + j // 2) - 2, 74 + 11 - j, 4, 1, O); c.r(x + s * (22 + j // 2) - 1, 74 + 11 - j, 2, 1, WD['a'])
    for j in range(10): # küçük eğik çatı
        w = 24 + j; c.r(x - w - 1, 63 + j, 2 * w + 2, 1, O)
        for i in range(-w, w): n = (i + (4 if j // 4 % 2 else 0)) % 8; c.p(x + i, 63 + j, '743A3A' if n == 7 or j % 4 == 0 else 'C87A5C' if j % 4 == 1 and n < 5 else 'A85A48')
    box(c, x - 35, 73, 70, 3, 'E8DCC4', 'FFF6E0', 'A89C94')
    for i in range(-20, 20): [c.mix(x + i, 77 + j, '1E1634', .4 - j * .06) for j in range(6)]
def steps(c):
    for n, (w, y) in enumerate(((27, DB), (32, DB + 7))): box(c, DX - w, y, 2 * w, 6, 'A89A9A', 'D0C2B4', '6E6274'); c.r(DX - w, y + 3, 2 * w, 3, '8A7C84'); c.r(DX - w, y + 5, 2 * w, 1, '6E6274')
    c.r(DX - 13, DB, 26, 3, '7A5040'); c.r(DX - 13, DB, 26, 1, '9A6A50') # paspas
def lampw(c, x, y): # kapı lambası
    c.r(x - 1, y - 3, 3, 3, O); c.r(x - 4, y, 9, 11, O); em(c, x - 3, y + 2, 7, 7, 'FFE9A8'); em(c, x - 1, y + 3, 3, 5, 'FFFBE0'); c.r(x - 3, y + 1, 7, 1, '5A5268'); c.r(x - 3, y + 9, 7, 1, '5A5268')
def chimney(c, x, b): box(c, x, b - 24, 17, 24, '9A5A4E', 'BC7A66', '6E3C40'); [c.r(x, b - 20 + j * 5, 17, 1, '6E3C40') for j in range(4)]; [c.r(x + (4 if j % 2 else 10), b - 20 + j * 5, 1, 5, '6E3C40') for j in range(4)]; box(c, x - 2, b - 28, 21, 4, 'C8B8A8', 'E8DCC8', '8A7C80')
def antenna(c, x, b): # TV anteni: sinyal buradan gelir
    c.r(x, b - 26, 2, 26, '3A3448'); c.r(x, b - 26, 1, 26, '6A6480')
    for y, w in ((25, 13), (20, 10), (15, 7)): c.r(x - w, b - y, 2 * w + 2, 1, '3A3448'); [c.r(a, b - y - 2, 1, 5, '3A3448') for a in (x - w, x - w // 2, x + w // 2 + 1, x + w + 1)]
# ---- bitkiler
def clump(c, x, y, k, rnd): # küçük yaprak öbeği: üstü ışıklı
    d, m, l, hi = k
    for j, (a, b) in enumerate(((1, 3), (0, 5), (0, 6), (0, 5), (1, 4))): c.r(x + a - 3, y + j - 2, b, 1, (hi if rnd.random() < .5 else l) if j == 0 else l if j == 1 else m if j < 4 else d)
def foliage(c, cx, cy, rx, ry, k, seed, n=150):
    rnd = random.Random(seed); P = []
    for j in range(-ry, ry + 1):
        for i in range(-rx, rx + 1):
            if (i / rx) ** 2 + (j / ry) ** 2 <= 1: c.p(cx + i, cy + j, k[0])
    for _ in range(n):
        a, r = rnd.random() * 6.283, math.sqrt(rnd.random()) * .98; P.append((round(cy + math.sin(a) * r * ry), round(cx + math.cos(a) * r * rx)))
    for y, x in sorted(P):
        q = (x - cx) / rx * .5 + (y - cy) / ry + rnd.random() * .5 - .2 # ışık sol üstten
        s = k[2:6] if q < -.45 else k[1:5] if q < .2 else k[0:4]; clump(c, x, y, s, rnd)
GR = ['1E3A3C', '2C5046', '3E6A4C', '567E50', '7A9A58', 'A8B868']
def edge(c, before): # yeni çizilenlerin dış konturu
    new = [q for q in c.d if c.d[q] is not before.get(q)]; s = set(new)
    for x, y in new:
        y -= UP
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + u, y + v + UP) not in s: c.p(x + u, y + v, '16242C')
def tree(c, x, b):
    shadow(c, x + 6, b, 34, 7, .4)
    c.r(x - 7, b - 46, 14, 46, O); board(c, x - 6, b - 46, 12, 46, 'c', 9)
    for j in range(46): c.p(x - 6, b - 46 + j, WD['a']); c.p(x - 5, b - 46 + j, WD['b']); c.r(x + 3, b - 46 + j, 3, 1, WD['d'])
    for s in (-1, 1): [c.r(x + s * (6 + j) - 1, b - 4 + j, 3, 4 - j, WD['c'] if s < 0 else WD['d']) for j in range(4)]
    old = dict(c.d)
    for a, e, rx, ry, n in ((-20, -58, 22, 17, 90), (20, -60, 23, 18, 95), (0, -80, 27, 20, 130), (-2, -54, 24, 15, 95)): foliage(c, x + a, b + e, rx, ry, GR, a + 50, n)
    edge(c, old)
def bush(c, x, b, rx, ry, seed, fl=None):
    shadow(c, x + 2, b, rx + 3, 4, .4); old = dict(c.d); foliage(c, x, b - ry + 2, rx, ry, GR, seed, rx * ry // 4); edge(c, old); rnd = random.Random(seed)
    if fl:
        for _ in range(rx // 2): a, e = x + rnd.randrange(-rx + 4, rx - 4), b - rnd.randrange(4, 2 * ry - 3); c.r(a, e, 2, 2, fl[0]); c.p(a, e, fl[1])
# ---- yer
G_ = ['4A6A48', '547650', '5E8054', '6E8E58']
def lawn(c, y0, y1):
    rnd = random.Random(12); f = lambda x, y: math.sin(x * .045 + 1) + math.sin(y * .11 + x * .02) + math.sin((x + y) * .07)
    for y in range(y0, y1):
        for x in range(W): t = (f(x, y) + 3) / 6 * 2.4; n = int(t); c.p(x, y, G_[min(2, n + (1 if t - n > bay(x, y) else 0))])
    for _ in range(330):
        x, y = rnd.randrange(W), rnd.randrange(y0 + 3, y1 - 1); k = rnd.random(); c.p(x, y, '3C5A42'); c.p(x - 1, y - 1, G_[3]); c.p(x + 1, y - 1, G_[3])
        if k < .4: c.p(x, y - 2, '8AA662')
    for _ in range(16): # papatya
        x, y = rnd.randrange(W), rnd.randrange(y0 + 14, y1 - 4); c.r(x - 1, y, 3, 1, 'F0E8E0'); c.r(x, y - 1, 1, 3, 'F0E8E0'); c.p(x, y, 'E8B850')
def path(c, y0, y1): # yassı taşlar
    rnd = random.Random(6); y = y0; n = 0
    while y < y1:
        h = 8; x = DX - 17 + rnd.randrange(-1, 2)
        for w in ((20, 13) if n % 2 else (13, 20)):
            k = rnd.choice(('A4968E', 'B0A298', '988A88')); c.r(x, y, w, h - 1, '3C5A42')
            for j in range(h - 1): q = 1 if j in (0, h - 2) else 0; c.r(x + q, y + j, w - 1 - 2 * q, 1, k if 0 < j < h - 2 else 'CCBEAC' if j == 0 else '746878')
            if rnd.random() < .5: c.r(x + 4, y + 3, 4, 1, '8A7C80'); c.p(x + 8, y + 4, '8A7C80')
            x += w + 1
        y += h; n += 1
def fence(c, y): # beyaz çit, kapısı yolda açık
    for x in range(-2, W, 9):
        if DX - 25 < x < DX + 20: continue
        post = x in ()
        c.r(x, y - 19, 7, 20, O); c.r(x + 1, y - 20, 5, 1, O); c.r(x + 2, y - 21, 3, 1, O); c.r(x + 1, y - 18, 5, 18, 'D8D0CC'); c.r(x + 2, y - 19, 3, 1, 'F4ECE4'); c.p(x + 3, y - 20, 'F4ECE4'); c.r(x + 1, y - 18, 1, 18, 'F4ECE4'); c.r(x + 5, y - 18, 1, 18, 'A098A8')
    for a, b in ((-2, DX - 22), (DX + 24, W)):
        for e in (14, 6): c.r(a, y - e - 1, b - a, 5, O); c.r(a, y - e, b - a, 3, 'D8D0CC'); c.r(a, y - e, b - a, 1, 'F4ECE4'); c.r(a, y - e + 2, b - a, 1, 'A098A8')
    for x in (DX - 28, DX + 22): box(c, x, y - 24, 7, 25, 'D8D0CC', 'F4ECE4', 'A098A8'); box(c, x - 1, y - 27, 9, 3, 'F4ECE4', 'FFFFFF', 'A098A8')
    for x in range(-4, W):
        if not DX - 20 < x < DX + 20: [c.mix(x, y + 1 + j, '1E1634', .45 - j * .1) for j in range(4)]
def mailbox(c, x, b): # posta kutusu, bayrağı kalkık
    shadow(c, x + 1, b, 8, 2); c.r(x - 2, b - 22, 5, 22, O); c.r(x - 1, b - 22, 3, 21, WD['b']); c.r(x - 1, b - 22, 1, 21, WD['hi'])
    box(c, x - 8, b - 32, 17, 11, '5A7C98', '8CACC0', '3E5870'); c.p(x - 8, b - 32, O); c.p(x + 8, b - 32, O); c.r(x - 5, b - 28, 7, 1, '3E5870'); c.r(x + 10, b - 37, 1, 9, O); c.r(x + 11, b - 37, 4, 4, 'C85A4C')
def street(c, y):
    rnd = random.Random(4)
    c.r(0, y, W, 18, '9C909C'); c.r(0, y, W, 1, 'C4B6B4')
    for x in range(-10, W, 26): c.r(x, y, 1, 18, '766A80'); c.r(x + 1, y, 1, 18, 'B0A2A8')
    for _ in range(40): c.r(rnd.randrange(W), rnd.randrange(y + 2, y + 15), rnd.choice((1, 2, 3)), 1, rnd.choice(('8C808E', 'AA9CA4')))
    c.r(0, y + 14, W, 4, 'B8AAAC'); c.r(0, y + 14, W, 1, 'D4C6C0'); c.r(0, y + 18, W, 3, '6A5E74'); c.r(0, y + 21, W, 1, O)
    c.r(0, y + 22, W, H - UP - y - 22, '504A60'); [c.r(rnd.randrange(W), rnd.randrange(y + 23, H - UP), rnd.choice((1, 2, 2, 4)), 1, rnd.choice(('5A546A', '484258', '605A70'))) for _ in range(230)]
    for j in range(5): [c.mix(x, y + 22 + j, '1E1634', .4 - j * .08) for x in range(W)]
    for x in range(8, W, 48): c.r(x, y + 45, 26, 3, 'C8BCAC'); c.r(x, y + 45, 26, 1, 'E0D4C0'); c.r(x + 7, y + 46, 3, 1, '8A8090'); c.r(x + 17, y + 47, 5, 1, '8A8090')
def streetlamp(c, x, b):
    shadow(c, x, b, 7, 2); c.r(x - 2, b - 96, 5, 96, O); c.r(x - 1, b - 96, 3, 95, '4A4660'); c.r(x - 1, b - 96, 1, 95, '78748E'); c.r(x - 4, b - 7, 9, 7, O); c.r(x - 3, b - 6, 7, 5, '4A4660'); c.r(x - 3, b - 6, 7, 1, '78748E')
    c.r(x - 22, b - 98, 24, 4, O); c.r(x - 21, b - 97, 22, 2, '5C5874'); c.r(x - 27, b - 100, 15, 8, O); c.r(x - 26, b - 99, 13, 4, '5C5874'); em(c, x - 25, b - 95, 11, 3, 'FFF2C0')
def bike(c, x, b): # çocuğun bisikleti, duvara dayalı
    shadow(c, x + 17, b, 21, 3)
    for m in (x + 7, x + 28):
        for a in range(48): t = a * math.pi / 24; c.p(round(m + 7 * math.cos(t)), round(b - 8 + 7 * math.sin(t)), '1E1A28')
        for a in range(40): t = a * math.pi / 20; c.p(round(m + 6 * math.cos(t)), round(b - 8 + 6 * math.sin(t)), '8A8698')
        c.r(m - 1, b - 9, 2, 2, 'D8D0CC')
    def ln(x0, y0, x1, y1, k, w=2):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1): c.r(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), w, 2, k)
    for k, d in ((O, 1), ('D8804A', 0)):
        for l in ((7, 9, 13, 20), (13, 19, 25, 19), (17, 8, 25, 18), (12, 20, 17, 8), (7, 8, 17, 8), (25, 21, 28, 9)): ln(x + l[0] + d, b - l[1] + d, x + l[2] + d, b - l[3] + d, k)
    c.r(x + 8, b - 25, 9, 3, O); c.r(x + 9, b - 25, 7, 2, '4A3440'); c.r(x + 23, b - 28, 3, 8, O); c.r(x + 22, b - 29, 8, 3, O); c.r(x + 23, b - 28, 6, 1, 'C8C0D0')
def bed(c, x, b, w, seed): # duvar dibi çiçek tarhı
    rnd = random.Random(seed); c.r(x - 1, b - 5, w + 2, 6, O); c.r(x, b - 4, w, 4, '5A4038')
    for i in range(0, w - 3, 4): c.r(x + i + 1, b - 1, 3, 2, 'B0A29A'); c.p(x + i + 1, b - 1, 'D0C2B4')
    for i in range(1, w - 3, 3): h = rnd.randrange(5, 11); c.r(x + i, b - 3 - h, 3, h, rnd.choice(('4C7650', '3A5E46', '5E8C58'))); c.p(x + i, b - 3 - h, '7A9A58')
    for i in range(2, w - 3, 6): k = rnd.choice((('E07868', 'F8B098'), ('F0C868', 'FFF0B0'), ('B888C8', 'E0C0E8'))); e = b - 9 - rnd.randrange(4); c.r(x + i, e, 3, 3, k[0]); c.p(x + i, e, k[1]); c.p(x + i + 1, e + 1, 'FFF0B0')
YF, YS = 194, 196 # çitin tabanı, kaldırım
def scene(op=0):
    EM.clear(); c = canvas(); sky(c)
    for x, r, s in ((8, 22, 1), (52, 18, 2), (330, 19, 3), (366, 21, 4), (398, 18, 5)): old = dict(c.d); foliage(c, x, 122, r, 15, ['24304A', '2C3C50', '385056', '46645A', '5A7A5C', '7A8E60'], s, 70); edge(c, old)
    lawn(c, 124, YS); path(c, 148, YS)
    antenna(c, 146, 24); chimney(c, 246, 34); roof(c, 90, 310, 18, 60); wall(c, 98, 302, 65, DB)
    window(c, 138, 80); window(c, 262, 80); bed(c, 107, DB + 5, 60, 1); bed(c, 235, DB + 5, 26, 2)
    door(c, op); porch(c); lampw(c, 228, 88); box(c, 171, 92, 9, 7, '3E5C8C', '6A8CB8', '2A4068'); c.r(173, 94, 5, 3, 'F0E8E0'); c.r(174, 104, 4, 6, O); c.r(175, 105, 2, 2, 'F0D898'); c.r(175, 108, 2, 1, '8A7C80') # numara, zil
    for i in range(98, 306): [c.mix(i, DB + 6 + j, '1E1634', .34 - j * .06) for j in range(5) if not DX - 33 < i < DX + 33]
    steps(c); bike(c, 262, DB + 9)
    tree(c, 44, 176); bush(c, 352, 168, 20, 11, 6, ('E8E0F0', 'FFFFFF')); bush(c, 378, 176, 17, 10, 7, ('E8E0F0', 'FFFFFF')); bush(c, 92, 158, 11, 7, 9)
    street(c, YS + 1); fence(c, YF); mailbox(c, 242, YF + 7); streetlamp(c, 352, YS + 14)
    return c
AMB = (.80, .72, .88)
LAMPS = [(228, 100, 62, 56, (.72, .44, .14)), (138, 116, 54, 46, (.50, .30, .10)), (262, 116, 54, 46, (.50, .30, .10)), (333, 190, 66, 36, (.56, .44, .20)), (200, 160, 40, 34, (.26, .16, .05))]
def lit(c, op=0, extra=()):
    L = LAMPS + list(extra) + ([(200, 150, 40, 36, (.7, .42, .14))] if op else [])
    px = [[(0, 0, 0)] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            v = c.d.get((x, y), (0, 0, 0))
            if (x, y) in EM: px[y][x] = v; continue
            r, g, b = AMB
            for a, e, rx, ry, k in L if y > 78 else (): # çatıya vurmaz
                q = math.hypot((x - a) / rx, (y - UP - e) / ry)
                if q < 1: t = (1 - q) * 5; t = (int(t) + (1 if t % 1 > bay(x, y) else 0)) / 5; r += k[0] * t; g += k[1] * t; b += k[2] * t
            px[y][x] = (min(255, v[0] * r), min(255, v[1] * g), min(255, v[2] * b))
    return px
def big(px, path, k): png(path, [[p for p in r for _ in range(k)] for r in px for _ in range(k)])
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); big(lit(scene()), OUT + 'ev_onu.png', 3)
