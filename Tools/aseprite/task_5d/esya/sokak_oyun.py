# Sokak → Unity (4. paket): EvOnu (sokak ve durağan eşyalar, ışıksız; "Glow" kendi ışığı olanlar), EvSokakOyun (kıpırdayanlar, 120x130, ayak 60,124),
# EvSokakBits (yaprak, taç yaprağı, nota), EvKurye, EvArac, EvPaket, EvKaset, EvOk. python .../sokak_oyun.py <denetim klasörü>
import math, random, sys
CHK = sys.argv[1]
from parcala import ase
import ev_onu as E, tv2
import kurye_parca as KP
import sokak as S
from sokak import *
from ev_onu import X
def reset(): E.W = S.W; tv2.W, tv2.H = S.W, H
reset(); REAL = E.shadow
def only_shadow(f): # eşyanın yalnız yerdeki gölgesi
    def g(c, *a, **k):
        t = SC(); args = []; em_ = set(EM); E.shadow = S.shadow = lambda c_, *q: args.append(q); f(t, *a, **k); E.shadow = S.shadow = REAL; EM.clear(); EM.update(em_); [REAL(c, *q) for q in args]
    return g
NONE = lambda *a, **k: None
names = dict(tree=0, tree2=0, bush=0, bike=0, mailbox=0, streetlamp=0, sign=0, bin_=0, hydrant=0, barrier=0, hedge=1, lowwall=1, fence_w=1, cat=1, bed=1)
keep = {n: getattr(S, n) for n in names}
for n, k in names.items(): setattr(S, n, NONE if k else only_shadow(keep[n]))
def split(c): return {q: v for q, v in c.d.items() if q not in EM}, {q: v for q, v in c.d.items() if q in EM}
c = S.scene(); [setattr(S, n, f) for n, f in keep.items()]
for a, b in ((106, 150), (276, 284), (0, 0)): pass
for x in range(S.W): # çitlerin dibine ince gölge
    if any(a <= x < b for a, b in ((0, 106), (150, 276), (284, 398), (444, 556), (562, 738), (782, 956), (964, 1056), (1246, 1352), (1398, S.W))): [c.mix(x, YF + 1 + j, '1C2030', .45 - j * .1) for j in range(4)]
back, bglow = split(c); L = [('Back', back), ('BackGlow', bglow)]
def alone(f, ox=0): # eşya boş tuvalde
    EM.clear(); t = SC(); t.ox = ox; E.shadow = S.shadow = NONE; f(t); E.shadow = S.shadow = REAL; return split(t)
def item(n, f, ox=0):
    a, g = alone(f, ox); L.append((n, a)); g and L.append((n + 'Glow', g))
def fences(c):
    hedge(c, 0, 106, YF, 1); hedge(c, 150, 276, YF, 2); lowwall(c, 284, 398, YF); lowwall(c, 444, 556, YF); fence_w(c, 562, 956, YF, (738, 782)); hedge(c, 964, 1056, YF, 3); lowwall(c, 1246, 1352, YF); lowwall(c, 1398, S.W - 1, YF)
item('Fence', fences); item('Sign', lambda c: sign(c, 210, 180)); item('Bin', lambda c: bin_(c, 526, 176, '4A6E64')); item('Hydrant', lambda c: hydrant(c, 1160, YF + 15))
item('Lamps', lambda c: [streetlamp(c, x + 20, YS + 14) for x in POSTS if x != 912])
item('BarrierA', lambda c: (barrier(c, 0, YS + 13), barrier(c, S.W - 44, YS + 13))); item('BarrierB', lambda c: (barrier(c, 10, YS + 54), barrier(c, S.W - 56, YS + 54)))
# açılan kapı: ışığı içinde, kapının kendi alanı
for op in (1, 2, 3):
    EM.clear(); t = SC(); t.ox = OX; door(t, op); L.append((f'Door{op}', {q: v if q in EM else tuple(p * k for p, k in zip(v, (.95, .88, .88))) for q, v in t.d.items() if OX + 183 <= q[0] < OX + 217 and DB - 55 + UP <= q[1] < DB + UP}))
ase('EvOnu', S.W, H, [(n, [d]) for n, d in L])
full = {}; [full.update(d) for n, d in L if not n.startswith('Door')]
big([[full.get((x, y), (255, 0, 255)) for x in range(S.W)] for y in range(H)], CHK + '/evonu_duz.png', 1)
# ---- kıpırdayanlar
CW_, CH, FX, FY, N = 120, 130, 60, 124, 24
tv2.W, tv2.H = 400, 400
def small(f): # f(c): ayağı (200, 200)'e çizer → küçük tuval; [düz, ışıklı]
    EM.clear(); t = SC(); t.ox = 0; E.W = 400; E.shadow = S.shadow = NONE; f(t); E.shadow = S.shadow = REAL
    m = lambda d: {(x - 200 + FX, y - 200 - UP + FY): v for (x, y), v in d.items()}
    a, g = split(t); return m(a), m(g)
def shear(d, fn): return {(x + fn(y), y): v for (x, y), v in d.items()}
def plant(d, top, base, amp, rough): # 0-11 rüzgâr (başa döner), 12-15 sarsılma
    k = lambda y: max(0, min(1, (base - y) / (base - top)))
    wind = [shear(d, lambda y, t=t: round(amp * k(y) * math.sin(t * math.pi / 6 + (base - y) * .025))) for t in range(12)]
    return wind + [shear(d, lambda y, s=s: round(s * k(y))) for s in (rough, -rough, rough * .5, -rough * .5)]
O_ = [] # (katman, kareler)
trunk = lambda d, y0: ({q: v for q, v in d.items() if q[1] >= y0}, {q: v for q, v in d.items() if q[1] < y0})
def tre(n, f, cut):
    low, up = trunk(small(f)[0], FY - cut); fr = plant(up, FY - 96, FY - cut, 1.7, 2.4); O_.append((n, [{**low, **g} for g in fr]))
tre('Tree', lambda c: tree(c, 200, 200), 40); tre('TreeA', lambda c: tree2(c, 200, 200, 21), 40); tre('TreeB', lambda c: tree2(c, 200, 200, 23), 40); tre('TreeC', lambda c: tree2(c, 200, 200, 25), 40)
W_, Y_, P_ = ('E8E8F0', 'FFFFFF'), ('F0C868', 'FFF0B0'), ('E07868', 'F8B098')
for n, (rx, ry, s, fl) in dict(BushA=(20, 11, 6, W_), BushB=(17, 10, 7, W_), BushC=(11, 7, 9, None), BushD=(14, 9, 31, None), BushE=(15, 10, 33, Y_), BushF=(18, 9, 35, P_), BushG=(14, 9, 37, None)).items():
    O_.append((n, plant(small(lambda c: bush(c, 200, 200, rx, ry, s, fl))[0], FY - 2 * ry, FY, 1.1, 1.6)))
for n, (w, s) in dict(BedA=(60, 1), BedB=(26, 2), BedC=(62, 5), BedD=(46, 8)).items():
    low, up = trunk(small(lambda c: bed(c, 200 - w // 2, 200, w, s))[0], FY - 4); O_.append((n, [{**low, **g} for g in plant(up, FY - 13, FY - 4, 1.2, 1.8)]))
def mail(k): # 0 kapalı, 1 aralık, 2 açık: içinde zarf
    def f(c):
        mailbox(c, 200, 200)
        if k: # ön kapak öne düşer, ağzı görünür
            c.r(192, 168, 17, 11, O); c.r(193, 169, 15, 9, '26303C')
            if k == 2: c.r(194, 171, 11, 6, 'F0ECE0'); c.r(194, 171, 11, 1, 'FFFFFF'); [c.p(194 + i, 171 + min(i, 10 - i) // 2, 'A8A49C') for i in range(11)]; c.r(203, 174, 2, 2, 'C85A4C')
            h = 2 if k == 1 else 6; c.r(191, 179, 19, h, O); c.r(192, 179, 17, h - 1, '7C9CB8'); c.r(192, 179, 17, 1, 'A8C4D4')
    return small(f)[0]
O_.append(('Mail', [mail(0), mail(1), mail(2)]))
def bk(k): # gidonu ve zili titrer
    d = small(lambda c: bike(c, 182, 200))[0]; bell = {(FX - 18 + 29 + i, FY - 32 + j): X(v) for i, j, v in ((0, 1, O), (1, 0, O), (2, 1, O), (1, 1, 'F0D070'), (0, 2, O), (1, 2, 'C89840'), (2, 2, O))}
    up = {q: v for q, v in d.items() if q[1] < FY - 24 and q[0] > FX + 2}; rest = {q: v for q, v in d.items() if q not in up}
    return {**rest, **{(x + k, y): v for (x, y), v in {**up, **bell}.items()}}
O_.append(('Bike', [bk(0), bk(1), bk(-1)]))
a, g = small(lambda c: streetlamp(c, 200, 200)); O_.append(('Lamp', [a, a, {**a, **{q: X('6A6870') for q in g}}])); O_.append(('LampGlow', [g, {q: X('B09A70') for q in g}, {}]))
ring = [{}]
for r in (4, 6, 8, 10): ring.append({(FX + round(s * r * math.cos(t * .12)), FY - 20 + round(r * math.sin(t * .12))): X('FFF2C0') for t in range(-6, 7) for s in (-1, 1)})
O_.append(('BellGlow', ring))
CAT = {'uyku': '''................
..........#..#..
..........#o##o#
...######.#oooo#
..#oOoOoo##ooKoK
.#oooooooooooow#
#oooooooooooooo#
################''', 'nefes': '''................
..........#..#..
....####..#o##o#
..##oOoO###oooo#
.#oooooooo#ooKoK
.#oooooooooooow#
#oooooooooooooo#
################''', 'kalk': '''..........#..#..
..........#o##o#
..........#oooo#
...######.#gKgK#
..#oOoOoo##owwo#
.#ooooooooooooo#
#ooooooooooooow#
################''', 'bak': '''..........#..#..
..........#o##o#
..........#oooo#
...######.#KgKg#
..#oOoOoo##owwo#
.#ooooooooooooo#
#ooooooooooooow#
################''', 'esne': '''..........#..#..
..........#o##o#
..........#oKoK#
...######.#owwo#
..#oOoOoo##oPPo#
.#ooooooooooPPo#
#ooooooooooooow#
################'''}
cp = {'#': O, 'o': 'D8904C', 'O': 'A8622E', 'K': '1E1A28', 'w': 'F4E4CC', 'g': 'B8D870', 'P': 'C86A6A'}
O_.append(('Cat', [{(FX - 8 + i, FY - 8 + j): X(cp[ch]) for j, r in enumerate(CAT[n].split('\n')) for i, ch in enumerate(r) if ch != '.'} for n in ('uyku', 'nefes', 'kalk', 'bak', 'esne')]))
def ball(x, y, t, r=4): # basket topu, ayak y'de
    d = {}
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            q = math.hypot(i, j)
            if q <= r + .3: d[round(x) + i, round(y) - r + j] = X(O) if q > r - .6 else X('E89050') if i + j < -2 else X('8A4420') if (i == 0 if t % 2 else j == 0) else X('D07034')
    return d
HX, HY = 76, FY - 90 # potanın çemberi (tuval)
fr = [ball(52, FY, 0)]
for t in range(1, 10): k = t / 9; fr.append(ball(52 + (HX - 52) * k, FY - (FY - HY - 2) * k - 34 * 4 * k * (1 - k) * .55, t))
for t in range(1, 6): k = t / 5; fr.append(ball(HX, HY + 4 + (FY - HY - 4) * k * k, t))
for t in range(1, 9): k = t / 8; fr.append(ball(HX - (HX - 52) * k, FY - abs(math.sin(k * math.pi * 2)) * 22 * (1 - k), t))
O_.append(('Ball', fr)); print('top', len(fr))
pad = lambda f: f + [{}] * (N - len(f)); ase('EvSokakOyun', CW_, CH, [(n, pad(f)) for n, f in O_], .2)
px = [[X('5A7058')] * (CW_ * 8) for _ in range(CH * 4)]
for i, (n, f) in enumerate(O_[:32]):
    for (x, y), v in f[min(2, len(f) - 1)].items():
        if 0 <= x < CW_ and 0 <= y < CH: px[i // 8 * CH + y][i % 8 * CW_ + x] = v
big(px, CHK + '/sokak_parca.png', 2)
# ---- uçuşan parçalar
def bits(rows): return [{(i, j): X(k) for j, r in enumerate(a.split('/')) for i, k in ((i, {'a': 'D8C868', 'b': 'A89040', 'p': 'F0B0A8', 'q': 'F8E0D0', 'n': 'FFF2C0', '#': '1E1A28'}.get(ch)) for i, ch in enumerate(r)) if k} for a in rows]
ase('EvSokakBits', 8, 8, [('LeafGlow', bits(['....../..aa../.aab../..b...', '....../..a.../..ab../...b..', '....../.aa.../..bb..', '....../......./..ab..'])), ('PetalGlow', bits(['....../..pq../..p...', '....../..p.../..qp..', '....../......./..pq..', '....../......./...p..'])),
    ('BellGlow', bits(['..nnn./..n.n./..n.n./.nn.nn/.nn.nn', '..nnn./..n.n./..n.n./.nn.nn/.nn.nn', '..nnn./..n.n./.nn.n./....nn', '..n.../..n.../.nn...']))], .1)
KP.export(ase, CHK)
