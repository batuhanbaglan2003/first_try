# Işınlanan, Prizma, Renk Kalkancısı, Yavru, Sürü taslakları. python rest_b.py <dump klasörü> <çıktı.json>
import json, math, random
from four_b import *
from four_b import load as _load
import four_b as FB
def loadn(n, w, h): # farklı tuval boyu
    t = open(f'{DIR}/{n}.txt').read(); m = {a: b for a, b in re.findall(r'@(.)=(\w{6})', t)}; out = {}
    for b in re.split(r'--- ', re.sub(r'@.=.*\n', '', t))[1:]:
        hh, *r = b.strip('\n').split('\n'); P(out.setdefault(int(re.match(r'f(\d+)', hh)[1]), new(w, h)), [''.join(NAME.get(m.get(c, ''), c) for c in x) for x in r], 0, 0)
    return out
def glitch(g, amp, drop, seed, keep=()): # satır kaydırma + eksilen pikseller; keep satır/sütun kutusu korunur
    rnd = random.Random(seed); h, w = len(g), len(g[0]); q = new(w, h); s = 0
    for y in range(h):
        if y % 2 == 0: s = rnd.randint(-amp, amp)
        for x in range(w):
            c = g[y][x]
            if c == '.' or not 0 <= x + s < w or rnd.random() < drop: continue
            q[y][x + s] = c
    for x0, y0, x1, y1 in keep:
        for y in range(y0, y1):
            for x in range(x0, x1): q[y][x] = g[y][x]
    return q
# ---------------- IŞINLANAN ---------------- başlığı boş, yalnız gözleri parlayan hayalet; eteği piksellere dağılır
CLOAK = S("""
.......######.......
.....##WWWWLL##.....
....#WWWWWLLLGG#....
...#WWWLLLLLLGGD#...
...#WWL########D#...
..#WWL##########D#..
..#WLL#W######W#D#..
..#WLL#WWW##WWW#D#..
..#WLL##WW##WW##D#..
..#LLG##########D#..
..#LLGG########DD#..
.#WLLGGG######DDD#..
.#WLLLGGDDDDDDDD#...
.#WLLLGGGGDDDDD#....
..#LLL#GGGDD#D#.....
..#LLG#.#GG#.#......
...#GG#..#D#........
....##.#..#..#......
......W....L........""", 20)
def blk(dy=0, tail=0):
    q = new(); c = CLOAK if not tail else CLOAK[:14] + S("\n..#LLL#GGGDDD#......\n...#LLG#GGG#D#......\n....#GG#.#D#.#......\n.....#G#..#.........\n...L..#..W..........", 20)
    return P(q, c, 2, 3 + dy)
b_i, b_f = blk(), blk(-1, 1)
eyes = [(8, 9, 18, 12)]
b1_, b2_, b3_ = glitch(b_i, 1, .12, 3, eyes), glitch(b_i, 2, .5, 5, eyes), glitch(b_i, 3, .9, 8, eyes)
CX_ = sub(CLOAK, {6: "..#WLL#W#W##W#W#D#..", 7: "..#WLL##W####W##D#..", 8: "..#WLL#W#W##W#W#D#.."})
CG = new(); P(CG, CX_, 0, 0)
bd1 = new(); P(bd1, CX_, 2, 3); P(bd1, "W#\n#W\nW#\n#W\nW#\n#W", 12, 14); P(bd1, "W.L\n.W.", 1, 4); P(bd1, "L\n.\nW", 22, 6)
bd2 = new(); P(bd2, shear(half(CG, 0, 0, 10, 18), -.15), -1, 3); P(bd2, shear(half(CG, 10, 0, 20, 18), .15), 11, 3); P(bd2, "W.L\n.W.\nL.W\n.W.\nW.L", 10, 9)
bd3 = new(); P(bd3, S("\n....######......\n..##WWLLGG##....\n.#WWL######D#...\n#WLL#W#..#W#D#..\n#LLGG######DDD#.\n#LGGGDDDDDDDDDD#\n.##############.", 16), 4, 16); P(bd3, "W..L\n..W.\nL..W\n.W..", 9, 8)
bd4 = new(); P(bd4, S("\n.....#####........\n..###WLLGG###.....\n##WLLGG##GDDD##...\n#LLGGDDDDDDDDDD##.\n.################.", 18), 3, 19); P(bd4, ".G.\nG..\n.G.\n..L", 11, 12)
# ---------------- PRİZMA ---------------- kesme taş: dört yüzü farklı tonda, ortada tek göz, çevresinde iki kırık parça
def gem(hw=10, hh=14, eye=1, bright=0, ph=0, cx=16, cy=16, ex=0):
    q = new(32, 32)
    ins = lambda x, y: abs(x + .5 - cx) / hw + abs(y + .5 - cy) / hh <= 1
    for y in range(32):
        for x in range(32):
            if not ins(x, y): continue
            dx, dy = x + .5 - cx, y + .5 - cy; d = abs(dx) / hw + abs(dy) / hh; l, t = dx < 0, dy < 0
            if not all(ins(x + u, y + v) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))): c = '#'
            elif d > .62: c = ('W' if l else 'L') if t else ('G' if l else 'D')
            else: c = ('L' if l else 'G') if t else ('W' if l else 'L') if ph == 0 else ('L' if l else 'W')
            if bright and c != '#': c = {'D': 'G', 'G': 'L', 'L': 'W', 'W': 'W'}[c] if bright == 1 else 'W'
            q[y][x] = c
    for i in range(1, 6): # köşe ışıltısı
        if q[cy - hh + 2 + i][cx - 1] != '.': q[cy - hh + 2 + i][cx - 1] = 'W'
    E = {1: "\n..#######..\n.##GWWWG##.\n##GWW#WWG##\n#GWW###WWG#\n##GWW#WWG##\n.##GWWWG##.\n..#######..", 2: "\n..#######..\n.#########.\n##WWWWWWW##\n#WWW###WWW#\n##WWWWWWW##\n.#########.\n..#######..", 3: "\n..#######..\n.##W###W##.\n###W#W#W###\n#####W#####\n###W#W#W###\n.##W###W##.\n..#######.."}
    if eye: P(q, E[eye], cx - 5 + ex, cy - 4)
    return q
SHD = "\n..#..\n.#W#.\n#WLG#\n#LGD#\n.#D#.\n..#.."
def prism(k=0, **a):
    q = gem(**a); s = [((1, 9), (26, 18)), ((3, 20), (24, 4)), ((25, 22), (2, 5))][k]
    for x, y in s: P(q, SHD, x, y)
    return q
p_a, p_b = prism(0), prism(1, hw=8, ph=1, ex=1)
p_w1, p_w2 = prism(0, bright=1, eye=2), prism(2, bright=2, eye=2)
g0 = gem(eye=3)
pd1 = prism(0, eye=3); P(pd1, "#\n.#\n#\n.#\n.#\n#", 15, 3); P(pd1, "#.\n.#\n#.\n.#\n#.\n#.", 16, 21); P(pd1, "W.\n.W", 6, 6); P(pd1, "W.\n.W", 24, 24)
pd2 = new(32, 32); P(pd2, half(g0, 5, 0, 16, 15), 2, -1); P(pd2, half(g0, 16, 0, 27, 15), 17, 0); P(pd2, half(g0, 5, 17, 16, 32), 1, 18); P(pd2, half(g0, 16, 17, 27, 32), 17, 18); P(pd2, "W.W.W\n.WWW.\nWWWWW\n.WWW.\nW.W.W", 14, 14)
pd3 = new(32, 32); P(pd3, cw(half(g0, 5, 2, 16, 15)), 0, 11); P(pd3, ccw(half(g0, 16, 2, 27, 15)), 17, 12); P(pd3, half(g0, 5, 19, 16, 30), 2, 20); P(pd3, half(g0, 16, 19, 27, 30), 18, 20); P(pd3, "W..L\n.W..\n..W.\nL..W", 14, 6)
pd4 = new(32, 32); P(pd4, cw(half(g0, 5, 6, 16, 15)), 1, 20); P(pd4, half(g0, 16, 22, 27, 30), 11, 22); P(pd4, SHD, 23, 25); P(pd4, SHD, 20, 19); P(pd4, "W.\n.L\nW.", 15, 12); P(pd4, "W", 26, 18)
# ---------------- RENK KALKANCISI ---------------- tepesindeki halka dört tonda (dört rengi tutar), gövdesi ekran yüzlü ağır zırh
RB_ = S("""
..##################..
.#WWWWWWWWWWWLLLLLGG#.
#WWLLLLLLLLLLLLLGGGDD#
#WL################GD#
#WL#DW##########W##GD#
#WL##WWW######WWW##GD#
#LL###WWWW##WWWW###GD#
#LL################GD#
#LG####WWWWWWWW####GD#
#LGG##############DDD#
#GGGDDDDDDDDDDDDDDDDD#
.####################.
..#WLLG#WLLG#LGGD#D#..
..#GGDD#GGDD#GDDD#D#..
..##################..""", 22)
FIN_ = "\n.###.\n#WLG#\n#LGD#\n#LGD#\n#GDD#\n.###."
def ring(q, cx, cy, r, rot=0, lit=0):
    for y in range(32):
        for x in range(32):
            dx, dy = x + .5 - cx, y + .5 - cy; d = math.hypot(dx, dy)
            if r - 3.6 < d <= r:
                k = (int((math.atan2(dy, dx) + math.pi) / (math.pi / 2)) + rot) % 4; e = d > r - 1 or d < r - 2.6
                q[y][x] = '#' if e else 'W' if lit else 'WLGD'[k]
    return q
def cwd(dy=0, rot=0, lit=0, l=0, r=0, body=RB_, f=0):
    q = new(32, 32); ring(q, 16, 7 + dy, 7, rot, lit); P(q, "\n#WG#\n#LD#", 14, 13 + dy)
    if lit: P(q, ".WW.\nWWWW\nWWWW\n.WW.", 14, 5 + dy)
    F_ = "\n#WLLG#\n#LGGD#\n.####."; P(q, F_, 8, 29 - l); P(q, F_, 18, 29 - r)
    P(q, FIN_, 1, 18 + dy - f); P(q, FIN_, 26, 18 + dy - f); P(q, body, 5, 15 + dy); return q
k_i, k_w = cwd(), cwd(-1, 1, l=1)
k_c1 = cwd(0, 2, f=2); P(k_c1, "W.L\n.W.", 4, 3); P(k_c1, "L.W\n.W.", 25, 3)
k_c2 = cwd(0, 3, 1, f=4); P(k_c2, "W\n.W\n.W\n.W\nW", 5, 4); P(k_c2, ".W\nW.\nW.\nW.\n.W", 25, 4); P(k_c2, "L\n.L\n.L\n.L\nL", 2, 4); P(k_c2, ".L\nL.\nL.\nL.\n.L", 28, 4)
KX = sub(RB_, {4: "#WL##W#W######W#W##GD#", 5: "#WL###W########W###GD#", 6: "#LL##W#W######W#W##GD#", 8: "#LG###W#WW#WW#W####GD#"})
KG = new(32, 32); P(KG, KX, 0, 0); RG = ring(new(32, 32), 7, 7, 7)
kd1 = cwd(0, 1, body=KX); P(kd1, ",,\n,,\n,,\n,,", 15, 0); P(kd1, "W.W\n.W.", 14, 1); P(kd1, "W.\n.W", 2, 13)
kd2 = new(32, 32); P(kd2, half(RG, 0, 0, 7, 14), 3, 0); P(kd2, half(RG, 7, 0, 14, 14), 20, 1); P(kd2, KX, 5, 15); P(kd2, FIN_, 0, 22); P(kd2, FIN_, 27, 21); P(kd2, "W.L.W\n.WWW.\nLW.WL", 14, 11)
kd3 = new(32, 32); P(kd3, half(KG, 0, 0, 11, 13), 1, 17); P(kd3, half(KG, 11, 0, 22, 13), 18, 17); P(kd3, cw(half(RG, 0, 0, 7, 14)), 0, 8); P(kd3, cw(half(RG, 7, 0, 14, 14)), 16, 9); P(kd3, "W..L\n.W..\nL.W.\n..W.\n.W.L", 14, 18)
kd4 = new(32, 32); P(kd4, half(KG, 0, 4, 22, 11), 4, 23); P(kd4, half(RG, 0, 7, 14, 14), 0, 19); P(kd4, FIN_, 27, 26); P(kd4, ".G.\nG..\n.G.\n..L\n.G.", 17, 14)
# ---------------- YAVRU ve SÜRÜ ----------------
MB = S("\n...####.....\n..#WWLG#....\n.#WWLLGG#...\n.#########..\n.#L#W##W##..\n.#L#W##W##..\n.##GGGGD##..\n#L#WLLGD#L#.\n#G#LGGDD#G#.\n.##GGDDD##..\n..#LG#GD#...\n..##..##....", 12)
m_i = P(new(12, 12), MB, 0, 0)
m_f = P(new(12, 12), sub(MB, {10: "..#LG###....", 11: "...##.......", 7: ".##WLLGD#L#.", 8: "#G#LGGDD##..", 9: "###GGDDD#G#."}), 0, 0)
m_1 = P(new(12, 12), S("\n..#WWLG#..W.\n.#WWLLGG#...\n.#########..\nW..W.L......\n..W.W..W....\n.#W##W###...\n.##W##W##...\n#L#WL#GD#L#.\n###LG.DD###.\n..#GG#DD#...\n.#LG#.#GD#..\n.###...###..", 12), 0, 0)
m_2 = P(new(12, 12), S("\n............\n............\n.....G......\n....G.......\n.....L......\n............\n............\n...####.....\n..#WWLG#.#..\n.#WLLLGG#L#.\n.####LGDDDD#\n..#########.", 12), 0, 0)
SW = S("\n.#######..\n#WWWLWLG#.\n#WDWLLGL#.\n#LW###WG#.\n#WL#W#GD#.\n#LG###LD#.\n#GLWGDGD#.\n.#GDGDD##.\n..#####.#.\n.........#", 10)
s_1 = P(new(10, 10), SW, 0, 0)
s_2 = P(new(10, 10), S("\n#.........\n.#.#####..\n.##WLWWLG#\n.#LWWDLLD#\n.#WW###GG#\n.#LW#W#LD#\n.#WG###GD#\n.#LGWDGDD#\n..#GDDGD#.\n...#####..", 10), 0, 0)
s_3 = P(new(10, 10), S("\n##...W.##.\n#WW#..#LG#\n#WL#.W.#G#\n.##.W.W##.\n.W.W#W....\n...W.W.W..\n.##.W..##.\n#LG#..#GD#\n#G#..W.#D#\n.#.W....#.", 10), 0, 0)
s_4 = P(new(10, 10), S("\n..........\n....L.....\n..........\n..W....G..\n..........\n.....L....\n..........\n.##....#..\n#LG#.##G#.\n####.####.", 10), 0, 0)
if __name__ == '__main__':
    f = lambda g: [''.join(x) for x in g]
    B, Pz, K, M, W_ = loadn('Blinker', 24, 24), loadn('Prism', 32, 32), loadn('ColorWarden', 32, 32), loadn('Minion', 12, 12), loadn('Swarm', 10, 10)
    D = lambda o, i0, d: [(f'Ölüm {i+1}', o[i0 + i], d[i]) for i in range(len(d))]
    J = [('Işınlanan', 'n', [('Süzülme 1', B[0], b_i), ('Süzülme 2', B[1], b_f), ('Kaybolma 1', B[2], b1_), ('Kaybolma 2', B[3], b2_), ('Kaybolma 3', B[4], b3_)] + D(B, 16, [bd1, bd2, bd3, bd4])),
         ('Prizma', 'g', [('Dönme 1', Pz[0], p_a), ('Dönme 2', Pz[1], p_b), ('Uyarı 1', Pz[17], p_w1), ('Uyarı 2', Pz[18], p_w2)] + D(Pz, 13, [pd1, pd2, pd3, pd4])),
         ('Renk Kalkancısı', 'y', [('Duruş', K[0], k_i), ('Yürüyüş', K[1], k_w), ('Güç 1', K[17], k_c1), ('Güç 2', K[18], k_c2)] + D(K, 13, [kd1, kd2, kd3, kd4])),
         ('Yavru', 'a', [('Duruş', M[0], m_i), ('Yürüyüş', M[1], m_f)] + D(M, 12, [m_1, m_2])),
         ('Sürü', 'a', [('Uçuş 1', W_[0], s_1), ('Uçuş 2', W_[1], s_2)] + D(W_, 2, [s_3, s_4]))]
    json.dump([{'t': t, 'c': k, 'f': [[n, f(a), f(b)] for n, a, b in fr]} for t, k, fr in J], open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
