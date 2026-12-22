# Bekçiler (36x36 / 48x48): parçalar şekilden çizilir, sol üstten ışık alır, koyu çizgiyle ayrılır.
from boss_b import *
SEQ = 'WLGD'
def shp(q, f, base=0, line_=True, cuts=(.3, .62, .9)):
    h, w = len(q), len(q[0]); M = {(x, y) for y in range(-2, h + 2) for x in range(-2, w + 2) if f(x, y)}
    if not M: return q
    x0, x1 = min(p[0] for p in M), max(p[0] for p in M); y0, y1 = min(p[1] for p in M), max(p[1] for p in M)
    for x, y in M:
        v = ((x - x0) / max(1, x1 - x0) * .8 + (y - y0) / max(1, y1 - y0) * 1.2) / 2
        k = sum(v >= c for c in cuts) + base
        if (x, y - 1) not in M or (x - 1, y) not in M: k -= 1
        elif (x, y + 1) not in M or (x + 1, y) not in M: k += 1
        dot(q, x, y, SEQ[max(0, min(3, k))])
    if line_:
        for x, y in M:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + a, y + b) not in M: dot(q, x + a, y + b, '#')
    return q
def rc(x0, y0, x1, y1, c=0):
    def f(x, y):
        if not (x0 <= x <= x1 and y0 <= y <= y1): return False
        return min(x - x0, x1 - x) + min(y - y0, y1 - y) >= c
    return f
def el(cx, cy, rx, ry): return lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1
def pg(p):
    def f(x, y):
        c = False
        for i in range(len(p)):
            (a, b), (d, e) = p[i], p[i - 1]
            if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a: c = not c
        return c
    return f
def fm(p, W): return [(W - 1 - x, y) for x, y in p] # aynala
def both(q, p, base=0): shp(q, pg(p), base); shp(q, pg([(a + .01, b) for a, b in fm(p, len(q[0]))]), base)
def dark(q, x0, y0, x1, y1, c=1):
    f = rc(x0, y0, x1, y1, c)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if f(x, y): dot(q, x, y, '#')
ANG = "WW......WW\n.WWW..WWW.\n..WW..WW.."; XX = "W.W....W.W\n.W......W.\nW.W....W.W"; SA = "WW...\n.WWWW\n..WWW"; SX = "W.W\n.W.\nW.W"
ANG2 = "WWW........WWW\n.WWWW....WWWW.\n..WWW....WWW..\n...WW....WW..."
def eyes(q, x, y, hit, side=False): P(q, (SX if hit else SA) if side else (XX if hit else ANG), x, y)
def bolts(q, *ps):
    for x, y in ps: dot(q, x, y, '#'); dot(q, x + 1, y, 'W')
def shift(q, dx, dy):
    h, w = len(q), len(q[0]); return [[q[y - dy][x - dx] if 0 <= y - dy < h and 0 <= x - dx < w else '.' for x in range(w)] for y in range(h)]
def shatter(q, i): # ölüm: önce beyaz parlar, sonra parçalar saçılıp sönerek düşer
    h, w = len(q), len(q[0])
    if i == 0: return [['W' if c in 'LGD' else c for c in r] for r in q]
    o = blank(w, h); rnd = random.Random(9); n = 6
    for cy in range(0, h, n):
        for cx in range(0, w, n):
            life = rnd.uniform(2.2, 6); a = math.atan2(cy + 3 - h * .55, cx + 3 - w / 2) + rnd.uniform(-.3, .3); s = rnd.uniform(1.4, 3)
            if i >= life: continue
            dx, dy = round(math.cos(a) * s * i), round(math.sin(a) * s * i + .35 * i * i); m = max(0, i - 2)
            for y in range(m // 2, n - (m + 1) // 2):
                for x in range(m // 2, n - (m + 1) // 2):
                    if cy + y < h and cx + x < w and q[cy + y][cx + x] != '.':
                        c = q[cy + y][cx + x]; dot(o, cx + x + dx, cy + y + dy, DN[c] if i > 3 and c != '#' else c)
    return o
BOB = [0, -1, 0, -1]
def runner(d, i, act): # komutan asker: boynuzlu miğfer, iri omuzluk, pelerin
    q = blank(36, 36); hit = act == 'hit'; lg = act == 'lunge'; b = (2 if lg and i == 0 else 0) if lg else BOB[i]; st = 0 if act != 'walk' else [0, 1, 0, -1][i]
    L_, R_ = max(0, st) * 2, max(0, -st) * 2
    if d == '':
        shp(q, pg([(9, 15 + b), (15, 14 + b), (13, 31 + b), (2 - st, 30 + b), (6, 22 + b)]), 2)
        shp(q, rc(11 - st * 2, 26 + b, 16 - st * 2, 33 - L_, 0), 1); shp(q, rc(18 + st * 2, 26 + b, 23 + st * 2, 33 - R_, 0), 0)
        shp(q, rc(10 - st * 2, 31 - L_, 17 - st * 2, 34 - L_, 1), 1); shp(q, rc(18 + st * 2, 31 - R_, 26 + st * 2, 34 - R_, 1), 0)
        shp(q, rc(10, 15 + b, 24, 27 + b, 2)); dark(q, 11, 24 + b, 23, 25 + b, 0); P(q, "WL\nLG", 18, 24 + b)
        shp(q, el(17, 8.5 + b, 8.5, 7.5)); shp(q, rc(9, 11 + b, 25, 15 + b, 1), 1); dark(q, 15, 8 + b, 26, 13 + b); eyes(q, 19, 9 + b, hit, True)
        shp(q, pg([(13, 5 + b), (5, 3 + b), (3, -1 + b), (9, 0 + b), (17, 2 + b)]), 0)
        x = 3 if lg and i else 0
        shp(q, rc(19 + x, 18 + b, 32, 24 + b, 1), 0); shp(q, rc(30, 17 + b, 34, 25 + b, 1), 1); dark(q, 32, 19 + b, 34, 23 + b)
        if lg and i: P(q, "W.W\n.WW\nWWW\n.WW\nW.W", 32, 19 + b)
        shp(q, el(14.5, 19 + b, 6, 5)); bolts(q, (12, 21 + b), (17, 21 + b))
        return q
    up = d == 'up'
    if not up: shp(q, pg([(7, 16 + b), (29, 16 + b), (31, 31 + b), (4, 31 + b)]), 2)
    shp(q, rc(10, 26 + b, 15, 33 - L_), 0); shp(q, rc(20, 26 + b, 25, 33 - R_), 1); shp(q, rc(8, 31 - L_, 15, 34 - L_, 1), 0); shp(q, rc(20, 31 - R_, 27, 34 - R_, 1), 1)
    shp(q, rc(10, 15 + b, 25, 27 + b, 2)); dark(q, 11, 24 + b, 24, 25 + b, 0)
    if up: shp(q, pg([(8, 15 + b), (28, 15 + b), (31 + st, 32 + b), (24, 30 + b), (18, 33 + b), (12, 30 + b), (4 + st, 32 + b)]), 1); [line(q, x, 19 + b, x + (x - 18) * .15, 28 + b, 'D') for x in (13, 18, 23)]
    else: P(q, "#######\n#W#W#W#\n##WWW##\n.#LGL#.\n..###..", 15, 18 + b); P(q, "WWLL\nLGGD", 16, 24 + b)
    f = 2 if lg and i else 0
    shp(q, rc(3, 21 + b, 8, 28 + b + f, 1), 0); shp(q, rc(27, 21 + b, 32, 28 + b + f, 1), 1)
    shp(q, el(6, 18 + b, 5.5, 4.6)); shp(q, el(29.5, 18 + b, 5.5, 4.6), 1); bolts(q, (4, 19 + b), (8, 20 + b), (27, 20 + b), (31, 19 + b))
    both(q, [(12, 7 + b), (4, 5 + b), (1, -1 + b), (7, 1 + b), (14, 3 + b)])
    shp(q, el(17.5, 8.5 + b, 8.5, 7.5)); shp(q, rc(9, 11 + b, 26, 15 + b, 2), 1)
    if up: shp(q, rc(16, 1 + b, 19, 12 + b, 1), 1)
    else: dark(q, 10, 8 + b, 25, 13 + b); eyes(q, 13, 9 + b, hit); shp(q, rc(16, 0 + b, 19, 6 + b, 1), 0)
    return q
def shooter(d, i, act): # ağır topçu: çift omuz füzeliği, tek vizör
    q = blank(36, 36); hit = act == 'hit'; b = -1 if act == 'idle' and i else 0; hot = act in ('fire', 'warn')
    shp(q, rc(3, 31, 13, 34, 1), 1); shp(q, rc(17, 31, 27, 34, 1)); shp(q, rc(6, 26, 11, 31), 1); shp(q, rc(18, 26, 23, 31))
    shp(q, rc(2, 13 + b, 9, 26 + b, 1), 2) # sırt deposu
    shp(q, rc(6, 14 + b, 25, 27 + b, 3)); dark(q, 8, 24 + b, 23, 25 + b, 0); [P(q, "WL\nLG", x, 24 + b) for x in (10, 15, 20)]
    shp(q, rc(1, 4 + b, 12, 12 + b, 1)) # füzelik
    for x in (3, 8):
        for y in (6, 9): P(q, "##W\n##L" if not (hot and i % 2 == (x > 3)) else "WWW\nWWW", x, y + b)
    shp(q, rc(12, 5 + b, 26, 15 + b, 3)); dark(q, 17, 8 + b, 27, 13 + b); P(q, SX if hit else "WWWWWWW\nWWWWWWW\n.WWWWW." if hot else "WW.....\n.WWWWWW\n...WWWW", 20, 9 + b)
    shp(q, rc(18, 2 + b, 21, 5 + b), 1); bolts(q, (14, 11 + b), (9, 17 + b), (22, 17 + b)); return q
def dasher(d, i, act): # zırhlı jet (üstten, sağa bakar): geniş düz kanat, iki motor, kama burun
    q = blank(36, 36); hit = act == 'hit'; go = act == 'dash'; hot = act == 'warn' and i; o = 1 if act == 'idle' and i else 0
    for k in (0, 1):
        m = (lambda p: [(x, 35 - y + .01) for x, y in p]) if k else (lambda p: p)
        shp(q, pg(m([(6, 13), (4, 1 + o), (11, 1 + o), (22, 13)])), k); y = 4 if not k else 28
        shp(q, rc(9, y - 1 + (o if not k else -o), 20, y + 2 + (o if not k else -o), 1), k) # kanat topu
        y = 9 if not k else 21; shp(q, rc(3, y, 10, y + 5, 1), 1); dark(q, 3, y + 1, 4, y + 4, 0)
        n = 4 if go else 2 if i % 2 == k else 1
        for x in range(n): dot(q, 1 - x, y + 2, 'W'); dot(q, 1 - x, y + 3, 'W'); (x < n - 1 and (dot(q, 1 - x, y + 1, 'L'), dot(q, 1 - x, y + 4, 'L')))
    shp(q, rc(6, 11, 25, 24, 3)); shp(q, pg([(23, 10), (28, 11), (34, 16), (34, 20), (28, 25), (23, 26)]), 0 if not hot else -1)
    dark(q, 12, 13, 21, 22, 2); P(q, "W....W\n.W..W.\n..WW..\n..WW..\n.W..W.\nW....W" if hit else "WW....\n.WWW..\n..WWW.\n......\n..WWW.\n.WWW..\nWW....", 14, 14 if not hit else 15)
    if hot: P(q, "W..\n.W.\n..W", 32, 11); P(q, "..W\n.W.\nW..", 32, 22)
    bolts(q, (8, 14), (8, 21), (26, 14), (26, 21)); return q
def exploder(d, i, act): # yürüyen bomba: sırıtan dişler, fitil
    q = blank(36, 36); hit = act == 'hit'; sw = i + 1 if act == 'swell' else 0; st = [0, 1, 0, -1][i] if act == 'walk' else 0; b = BOB[i] if act == 'walk' else 0
    r = 12.2 + sw * .9; cy = 21 - sw * .4 + b; sx = 4 if d == '' else 0
    shp(q, rc(7, 32 - max(0, st) * 2, 14, 34 - max(0, st) * 2, 1), 1); shp(q, rc(21, 32 - max(0, -st) * 2, 28, 34 - max(0, -st) * 2, 1), 1)
    shp(q, rc(13, 5 + b - sw // 2, 22, 11 + b, 1), 1); shp(q, el(17.5, cy, r, r * .97), 0 if sw < 3 else -1)
    fx = 24 if (i + sw) % 2 else 25; line(q, 18, 4 + b, 21, 2 + b, 'G', 1); line(q, 21, 2 + b, 24, 3 + b, 'G'); P(q, ".W.\nWWW\n.W." if (i + sw) % 2 else "W.W\n.W.\nW.W", fx, 1 + b)
    if d == 'up':
        shp(q, rc(11, int(cy) - 5, 24, int(cy) + 6, 2), 1); [dark(q, 13, int(cy) + k, 22, int(cy) + k, 0) for k in (-3, 0, 3)]
    else:
        y = int(cy); P(q, "##........##\n####....####\n#WWW#..#WWW#\n.#WW#..#WW#.\n..##....##..", 12 + sx, y - 7) if not hit else P(q, "#.#...#.#\n.#.....#.\n#.#...#.#", 13 + sx, y - 6)
        P(q, "##############\n#WW#WW#WW#WW##\n#WL#WL#WL#WL##\n#G#LG#LG#LG#G#\n.############." if not hit else "..##########..\n.#WW#WW#WW#W#.\n..##########..", 11 + sx, y + 1)
    if sw:
        for a in (.5, 2.4, 3.6, 5.6, 4.6)[:sw + 2]:
            x, y = 17.5 + r * .85 * math.cos(a), cy + r * .85 * math.sin(a); line(q, x, y, x - 4 * math.cos(a + .5), y - 4 * math.sin(a + .5), '#')
    bolts(q, (8, int(cy) + 5), (26, int(cy) + 5)); return q
def shielder(d, i, act): # kule kalkanlı şövalye 48x48
    q = blank(48, 48); hit = act == 'hit'; bl = act == 'block'; st = [0, 1, 0, -1][i] if act == 'walk' else 0; b = (BOB[i] if act == 'walk' else 0) + (1 if bl else 0); A_, B_ = max(0, st) * 2, max(0, -st) * 2
    if d == '':
        shp(q, rc(12 - st * 2, 34, 20 - st * 2, 45 - A_, 1), 1); shp(q, rc(21 + st * 2, 34, 28 + st * 2, 45 - B_, 1)); shp(q, rc(4, 19 + b, 11, 33 + b, 2), 2)
        shp(q, rc(8, 17 + b, 28, 36 + b, 3)); dark(q, 10, 32 + b, 27, 33 + b, 0)
        shp(q, rc(11, 4 + b, 28, 18 + b, 4)); dark(q, 19, 9 + b, 30, 14 + b); eyes(q, 23, 10 + b, hit, True); shp(q, pg([(14, 6 + b), (4, 4 + b), (3, -1 + b), (10, 0 + b), (20, 3 + b)])); [line(q, x, 15 + b, x, 17 + b, '#') for x in (21, 24, 27)]
        x = 31 + (2 if bl else 0)
        shp(q, rc(24, 23 + b, x + 1, 28 + b, 1), 1); shp(q, rc(x, 6 + b, x + 11, 43, 3), -1 if bl else 0); shp(q, rc(x + 3, 10 + b, x + 8, 39, 2), 1 if not bl else 0); P(q, ".WW.\nWWWW\nWWWW\nWWWW\n.WW.\n.WW.\n.WW.\n.WW.", x + 4, 19 + b); bolts(q, (x + 1, 12 + b), (x + 9, 12 + b), (x + 1, 36), (x + 9, 36))
        shp(q, el(14, 21 + b, 7.5, 6)); bolts(q, (11, 23 + b), (17, 23 + b)); return q
    up = d == 'up'
    shp(q, rc(13, 34, 21, 45 - A_, 1)); shp(q, rc(26, 34, 34, 45 - B_, 1), 1); shp(q, rc(11, 17 + b, 36, 37 + b, 3))
    shp(q, rc(3, 23 + b, 10, 35 + b, 2)); shp(q, rc(37, 23 + b, 44, 35 + b, 2), 1)
    if up:
        shp(q, rc(14, 18 + b, 33, 35 + b, 2), 1); [dark(q, 17, y + b, 30, y + b, 0) for y in (22, 25, 28, 31)]
    else:
        t = 0 if not bl else -2
        shp(q, pg([(11, 19 + b + t), (24, 16 + b + t), (37, 19 + b + t), (36, 35 + b), (24, 45), (12, 35 + b)]), 0 if not bl else -1); shp(q, pg([(15, 22 + b + t), (24, 20 + b + t), (33, 22 + b + t), (32, 34 + b), (24, 40), (16, 34 + b)]), 1 if not bl else 0)
        P(q, "...WW...\n..WWWW..\n.WWWWWW.\nWWW##WWW\nWW####WW\n...WW...\n..WWWW..\n.WWWWWW.\n.WW..WW.", 20, 24 + b + t); bolts(q, (13, 23 + b + t), (34, 23 + b + t), (15, 35 + b), (32, 35 + b))
    shp(q, el(8, 21 + b, 7.5, 6)); shp(q, el(39.5, 21 + b, 7.5, 6), 1); bolts(q, (5, 23 + b), (11, 23 + b), (36, 23 + b), (42, 23 + b))
    both(q, [(16, 8 + b), (6, 8 + b), (3, 0 + b), (9, 2 + b), (18, 4 + b)])
    shp(q, rc(14, 3 + b, 33, 17 + b, 4))
    if up: shp(q, rc(22, 2 + b, 25, 15 + b, 1), 1)
    else: dark(q, 16, 8 + b, 31, 13 + b); eyes(q, 19, 9 + b, hit); [line(q, x, 14 + b, x, 16 + b, '#') for x in (20, 23, 26)]
    return q
def summoner(d, i, act): # taçlı televizyon: çift çanak anten, hoparlör kulaklar
    q = blank(36, 36); hit = act == 'hit'; call = act == 'call'; b = -1 if act == 'idle' and i else 0; s = 3 if d == '' else 0
    shp(q, rc(8, 30, 14, 34, 1), 1); shp(q, rc(21, 30, 27, 34, 1), 1)
    for x0, x1, x2 in ((13, 7, 5), (22, 28, 30)):
        line(q, x0, 9 + b, x1, 3 + b, '#', 3); line(q, x0, 9 + b, x1, 4 + b, 'L', 1); shp(q, el(x2 + .1, 3 + b, 3.1, 3.1), 0 if not call else -1)
        if call and i: P(q, "W.W\n...\nW.W", x2 - 1, -1 + b) 
    shp(q, pg([(12, 10 + b), (11, 3 + b), (15, 6 + b), (18, 1 + b), (21, 6 + b), (25, 3 + b), (24, 10 + b)]), 0)
    shp(q, rc(1, 15 + b, 5, 25 + b, 1), 1); shp(q, rc(30, 15 + b, 34, 25 + b, 1), 1)
    shp(q, rc(4, 9 + b, 31, 31 + b, 3))
    if d == 'up':
        shp(q, rc(9, 12 + b, 26, 27 + b, 2), 1); [dark(q, 12, y + b, 23, y + b, 0) for y in (15, 18, 21, 24)]
        if call: [line(q, 12, y + b, 23, y + b, 'W') for y in ((15, 21) if i else (18, 24))]
    else:
        dark(q, 7, 12 + b, 28, 26 + b, 2)
        if call:
            for y in range(13 + b, 26 + b):
                for x in range(8, 28):
                    r = math.hypot(x - 17.5, (y - 19 - b) * 1.2)
                    if (r + i * 2) % 5 < 2 and r < 11: dot(q, x, y, 'W' if r < 6 else 'L')
        else:
            eyes(q, 12 + s, 15 + b, hit); P(q, "W.WWWW.W\n.WW..WW." if not hit else ".WWWWWW.\nW......W", 13 + s, 21 + b); [dot(q, x, 13 + b, 'D') for x in range(9, 27, 2)]
        P(q, "WL\nLG", 25, 28 + b); P(q, "WLLLG", 8, 29 + b)
    return q
def prism(d, i, act): # kesme taş: dört yüzeyli, tek öfkeli göz, dönen kırıklar
    q = blank(48, 48); hit = act == 'hit'; warn_ = act == 'warn'; W_ = [17, 14.5, 17, 14.5][i % 4] if act == 'spin' else 17; c = 23.5; b = [0, -1, 0, 1][i % 4] if act == 'spin' else 0
    dx, dy = {'': (1, 0), 'down': (0, 1), 'up': (0, -1)}[d]
    for k in range(4): # kırık parçalar
        a = k * math.pi / 2 + math.pi / 4 + (i * math.pi / 8 if act == 'spin' else 0); x, y = c + 19 * math.cos(a), c + 19 * math.sin(a); r = 3.2 if k % 2 else 2.6
        shp(q, lambda X, Y: abs(X - x) + abs(Y - y) <= r, 0 if not warn_ else -1)
        if warn_ and i: line(q, x, y, c, c, 'L')
    T, B, L_, R_ = (c, 3 + b), (c, 44 + b), (c - W_, c + b), (c + W_, c + b); C = (c, c + b)
    full = pg([T, R_, B, L_])
    shp(q, full, 1)
    for tri, t in (((T, C, L_), 'W'), ((T, C, R_), 'L'), ((B, C, L_), 'G'), ((B, C, R_), 'D')):
        f = pg(list(tri)); 
        for y in range(48):
            for x in range(48):
                if f(x, y) and full(x, y): q[y][x] = t
    for p in (T, B, L_, R_): line(q, *p, *C, '#')
    tip = (c + dx * (W_ + 5 if dx else 0), c + b + dy * 23); n = 4
    shp(q, pg([tip, (c + dx * (W_ - 3) + dy * n, c + b + dy * 15 + dx * n), (c + dx * (W_ - 3) - dy * n, c + b + dy * 15 - dx * n)]), -1 if warn_ else 0)
    in_ = lambda X, Y: abs(X - c) + abs(Y - c - b) <= 9.5
    for y in range(48):
        for x in range(48):
            if in_(x, y): q[y][x] = '#'
    ex, ey = int(c + dx * 2), int(c + b + dy * 2)
    if d == 'up': shp(q, lambda X, Y: abs(X - c) + abs(Y - c - b) <= 7, 1 if not warn_ else -1)
    elif warn_: disc(q, ex, ey, 4 + i, 'W')
    elif hit: P(q, "W...W\n.W.W.\n..W..\n.W.W.\nW...W", ex - 2, ey - 2)
    else: P(q, "WW.....WW\n.WWW.WWW.\n.WLWWWLW.\n..W###W..\n..WL#LW..\n...WWW...", ex - 4, ey - 3)
    line(q, c - 3, 9 + b, c - 8, 16 + b, 'W') ; return q
G_ = dict(GuardianRunner=runner, GuardianShooter=shooter, GuardianDasher=dasher, GuardianExploder=exploder, GuardianShielder=shielder, GuardianSummoner=summoner, GuardianPrism=prism)
def tags(n): return [(t['name'], t['from'], t['to']) for t in json.load(open(f'{DIR}/bo/{n.replace("Guardian", "G")}.json'))['meta']['frameTags']]
def frames(n, fn):
    o = {}
    for t, a, z in tags(n):
        act, _, d = t.partition('_')
        for i in range(z - a + 1): o[a + i] = outline(shatter(shift(fn(d, 0, 'hit'), 0, 0), i)) if act == 'death' else fn(d, i, act)
    return [o[i] for i in range(len(o))]
if __name__ == '__main__':
    J = []
    for k, (n, fn) in enumerate(G_.items()):
        f = frames(n, fn); o = load(n); T_ = {t[0]: t for t in tags(n)}; ix = []
        for t, a, z in tags(n): ix += [a, z] if 'death' not in t else ([a + 1, a + 3] if t == 'death' else [])
        ix = sorted(set(ix), key=ix.index)[:14]; c = 'rnyg'[k % 4]
        J.append(dict(t=n, k=5, n=1, f=[['Şimdiki', strip([o[j] for j in ix], 7, c)], ['Yeni', strip([f[j] for j in ix[:7]], 7, c)]] + ([['Yeni (devam)', strip([f[j] for j in ix[7:]], 7, c)]] if ix[7:] else [])))
    for j in J: j['f'][0][1] = [r[:len(j['f'][1][1][0])] for r in j['f'][0][1]]
    json.dump(J, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
