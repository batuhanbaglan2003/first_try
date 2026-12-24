# Ev önü, 4. paket taslağı: beş evlik sokak, bizimki ortada. Mor yerine nötr akşam tonları.
# python Tools/aseprite/task_5d/esya/sokak.py → docs/mockups/5d/sokak/sokak.png
import math, os, random, sys
import ev_onu as E, tv2
from ev_onu import *
W = 1520; OX = 560; OUT = 'docs/mockups/5d/sokak/'
E.W = W; tv2.W, tv2.H = W, H
class SC(C): # ox: çizim sağa kaydırılır, böylece ev kendi yerinde çizilir
    ox = 0
    def p(s, x, y, c): super().p(x + s.ox, y + UP, c); EM.discard((int(x) + s.ox, int(y) + UP))
    def mix(s, x, y, c, a): super().mix(x + s.ox, y + UP, c, a)
    def mul(s, x, y, k): super().mul(x + s.ox, y + UP, k)
def em(c, x, y, w, h, k):
    for j in range(h):
        for i in range(w): c.p(x + i, y + j, k); EM.add((x + i + c.ox, y + j + UP))
edge0 = E.edge
def edge(c, before): o = c.ox; c.ox = 0; edge0(c, before); c.ox = o
E.em, E.edge = em, edge
lum = lambda v: v[0] * .3 + v[1] * .59 + v[2] * .11
def recolor(c, old, k, l0, only=None): # yeni çizilenleri aydınlığını koruyarak başka renge çevirir
    k = X(k)
    for q, v in c.d.items():
        if q in EM or old.get(q) is v or lum(v) < 26 or (only and not only(v)): continue
        c.d[q] = tuple(min(255, a * lum(v) / l0) for a in k)
red = lambda v: v[0] > v[1] * 1.25 and v[0] > 90
SKY = ['36486C', '4A5E84', '6C7A98', '9A9298', 'C4A08A', 'E0AA78', 'F0C084', 'F8D698']
def sky(c):
    for y in range(-UP, 126):
        t = min(len(SKY) - 1.01, (y + UP) / 122 * (len(SKY) - 1)); n = int(t); f = t - n
        for x in range(W): c.p(x, y, SKY[n + (1 if (f - .5) * 2.2 + .5 > bay(x, y) else 0)]); EM.add((x, y + UP))
    rnd = random.Random(5)
    for _ in range(26):
        x, y, l = rnd.randrange(-20, W), rnd.randrange(2, 62), rnd.randrange(40, 90); k = 'B4A4A8' if y < 24 else 'E8BC94' if y < 44 else 'F8D6A0'
        for i in range(l): e = min(i, l - 1 - i); h = 1 if e < 7 else 2 if e < 16 else 3; em(c, x + i, y - h + 1, 1, h, k)
    for _ in range(26): em(c, rnd.randrange(W), rnd.randrange(-UP + 2, 14), 1, 1, 'E8EEF4')
    x = -10
    while x < W: # uzak mahalle
        w, h = rnd.randrange(32, 56), rnd.randrange(24, 40); k = rnd.choice(('46546A', '3C4860')); c.r(x, 118 - h, w, h, k)
        for j in range(11): c.r(x - 3 + j * w // 24, 117 - h - j, w + 6 - 2 * (j * w // 24), 1, '303A50')
        for q in ((6, 9), (w - 12, 9), (6, 21)):
            if rnd.random() < .5: em(c, x + q[0], 114 - h + q[1], 4, 5, 'F0C068')
        x += w + rnd.randrange(4, 40)
    for x in range(8, W, 30):
        old = dict(c.d); foliage(c, x + rnd.randrange(8), 122, rnd.randrange(17, 23), 15, ['20304A', '2A3E50', '365656', '46685A', '5A7E5C', '7A9260'], x, 60); edge(c, old)
# ---- komşu evler
def win(c, x, y, w, h, kind): # sıcak, karanlık ya da televizyon ışığı
    box(c, x - 3, y - 3, w + 6, h + 6, 'E8E0D0', 'FFFAEC', 'A09C98')
    for j in range(h):
        for i in range(w):
            q = math.hypot((i - w / 2) / w, (j - h * .35) / h) * 1.7 + bay(i, j) * .22
            if kind == 'dark': c.p(x + i, y + j, '2A3444' if (i + j) % 17 > 3 else '46566A')
            else: em(c, x + i, y + j, 1, 1, (('FFE6A0', 'F8C870', 'D89850') if kind == 'warm' else ('CFE6FF', '86B0E0', '46648E'))[0 if q < .42 else 1 if q < .85 else 2])
    if kind == 'warm': [em(c, a, y, 4, h, 'B8A488') for a in (x, x + w - 4)]
    if kind == 'tv': em(c, x + w // 2 - 7, y + h - 9, 14, 9, '26303E') # koltuğun arkası
    c.r(x + w // 2 - 1, y - 1, 2, h + 2, 'E8E0D0'); c.r(x - 1, y + h // 2 - 1, w + 2, 2, 'E8E0D0'); box(c, x - 5, y + h + 4, w + 10, 2, 'E8E0D0', 'FFFAEC')
def ndoor(c, x, b, k, lamp=True):
    box(c, x - 3, b - 49, 32, 50, 'E8E0D0', 'FFFAEC', 'A09C98'); box(c, x, b - 46, 26, 46, k); t = X(k); d = '%02X%02X%02X' % tuple(int(v * .68) for v in t); h_ = '%02X%02X%02X' % tuple(min(255, int(v * 1.3)) for v in t)
    c.r(x, b - 46, 26, 1, h_)
    for a, e, v in ((3, 42, 16), (15, 42, 16), (3, 21, 16), (15, 21, 16)): c.r(x + a, b - e, 8, v, d); c.r(x + a + 1, b - e + v - 1, 7, 1, h_)
    c.r(x + 21, b - 24, 3, 3, 'E8C060'); box(c, x - 6, b, 38, 5, 'A8A49E', 'D0CCC0', '74727A')
    if lamp: c.r(x + 33, b - 42, 7, 10, O); em(c, x + 34, b - 41, 5, 8, 'FFE9A8')
def siding(c, x0, x1, y0, y1, k): # yatay kaplama
    t = X(k); d, h_ = tuple(v * .84 for v in t), tuple(min(255, v * 1.08) for v in t); c.r(x0 - 1, y0, x1 - x0 + 2, y1 - y0 + 1, O); c.r(x0, y0, x1 - x0, y1 - y0, t)
    for y in range(y0 + 4, y1, 5): c.r(x0, y, x1 - x0, 1, d); c.r(x0, y + 1, x1 - x0, 1, h_)
    for x in (x0, x1 - 5): c.r(x, y0, 5, y1 - y0, 'E8E0D0'); c.r(x + (5 if x == x0 else -1), y0, 1, y1 - y0, O)
def brick(c, x0, x1, y0, y1):
    rnd = random.Random(x0); c.r(x0 - 1, y0, x1 - x0 + 2, y1 - y0 + 1, O); c.r(x0, y0, x1 - x0, y1 - y0, '7C5A50')
    for n, y in enumerate(range(y0, y1, 5)):
        for x in range(x0 - (5 if n % 2 else 0), x1, 10): a, b = max(x, x0), min(x + 9, x1); c.r(a, y, b - a, min(4, y1 - y), rnd.choice(('A87866', 'B08270', '9C6C5C', 'A87866')))
def roof2(c, x0, x1, y0, y1, k, seed): old = dict(c.d); roof(c, x0, x1, y0, y1, seed); recolor(c, old, k, 105, red)
def houseA(c): # iki katlı, karanlık: ev satılık, kimse yok
    roof2(c, 40, 216, 6, 34, '5E6670', 4); siding(c, 50, 206, 39, DB, '9AA49C')
    for x in (70, 114, 158): win(c, x, 48, 26, 24, 'dark')
    c.r(50, 80, 156, 3, 'E8E0D0'); c.r(50, 83, 156, 1, O); win(c, 68, 94, 30, 26, 'dark'); win(c, 160, 94, 30, 26, 'dark'); ndoor(c, 115, DB - 2, '5A6468', False)
def houseB(c): # mavi çatı, salonda televizyon açık
    chimney(c, 72, 30); roof2(c, 30, 250, 22, 58, '58748C', 7); siding(c, 40, 240, 63, DB, 'DCCFA8')
    win(c, 58, 82, 48, 34, 'tv'); ndoor(c, 128, DB - 2, '4E7A66'); win(c, 184, 84, 34, 30, 'warm')
def houseC(c): # tuğla, garajlı, pota
    roof2(c, 24, 256, 26, 58, '8A7458', 9); brick(c, 34, 246, 63, DB); win(c, 52, 84, 34, 28, 'warm'); ndoor(c, 108, DB - 2, 'B0523E')
    box(c, 160, 84, 72, 50, 'D8D4CA', 'F4F0E4', '9A989C')
    for j in range(5): c.r(160, 84 + j * 10, 72, 1, '9A989C'); [c.r(163 + i * 18, 87 + j * 10, 13, 5, 'C4C0B8') for i in range(4)]
    box(c, 183, 58, 26, 17, 'F0ECE0', 'FFFFFF', 'A8A8A8'); c.r(191, 64, 10, 7, 'C8503C'); c.r(192, 65, 8, 5, 'F0ECE0'); c.r(190, 74, 12, 2, 'D8703C'); [c.r(191 + i, 76, 1, 6 - i % 4, 'F0ECE0') for i in range(0, 11, 2)]
def houseD(c): # küçük yeşil çatılı ev
    chimney(c, 170, 42); roof2(c, 46, 220, 34, 66, '5E7A5A', 11); old = dict(c.d); wall(c, 56, 210, 71, DB); recolor(c, old, 'E0D8C8', 205, lambda v: lum(v) > 150)
    win(c, 72, 88, 32, 28, 'warm'); ndoor(c, 122, DB - 2, '4E6A8C'); win(c, 166, 88, 28, 28, 'warm')
def drive(c, x, w, y0, y1): c.r(x, y0, w, y1 - y0, '8A8A8C'); c.r(x, y0, 1, y1 - y0, 'B0AEA8'); c.r(x + w - 1, y0, 1, y1 - y0, '62626A'); [c.r(x, y, w, 1, '74747A') for y in range(y0 + 12, y1, 16)]
def fence_w(c, x0, x1, y, gap): # beyaz çit, bizim ev
    for x in range(x0, x1 - 6, 9):
        if gap[0] - 7 < x < gap[1]: continue
        c.r(x, y - 19, 7, 20, O); c.r(x + 1, y - 20, 5, 1, O); c.r(x + 2, y - 21, 3, 1, O); c.r(x + 1, y - 18, 5, 18, 'DCD8D0'); c.r(x + 2, y - 19, 3, 1, 'F8F4EC'); c.p(x + 3, y - 20, 'F8F4EC'); c.r(x + 1, y - 18, 1, 18, 'F8F4EC'); c.r(x + 5, y - 18, 1, 18, 'A4A4A8')
    for a, b in ((x0, gap[0]), (gap[1], x1)):
        for e in (14, 6): c.r(a, y - e - 1, b - a, 5, O); c.r(a, y - e, b - a, 3, 'DCD8D0'); c.r(a, y - e, b - a, 1, 'F8F4EC'); c.r(a, y - e + 2, b - a, 1, 'A4A4A8')
    for x in (gap[0] - 4, gap[1] - 2): box(c, x, y - 24, 7, 25, 'DCD8D0', 'F8F4EC', 'A4A4A8'); box(c, x - 1, y - 27, 9, 3, 'F8F4EC', 'FFFFFF', 'A4A4A8')
def hedge(c, x0, x1, y, seed): # budanmış çalı duvar
    old = dict(c.d); rnd = random.Random(seed); c.r(x0, y - 18, x1 - x0, 19, GR[0])
    for yy in range(y - 18, y - 1, 4):
        for x in range(x0 + 2, x1 - 1, 5): k = GR[2:6] if yy < y - 14 else GR[1:5] if yy < y - 8 else GR[0:4]; clump(c, x + rnd.randrange(3), yy, k, rnd)
    edge(c, old)
def lowwall(c, x0, x1, y): # alçak tuğla duvar
    brick(c, x0, x1, y - 13, y); box(c, x0 - 1, y - 17, x1 - x0 + 2, 4, 'B8B2A8', 'DCD6CA', '7C7A80')
def sign(c, x, b): # satılık tabelası (yazısız: ev resmi)
    c.r(x - 1, b - 30, 4, 30, O); c.r(x, b - 30, 2, 29, 'C8C0B0'); box(c, x - 13, b - 34, 28, 18, 'E8E0D0', 'FFFAEC', 'A09C98'); c.r(x - 5, b - 26, 12, 8, 'B0523E'); [c.r(x - 7 + j, b - 27 - j, 16 - 2 * j, 1, '7C3A34') for j in range(5)]; c.r(x, b - 23, 3, 5, 'E8E0D0')
def bin_(c, x, b, k): shadow(c, x + 6, b, 8, 2); box(c, x, b - 17, 12, 17, k, None, '2E3A3C'); box(c, x - 1, b - 20, 14, 3, k); c.r(x + 2, b - 14, 1, 11, '2E3A3C'); c.r(x + 9, b - 14, 1, 11, '2E3A3C')
def cat(c, x, b): # duvarın üstünde uyuyan kedi
    for j, r in enumerate(('..........#..#.', '..........#o##o', '...######.#oooo', '..#oOoOoo##oKoK', '.#oooooooooooo#', '#oooooooooooo#.', '##############.')):
        for i, ch in enumerate(r):
            if ch != '.': c.p(x + i, b - 6 + j, {'#': O, 'o': 'D8904C', 'O': 'A8622E', 'K': O}[ch])
def hydrant(c, x, b): shadow(c, x + 4, b, 6, 2); box(c, x, b - 12, 8, 12, 'C04A3C', 'E07860', '8A3430'); box(c, x - 1, b - 15, 10, 2, 'C04A3C', 'E07860'); c.r(x + 2, b - 18, 4, 2, 'C04A3C'); c.r(x - 3, b - 9, 2, 4, 'E8C060'); c.r(x + 9, b - 9, 2, 4, 'E8C060')
def barrier(c, x, b): # yol çalışması: sokağın ucu
    shadow(c, x + 20, b, 24, 3)
    for a in (x + 4, x + 34): c.r(a - 1, b - 30, 5, 31, O); c.r(a, b - 30, 3, 30, 'C8C4BC')
    for e in (28, 15):
        box(c, x, b - e, 42, 8, 'F0ECE0')
        for i in range(42):
            for j in range(8):
                if (i + j) % 14 < 7: c.p(x + i, b - e + j, 'D8602C')
    for a in (x + 3, x + 33): c.r(a, b - 36, 7, 6, O); em(c, a + 1, b - 35, 5, 4, 'FFB040')
def tree2(c, x, b, s): # biraz farklı ağaç
    shadow(c, x + 5, b, 28, 6, .4); c.r(x - 5, b - 44, 10, 44, O); board(c, x - 4, b - 44, 8, 44, 'c', s); old = dict(c.d)
    for a, e, rx, ry in ((-13, -56, 18, 15), (13, -60, 18, 16), (0, -76, 20, 17)): foliage(c, x + a, b + e, rx, ry, GR, s + a, 85)
    edge(c, old)
def grey(c, y0): # yol ve kaldırımın moru gider
    for q, v in c.d.items():
        if q[1] >= y0 + UP: l = lum(v); c.d[q] = (l * .99, l * .995, l * 1.05)
POSTS = (40, 300, 912, 1210, 1450)
def scene(items=True):
    EM.clear(); c = SC(); sky(c); lawn(c, 124, YS + 1); street(c, YS + 1); grey(c, YS + 1)
    for ox, f, x in ((0, houseA, 128), (280, houseB, 141), (960, houseC, 121), (1240, houseD, 135)):
        c.ox = ox; f(c); c.ox = ox + x - DX; path(c, YS - 56, YS)
    c.ox = 960; drive(c, 158, 78, DB + 1, YS + 1)
    c.ox = 0; tree2(c, 22, 172, 21); sign(c, 210, 180); bush(c, 254, 150, 14, 9, 31)
    c.ox = 280; bed(c, 52, DB + 5, 62, 5); bush(c, 224, 150, 15, 10, 33, ('F0C868', 'FFF0B0')); bin_(c, 246, 176, '4A6E64')
    c.ox = 960; bush(c, 60, 148, 18, 9, 35, ('E07868', 'F8B098')); tree2(c, 14, 168, 23)
    c.ox = 1240; tree2(c, 26, 172, 25); bed(c, 66, DB + 5, 46, 8); bush(c, 192, 148, 14, 9, 37)
    # bizim ev
    c.ox = OX; path(c, 147, YS - 1); antenna(c, 146, 24); chimney(c, 246, 34); roof(c, 90, 310, 18, 60); wall(c, 98, 302, 65, DB)
    window(c, 138, 80); window(c, 262, 80); bed(c, 107, DB + 5, 60, 1); bed(c, 235, DB + 5, 26, 2)
    door(c, 0); porch(c); lampw(c, 228, 88); box(c, 171, 92, 9, 7, '3E5C8C', '6A8CB8', '2A4068'); c.r(173, 94, 5, 3, 'F0E8E0'); c.r(174, 104, 4, 6, O); c.r(175, 105, 2, 2, 'F0D898'); c.r(175, 108, 2, 1, '8A8A8C')
    steps(c); bush(c, 352, 168, 20, 11, 6, ('E8E8F0', 'FFFFFF')); bush(c, 378, 176, 17, 10, 7, ('E8E8F0', 'FFFFFF')); bush(c, 92, 158, 11, 7, 9)
    if items: bike(c, 262, DB + 9); tree(c, 44, 176)
    c.ox = 0
    hedge(c, 0, 106, YF, 1); hedge(c, 150, 276, YF, 2); lowwall(c, 284, 398, YF); lowwall(c, 444, 556, YF); cat(c, 350, YF - 18)
    fence_w(c, 562, 956, YF, (738, 782)); hedge(c, 964, 1056, YF, 3); lowwall(c, 1246, 1352, YF); lowwall(c, 1398, W - 1, YF)
    mailbox(c, 802, YF + 7); mailbox(c, 456, YF + 7); hydrant(c, 1160, YF + 15)
    for x in POSTS: streetlamp(c, x + 20, YS + 14)
    barrier(c, 0, YS + 13); barrier(c, W - 44, YS + 13); barrier(c, 10, YS + 54); barrier(c, W - 56, YS + 54)
    return c
E.AMB = (.78, .77, .84)
E.LAMPS = [(OX + a, b, rx, ry, k) for a, b, rx, ry, k in LAMPS if a != 333] + [(x, 192, 62, 36, (.62, .50, .26)) for x in POSTS] + [(280 + 82, 120, 62, 46, (.10, .24, .50)), (280 + 200, 118, 44, 40, (.46, .30, .10)), (280 + 164, 100, 40, 46, (.5, .34, .12)), (1029, 116, 50, 42, (.46, .30, .10)), (1104, 100, 42, 46, (.5, .34, .12)), (1328, 116, 44, 40, (.46, .30, .10)), (1420, 116, 44, 40, (.46, .30, .10)), (1398, 100, 42, 46, (.5, .34, .12)), (26, 206, 34, 22, (.7, .34, .06)), (W - 26, 206, 34, 22, (.7, .34, .06))]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); px = lit(scene()); big(px, OUT + 'sokak.png', 2); S = sys.argv[1]
    big([r[0:760] for r in px] , S + '/sokak_sol.png', 2); big([r[760:] for r in px], S + '/sokak_sag.png', 2)
