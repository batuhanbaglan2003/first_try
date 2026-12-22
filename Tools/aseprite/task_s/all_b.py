# Onaylanan taslakların oyundaki bütün kareleri: 5 düşman, 4 ara boss, 13 silah (ateş kareleriyle), 13 vuruş efekti.
# python all_b.py <dump klasörü> <önizleme.json> <export.lua>
import sys, json, math, random
LUA = sys.argv.pop()
from mini_b import *
lift = {'D': 'G', 'G': 'L', 'L': 'W', 'W': 'W', '#': '#', '.': '.'}
# ---- Işınlanan (30): önden simetrik başlık, arkadan dikişli pelerin
CLF = sub(CLOAK, {3: "...#WWLLLLLLLLGGD#..", 4: "...#WL########GD#...", 5: "..#WL##########GD#..", 6: "..#WL#W######W#GD#..", 7: "..#WL#WWW##WWW#GD#..", 8: "..#WL##WW##WW##GD#..", 9: "..#LL##########GD#..", 10: "..#LLG########GDD#.."})
CLK = sub(CLOAK, {2: "....#WWWWWLLLGG#....", 3: "...#WWWWLLLLLGGD#...", 4: "...#WWWLLLLLGGGD#...", 5: "..#WWWLLLLLLGGGDD#..", 6: "..#WWLLLLLLGGGGDD#..", 7: "..#WWLLLLLLGGGGDD#..", 8: "..#WLL#LLLLGGG#DD#..", 9: "..#LLLL########DD#..", 10: "..#LLLGGGG#GGDDDD#.."})
def blv(C, eyes):
    def b(dy, t): return P(new(), C if not t else C[:14] + S("\n..#LLL#GGGDDD#......\n...#LLG#GGG#D#......\n....#GG#.#D#.#......\n.....#G#..#.........\n...L..#..W..........", 20), 2, 3 + dy)
    i = b(0, 0); return [i, b(-1, 1), glitch(i, 1, .12, 3, eyes), glitch(i, 2, .5, 5, eyes), glitch(i, 3, .9, 8, eyes)]
X_ = {6: "..#WL#W#W##W#W#GD#..", 7: "..#WL##W####W##GD#..", 8: "..#WL#W#W##W#W#GD#.."}
hitf = lambda C: P(P(new(), C, 1, 4), "W.L\n.W.", 0, 3)
bf, bk, bd = blv(CLF, eyes), blv(CLK, []), [bd1, bd2, bd3, bd4]
BLI = [b_i, b_f, b1_, b2_, b3_] + bf + bk + [hitf(CX_)] + bd + [hitf(sub(CLF, X_))] + bd + [hitf(CLK)] + bd
# ---- Prizma (33): dönerken daralıp genişler, kırık parçalar çevresinde döner
def pz(k, **a):
    q = gem(**a)
    for x, y in [((1, 9), (26, 18)), ((3, 20), (24, 4)), ((8, 25), (19, 1)), ((25, 22), (2, 5))][k]: P(q, SHD, x, y)
    return q
def spin(eye, s): return [pz(0, eye=eye), pz(1, hw=8, ph=1, ex=s, eye=eye), pz(2, hw=6, eye=0), pz(3, hw=8, ph=1, ex=-s, eye=eye)]
pd = [pd1, pd2, pd3, pd4]
def ph_(eye): q = pz(0, eye=eye, cx=15); P(q, "W.\n.W", 5, 5); return q
PRI = spin(1, 1) + spin(1, 0) + spin(0, 0) + [ph_(3)] + pd + [p_w1, p_w2] + [ph_(3)] + pd + [p_w1, p_w2] + [ph_(0)] + pd + [pz(0, bright=1, eye=0), pz(3, bright=2, eye=0)]
# ---- Renk Kalkancısı (33)
RBF = sub(RB_, {4: "#WL##W##########W##GD#", 5: "#WL##WWW######WWW##GD#", 6: "#LL###WWWW##WWWW###GD#", 8: "#LG####WWWWWWWW####GD#"})
RBF = sub(RBF, {7: "#LL################GD#"})
RBK = sub(RB_, {3: "#WLLL############GGDD#", 4: "#WLLL#WLLLLLLLGD#GGDD#", 5: "#WLLL############GGDD#", 6: "#LLLL#WLLLLLLLGD#GGDD#", 7: "#LLLL############GDDD#", 8: "#LGGG#LGGGGGGGDD#GDDD#", 9: "#LGGG############DDDD#"})
KXF = sub(RBF, {i: KX[i] for i in (4, 5, 6, 8)})
def kset(B, X):
    w = [cwd(0, 0, body=B), cwd(-1, 1, l=1, body=B), cwd(0, 2, body=B), cwd(-1, 3, r=1, body=B)]
    h = cwd(0, 1, body=X); P(h, "W.W\n.W.", 14, 1); P(h, "W.\n.W", 2, 13)
    c1 = cwd(0, 2, f=2, body=B); P(c1, "W.L\n.W.", 4, 3); P(c1, "L.W\n.W.", 25, 3)
    c2 = cwd(0, 3, 1, f=4, body=B)
    for a, x in (("W\n.W\n.W\n.W\nW", 5), (".W\nW.\nW.\nW.\n.W", 25), ("L\n.L\n.L\n.L\nL", 2), (".L\nL.\nL.\nL.\n.L", 28)): P(c2, a, x, 4)
    return w, h, [c1, c2]
kd = [kd1, kd2, kd3, kd4]; ks, kf, kb = kset(RB_, KX), kset(RBF, KXF), kset(RBK, RBK)
COL = ks[0] + kf[0] + kb[0] + [ks[1]] + kd + ks[2] + [kf[1]] + kd + kf[2] + [kb[1]] + kd + kb[2]
# ---- Yavru (18): askerin küçüğü
m12 = lambda a: P(new(12, 12), a, 0, 0)
MF = S("\n....####....\n..##WLLG##..\n..#WWLLGG#..\n.##########.\n.#L#W##W#D#.\n.#L#W##W#D#.\n.###GGGD###.\n#L#WLLGGD#L#\n#G#LGGDDD#G#\n.##GG##DD##.\n..#LG##GD#..\n..###..###..", 12)
MK = sub(MF, {3: ".#WWWLLGGD#.", 4: ".#WLLLGGGD#.", 5: ".#LLLGGGDD#.", 6: ".##########."})
def mwalk(A): # adımda gövde bir piksel alçalır, bir ayak kalkar
    a = [r for r in A]; up = lambda l: m12(["............"] + a[:9] + ([("..###" if l else "..#LG") + ("#GD#..." if l else "###...."), ("....." if l else "..###") + ("####..." if l else ".......")]))
    return [m12(A), up(1), m12(A), up(0)]
m_g = m12(sub(MB, {10: "..###GD#....", 11: "....###....."}))
MIN_ = [m_i, m_f, m_i, m_g] + mwalk(MF) + mwalk(MK) + [m_1, m_2] * 3
# ---- Sürü (4)
SWA = [s_1, s_2, s_3, s_4]
# ---- Silahlar (52): ateş kareleri = duruşun geri tepmesi + silaha özgü ışık
gun_ = lambda a: P(new(16, 8), S(a, 16), 0, 0)
IDLE = {n: gun_(a) for n, a in WPN.items()}
def gs(n, dx=0, dy=0, hot=99, adds=(), swap=None):
    g = IDLE[n] if swap is None else gun_(swap); q = new(16, 8)
    for y in range(8):
        for x in range(16):
            sx, sy = x - dx, y - dy
            if 0 <= sx < 16 and 0 <= sy < 8 and g[sy][sx] != '.': q[y][x] = lift[g[sy][sx]] if sx >= hot else g[sy][sx]
    for a, x, y in adds: P(q, a, x, y)
    return q
FL = "\n#..\nW#.\nWW#\nW#.\n#.."
def fire(n, d, hot, f1, f2=()): return [gs(n, d, 0, hot, f1), gs(n, max(d, -1), 0, 99, f2), gs(n)]
TILT = ["""
.........####.#.
.......##WWLG#W#
.....##WLLLD##W#
...##WLLD##GG##.
.##WLLD#LGGD#...
#WLLD##GGD##....
#LGGD######.....
.#GD#...........""", """
.......#.####...
......#W#WWLG#..
.....##WLLLD##..
...##WLLD###....
.##WLLDWLG#.....
#WLLD#LGGD#.....
#LGGD######.....
.#GD#...........""", """
....#....####...
...#L#.##WWLG#..
....###WLLLD##..
...##WLLD#GG#...
.##WLLD#LGD#....
#WLLD##GD##.....
#LGGD#####......
.#GD#..........."""]
MINE0 = WPN['mines'].replace("WLLG#GD#", "####DGD#").replace("LGGD#GD#", "####DGD#")
MINE0 = """
.....########...
....#WWLLLLGG#..
...#WL######GD#.
...#WL######GD#.
...#LG######GD#.
...#GGD####DDD#.
....#GD#WG#GD#..
.....##.##.##..."""
BOOM0 = """
....######......
...#WWLLLG#.....
....#WLD###.....
.....##.........
.....##.........
....#WLD###.....
...#WLLGGD#.....
....######......"""
ROCK0 = """
.##.....###.....
#WL#####WLG###..
#WLLLLLLLLLLD#..
#LG###########..
#LGGGGGGGGGGD#..
#GD####GD####...
.##...#GD#......
.......##......."""
WF = {'single': fire('single', -2, 9, [(FL, 13, 0)], [("L", 9, 0)]),
 'shotgun': [gun_(TILT[0]), gun_(TILT[1]), gun_(TILT[2]), gs('shotgun', -1)],
 'sniper': [gs('sniper', 0, 0, 5, [("WW", 14, 2), ("W", 15, 1), ("W", 15, 5)]), gs('sniper', 0, 0, 10, [("L", 12, 1)]), gs('sniper')],
 'bomb': fire('bomb', -2, 7, [("W\nW\nW", 14, 2)], [("L\n.\nL", 15, 2)]),
 'triple': fire('triple', -2, 9, [("W\n.\nW\n.\nW", 14, 1)], [("L", 15, 3)]),
 'auto': [gs('auto', -2, 0, 5, [(FL, 13, 1)]), gs('auto', -1, 0, 99, [("L", 8, 0)])],
 'ice': fire('ice', -2, 8, [("W.\n.W\nW.\n.W\nW.", 14, 1)], [("L", 15, 2)]),
 'lightning': fire('lightning', -2, 4, [(".W\nW.\n.W\nW.\n.W\nW.", 14, 0)], [("W\n.\nW", 6, 0)]),
 'mines': [gs('mines', -1, 0, 0), gs('mines', 0, 0, 99, swap=MINE0), gs('mines', 0, 0)],
 'flame': [gs('flame', -1, 0, 9, [(".W\nWW\n.W", 14, 1)]), gs('flame', 0, 0, 9, [("W", 15, 3)]), gs('flame')],
 'laser': [gs('laser', -1, 0, 4, [("W", 15, 3), ("W\n.\n.\n.\nW", 15, 1)]), gs('laser', -1, 0, 9, [("W", 15, 3)]), gs('laser')],
 'boomerang': [gs('boomerang', 2, 0, 8), gs('boomerang', 0, 0, swap=BOOM0), gs('boomerang', 0, 0)],
 'rocket': [gs('rocket', 0, 0, 0, [("W", 14, 1), ("W", 14, 5)], ROCK0), gs('rocket', 0, 0, swap=ROCK0), gs('rocket')]}
ORDER = ['single', 'shotgun', 'sniper', 'bomb', 'triple', 'auto', 'ice', 'lightning', 'mines', 'flame', 'laser', 'boomerang', 'rocket']
GUNS = list(IDLE.values()) + [g for n in ORDER for g in WF[n]]
# ---- Vuruş efektleri
def fx(z, fr):
    for r in fr: assert len(art(r)) == z and all(len(l) == z for l in art(r)), (z, [len(l) for l in art(r)], r)
    return [P(new(z, z), r, 0, 0) for r in fr]
HF_ = {n: [P(new(len(art(fr[0])), len(art(fr[0]))), r, 0, 0) for r in fr] for n, c, fr in HIT.values()}
HF_['HitAuto'] = fx(8, ["\n...W....\n.L.WL.L.\n..LWWL..\nWWWWWWWW\n.LWWWWL.\n..LWWL..\n.L.WL.L.\n...W....", "\n...L....\n.W....W.\n....G...\nL..GG..L\n...G....\n.....G..\n.W....W.\n....L..."])
HF_['HitTriple'] = fx(12, ["\n.....WW.....\n....LWWL....\n....LWWL....\n.L.LWWWWL.L.\n..LLWWWWLL..\n..LWWWWWWL..\n.LWWWWWWWWL.\n.LWWWWWWWWL.\nLWWWLWWLWWWL\nWWWL.LL.LWWW\nWWL......LWW\n............",
 "\n.....WW.....\n.....LL.....\n............\n..G..WW..G..\n.....LL.....\n............\n....G..G....\n..WL....LW..\n.WL......LW.\n............\nWL...G....LW\nW..........W", "\n.....G......\n............\n............\n......D.....\n............\n..D.....D...\n............\n............\n.G........G.\n............\n.....D......\nG..........G"])
HF_['HitBoomerang'] = fx(12, ["\n.........LW.\n........LWWL\n.......LWWL.\n..L...LWWL..\n.....LWWWL..\n..LLWWWWL...\n...LWWWWLL..\n..LWWWL.....\n..LWWL...L..\n.LWWL.......\nLWWL........\n.WL.........",
 "\n....LWWWL...\n..LW....LL..\n.LG.......W.\n.W..........\nL....G.....W\nW...G.G....W\nW....G.....L\nL.........G.\n..........W.\n.W.......GL.\n..LL....WL..\n...LWWWL....", "\n......G.....\n..D.........\n.........G..\n............\n............\nG.....D.....\n...........D\n............\n............\n..G.........\n........D...\n.....G......"])
HF_['HitLaser'] = fx(12, ["\n.....WW.....\n.L...WW...L.\n..L.LWWL.L..\n...LWWWWL...\n..LWWWWWWL..\nWWWWWWWWWWWW\nWWWWWWWWWWWW\n..LWWWWWWL..\n...LWWWWL...\n..L.LWWL.L..\n.L...WW...L.\n.....WW.....",
 "\n....LWWL....\n..LWG..GWL..\n.LG......GL.\n.W...LL...W.\nLG..LWWL..GL\nW..LW..WL..W\nW..LW..WL..W\nLG..LWWL..GL\n.W...LL...W.\n.LG......GL.\n..LWG..GWL..\n....LWWL....", "\n............\n.....G......\n..D......D..\n............\n.....GG.....\n....GDDG..G.\n.G..GDDG....\n.....GG.....\n............\n..D......D..\n......G.....\n............"])
HF_['HitSniper'] = fx(16, ["\n.......WW.......\n.......WW.......\n...L...WW...L...\n....L.LWWL.L....\n.....LWWWWL.....\n....LWWWWWWL....\n...LWWWWWWWWL...\nWWWWWWWWWWWWWWWW\nWWWWWWWWWWWWWWWW\n...LWWWWWWWWL...\n....LWWWWWWL....\n.....LWWWWL.....\n....L.LWWL.L....\n...L...WW...L...\n.......WW.......\n.......WW.......",
 "\n.......WW.......\n.....L.LL.L.....\n...LW......WL...\n..LG........GL..\n..W..........W..\n.L....G..G....L.\n................\nWL...G.WW.G...LW\nWL...G.WW.G...LW\n................\n.L....G..G....L.\n..W..........W..\n..LG........GL..\n...LW......WL...\n.....L.LL.L.....\n.......WW.......",
 "\n.......LL.......\n................\n....G......G....\n................\n..G..........G..\n................\n.......DD.......\nL.....D..D.....L\nL.....D..D.....L\n.......DD.......\n................\n..G..........G..\n................\n....G......G....\n................\n.......LL.......",
 "\n.......G........\n................\n................\n...D........D...\n................\n................\n................\nG..............G\n................\n................\n................\n................\n...D........D...\n................\n................\n........G......."])
def boom(k, amp, seed, spike=0): # 32x32: parlama, ateş topu, içi boşalan halka, duman öbekleri, köz
    out = []
    for fi in range(5):
        rnd = random.Random(seed * 10 + fi); ph = seed + fi * .4; q = new(32, 32)
        if fi < 3:
            R = (8, 13.5, 15)[fi]
            for y in range(32):
                for x in range(32):
                    dx, dy = x + .5 - 16, y + .5 - 16; d = math.hypot(dx, dy); a = math.atan2(dy, dx); w = math.sin(a * k + ph)
                    r = R * (1 - amp + amp * (abs(w) if spike else w))
                    if d > r: continue
                    v = d / r
                    if fi == 0: q[y][x] = 'W' if v < .78 else 'L'
                    elif fi == 1: q[y][x] = 'W' if v < .62 else 'L' if v < .84 else 'G' if dx + dy > 4 else 'L'
                    else:
                        if v < .6 + .1 * math.sin(a * 5 + ph): continue
                        q[y][x] = 'W' if .8 < v < .92 and dx + dy < 8 else 'L' if v > .74 else 'G' if (x + y) % 2 or v > .68 else '.'
            if fi == 0:
                for i in range(1, 15):
                    for s in (-1, 1): q[16][16 + s * i] = q[16 + s * i][16] = 'W'
            if fi == 1:
                for i in range(8): x, y = int(16 + 15 * math.cos(i * .785 + ph)), int(16 + 15 * math.sin(i * .785 + ph)); P(q, "W", min(31, x), min(31, y))
        else:
            n = 9 if fi == 3 else 7
            for i in range(n):
                a = i * 2 * math.pi / n + ph + rnd.uniform(-.2, .2); r = rnd.uniform(9.5, 12.5); cx, cy = 16 + r * math.cos(a), 16 + r * math.sin(a); s = rnd.uniform(2.2, 3.4) if fi == 3 else rnd.uniform(.8, 1.6)
                for y in range(32):
                    for x in range(32):
                        d = math.hypot(x + .5 - cx, y + .5 - cy)
                        if d <= s: v = (x + y - cx - cy); q[y][x] = ('L' if v < -.5 else 'G' if v < 2 else 'D') if fi == 3 else ('G' if v < 0 else 'D')
            for i in range(8): P(q, 'LG'[i % 2] if fi == 3 else 'D', rnd.randint(3, 28), rnd.randint(3, 28))
        out.append(q)
    return out
HF_['HitRocket'] = boom(4, .16, 2, 1); HF_['HitBomb'] = boom(7, .07, 5); HF_['HitMines'] = boom(11, .2, 8, 1)
ALL = {'Blinker': BLI, 'Prism': PRI, 'ColorWarden': COL, 'Minion': MIN_, 'Swarm': SWA, 'BossKoc': koc_f, 'BossGozcu': goz_f, 'BossKovan': kov_f, 'BossSpor': spo_f, 'Weapons': GUNS, **HF_}
CNT = dict(Blinker=30, Prism=33, ColorWarden=33, Minion=18, Swarm=4, BossKoc=4, BossGozcu=3, BossKovan=3, BossSpor=3, Weapons=52, HitAuto=2, HitSniper=4, HitIce=4, HitRocket=5, HitBomb=5, HitMines=5)
for n, v in ALL.items():
    assert len(v) == CNT.get(n, 3), (n, len(v))
    for g in v:
        for r in g:
            for i, c in enumerate(r): assert c in '.#WLGD,', (n, c); r[i] = '.' if c == ',' else c
f = lambda g: [''.join(r) for r in g]
pv = lambda t, c, n, ix: {'t': t, 'c': c, 'f': [[str(i), OLD[n][i] and f(OLD[n][i]), f(ALL[n][i])] for i in ix]}
OLD = {n: loadn(n, len(v[0][0]), len(v[0])) for n, v in ALL.items()}
json.dump([pv('Işınlanan', 'n', 'Blinker', [0, 5, 6, 8, 10, 11, 13, 15, 20, 25]), pv('Prizma', 'g', 'Prism', [0, 1, 2, 3, 4, 8, 12, 31, 32]), pv('Renk Kalkancısı', 'y', 'ColorWarden', [0, 1, 4, 5, 8, 9, 19, 25, 26, 32]), pv('Yavru', 'a', 'Minion', range(12)),
 pv('Ateş 1', 'w', 'Weapons', range(13, 23)), pv('Ateş 2', 'w', 'Weapons', range(23, 33)), pv('Ateş 3', 'w', 'Weapons', range(33, 43)), pv('Ateş 4', 'w', 'Weapons', range(43, 52)),
 *[pv(n, c, n, range(len(ALL[n]))) for n, c in (('HitAuto', 'n'), ('HitTriple', 'y'), ('HitBoomerang', 'g'), ('HitLaser', 'n'), ('HitSniper', 'g'), ('HitRocket', 'a'), ('HitBomb', 'y'), ('HitMines', 'g'))]], open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
s = lambda g: '"' + ''.join(''.join(r) for r in g) + '"'
open(LUA, 'w').write('local F={' + ','.join(f'{n}={{' + ','.join(s(g) for g in v) + '}' for n, v in ALL.items()) + '''}
local pc=app.pixelColor
local V={["#"]=pc.rgba(20,22,31,255),W=pc.rgba(242,242,242,255),L=pc.rgba(201,204,217,255),G=pc.rgba(138,143,168,255),D=pc.rgba(74,79,110,255)}
for name,fr in pairs(F) do
  local sp=app.open(app.params.dir.."/"..name..".aseprite") local w,h=sp.width,sp.height
  assert(#fr[1]==w*h,name) assert(#fr==#sp.frames,name) assert(#sp.layers==1,name) local ly=sp.layers[1]
  for i,s in ipairs(fr) do local im=Image(w,h) for k=1,w*h do local c=V[s:sub(k,k)] if c then im:drawPixel((k-1)%w,(k-1)//w,c) end end
    local old=ly:cel(i) if old then sp:deleteCel(old) end sp:newCel(ly,i,im,Point(0,0)) end
  sp:saveAs(sp.filename) print(name.." "..#sp.frames) sp:close()
end
''')
