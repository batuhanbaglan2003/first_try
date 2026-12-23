# Oturma takımı (oymalı ahşap, kadife, dantel) ve saten yorganlı çift kişilik yatak; önleri bize dönük.
# python takim.py <resim.png>: çocuğun yanında denetim sayfası
from ev_esya import *
VEL = ('E0A8BC', 'BE7E98', '9C607E', '7A4662', '563048') # kadife: ışık → gölge
SAT = ('F6A08E', 'D65A54', 'B43E44', '8A2A38', '601C2C') # saten
LIN = ('FFFDF4', 'F0E6D4', 'D4C4AC', 'A8967E')
def lace(c, x, y, w, h): # koltuk sırtındaki dantel örtü: ucu dilimli, ortası delikli
    for i in range(w):
        t = abs(i - (w - 1) / 2) / (w / 2); e = h - round(3 * t * t) - (1 if i % 4 in (0, 3) else 0)
        for j in range(e): c.p(x + i, y + j, LIN[2] if j == e - 1 else 'C8B4BC' if 2 < j < e - 2 and i % 4 == (1 if j % 4 < 2 else 3) and j % 2 else LIN[0] if j < 2 else LIN[1])
def couch(c, x, b, n, sw=26): # n kişilik; toplam genişlik n*sw+20
    w = n * sw + 20; x0, x1 = x + 5, x + w - 5; top = lambda i: b - 38 - round(4 * math.sin(math.pi * (i - x0) / (x1 - x0 - 1)) ** .7 if x0 < i < x1 - 1 else 0)
    for i in range(x0, x1): # sırt: ahşap çerçeve, altında kapitone kadife
        y = top(i); c.r(i, y, 1, b - 8 - y, O); c.p(i, y + 1, WD['hi']); c.p(i, y + 2, WD['a']); c.p(i, y + 3, WD['c'])
        for v in range(y + 4, b - 17):
            j = v - (b - 34); u = (i - x - 10) % sw; q = abs((i - x - 10) % 13 - 6.5) / 6.5; d = abs((j % 12) - 6) / 6; e = abs(q - d)
            k = 3 if e < .13 else 1 if (j % 12 < 6) == (q < d) and v < b - 23 else 2
            if v < y + 6: k = max(0, k - 1)
            if v > b - 20: k = min(4, k + 1)
            if u == 0 and x + 10 < i < x + w - 11: k = 4
            c.p(i, v, VEL[k])
    [c.p(x + 10 + a * 13 + s, b - 34 + 6 + 0, VEL[4]) for a in range(n * 2 + 1) for s in (0,) if 0 < a < n * 2]
    m = x + w // 2; [c.r(m - s - 1, top(m) - 1 + j, 2 * s + 2, 1, k) for j, s, k in ((0, 4, O), (1, 5, WD['hi']), (2, 4, WD['a']))]; c.r(m - 1, top(m) + 1, 2, 2, 'E8C478')
    for a in range(n): # dantel, oturma minderi
        X_ = x + 10 + a * sw; lace(c, X_ + sw // 2 - 7, top(X_ + sw // 2) + 1, 15, 10)
        c.r(X_, b - 18, sw, 12, O); c.r(X_ + 1, b - 17, sw - 2, 10, VEL[2]); c.r(X_ + 1, b - 17, sw - 2, 5, VEL[1]); c.r(X_ + 2, b - 17, sw - 4, 1, VEL[2]); c.r(X_ + 3, b - 15, sw - 9, 2, VEL[0]); c.r(X_ + 5, b - 13, sw - 14, 1, VEL[0])
        c.r(X_ + 1, b - 12, sw - 2, 1, VEL[3]); c.r(X_ + 2, b - 11, sw - 4, 1, VEL[1]); c.r(X_ + 1, b - 8, sw - 2, 1, VEL[3]); c.p(X_ + 1, b - 17, O); c.p(X_ + sw - 2, b - 17, O); [c.p(X_ + s, b - 9, VEL[3]) for s in (1, sw - 2)]
    c.r(x + 8, b - 7, w - 16, 5, O); c.r(x + 9, b - 6, w - 18, 1, WD['hi']); c.r(x + 9, b - 5, w - 18, 1, WD['a']); c.r(x + 9, b - 4, w - 18, 1, WD['c']); [c.r(m + s, b - 2, a, 1, O) for s, a in ((-7, 14),)]; c.r(m - 5, b - 3, 10, 1, WD['b']); c.r(m - 2, b - 5, 4, 1, 'E8C478')
    for f in (0, 1): # kol: üstü kadife yastık, önü oymalı ahşap; ayak dışa kıvrık
        P = lambda i, j, wd, h, k: c.r(x + i if not f else x + w - i - wd, b + j, wd, h, k)
        P(2, -28, 7, 1, O); P(1, -27, 9, 1, O); P(0, -26, 11, 25, O); P(2, -27, 7, 1, VEL[0]); P(1, -26, 9, 7, VEL[1]); P(8, -26, 2, 6, VEL[2]); P(2, -26, 7, 1, VEL[0]); P(2, -25, 3, 3, VEL[0]); P(1, -20, 9, 1, VEL[3]); P(1, -19, 9, 1, O)
        P(1, -18, 9, 15, WD['b']); P(1, -18, 9, 1, WD['hi']); P(1, -17, 1, 13, WD['a']); P(9, -17, 1, 14, WD['d']); P(3, -15, 5, 9, WD['d']); P(4, -14, 3, 7, VEL[2]); P(4, -14, 1, 6, VEL[1]); P(4, -17, 3, 1, 'E8C478')
        P(0, -3, 6, 3, O); P(1, -3, 4, 2, WD['b']); P(1, -3, 2, 1, WD['hi']); P(-1, -1, 4, 1, O); P(6, -2, 5, 2, None) if False else None
def cushion(c, x, b, P, w=15): # sırta yaslı, köşeleri sivri kırlent
    h = w - 2
    for j in range(h):
        k = 2 if j in (0, h - 1) else 1 if j in (1, h - 2) else 0; c.r(x + k, b - h + j, w - 2 * k, 1, O)
        if 0 < j < h - 1: k += 1; c.r(x + k, b - h + j, w - 2 * k, 1, P[1] if j < h - 4 else P[2]); c.p(x + w - k - 1, b - h + j, P[2])
    c.r(x + 3, b - h + 2, w - 7, 1, P[0]); c.r(x + 2, b - h + 3, 1, h - 8, P[0]); c.r(x + 4, b - h + 4, 4, 1, P[0]) # biye ve parıltı
    [c.p(x + 4 + i, b - 4 - (i * 2) // 3, P[2]) for i in range(w - 9)] # oturunca oluşan kırışık
def throw_(c, x, b): # sağ kola atılmış örgü battaniye: üstten dolanır, önden sarkar
    S_ = ('E8C07A', 'C8584C', 'E8C07A', 'F4ECDC')
    for j in range(25):
        k = 1 if j == 0 else 0
        for i in range(k, 13 - k):
            q = S_[j // 3 % 4]; v = 1.08 if i in (3, 4, 9) else .80 if i in (6, 11) else 1.; v *= .86 if j > 6 else 1.05
            c.p(x + i, b - 29 + j, O if i in (0, 12) or j == 0 else tuple(min(255, t * v) for t in X(q)))
    [c.r(x + 1 + i * 2, b - 4, 1, 3, 'E8C07A') for i in range(6)]; c.r(x + 1, b - 23, 11, 1, 'A8804C')
def bed3(c, m, b, st=0): # çift kişilik; st 0-1: yorganın sağ üst köşesi katlanır, altından kaset çıkar
    L, R_ = m - 37, m + 37; hb = lambda i: b - 70 - round(7 * math.cos((i - m) / 41 * math.pi / 2) ** 1.5) if abs(i - m) < 41 else b - 70
    for i in range(m - 39, m + 39): # başlık: ortası kubbeli, çerçeveli üç pano
        y = hb(i); c.r(i, y, 1, b - 28 - y, O); c.p(i, y + 1, WD['hi']); c.r(i, y + 2, 1, 2, WD['a']); c.p(i, y + 4, WD['d'])
        for v in range(y + 5, b - 30): c.p(i, v, WD['b'] if (v * 7 + i // 9) % 11 else WD['c'])
    for a, e in ((-35, -14), (-11, 11), (14, 35)):
        for i in range(m + a, m + e):
            y = hb(i) + 8; c.r(i, y, 1, b - 40 - y, WD['c'] if m + a < i < m + e - 1 else O); c.p(i, y, O); m + a < i < m + e - 1 and (c.p(i, y + 1, WD['d']), c.r(i, y + 3, 1, 3, WD['b']))
    [c.r(m - k, hb(m) + 13 + j, 2 * k + 1, 1, 'C89850' if j < 3 else '9A6C34') for j, k in enumerate((0, 1, 2, 3, 2, 1, 0))]; c.r(m - 1, hb(m) + 15, 2, 1, 'F0D090'); [c.r(m + s, hb(m) + 16, 4, 1, 'C89850') for s in (-8, 5)] # kakma
    for s in (-43, 36): rr(c, m + s, b - 72, 7, 50, WOD, 1); rr(c, m + s - 1, b - 77, 9, 7, WOD, 2); c.r(m + s + 2, b - 80, 3, 4, O); c.p(m + s + 3, b - 79, 'E8C478')
    # yatak: çarşaf
    c.r(L - 1, b - 43, 76, 36, O); c.r(L, b - 42, 74, 34, LIN[1]); c.r(L, b - 42, 74, 3, LIN[2])
    for a in (m - 35, m + 3): # yastık: ortası şişkin, köşeleri çekik, kenarı danteldir
        for j in range(17):
            k = (4, 2, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 1, 2, 4)[j]; y = b - 53 + j; c.r(a + k, y, 32 - 2 * k, 1, O)
            if 0 < j < 16:
                for i in range(a + k + 1, a + 31 - k): r = ((i - a - 13) / 17) ** 2 + ((j - 6) / 11) ** 2; c.p(i, y, LIN[0] if r < .42 else LIN[1] if r < .86 else LIN[2])
        [c.p(a + u, b - 53 + v, LIN[2]) for u, v in ((3, 4), (4, 5), (5, 6), (3, 12), (4, 11), (28, 4), (27, 5), (28, 12), (27, 11), (26, 10))]; c.r(a + 11, b - 45, 9, 1, LIN[1]); c.r(a + 13, b - 44, 9, 1, LIN[1])
    top, lip = b - 33, b - 13 # yorgan: üst yüzey, sonra önden sarkan kısım
    FW, FH = 36 * st, 19 * st; line = lambda i, j: (R_ + 2 - i) / max(.01, FW) + (j - top) / max(.01, FH) # <1: katlanan köşe
    def quilt(i, j):
        e = (i - L + 2); side = min(e, 77 - e); drop = j > lip; J = (j - top) * (1. if not drop else 1.25); a, d = (i - m + J * 1.4) / 13, (i - m - J * 1.4) / 13; fa, fd = a % 1, d % 1; n = min(fa, 1 - fa, fd, 1 - fd)
        k = 3 if n < .075 else 1 if fa < .55 and fd > .4 else 2
        if .22 < fa < .42 and .58 < fd < .78: k = 0
        if drop: k = min(4, k + 1)
        if side < 3 and not drop: k = min(4, k + 1)
        if j == lip + 1: k = 3
        if j == lip - 1 and k: k -= 1
        return SAT[k]
    for j in range(top, b - 3):
        o = 2 if j > top + 1 else 1; o += 1 if lip - 3 < j < b - 6 else 0
        for i in range(L - o, R_ + o):
            if st and line(i, j) < 1: continue
            edge = i in (L - o, R_ + o - 1) or j == b - 4; wave = round(math.sin((i - m) / 5.5)); c.p(i, j, O if edge else LIN[1] if j >= b - 6 and j < b - 4 else quilt(i, j + (wave if j > lip + 2 else 0)))
    for i in range(L - 1, R_ + 1): # yorganın üst kenarı: dışa katlanmış beyaz çarşaf, ucu işlemeli
        if st and (R_ + 2 - i) < FW: continue
        c.r(i, top - 4, 1, 1, O); c.r(i, top - 3, 1, 6, LIN[0]); c.r(i, top, 1, 2, LIN[1]); c.p(i, top + 2, LIN[2] if i % 4 else 'D88A8A'); c.p(i, top + 3, LIN[2] if i % 4 in (1, 2, 3) else SAT[3]); c.p(i, top + 4, SAT[4]); (i - m) % 8 in (0, 1) and c.p(i, top, 'D88A8A')
    if st: # katlanan köşenin astarı
        nx, ny = 1 / FW, 1 / FH; n2 = nx * nx + ny * ny
        for j in range(top - 2, b - 3):
            for i in range(L, R_ + 2):
                t = line(i, j) - 1
                if t < 0: continue
                ri, rj = i + 2 * t * nx / n2, j - 2 * t * ny / n2 # kıvrım çizgisine göre ayna
                if ri <= R_ + 1.6 and rj >= top - 3.5: c.p(i, j, O if ri > R_ + .6 or rj < top - 2.5 else LIN[2] if t * 9 < 1 else LIN[0] if t * 9 < 3 else LIN[1])
        for j in range(top, b - 6): [c.p(i, j, O if t_ > .93 else LIN[2]) for i in range(L, R_ + 2) for t_ in (line(i, j),) if .84 < t_ < 1]
        if st > .9: on(c, 'Tape', lambda: glow(c, lambda c: small(c, m + 25, b - 27, 'r', 10)))
    c.r(L - 2, b - 3, 78, 1, O); [(c.r(m + s, b - 3, 6, 3, O), c.r(m + s + 1, b - 3, 4, 2, WD['b'])) for s in (-37, 31)]
if __name__ == '__main__':
    tv2.W, tv2.H = 330, 190; c = C(); c.r(0, 0, 330, 190, '5A4C5C'); couch(c, 8, 62, 3); cushion(c, 20, 47, BLU); cushion(c, 32, 48, YEL); throw_(c, 93, 62); couch(c, 122, 62, 1); who(c, 185, 62)
    bed3(c, 52, 170, 0); bed3(c, 150, 170, .5); bed3(c, 250, 170, 1); who(c, 310, 170); outline(c, set()); big([[c.d[x, y] for x in range(330)] for y in range(190)], sys.argv[1], 5)
