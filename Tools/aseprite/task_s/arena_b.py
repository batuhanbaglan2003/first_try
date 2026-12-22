# Çekirdek ve arena parçalarının taslakları. python arena_b.py <dump klasörü> <çekirdek.json> ; sahneler sahne.json'a yazılır
from rest_b import *
# ---------------- ÇEKİRDEK ---------------- zırhlı işlemci: kalın pimler, köşe cıvataları, gövdeye gömülü ekran yüzü, altında dört tüp yuvası
def box(q, x0, y0, x1, y1, f):
    for y in range(y0, y1):
        for x in range(x0, x1): q[y][x] = f(x, y) if callable(f) else f
FACES = dict(
 idle="\nWW..........WW\nWWWW......WWWW\nWWWWW....WWWWW\n.WWWW....WWWW.\n..............\n..WWWWWWWWWW..\n..W..W..W..W..",
 blink="\n..............\n..............\n.WWWW....WWWW.\n..............\n..............\n...WWWWWWWW...\n..............",
 a1="\nWWW........WWW\n.WWWW....WWWW.\n..WWWW..WWWW..\n....W....W....\n.WWWWWWWWWWWW.\n.W.W.W.W.W.W..\n.WWWWWWWWWWWW.",
 a2="\nWWW........WWW\n.WWWW....WWWW.\n..WWWW..WWWW..\n..............\n.WWWWWWWWWWWW.\n.W..W..W..W.W.\n.WWWWWWWWWWWW.",
 p1="\nW..W......W..W\n.WW........WW.\n.WW........WW.\nW..W......W..W\n..............\n.WW.WW.WW.WW..\n...W..W..W..W.",
 p2="\nLLLL.LLLLLL.LL\n..............\nWWWWWWW.WWWWWW\n..............\nDDDD.DDDD.DDDD\n..............\nLL.LLLLLLLL.LL")
def cek(face='idle', lit=None, tube=0, crack=0):
    q = new(48, 48)
    for i in range(4): # pimler: uçları koyu, kökleri açık
        a = 11 + i * 7; on = lit is not None and i % 2 == lit
        w = 'WWW' if on else 'LGD'
        for t, (x0, y0) in enumerate(((a, 2), (a, 40))):
            box(q, x0, y0, x0 + 5, y0 + 6, lambda x, y: '#' if x - x0 in (0, 4) or (y - y0) in ((0,) if not t else (5,)) else w[x - x0 - 1])
        for t, (x0, y0) in enumerate(((2, a), (40, a))):
            box(q, x0, y0, x0 + 6, y0 + 5, lambda x, y: '#' if y - y0 in (0, 4) or (x - x0) in ((0,) if not t else (5,)) else w[y - y0 - 1])
    cut_ = lambda x, y, x0, y0, x1, y1, c: min(x - x0, x1 - 1 - x) + min(y - y0, y1 - 1 - y) < c
    def plate(x, y): # gövde
        if cut_(x, y, 7, 7, 41, 41, 4): return q[y][x]
        if x in (7, 40) or y in (7, 40) or cut_(x, y, 7, 7, 41, 41, 5): return '#'
        if x < 10 or y < 10: return 'W'
        if x > 37 or y > 37: return 'D' if x > 38 or y > 38 else 'G'
        return 'W' if x + y < 44 else 'L'
    box(q, 7, 7, 41, 41, plate)
    for x, y in ((11, 11), (34, 11), (11, 34), (34, 34)): P(q, "\n###\n#W#\n###", x, y) # cıvatalar
    for x in (17, 21, 26, 30): P(q, "G\nG\n#", x, 11) # ekrana giren yollar
    for y in (17, 22, 27): P(q, "GG#", 11, y); P(q, "#GG", 34, y)
    box(q, 14, 14, 34, 30, lambda x, y: '.' and ('#' if cut_(x, y, 14, 14, 34, 30, 1) or x in (14, 33) or y in (14, 29) else 'D' if x == 15 or y == 15 else 'G' if x == 32 or y == 28 else '#'))
    P(q, FACES[face], 17, 18)
    for i in range(4): # dört tüp yuvası
        x = 14 + i * 5; P(q, "\n#####\n#WLG#\n#LGD#\n#####" if (tube >> i) & 1 else "\n#####\n#GD##\n#D###\n#####", x, 32)
    if crack: P(q, "\n#...\n##..\n.##.\n..#.\n.##.\n##..", 28, 7); P(q, "\n..#\n.##\n.#.\n##.\n#..", 9, 29)
    return q
cek_f = [cek(tube=15), cek('blink', tube=15), cek('a1', 0, 5), cek('a2', 1, 10), glitch(cek('p1', None, 0), 1, 0, 4), glitch(cek('p2', 0, 9, 1), 2, 0, 9), glitch(cek('p1', 1, 15, 1), 1, 0, 12)]
# ---------------- ARENA ---------------- her karo 16 piksel; tonlar aşağıda
RAW = dict(zip('#WLGDSV', ('14161F', 'F2F2F2', 'C9CCD9', '8A8FA8', '4A4F6E', '1C2033', '0B0B12')))
WR = dict(zip('WLGMDSK#', ('FFFFFF', 'A0A0A0', '737373', '525252', '3C3C3C', '2A2A2A', '1C1C1C', '121212')))
hexs = lambda g, m: [[tuple(int(m[c][i:i+2], 16) for i in (0, 2, 4)) if c != '.' else None for c in r] for r in g]
def tile(n, w=16, h=16): # projedeki eski çizim, gerçek renkleriyle
    t = open(f'{DIR}/{n}.txt').read(); m = {a: b for a, b in re.findall(r'@(.)=(\w{6})', t)}
    return [hexs([r for r in b.strip('\n').split('\n')[1:]], m) for b in re.split(r'--- ', re.sub(r'@.=.*\n', '', t))[1:]]
VENT = ["DDDDDDDD", "D######D", "DKKKKKKD", "DDDDDDDD", "DDDDDDDD", "###DD###", "KKKDDKKK", "DDDDDDDD"]
VENT = [r.replace('D', 'S') for r in VENT]
def wblock():
    q = new(24, 24)
    for y in range(24):
        for x in range(24):
            u, v = min(x, 23 - x), min(y, 23 - y); d = min(u, v); tl = min(x, y) <= min(23 - x, 23 - y)
            if u + v < 2: continue
            c = 'W' if d == 0 or u + v == 2 else ('L' if tl else 'G') if d == 1 else 'K' if d < 4 else ('#' if tl else 'M') if d == 4 else 'S'
            if 2 <= d and u < 8 and v < 8 and u + v < 11 : c = 'M' if u + v < 10 else '#'
            if 8 <= x < 16 and 8 <= y < 16: c = VENT[y - 8][x - 8]
            q[y][x] = c
    for x in (4, 18):
        for y in (4, 18): P(q, "WL\nL#", x, y)
    return q
FC = ["LLLLLLLL", "MMMMMMMM", "D######D", "D#GMMK#D", "D#MKKK#D", "D######D", "SSSSSSSS", "LLLLLLLL"]
def wface():
    q = [list(r * 3) for r in FC]
    for y in range(1, 7):
        for x in (0, 23): q[y][x] = 'W' if y < 7 else 'L'
        for x in (1, 2, 3, 20, 21, 22): q[y][x] = 'M' if y < 3 else 'D'
    q[3][2] = q[3][21] = 'W'; q[7][0] = q[7][23] = '.'
    return q
def wframe():
    q = new(48, 48); x0, y0, x1, y1 = 15, 6, 32, 32
    for y in range(48):
        for x in range(48):
            ox, oy = max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1); r = max(ox, oy); s = ox + oy
            if x0 < x < x1 and y0 < y < y1: q[y][x] = FC[y - 7][x % 8] if y < 15 else 'L' if y == 15 else '.'; continue
            if r == 0: c = 'W'
            elif r == 1: c = 'L'
            elif r < 4: c = 'K'
            elif r == 4: c = 'M'
            elif r == 5: c = 'S'
            else: c = 'K' if (y % 16 == 1 and ox == 0 or x % 16 == 1 and oy == 0 and False or y % 16 == 9 and oy == 0) else '#'
            if ox and oy and s < 7 and r > 0: c = 'M' if r < 4 else c
            if ox == 2 and oy == 2: c = 'W'
            if ox and oy and s > 8 and r in (4, 5): c = '#'
            q[y][x] = c
    return q
def nslice(g, w, h, b, tiled): # 9 dilim: b=(sol,alt,sağ,üst); eskisi esnetir, yenisi döşer
    H, W = len(g), len(g[0]); l, bo, r, t = b
    def ix(i, n, a, z, N):
        if i < a: return i
        if i >= n - z: return N - (n - i)
        m = N - a - z; return a + ((i - a) % m if tiled else (i - a) * m // max(1, n - a - z))
    return [[g[ix(y, h, t, bo, H)][ix(x, w, l, r, W)] for x in range(w)] for y in range(h)]
FA, FB_ = [], []
def floor(b):
    M = {'.': '131522' if not b else '161928', 'h': '181B2A' if b else '161827', 'd': '11131E' if b else '0F111B', 'c': '262B42', 't': '1B1E2F'}
    g = [['.'] * 16 for _ in range(16)]
    for i in range(16): g[0][i] = g[i][0] = 'h'; g[15][i] = g[i][15] = 'd'
    for x, y in ((0, 0), (1, 0), (0, 1), (15, 0), (0, 15)): g[y][x] = 'c'
    if b:
        for x in range(5, 11): g[6][x] = g[9][x] = 't'
        for x in range(5, 11): g[7][x] = g[10][x] = 'd'
    else:
        for x, y in ((3, 3), (12, 3), (3, 12), (12, 12)): g[y][x] = 't'
    return [[tuple(int(M[c][i:i+2], 16) for i in (0, 2, 4)) for c in r] for r in g]
def ring16(f): return [[f(x, y) for x in range(16)] for y in range(16)]
SLD = ["#" * 16, "#" + "W" * 13 + "G#", "#W" + "L" * 11 + "GD#"] + ["#WL" + m + "GD#" for m in ("DDDDAADDDD", "DDDAAAADDD", "DDDDDDDDDD", "DADDDDDDAD", "AADDCCDDAA", "AADDCCDDAA", "DADDDDDDAD", "DDDDDDDDDD", "DDDAAAADDD", "DDDDAADDDD")] + ["#W" + "G" * 12 + "D#", "#G" + "D" * 13 + "#", "#" * 16]
def slider(a, c): return [list(r.replace('A', a).replace('C', c)) for r in SLD]
def lane(f):
    def px(x, y):
        if y in (0, 15): return '#'
        if y in (1, 14): return 'W' if (x - 4 * f) % 16 < 6 else 'G'
        if y in (2, 13): return '#'
        t = int(abs(y - 7.5)); k = (4 * f + 13 - t - x) % 16
        return 'WWLG'[k] if k < 4 else 'SSSSGD'[k - 4] if 8 <= k < 10 else 'S'
    return ring16(px)
def gate(st, f=0): # düğümler hep yerinde; uyarıda ışınlar kesik, kapalıyken ağ örülür
    def px(x, y):
        a, b = min(abs(x % 8 - 3), abs(x % 8 - 4)), min(abs(y % 8 - 3), abs(y % 8 - 4))
        if a <= 1 and b <= 1: # düğüm
            if st == 'open': return 'G' if a + b == 0 else 'D' if a + b == 1 else '.'
            if a + b == 2: return 'L' if st == 'closed' else 'D'
            return 'W' if st == 'closed' or f == 0 else 'G'
        if st == 'open': return '.'
        if st == 'warn': return ('L' if f == 0 else '.') if (a == 0 and b == 3 or b == 0 and a == 3) else '.'
        if a == 0 or b == 0: return 'W' if (x + y + 4 * f) % 8 < 5 else 'L'
        if a == 1 or b == 1: return 'D'
        return '#' if (a, b) != (3, 3) else 'D'
    return ring16(px)
def barrier(f): return ring16(lambda x, y: 'WWLLGGDDDDDSSDDG'[(x + y - 4 * f) % 16])
ZAP = ["...WW.", "..WW..", ".WWWW.", "..WW..", ".WW...", "WW...."]
def shock(st, f=0):
    ic, rg, bo = {'off': ('D', 'D', 'G'), 'warn': (('W', 'L', 'W'), ('G', 'G', 'L'))[f] if st == 'warn' else 0, 'on': ('W', 'L', 'W')}[st]
    def px(x, y):
        u, v = min(x, 15 - x), min(y, 15 - y); d = min(u, v)
        if d == 0: return '#'
        if d == 1: return 'D' if x == 1 or y == 1 else 'S'
        if u < 4 and v < 4: return bo if u + v < 6 else '#'
        if d == 3: return rg
        return 'S' if d > 3 else '#'
    q = ring16(px); P(q, [r.replace('W', ic) for r in ZAP], 5, 5)
    if st == 'on': # tek kalın şimşek, karede yön değiştirir
        for pts in ([(2, 2), (8, 4), (5, 9), (12, 13)], [(12, 2), (9, 7), (6, 6), (2, 13)], [(2, 8), (6, 4), (8, 11), (13, 6)])[f:f + 1]:
            box(q, 4, 4, 12, 12, 'S')
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                for i in range(25):
                    x, y = round(xa + (xb - xa) * i / 24), round(ya + (yb - ya) * i / 24); q[y][x] = 'W'; q[y][x + 1] = 'W' if q[y][x + 1] == 'W' else 'L'
    return q
def pit(k):
    def px(x, y):
        r, c = {'edge': (y, x), 'out': (min(x, y), max(x, y)), 'in': (max(x, y), min(x, y))}[k]
        if r < 5: return '#' if r == 3 and c % 8 in (3, 4) and k != 'in' else '#WLGD'[r]
        if r == 5: return '#'
        if r < 9 and c % 4 < 2 or r < 12 and c % 4 == 0: return 'S' if r < 9 else '#'
        return 'V'
    return ring16(px)
# ---- sahneler
def neon(c): return dict(r=(255, 56, 66), n=(56, 122, 255), y=(255, 205, 56), g=(56, 255, 116))[c]
def core(c): return tuple(min(255, (v + (255 - v) * .35) * 1.35) for v in neon(c))
def scene(w, h, new_):
    A, B = (floor(0), floor(1)) if new_ else (tile('FloorA')[0], tile('FloorB')[0])
    return [[(A if (x // 16 // 2 + y // 16 // 2) % 2 else B)[y % 16][x % 16] for x in range(w * 16)] for y in range(h * 16)]
def put(s, g, X, Y, t, a=1.0):
    for y, r in enumerate(g):
        for x, c in enumerate(r):
            if c is None or not (0 <= Y + y < len(s) and 0 <= X + x < len(s[0])): continue
            o = s[Y + y][X + x]; s[Y + y][X + x] = tuple(o[i] * (1 - a) + min(255, c[i] * t[i] / 255) * a for i in range(3))
def rot(g, n):
    for _ in range(n % 4): g = [list(r) for r in zip(*g)][::-1]
    return g
R = lambda g: hexs(g, RAW)
def walls(new_, c):
    s = scene(16, 9, new_); t = core(c)
    fr = hexs(wframe(), WR) if new_ else tile('WallFrame')[0]
    put(s, nslice(fr, 256, 144, (16,) * 4, new_), 0, 0, t)
    bl, fc, h = (hexs(wblock(), WR), hexs(wface(), WR), 8) if new_ else (tile('WallBlock')[0], tile('WallFace')[0], 6)
    for x, y, w, hh in ((3, 3, 4, 3), (9, 2, 2, 5), (12, 5, 2, 2)):
        put(s, nslice(bl, w * 16, hh * 16 - h, (8,) * 4, new_), x * 16, y * 16, t); put(s, nslice(fc, w * 16, h, (4, 0, 4, 0), new_), x * 16, (y + hh) * 16 - h, t)
    return s
def fill(s, g, x, y, w, h, t, a):
    for j in range(h):
        for i in range(w): put(s, g, (x + i) * 16, (y + j) * 16, t, a)
def pieces(new_, c, kind, k):
    t = neon(c); s = scene(6, 4, new_)
    T = lambda n, i, g: R(g) if new_ else tile(n)[i]
    if kind == 'gate': g = T('NeonGate', (0, 1, 3, 4)[k], gate(('open', 'warn', 'closed', 'closed')[k], k == 3)); fill(s, g, 1, 1, 4, 2, t, (.1, .65, .8, .8)[k])
    if kind == 'bar': fill(s, T('ColorBarrier', k, barrier(k)), 2, 0, 2, 4, t, .4)
    if kind == 'lane': fill(s, T('SpeedLane', k, lane(k)), 0, 1, 6, 2, t, .55)
    if kind == 'sl': fill(s, T('SlidingBlock', k, slider(*(('G', 'L'), ('W', 'W'), ('L', 'W'))[k])), 1, 1, 3, 2, (255,) * 3 if k == 2 else t, 1)
    if kind == 'sh': fill(s, T('ElectricFloor', k, shock(('off', 'warn', 'warn', 'on', 'on', 'on')[k], k - (1 if k < 3 else 3) if k else 0)), 0, 1, 6, 1, t, 1)
    return s
def pits(new_, c):
    s = scene(9, 6, new_); t = core(c); g = [R(pit(k)) for k in ('edge', 'out', 'in')] if new_ else tile('PitEdge')
    cells = {(x, y) for x in range(1, 8) for y in range(1, 5)} - {(6, 1), (7, 1)}
    for x, y in cells:
        up, dn, l, r = [(x, y - 1) in cells, (x, y + 1) in cells, (x - 1, y) in cells, (x + 1, y) in cells]
        k = (1, 0) if not up and not l else (1, 1) if not l and not dn else (1, 2) if not dn and not r else (1, 3) if not r and not up else (0, 0) if not up else (0, 1) if not l else (0, 2) if not dn else (0, 3) if not r else (2, 3) if (x + 1, y - 1) not in cells else None
        if k: put(s, rot(g[k[0]], k[1]), x * 16, y * 16, t)
        else: put(s, [[(11, 11, 18)] * 16] * 16, x * 16, y * 16, (255,) * 3)
    return s
if __name__ == '__main__':
    o = loadn('BossCekirdek', 48, 48); f = lambda g: [''.join(x) for x in g]
    nm = ['Duruş', 'Göz kırpma', 'Saldırı 1', 'Saldırı 2', 'Aşama 1', 'Aşama 2', 'Aşama 3']
    json.dump([{'t': 'Çekirdek', 'c': c, 'f': [[n, f(a), f(b)] for n, a, b in zip(nm, o.values(), cek_f)][i:j]} for c, i, j in (('a', 0, 4), ('n', 4, 7))], open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    h = lambda s: [['%02x%02x%02x' % tuple(int(v) for v in c) for c in r] for r in s]
    J = [dict(t='Duvarlar ve zemin', k=3, f=[['', h(walls(0, 'n')), h(walls(1, 'n'))]]),
         dict(t='Çukur', k=5, f=[['', h(pits(0, 'g')), h(pits(1, 'g'))]])]
    for t, kd, c, ks, ns in (('Neon kapı', 'gate', 'r', (0, 1, 2, 3), ('Açık', 'Uyarı', 'Kapalı 1', 'Kapalı 2')), ('Renk bariyeri', 'bar', 'y', (0, 1, 2), ('Kare 1', 'Kare 2', 'Kare 3')), ('Hız şeridi', 'lane', 'g', (0, 1, 2), ('Kare 1', 'Kare 2', 'Kare 3')),
                           ('Kayan blok', 'sl', 'n', (0, 1, 2), ('Duruş', 'Uyarı 1', 'Uyarı 2')), ('Elektrikli zemin', 'sh', 'y', (0, 1, 3, 4), ('Kapalı', 'Uyarı', 'Çarpıyor 1', 'Çarpıyor 2'))):
        J.append(dict(t=t, k=4, f=[[n, h(pieces(0, c, kd, k)), h(pieces(1, c, kd, k))] for k, n in zip(ks, ns)]))
    json.dump(J, open(OUT.replace('.json', '-sahne.json'), 'w', encoding='utf-8'), ensure_ascii=False)
