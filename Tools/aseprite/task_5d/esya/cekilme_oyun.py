# İçeri çekilme ve uyanışın oyun dosyaları (taslağı icine_cekilme.py). python .../cekilme_oyun.py <geçici klasör>
# HomeCekilme (oda tuvali, 20 kare/sn): Back/Front ışık şeritleri, 0-47 dolanma, 48-71 sürüklenme, 72-93 camdan girme
# HomeCekilmeCocuk: son 46 karenin minderi ve çocuğu · HomeCekilmeIsik: odaya vuran dört renk · HomeCekilmeEkran: Swirl 12, HomeCekilmeKapan: Close 6
# HomeUyan: minderin önünde yatan beyaz çocuk, 0 gözü kapalı, 1 açık
import math
from sahne_ortak import *
import tv2, yuru, donus, parcala
from ortak import X
from parcala import build_layers, ase, W0, H0
tv2.W, tv2.H = W0, H0; L0 = build_layers()[0]; CU = L0['Cushion']
keep = parcala.cush4; parcala.cush4 = lambda c, x, *a: None if x == 166 else keep(c, x, *a); tv2.W, tv2.H = W0, H0; B1 = build_layers()[0]['Back']; parcala.cush4 = keep; tv2.W, tv2.H = W0, H0 # minder kalkınca altındaki halı: gölgesiz
RUG = {q: v for q, v in B1.items() if tuple(v) != tuple(L0['Back'][q])}; print('halı', len(RUG))
CX, CY = 166, 61; COL = [X(k)[:3] for k in ('E8505C', '4A8CF0', 'F0BC3C', '46C878')]; SIDE = (-1, -.45, .45, 1)
KID = sheet('PlayerHome', 16)
def dot(d, x, y, c, a=1.): # saydam tuvale boyar
    q = int(round(x)), int(round(y))
    if not (0 <= q[0] < W0 and 0 <= q[1] < H0) or a <= 0: return
    o = d.get(q, (0, 0, 0, 0)); b = o[3] / 255; n = a + b * (1 - a)
    d[q] = tuple(min(255, int((c[i] * a + o[i] * b * (1 - a)) / n)) for i in range(3)) + (int(n * 255),)
def shade(d, cx, y, w, a=.35):
    for j in range(-2, 3):
        for i in range(-w, w + 1):
            if (i / w) ** 2 + (j / 2.4) ** 2 < 1: dot(d, cx + i, y + j, (30, 22, 52), a)
def ribbon(d, n, t, grow, tx, ty, front):
    sx = CX - 11 + n * 7.3; sy = 69; side = SIDE[n]; L = 74; c = COL[n]; pts = []
    for i in range(int(L * grow) + 1):
        k = i / L
        if k < .68: q = k / .68; x = sx + (tx + side * 11 - sx) * q + side * 34 * math.sin(math.pi * q) + 2.2 * math.sin(q * 9 - t * .8 + n); y = sy + (ty - sy) * q + 1.6 * math.cos(q * 8 - t * .7 + n * 2); z = True
        else: q = (k - .68) / .32; an = (0 if side > 0 else math.pi) + q * 5.4 * (1 if side > 0 else -1); x = tx + 11 * math.cos(an); y = ty + 2 - q * 7 + 3 * math.sin(an) - n % 2; z = math.sin(an) >= 0
        pts.append((x, y, z))
    for (x0, y0, z), (x1, y1, _) in zip(pts, pts[1:]):
        if z != front: continue
        m = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5))
        for s in range(m):
            x, y = x0 + (x1 - x0) * s / m, y0 + (y1 - y0) * s / m
            dot(d, x, y - 1, c, .75); dot(d, x, y + 1, c, .75); dot(d, x + 1, y, c, .8); dot(d, x, y, tuple(p + (255 - p) * .55 for p in c))
def cushion(d, x, y): [dot(d, x - CX + i, y - 138 + j, v) for (i, j), v in CU.items()]
def body(d, g, cx, cy, k, rot):
    for v in range(-15, 16):
        for u in range(-15, 16):
            a, b = u / k, v / k
            for _ in range(rot % 4): a, b = b, -a
            c = g.get((round(7.5 + a), round(11.5 + b)))
            if c: dot(d, cx + u, cy + v, c)
back, front, kid = [], [], []
for i in range(48):
    t = i / 2; k = min(1, t / 17); b, f = {}, {}
    for n in range(4): g = max(0, min(1, k * 1.25 - n % 2 * .12)); ribbon(b, n, t, g, CX, 131, False); ribbon(f, n, t, g, CX, 131, True)
    back.append(b); front.append(f)
for i in range(24):
    t = i / 2; y = 137 - 30 * (t / 11) ** 1.6; j = int(t) % 2 * 2 - 1 if t < 5 else 0; b, f, m = {}, {}, {}
    shade(b, CX, round(y) + 2, 13); [ribbon(b, n, t + 24, 1, CX, y - 6, False) for n in range(4)]; [ribbon(f, n, t + 24, 1, CX, y - 6, True) for n in range(4)]
    cushion(m, CX + j, round(y)); [dot(m, 158 + j + p, round(y) - 24 + q, v) for (p, q), v in KID[39].items()]
    back.append(b); front.append(f); kid.append(m)
for i in range(22):
    t = i / 2; k = min(1, t / 10); b, f, m = {}, {}, {}; cy = 95 + (CY - 95) * k - 9 * math.sin(math.pi * k); cu = round(107 + min(1, t / 4) * 7)
    shade(b, CX, cu + 2, 12); cushion(m, CX, cu); body(m, KID[36 if t < 3 else 0], CX, cy, 1.05 - .72 * k, int(t // 2)) if i < 21 else None
    for n in range(4):
        x0 = CX - 11 + n * 7.3; s = SIDE[n]
        for q in (z / 28 for z in range(29)): dot(b, x0 + (CX + s * 9 * (1 - k) - x0) * q + s * 7 * math.sin(math.pi * q), 69 + (cy - 69) * q, COL[n], .9)
    for z in range(10):
        a = z * .9 + t * .5; r = 13 * (1 - k) + 3; [dot(f, CX + r * math.cos(a) + e, cy + r * .9 * math.sin(a), COL[z % 4], 1 - .3 * e) for e in (0, 1)]
    back.append(b); front.append(f); kid.append(m)
ase('HomeCekilme', W0, H0, [('Back', back), ('Front', front)], .05); ase('HomeCekilmeCocuk', W0, H0, [('Body', kid)], .05)
fan = {}
for y in range(H0):
    for x in range(W0):
        u, v = x - CX, (y - 66) * 1.15; g = 1 - math.hypot(u, v) / 205
        if g <= 0: continue
        a = math.atan2(abs(v) if v > -8 else -v, u) / math.pi; s = (1 - a) * 4 - .5; n = max(0, min(3, int(math.floor(s)))); f = min(1, max(0, s - n)); f = f * f * (3 - 2 * f); m = min(3, n + 1)
        g = math.ceil(g * 7 - ((x + y) % 2) * .5) / 7 * (.62 if y < 86 else 1); fan[x, y] = tuple(int((p * (1 - f) + q * f) * g) for p, q in zip(COL[n], COL[m])) + (255,)
ase('HomeCekilmeIsik', W0, H0, [('Fan', [fan])]); ase('HomeCekilmeHali', W0, H0, [('Rug', [RUG])])
IN = [(x, y) for x in range(31) for y in range(24) if min(x, 30 - x) + min(y, 23 - y) > 1]
def swirl(t):
    d = {}
    for x, y in IN:
        u, v = x - 15, (y - 11.5) * 1.25; r = math.hypot(u, v); c = COL[math.floor(math.atan2(v, u) / 6.2832 * 4 + r * .10 - t / 3) % 4]; w = round(max(0, 1 - r / 9) * 3) / 3; d[x, y] = tuple(int(p + (255 - p) * w) for p in c) + (255,)
    return d
def line(w, h): return {(15 + i, 11 + j): (240, 246, 255, 255) for i in range(-w, w + 1) for j in range(-h, h + 1) if (15 + i, 11 + j) in IN}
ase('HomeCekilmeEkran', 31, 24, [('Swirl', [swirl(t) for t in range(12)])]); ase('HomeCekilmeKapan', 31, 24, [('Close', [line(*q) for q in ((15, 8), (15, 4), (15, 1), (9, 0), (3, 0), (1, 0))])])
def lie(shut):
    g = dict(yuru.FR[7]); d = {}
    if shut:
        for x in (6, 12): g.pop((x, 10)); g[x, 10] = 'W'; g[x, 11] = 'G'
        for x in (5, 7, 11, 13): g[x, 11] = 'G' if g.get((x, 11)) == 'W' else g.get((x, 11), 'W')
    for j in range(-2, 3):
        for i in range(-13, 14):
            if (i / 13) ** 2 + (j / 2.4) ** 2 < 1: dot(d, 14 + i, 17 + j, (30, 22, 52), .35)
    for (i, j), c in g.items(): dot(d, 2 + j, 19 - i, X(donus.WP[c]))
    return d
ase('HomeUyan', 28, 20, [('Body', [lie(True), lie(False)])])
BG = {(x, y): (90, 80, 100) for x in range(W0) for y in range(H0)}
def show(*L):
    px = [[(70, 62, 84)] * W0 for _ in range(H0)]
    for d in L:
        for (x, y), v in d.items(): a = v[3] / 255 if len(v) > 3 else 1; px[y][x] = tuple(int(p * (1 - a) + q * a) for p, q in zip(px[y][x], v))
    return px
P = [show(back[i], kid[i - 48] if i > 47 else {}, front[i]) for i in (20, 46, 64, 76, 86)] + [show({(x + 150, y + 100): v for (x, y), v in lie(True).items()}, {(x + 150, y + 130): v for (x, y), v in lie(False).items()}, {(x + 20, y + 20): v for (x, y), v in swirl(0).items()})]
big([sum((p[y] for p in q), []) for q in (P[:3], P[3:]) for y in range(30, 160)], TMP + '/cek.png', 1)
