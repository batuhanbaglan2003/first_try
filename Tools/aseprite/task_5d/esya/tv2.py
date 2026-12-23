# TV, ikinci tur: oyunun CRT kasasından (task_m_tv_b2 PAL_B1) türeyen, ayrıntılı üç aday.
# Proje klasöründen: python Tools/aseprite/task_5d/esya/tv2.py
import math, random
from ortak import X, png, kid
W, H = 72, 64
class C:
    def __init__(s): s.d = {}
    def p(s, x, y, c):
        if 0 <= x < W and 0 <= y < H: s.d[int(x), int(y)] = X(c) if isinstance(c, str) else tuple(c)
    def r(s, x, y, w, h, c):
        for j in range(h):
            for i in range(w): s.p(x + i, y + j, c)
    def mul(s, x, y, k):
        if (x, y) in s.d: s.d[x, y] = tuple(min(255, max(0, v * k)) for v in s.d[x, y])
    def mix(s, x, y, c, a):
        if (x, y) in s.d: s.d[x, y] = tuple(u * (1 - a) + v * a for u, v in zip(s.d[x, y], X(c)))
# kasa tonları: oyundakiyle aynı ailede, oda ışığında okunsun diye bir tık açık
ANT = dict(o='0C0D12', hi='7A8096', a='565B6D', b='434757', c='343744', d='262832', e='191A21')
WOOD = dict(o='140C0C', hi='A97348', a='85532F', b='6E4226', c='57321E', d='412417', e='2A1711')
def grain(c, x, y, w, h, m, seed): # ahşap damarı: uzun, kesik, birbirine paralel çizgiler
    rnd = random.Random(seed)
    for j in range(h):
        i = -rnd.randrange(8)
        while i < w:
            L = rnd.randrange(7, 20); t = rnd.choice(['a', 'b', 'b', 'c', 'b'])
            for k in range(L):
                if 0 <= i + k < w: c.p(x + i + k, y + j, m[t])
            i += L
def glass(c, x, y, w, h, on, seed=0):
    cx, cy = x + (w - 1) / 2, y + (h - 1) / 2; rnd = random.Random(seed + 7); sh = {}
    for j in range(h):
        for i in range(w):
            u, v = (x + i - cx) / (w / 2), (y + j - cy) / (h / 2); q = abs(u) ** 5 + abs(v) ** 5
            if q > 1: c.p(x + i, y + j, '08090D'); continue
            r = u * u + v * v
            if on:
                t = rnd.random(); b = (j + seed * 9) % h
                g = 150 + 90 * (t - .5) * 2 if t < .8 else 245
                if b < 4: g += 45
                g *= (1.08 - .42 * r) * (.86 if j % 2 else 1); c.p(x + i, y + j, (min(255, g * .82), min(255, g * .93), min(255, g * 1.1)))
            else:
                k = 1.25 - .5 * r - .22 * (u + v); k = math.floor(k * 6) / 6; c.p(x + i, y + j, tuple(v_ * k for v_ in (30, 38, 46)))
            sh[x + i, y + j] = q
    if not on: # karşı pencerenin camdaki yansıması, bombeye uyup eğilir
        for j in range(h - 9): # iki eğik ışık şeridi, aşağı doğru söner
            for i in range(9):
                if i in (5, 6): continue
                X_, Y_ = x + w // 4 + 2 + i - j * 2 // 3, y + 3 + j
                if (X_, Y_) in sh and sh[X_, Y_] < .7: c.mix(X_, Y_, 'A9C2CE', max(0, (.34 if i < 5 else .22) - (j // 3) * .045))
        for i in range(w // 2): 
            P_ = (x + w - 6 - i, y + h - 4 + (1 if 3 < i < w // 2 - 3 else 0))
            if P_ in sh: c.mix(*P_, '8FA6B4', .28)
    for (a, b), q in sh.items():
        if q > .72: c.mul(a, b, .62)
def bezel(c, x, y, w, h, m): # kademeli derin çerçeve: üst sol gölgede, alt sağ ışık alır
    for k, (t, l) in enumerate((('d', 'hi'), ('e', 'a'), ('o', 'd'))):
        X0, Y0, w0, h0 = x + k, y + k, w - 2 * k, h - 2 * k
        for i in range(w0): c.p(X0 + i, Y0, m[t]); c.p(X0 + i, Y0 + h0 - 1, m[l])
        for j in range(1, h0 - 1): c.p(X0, Y0 + j, m[t]); c.p(X0 + w0 - 1, Y0 + j, m[l] if k else m['b'])
    c.r(x + 3, y + 3, w - 6, h - 6, '08090D')
def screw(c, x, y, m): c.r(x, y, 2, 2, m['hi']); c.p(x + 1, y + 1, m['e']); c.p(x, y + 1, m['c']); c.p(x + 1, y, m['a'])
def shell(c, x, y, w, h, top, m, wood=False): # üst yüzü arkaya daralan tüplü kasa
    for j in range(top): # üst yüz: en arkada tüpün kamburu
        k = (top - 1 - j) * 3 // 4; f = 1.12 - .035 * (top - j)
        for i in range(k, w - k): c.p(x + i, y - top + j, m['a']); c.mul(x + i, y - top + j, f)
        c.p(x + k - 1, y - top + j, m['o']); c.p(x + w - k, y - top + j, m['o'])
    if wood:
        for j in range(top):
            k = (top - 1 - j) * 3 // 4; rnd = random.Random(j); i = k
            while i < w - k:
                L = rnd.randrange(6, 17); t = rnd.choice(['hi', 'a', 'a', 'b'])
                for q in range(i, min(i + L, w - k)): c.p(x + q, y - top + j, m[t]); c.mul(x + q, y - top + j, .95)
                i += L
    k = (top - 1) * 3 // 4; c.r(x + k, y - top - 1, w - 2 * k, 1, m['o'])
    for j in range(2): # havalandırma yarıkları
        for i in range(7): c.r(x + w // 2 - 20 + i * 6, y - top + 2 + j * 2, 4, 1, m['e'])
    c.r(x - 1, y, 1, h - 1, m['o']); c.r(x + w, y, 1, h - 1, m['o']); c.r(x, y + h, w, 1, m['o']); c.r(x + 1, y, w - 2, h, m['b'])
    if wood: grain(c, x, y, w, h, m, 5)
    else: c.r(x, y, w, h, m['b'])
    c.r(x, y, w, 1, m['hi']); c.r(x, y + 1, w, 1, m['a']); c.r(x, y + 1, 1, h - 2, m['a']); c.r(x + w - 2, y + 2, 2, h - 2, m['c']); c.r(x + w - 1, y + 2, 1, h - 2, m['d']); c.r(x, y + h - 2, w, 1, m['c']); c.r(x, y + h - 1, w, 1, m['d'])
    c.p(x, y + h - 1, m['o']); c.p(x + w - 1, y + h - 1, m['o'])
def feet(c, x, y, w, m):
    for a in (x + 5, x + w - 13): c.r(a, y, 8, 2, m['o']); c.r(a + 1, y, 6, 1, m['e'])
def antenna(c, x, y): # teleskopik: kalın alt parça, ince üst parça; düz uçlu
    c.r(x - 6, y - 2, 13, 3, '0C0D12'); c.r(x - 5, y - 2, 11, 1, '565B6D'); c.r(x - 5, y - 1, 11, 1, '343744')
    for s_, n, sl in ((1, 15, 1.35), (-1, 10, 1.9)):
        for i in range(n):
            X_ = int(x + s_ * (2 + i * sl)); Y_ = y - 3 - i
            for q in range(2): c.p(X_ + q * s_, Y_, 'C4CAD8' if q == 0 else '7A8096')
            if i in (5, 10): c.p(X_, Y_, 'F0F2F8')
def gauge(c, x, y, on): # ibreli gösterge (oyun panelindeki can ibresi)
    c.r(x, y, 13, 8, '0C0D12'); c.r(x + 1, y + 1, 11, 6, 'D8CFB4' if on else '8E8874'); c.r(x + 1, y + 1, 11, 1, '6A6656')
    for a, b in ((2, 4), (3, 3), (5, 2), (7, 2)): c.p(x + a, y + b, '3A3834')
    c.p(x + 9, y + 3, 'B4483C'); c.p(x + 10, y + 4, 'B4483C')
    for a, b in (((6, 6), (7, 5), (8, 4)) if on else ((6, 6), (5, 5), (4, 5))): c.p(x + a, y + b, '1A1816')
def keys(c, x, y, m, n=5, act=1): # kanal tuşları; biri basılı
    c.r(x, y, n * 5 + 1, 8, m['o'])
    for i in range(n):
        a = x + 1 + i * 5; dn = i == act
        c.r(a, y + 1 + dn, 4, 6 - dn, 'B9B6A8' if dn else '8D909C'); c.r(a, y + 1 + dn, 4, 1, 'ECE8D8' if dn else 'BCC0CC'); c.r(a, y + 6, 4, 1, '5C5F6C'); c.r(a + 1, y + 4, 2, 1, '3A3C46')
def led(c, x, y, on): c.r(x, y, 3, 3, '0C0D12'); c.p(x + 1, y + 1, '7CF0A0' if on else '2E4A38')
def badge(c, x, y): c.r(x, y, 9, 2, '70768A'); c.r(x, y, 9, 1, 'B4BAC8'); c.p(x + 2, y + 1, '343744'); c.p(x + 4, y + 1, '343744'); c.p(x + 6, y + 1, '343744')
def knob(c, x, y, a): # tırtıklı döner düğme, işaret çizgisiyle
    for j in range(8):
        for i in range(8):
            r = math.hypot(i - 3.5, j - 3.5)
            if r < 4.3: c.p(x + i, y + j, '0C0D12' if r > 3.5 else ('8A90A4' if i + j < 5 else '5C6172' if i + j < 9 else '3C3F4C'))
    for k in range(1, 4): c.p(round(x + 3.5 + math.cos(a) * k), round(y + 3.5 + math.sin(a) * k), 'E8E4D4')
def grille(c, x, y, w, h, m):
    c.r(x, y, w, h, m['e'])
    for j in range(0, h, 2): c.r(x, y + j, w, 1, m['c'])
    c.r(x, y, 1, h, m['o'])
def v1(on, seed=0): # oyun kasasının oda hâli: panel altta
    c = C(); m = ANT; x, y, w, h = 6, 19, 60, 42; antenna(c, 36, 11); shell(c, x, y, w, h, 8, m); feet(c, x, y + h, w, m)
    bezel(c, x + 3, y + 2, 54, 29, m); glass(c, x + 6, y + 5, 48, 23, on, seed)
    c.r(x + 2, y + 31, 56, 10, m['d']); c.r(x + 2, y + 31, 56, 1, m['o']); c.r(x + 2, y + 40, 56, 1, m['a'])
    gauge(c, x + 4, y + 32, on); keys(c, x + 19, y + 32, m); c.r(x + 46, y + 33, 6, 1, m['o']); c.r(x + 46, y + 35, 6, 1, m['o']); c.r(x + 46, y + 37, 6, 1, m['o']); led(c, x + 54, y + 36, on); c.r(x + 54, y + 32, 3, 3, '5C6172')
    badge(c, x + 26, y + 30)
    return c
def v2(on, seed=0): # aynı yüz, ahşap kaplama kasa
    c = C(); m = WOOD; x, y, w, h = 6, 19, 60, 42; antenna(c, 36, 11); shell(c, x, y, w, h, 8, m, True); feet(c, x, y + h, w, m)
    A = ANT; c.r(x + 3, y + 3, 54, 37, A['o']); c.r(x + 4, y + 4, 52, 35, A['c']); c.r(x + 4, y + 4, 52, 1, A['a'])
    bezel(c, x + 5, y + 5, 50, 25, A); glass(c, x + 8, y + 8, 44, 19, on, seed)
    gauge(c, x + 6, y + 31, on); keys(c, x + 20, y + 31, A); c.r(x + 47, y + 32, 4, 1, A['o']); c.r(x + 47, y + 34, 4, 1, A['o']); c.r(x + 47, y + 36, 4, 1, A['o']); led(c, x + 52, y + 35, on)
    return c
def v3(on, seed=0): # kumanda yanda: iki döner düğme, hoparlör ızgarası, altta kanal tuşları
    c = C(); m = ANT; x, y, w, h = 6, 19, 60, 42; antenna(c, 32, 11); shell(c, x, y, w, h, 8, m); feet(c, x, y + h, w, m)
    bezel(c, x + 2, y + 3, 42, 36, m); glass(c, x + 5, y + 6, 36, 30, on, seed)
    c.r(x + 45, y + 3, 12, 36, m['o']); c.r(x + 46, y + 4, 10, 34, m['d']); c.r(x + 46, y + 37, 10, 1, m['a'])
    knob(c, x + 47, y + 5, -1.9); knob(c, x + 47, y + 14, -.6); grille(c, x + 47, y + 24, 8, 9, m); led(c, x + 52, y + 34, on); c.r(x + 47, y + 34, 4, 3, '8D909C'); c.r(x + 47, y + 34, 4, 1, 'BCC0CC')
    badge(c, x + 18, y + 39)
    return c
def sheet(path, items, k=6, bg='8A5A3C'): # düz zemin, çocuk yanda
    kg, kp = kid(); w = len(items) * (W + 4) + 24; h = H + 6; px = [[X(bg)] * w for _ in range(h)]
    for n, c in enumerate(items):
        for i in range(58): px[h - 4][4 + n * (W + 4) + 7 + i] = X('5A3826'); px[h - 3][4 + n * (W + 4) + 8 + i] = X('6E4630')
        for (x, y), q in c.d.items(): px[y + 3][4 + n * (W + 4) + x] = q
    for y in range(24):
        for x in range(16):
            if kg.g[y][x] != '.': px[h - 27 + y][len(items) * (W + 4) + 3 + x] = X(kp[kg.g[y][x]])
    png(path, [[p for p in r for _ in range(k)] for r in px for _ in range(k)])
if __name__ == '__main__':
    for n, v in (('1', v1), ('2', v2), ('3', v3)): sheet(f'docs/mockups/5d/tv/tv2_{n}.png', [v(False), v(True)])
