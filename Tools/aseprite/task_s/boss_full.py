# Boss'lar 48x48: Koç, Gözcü, Kovan, Spor, Dev, Vezir, Yarışçı, Mantar ve ana boss
from guard_b import *
def koc(i, act): # zırhlı koç: burgu boynuz, alın plakası, burun halkası
    q = blank(48, 48); ch = act == 'charge'; hit = act == 'stun'; b = 1 if i else 0; b += 3 if ch else 0
    for x in (10, 32): shp(q, rc(x, 37, x + 6, 45, 1), 1); dark(q, x, 43, x + 6, 43, 0)
    shp(q, el(23.5, 27 + b * .6, 18, 13), 1); shp(q, pg([(12, 17 + b), (36, 17 + b), (33, 24 + b), (14, 24 + b)]), 0)
    for x in (8, 35): shp(q, rc(x, 27 + b, x + 5, 34 + b, 1), 0 if x < 20 else 1); bolts(q, (x + 2, 30 + b))
    for k, cx in ((0, 9), (1, 38)): # boynuz: iç içe üç halka
        cy = 15 + b; s = -1 if not k else 1
        shp(q, el(cx, cy, 9.2, 9.2), 0); shp(q, el(cx - s * .8, cy + .8, 6, 6), 1); shp(q, el(cx - s * 1.5, cy + 1.4, 3, 3), 0)
        shp(q, pg([(cx - s * 2, cy - 9), (cx - s * 12, cy - 7), (cx - s * 12, cy - 1), (cx - s * 6, cy - 3)]), k)
    shp(q, pg([(15, 9 + b), (33, 9 + b), (33, 19 + b), (30, 33 + b), (18, 33 + b), (15, 19 + b)])); shp(q, pg([(18, 6 + b), (30, 6 + b), (28, 12 + b), (24, 15 + b), (20, 12 + b)]), 0); bolts(q, (21, 9 + b), (26, 9 + b))
    dark(q, 16, 17 + b, 32, 23 + b); eyes(q, 19, 18 + b + (1 if hit else 0), hit)
    shp(q, rc(18, 25 + b, 29, 32 + b, 2), 0); P(q, "##....##\n##....##", 20, 27 + b); P(q, "W....W\n.WWWW.", 21, 31 + b)
    if ch: [P(q, t, x, 34) for t, x in (("..LW\nLWWW\n.LL.", 2), ("WL..\nWWWL\n.LL.", 42))]
    if hit: [P(q, ".W.\nWWW\n.W.", x, y) for x, y in ((14, 1), (23, 0), (32, 1))]
    return q
def gozcu(i, act): # gözetleme küresi: zırhlı göz kapakları, objektif, iki iticili
    q = blank(48, 48); aim = act == 'aim'; b = -1 if i else 0
    for k, x in ((0, 1), (1, 39)):
        shp(q, rc(x, 16 + b, x + 7, 30 + b, 2), k); dark(q, x + 1, 19 + b, x + 6, 19 + b, 0); dark(q, x + 1, 27 + b, x + 6, 27 + b, 0); P(q, "WWW\n.W." if i else "WWW\nLWL\n.W.", x + 2, 33 + b)
    line(q, 23, 0, 23, 6 + b, 'L', 2); shp(q, el(23.8, 2 + b, 2.5, 2.5), 0 if not aim else -1)
    shp(q, el(23.5, 24 + b, 17.5, 17.5), 0); disc(q, 23.5, 24.5 + b, 12.5, '#'); shp(q, el(23.5, 24.5 + b, 11.3, 11.3), 1)
    shp(q, el(23.5, 24.5 + b, 7.5, 7.5), 2 if not aim else -1); disc(q, 23.5, 24.5 + b, 4 if not aim else 2.5, '#'); P(q, "WW\nWW", 20, 20 + b); P(q, "W", 26, 27 + b)
    t = 6 if aim else 0
    shp(q, lambda x, y: ((x - 23.5) / 17.5) ** 2 + ((y - 24 - b) / 17.5) ** 2 <= 1 and y < 15 + b + t - abs(x - 23.5) * .25, 0)
    shp(q, lambda x, y: ((x - 23.5) / 17.5) ** 2 + ((y - 24 - b) / 17.5) ** 2 <= 1 and y > 36 + b - t + abs(x - 23.5) * .1, 1)
    bolts(q, (15, 12 + b), (31, 12 + b), (23, 9 + b), (18, 38 + b), (29, 38 + b))
    if aim: P(q, "W..W\n....\nW..W", 22, 23 + b)
    return q
def kovan(i, act): # drone gemisi: dört kapaklı hangar, köprüde öfkeli ekran
    q = blank(48, 48); op = act == 'open'; b = 1 if i else 0
    for k, x in ((0, 0), (1, 39)): shp(q, rc(x, 12 + b, x + 8, 20 + b, 3), k); disc(q, x + 4, 16 + b, 2.4, '#'); line(q, x + 1 + 2 * b, 16 + b, x + 7 - 2 * b, 16 + b, 'W')
    shp(q, rc(12, 39 + b, 18, 45, 1), 2); shp(q, rc(29, 39 + b, 35, 45, 1), 2); [P(q, ("WWW" if i else "LWL\n.W."), x, 45) for x in (14, 31)]
    shp(q, rc(5, 8 + b, 42, 40 + b, 5)); shp(q, rc(15, 3 + b, 32, 19 + b, 3)); dark(q, 17, 7 + b, 30, 16 + b); eyes(q, 19, 8 + b, False); P(q, "W.WWWW.W\n.W.WW.W.", 20, 13 + b)
    for k, (x, y) in enumerate(((8, 21), (26, 21), (8, 31), (26, 31))):
        shp(q, rc(x, y + b, x + 13, y + 7 + b, 1), 1 + k % 2)
        if op: dark(q, x + 1, y + 1 + b, x + 12, y + 6 + b, 0); P(q, "..WWWW..\n.WW##WW.\nLWWWWWWL\n..L..L..", x + 3, y + 2 + b)
        else: [line(q, x + 1, y + v + b, x + 12, y + v + b, '#') for v in (2, 5)]; P(q, "WW", x + 6, y + 3 + b)
    line(q, 23, 0, 23, 3 + b, 'L', 1); P(q, "W" if i else "WWW", 23 if i else 22, 0); bolts(q, (9, 12 + b), (37, 12 + b), (23, 24 + b), (23, 34 + b)); return q
def cap(q, cx, cy, rx, ry, spots, glow=0): # mantar şapkası: kubbe, iri benekler, altta solungaç gölgesi
    shp(q, el(cx, cy + 1, rx * .86, 3.6), 3)
    for x in range(int(cx - rx * .8), int(cx + rx * .8), 3): line(q, x, cy, x, cy + 4, '#')
    shp(q, lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and y <= cy + .5, 1 if not glow else 0)
    for sx, sy, r in spots:
        x0, y0 = cx + sx * rx, cy - sy * ry
        for y in range(int(y0 - r) - 1, int(y0 + r) + 2):
            for x in range(int(x0 - r) - 1, int(x0 + r) + 2):
                d = math.hypot(x - x0, (y - y0) * 1.15)
                if d <= r and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= .93 and y < cy: dot(q, x, y, ('W' if d < r - 1 or y < y0 else 'L') if not glow else '#' if d > r - 1.2 else 'W')
def spor(i, act): # küçük kızgın mantar: dik şapka, kısa kollar
    q = blank(48, 48); sp = act == 'spray'; b = 1 if i else 0
    shp(q, rc(12, 41, 21, 45, 2), 1); shp(q, rc(26, 41, 35, 45, 2), 2); shp(q, el(9.5, 33 + b - sp * 5, 4, 3.6), 0); shp(q, el(37.5, 33 + b - sp * 5, 4, 3.6), 1)
    shp(q, pg([(15, 22 + b), (33, 22 + b), (36, 43), (12, 43)]), 0)
    P(q, "WW........WW\n###......###\n#W##....##W#\n#WW#....#WW#\n.##......##.", 18, 29 + b); P(q, "##########\n#W#WW#WW##\n.########." if not sp else ".######.\n########\n########\n.######.", 19 + sp, 36 + b)
    cap(q, 23.5, 22 + b, 22, 20 + sp, ((-.5, .3, 4), (.02, .62, 4.6), (.52, .32, 3.8), (-.12, .15, 2.4), (.8, .1, 1.8), (-.85, .08, 1.6)), sp)
    if sp: [P(q, t, x, y) for t, x, y in ((".W.\nWWW\n.W.", 3, 3), ("WW\nWW", 41, 5), (".W.\nWWW\n.W.", 34, 0), ("W", 12, 1))]
    return q
def mantar(act, i): # büyük boss: geniş yayvan şapka, iri yumruklar, dişli ağız
    q = blank(48, 48); b = {'idle': i, 'crouch': 5, 'air': -2, 'land': 6, 'spit': i, 'roots': 2 + i}[act]
    fy = {'idle': 33 + i, 'crouch': 37, 'air': 25, 'land': 40, 'spit': 31, 'roots': 41}[act]; fo = {'air': 1, 'land': -1, 'roots': -1}.get(act, 0)
    ft = 45 if act != 'air' else 42
    shp(q, rc(11 + fo, ft - 5, 21 + fo, ft, 2), 1); shp(q, rc(27 - fo, ft - 5, 37 - fo, ft, 2), 2)
    shp(q, pg([(14, 22 + b), (34, 22 + b), (38, ft - 3), (10, ft - 3)]), 0)
    shp(q, pg([(10, 27 + b), (15, 27 + b), (11, fy + 1), (5, fy)]), 1); shp(q, pg([(33, 27 + b), (38, 27 + b), (43, fy), (37, fy + 1)]), 2)
    shp(q, el(6.5, fy, 6, 5.2), 0); shp(q, el(41.5, fy, 6, 5.2), 1); [line(q, x, fy, x, fy + 3, '#') for x in (4, 7, 40, 43)]
    y = 25 + b; P(q, "WWW..........WWW\n####........####\n#WW##......##WW#\n#WWW#......#WWW#\n.####......####.", 16, y)
    if y + 11 <= 45: P(q, "..############..\n.#WW#WW#WW#WW##.\n.#W##W##W##W###.\n.##############.\n.#W##W##W##W###.\n..############.." if act != 'spit' else "....########....\n...##########...\n..####WWWW####..\n..###WWWWWW###..\n...##########...\n....########....", 16, y + 6)
    cap(q, 23.5, 19 + b, 23, 17 + (0 if act == 'air' else -1 if act in ('crouch', 'land') else 0), ((-.55, .35, 4.2), (-.05, .66, 5), (.5, .45, 4.6), (.12, .2, 2.6), (.84, .14, 2), (-.84, .1, 1.8), (-.3, .12, 1.8)), act == 'spit' and i)
    if act == 'land' or act == 'roots': [P(q, t, x, 44) for t, x in (("..W.\nLWWL", 0), (".W..\nLWWL", 44))]
    if act == 'roots': [line(q, x, 47, x + d, 42 - i, 'W', 1) for x, d in ((2, 2), (12, -2), (35, 2), (45, -2))]
    return q
# --- Ana boss: ekranın içine yerleşmiş virüs. Dört tüplü taç, kablo boynuzlar, yırtık pelerin, havada iki el.
def hand(q, x, y, k, open_, fl): # avuç + üç parmak
    s = 1 if k else -1
    for j in range(3):
        fx = x + (j - 1) * 4; shp(q, rc(fx - 1, y - (9 if open_ else 1) + (j != 1) * 2, fx + 1, y + (-3 if open_ else 7) - (j != 1), 1), k)
    shp(q, el(x, y, 5.5, 4.6), k); disc(q, x, y, 1.6, '#' if not fl else 'W')
    if fl: P(q, ".W.\nWWW\n.W.", x - 1, y - 14)
def ana(act, i):
    q = blank(48, 48); at = act == 'attack'; ph = act == 'phase'; b = i if act == 'idle' else -1 if at else 0; c = 23.5
    t = 1 if i % 2 else -1 # pelerinin ucu dalgalanır
    shp(q, pg([(12, 27 + b), (36, 27 + b), (40, 38), (37 + t, 46), (33, 41), (30 + t, 48), (26, 42), (23 + t, 48), (19, 42), (16 + t, 48), (13, 41), (9 + t, 46), (7, 38)]), 2)
    [line(q, x, 31 + b, x + (x - c) * .12, 39, '#') for x in (16, 32)]
    shp(q, rc(19, 31 + b, 28, 39 + b, 1), 1); dark(q, 21, 33 + b, 26, 37 + b, 0); P(q, "WWWW\nWWWW\nWWWW" if at else "LWWL\nWWWW\nLWWL", 22, 34 + b); [P(q, "W", x, y + b) for x in (17, 30) for y in (32, 34, 36, 38)]
    both(q, [(11, 15 + b), (4, 14 + b), (0, 7 + b), (1, -1 + b), (5, 5 + b), (9, 8 + b), (13, 8 + b)], 1) # boynuz
    for k in range(4): # tüpler
        x = 12 + k * 7; y = (1 if k in (1, 2) else 3) + b; shp(q, rc(x, y, x + 3, y + 9, 1), 1); on = not at or k % 2 == i or ph
        for yy in range(y + 2, y + 8): dot(q, x + 1, yy, 'W' if on else 'D'); dot(q, x + 2, yy, 'W' if on else 'D')
    shp(q, pg([(8, 10 + b), (40, 10 + b), (42, 20 + b), (36, 31 + b), (12, 31 + b), (6, 20 + b)]), 0)
    dark(q, 11, 13 + b, 36, 27 + b, 4)
    if at: P(q, "WWWW............WWWW\n.WWWWWW......WWWWWW.\n..WWWWWW....WWWWWW..\n...WWWW......WWWW...", 14, 14 + b); P(q, "W..W..W..W..W..W\nWWWWWWWWWWWWWWWW\nWW##W##WW##W##WW\n.W..W..WW..W..W.", 16, 21 + b)
    else: P(q, ANG2, 17, 15 + b); P(q, "W............W\nWWW.W.WW.W.WWW\n.WWWWWWWWWWWW.\n...WW.WW.WW...", 17, 21 + b)
    bolts(q, (9, 12 + b), (38, 12 + b), (13, 29 + b), (33, 29 + b))
    y = 24 - i * 2 if at else 34 + (1 - i if act == 'idle' else 0)
    hand(q, 5, y, 0, at, at and i); hand(q, 42, y, 1, at, at and not i)
    if ph: # yayın bozulur: karıncalanma ve satır kayması
        rnd = random.Random(i + 11)
        for yy in range(13, 28):
            for x in range(12, 36):
                if rnd.random() < (.45, .95, .5)[i]: q[yy][x] = rnd.choice('WLGD##')
        for yy in range(0, 48, 3):
            k = rnd.choice(((0, 0, 0, 2, -2), (0, 3, -4, 5, -3), (0, 0, 2, -3, 1))[i])
            for z in range(yy, min(48, yy + 3)): q[z] = [q[z][x - k] if 0 <= x - k < 48 else '.' for x in range(48)]
        if i == 1: q = [['W' if c in 'LG' else c for c in r] for r in q]
    return outline(q)
def dev(act, i): # dövüşçü: dev omuz, dev eldiven, şampiyon kemeri
    q = blank(48, 48); st = [0, 1, 0, -1][i] if act == 'walk' else 0; hit = act == 'stun'
    b = {'idle': i, 'walk': -(i % 2), 'charge': 4 + i, 'jump': -1, 'land': 7, 'punch': 1, 'stun': 4 + i}[act]
    A_, B_ = max(0, st) * 2, max(0, -st) * 2; j = 4 if act == 'jump' else 0
    for x, up, k in ((12, A_, 1), (28, B_, 2)): shp(q, rc(x + 1, 32 + min(b, 5), x + 7, 43 - up - j), k); shp(q, rc(x - 1, 40 - up - j, x + 9, 45 - up - j, 2), k - 1)
    shp(q, pg([(8, 17 + b), (40, 17 + b), (34, 35 + b), (14, 35 + b)]), 0); line(q, 24, 19 + b, 24, 30 + b, 'G'); line(q, 17, 26 + b, 31, 26 + b, 'G')
    dark(q, 13, 31 + b, 35, 35 + b, 0); shp(q, el(24, 33 + b, 5, 3.4), -1); P(q, ".#.\n###\n#.#", 23, 32 + b)
    F = {'idle': ((7, 34 + i), (41, 34 + i)), 'walk': ((7, 33 - st * 3), (41, 33 + st * 3)), 'charge': ((9, 35 + i), (39, 35 + i)), 'jump': ((7, 10), (41, 10)), 'land': ((7, 40), (41, 40)), 'punch': (((7, 34), (41, 17)), ((7, 34), (30, 31)))[i % 2], 'stun': ((7, 40), (41, 40))}[act]
    for k, (x, y) in enumerate(F): line(q, 8 if not k else 38, 22 + b, x - 2, y - 2, '#', 6); line(q, 9 if not k else 39, 23 + b, x - 1, y - 1, 'LG'[k], 4)
    for k, x in ((0, 9.5), (1, 38.5)):
        shp(q, el(x, 19 + b, 9.2, 7), k)
        for d in (-4, 1, 6): sx = x + (d if not k else -d) - 1; shp(q, pg([(sx - 2, 15 + b), (sx + .5, 8 + b), (sx + 3, 15 + b)]), 0)
        bolts(q, (int(x) - 5, 21 + b), (int(x) + 3, 21 + b))
    shp(q, rc(16, 5 + b, 32, 20 + b, 4)); shp(q, rc(22, 2 + b, 26, 9 + b, 1), -1); dark(q, 17, 9 + b, 31, 15 + b); eyes(q, 19, 10 + b + hit, hit); [line(q, x, 17 + b, x, 19 + b, '#') for x in (21, 24, 27)]
    for k, (x, y) in enumerate(F):
        big = act == 'punch' and i == 1 and k == 1; r = 9 if big else 7
        shp(q, rc(x - r, y - r + 1, x + r, y + r - 1, 4), k if not big else -1); [line(q, x + d, y + 1, x + d, y + r - 2, '#') for d in (-4, 0, 4)]; line(q, x - r + 1, y, x + r - 1, y, '#'); P(q, "WWW", x - 4, y - r + 3)
    if act == 'charge': [P(q, "WWL\n.LLW", x, y) for x, y in ((0, 20 + i * 3), (43, 24 - i * 3))]
    if act == 'land': [P(q, t, x, 44) for t, x in (("W..\nLWL\nWLWW", 0), ("..W\nLWL\nWWLW", 44))]
    if hit: [P(q, ".W.\nWWW\n.W.", x + i, y) for x, y in ((12, 3), (22, 0), (33, 3))]
    if act == 'punch' and i: [line(q, 30 + math.cos(a) * 11, 31 + math.sin(a) * 11, 30 + math.cos(a) * 14, 31 + math.sin(a) * 14, 'W') for a in (.3, 1.2, 2.2, 5.5)]
    return q
def vezir(act, i): # satranç veziri: taç başa oturur, kat kat kaide, uzun mızrak
    q = blank(48, 48); b = i if act == 'idle' else -1 if act == 'cast' else 0; c = 21
    def tac(gl):
        shp(q, pg([(c - 9, 3 + b), (c - 5, 7 + b), (c - 3, 1 + b), (c + .5, 6 + b), (c + 4, 1 + b), (c + 6, 7 + b), (c + 10, 3 + b), (c + 7, 12 + b), (c - 6, 12 + b)]), -1 if gl else 0)
        for x, y in ((c - 9, 3), (c - 3, 1), (c + 3, 1), (c + 9, 3)): P(q, "WW\nWW", x, y + b)
        dark(q, c - 5, 10 + b, c + 6, 10 + b, 0); [dot(q, x, 10 + b, 'W') for x in (c - 3, c, c + 1, c + 4)]
    shp(q, rc(4, 41, 38, 46, 2), 1); shp(q, rc(7, 37, 35, 41, 1), 0)
    shp(q, pg([(13, 21 + b), (30, 21 + b), (33, 38), (10, 38)]), 0); [line(q, x, 25 + b, x + (x - c) * .16, 36, 'D') for x in (15, 18, 25, 28)]; dark(q, 20, 24 + b, 22, 36, 0); line(q, 21, 25 + b, 21, 35, 'W')
    shp(q, pg([(2, 18 + b), (12, 20 + b), (12, 29 + b), (7, 34 + b)]), 1)
    shp(q, pg([(1, 15 + b), (13, 18 + b), (30, 18 + b), (42, 15 + b), (34, 25 + b), (22, 23 + b), (9, 25 + b)]), 0); shp(q, el(c + .5, 22 + b, 2.6, 2.6), -1)
    shp(q, rc(c - 6, 10 + b, c + 7, 20 + b, 3)); dark(q, c - 4, 13 + b, c + 5, 17 + b); P(q, "WW....WW\n.WW..WW.", c - 3, 14 + b); tac(act == 'cast')
    if act == 'aim':
        shp(q, rc(26, 27, 34, 31, 1), 0); shp(q, rc(30, 28, 42, 30), 1); shp(q, pg([(40, 25), (48, 29.5), (40, 34)]), -1); shp(q, rc(31, 26, 35, 32, 1), 0)
    else:
        y = b - (3 if act == 'cast' else 0); shp(q, rc(39, 12 + y, 41, min(45, 42 + y)), 1); shp(q, pg([(40.5, -1 + y), (45, 8 + y), (42, 14 + y), (39, 14 + y), (36, 8 + y)]), -1 if act == 'cast' else 0); shp(q, rc(35, 13 + y, 45, 15 + y, 1), 1)
        shp(q, pg([(32, 21 + b), (37, 21 + b), (41, 27 + y), (37, 30 + y)]), 1); shp(q, rc(37, 25 + y, 43, 30 + y, 1), 0); dark(q, 38, 27 + y, 42, 27 + y, 0)
        if act == 'cast': [P(q, ".W.\nWWW\n.W.", x, z) for x, z in (((33, 3), (44, 17)) if i else ((45, 0), (32, 9)))]
    return q
def vezir_all():
    o = [vezir(*a) for a in (('idle', 0), ('idle', 1), ('aim', 0), ('cast', 0), ('cast', 1))]; q = o[0]; rnd = random.Random(4)
    for z in (0, 1): # satır satır silinir
        n = blank(48, 48)
        for y in range(48):
            if z and y % 4 != 1 or not z and y % 4 == 3: continue
            k = rnd.randint(-3, 3) * (1 + z)
            for x in range(48):
                if 0 <= x - k < 48 and q[y][x - k] != '.' and (not z or (x // 3 + y) % 2): n[y][x] = q[y][x - k] if q[y][x - k] != '#' or not z else '.'
        o.append(n)
    return o
def yarisci(k, act): # üstten yarış arabası: öfkeli ön cam, dişli ızgara, iri kanat; şekiller döndürülür
    q = blank(48, 48); a = k * math.pi / 4; ca, sa = math.cos(a), math.sin(a); sc = (.88 if k % 2 else 1) * (.9 if act == 'boost' else 1); o = 2.5 if act == 'boost' else 0
    T = lambda u, v: (23.5 + ((u + o) * ca + v * sa) * sc, 23.5 + (-(u + o) * sa + v * ca) * sc)
    G = lambda p: pg([T(*z) for z in p]); bx = lambda u0, v0, u1, v1: G([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    def fill(f, c):
        for y in range(48):
            for x in range(48):
                if f(x, y): q[y][x] = c
    for u in (-12, 11):
        for v in (-16, 16):
            shp(q, bx(u - 5, v - 4, u + 5, v + 4), 2); [line(q, *T(u + d, v - 3), *T(u + d, v + 3), '#') for d in (-3, 0, 3)]
    shp(q, G([(-17, -11), (-6, -14), (4, -12), (14, -13), (21, -8), (22, 0), (21, 8), (14, 13), (4, 12), (-6, 14), (-17, 11)]))
    for v in (-1, 1): fill(G([(-15, v * 8), (4, v * 9.5), (4, v * 11), (-15, v * 10)]), 'D')
    shp(q, bx(-22, -17, -16, 17), 0); [line(q, *T(-21, v), *T(-17, v), '#') for v in (-12, 0, 12)]
    if act == 'boost':
        for v in (-7, 7): fill(G([(-22.5, v - 3.5), (-22.5, v + 3.5), (-29, v)]), 'L'); fill(G([(-22.5, v - 1.8), (-22.5, v + 1.8), (-27, v)]), 'W')
    fill(G([(-13, -7), (-4, -9), (9, -10), (12, -6), (12, 6), (9, 10), (-4, 9), (-13, 7)]), '#')
    shp(q, bx(-11, -5, -3, 5), 1)
    if act == 'stun':
        for v in (-5, 5): line(q, *T(9, v - 2), *T(4, v + 2), 'W'); line(q, *T(4, v - 2), *T(9, v + 2), 'W')
        [P(q, t, x, y) for t, x, y in ((".LL.\nLWWL\n.LL.", 14, 0), ("GL\nLG", 27, 2))]
    else:
        for v in (-1, 1): fill(G([(9.5, v * 8.5), (5, v * 8), (3.5, v * 1.5), (6, v * 1.5)]), 'W')
    fill(G([(16, -8), (20, -6), (20, 6), (16, 8)]), '#'); [fill(G([(16.5, v - 1.4), (19.5, v - .3), (19.5, v + .3), (16.5, v + 1.4)]), 'W') for v in (-5, -1.7, 1.7, 5)]
    return q
def dogru(fn, spec): return [fn(i, a) for a, i in spec]
B_ = dict(BossKoc=lambda: dogru(koc, (('idle', 0), ('idle', 1), ('charge', 0), ('stun', 0))), BossGozcu=lambda: dogru(gozcu, (('idle', 0), ('idle', 1), ('aim', 0))),
     BossKovan=lambda: dogru(kovan, (('idle', 0), ('idle', 1), ('open', 0))), BossSpor=lambda: dogru(spor, (('idle', 0), ('idle', 1), ('spray', 0))),
     BossShroom=lambda: [mantar(*a) for a in (('idle', 0), ('idle', 1), ('crouch', 0), ('air', 0), ('land', 0), ('spit', 0), ('spit', 1), ('roots', 0), ('roots', 1))],
     BossCekirdek=lambda: [ana(*a) for a in (('idle', 0), ('idle', 1), ('attack', 0), ('attack', 1), ('phase', 0), ('phase', 1), ('phase', 2))], BossBrawler=lambda: [dev(a, i) for a, n in (('idle', 2), ('walk', 4), ('charge', 2), ('jump', 1), ('land', 1), ('punch', 2), ('stun', 2)) for i in range(n)], BossQueen=vezir_all, BossRacer=lambda: [yarisci(k, a) for a in ('drive', 'boost') for k in range(8)] + [yarisci(6, 'stun')])
OUTB = {**{n: {'Body': [outline(q) for q in f()]} for n, f in B_.items()}, **{n: {'Body': frames(n, f)} for n, f in G_.items()}}
OUTB['GuardianShooter']['Gun'] = [polish(q, 12) if box(q) != (0, 0, 0, 0) else q for q in load('GuardianShooter', 'Gun')]
def lua(path):
    enc = lambda q: '"' + ''.join('......' if c == '.' else PAL[c].lower() for r in q for c in r) + '"'
    open(path, 'w').write('local F={' + ','.join(f'{n}={{' + ','.join(f'{l}={{' + ','.join(map(enc, f)) + '}' for l, f in v.items()) + '}' for n, v in OUTB.items()) + '''}
local pc=app.pixelColor
for name,ls in pairs(F) do
  local sp=app.open(app.params.dir.."/"..name..".aseprite") local w,h,c=sp.width,sp.height,0
  for _,ly in ipairs(sp.layers) do local fr=ls[ly.name] assert(fr and #fr==#sp.frames,name.." "..ly.name)
    for i,s in ipairs(fr) do assert(#s==w*h*6,name)
      local im=Image(w,h) for k=0,w*h-1 do local t=s:sub(k*6+1,k*6+6) if t~="......" then im:drawPixel(k%w,k//w,pc.rgba(tonumber(t:sub(1,2),16),tonumber(t:sub(3,4),16),tonumber(t:sub(5,6),16),255)) end end
      local old=ly:cel(i) if old then sp:deleteCel(old) end sp:newCel(ly,i,im,Point(0,0)) c=c+1 end end
  sp:saveAs(sp.filename) print(name.." "..#sp.frames.." kare, "..c.." cel") sp:close()
end
''')
if __name__ == '__main__' and OUT.endswith('.lua'): lua(OUT)
elif __name__ == '__main__':
    J = []
    for n, c in zip(B_, 'rnygggrny'):
        o, f = load(n), [outline(q) for q in B_[n]()]; assert len(o) == len(f), (n, len(o), len(f)); m = min(14, len(f))
        J.append(dict(t=n, k=4, n=1, f=[['Şimdiki', strip(o[:m], m, c)], ['Yeni', strip(f[:m], m, c)]]))
    D_ = frames('GuardianDasher', dasher); J.append(dict(t='GuardianDasher', k=6, n=1, f=[['Yeni', strip([D_[j] for j in (0, 1, 2, 3, 5, 10, 11)], 7, 'y')]]))
    g = OUTB['GuardianShooter']; J.append(dict(t='Nişancı Bekçisi: silahıyla', k=6, n=1, f=[['Yeni', strip([[[b if b != '.' else a for a, b in zip(x, y)] for x, y in zip(g['Body'][j], g['Gun'][j])] for j in (0, 1, 2, 3, 10, 11)], 6, 'n')]]))
    J.append(dict(t='Dev ve Yarışçı yakından', k=6, n=1, f=[['', strip([OUTB['BossBrawler'][ 'Body'][j] for j in (0, 3, 6, 8, 11)], 5, 'r')], ['', strip([OUTB['BossRacer']['Body'][j] for j in (0, 3, 8, 11, 16)], 5, 'y')]]))
    json.dump(J, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
