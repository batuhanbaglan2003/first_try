# Ölünce yatakta uyanış (GDD 1.1) → HomeYatakta (oda tuvali): 0-1 uyur, 2 gözü açık, 3 sıçrayıp doğrulmuş, 4 göz kırpar, 5 yana bakar
# Kök dizinden: python Tools/aseprite/task_5d/esya/yatakta.py [oyun]
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
OYUN = 'oyun' in sys.argv; sys.argv = sys.argv[:1]
import yuru, donus, parcala
from ortak import X
from parcala import build_layers, ase, big, W0, H0
BED = build_layers()[0]['Bed']; KID = yuru.FR[7]
xs, ys = [q[0] for q in BED], [q[1] for q in BED]; BX, BY = min(xs), min(ys)
print('yatak', BX, BY, max(xs), max(ys))
def dim(c, k): return tuple(min(255, int(v * k)) for v in c[:3])
def hump(d, x0, x1, y0, y1): # yorganın altındaki gövde
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            u, v = (x - (x0 + x1) / 2) / ((x1 - x0) / 2 + .5), (y - (y0 + y1) / 2) / ((y1 - y0) / 2 + .5)
            q = abs(u) ** 4 + v * v
            if q > 1 or (x, y) not in BED: continue
            d[x, y] = dim(BED[x, y], 1.32 if v < -.55 else 1.14 if v < .25 else .92 if v < .7 else .7)
def head(shut):
    g = dict(KID)
    if shut:
        for x in (6, 12): g.pop((x, 10), None); g[x, 10] = 'W'; g[x, 11] = 'G'
        for x in (5, 7, 11, 13): g[x, 11] = 'G' if g.get((x, 11)) == 'W' else g.get((x, 11), 'W')
    return g
def lie(shut, up=0):
    d = {}; hump(d, BX + 28, BX + 62, BY + 17 - up, BY + 36)
    for (i, j), c in head(shut).items():
        if j <= 12: d[BX + 9 + j, BY + 31 - i] = X(donus.WP[c])
    return d
def sit(shut=False, look=0):
    d = {}; hump(d, BX + 28, BX + 62, BY + 21, BY + 36)
    for (i, j), c in head(shut).items():
        if j <= 19 and not (i > 11 and j > 14): d[BX + 10 + i, BY + 10 + j] = X(donus.WP[c])
    if look: # gözler bir piksel yana
        e = [(i, j) for (i, j), c in KID.items() if j in (10, 11) and i in (6, 12)]
        for i, j in e: d[BX + 10 + i, BY + 10 + j] = X(donus.WP['W'])
        for i, j in e: d[BX + 10 + i + look, BY + 10 + j] = X(donus.WP[KID[i, j]])
    return d
F = [lie(True), lie(True, 1), lie(False), sit(), sit(True), sit(look=1)]
def show(d):
    px = [[(84, 74, 96)] * 80 for _ in range(66)]
    bear = {q: v for q, v in BED.items() if 13 <= q[0] - BX <= 24 and 26 <= q[1] - BY <= 40 and v[0] > v[2] + 40}
    for L in (BED, d, bear):
        for (x, y), v in L.items():
            a, b = x - BX + 6, y - BY + 4
            if 0 <= a < 80 and 0 <= b < 66: px[b][a] = tuple(v[:3])
    return px
if __name__ == '__main__':
    P_ = [show(f) for f in F]
    big([sum((p[y] for p in q), []) for q in (P_[:3], P_[3:]) for y in range(66)], 'docs/mockups/5d/acilis/yatakta.png', 5)
    if OYUN: ase('HomeYatakta', W0, H0, [('Body', F)], .1)
