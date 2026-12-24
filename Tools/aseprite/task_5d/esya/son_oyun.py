# 13. paketin oyundaki parçaları (çizimler son_sahne.py). python Tools/aseprite/task_5d/esya/son_oyun.py <geçici klasör> → Assets/Art/Aseprite/
# HomeKasetTak: oda tuvalinde konsola takılı kaset (ConR...ConD) ve kilidi açılmış kasetin ekranı (ReadyR...) · HomeKucak: elde taşınan kaset, 0 elleriyle, 1 düz (ayak altta)
# SonKaset: Big, Dusty, Grey · EvKoridorSon: açık dış kapı ve yere düşen ışık · SonEkran: TV'nin görüntüsü (64 ppu), liste zemini ve cam · SonEkranUzak: aynısı uzaktan
# HomeCocukYuzRenk: gerçek evdeki çocuğun yüzleri
import math
import son_sahne as S, pilot as PL, kaset, tv2
from parcala import ase, W0, H0
from sahne_ortak import sheet
from tv2 import C
from maskot import X
KEYS = 'rbyg'; COL = dict(r='FF5058', b='4A8CFF', y='FFC83C', g='4CD880')
def draw(f, w=40, h=40): tv2.W, tv2.H = w, h; c = C(); f(c); return dict(c.d)
at = lambda d, x, y: {(i + x, j + y): v for (i, j), v in d.items()}
small = lambda k: draw(lambda c: kaset.small(c, 4, 4, k, 10))
def cells(px, x0, y0, x1, y1, dx, dy): return {(x + dx, y + dy): px[y][x] for y in range(y0, y1) for x in range(x0, x1) if px[y][x]}
# ---- takma
L = []
for k in KEYS + 'd': L.append(('Con' + k.upper(), [{**at(small(k), 194, 59), **{(197 + i, 71): X('736D62') for i in range(12)}}]))
for k in KEYS: # koyu, ortası kendi renginde aydınlık ekran, ortada kaset
    d = {}; c = X(COL[k])
    for y in range(47, 72):
        for x in range(177, 208): q = max(0, .62 - .5 * math.hypot((x - 192) / 20, (y - 58) / 15)); q = (int(q * 8) + (1 if q * 8 % 1 > S.bay(x, y) else 0)) / 8; d[x - 26, y] = tuple(int(a + (b - a) * q) for a, b in zip((26, 18, 30), c))
    d = {q: v for q, v in d.items() if min(q[0] - 151, 181 - q[0]) + min(q[1] - 47, 71 - q[1]) >= 2} # köşeler yuvarlak
    L.append(('Ready' + k.upper(), [{**d, **at(small(k), 157, 49)}]))
ase('HomeKasetTak', W0, H0, L)
hands = {(x + i, 8 + j): X('E8ECF8') for x in (4, 14) for i in range(2) for j in range(3)}
ase('HomeKucak', 20, 16, [('Held' + k.upper(), [{**at(small(k), 1, 0), **hands}, at(small(k), 1, 0)]) for k in KEYS])
ase('SonKaset', 32, 32, [('Big', [draw(lambda c: kaset.large(c, 3, 3, 'd'))]), ('Dusty', [at(small('d'), 7, 7)]), ('Grey', [at(small('o'), 7, 7)])])
# ---- dış kapı: taslağın zemini koridordan (138, 11) kayık
px = [[(0, 0, 0)] * 384 for _ in range(240)]; S.exit_(px); door = cells(px, 184, 5, 230, 64, 138, 11); beam = {}
for y in range(64, 150):
    w = 23 + (y - 64) * .62; k = 1 - (y - 64) / 92
    for x in range(int(207 - w), int(207 + w) + 1):
        s = k * min(1, (w - abs(x - 207)) / 9); s = (int(s * 6) + (1 if s * 6 % 1 > S.bay(x, y) else 0)) / 6
        if s > 0: beam[x + 138, y + 11] = (int(255 * s), int(180 * s), int(100 * s), 255)
ase('EvKoridorSon', 660, 262, [('Door', [door]), ('Beam', [beam])])
# ---- televizyonun görüntüsü
SW, SH = 126, 100
def cut(x, y): u, v = min(x, SW - 1 - x), min(y, SH - 1 - y); return u < 6 and v < 6 and (6 - u) ** 2 + (6 - v) ** 2 > 38
def view(g, flip=False):
    sc = [[S.sky(x, y) for x in range(SW)] for y in range(SH)]; S.pil(sc, g, 63, 84, flip=flip); return {(x, y): sc[y][x] for y in range(SH) for x in range(SW) if not cut(x, y)}
FR = [view(PL.back(0)), view(PL.back(1)), view(PL.SI[0]), view(PL.front()), view(PL.front(1)), view(PL.front(blink=True)), view(S.wave(0)), view(S.wave(1))]
def listback():
    d = {(x, y): X('1A2242') for y in range(SH) for x in range(SW) if not cut(x, y)}
    d.update({(x, y): X('E8DDB8') for y in range(57, 72) for x in range(10, SW - 16)}); d.update({(x, y): X('303A64') for y in range(9, 89) for x in range(SW - 11, SW - 8)}); return d
glass = {}
for y in range(SH):
    for x in range(SW):
        if cut(x, y): continue
        q = (.88 if y % 2 else 1) * (1 - .22 * max(0, math.hypot((x - SW / 2) / SW * 1.7, (y - SH / 2) / SH * 1.7) - .7)); glass[x, y] = (0, 0, 0, int(255 * (1 - q)))
pad = lambda d: [d] * len(FR)
ase('SonEkran', SW, SH, [('View', FR), ('List', pad(listback())), ('Glass', pad(glass)), ('Thumb', pad({(x, y): X('C8CEE4') for y in range(9, 14) for x in range(SW - 11, SW - 8)}))], .1)
def far(up): # 32x25: baş, gövde, pelerin, havada el
    d = {}
    for y in range(25):
        for x in range(32):
            if min(x, 31 - x) + min(y, 24 - y) >= 2: d[x + 150, y + 47] = S.sky(int(x * 126 / 32), int(y * 4))
    rows = ('..hhh...', '.hGGGh..', '.hssshw.', '..sss.w.', 'cTTTTt..', 'cTTTT...', '.p..p...') if up else ('..hhh...', '.hGGGh..', '.hsssh.w', '..sss.w.', 'cTTTTt..', 'cTTTT...', '.p..p...')
    d.update({(162 + i, 60 + j): PL.P[ch] for j, r in enumerate(rows) for i, ch in enumerate(r) if ch != '.'}); return d
ase('SonEkranUzak', W0, H0, [('View', [far(0), far(1)])], .1)
faces = sheet('HomeCocukYuz', 1); ase('HomeCocukYuzRenk', 30, 28, [('Face', [{q: S.RENK.get(v[:3], v) for q, v in f.items()} for f in faces[:18]])], .1)
