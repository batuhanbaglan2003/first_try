# Dalıcı, Patlayan, Bölünen, Kalkanlı taslakları. python four.py <dump klasörü> <çıktı.json>
import json, re, sys, math
DIR, OUT = sys.argv[1], sys.argv[2]
def new(w=24, h=24): return [['.'] * w for _ in range(h)]
def art(t): return t.strip('\n').split('\n') if isinstance(t, str) else t
def P(g, a, x, y): # , = siler
    for j, r in enumerate(art(a)):
        for i, c in enumerate(r):
            if c != '.' and 0 <= x + i < len(g[0]) and 0 <= y + j < len(g): g[y + j][x + i] = '.' if c == ',' else c
    return g
def cut(g, x0, y0, x1, y1): return [''.join(r[x0:x1]) for r in g[y0:y1]]
def rim(a): # kesik kenarı koyu çizgiyle kapatır
    a = [list('.' + r + '.') for r in a]; w = len(a[0]); a = [['.'] * w] + a + [['.'] * w]; b = [r[:] for r in a]
    for y in range(len(a)):
        for x in range(w):
            if a[y][x] == '.' and any(0 <= y+v < len(a) and 0 <= x+u < w and a[y+v][x+u] not in '.#' for u, v in ((1,0),(-1,0),(0,1),(0,-1))): b[y][x] = '#'
    return [''.join(r) for r in b]
def cw(a):
    a = art(a); w = max(map(len, a)); a = [r.ljust(w, '.') for r in a]
    return [''.join(a[j][i] for j in range(len(a) - 1, -1, -1)) for i in range(w)]
def ccw(a): return cw(cw(cw(a)))
def shear(a, k): # üst taraf k kadar sağa (eksi: sola) yatar
    a = art(a); h = len(a); o = [round((h - 1 - j) * k) for j in range(h)]; m = min(o); return ['.' * (v - m) + r for v, r in zip(o, a)]
NAME = {'14161F': '#', 'F2F2F2': 'W', 'C9CCD9': 'L', '8A8FA8': 'G', '4A4F6E': 'D'}
def load(n):
    t = open(f'{DIR}/{n}.txt').read(); m = {a: b for a, b in re.findall(r'@(.)=(\w{6})', t)}; out = {}
    for b in re.split(r'--- ', re.sub(r'@.=.*\n', '', t))[1:]:
        h, *r = b.strip('\n').split('\n'); out[int(re.match(r'f(\d+)', h)[1])] = [[NAME.get(m.get(c, ''), c) for c in x] for x in r]
    return out

# ---------------- DALICI ---------------- (sağa bakar, oyunda gittiği yöne döner)
FIN = "\n.#####....\n#WWLLG##..\n#LGGGGDD##\n.#########"
FIN_D = "\n.#########\n#LGGGGDD##\n#GGDDD##..\n.#####...."
CORE = """
..########...
.#WWWWWWLL##.
#WWLLLLLLWLD#
#WL#######GD#
#WL##WWW##GD#
#LL#WWWW##GD#
#LG#WW####GD#
#LG#######DD#
#GGGGGGGGDDD#
.#GGGGGDDDD#.
..########..."""
NOSE = """
##........
WL##......
WLLG##....
W#LLG#G##.
LL#WLG#LG#
LG#LGG#G##
GGD#GD##..
GDD###....
D##......."""
TAIL = "\n.##\n#LD\n#GD\n###\n#LD\n#GD\n###\n#LD\n.##"
def dasher(cx=3, nose=0, fin=0, flame=None, eye=None):
    q = new(); P(q, TAIL, cx - 3 + (1 if nose < 0 else 0), 7)
    P(q, FIN, cx + 1, 3 - fin); P(q, FIN_D, cx + 1, 16 + fin)
    if fin > 0: P(q, "\n#GD#" * fin, cx + 3, 7 - fin); P(q, "\n#GD#" * fin, cx + 3, 16)
    P(q, NOSE, cx + 12 + nose, 7); P(q, CORE, cx, 6)
    if eye: P(q, eye, cx + 4, 9)
    if flame: P(q, flame, 0, 7)
    return q
d_idle = dasher(2)
SHUT = "\n#####\n#####\nWWWW#\n#####"
d_w1 = dasher(3, -2, 1, eye=SHUT); P(d_w1, "L\n.\nG\n.\n.\nL", 0, 8)
d_w2 = dasher(3, -3, 2, eye="\n###WW\n##WWW\n#WWW#\n#####"); P(d_w2, "W\nW\nL\n.\nW\nL\n.\nW", 0, 8); P(d_w2, "W.\n.W", 22, 6); P(d_w2, "W", 22, 11); P(d_w2, ".W\nW.", 22, 15)
d_dash = dasher(6, -1, -1, "\n..LL.W#\nLLWWWW#\n..LWWW#\n.LLWWW#\nLWWWWW#\n.LLWWW#\n..LWWW#\nLLWWWW#\n..LL.W#", "\n###WW\n##WWW\n#WWW#\n#####")
c = dasher(2)
k1 = new(); P(k1, cut(c, 0, 0, 11, 24), 0, 0); P(k1, cut(c, 11, 0, 24, 24), 12, 1); P(k1, "\n#W\nW#\n#W\nWW\n#W\nW#\nWW\n#W\nW#", 10, 7); P(k1, "W..\n.W.\nL.W", 11, 2)
P(k1, "#L##L\n##L##\n#L##L", 5, 9)
k2 = new(); P(k2, shear(cut(c, 2, 6, 11, 17), .2), 0, 8); P(k2, NOSE, 14, 3); P(k2, FIN, 4, 0); P(k2, FIN_D, 6, 20); P(k2, "W.L..\n.WW.L\nLWWW.\n.WW.L\nW..L.", 11, 9)
k3 = new(); P(k3, ["..#######..", ".#WWLLGG##.", "#WL###W#GD#", "#LG#W##W#D#", "#GGGGGDDDD#", ".#########."], 2, 16); P(k3, cw(NOSE), 14, 13); P(k3, FIN, 0, 7); P(k3, ".G.\nG.G\n..G\n.L.", 12, 9); P(k3, "W...L\n..L..", 15, 5)
k4 = new(); P(k4, ["...####....", ".##WLGG##..", "#WL##W#GD#.", "#GGGGDDDDD#", ".#########."], 1, 18); P(k4, cw(NOSE), 14, 14); P(k4, "..G\n.G.\n..L\n.G.\nG..", 6, 11)
dasher_death = [k1, k2, k3, k4]

# ---------------- PATLAYAN ----------------
def ball(q, cx, cy, r, crack=0):
    for y in range(len(q)):
        for x in range(len(q[0])):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy)
            if d > r: continue
            v = (dx * .55 + dy * .85) / r
            q[y][x] = '#' if d > r - 1 else 'W' if v < -.05 else 'L' if v < .35 else 'G' if v < .68 else 'D'
    return q
def exploder(r, cy, mood, fuse, feet=0, crack=(), back=False):
    q = new(); cx = 12; ry = int(cy + r)
    if feet is not None:
        L = "\n#LGD#\n#GGDD#\n.####."
        P(q, L, 5 - feet % 2, min(21, ry - 1) - (1 if feet == 1 else 0)); P(q, L, 13 + feet % 2, min(21, ry - 1) - (1 if feet == 3 else 0))
    ball(q, cx, cy, r)
    # çelik kuşak ve perçinler
    b = round(cy + r * .38); w = int(math.sqrt(max(0, r * r - (b - cy) ** 2)))
    for x in range(int(cx - w), int(cx + w)):
        if 0 <= x < 24:
            q[b][x] = '#'; q[b + 1][x] = 'G' if (x - 12) % 4 else 'W'; q[b + 2][x] = '#' if b + 2 < 24 else q[b + 2][x]
    # yüz ekranı
    f = {'calm': ["#########", "###W##W##", "###W##W##", "#########"],
         'mad': ["#########", "##W###W##", "###W#W###", "#########"],
         'panic': ["#########", "##WW#WW##", "##WW#WW##", "####W####", "#########"],
         'x': ["#########", "##W#W#W##", "###W#W###", "#########"]}[mood]
    if back: P(q, ["#######", "#LGLGD#", "#GDGDD#", "#######"], 9, b - 6)
    else: P(q, f, 10 if r < 10 else 9, b - len(f) - 1 if r > 8 else b - 5)
    # kapak ve fitil
    t = round(cy - r); P(q, "#####\n#LGD#", 10, t - 1)
    P(q, fuse, 11, t - 1 - len(art(fuse)))
    for x, y in crack: q[int(cy) + y][cx + x] = 'W'; 
    return q
F1 = "...W.\n..W.L\n..#..\n.#L#.\n#G#.."; F2 = "..L.W\n...W.\n..#W.\n.#L#.\n#G#.."; F3 = ".W.W.\n..W..\n.W#W.\n.#L#."; F4 = "W.W\n.W.\nW#W"
e_idle = exploder(8, 13, 'calm', F1); e_w = exploder(8, 12.5, 'calm', F2, 1)
e_s1 = exploder(8.6, 13.6, 'mad', F2, 0); e_s2 = exploder(9.6, 13.4, 'mad', F3, 0); e_s3 = exploder(10.8, 13, 'panic', F4, None)
def cracks(q, pts):
    for x, y in pts: q[y][x] = 'W'
def dark(q, pts):
    for x, y in pts: q[y][x] = '#'
dark(e_s2, [(6, 9), (7, 10), (6, 11), (18, 8), (17, 9), (18, 10)])
dark(e_s3, [(4, 9), (5, 10), (4, 11), (5, 12), (19, 7), (18, 8), (19, 9), (18, 10), (8, 4), (9, 5), (8, 6)])
x1 = exploder(8.6, 13, 'x', "W.L\n.W.", 0); dark(x1, [(8, 6), (9, 7), (8, 8), (7, 9), (17, 8), (16, 9), (17, 10), (6, 13), (7, 14)]); cracks(x1, [(9, 8), (8, 9), (16, 10)])
full = new(); ball(full, 12, 12, 9)
P(full, "#########\n##W#W#W##\n###W#W###\n#########", 8, 9); 
for x in range(4, 20): full[15][x] = '#'; full[16][x] = 'G' if x % 4 else 'W'; full[17][x] = '#' if 5 < x < 18 else full[17][x]
zig = [12 + (j % 4 if j % 4 < 3 else 1) - 1 for j in range(24)]
lh = [''.join(c if i < zig[j] else ('#' if i == zig[j] and c != '.' else '.') for i, c in enumerate(r)) for j, r in enumerate(full)]
rh = [''.join(c if i > zig[j] else ('#' if i == zig[j] and c != '.' else '.') for i, c in enumerate(r)) for j, r in enumerate(full)]
x2 = new(); P(x2, "W.....W\n..WWW..\n.WWWWW.\nWWWWWWW\n.WWWWW.\nWWWWWWW\n.WWWWW.\n..WWW..\nW..W..W", 8, 7); P(x2, lh, -3, 1); P(x2, rh, 3, 0); P(x2, "#LGD#..#LGD#\n.####..####.", 6, 22)
L_, R_ = [list(r) for r in lh], [list(r) for r in rh]
x3 = new(); P(x3, rim(cut(L_, 2, 3, 9, 10)), -1, 0); P(x3, rim(cut(R_, 14, 3, 22, 10)), 15, -1); P(x3, rim(cut(L_, 3, 14, 11, 21)), -1, 13); P(x3, rim(cut(R_, 15, 14, 21, 21)), 16, 12)
P(x3, "..W....W.\n.....L...\nW..WW...W\n..WLLW...\n..LGGL..L\nW..LL....\n......W..\n..W......", 7, 6); P(x3, "#LGD#.#LGD#\n.####.####.", 7, 22)
x4 = new(); P(x4, "..####..\n##WLGD##\n#LLGGDD#\n.######.", 0, 20); P(x4, "\n#LGD#.#LGD#\n#GGDD#GGDD#\n.####.####.", 9, 21); P(x4, ".###\n#WL#\n#GD#\n####", 20, 20); P(x4, ".G.\nG..\n.G.\n..L\n.G.", 13, 13); P(x4, "W......L", 5, 17)
exploder_death = [x1, x2, x3, x4]

# ---------------- BÖLÜNEN ---------------- iki ayrı yarı, ortada fermuar gibi dişli dikiş
LH = """
..#######
.#WWWWWW#
#WWLLLLL#
#WL######
#WL#####W
#WL##WW##
#WL##WW#W
#WL######
#WLLLLLL#
#LLGLLLW#
#LGGGGGG#
#GGDDDDD#
.#######."""
RH = """
#######..
#LLLLLG#.
#LGGGGGD#
######GD#
W#####GD#
##WWW#GD#
W##W##GD#
######GD#
#GGGGGGD#
#WGGGGDD#
#GDDDDDD#
#DDDDDDD#
.#######."""
SEAM = "\n##\nWG\n##\nWG\n##\nWG\n##\nWG\n##\nWG\n##\nWG\n##"
FOOT_L = "\n#WLG#\n#LGGD#\n.####."; FOOT_R = "\n#LGD#\n#GGDD#\n.####."
ANT_L = "\n.####.\n#WLLG#\n#LGGD#"; ANT_R = "\n.####.\n#LGGD#\n#GGDD#"
def splitter(gap=0, dl=0, dr=0, fl=0, fr=0, seam=SEAM, lh=LH, rh=RH):
    q = new(); P(q, FOOT_L, 5 - gap, 20 - fl); P(q, FOOT_R, 13 + gap, 20 - fr)
    P(q, ANT_L, 4 - gap, 5 + dl); P(q, ANT_R, 14 + gap, 5 + dr)
    P(q, lh, 2 - gap, 7 + dl); P(q, rh, 13 + gap, 7 + dr)
    if seam: P(q, seam, 11, 7)
    return q
s_idle = splitter(); s_w = splitter(0, -1, 0, 1, 0)
s_hit = splitter(1, 1, 1, seam="W#\n#W\nW#\n.W\nW.\n#W\nW#\n.W\nW.\n#W\nW#\n.W\nW.")
XL = LH.replace('#WL##WW##', '#WL#W#W##', 1).replace('#WL##WW#W', '#WL##W##W', 1); XR = RH.replace('##WWW#GD#', '##W#W#GD#', 1)
z1 = splitter(1, 0, 1, seam=None, lh=XL, rh=XR); P(z1, "WW\nWW\n.W\nWW\nW.\nWW\nWW\n.W\nWW\nW.\nWW\nWW\nWW", 11, 7); P(z1, "W..W\n.WW.", 10, 4)
z2 = new(); P(z2, FOOT_L, 1, 21); P(z2, FOOT_R, 17, 21); P(z2, shear(XL, -.3), -1, 8); P(z2, shear(XR, .3), 13, 8); P(z2, "W..L\n.W..\nL.WW\n.WW.\nW..W\n.L.W", 10, 13); P(z2, "L..W\n.W..", 10, 6)
z3 = new(); thin = lambda t: [r for j, r in enumerate(art(t)) if j != 8]; P(z3, ccw(thin(XL)), 0, 14); P(z3, cw(thin(XR)), 12, 14); P(z3, "#WL\n#GD\n###", 0, 11); P(z3, "WL#\nGD#\n###", 21, 11); P(z3, "W.L\n.W.\nL.W", 10, 8)
z4 = new(); P(z4, "\n..########.\n.#WWLLLLLG#\n#WL####LGD#\n#LG#W#WGDD#\n.#########.", 0, 18); P(z4, "\n.########..\n#LLLLGGGD#.\n#G####GGDD#\n#GW#W#GDDD#\n.#########.", 13, 18); P(z4, "G.\n.G\nG.", 4, 14); P(z4, ".G\nG.\n.L", 18, 13)
splitter_death = [z1, z2, z3, z4]

# ---------------- KALKANLI ---------------- (44x36 tuval: kalkan oyunda ayrı parça)
SH = load('ShielderShield')
def shield(f): return cw([''.join(r) for r in SH[f]])
PLUME = "\n...####....\n.##WWLL##..\n#WWLLGGGD##\n#LG###GGDD#\n#G#..#GDD#.\n.#....###.."
HELM = """
...########...
..#WWWWLLLG#..
.#WWWWWLLLGG#.
.#WWLLLLLLGG#.
#DDDDDDDDDDDD#
#WL###########
#WLG#WWW##WWW#
#WLG####WW###G
#WLLGGL##LGGG#
.#LLGGL##LGD#.
.#GGDDL##LDD#.
..##########.."""
TORSO = """
.##############.
#WWLD#WWLL#DLGG#
#WLGD#WLLG#DGGD#
#LGD##WLLG##DGD#
.##DD#LLGG#DD##.
..#WWD#LG#DLG#..
..#LLGD##DGGD#..
..#DDDDWWDDDD#..
..#GG#DDDD#GG#.."""
PAUL = """
.######.
#WWWWLL#
#WLLLLG#
#LLGGGG#
#GGDDDD#
.##WL##.
.#LGGD#.
.#GGDD#.
..####.."""
PAUL_R = PAUL.replace('W', 'l').replace('L', 'G').replace('l', 'L')
BOOT = "\n#WLGD#.\n#LGGD#.\n#DDDD#.\n#WLLG#.\n#LLGGD#\n#GGGDD#\n.#####."
BOOT_R = "\n#LGGD#.\n#GGDD#.\n#DDDD#.\n#LGGD#.\n#GGGDD#\n#GGDDD#\n.#####."
def shielder(dy=0, lf=0, rf=0, sh=0, sx=30, head=(0, 0), arm=(0, 0), k=0):
    q = new(44, 36); y = 2
    P(q, BOOT, 9 - k, 26 + y - lf); P(q, BOOT_R, 17 + k, 26 + y - rf)
    P(q, TORSO, 8, 17 + y + dy); P(q, PLUME, 4 + head[0], 1 + y + dy + head[1]); P(q, HELM, 9 + head[0], 5 + y + dy + head[1])
    P(q, PAUL_R, 21 + arm[0], 17 + y + dy + arm[1]); P(q, PAUL, 3, 17 + y + dy)
    if sh is not None: P(q, shield(sh), sx, 6 + y)
    return q
h_idle = shielder(); h_w = shielder(-1, 1, 0)
h_block = shielder(3, 0, 0, 2, 31, (3, 0), (4, -2), 2); P(h_block, "W..\n.W.\n...\n.WW\n...\n.W.\nW..", 40, 14)
HX = HELM.replace('#WLG#WWW##WWW#', '#WLG#W#W#W#W##').replace('#WLG####WW###G', '#WLG##W###W##G')
def body(q, x, y): P(q, TORSO, x, y); return q
b1 = new(44, 36); P(b1, BOOT, 7, 28); P(b1, BOOT_R, 19, 28); body(b1, 8, 19); P(b1, PLUME, 1, 1); P(b1, HX, 6, 5); P(b1, PAUL, 0, 15); P(b1, PAUL_R, 25, 14); P(b1, "W..W..L.W\n.W.WL..W.", 11, 17); P(b1, cut([list(r.ljust(8, '.')) for r in shield(0)], 0, 0, 8, 11), 33, 5); P(b1, cut([list(r.ljust(8, '.')) for r in shield(0)], 0, 13, 8, 24), 34, 20); P(b1, "W.W\n.W.\nW.W", 35, 16)
b2 = new(44, 36); P(b2, BOOT, 9, 29); P(b2, BOOT_R, 17, 29); body(b2, 8, 23); P(b2, "#......#\n.#D#D##.", 12, 22); P(b2, PAUL, -1, 21); P(b2, PAUL_R, 26, 22); P(b2, ccw(HX), 13, 0); P(b2, "W...L\n.W.W.\nL.WW.\n..W.L", 13, 17); P(b2, PLUME, 2, 5); P(b2, cw(cut([list(r.ljust(8, '.')) for r in shield(0)], 0, 0, 8, 11)), 32, 26)
b3 = new(44, 36); P(b3, "\n...##########...\n.##WWLD##DLGG##.\n#WLLGD#WG#DGGDD#\n#LGGDDDDDDDDGGD#\n#GGDD#LGGD#DDDD#\n.##############.", 8, 29); P(b3, PAUL, 0, 27); P(b3, HX, 20, 17); P(b3, "W..L\n..W.\nL...", 12, 23); P(b3, cw(cut([list(r.ljust(8, '.')) for r in shield(0)], 0, 0, 8, 11)), 33, 28); P(b3, "L.W.L", 33, 24)
b4 = new(44, 36); P(b4, "\n....########....\n.###WWLDDLGG###.\n#WLLGDDDDDDGGDD#\n#GGDDDDDDDDDDDD#\n.##############.", 5, 30); P(b4, PLUME, 5, 19); P(b4, HX, 10, 22); P(b4, "\n.######.\n#WWWLLG#\n#LGGGDD#\n.######.", 24, 31); P(b4, cw(cut([list(r.ljust(8, '.')) for r in shield(0)], 0, 0, 8, 11)), 33, 28); P(b4, "..G\n.G.\n..L", 27, 25)
shielder_death = [b1, b2, b3, b4]

if __name__ == '__main__':
    old = {n: load(n) for n in ('Dasher', 'Exploder', 'Splitter', 'Shielder')}
    def wide(g, sh=None):
        q = new(44, 36); P(q, [''.join(r) for r in g], 0, 2)
        return P(q, shield(sh), 30, 8) if sh is not None else q
    o = old
    J = [
        ('Dalıcı', 'y', [('Duruş', o['Dasher'][0], d_idle), ('Gerilme', o['Dasher'][8], d_w1), ('Dolma', o['Dasher'][9], d_w2), ('Atılma', o['Dasher'][2], d_dash)] + [(f'Ölüm {i+1}', o['Dasher'][4 + i], dasher_death[i]) for i in range(4)]),
        ('Patlayan', 'a', [('Duruş', o['Exploder'][0], e_idle)] + [(f'Şişme {i+1}', o['Exploder'][4 + i], (e_s1, e_s2, e_s3)[i]) for i in range(3)] + [(f'Ölüm {i+1}', None, exploder_death[i]) for i in range(4)]),
        ('Bölünen', 'g', [('Duruş', o['Splitter'][4], s_idle), ('Yürüyüş', o['Splitter'][5], s_w), ('Vurulma', o['Splitter'][12], s_hit)] + [(f'Ölüm {i+1}', o['Splitter'][13 + i], splitter_death[i]) for i in range(4)]),
        ('Kalkanlı', 'n', [('Duruş', wide(o['Shielder'][0], 0), h_idle), ('Yürüyüş', wide(o['Shielder'][1], 0), h_w), ('Siper', wide(o['Shielder'][17], 2), h_block)] + [(f'Ölüm {i+1}', wide(o['Shielder'][13 + i]), shielder_death[i]) for i in range(4)])]
    f = lambda g: None if g is None else [''.join(r) for r in g]
    json.dump([{'t': t, 'c': c, 'f': [[n, f(a), f(b)] for n, a, b in fr]} for t, c, fr in J], open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
