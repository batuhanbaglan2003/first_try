# m5x7 yazısını taslaklara basar: TTF'in kareli hatları 16 px'te noktaya çevrilir. yaz(koy, metin, x, y) → bitiş x; en(metin); koy(x, y)
import struct
B = open('Assets/Art/Fonts/m5x7.ttf', 'rb').read(); U = lambda f, o: struct.unpack('>' + f, B[o:o + struct.calcsize('>' + f)])
T = {B[12 + 16 * i:16 + 16 * i].decode(): U('I', 20 + 16 * i)[0] for i in range(U('H', 4)[0])}; PX = U('H', T['head'] + 18)[0] / 16
LONG, NH = U('h', T['head'] + 50)[0], U('H', T['hhea'] + 34)[0]
loc = lambda g: U('I', T['loca'] + 4 * g)[0] if LONG else U('H', T['loca'] + 2 * g)[0] * 2
adv = lambda g: round(U('H', T['hmtx'] + 4 * min(g, NH - 1))[0] / PX)
def harita():
    c = T['cmap']
    for i in range(U('H', c + 2)[0]):
        s = c + U('I', c + 8 + 8 * i)[0]
        if U('H', s)[0] == 4: break
    n = U('H', s + 6)[0] // 2; M = {}
    for k in range(n):
        e, a, d, r = U('H', s + 14 + 2 * k)[0], U('H', s + 16 + 2 * n + 2 * k)[0], U('H', s + 16 + 4 * n + 2 * k)[0], U('H', s + 16 + 6 * n + 2 * k)[0]
        for q in range(a, min(e, 0xFFFE) + 1): g = q if not r else U('H', s + 16 + 6 * n + 2 * k + r + 2 * (q - a))[0]; M[q] = (g + d) % 65536 if g or not r else 0
    return M
MAP = harita()
def hat(g):
    o, e = T['glyf'] + loc(g), T['glyf'] + loc(g + 1)
    if o == e: return []
    n = U('h', o)[0]; p = o + 10; out = []
    if n < 0:
        while 1:
            f, q = U('HH', p); p += 4; dx, dy = U('hh', p) if f & 1 else U('bb', p); p += 4 if f & 1 else 2; p += 2 if f & 8 else 4 if f & 64 else 8 if f & 128 else 0
            out += [[(x + dx, y + dy) for x, y in c] for c in hat(q)]
            if not f & 32: return out
    ends = U(f'{n}H', p); p += 2 * n; p += 2 + U('H', p)[0]; N = ends[-1] + 1; F = []
    while len(F) < N:
        f = B[p]; p += 1; F.append(f)
        if f & 8: F += [f] * B[p]; p += 1
    XY = []
    for s, m in ((2, 16), (4, 32)):
        v, L = 0, []
        for f in F[:N]:
            if f & s: v += B[p] if f & m else -B[p]; p += 1
            elif not f & m: v += U('h', p)[0]; p += 2
            L.append(v)
        XY.append(L)
    P = list(zip(*XY)); a = 0
    for e in ends: out.append(P[a:e + 1]); a = e + 1
    return out
HAZIR = {}
def harf(ch):
    if ch not in HAZIR:
        g = MAP.get(ord(ch), 0); C = hat(g); q = set()
        for j in range(-4, 14):
            for i in range(-1, 14):
                x, y, w = (i + .5) * PX, (j + .5) * PX, 0
                for c in C:
                    for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]):
                        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) / (y1 - y0) * (x1 - x0): w += 1 if y1 > y0 else -1
                if w: q.add((i, 9 - j))
        HAZIR[ch] = q, adv(g)
    return HAZIR[ch]
en = lambda m: sum(harf(c)[1] for c in m) - 1
def yaz(koy, m, x, y):
    for ch in m:
        q, a = harf(ch); [koy(x + i, y + j) for i, j in q]; x += a
    return x
