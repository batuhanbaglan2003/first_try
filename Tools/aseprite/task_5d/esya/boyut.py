# Öbür boyutun odası, yeni hâl taslağı: aynı ev, ışık adaları, dışarıda sıradan gece sokağı, mor yok. Oyuna dokunmaz.
# python Tools/aseprite/task_5d/esya/boyut.py → docs/mockups/5d/boyut/*.png
import math
from gece import *
import gece
def lerp(a, b, t): return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
def light(x, y, L):
    r = g = b = 0
    for lx, ly, R_, k, col in L:
        d = math.hypot(x - lx, (y - ly) * 1.12) / R_
        if d < 1:
            f = (1 - d) ** 1.6 * k; r += col[0] / 255 * f; g += col[1] / 255 * f; b += col[2] / 255 * f
    return r, g, b
def render(name, D, N, ambient):
    q0 = set(N['NightSky']); P = {}; E = {}
    def lay(d, T=P):
        for q, v in d.items():
            a = v[3] / 255 if len(v) > 3 else 1; o = T.get(q, (0, 0, 0)); T[q] = tuple(o[t] * (1 - a) + v[t] * a for t in range(3))
    lay(D['Back']); [lay(N['Cable' + n]) for n in 'RBGY']
    keep = set()
    for n in ('Shelf', 'Tv', 'Desk', 'Bag', 'Chair', 'Bed', 'Nightstand', 'Castle', 'Truck', 'Chest', 'Cushion', 'PadFloor'): keep |= set(D[n])
    for n in ('Shelf', None, 'Tv', 'Desk', None, 'Bag', 'Chair', 'Bed', 'Nightstand', None, 'Castle', 'Truck', 'Chest', 'Cushion', 'PadFloor'):
        if n: lay(D[n])
    for n in ('PhotoMissing', 'DeskClear', 'LampOff'): lay(N[n])
    # kendi ışığı olanlar
    for d in (street(q0), N['NightBulbs'], N['ShelfBooks'], N['Disk'], N['ChestWeapons'], D['ScreenOn']): lay(d, E)
    for n in 'RBGY':
        for q, v in N['Cable' + n].items():
            if sum(v) > 330 and q not in keep: E[q] = v
    L = [(166, 74, 128, 1.75, (120, 180, 255)), (166, 104, 70, .75, (150, 190, 255)), (294, 172, 62, 1.35, (150, 205, 255)), (45, 74, 48, 1.0, (255, 196, 130)), (288, 96, 40, .85, (190, 205, 255)),
         (166, 192, 46, .5, (255, 80, 80)), (240, 116, 50, .8, (70, 130, 255)), (214, 176, 44, .6, (255, 196, 60)), (246, 160, 48, .7, (70, 230, 130)), (130, 176, 52, .7, (232, 234, 240))]
    sh = shaft(); boy = {}
    G_ = cocuk_ev.fig((cocuk_ev.BODY['B']['f'], 14), (cocuk_ev.HA['f'], 1)) if 'f' in cocuk_ev.HA else None
    if G_:
        pal = {**cocuk_ev.WHITE, **cocuk_ev.WCOL['B']}
        for j, r_ in enumerate(G_):
            for i, ch in enumerate(''.join(r_)):
                if ch in pal and ch != '.': boy[122 + i, 164 + j] = X(pal[ch]) if isinstance(pal[ch], str) else pal[ch]
    P.update(boy); rows = []
    for y in range(H0):
        row = []
        for x in range(W0):
            q = (x, y)
            if q in E and q not in boy: v = E[q]
            elif q not in P: v = X('0D0E11')
            else:
                r_, g_, b_ = light(x, y, L); s = sh.get(q, 0) if q not in keep and q not in boy else 0
                f = (ambient[0] + r_ + s * .34, ambient[1] + g_ + s * .46, ambient[2] + b_ + s * .60)
                if q in boy: f = tuple(max(.75, t) for t in f)
                o = P[q]; o = (o[0], max(o[1], (o[0] + o[2]) / 2 * .88), o[2]) if q in D['Back'] and o[2] > o[1] and o[0] > o[1] and o[0] < o[2] * 1.5 else o # mor gölge nötre döner
                v = tuple(o[k] * f[k] for k in range(3))
                if 100 <= x < 232 and 88 <= y < 156 and q in D['Back'] and q not in keep and P[q][0] > P[q][1] * 1.35 and P[q][0] > P[q][2]: v = (v[0] * 1.12, min(v[1], v[0] * .56), min(v[2], v[0] * .62)) # halı mavi ışıkta pembeye dönmesin
            row.append(tuple(min(255, max(0, t)) for t in v))
        rows.append(row)
    big(rows, f'docs/mockups/5d/boyut/{name}.png', 4)
if __name__ == '__main__':
    kid(); D, N = night()
    render('c_ayni_ev', D, N, (.30, .32, .38))
