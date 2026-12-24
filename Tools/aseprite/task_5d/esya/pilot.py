# Maskot (çakma pilot) kareleri. python Tools/aseprite/task_5d/esya/pilot.py → docs/mockups/5d/maskot/pilot_kareler.png
# Tuval 40x42, ayak 41. satırda. Yan çizim sağa bakar, sola Unity'de aynalanır.
from maskot import *
import maskot
G0 = OY + len(H1) - 1 # ayağın altı (kontur satırı)
RED, CYAN = X('A8485A'), X('4C8E98')
P = dict(P1, R=X('9A4A4A'))
def cells(*parts): # (satırlar, x, y): '.' boş, konturu kendi içinde
    g = {}
    for rs, x, y in parts:
        for j, r in enumerate(rs):
            for i, ch in enumerate(r):
                if ch != '.': g[OX + x + i, OY + y + j] = ch
    return g
def rim(rs, x, y): # konturu kendiliğinden
    f = cells((rs, x, y)); g = {}
    for (i, j) in f:
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)): g.setdefault((i + u, j + v), '#')
    g.update(f); return g
def over(*gs):
    r = {}
    for g in gs: r.update(g)
    return r
GL = ['.ww.', 'wMww', 'wwwW', '.WW.'] # eldiven
# ---- ön
def front(d=0, blink=False, mouth=0, legs=None, swing=0):
    g, _ = hero1(0)
    if blink: put(g, 0, 9, ['........s....s', '.......kk....kk'])
    if mouth: put(g, 9, 13, ['kkkk'] + (['kRRk'] if mouth > 1 else []))
    if swing: # bir el yukarı, öbürü aşağı
        for x0, s in ((0, -swing), (17, swing)):
            q = {k: v for k, v in g.items() if x0 <= k[0] - OX <= x0 + 4 and 20 <= k[1] - OY <= 24 and (v in 'wMW#')}
            for k in q: g[k] = 'C' if 1 < k[0] - OX < 20 else 'C'
            for (x, y), v in q.items(): g[x, y + s] = v
    g = shift(g, d, lambda x, y: y < 26)
    if legs: # kalkan ayak: iki piksel yukarıda ve kısa
        a = 0 if legs < 0 else 11
        q = {k: v for k, v in g.items() if (k[0] - OX) // 11 == a // 11 and k[1] - OY >= 26 and v in 'oOpP#'}
        for k in q: g.pop(k)
        for (x, y), v in q.items():
            if y - 2 >= OY + 25: g[x, y - 2] = v
    return g
# ---- arka
HB = ['.......####', '.....##HHHH', '....#HHHhhh', '...#HHhhhhh', '...#Hhhhhhd', '...#GGGGGGG', '...#SSSSSSS'.replace('S', 'd'), '...#hhhhhhd', '...#hhhhhhd', '...#hhhhhhd', '...#hhhhhhh', '...#dhhhhhh', '...#ddhhhhh', '....#dddddd', '....##ddddd']
def back(d=0, legs=0, sway=0):
    hd = cells(*[([r + r[::-1]], 0, j) for j, r in enumerate(HB)])
    cape = {}
    for j in range(11):
        w = [7, 8, 8, 9, 9, 9, 10, 10, 10, 10, 9][j]; s = sway * (j // 4) // 2
        for i in range(-w, w):
            f = (i + 20) % 6; cape[OX + 11 + i + s, OY + 15 + j] = 'C' if f == 0 or i < -w + 1 or j == 10 else 'c' if f != 3 or j < 2 else 'M' if 0 else 'c'
    e = {}
    for (i, j) in cape:
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)): e.setdefault((i + u, j + v), '#')
    cape = {**e, **cape}
    L = cells((['#ooO#', '#ooO#', '#oOO#', '#####'], 4, 26 - (1 if legs < 0 else 0)), (['#ooO#', '#ooO#', '#oOO#', '#####'], 13, 26 - (1 if legs > 0 else 0)))
    hands = over(rim(GL, -1, 20 - legs), rim(GL, 19, 20 + legs))
    top = shift(over(hands, cape, hd), d); return over(L, top)
# ---- yan (sağa)
HS = ['.....######....', '...##HHHHhh##..', '..#HHHhhhhhhh#.', '.#HHhhhhhhGGG#.', '.#HhhhhhhGMgg##', '.#HhhddhhGgggG#', '.#hhhdddhhGGG#.', '.#hhhhhdsssss#.', '.#hhhhhdsskks#.', '.#hhhhhdsssks##', '.#dhhhhdsssknn#', '.#dhhhhdSsssnn#', '..#dhhhdSSSmm#.', '..#ddddd#Smkk#.', '...####.#Smm#..']
TS = ['..#tTTTTT#...', '.#tTTTTTTT#..', '.#ttTTTTTTT#.', '.#tttTTTTTtt#', '.#utttttttTt#', '.#uuttttttTt#', '.#bbbbbbbbbB#', '..#uuuuuuu#..', '..#uuuuuu#...']
LG = dict(fore=(['.#pppp#....', '..#pppp#...', '....#oooo#.', '....#ooOOO#', '....#######'], 3), flat=(['.#pppp#..', '.#pppp#..', '.#oooo#..', '.#ooOOO#.', '.#######.'], 2),
          pas=(['.#pppp#..', '.#ppppp#.', '...#ooo#.', '...#ooOO#', '....####.'], 1), back=(['...#pppp#.', '.#pppp#...', '#oooo#....', '#ooO#.....', '.####.....'], -2), lift=(['..#pppp#.', '.#pppp#..', '#oooo#...', '.#oO#....', '..##.....'], -1))

def leg(k, near, y=25):
    rs, x = LG[k]; return cells(([r if near else r.replace('p', 'P').replace('o', 'O') for r in rs], x + 5, y))
def capeS(w): # sırttan arkaya savrulan pelerin; w: satır başına uzunluk
    return over(rim([('C' * 2 + 'c' * (n - 2)).rjust(9, '.') if n > 2 else ('c' * n).rjust(9, '.') for n in w], -3, 15))
GS = ['.www.', 'wMwww', 'wwwwW', 'wwwWW', '.WWW.'] # yandan yumruk, öndekiyle aynı boy
ARMS = dict(m=(['uuu', 'uuu', 'uu.'], 8, 17, 7, 20), f=(['uuu..', '.uuuu', '...uu'], 8, 17, 12, 18), f1=(['uuu.', 'uuuu', '..uu'], 8, 17, 10, 19), b=(['..uuu', 'uuuu.', 'uu...'], 5, 17, 1, 19), b1=(['.uuu', 'uuuu', 'uu..'], 6, 17, 4, 20))
def arm(k, near=True):
    s, x, y, gx, gy = ARMS[k]; return over(rim(s, x, y) if near else {}, rim(GS, gx, gy))
CW = [[2, 3, 4, 5, 6, 7, 8, 8, 8, 6], [2, 3, 5, 6, 7, 8, 8, 7, 6, 4], [2, 3, 4, 5, 5, 6, 6, 6, 5, 4]]
def side(near, far, a, d, c, mouth=0, blink=False):
    opp = dict(m='m', f='b', b='f', f1='b1', b1='f1')[a]
    hd = cells((HS, 3, 0)); 
    if mouth: hd.update(cells((['kkk', 'RRk'][:mouth], 12, 13)))
    if blink: hd.update(cells((['ss'], 13, 9), (['kk'], 13, 10)))
    top = over(arm(opp, False), capeS(c), cells((TS, 3, 15)), hd, arm(a)); fr = shift(top, d)
    return over(leg(far, False), leg(near, True), {k: v for k, v in fr.items()})
WS = [side('fore', 'back', 'b', 1, CW[0]), side('flat', 'lift', 'b1', 1, CW[1]), side('flat', 'pas', 'm', 0, CW[1]), side('back', 'fore', 'f', 1, CW[0]), side('lift', 'flat', 'f1', 1, CW[1]), side('pas', 'flat', 'm', 0, CW[1])]
REST = [2, 3, 3, 4, 4, 5, 5, 5, 5, 5]
SI = [side('flat', 'flat', 'm', 0, REST), side('flat', 'flat', 'm', 1, REST)]
# ---- gösterme: öne dönük, sağ kolu uzatır (sola aynalanır)
def point(ext=1, mouth=0):
    g = front(mouth=mouth)
    for y in range(16, 26):
        for x in range(17, 23): g.pop((OX + x, OY + y), None)
    for y in range(18, 26): g[OX + 17, OY + y] = '#'
    for y in range(20, 26): g[OX + 18, OY + y] = 'c' if y < 24 else 'C'; g[OX + 19, OY + y] = '#'
    a = ['tttt', 'uuuu'] if ext else ['tt', 'uu']; x = 22 if ext else 20
    g.update(rim(a, 18, 17)); g.update(rim(['.ww...', 'wMwwww' if ext else 'wMww..', 'wwwW..', '.WW...'], x, 16)); g[OX + 17, OY + 18] = 't'; g[OX + 18, OY + 17] = 't'; g[OX + 18, OY + 18] = 'u'
    return g
# ---- zıplama: çömel, havada, havada takılır (satırlar kayar), iner
def crouch(): return shift({k: v for k, v in front(1).items()}, 1, lambda x, y: y < 27)
def air(dy, cut=0):
    g = shift(hero1(1)[0], dy)
    if cut: g = {(x + (cut * (2 if (y // 4) % 3 == 0 else -1 if (y // 4) % 3 == 1 else 0)), y): v for (x, y), v in g.items()}
    return g
IDLE = [front(), front(1), front(), front(1), front(blink=True), front()]
TALK = [front(), front(mouth=1), front(mouth=2), front(mouth=1)]
WF = [front(1, legs=-1, swing=1), front(), front(1, legs=1, swing=-1), front()]
WB = [back(1, -1, 1), back(0), back(1, 1, -1), back(0)]
PT = [point(0), point(1), point(1, 1), point(1, 2)]
JP = [crouch(), air(-3), air(-7), air(-7, 1), air(-7, -1), crouch()]
SETS = [('Bekleme', IDLE), ('Konusma', TALK), ('YanBekleme', SI), ('YanYuruyus', WS), ('OnYuruyus', WF), ('ArkaYuruyus', WB), ('Gosterme', PT), ('Ziplama', JP)]
def fringe(g): # baskı kayması: solda kırmızı, sağda camgöbeği tek piksel iz (soluk)
    r = {}
    for (i, j) in g:
        if (i - 1, j) not in g: r[i - 1, j] = '1'
        if (i + 1, j) not in g: r[i + 1, j] = '2'
    return {**r, **g}
PF = dict(P, **{'1': RED, '2': CYAN})
def draw(px, g, x, base):
    for (i, j), ch in fringe(g).items():
        a, b = base - G0 - 1 + j, x + i
        if 0 <= a < len(px) and 0 <= b < len(px[0]): px[a][b] = PF[ch] if ch not in '12' else tuple((3 * p + 4 * q) // 7 for p, q in zip(px[a][b], PF[ch]))
if __name__ == '__main__':
    rows = [IDLE[:2] + IDLE[4:5] + TALK[1:3] + SI[:1], WS, WF[:3] + WB[:3], PT[:2] + JP[:4]]
    px = [[X('8A5048')] * (6 * 44) for _ in range(4 * 46)]
    for r, fs in enumerate(rows):
        for i, g in enumerate(fs): shade(px, i * 44 + 20, r * 46 + 43, 10); draw(px, g, i * 44, r * 46 + 43)
    save(px, OUT + 'pilot_kareler.png', 5)
    if 'oyun' in sys.argv: # → HomePilot (40x42), HomePilotYuz (30x28), HomePilotEl (6x6). Sıra: HomeGuide.cs
        from parcala import ase
        half = {'1': (*RED, 145), '2': (*CYAN, 145)}
        def rgb(g): return {(i, j): half.get(ch) or P[ch] for (i, j), ch in fringe(g).items() if 0 <= i < 40 and 0 <= j < 42}
        lie = {(5 + j - OY, 19 + i - OX): ch for (i, j), ch in back(0).items()}
        ase('HomePilot', 40, 42, [('Body', [rgb(g) for _, fs in SETS for g in fs] + [rgb(lie)])], .1)
        def face(m):
            r = {(x, y): X('2C3352') for x in range(30) for y in range(28)}
            for (i, j), ch in front(mouth=m).items():
                for u in range(4):
                    a, b = (j - OY) * 2 - 5 + u // 2, (i - OX) * 2 - 7 + u % 2
                    if 0 <= a < 28 and 0 <= b < 30: r[b, a] = P[ch]
            return r
        ase('HomePilotYuz', 30, 28, [('Face', [face(m) for m in (0, 1, 2)])], .1)
        ase('HomePilotEl', 6, 6, [('Hand', [{(i - OX + 1, j - OY + 1): P[ch] for (i, j), ch in rim(GL, 0, 0).items()}])], .1)
        print(len([1 for _, fs in SETS for g in fs]) + 1, G0)
        import random
        R = random.Random(3)
        ase('HomePilotKar', 31, 24, [('Snow', [{(x, y): (v, v, min(255, v + 14)) for x in range(31) for y in range(24) for v in (R.choice((60, 110, 170, 225)),)} for _ in range(4)])], .1)
