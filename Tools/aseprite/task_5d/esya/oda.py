# Çocuğun odası, bütün: zemin, duvar, yandan yatak ve sandık, akşam ışığı. Proje klasöründen: python Tools/aseprite/task_5d/esya/oda.py
import math
from yerlesim2 import *
import sandik as S, yatak as B, yatak
from sandik import PT, IR
DOOR = (CX - 17, 34)
WALLP = dict(a='4E6468', b='485D62', l='5C7476', d='33454C')
FLO = ['6E5A50', '685449', '72604F', '655248']
def ell(c, cx, cy, rx, ry, k): # yumuşak temas gölgesi
    for j in range(-ry, ry + 1):
        for i in range(-rx, rx + 1):
            q = (i / rx) ** 2 + (j / ry) ** 2
            if q <= 1: c.mul(cx + i, cy + j, k if q < .6 else (k + 1) / 2)
def under(c, x, b, w, d=5): # eşyanın altına: dibi koyu, dışa açılan gölge
    for j in range(-3, d):
        for i in range(-3, w + 7): c.mul(x + i, b + j, (.5 if j < 1 else .64 if j < 3 else .82) if 0 <= i < w + 3 else .82)
def shell(c):
    c.r(0, 0, W3, H3, '15121C'); x0, x1 = M, W3 - M
    for i in range(x0, x1): # duvar kâğıdı: geniş soluk çizgiler, ince motif
        k = (i - CX) % 16
        for j in range(M, FL): c.p(i, j, WALLP['a'] if k < 8 else WALLP['b'])
        if k in (0, 8): c.r(i, M, 1, WL, WALLP['l'] if k == 0 else '44585E')
    for a in range(x0 + 4, x1, 16):
        for n, b in enumerate(range(M + 8, FL - 24, 14)): q = (CX - 12 - a) % 16; e = a + q; [c.p(e + u, b + v + (n % 2) * 0, WALLP['l']) for u, v in ((0, -1), (-1, 0), (1, 0), (0, 1))]
    c.r(x0, M, x1 - x0, 2, '2A363E'); c.r(x0, M + 2, x1 - x0, 2, '6E8482'); c.r(x0, M + 4, x1 - x0, 1, '34464C') # tavan pervazı
    c.r(x0, FL - 22, x1 - x0, 1, '2C3A40'); c.r(x0, FL - 21, x1 - x0, 2, 'A79E8C'); c.r(x0, FL - 19, x1 - x0, 1, '6E685E') # lambri
    for i in range(x0, x1):
        k = (i - CX) % 12; c.r(i, FL - 18, 1, 12, '857E72' if k else '5C574F'); c.p(i, FL - 18, '5C574F')
        if k == 1: c.r(i, FL - 17, 1, 11, '989082')
    c.r(x0, FL - 6, x1 - x0, 1, 'B4AB98'); c.r(x0, FL - 5, x1 - x0, 4, '8E8678'); c.r(x0, FL - 1, x1 - x0, 1, '2A211F')
    rnd = random.Random(5) # tahta zemin: 9 piksel eninde yatay tahtalar
    for n, y in enumerate(range(FL, H3 - M, 8)):
        x = x0 - rnd.randrange(50)
        while x < x1:
            L = rnd.randrange(48, 90); t = X(rnd.choice(FLO))
            for i in range(max(x, x0), min(x + L, x1)):
                for j in range(min(8, H3 - M - y)): c.p(i, y + j, tuple(v * (1.1 if j == 0 else .66 if j == 7 else 1) for v in t))
            for _ in range(3): a = x + rnd.randrange(4, L - 14); [c.mul(i, y + 2 + rnd.randrange(4), .92) for i in range(max(a, x0), min(a + rnd.randrange(8, 20), x1, x + L))]
            if x > x0: c.r(x, y, 1, min(8, H3 - M - y), '43342F')
            x += L
    for i in range(DOOR[0], DOOR[0] + DOOR[1]): # kapı eşiği
        for j in range(H3 - M, H3): c.p(i, j, '7A5A40' if j < H3 - 5 else '3A2C28')
    c.r(DOOR[0] - 3, H3 - M, 3, M, WD['a']); c.r(DOOR[0] + DOOR[1], H3 - M, 3, M, WD['a'])
    for j in range(7): # duvar dibi ve köşe karartması
        k = .60 + j * .057
        for i in range(x0, x1): c.mul(i, FL + j, k)
    for i in range(6):
        for j in range(M, H3 - M): c.mul(x0 + i, j, .72 + i * .047); c.mul(x1 - 1 - i, j, .72 + i * .047)
def window(c, m, ev=True): # akşam göğü, iki yana toplanmış perde
    x, y = m - 15, M + 14; w, h = 30, 38
    sky = ['4A4C78', '5E5482', '7A5C84', '9A6680', 'BC7672', 'D88C66', 'E8A868', 'F2C27C']
    if not ev: sky = ['7EB4D8', '8CBEDC', '9AC8E0', 'A8D0E4', 'B4D8E8', 'C4E0EA', 'D4E8EC', 'E0F0F0']
    c.r(x - 1, y - 1, w + 2, h + 2, O); c.r(x, y, w, h, 'B9AE98'); c.r(x, y, w, 1, 'D8CDB4')
    for j in range(h - 6): c.r(x + 3, y + 3 + j, w - 6, 1, sky[min(7, j * 8 // (h - 6))])
    for i in range(w - 6): c.r(x + 3 + i, y + h - 7 - (3 + round(2 * math.sin(i / 3.1 + m) + 1.5 * math.sin(i / 1.7))), 1, 4 + round(2 * math.sin(i / 3.1 + m) + 1.5 * math.sin(i / 1.7)), '3A3450' if ev else '6E9470')
    if ev: c.p(x + 8, y + 6, 'E8E0F0'); c.p(x + 21, y + 9, 'E8E0F0')
    else: c.r(x + 8, y + 8, 5, 2, 'F4F8F8'); c.r(x + 18, y + 12, 7, 2, 'F4F8F8'); c.r(x + 20, y + 11, 3, 1, 'F4F8F8')
    c.r(m - 1, y + 3, 2, h - 6, 'B9AE98'); c.r(x + 3, y + 17, w - 6, 2, 'B9AE98'); c.r(x + 3, y + 19, w - 6, 1, '5A5464')
    c.r(x - 3, y + h, w + 6, 4, O); c.r(x - 2, y + h, w + 4, 2, 'D8CDB4'); c.r(x - 2, y + h + 2, w + 4, 1, '8E8470')
    for s in (-1, 1): # perde kanadı
        for j in range(h + 6):
            wd = 10 if j < 4 else 10 - (j - 4) // 5 if j < 26 else 5 if j < 29 else 6 + (j - 29) // 5
            for i in range(wd): a = m + s * (19 - i); c.p(a if s > 0 else a - 1, y - 4 + j, ('8A3F40', 'A5524C', '8A3F40', '6E3036')[i % 4] if j not in (27, 28) else 'D8B050')
            a = m + s * (19 - wd); c.p(a if s > 0 else a - 1, y - 4 + j, O)
    c.r(m - 22, y - 6, 44, 3, O); c.r(m - 21, y - 5, 42, 1, 'C2A05C')
def rug(c): # eskimiş dokuma halı: saçaklı, ortası göbekli
    x, y, w, h = CX - 58, FL + 22, 116, 62
    for j in range(-1, h + 3):
        for i in range(-3, w + 3): c.mul(x + i, y + j, .7)
    for j in range(h):
        for i in range(w):
            e = min(i, w - 1 - i, j, h - 1 - j); u, v = abs(i - w / 2 + .5), abs(j - h / 2 + .5)
            k = '6E3440' if e < 2 else 'C9A878' if e == 2 else '35465E' if e < 7 else 'C9A878' if e == 7 else '7C3C44'
            if 3 < e < 6 and (i + j) % 6 < 2: k = 'B98A5C'
            if e > 8:
                q = u / 1.7 + v
                k = 'C9A878' if 20 <= q < 21 else '35465E' if q < 20 and q >= 14 else 'B98A5C' if 13 <= q < 14 else '8E4A48' if q < 13 and q >= 5 else 'C9A878' if q < 5 and q >= 3 else '35465E' if q < 3 else k
                if q > 24 and int(u) % 10 == 4 and int(v) % 10 == 4: k = 'C9A878'
            c.p(x + i, y + j, tuple(t * (.94 if j % 2 else 1.03) for t in X(k)))
    for j in range(1, h - 1, 2): c.r(x - 3, y + j, 3, 1, 'B8AC94'); c.r(x + w, y + j, 3, 1, 'B8AC94')
def cushion(c, cx, b, k): # kabarık kare minder: ortası açık, iki yanda çizgi, köşede püskül
    d, m_, l = k; ell(c, cx + 2, b, 15, 4, .6); ins = [2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2]
    for j, q in enumerate(ins):
        y = b - 13 + j; c.r(cx - 13 + q, y, 26 - 2 * q, 1, O)
        for i in range(24 - 2 * q): a = i + q; c.p(cx - 12 + a, y, d if j > 10 else 'E6DCC4' if a in (3, 20) else l if j < 2 or (a < 2) else m_)
    c.r(cx - 10, b - 14, 20, 1, O); c.r(cx - 10, b + 1, 20, 1, O); c.r(cx - 12, b - 3, 24, 1, l)
    for s in (-1, 1): c.p(cx + s * 13 - (s > 0), b - 13, 'E6DCC4'); c.p(cx + s * 13 - (s > 0), b, 'E6DCC4')
def bed(c, x, b): # yandan: başı sol duvarda. x: başlık solu; b: ayak altı; boy 74
    P = B.QU['C']; w, d = 74, 30; y = b - 14 - d
    under(c, x, b, w)
    # başlık (solda, dar yüzü)
    c.r(x, y - 13, 7, 57, O); c.r(x + 1, y - 12, 5, d + 10, WD['b']); c.r(x + 1, y - 12, 1, d + 10, WD['a']); c.r(x + 5, y - 12, 1, d + 10, WD['d']); c.r(x + 1, y - 12, 5, 2, WD['hi']); c.r(x + 1, y + d - 2, 5, 15, WD['a']); c.r(x + 2, y + d, 3, 12, WD['b']); c.r(x + 1, y + d - 2, 5, 1, WD['hi'])
    X0, X1 = x + 7, x + w - 5
    c.r(X0, y - 1, X1 - X0, d + 13, O); c.r(X0, y, X1 - X0, d, B.SH['a']); c.r(X0, y, X1 - X0, 1, B.SH['b']) # döşek üstü
    c.r(X0, y + d, X1 - X0, 4, B.SH['c']); c.r(X0, y + d + 4, X1 - X0, 6, WD['b']); c.r(X0, y + d + 4, X1 - X0, 1, WD['hi']); c.r(X0, y + d + 9, X1 - X0, 1, WD['d'])
    # yastık (dikine)
    for j in range(22): q = 2 if j in (0, 21) else 1 if j in (1, 20) else 0; c.r(X0 + 1 + q, y + 4 + j, 14 - 2 * q, 1, O); c.r(X0 + 2 + q, y + 4 + j, 12 - 2 * q, 1, 'E9E4DA' if j < 18 else 'C2BBAF')
    c.r(X0 + 3, y + 4, 10, 1, O); c.r(X0 + 3, y + 25, 10, 1, O); c.r(X0 + 3, y + 5, 9, 1, 'FBF8F0'); c.r(X0 + 5, y + 11, 6, 7, 'D6D0C4'); c.r(X0 + 5, y + 11, 6, 1, 'C2BBAF')
    # yorgan: üstte ve önden sarkan
    for i in range(X0 + 20, X1):
        for j in range(y, y + d + 9 + (1 if (i // 7) % 2 else 0)):
            k = X(P['m']); f = 1.12 if j < y + 2 else 1.0; f = .72 if j >= y + d else f; f *= .9 if (i + (j - y) // 5) % 13 in (0, 1) else 1.08 if (i + (j - y) // 5) % 13 == 2 else 1
            c.p(i, j, tuple(v * f for v in k))
        c.p(i, y + d - 1, tuple(v * 1.35 for v in X(P['m'])))
    for a, e in ((28, 6), (40, 16), (52, 7), (62, 21), (31, 23)): [c.p(X0 + a + u, y + e + v, P['k']) for u, v in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
    for a, e in ((34, 13), (47, 11), (58, 15), (45, 25), (26, 15), (56, 27)): c.p(X0 + a, y + e, 'B8C0DC')
    for j in range(y - 1, y + d + 8): k = 6 - (1 if (j // 6) % 2 else 0); c.r(X0 + 16, j, k, 1, tuple(v * (.72 if j >= y + d else 1) for v in X(P['u']))); c.p(X0 + 15, j, O); c.p(X0 + 16 + k, j, P['d']) # devrik kenar
    # ayak ucu
    c.r(x + w - 6, y - 5, 6, 49, O); c.r(x + w - 5, y - 4, 4, d + 2, WD['b']); c.r(x + w - 5, y - 4, 4, 2, WD['hi']); c.r(x + w - 2, y - 2, 1, d, WD['d']); c.r(x + w - 5, y + d - 2, 4, 15, WD['a']); c.r(x + w - 4, y + d, 2, 12, WD['b'])
    B.bear(c, X0 + 6, y + 13)
def stand_n(c, x, b): # komodin ve gece lambası
    under(c, x, b, 20); c.r(x - 1, b - 24, 22, 24, O); board(c, x, b - 23, 20, 9, 'a', 3); c.r(x, b - 14, 20, 1, 'C99A66'); board(c, x + 1, b - 13, 18, 11, 'b', 4); c.r(x + 2, b - 12, 16, 8, WD['e']); board(c, x + 3, b - 11, 14, 6, 'b', 6); c.r(x + 3, b - 11, 14, 1, WD['a']); c.r(x + 8, b - 9, 4, 1, 'E0BE78'); c.r(x, b - 3, 20, 2, WD['c'])
    m = x + 10; c.r(m - 4, b - 20, 8, 3, O); c.r(m - 3, b - 20, 6, 2, 'C2A05C'); c.r(m - 2, b - 27, 4, 8, O); c.r(m - 1, b - 27, 2, 7, 'D8B050')
    for j in range(11): q = 4 + j // 2; c.r(m - q - 1, b - 38 + j, 2 * q + 2, 1, O); c.r(m - q, b - 38 + j, 2 * q, 1, 'FFE9A8' if j > 3 else 'F6CE82'); c.p(m - q, b - 38 + j, 'E0A860'); c.p(m + q - 1, b - 38 + j, 'D08E50')
    c.r(m - 4, b - 39, 8, 1, O); c.r(m - 10, b - 27, 20, 1, O)
def chest(c, x, b): # sandık yandan: sağ duvarda, yüzü sola. 34 geniş, bombeli kapak
    w, d, h = 34, 32, 20; f = b - h; y = f - d; under(c, x, b, w)
    A = [min(i, w - 1 - i, 2) for i in range(w)]; e1, e2 = y + 4, y + d - 7
    tone = lambda i: 'hi' if i < 2 else 'c' if i > w - 3 else 'a'
    c.r(x - 1, y - A[0] - 1, 1, d + h + A[0] + 2, O); c.r(x + w, y - A[0] - 1, 1, d + h + A[0] + 2, O); c.r(x, b, w, 1, O)
    rnd = random.Random(2)
    for i in range(w):
        a = A[i]; X_ = x + i; seam = i in (9, 17, 25); c.p(X_, y - a - 1, O)
        for j_ in range(d):
            q = y - a + j_; k = X(PT[tone(i)]); r = q + a
            if seam: k = tuple(v * .72 for v in k)
            elif rnd.random() < .10: k = tuple(v * .9 for v in k)
            for e in (e1, e2):
                if e - 1 <= r <= e + 5: k = X(PT['d'] if r in (e - 1, e + 5) else IR['hi'] if r == e or 11 <= i <= 14 else IR['b'] if r == e + 4 or i > 26 else IR['a'])
                if r == e + 2 and i % 7 == 3: k = X('F0D898')
            c.p(X_, q, k)
        c.p(X_, f - a, PT['hi']); c.r(X_, f - a + 1, 1, a + 4, PT['b']); c.p(X_, f - a + 3, PT['d']) if a > 3 else None # kapağın alnı
        c.r(X_, f + 5, 1, 1, O); c.r(X_, f + 6, 1, h - 6, PT['c'] if i < w - 4 else PT['d']); c.p(X_, f + 6, PT['a']); c.p(X_, f + 11, PT['d']); c.p(X_, f + 16, PT['d'])
    for a in (x, x + w - 4): c.r(a, f + 6, 4, h - 6, IR['b']); c.r(a, f + 6, 1, h - 6, IR['a']); c.p(a + 2, f + 8, 'F0D898'); c.p(a + 2, f + 15, 'F0D898')
    c.r(x + 11, f + 7, 12, 7, O); c.r(x + 12, f + 8, 10, 5, 'B09A70'); c.r(x + 12, f + 8, 10, 1, 'D8BC78'); c.r(x + 14, f + 9, 6, 3, PT['d']) # halat kulp
    art(c, x + 11, y + 24 - 2, '.....w..... ....wwv.... wwwwwwvvvvv .wwwwwwvvv. ..wwwwvvv.. ..wwwvvvv.. .www...vvv. .w.......v.', dict(w='EAD9A4', v='C9AE70')) # boyadığı yıldız
    c.r(x - 3, y + 10, 5, 10, O); c.r(x - 2, y + 11, 3, 8, IR['a']); c.r(x - 2, y + 11, 3, 1, IR['hi']); c.r(x - 2, y + 15, 2, 1, IR['d'])
    c.r(x + 8, y + 9, 3, 2, WD['a']); c.r(x + 25, y + 12, 2, 3, WD['a'])
def posters(c): # masanın üstü: çocuğun resimleri, uzay posteri
    a, y = DX - 22, M + 12; c.r(a - 1, y - 1, 20, 28, O); c.r(a, y, 18, 26, '26304E'); c.r(a, y, 18, 1, '3E4A70')
    for j, (u, v) in enumerate(((6, 6), (4, 10), (3, 12), (3, 12), (3, 12), (4, 10), (6, 6))): c.r(a + u, y + 8 + j, v, 1, 'C4835E' if j < 4 else '9A5E48')
    c.r(a + 1, y + 12, 16, 1, 'E4C27C'); [c.p(a + u, y + v, 'E4DCF0') for u, v in ((3, 3), (13, 5), (9, 2), (15, 18), (2, 18))]; c.r(a + 3, y + 21, 12, 1, 'E4DAC2'); c.r(a + 5, y + 23, 8, 1, '8C94A8')
    for e, f, k in ((a + 24, y + 2, 0), (a + 31, y + 15, 1)): # iki çizim
        c.r(e - 1, f - 1, 14, 12, O); c.r(e, f, 12, 10, 'EDE5D0'); c.r(e, f + 9, 12, 1, 'BDB299'); c.r(e + 5, f - 1, 2, 2, 'D87A68')
        if k: c.r(e + 2, f + 6, 8, 1, '5E8656'); c.r(e + 5, f + 3, 2, 3, '7A5638'); c.r(e + 4, f + 1, 4, 3, '7A9A5E')
        else: c.r(e + 2, f + 7, 8, 1, '7A9A5E'); c.r(e + 3, f + 4, 4, 3, 'C4835E'); c.r(e + 2, f + 3, 6, 1, '8E4A44'); c.r(e + 8, f + 1, 2, 2, 'E0B040')
def S_bag(c): ell(c, W3 - 34, FL + 44, 11, 3, .6); bag(c, W3 - 38, FL + 44)
def outline(c, keep): # siyah kenarı, komşu rengin koyusuna çevirir
    o = X(O); D0 = dict(c.d); lum = lambda v: v[0] + v[1] + v[2]
    for (x, y), v in D0.items():
        if tuple(v) != tuple(o) or (x, y) in keep: continue
        n = [D0[q] for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1), (x + 1, y + 1), (x - 1, y - 1)) if q in D0 and lum(D0[q]) > 75]
        if n: c.d[x, y] = tuple(max(o[t] * .9, sum(q[t] for q in n) / len(n) * .30) for t in range(3))
BAY = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def light(c, amb, lamps, skip, st=9): # lamps: (x, y, rx, ry, renk, güç, koşul); kademeli, hafif titremeli piksel ışık
    for (x, y), v in list(c.d.items()):
        if (x, y) in skip: continue
        k = list(amb)
        for a, b, rx, ry, col, g, ok in lamps:
            if ok and not ok(x, y): continue
            q = max(0, 1 - (((x - a) / rx) ** 2 + ((y - b) / ry) ** 2) ** .5); q = min(1, int(q * st + BAY[y % 4][x % 4] / 16 * .8) / st) * g
            for t in range(3): k[t] += col[t] * q
        c.d[x, y] = tuple(min(255, v[t] * k[t]) for t in range(3))
def build(kg, kp, evening=True):
    c = C(); shell(c); sit = cocuk_ev.ACT[-1]
    for m in WINS: window(c, m, evening)
    posters(c)
    for i in range(66): c.mul(CX - 32 + i, M + 32, .7); c.mul(CX - 32 + i, M + 33, .82)
    cabinet(c, CX, M + 8, '')
    rug(c)
    under(c, SX - 24, FL + 10, 48); [c.mul(SX + 26 + i, j, .72) for i in range(4) for j in range(M + 12, FL)]
    kitaplik.body(c, SX, FL + 10 - 68); kitaplik.fill(c, SX, FL + 10 - 68)
    under(c, CX - 52, TVB, 104); t = stand(c, CX, TVB, 104); ba = t + 5; [c.mul(CX + 25 + i, ba - 1 - j, .7) for i in range(3) for j in range(30)]
    tv(c, CX, ba, 48, 36, evening, 0); tower(c, CX - 50, ba, (5, 2, 0, 1), (0, 1, 0, 1)); case(c, CX - 39, ba); console_k(c, CX + 28, ba - 1, 'o')
    under(c, DX - 27, FL + 16, 54); full3(c, DX, FL + 16); lamp(c, DX + 10, FL + 16 - 26, evening); ell(c, DX + 1, FL + 24, 11, 3, .7); chair4(c, DX, FL + 24)
    S.floor_toys.__globals__['O'] = O
    bed(c, 11, FL + 72); stand_n(c, 12, FL + 104)
    S_bag(c); chest(c, W3 - 11 - 34, FL + 106)
    ell(c, CX + 44, FL + 82, 26, 4, .72); S.floor_toys(c, CX + 20, FL + 82)
    cushion(c, CX - 17, FL + 52, ('3E5A66', '5A7C88', '84A4AC')); cushion(c, CX + 19, FL + 52, ('8E6430', 'B98A48', 'D8B070'))
    keep = set()
    for j in range(24):
        for i in range(16):
            if sit[j][i] != '.': q = (CX - 25 + i, FL + 27 + j); c.p(*q, kp[sit[j][i]]); keep.add(q)
    outline(c, keep)
    # kendi ışığı olanlar kararmaz: ekran, abajur, pencere göğü, lamba ucu
    scr = {(x, y) for x in range(CX - 17, CX + 17) for y in range(ba - 30, ba - 7)}
    shade = {(x, y) for x in range(10, 34) for y in range(FL + 65, FL + 77) if q_in(c, x, y)}
    win = {(x, y) for m in WINS for x in range(m - 12, m + 12) for y in range(M + 17, M + 49) if abs(x - m) < 8}
    def beam(x, y): # pencereden yere düşen eğik, çıtalı ışık
        for m in WINS:
            r = y - FL - 1; a = x - (m - 11) - r // 2
            if 0 <= r < 30 and 0 <= a < 22 and a not in (10, 11) and r not in (14, 15): return True
        return False
    g = (1.0, .55, .22) if evening else (.42, .38, .20)
    BM = (0, 0, 1e6, 1e6, g, .42 if evening else 1, beam)
    if evening: light(c, (.70, .67, .80), [
        (22, FL + 72, 74, 60, (.80, .52, .16), 1.0, None), (DX + 8, FL + 2, 58, 44, (.72, .52, .18), .95, None),
        (CX, FL + 26, 92, 62, (.30, .44, .54), 1.0, lambda x, y: y > FL - 8), (CX, ba - 18, 62, 44, (.24, .34, .44), .8, lambda x, y: y <= FL - 8), BM], scr | shade | win)
    else: light(c, (.97, .96, .98), [(m, FL + 6, 90, 74, (.26, .22, .10), 1, None) for m in WINS] + [BM], win)
    return c, ba
def q_in(c, x, y): v = c.d[x, y]; return v[0] > 200 and v[1] > 130 and v[2] < 180
if __name__ == '__main__':
    kg, kp = kid(); D = 'docs/mockups/5d/oda/'
    for n, ev in (('oda_yeni_aksam.png', True), ('oda_yeni_gunduz.png', False)):
        c, _ = build(kg, kp, ev); big([[c.d.get((x, y), (0, 0, 0)) for x in range(W3)] for y in range(H3)], D + n, 4)
