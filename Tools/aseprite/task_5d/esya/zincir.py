# Salondaki arcade makinesini saran zincirler (EvSalon tuvali, 340x214). Makine x 19-63, y 29-107.
# python Tools/aseprite/task_5d/esya/zincir.py <oda png klasörü> <çıktı.png> → denetim; zincirler() menu_oyun.py'de kullanılır
import math, random, sys
from donus import load
from maskot import save
O = (22, 18, 28)
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
LIGHT, MID, DARK, RUST = hx('ECEFF2'), hx('B4BAC4'), hx('7C8290'), hx('8C6A54')
def yol(pts): # noktalardan geçen yumuşak eğri, 1 piksellik adımlarla
    out = []; P = [pts[0]] + pts + [pts[-1]]
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(40): t = i / 40; out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    r = [out[0]]
    for q in out: math.hypot(q[0] - r[-1][0], q[1] - r[-1][1]) >= .5 and r.append(q)
    return r
def zincir(D, SH, pts, seed=0, fade=()): # D: pikseller, SH: altındaki gölge, fade: ucu arkaya dönen (koyulaşan) yanlar
    rnd = random.Random(seed); Y = yol(pts); n = len(Y); L = 3.5; k = 0; pos = 0.; marks = []
    acc = 0; last = Y[0]
    for i, q in enumerate(Y):
        acc += math.hypot(q[0] - last[0], q[1] - last[1]); last = q
        if acc >= pos: marks.append(i); pos += L
    links = []
    for m in marks: a, b = Y[max(0, m - 3)], Y[min(n - 1, m + 3)]; links.append((Y[m], math.atan2(b[1] - a[1], b[0] - a[0])))
    def link(q, ang, flat, dk):
        c, s = math.cos(ang), math.sin(ang); w, h = (2.75, 1.75) if flat else (2.1, .8)
        for y in range(-6, 7):
            for x in range(-6, 7):
                px, py = round(q[0]) + x, round(q[1]) + y; u, v = (px - q[0]) * c + (py - q[1]) * s, -(px - q[0]) * s + (py - q[1]) * c; e = (abs(u) / w) ** 2.6 + (abs(v) / h) ** 2.6; big = (abs(u) / (w + .85)) ** 2.6 + (abs(v) / (h + .85)) ** 2.6
                if big > 1: continue
                hole = flat and (abs(u) / 1.25) ** 2 + (abs(v) / .62) ** 2 <= 1
                if e > 1 or hole: D.get((px, py), O) == O and D.__setitem__((px, py), O); continue # öbür halkanın üstüne çizgi binmez: zincir kopuk durmaz
                t = -(px - q[0]) * .35 - (py - q[1]); col = LIGHT if t > .9 else MID if t > -.7 else DARK
                if not flat: col = LIGHT if t > .3 else MID
                if dk: col = tuple(int(z * dk) for z in col)
                D[px, py] = col
        SH.update({(round(q[0]) + x, round(q[1]) + y) for x in range(-3, 4) for y in range(2, 4)})
    order = [i for i in range(len(links)) if i % 2] + [i for i in range(len(links)) if i % 2 == 0]
    for i in order: e = min(i, len(links) - 1 - i); f = .62 if (e == 0 and ((i == 0 and 'a' in fade) or (i > 0 and 'b' in fade))) else 0; link(*links[i], i % 2 == 0, f)
    for i in range(0, len(links), 7): x, y = links[i][0]; q = (round(x + rnd.randrange(-2, 3)), round(y + rnd.randrange(-1, 2))); D.get(q, O) in (MID, LIGHT, DARK) and D.__setitem__(q, RUST)
def kilit(D, x, y, s=0, acik=0): # x: orta, y: gövdenin üstü. s: küçük boy
    w, h = (13, 11) if s else (19, 16); r = lambda a, b, c, d, k: [D.__setitem__((int(a + i), int(b + j)), hx(k) if isinstance(k, str) else k) for j in range(int(d)) for i in range(int(c))]; l = x - w // 2; up = 4 * acik; bw = w - 6
    for j in range(-9 if not s else -6, 1): # kemer
        for i in range(bw):
            t = -9 if not s else -6; edge = i < 4 or i >= bw - 4 or j < t + 4; corner = (i in (0, bw - 1)) and j == t
            if edge and not corner: o = i in (0, bw - 1) or j == t or (i in (3, bw - 4) and j >= t + 3) or (j == t + 3 and 3 <= i <= bw - 4); D[l + 3 + i, y + j - up] = O if o else (LIGHT if i < 3 and i == 1 or j == t + 1 else MID)
    if acik: # tek ayağı yuvada kalır
        [D.pop((l + 3 + i, y + j - up), None) for j in range(-3, 1) for i in range(bw - 4, bw)]; [D.__setitem__((l + 3 + i, y - e), O if i in (0, 3) else LIGHT if i == 1 else MID) for e in range(0, 5) for i in range(4)]
    r(l + 1, y, w - 2, h, O); r(l, y + 1, w, h - 2, O); r(l + 1, y + 1, w - 2, h - 2, 'B08838'); r(l + 1, y + 1, w - 2, 2, 'E4C070'); r(l + 1, y + 3, 1, h - 5, 'D0A850'); r(l + 1, y + h - 3, w - 2, 2, '7C5C24'); r(l + w - 2, y + 3, 1, h - 5, '8C6A2C')
    if not s: [D.__setitem__((l + a, y + b), hx('6E5020')) for a in (3, w - 4) for b in (4, h - 5)]
    m = y + h // 2 - (1 if s else 2); r(x - 1, m, 3, 3 if not s else 2, O); r(x, m + 2, 1, 4 if not s else 3, O)
GOV = lambda y: (21, 62) if 71 <= y <= 83 else (23, 60) # gövdenin eni: kumanda tablası daha geniş
SARMA = [ # önce alttakiler; uçlar gövdenin dışında başlar, kenarda kesilir (arkaya dolanır)
    [(12, 52), (28, 63), (44, 78), (58, 91), (70, 100)], [(12, 101), (27, 91), (42, 78), (56, 62), (70, 50)],
    [(12, 86), (28, 93), (42, 95), (56, 92), (70, 85)], [(12, 82), (28, 88), (42, 90), (56, 88), (70, 81)],
    [(12, 54), (28, 61), (42, 63), (56, 60), (70, 53)], [(12, 47), (28, 53), (42, 55), (56, 53), (70, 46)]]
def zincirler():
    D, SH = {}, set()
    for i, p in enumerate(SARMA):
        d, sh = {}, set(); zincir(d, sh, p, i)
        for (x, y), v in d.items():
            a, b = GOV(y)
            if a - 1 <= x <= b + 1: e = min(x - a, b - x); D[x, y] = v if e >= 2 else O if e < 0 else tuple(int(t * (.6 if e < 1 else .78)) for t in v)
        SH |= {(x, y) for x, y in sh if GOV(y)[0] <= x <= GOV(y)[1]}
    zincir(D, SH, [(50, 80), (55, 90), (54, 101), (58, 109), (66, 111), (73, 108), (69, 105), (62, 107)], 9) # ucu yere sarkıp kıvrılır
    kilit(D, 41, 65); kilit(D, 29, 95, 1); return D, SH
def dusmus(): # açılınca: zincirler makinenin dibinde yığın
    D, SH = {}, set()
    for i, p in enumerate(([(17, 107), (27, 111), (38, 106), (50, 111), (62, 107)], [(20, 113), (30, 108), (42, 114), (55, 109), (68, 113)], [(26, 116), (36, 112), (48, 116), (58, 113)], [(33, 110), (40, 103), (48, 108)])): d = {}; zincir(d, SH, p, i); D.update(d)
    kilit(D, 71, 98, 0, 1); return D, SH
if __name__ == '__main__':
    A = load(sys.argv[1] + '/EvSalon.png'); out = []
    def kare(f, kapali=1):
        a = [r[:] for r in A]
        if kapali:
            for y in range(47, 72):
                for x in range(27, 57): 48 <= y <= 70 and 28 <= x <= 55 and a[y].__setitem__(x, (56, 62, 78) if (x - y) % 17 in (0, 1) and x > 36 else (16, 20, 30))
            for y in range(33, 45):
                for x in range(25, 59): a[y][x] = tuple(int(v * .5 + 12) for v in a[y][x])
        if f:
            D, SH = f(); 
            for x, y in SH: a[y][x] = tuple(int(v * .55) for v in a[y][x])
            for (x, y), v in D.items(): a[y][x] = v
        return [r[4:92] for r in a[18:122]]
    K = [kare(zincirler), kare(dusmus), kare(None, 0)]; save([sum((k[y] + [(24, 22, 30)] * 4 for k in K), []) for y in range(104)], sys.argv[2], 6)
