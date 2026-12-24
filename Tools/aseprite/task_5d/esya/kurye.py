# Gizemli kurye taslağı (4. paket). python .../kurye.py <geçici klasör> [gif] → docs/mockups/5d/sokak/kurye.gif, kurye_kareler.png, kurye_parca.png
import math, random, sys
import kargo_parca as K
from kargo_parca import courier as _cur, van as _van
import ev_onu as E, tv2
from sahne_ortak import sheet, gif, TMP
import sokak as S
from sokak import *
CX0, CW = OX, 400 # görünen parça
def lit2(d, em_, x0, w): # lit'in yalnız görünen parçası
    L = [q for q in E.LAMPS if q[0] + q[2] > x0 and q[0] - q[2] < x0 + w]; px = [[(0, 0, 0)] * w for _ in range(H)]
    for y in range(H):
        for x in range(x0, x0 + w):
            v = d.get((x, y), (0, 0, 0))
            if (x, y) in em_: px[y][x - x0] = v; continue
            r, g, b = E.AMB
            for a, e, rx, ry, k in L if y > 78 else ():
                if abs(x - a) < rx and abs(y - UP - e) < ry:
                    q = math.hypot((x - a) / rx, (y - UP - e) / ry)
                    if q < 1: t = (1 - q) * 5; t = (int(t) + (1 if t % 1 > bay(x, y) else 0)) / 5; r += k[0] * t; g += k[1] * t; b += k[2] * t
            px[y][x - x0] = (min(255, v[0] * r), min(255, v[1] * g), min(255, v[2] * b))
    return px
E.tv2.W, E.tv2.H = S.W, H; c = scene(False); keep = dict(c.d); EMB = set(EM)
BG = {0: lit2(c.d, EMB, CX0, CW)}
LAMPS0 = E.LAMPS
LM = lit2({(x, y): (127.5,) * 3 for x in range(CX0, CX0 + CW) for y in range(H)}, set(), CX0, CW); LM = [[tuple(min(1.2, v / 127.5) for v in p) for p in r] for r in LM]
c.ox = OX; E.edge = S.edge; tree(c, 44, 176); TREE = {(x - CX0, y): v for (x, y), v in c.d.items() if keep.get((x, y)) is not v and y < 150}; t0 = {q: v for q, v in c.d.items() if keep.get(q) is not v and q[1] >= 150}
for (x, y), v in t0.items(): l = LM[y][x - CX0]; BG[0][y][x - CX0] = tuple(p * q for p, q in zip(v, l))
c.d = dict(keep); bike(c, 262, DB + 9)
for (x, y), v in c.d.items():
    if keep.get((x, y)) is not v and CX0 <= x < CX0 + CW: BG[0][y][x - CX0] = tuple(p * q for p, q in zip(v, LM[y][x - CX0]))
for op in (1, 2, 3): # kapı açılınca
    c.d = dict(keep); EM.clear(); EM.update(EMB); door(c, op); porch(c); steps(c); E.LAMPS = LAMPS0 + [(OX + 200, 150, 44, 38, (.6, .40, .15))]
    b = lit2(c.d, set(EM), CX0, CW); BG[op] = [list(r) for r in BG[0]]
    for y in range(74 + UP, 190 + UP):
        for x in range(150, 250): BG[op][y][x] = b[y][x]
E.LAMPS = LAMPS0; c.ox = 0
# ---- eski, yazısız, farları sönük kamyonet
def van(t=0, drv=True):
    d = _van(t, False); g = {}; rnd = random.Random(2)
    for (x, y), v in d.items():
        if 59 < x < 76 and 8 < y < 23: v = d[(56 if x < 60 else 70, 6)] # amblem yok
        if 26 < y < 33 and v[2] > v[0] + 20 and x > 2: v = X('CFC8C4') # şerit yok
        if v == X('FFF2C0'): v = X('4A4A48') # far sönük
        if v == X('BCB4C4') or v == X('8A8698'): v = X('6E7072' if v == X('BCB4C4') else '4E5054') # paslı jant
        elif y < 44 and lum(v) > 100: l = lum(v) / 218; v = tuple(p * l for p in (112, 118, 112))
        g[x, y] = v
    for j in range(14): # cam: içerisi görünmez
        for i in range(34):
            if g.get((i, 5 + j)) and i < 31 and d[(i, 5 + j)] in [X(k) for k in ('5E5482', '7A5C84', '9A6680', 'BC7672', 'D88C66', 'F2D0B0')]: g[i, 5 + j] = X('1C222C' if (i + j) % 13 > 1 else '3C4858')
    for x, y, n in ((40, 36, 26), (70, 38, 30), (97, 30, 18), (8, 34, 14), (92, 6, 10)): # pas ve çamur
        for _ in range(n): a, b = x + rnd.randrange(-6, 7), y + rnd.randrange(-3, 4); g.get((a, b)) and lum(g[a, b]) > 50 and b < 41 and g.__setitem__((a, b), X(rnd.choice(('7A5238', '66452F', '58504A'))))
    for x in range(50, 90, 1): lum(g[x, 24]) > 50 and g.__setitem__((x, 24), X('5C625C')) # uzun çizik
    return g
VAN = [van(i) for i in range(5)]
# ---- kurye: yüzü gölgede, uzun koyu mont, eldiven
K.CP.update({'c': '46566A', 'C': '303C4C', 'h': '24222A', 's': '26242C', 'S': '1E1C24', 'K': '26242C', 'm': '1E1C24', 't': '6A5A44', 'T': '504432', 'w': '4A4E54', 'p': '33363E', 'P': '25272E', 'k': '4A3A30', 'l': '6A5A44'})
CAP = {q: 0 for q in ()}
def courier(d, step=-1):
    g = _cur(d, step)
    b = 1 if step >= 0 and step % 2 else 0
    for j in range(9, 13): # burnuna kadar atkı
        for i in range(3, 13):
            if (i, j - b + 1) in g and (d == 'b' and j > 10 or d != 'b') and not (j < 12 and g[i, j - b + 1] == X('161018')): g[i, j - b + 1] = X('8A4A40' if j % 2 else 'A25C4C')
    if d != 'b': # gölgenin içinde iki küçük parıltı
        for i in ((5, 10) if d == 'f' else (10,)): g[i, 8 - b + 1] = X('A8B4BC')
    return g
BC = {'#': '1C1612', 'q': 'C49C6C', 'e': 'D0AA7A', 'b': 'A67E50', 'B': '84623C', 'm': '8E6A42', 'l': 'E6D9B4', 'L': 'D8C89C', 'g': 'DCECF8', 'd': '6E5030', 'w': 'E8E2D2', 't': '9A9488'}
def pack(glow=0, tilt=0): # ezik karton kutu, 22x16: kat kat eğri bant, yırtık etiket; glow: kapağın aralığından sızan ışık
    R = '''...#################..
..#qqqqqqllqqqqqqqqq#.
.#qqqqqqqllqqqqqqqqqq#
.#mmmmmmmmmmmmmmmmmmm#
#qqqqqqqqllqqqqqqqqqq#
#qqqqqqqqllqqqqqqqqqd#
#eeeeeeeelleeeeeeeeed#
#bbbbbbbbllbbbbbbbbbB#
#bwwwwwbbllbbbbbLLLbB#
#bwttwwbbLLbbbLLLbbbB#
#bwwwwbbbllLLLLbbbbbB#
#bwwwbbbLLLLbbbbbbbBB#
#bbbLLLLLllbbbbbbbbBd#
#bLLLbbbbllbbbbbbbBB#.
#BBBBBBBBLLBBBBBBBB#..
.##################...'''.split(); g = {}
    for j, r in enumerate(R):
        for i, ch in enumerate(r):
            if ch != '.': g[i + (tilt if j < 4 else 0), j] = X(BC[ch])
    if glow:
        for i in range(2, 21): g[i + tilt, 3] = tuple(int(p * (1 - glow) + q * glow) for p, q in zip(X(BC['m']), X(BC['g'])))
    return g
KID, WALK = sheet('PlayerHome', 16), sheet('HomeWalk', 18)
def put(px, g, x, y, flip=0, k=1):
    for (i, j), v in g.items():
        a, b = x + (flip - 1 - i if flip else i), y + j + UP
        if 0 <= a < CW and 0 <= b < H: l = LM[b][a]; px[b][a] = tuple(min(255, p * q * k) for p, q in zip(v, l))
def dim(px, cx, cy, rx, ry, a=.42):
    for j in range(-ry, ry + 1):
        for i in range(-rx, rx + 1):
            x, y = cx + i, cy + j + UP
            if 0 <= x < CW and 0 <= y < H and (i / rx) ** 2 + (j / ry) ** 2 <= 1: px[y][x] = tuple(min(255, max(0, p * (1 - a) + q * a)) for p, q in zip(px[y][x], (22, 24, 38)))
def glow(px, cx, cy, r, col, k):
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            x, y = cx + i, cy + j + UP; q = 1 - math.hypot(i, j * 1.5) / r
            if q > 0 and 0 <= x < CW and 0 <= y < H: q = (int(q * 4) + (1 if q * 4 % 1 > bay(x, y) else 0)) / 4 * k; px[y][x] = tuple(min(255, p + s * q) for p, s in zip(px[y][x], col))
def man(px, g, x, y, w=16, h=31, flip=False): dim(px, x, y, 7, 2); put(px, g, x - w // 2, y - h + 1, w if flip else 0)
def arrow(px, x, y, t): # hedefin üstünde küçük ok
    y += t // 3 % 2
    for j, n in enumerate((9, 9, 7, 5, 3, 1)):
        for i in range(-(n // 2) - 1, n // 2 + 2): px[y + j + UP][x + i] = X(O) if abs(i) > n // 2 or j == 0 else X('F8F4E8')
def keyE(px, x, y):
    for j in range(12):
        for i in range(12): px[y + j + UP][x + i] = X(O) if i in (0, 11) or j in (0, 11) else X('F4F0E8') if j < 9 else X('B8B0B8')
    for j, r in enumerate(('1111', '1...', '111.', '1...', '1111')):
        for i, q in enumerate(r):
            if q == '1': px[y + 2 + j + UP][x + 4 + i] = X('1E1A28')
VB, BX, FR = 240, 214, []
def sway(px, t):
    for (x, y), v in TREE.items():
        k = (150 - y) / 120; a = x + round(1.5 * k * math.sin(t * .22 + y * .02) + .5 * k * math.sin(t * .5 + x * .08))
        if 0 <= a < CW: px[y][a] = tuple(p * q for p, q in zip(v, LM[y][a]))
    rows = [list(px[y]) for y in range(H)] # tarh ve çalıların üstü bir piksel oynar
    for x0, x1, y0, y1, ph in ((104, 168, 126, 136, 0), (232, 264, 126, 136, 1), (330, 398, 142, 162, 2), (116, 160, 111, 118, 3)):
        for y in range(y0 + UP, y1 + UP):
            s = round(.9 * math.sin(t * .3 + ph + (y1 + UP - y) * .06) * (y1 + UP - y) / (y1 - y0))
            if s:
                for x in range(x0 + 1, x1 - 1):
                    if not 366 < x < 380: px[y][x] = rows[y][x - s] # sokak lambası yerinde durur
def truck(px, x, t): dim(px, x + 53, VB + 1, 54, 4, .5); put(px, VAN[t % 5], x, VB - 51)
def box_(px, m=0, g=0): # m: kıpırtı
    dim(px, BX, 147, 12, 2)
    if g: glow(px, BX, 140, 20, (70, 100, 130), g)
    put(px, pack(g, m), BX - 11, 133 - abs(m))
def cut(n, fn, op=0):
    for t in range(n): px = [list(r) for r in BG[op(t) if callable(op) else op]]; sway(px, len(FR)); fn(px, t); FR.append([[tuple(min(255, max(0, int(v))) for v in p) for p in r] for r in px])
VX = 252; MARK = {}
ease = lambda k: 1 - (1 - k) ** 2
cut(12, lambda px, t: None)
cut(24, lambda px, t: truck(px, round(402 + (VX - 402) * ease((t + 1) / 24)), 23 - t))
MARK['1'] = len(FR); cut(8, lambda px, t: truck(px, VX, 0))
def carry(px, g, x, y, dx): man(px, g, x, y, flip=True); put(px, pack(), x + dx - 11, y - 20) # kutu kollarının ucunda, gövdeden uzakta
cut(12, lambda px, t: (carry(px, courier('s', t // 2), 262 - t * 4, 213, -15), truck(px, VX, 0)))
MARK['2'] = len(FR); cut(5, lambda px, t: (truck(px, VX, 0), carry(px, courier('s'), 214, 213, -15))) # durur, sokağa bakar
cut(5, lambda px, t: (truck(px, VX, 0), man(px, courier('s'), 208, 213), put(px, pack(), 210, 193)))
def up_(px, t): truck(px, VX, 0); y = 210 - t * 4; put(px, pack(), 191, y - 27); man(px, courier('b', t), 202, y)
cut(14, up_)
MARK['3'] = len(FR); cut(6, lambda px, t: (truck(px, VX, 0), box_(px), man(px, courier('b'), 198, 156)))
cut(6, lambda px, t: (truck(px, VX, 0), box_(px, (0, 1, -1, 1, 0, 0)[t], (0, .9, 1, .8, .4, .1)[t]), man(px, courier('b'), 198 - (0, 0, 4, 7, 8, 8)[t], 156 + (0, 0, 2, 4, 4, 4)[t]))) # kutu kıpırdar, kurye sıçrar
MARK['4'] = len(FR) - 4
cut(9, lambda px, t: (truck(px, VX, 0), box_(px), man(px, courier('f', t), min(204, 192 + t * 3), 160 + t * 6)))
MARK['5'] = len(FR); cut(6, lambda px, t: (box_(px), man(px, courier('s', t), 208 + t * 9, 213 - t % 2), truck(px, VX, 0)))
cut(3, lambda px, t: (box_(px), truck(px, VX - t % 2, 0)))
cut(12, lambda px, t: (box_(px), truck(px, round(VX - 380 * ((t + 1) / 12) ** 1.6), t * 2), [dim(px, min(399, VX + 100 - 30 * n), VB - 2 + n, 7, 3, -.12) for n in range(3)]))
cut(10, lambda px, t: box_(px))
MARK['6'] = len(FR) + 2; cut(8, lambda px, t: box_(px, (0, 1, -1, 1, -1, 0, 0, 0)[t], (0, .8, 1, 1, .8, .5, .3, .1)[t]))
cut(4, lambda px, t: box_(px), lambda t: min(3, t))
cut(7, lambda px, t: (man(px, WALK[6 + t % 4], 188, 133 + t * 2, 18, 24), box_(px)), 3)
MARK['7'] = len(FR) + 4; cut(16, lambda px, t: (man(px, KID[t // 5 % 2], 188, 147, 16, 24), box_(px, (0, 0, 1, -1)[t % 4] if t < 4 else 0, .35 + .25 * math.sin(t * .8)), arrow(px, BX, 118, t)), 3)
CROP = lambda px: px[62:262]
if __name__ == '__main__':
    P = [FR[min(MARK[k], len(FR) - 1)] for k in '12345'] + [FR[MARK['7']]]; cr = lambda px: [r[130:390] for r in px[84:264]]; sp = [(16, 18, 24)] * 4
    rows = []
    for a in (0, 3): rows += [sum((cr(p)[y] + sp for p in P[a:a + 3]), []) for y in range(180)] + [sp * (264 * 3 // 4)] * 4
    big(rows, OUT + 'kurye_kareler.png', 2)
    px = [[X('4C5560')] * 250 for _ in range(66)]
    def raw(g, x, y):
        for (i, j), v in g.items(): px[y + j][x + i] = v
    raw(VAN[0], 4, 8); raw(courier('f'), 116, 28); raw(courier('s'), 138, 28); raw(courier('b'), 160, 28); raw(pack(), 186, 42); raw(pack(1, 1), 216, 42)
    big(px, OUT + 'kurye_parca.png', 4); print(len(FR), MARK)
    if len(sys.argv) > 2: gif([CROP(f) for f in FR], OUT + 'kurye.gif')
