# Eski ara boss'lar (Koç, Gözcü, Kovan, Spor) ve eldeki silahların taslakları. python mini_b.py <dump klasörü> <çıktı.json>
from rest_b import *
def ell(q, cx, cy, rx, ry, dark=0, clip=None): # ışığı sol üstten alan dolu elips
    T = 'WLGD'
    for y in range(len(q)):
        for x in range(len(q[0])):
            ins = lambda a, b: ((a + .5 - cx) / rx) ** 2 + ((b + .5 - cy) / ry) ** 2 <= 1
            if not ins(x, y) or clip and not clip(x, y): continue
            if not all(ins(x + u, y + v) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))): q[y][x] = '#'; continue
            v = (x + .5 - cx) / rx * .5 + (y + .5 - cy) / ry * .8
            q[y][x] = T[max(0, min(3, (0 if v < -.25 else 1 if v < .15 else 2 if v < .5 else 3) + dark))]
    return q
def mirror(a): return [r[::-1] for r in art(a)]
# ---- KOÇ: demir alınlıklı koçbaşı, boğumlu sarmal boynuzlar
def horn(q, cx, cy, r, side):
    for y in range(48):
        for x in range(48):
            dx, dy = (x + .5 - cx) * side, y + .5 - cy; d = math.hypot(dx, dy)
            if d > r: continue
            a = (math.atan2(dy, dx) / (2 * math.pi)) % 1
            t = (d + a * 5) % 5 # sarmal
            if d > r - 1 or t < 1.1 and d > 2: c = '#'
            elif d <= 2: c = 'D'
            elif int(a * 14) % 2 and t < 2.4: c = 'G'
            else: v = dx * side * .5 + dy * .8; c = 'W' if v < -r * .3 else 'L' if v < r * .25 else 'G' if v < r * .6 else 'D'
            q[y][x] = c
FACE = S("""
...############...
..#WWWWWWLLLLGG#..
.#WLLLLLLLLLLGGD#.
.#WL#WL#WL#WL#GD#.
.#WLLLLLLLLLGGGD#.
.################.
#WL##########GGD#.
#WL#WW####WW#GGD#.
#WLL#WWW#WWW#GGD#.
#LLLL#######GGGD#.
.#LLLLLGGGGGGGD#..
.#LLLWWLLLLGGDD#..
..#LW##LL##GGD#...
..#LL##LL##GDD#...
...#GGGGGGDDD#....
....#########.....""", 18)
LEG = "\n#WLLGD#\n#LLGGD#\n#LGGDD#\n#######\n#WLGGD#\n#GGDDD#\n.#####."
def koc(dy=0, charge=0, stun=0, l=0):
    q = new(48, 48)
    for x, k in ((9, 0), (17, l), (25, 0), (32, l)): P(q, LEG, x, 39 - k)
    ell(q, 24, 31 + dy, 18, 12)
    for x, y in ((12, 33), (16, 38), (31, 38), (35, 33), (22, 40)): P(q, "\nG.G\n.D.", x - 1, y + dy) # yün kıvrımı
    fy = 13 + dy + (5 if charge else 0)
    horn(q, 10, 17 + dy + (3 if charge else 0), 9.5, -1); horn(q, 38, 17 + dy + (3 if charge else 0), 9.5, 1)
    F = FACE
    if stun: F = sub(FACE, {7: "#WL#W#W##W#W#GGD#.", 8: "#WLL#W####W##GGD#.", 6: "#WL##W####W##GGD#."})
    P(q, F, 15, fy)
    if charge: P(q, "W..L\n.WW.\nL..W", 2, 38); P(q, "L..W\n.WW.\nW..L", 42, 38); P(q, "WL\n.W", 17, fy + 16); P(q, "LW\nW.", 28, fy + 16)
    if stun: P(q, "..W..\n.WWW.\n..W..", 13, 2); P(q, ".W.\nWWW\n.W.", 24, 0); P(q, "..W..\n.WWW.\n..W..", 32, 3)
    return q
koc_f = [koc(), koc(1), koc(1, 1, 0, 2), koc(2, 0, 1)]
# ---- GÖZCÜ: zırhlı gözetleme merceği; kapakları nişanda kısılır, çevresinde üç küçük mercek
def gozcu(dy=0, aim=0, k=0):
    q = new(48, 48); cx, cy = 24, 23 + dy
    P(q, "\n#WLGD#\n#LGGD#\n######", 21, 38 + dy); P(q, "\n##########\n#WLLLGGGD#\n.########.", 19, 41 + dy)
    ell(q, cx, cy, 18, 16)
    for a in range(8): # çerçeve perçinleri
        x, y = int(cx + 16 * math.cos(a * math.pi / 4 + .39)), int(cy + 14 * math.sin(a * math.pi / 4 + .39)); q[y][x] = '#'
    ell(q, cx, cy, 14, 12, -1)
    for y in range(48):
        for x in range(48):
            d = math.hypot(x + .5 - cx, y + .5 - cy)
            R = 9 if not aim else 8
            if d <= R: q[y][x] = '#' if d > R - 1 else ('G' if y < cy else 'D') if d > (4.5 if not aim else 3) else '#'
    P(q, "WWW\nWW.\nW..", 18, cy - 6); P(q, "W" if not aim else "WW\nWW", 23, cy - 1 if aim else cy + 1)
    if aim: # kapaklar
        for y in range(48):
            for x in range(48):
                ins = ((x + .5 - cx) / 14.5) ** 2 + ((y + .5 - cy) / 12.5) ** 2 <= 1
                if ins and abs(y + .5 - cy) > 5: q[y][x] = '#' if abs(y + .5 - cy) < 6.1 else ('W' if y < cy - 8 else 'L') if y < cy else ('G' if y < cy + 8 else 'D')
        P(q, "#" * 9, 20, cy - 9); P(q, "#" * 9, 20, cy + 8)
    M = "\n..###..\n.#WLG#.\n#WL##G#\n#L##GD#\n.#GGD#.\n..###.."
    for x, y in [((0, 4), (41, 6), (2, 36)), ((1, 1), (41, 10), (0, 33)), ((0, 9), (41, 9), (40, 34))][k]: P(q, M, x, y)
    if aim: P(q, "W.W.W", 38, cy); 
    return q
goz_f = [gozcu(), gozcu(1, 0, 1), gozcu(0, 1, 2)]
# ---- KOVAN: petek değil, drone taşıyan zırhlı hangar; dört kapağı açılır, ortada ekran yüzü
BAY = S("\n############\n#WWLLLLLGGD#\n#WLLLLLGGGD#\n#D##D##D##D#\n#WLLLLGGGGD#\n#LLLLGGGGDD#\n#D##D##D##D#\n#LLGGGGGDDD#\n############", 12)
BAYO = S("\n############\n#WLWLWLWLWG#\n############\n###..#....##\n############\n############\n############\n#GLGLGLGLGD#\n############", 12)
BAYO = [r.replace('.', '#') for r in BAYO]
DRN = "\n.####.\n#WLLG#\n#W##G#\n#LGGD#\n.####."
def kovan(dy=0, op=0, blink=0):
    q = new(48, 48)
    P(q, "\n.######.\n#WWLLGG#\n########", 20, 1 + dy); P(q, "\n#WG#\n#LD#", 22, 4 + dy)
    for x in (6, 34): P(q, "\n#WLLGGD#\n#LGGDDD#\n.######.", x, 41)
    for y in range(6, 42):
        for x in range(2, 46):
            c = 5 - min(x - 2, 45 - x, 5) + 5 - min(y - 6, 41 - y, 5)
            if c > 6: continue
            e = x in (2, 45) or y in (6, 41) or c == 6
            q[y + dy][x] = '#' if e else 'W' if y < 9 or x < 5 else 'D' if y > 37 or x > 41 else 'L' if x + y < 50 else 'G'
    for (x, y) in ((6, 10), (30, 10), (6, 28), (30, 28)):
        P(q, BAYO if op else BAY, x, y + dy)
        if op: P(q, DRN, x + 3, y + 2 + dy)
    P(q, S("\n.##############.\n#WWWWWWLLLLLGGG#\n#W############D#\n#W#WW######WW#D#\n#L##WWW##WWW##D#\n#L###WW##WW###D#\n#L############D#\n#L##WWWWWWWW##D#\n#G############D#\n#GGGDDDDDDDDDDD#\n.##############.", 16), 16, 18 + dy)
    P(q, "W" if blink else "D", 8, 25 + dy); P(q, "D" if blink else "W", 39, 25 + dy)
    if op: P(q, "W.\n.W", 0, 3); P(q, ".W\nW.", 46, 3)
    return q
kov_f = [kovan(), kovan(1, 0, 1), kovan(0, 1)]
# ---- SPOR: kaşları çatık mantar; şapkasında gözenekler, altında solungaç
def spor(dy=0, sp=0):
    q = new(48, 48); h = -2 if sp else 0
    ell(q, 24, 35 + dy, 9.5, 11)
    for x in (13, 26): P(q, "\n.######.\n#WLLGGD#\n#LGGDDD#\n.######.", x + 1, 43)
    ell(q, 24, 19 + dy + h, 22, 15 if not sp else 16, 0, lambda x, y: y < 22 + dy + h)
    P(q, ["#" * 44, ".#" + "GD" * 20 + "#.", "..##" + "DG" * 18 + "##..", "....#" + "#" * 34 + "#...."], 2, 22 + dy + h)
    for x, y, r in ((13, 13, 3.6), (25, 9, 3.2), (34, 15, 3.4), (20, 18, 2), (7, 18, 2), (40, 19, 1.8)):
        for yy in range(48):
            for xx in range(48):
                d = math.hypot(xx + .5 - x, yy + .5 - y - dy - h)
                if d <= r: q[yy][xx] = ('W' if d < r - 1.2 else '#') if sp else ('D' if d < r - 1 else 'G')
    P(q, S("\nWW........WW\n.WWW....WWW.\n...W....W...", 12) if False else S("\n##........##\n.###....###.\n.#W#....#W#.\n.###....###.", 12), 18, 30 + dy)
    P(q, "\n..####..\n.#WDDW#.\n.######." if sp else "\n.######.\n#.#..#.#", 20, 37 + dy)
    if sp:
        for x, y in ((12, 1), (24, 0), (33, 2), (5, 5), (41, 6), (18, 3)): P(q, ".W.\nWLW\n.W.", x - 1, y)
    return q
spo_f = [spor(), spor(1), spor(0, 1)]
# ---------------- SİLAHLAR ---------------- (16x8, namlu sağda, kabza yeri aynı)
WPN = dict(single="""
................
....##########..
...#WWWWWWWLLG#.
...#WLLGG#LLGG#.
...#LGGDD#####..
...#WL###.......
...#GD#.........
....##..........""", triple="""
.....##########.
....#WWLLLLLLGG#
...#WLGD########
...#WLLWWWLLLGG#
...#LGGD########
....#WLLLLLLLGG#
...#GD#########.
....##..........""", sniper="""
.....######.....
....#WL##GD#....
.####D###D######
#WLLWWWWWLLLLGG#
#LGGLLGGGGD#####
#GD##GD####.....
.##.#GD#........
.....##.........""", auto="""
................
...###########..
..#WWLLLLLLLGG#.
..#WL#G#G#G#LGD#
..#LGGGGDDDDD##.
...#WL##WL###...
...#GD#.#GD#....
....##...##.....""", bomb="""
......########..
....##WWLLLLGG#.
...#WLLL####LGD#
...#WLL######GD#
...#LGG#DDDD#GD#
...#GD##GGGGDD#.
...#GD#.######..
....##..........""", shotgun="""
................
..#############.
.#WWWLLLLLLLLLG#
.#WLLD##########
.#LGGLLLGGGGGGD#
.#GD##DWDWDW##..
.#GD#..#####....
..##............""", ice="""
..........#.#...
....######W#L##.
...#WWLLL#WWLLG#
...#WL#W#LWWLGD#
...#LG#L#G#LLGD#
...#GD####D#G##.
...#GD#....#.#..
....##..........""", lightning="""
.....#.#.#.#....
....#W#W#W#W###.
...#WLWLWLWLG#W#
...#LG#G#G#GD##W
...#LGDGDGDGD#W#
...#GD#########.
...#GD#.........
....##..........""", mines="""
.....########...
....#WWLLLLGG#..
...#WL######GD#.
...#WL#WLLG#GD#.
...#LG#LGGD#GD#.
...#GGD####DDD#.
....#GD####GD#..
.....##....##...""", flame="""
..............#.
....#######..#W#
...#WLLLLGD##WL#
...#LLGGGGDLLGG#
...#WLLLGGD#####
...#LG#####..#G#
...#GGDD#.....#.
....####........""", laser="""
........#######.
....####WWWLLG#.
...#WWLL##D##D##
...#WL#WWWWWWWWW
...#LGGG##D##D##
...#GD##GGGDDD#.
...#GD#.######..
....##..........""", boomerang="""
....######......
...#WWLLLG##....
....#WLDDLLG#...
.....##.#LGD#...
.....##.#LGD#...
....#WLDDGGD#...
...#WLLGGD##....
....######......""", rocket="""
.##.....###.....
#WL#####WLG###..
#WLLLLLLLLLLLG##
#LG##########LG#
#LGGGGGGGGGGGDD#
#GD####GD#####..
.##...#GD#......
.......##.......""")
# ---------------- VURUŞ EFEKTLERİ ---------------- (çizgisiz, yalnız ışık; kare sayısı ve tuval aynı)
HIT = {'Tabanca': ('HitSingle', 'y', ["......W.....\n......W.....\n..L..LWL..L.\n...LLWWWLL..\n...LWWWWWL..\n..LWWWWWWWL.\nWWWWWWWWWWWW\n..LWWWWWWWL.\n...LWWWWWL..\n...LLWWWLL..\n..L..LWL..L.\n......W.....",
 "......L.....\n............\n..W..WWW..W.\n....W...W...\n...G.....G..\n..W...L...W.\nL.W..LWL..W.L\n..W...L...W.\n...G.....G..\n....W...W...\n..W..WWW..W.\n......L.....",
 "............\n.G.......G..\n......D.....\n............\n...........\nD....D.....D\n............\n......G.....\n............\n..D.......D.\n............\n.....G......"]),
'Pompalı': ('HitShotgun', 'a', [".W...LL...W.\n..L.LLLL.L..\n...LLWWLL...\n..LLWWWWLL..\n.LLWWWWWWLL.\nLLWWWWWWWWLL\nLLWWWWWWWWLL\n.LLWWWWWWLL.\n..LLWWWWLL..\n...LLWWLL...\n..L.LLLL.L..\n.W...LL...W.",
 "W....W.....W\n..LWLLLWL...\n.LWG...GWL..\n.WG.....GWL.\nLL...G...LL.\nWL..G.G...LW\n.L...G...GL.\nLWG......LW.\n.LWG...GWL..\n..LWLLWLL...\n....L.......\nW.....W....W",
 "G..........G\n....D.......\n..D.....D...\n...........G\n.D..........\n.....D......\n..........D.\nG...........\n...D....D...\n............\n......G.....\nG..........G"]),
'Alev': ('HitFlame', 'a', ["......L.....\n..L..LWL....\n..LL.LWWL.L.\n...LLWWWL.L.\n.L.LWWWWLLL.\n.LLLWWWWWL..\n..LWWWWWWWL.\n..LWWWWWWWL.\n.LLWWWWWWLL.\n..LLWWWWLL..\n...LLLLLL...\n............",
 "...L......L.\n.......L....\n..W...LL.G..\n.LL..LWL....\n.LG...L...L.\n......G..LL.\n.G.......WL.\nLL...G...LG.\n.LWL...LWL..\n..LLLGLLL...\n...G.LL.G...\n............",
 "....D.......\n........G...\n..D.........\n......D...D.\n............\n.G..........\n....DD......\n...DGGD...D.\n....DD.DD...\n.D....DGGD..\n.......DD...\n............"]),
'Buz': ('HitIce', 'n', [".......WL.......\n.......WL.......\n..L...LWLL...L..\n...WL.LWLL.LG...\n...LWLLWLLLGG...\n....LWWWWLLG....\n..LLLWWWWLLGGG..\nWWWWWWWWWWLLLLGG\nLLLLWWWWLLLGGGGG\n..LLLWWLLLGGGD..\n....LLLLLGGD....\n...LLLLWLGGDD...\n...LG.LWLG.DD...\n..L...LWLG...D..\n.......LG.......\n.......LG.......",
 ".......W........\n......WLG.......\n.......G.....W..\n..W.........WLG.\n.WLG.........G..\n..G...L..L......\n................\nW....L.WW.L....W\nLG.....WW.....LG\n.....L....L.....\n..W.........W...\n.WLG..L..L.WLG..\n..G.........G...\n......W.........\n.....WLG........\n......G.........",
 "......LG........\n..............L.\nLG...........LG.\n................\n................\n......G.........\n.........D......\nL...............\nG..............L\n......D........G\n................\n.LG.......G.....\n............LG..\n................\n.....LG.........\n................",
 "................\n.....D..........\n..............D.\n.D..............\n................\n................\n................\n................\nD..............D\n................\n................\n................\n..D..........D..\n................\n......D.........\n................"]),
'Yıldırım': ('HitLightning', 'y', ["\n..........LWW...\n.........LWWL...\n........LWWL....\n.......LWWL.....\n......LWWL......\n.....LWWL.......\n....LWWWWWWWL...\n...LWWWWWWWL....\n....LLLLWWL.....\n.......LWWL.....\n......LWWL......\n.....LWWL.......\n.....LWL........\n....LWL.........\n....LW..........\n....L...........", "\n..........LW....\n.........LW.....\n........LW......\n................\n......LW........\n.....LW.........\n....LWWW..WWL...\n..........LWL...\n........LW......\n.......LW.......\n................\n.....LW.........\n.....L..........\n................\n....G...........\n................", "\n..........D.....\n................\n........G.......\n................\n.....D..........\n................\n....G.....G.....\n................\n........D.......\n................\n......G.........\n................\n.....D..........\n................\n................\n................"])}
TR = dict(single='Tabanca', triple='Üçlü', sniper='Keskin', auto='Otomatik', bomb='Bomba', shotgun='Pompalı', ice='Buz', lightning='Yıldırım', mines='Mayın', flame='Alev', laser='Lazer', boomerang='Bumerang', rocket='Roket')
if __name__ == '__main__':
    f = lambda g: [''.join(x) for x in g]
    bo = [loadn(n, 48, 48) for n in ('BossKoc', 'BossGozcu', 'BossKovan', 'BossSpor')]; wp = loadn('Weapons', 16, 8)
    J = [('Koç', 'a', list(zip(['Duruş 1', 'Duruş 2', 'Hücum', 'Sersem'], bo[0].values(), koc_f))), ('Gözcü', 'n', list(zip(['Duruş 1', 'Duruş 2', 'Nişan'], bo[1].values(), goz_f))),
         ('Kovan', 'y', list(zip(['Duruş 1', 'Duruş 2', 'Drone çıkışı'], bo[2].values(), kov_f))), ('Spor', 'g', list(zip(['Duruş 1', 'Duruş 2', 'Püskürtme'], bo[3].values(), spo_f)))]
    W = [(TR[n], wp[i], P(new(16, 8), S(a, 16), 0, 0)) for i, (n, a) in enumerate(WPN.items())]
    J += [('Silahlar 1', 'w', W[:7]), ('Silahlar 2', 'w', W[7:])]
    H = []
    for t, (n, c, fr) in HIT.items():
        o = loadn(n, *((16, 16) if n in ('HitIce', 'HitLightning') else (12, 12))); z = len(o[0])
        for r_ in fr: assert len(art(r_)) == z, (t, len(art(r_)))
        J.append(('Vuruş: ' + t, c, [(f'Kare {i+1}', o[i], P(new(z, z), a, 0, 0)) for i, a in enumerate(fr)]))
    json.dump([{'t': t, 'c': k, 'f': [[n, f(a), f(b)] for n, a, b in fr]} for t, k, fr in J], open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
