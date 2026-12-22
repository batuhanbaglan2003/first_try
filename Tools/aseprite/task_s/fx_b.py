# Boss saldırı efekti seçenekleri. python fx_b.py <dump klasörü> <çıktı.json>
from player_b import *
import math, random
def blank(w, h): return [['.'] * w for _ in range(h)]
def dot(q, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= y < len(q) and 0 <= x < len(q[0]): q[y][x] = c
def line(q, x0, y0, x1, y1, c, w=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        for a in range(w):
            for b in range(w): dot(q, x0 + (x1 - x0) * i / n + a, y0 + (y1 - y0) * i / n + b, c)
def disc(q, cx, cy, r, c):
    for y in range(int(cy - r), int(cy + r) + 2):
        for x in range(int(cx - r), int(cx + r) + 2):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r: dot(q, x, y, c)
def outline(q):
    o = [r[:] for r in q]
    for y in range(len(q)):
        for x in range(len(q[0])):
            if q[y][x] == '.' and any(0 <= y + b < len(q) and 0 <= x + a < len(q[0]) and q[y + b][x + a] not in '.#' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): o[y][x] = '#'
    return o
ROCK = [".####.\n#WWLL#\n#WLGG#\n#LGGD#\n.####.", ".###.\n#WLG#\n#LGD#\n.###.", "WL\nGD"]
# --- Şok dalgası 80x80, 5 kare
_r = random.Random(5); CELL = [(x * 11 + (y % 2) * 5 + _r.uniform(-3.5, 3.5), y * 11 + _r.uniform(-3.5, 3.5)) for x in range(8) for y in range(8)]
JAG = [random.Random(k * 7 + 1).choice([-2, -1, 0, 0, 1]) for k in range(40)]
def shockA(i): # yer çatlar, taşlar fırlar
    q = blank(80, 80); R = [13, 23, 31, 36, 38][i]
    for y in range(80):
        for x in range(80):
            d = math.hypot(x - 39.5, y - 39.5)
            if d > R - 2 or d < [0, 0, 6, 12, 20][i]: continue
            n = sorted((math.hypot(x - a, y - b), k) for k, (a, b) in enumerate(CELL))[:2]
            if n[1][0] - n[0][0] < 1.1: q[y][x] = 'LLGGD'[i]
            elif i < 4 and n[0][1] % 3 == 0 and (x + y) % 2 == 0: q[y][x] = 'D'
    T = [5, 5, 4, 2, 1][i]
    for y in range(80):
        for x in range(80):
            d = math.hypot(x - 39.5, y - 39.5); an = math.atan2(y - 39.5, x - 39.5)
            e = R + JAG[int((an + math.pi) / math.tau * 40) % 40]; g = math.sin(an * 7 + 2)
            if e - T <= d <= e and (i < 2 or g > [-.75, -.2, .35][i - 2]): q[y][x] = 'W' if d > e - max(1, T * .4) else 'L' if d > e - T * .7 else 'G'
    if i == 0: disc(q, 39.5, 39.5, 6, 'W')
    for k in range(9):
        a = k * math.tau / 9 + .33; r = [15, 25, 32, 35, 36][i] - (k % 3) * 3; hop = [2, 5, 5, 2, 0][i]
        if i < 4 or k % 2: P(q, ROCK[min(2, k % 3 + (i > 2))], int(39.5 + r * math.cos(a)) - 1, int(39.5 + r * math.sin(a)) - 1 - hop)
    return q
def shockB(i): # bozuk yayın halkası: yatay bantlar kayar
    q = blank(80, 80); R = [12, 22, 30, 35, 37][i]; T = [6, 6, 5, 3, 2][i]; rnd = random.Random(i + 3); sh = [rnd.choice([0, 0, -3, 2, 4, -2]) for _ in range(20)]
    for y in range(80):
        k = sh[y // 4]
        for x in range(80):
            d = math.hypot(x - k - 39.5, (y // 2) * 2 + .5 - 39.5)
            if R - T <= d <= R:
                if i > 2 and (y // 4 + i) % 3 == 0: continue
                q[y][x] = 'W' if d > R - T * .5 else 'L' if y % 4 < 2 else 'G'
            elif R * .55 - 1.5 <= d <= R * .55 and i < 4 and y % 4 < 2: q[y][x] = 'G' if i < 3 else 'D'
    for _ in range(10):
        a = rnd.uniform(0, math.tau); r = min(38, R + 2); x, y = int(39.5 + r * math.cos(a)), int(39.5 + r * math.sin(a)) // 4 * 4
        for u in range(rnd.choice([3, 5, 7])): dot(q, x + u, y, 'L'); dot(q, x + u, y + 1, 'G')
    return q
# --- Yumruk alanı 72x84 (uç solda), 3 kare
def cone(fill):
    q = blank(72, 84)
    for y in range(84):
        for x in range(72):
            dx, dy = x + .5, y - 41.5; d = math.hypot(dx, dy); an = math.degrees(math.atan2(dy, dx))
            if d > 71.5 or abs(an) > 30: continue
            side = (30 - abs(an)) * math.pi / 180 * d
            q[y][x] = fill(x, y, d, an, side) or '.'
    return q
def coneA(i): # dışa akan oklar
    def f(x, y, d, an, side):
        if d > 69.5 or side < 1.6: return 'W'
        if d > 67.5 or side < 2.8: return 'G'
        v = (d + abs(an) * .55 - i * 7) % 21
        if d > 12 and side > 6 and d < 63 and v < 6: return 'L' if v > 3 else 'G'
        return 'D' if (x + y) % 4 == 0 and y % 2 == 0 else None
    return cone(f)
FIST = """
.......#########......
.....##LLLLLLLWW##....
....#LLWWWWWWWWWWW##..
####LWWWWWWWWWWWWWWL#.
LLLGWWWWWWWWWWWWWWWWL#
WWLGWWWWWWW########WL#
WWLGWWWWWW#WWWWWWWW###
WWLGWWWWWW#WWWWWWWWWL#
WWLGWWWWWWL########WL#
WWLGLWWWWWWWWWWWWWW###
LLLGLLWWWWW#######WWL#
LLLGLLLLLLL#LLLLLLLLL#
GGGDGGLLLLLL#########.
####DGGGGGLLLLLLLLL#..
....#DDGGGGGGGGGG##...
.....#############....
"""
def coneB(i): # hayalet yumruk koninin içinde ilerler
    def f(x, y, d, an, side):
        if (d > 69.5 or side < 1.6) and (int(d + an * 1.2 * (d > 69.5)) + i * 3) % 9 < 6: return 'W' if d > 69.5 else 'L'
        return 'D' if side > 4 and d < 66 and y % 4 == 0 and (x + i * 2) % 6 < 4 else None
    q = cone(f); X = [14, 26, 40][i]
    for k, dy in enumerate((-7, 0, 7)):
        if X > 20 + abs(dy): line(q, max(5 + abs(dy) * 2, X - 20 - (k == 1) * 6), 41 + dy, X - 3, 41 + dy, 'LWL'[k])
    P(q, FIST, X, 33); return q
# --- Sarmaşık 16x16 dikey döşenir; 2 uyarı + 2 bekleme
def warn(i, b):
    q = blank(16, 16)
    for y in range(16):
        x = 7.5 + (1.6 * math.sin(y * math.tau / 16) if b == 'A' else 0)
        if b == 'A':
            if (y + i * 4) % 8 < 5: dot(q, x, y, 'W' if i else 'L'); dot(q, x + 1, y, 'G')
        elif (y + i * 4) % 8 < 4: dot(q, 6, y, 'L'); dot(q, 9, y, 'L')
    if b == 'A':
        for x, y in ((3, 3), (12, 7), (4, 11), (11, 15)): dot(q, x + i, y - i, 'G'); dot(q, x + i + 1, y - i, 'D')
    return q
def tileout(q): # üst-alt kenarı sürekli sayıp dış çizgi çeker
    t = outline([r[:] for r in q] * 3); return t[16:32]
def leaf(q, x, y, d, big=1): # d: yana bakış
    t = "....##.\n..##WW#\n.#WWWL#\n#LGGGG#\n#GWLL#.\n.####.." if big else "..##.\n.#WW#\n#LGL#\n.###."
    P(q, t if d > 0 else '\n'.join(r[::-1] for r in t.split('\n')), x, y)
def vineA(i): # kesintisiz kalın gövde, karoda bir iri yuvarlak yaprak
    q = blank(16, 48)
    for y in range(48):
        x = 7.5 + .8 * math.sin(y * math.tau / 16)
        for k, ch in zip(range(-4, 5), '#LWWLLGD#'): dot(q, x + k, y, ch)
    big = "..#####.\n.#WWWWL#\n#WWWLLL#\n#WLGLLG#\n#LLLGGG#\n.#GGGD#.\n..####.."
    for t in range(3): P(q, big, 7 + i, 4 + 16 * t)
    return q[16:32]
def vineB(i): # sık çit: üst üste yaprak kütlesi, düz kenarlı
    q = blank(16, 48)
    for y in range(48):
        for x in range(1, 15): dot(q, x, y, '#' if x in (1, 14) else 'D')
    L = ["##.\nWW#\nLWW\nGLL\n#GG", "##.\nWL#\nLLL\nGGG\n#DD"]
    for t in range(3):
        for k, (x, y) in enumerate(((2, 0), (7, 1), (11, 4), (4, 5), (8, 7), (1, 9), (11, 10), (5, 12))):
            P(q, L[(k + i) % 2] if k % 3 else '.WW.\nWWLL\nLLGG\n.GD.', x, y + 16 * t)
    return q[16:32]
# --- Asit gölü 48x48: 3 doğuş + 2 bekleme
def pool(sc, seed, fl, wob=0):
    q = blank(48, 48)
    for y in range(48):
        for x in range(48):
            dx, dy = x - 23.5, y - 23.5; an = math.atan2(dy, dx); d = math.hypot(dx, dy)
            e = sc * (20 + 1.7 * math.sin(an * 3 + seed + wob) + 1.3 * math.sin(an * 5 - seed) + .6 * math.sin(an * 8 + wob * 2)); t = e - d
            if t >= 0: q[y][x] = fl(x, y, t, d, an)
    return q
def bub(q, x, y, r):
    disc(q, x, y, r, 'L'); disc(q, x, y, r - 1, 'G')
    dot(q, x - r / 2, y - r / 2, 'W'); dot(q, x - r / 2 + 1, y - r / 2, 'W')
def poolA(i): # köpüren göl: parlak kenar, kabarcık
    sc = [.35, .72, 1, 1, 1][i]; w = [0, 0, 0, 0, .5][i]
    def f(x, y, t, d, an):
        if t < 1.8: return 'W' if y < 24 else 'L'
        if t < 3.4: return 'G'
        k = math.sin(x * .42 + y * .2 + i * 1.3) + math.sin(y * .5 - x * .1)
        return 'G' if k > 1.25 else 'K' if t > 9 and k < -.5 else 'D'
    q = pool(sc, 1.2, f, w)
    B = [[(24, 24, 3)], [(18, 20, 3), (30, 28, 2)], [(16, 18, 4), (31, 29, 3), (29, 15, 2)], [(16, 18, 4), (31, 28, 4), (20, 32, 2)], [(16, 17, 2), (31, 27, 5), (21, 32, 3), (30, 14, 2)]][i]
    for b in B: bub(q, *b)
    if i == 4: [dot(q, 16 + a, 17 + b, 'W') for a, b in ((-5, 0), (5, 0), (0, -5), (-4, -4), (4, -4))]
    if i < 2: [disc(q, 23.5 + r * math.cos(a), 23.5 + r * math.sin(a), 1, 'L') for a, r in ((.4, 13 + i * 8), (1.7, 12 + i * 8), (2.9, 14 + i * 7), (4.1, 12 + i * 8), (5.3, 14 + i * 7))]
    return outline(q)
def poolB(i): # içe dönen girdap
    sc = [.35, .72, 1, 1, 1][i]
    def f(x, y, t, d, an):
        if t < 1.6: return 'L'
        v = (an / math.tau * 2 + d / 11 - i * .25) % 1
        return 'W' if v < .1 and d > 5 else 'L' if v < .2 else 'G' if v < .38 else 'D' if v < .7 else 'K'
    q = pool(sc, 2.4, f, .4 * (i == 4)); disc(q, 23.5, 23.5, 3 * sc, '#'); return outline(q)
# --- Spor topu 16x16: 2 bekleme + 3 patlama
def spore(i, b):
    q = blank(16, 16); c = 7.5
    if i < 2:
        if b == 'B': # puf bulutu
            for x, y, r in ((5, 5, 3.2), (10, 6, 3), (5, 10, 3), (10, 11, 2.6)) if not i else ((5, 6, 3), (10, 5, 3.2), (6, 11, 2.8), (11, 10, 2.8)):
                disc(q, x, y, r, 'G'); disc(q, x - .5, y - .7, r - .8, 'L'); disc(q, x - 1, y - 1, r - 2, 'W')
            return outline(q)
        for y in range(16): # benekli mantar topu
            for x in range(16):
                d = math.hypot(x - c, y - c)
                if d <= 5.6: q[y][x] = 'L' if math.hypot(x - 5.5, y - 5) < 3.4 else 'D' if math.hypot(x - 6, y - 5.5) > 6 else 'G'
        for x, y in (((5, 4), (10, 6), (6, 9)) if not i else ((6, 3), (11, 6), (6, 9))): P(q, ".W.\nWWW\n.W.", x - 1, y - 1)
        return outline(q)
    j = i - 2
    for k in range(8):
        a = k * math.tau / 8 + .2; r = [4, 6, 7][j]; s = [2, 1.3, .5][j]
        if j < 2 or k % 2: disc(q, c + r * math.cos(a), c + r * math.sin(a), s, 'WLG'[j])
    if j == 0: disc(q, c, c, 3, 'W')
    return q
ALL = dict(shock=(shockA, shockB, 5), cone=(coneA, coneB, 3), pool=(poolA, poolB, 5))
if __name__ == '__main__':
    txt = open(f'{DIR}/BossBrawler.txt').read() if False else None
    H = lambda s: [['%02x%02x%02x' % tuple(int(v) for v in c) for c in r] for r in s]
    bg = lambda w, h: [[(24, 26, 40)] * w for _ in range(h)]
    def dump(n):
        t = open(f'{DIR}/{n}.txt').read(); w, h = map(int, re.match(r'(\d+)x(\d+)', t).groups()); m, fr = {}, []
        for l in t.split('\n')[1:]:
            if l.startswith('---'): fr.append([])
            elif re.match(r'@(.)=(\w{6})', l): m[l[1]] = l[3:9]
            elif fr and len(l) == w: fr[-1].append(l)
        return [hexs((f + ['.' * w] * h)[:h], m) for f in fr], w, h
    def big(g, w, h): a, b = len(g[0]), len(g); return [[g[y * b // h][x * a // w] for x in range(w)] for y in range(h)]
    C = lambda q: hexs([''.join(r) for r in q], PAL)
    def strip(fr, w, h, c, pad=4):
        s = bg(len(fr) * (w + pad) + pad, h + 2 * pad)
        for i, g in enumerate(fr): put(s, g, pad + i * (w + pad), pad, neon(c))
        return H(s)
    J = []
    for t, k, n, w, h, c, src in (('Şok dalgası (Dev)', 3, 'shock', 80, 80, 'r', 'FxShockwave'), ('Yumruk alanı (Dev)', 4, 'cone', 72, 84, 'r', 'FxPunchCone'), ('Asit gölü', 4, 'pool', 48, 48, 'g', 'FxAcidPool')):
        A, B, N = ALL[n]; o = [big(g, w, h) for g in dump(src)[0]]
        J.append(dict(t=t, k=k, n=1, f=[['Şimdiki', strip(o, w, h, c)], ['A', strip([C(A(i)) for i in range(N)], w, h, c)], ['B', strip([C(B(i)) for i in range(N)], w, h, c)]]))
    def vines(fw):
        s = bg(4 * 26, 70)
        for k in range(4):
            for j in range(4): put(s, fw[k], 5 + k * 26, 3 + j * 16, neon('g'))
        return H(s)
    ov = dump('FxVineWall')[0]
    J.append(dict(t='Sarmaşık duvarı: uyarı 2, duvar 2 kare', k=6, n=3, f=[['Şimdiki', vines(ov)]] + [[b, vines([C(warn(0, b)), C(warn(1, b)), C(v(0)), C(v(1))])] for b, v in (('A', vineA), ('B', vineB))]))
    os_ = dump('FxSporeBall')[0]
    J.append(dict(t='Spor topu', k=8, n=1, f=[['Şimdiki', strip(os_, 16, 16, 'g')]] + [[b, strip([C(spore(i, b)) for i in range(5)], 16, 16, 'g')] for b in 'AB']))
    json.dump(J, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
