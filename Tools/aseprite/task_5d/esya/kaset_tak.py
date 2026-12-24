# Kaseti elle takma taslağı (4. paket). python .../kaset_tak.py <geçici klasör> → docs/mockups/5d/sokak/kaset_tak.png
import math, random, sys
T_ = sys.argv[1]
import tv2, parcala, kargo_parca as K
from parcala import *
from parcala import build_layers, tvset2, item, W0, H0, cx, BA
from sahne_ortak import sheet, big
from ev_onu import bay
BC = {'#': '1C1612', 'q': 'C49C6C', 'e': 'D0AA7A', 'b': 'A67E50', 'B': '84623C', 'l': 'E6D9B4', 'w': 'E8E2D2', 't': '9A9488', 'd': '6E5030'}
OLD = '..##############..|.#qqqqqqllqqqqqq#.|#qqqqqqqllqqqqqqq#|#eeeeeeelleeeeeed#|#bbbbbbbllbbbbbbB#|#bwwwwwbllbbblllB#|#bwttwwbllblllbbB#|#bwwwwbblllllbbbB#|#bbblllllbbbbbbBB#|#llllbbbllbbbbbBB#|#BBBBBBBllBBBBBB#.|.###############..'.split('|')
tv2.W, tv2.H = W0, H0; L, _ = build_layers(); keep = parcala.parcel
def tvset(f, on=False):
    parcala.parcel = f; tv2.W, tv2.H = W0, H0; e = item(lambda c: tvset2(c, on))[0]; parcala.parcel = keep; return e
def closed(c, x, b): [c.p(x + 1 + i, b - 12 + j, BC[ch]) for j, r in enumerate(OLD) for i, ch in enumerate(r) if ch != '.']
import kaset
SETS = {('acik', True): tvset(keep)}; full = parcala.console_k; parcala.console_k = lambda c, x, y, k: kaset.console(c, x, y, False) # kasetsiz konsol
SETS['kapali', False], SETS['acik', False] = tvset(closed), tvset(keep); parcala.console_k = full
ORDER = ['Shelf', 'Tv', 'Desk', 'DeskGlow', 'Bag', 'Chair', 'Bed', 'Nightstand', 'LampGlow', 'Chest', 'Castle', 'Truck']
SCR = [(x, y) for x in range(cx - 60, cx + 60) for y in range(30, BA) if (x, y) in L['ScreenOn']]
KID, WALK, SIT = sheet('PlayerHome', 16), sheet('HomeWalk', 18), sheet('HomeSit', 20)
CASE = {}
for j, r in enumerate(('##########', '#aaaaaaaa#', '#awwwwwwb#', '#awrsygwb#', '#awrsygwb#', '#awwwwwwb#', '#abbbbbbb#', '##########')):
    for i, ch in enumerate(r): CASE[i, j] = X({'#': '14101C', 'a': '6A6A80', 'b': '44445A', 'w': 'E9E0C8', 'r': 'D8505A', 's': '4A80D8', 'y': 'E0B040', 'g': '48A868'}[ch])
rnd = random.Random(4)
def room(box_, screen, kid, at, target, case=None, inserted=False, cushion=True, arrow_=True, key=False):
    d = {}
    for n in ('Back', 'SkyEvening'): d.update(L[n])
    for n in ORDER: d.update(SETS[box_, inserted] if n == 'Tv' else L[n])
    d.update(L['Cushion']); d.update(L['PadFloor'])
    G = {}
    for q in SCR:
        if screen: v = rnd.choice((80, 130, 180, 220)); G[q] = (v, v, min(255, v + 12))
    px = [[(16, 18, 24)] * W0 for _ in range(H0)]
    def lit(x, y, v):
        r, g, b = .80, .74, .74
        for m in (cx - 62, cx + 62): q = 1 - math.hypot((x - m) / 58, (y - 104) / 48); q > 0 and None; r += max(0, q) * .42; g += max(0, q) * .24; b += max(0, q) * .06
        if screen: q = max(0, 1 - math.hypot((x - cx) / 86, (y - 96) / 66)); r += q * .30; g += q * .42; b += q * .60
        tx, ty = target; q = max(0, 1 - math.hypot((x - tx) / 24, (y - ty) / 20)); q = (int(q * 5) + (1 if q * 5 % 1 > bay(x, y) else 0)) / 5; r += q * .55; g += q * .48; b += q * .30
        return tuple(min(255, int(p * k)) for p, k in zip(v[:3], (r, g, b)))
    for (x, y), v in d.items():
        if 0 <= x < W0 and 0 <= y < H0: px[y][x] = lit(x, y, v)
    for (x, y), v in G.items(): px[y][x] = v
    kx, ky = at; w, h = max(x for x, _ in kid) + 1, max(y for _, y in kid) + 1
    for j in range(-2, 3):
        for i in range(-7, 8):
            if (i / 7) ** 2 + (j / 2.4) ** 2 < 1: px[ky + j][kx + i] = tuple(int(p * .62) for p in px[ky + j][kx + i])
    for (i, j), v in kid.items(): px[ky - h + 1 + j][kx - w // 2 + i] = lit(kx, ky, v)
    if case:
        for (i, j), v in CASE.items(): px[case[1] + j][case[0] - 5 + i] = v
    tx, ty = target
    if arrow_:
        for j, n in enumerate((9, 9, 7, 5, 3, 1)):
            for i in range(-(n // 2) - 1, n // 2 + 2): px[ty - 24 + j][tx + i] = X('17131E') if abs(i) > n // 2 or j == 0 else X('F8F4E8')
    return [r[cx - 78:cx + 78] for r in px[32:166]]
up = WALK[10]
bx, con = cx - 37, cx + 38 # kutu ve konsolun ortası
P = [room('kapali', 0, up, (bx, 112), (bx, BA - 6)),
     room('acik', 0, WALK[6], (bx + 2, 114), (con, BA - 5), case=(bx + 2, 80)),
     room('acik', 0, up, (con, 112), (con, BA - 5), case=(con, BA - 26), arrow_=False),
     room('acik', 0, up, (cx, 114), (cx, BA - 12), inserted=True),
     room('acik', 1, WALK[10], (cx + 26, 128), (cx, 134), inserted=True),
     room('acik', 1, SIT[0], (cx, 134), (cx, 134), inserted=True, arrow_=False)]
sp = [(16, 18, 24)] * 4; rows = []
for a in (0, 3): rows += [sum((p[y] + sp for p in P[a:a + 3]), []) for y in range(len(P[0]))] + [sp * (160 * 3 // 4)] * 4
big(rows, 'docs/mockups/5d/sokak/kaset_tak.png', 3)
