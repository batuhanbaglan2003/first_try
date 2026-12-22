# Çağıran, Bukalemun, Yörüngeci, Kazıcı taslakları. python four_b.py <dump klasörü> <çıktı.json>
import json, re, sys
from four import DIR, OUT, NAME, new, art, P, cut, rim, cw, ccw, shear
def S(t, w):
    a = art(t)
    for r in a: assert len(r) == w, (w, len(r), r)
    return a
def load(n): # katmanları üst üste bindirir
    t = open(f'{DIR}/{n}.txt').read(); m = {a: b for a, b in re.findall(r'@(.)=(\w{6})', t)}; out = {}
    for b in re.split(r'--- ', re.sub(r'@.=.*\n', '', t))[1:]:
        h, *r = b.strip('\n').split('\n'); P(out.setdefault(int(re.match(r'f(\d+)', h)[1]), new()), [''.join(NAME.get(m.get(c, ''), c) for c in x) for x in r], 0, 0)
    return out
def sub(a, d): a = list(a); [a.__setitem__(k, v) for k, v in d.items()]; return a
def half(g, x0, y0, x1, y1): return rim(cut(g, x0, y0, x1, y1))

# ---------------- ÇAĞIRAN ---------------- eski televizyon, tepesinde çanak anten
TV = S("""
.##################.
#WWWWWWWWWWWWLLLLLG#
#WL###########LLLGD#
#W#DD##########LWGD#
#W#DWW#####WW##LGDD#
#W###WWW#WWW###L##D#
#W####WW#WW####LWGD#
#W#############LGDD#
#L###WWWWWWW###L##D#
#L#############LGGD#
#LL###########LGGGD#
#LGGDGDGDGDGDGGGGDD#
#GGDDDDDDDDDDDDDDDD#
.##################.""", 20)
def face(rows): return {3 + i: TV[3 + i][:2] + r + TV[3 + i][15:] for i, r in enumerate(S(rows, 13))}
SNOW = face("\n#W#DWL#D#WDL#\n#DL#W#DWL#DW#\n#LD#DW#L#WD##\n##WLD#WD#LWD#\n#D#WL#D#WL#L#\n#WD#LDW#DL#W#\n##LDW#LDW##D#")
RING = face("\n###LWWWWWL###\n##WW#DDD#WW##\n#LW#D#W#D#WL#\n#LW#DWWWD#WL#\n#LW#D#W#D#WL#\n##WW#DDD#WW##\n###LWWWWWL###")
DEAD = face("\n#DD#W########\n#D#W##W#W####\n##W#W##W##W##\n###W##W#W#W##\n#W#WW######W#\n#####W#WWW#W#\n####W###W####")
DISH = "\n##....\n#W#...\n#WL#..\n.#WL#.\n..#LG#\n..#GG#\n...##."
ROD = "\n....##\n...#W#\n..#LG#\n.#LG#.\n#LG#..\n#GD#..\n.##..."
FT = "\n#WLGD#\n#LGGD#\n.####."
def summoner(dy=0, tv=TV, x=2, dish=(0, 0), rod=(0, 0), l=0, r=0):
    q = new(); P(q, FT, 4, 21 - l); P(q, FT, 14, 21 - r)
    P(q, DISH, x + 3 + dish[0], 1 + dy + dish[1]); P(q, ROD, x + 11 + rod[0], 1 + dy + rod[1]); P(q, '\n######\n#WLGD#', x + 7, 6 + dy); P(q, tv, x, 8 + dy); return q
u_idle = summoner(); u_w = summoner(-1, l=1)
u_c1 = summoner(-1, sub(TV, SNOW)); P(u_c1, "W..W\n.WW.", 10, 3)
u_c2 = summoner(0, sub(TV, RING)); P(u_c2, "W....W\n.WWWW.\n......\n.W..W.\n..WW..", 9, 0)
u1 = summoner(0, sub(TV, DEAD), 2, (-1, 0), (1, 1)); P(u1, "W.L\n.W.", 10, 3); P(u1, "W\n.\nL", 0, 10)
G = new(); P(G, sub(TV, DEAD), 2, 8)
u2 = new(); P(u2, FT, 2, 21); P(u2, FT, 16, 21); P(u2, shear(half(G, 2, 8, 11, 22), -.15), -2, 6); P(u2, shear(half(G, 11, 8, 22, 22), .15), 11, 7); P(u2, "W.L\n.W.\nLW.\n.WW\nW..\n.WL\nW.W", 10, 10); P(u2, DISH, 1, 0); P(u2, ROD, 17, 0)
u3 = new(); P(u3, half(G, 2, 14, 11, 22), 0, 14); P(u3, half(G, 13, 13, 22, 22), 13, 13); P(u3, cw(DISH), 0, 6); P(u3, "W..L.\n..W..\nL...W\n.WL..\n...W.", 10, 7); P(u3, "#LG#\n####", 10, 21)
u4 = new(); P(u4, S("\n...##########.....\n.##WWLL##LLGG##...\n#WL##D##W##D#GD#..\n#LG#D##W#W###GD##.\n#GGDDDDDDDDDDDDGD#\n.################.", 18), 1, 17); P(u4, cw(DISH), 17, 17); P(u4, ".G.\nG..\n.G.\n..L", 9, 12); P(u4, "W", 5, 15)
summoner_death = [u1, u2, u3, u4]

# ---------------- BUKALEMUN ---------------- yüzü ve göğsü açık/koyu iki yarı; renk değiştirince yarılar yer değiştirir
HOOD = S("""
...########...
..#WWWWWLLL#..
.#WWWLLLLLGG#.
#WWLLLLLLLGGD#
#WL###########
#WL#WWWW#DDDD#
#WL#W##W#DWWD#
#LL#W##W#DWWD#
#LG#WWWW#DDDD#
#LG#LWWL#GDDD#
.#GG#LL##DD##.
..##########..""", 14)
SWAP = {5: "#WL#DDDD#WWWW#", 6: "#WL#DWWD#W##W#", 7: "#LL#DWWD#W##W#", 8: "#LG#DDDD#WWWW#", 9: "#LG#DDDG#LWWL#", 10: ".#GG#DD##LL##."}
MIX = {5: "#WL#WDWD#WDWD#", 6: "#WL#DWWWWWWDW#", 7: "#LL#WWDWWDWWD#", 8: "#LG#DWWWWWWDW#", 9: "#LG#WDWD#WDWD#", 10: ".#GG#WD##DW##."}
XX = {6: "#WL#W#W##D#WD#", 7: "#LL#WW#W#DW#D#", 5: "#WL#WWW##DDWD#", 8: "#LG#W#WW#D#DD#"}
CHEST = S("""
..##########..
.#WWLLLLLGGD#.
.#WL##WD##GD#.
.#LL#WWDD#GD#.
.#LGG#WD#GDD#.
.#GGGDDDDDDD#.
..##########..""", 14)
CSWAP = {2: ".#WL##DW##GD#.", 3: ".#LL#DDWW#GD#.", 4: ".#LGG#DW#GDD#."}
ARM_L = "\n.###.\n#WLG#\n#WLG#\n#LGD#\n#DDD#\n#WLG#\n.###."; ARM_R = ARM_L.replace('W', 'L')
CF_L = "\n#WLG#\n#LGGD#\n.####."; CF_R = "\n#LGD#\n#GGDD#\n.####."
def cham(dy=0, l=0, r=0, h=HOOD, c=CHEST, a=0, hd=(0, 0)):
    q = new(); P(q, CF_L, 6, 21 - l); P(q, CF_R, 13, 21 - r); P(q, ARM_L, 2 - a, 13 + dy - a); P(q, ARM_R, 17 + a, 13 + dy - a)
    P(q, c, 5, 14 + dy); P(q, h, 5 + hd[0], 2 + dy + hd[1]); return q
c_idle = cham(); c_w = cham(-1, 1, 0)
c_s1 = cham(1, h=sub(HOOD, MIX), a=1); P(c_s1, "W.\n.L\nW.\n..\n.W\nL.", 1, 4); P(c_s1, ".W\nL.\n.W\n..\nW.\n.L", 21, 4)
c_s2 = cham(-1, h=sub(HOOD, SWAP), c=sub(CHEST, CSWAP), a=1); P(c_s2, "W\n.\nL", 1, 7); P(c_s2, "W\n.\nL", 22, 5)
H = new(); P(H, sub(HOOD, XX), 0, 0); hl = half(H, 0, 0, 8, 12); hr = half(H, 8, 0, 14, 12)
c1 = cham(1, h=sub(HOOD, XX), a=1); P(c1, "W\n#\nW\n#\nW\n#\nW\n#\nW\n#", 13, 3); P(c1, "W..\n.W.\n..L", 1, 2); P(c1, "L.W\n.W.", 20, 3)
c2 = new(); P(c2, CF_L, 5, 21); P(c2, CF_R, 14, 21); P(c2, sub(CHEST, {2: ".#WL##.W##GD#.", 3: ".#LL#W.D##GD#."}), 5, 15); P(c2, ARM_L, 0, 15); P(c2, ARM_R, 19, 14); P(c2, shear(hl, -.15), 0, 0); P(c2, shear(hr, .15), 13, 0); P(c2, "W.W\n.W.\nLWL\n.W.\nW.W", 10, 8)
c3 = new(); P(c3, half([list(r) for r in CHEST], 1, 1, 13, 6), 5, 17); P(c3, ccw(hl), -1, 6); P(c3, cw(hr), 12, 8); P(c3, "\n#LG#\n####", 0, 21); P(c3, "\n#GD#\n####", 19, 21); P(c3, "W.L\n.W.\nL.W", 11, 2)
c4 = new(); P(c4, ["..########..", ".#WLLGGDDD#.", "#LGG#WD#GDD#", "############"], 6, 20); P(c4, ccw(hl)[2:], 0, 14); P(c4, cw(hr), 12, 15); P(c4, ".G\nG.\n.L", 11, 10)
cham_death = [c1, c2, c3, c4]

# ---------------- YÖRÜNGECİ ---------------- cam kubbeli daire, kenar ışıkları, altta iki itici; silah ayrı katman
SAUCER = S("""
.........######.........
.......##WWWLLL##.......
......#WWL####LGG#......
.....#WW#########GD#....
.....#WL#W#####W#GD#....
.....#LL#WWW#WWW#GD#....
..#####L#########D####..
.#WWWWW###########LLGG#.
#WWWLLLLLLLLLLLLLLLGGGD#
#WLLLLLLLLLLLLLLGGGGGDD#
#L##LL##LL##LL##GG##GDD#
#L#W#L#W#L#W#G#W#G#W#DD#
#GG#GGG#GGG#GGG#DDD#DDD#
.##GGGGGGDDDDDDDDDDDD##.
...##################...""", 24)
OFF = {11: "#L#D#L#W#L#D#G#W#G#D#DD#"}; ON = {10: "#L##WL##WL##WL##WG##WDD#", 11: "#LWWWLWWWLWWWGWWWGWWWDD#", 12: "#GGWGGGWGGGWGGGWDDDWDDD#"}
THR = "\n#LGD#\n#GDD#\n.###."
GUN = S("\n.########\n#WLLG#WWL\n#LGGD#LL#\n#GGDD#GGD\n.########", 9)
def orb(dy=0, s=SAUCER, fl=0, gx=0, gun=True):
    q = new(); P(q, THR, 5, 17 + dy); P(q, THR, 14, 17 + dy)
    P(q, ["LWL", ".W."] if fl else [".W.", "LWL", ".L."], 6, 20 + dy); P(q, [".W.", "LWL", ".L."] if fl else ["LWL", ".W."], 15, 20 + dy)
    P(q, s, 0, 3 + dy)
    if gun: P(q, GUN, 11 + gx, 10)
    return q
o_f = orb(-1); o_f2 = orb(0, sub(SAUCER, OFF), 1)
o_w1 = orb(-1, sub(SAUCER, OFF), 0, -1); P(o_w1, "W\nW\nW", 19, 11); P(o_w1, "W.\n.L\nW.", 21, 11)
o_w2 = orb(-1, sub(SAUCER, ON), 1, -2); P(o_w2, ".WW.\nWWWW\nWWWW\nWWWW\n.WW.", 18, 10)
OX = sub(SAUCER, {4: ".....#WL##W#W#W##GD#....", 5: ".....#LL###W##W##GD#....", 2: "......#WWL#W##LGG#......", 3: ".....#WW###W#W###GD#....", 11: "#L#W#L#D#L#D#G#D#G#W#DD#"})
q1 = orb(0, OX, 1, 1); P(q1, "W.L\n.W.", 3, 4); P(q1, "W..\n.WL", 19, 3)
OG = new(); P(OG, OX, 0, 0)
q2 = new(); P(q2, half(OG, 0, 6, 12, 15), -1, 9); P(q2, shear(half(OG, 12, 6, 24, 15), -.2), 11, 11); P(q2, half(OG, 5, 0, 20, 7), 4, 0); P(q2, "W\nL\n.\nW\nL\n.\nW", 11, 11); P(q2, THR, 3, 20); P(q2, "W.W\n.W.\nW.W", 19, 5)
q3 = new(); P(q3, shear(half(OG, 0, 7, 12, 15), .3), -1, 13); P(q3, shear(half(OG, 12, 7, 24, 15), -.3), 11, 13); P(q3, half(OG, 5, 0, 13, 6), 0, 4); P(q3, half(OG, 13, 0, 20, 6), 15, 2); P(q3, "W.L\n.W.\nL.W", 11, 7); P(q3, "G.\n.G", 11, 12)
q4 = new(); P(q4, half(OG, 0, 9, 12, 15), 0, 17); P(q4, half(OG, 13, 9, 24, 15), 12, 17); P(q4, half(OG, 13, 0, 20, 6), 8, 13); P(q4, ".G.\nG..\n.G.\n..L\n.G.", 12, 7)
orb_death = [q1, q2, q3, q4]

# ---------------- KAZICI ---------------- paletli zırhlı araç, arkada uyarı çizgili mayın yuvası, tepede lamba
CAB = S("""
.#############.
#WWWWWWWLLLLLG#
#WLLLLLLLLLLGD#
#WL############
#WL#DW######W##
#WL##WWW##WWW##
#LL###WW##WW###
#LL############
#LG###WWWWWW###
#LGG#########D#
#GGGDDDDDDDDDD#""", 15)
LAMP = "\n.####.\n#WLLG#\n#LGGD#\n######"; LAMP_ON = "\n.####.\n#WWWW#\n#WWWW#\n######"
RACK = S("\n.#######\n#WWLLGG#\n#W####D#\n#L#WG#D#\n#L#GD#D#\n#G####D#\n#W##W##W\n##W##W##", 8)
RACK_O = S("\n.#######\n#WWLLGG#\n######D#\nWWWW##D#\nWLGD##D#\n######D#\n#W##W##W\n##W##W##", 8)
TREAD = S("""
.####################.
#WL#LG#LG#LG#LG#LG#GD#
#L##################D#
#G#WLG##WLG##WLG##G#D#
#G#LGD##LGD##LGD##D#D#
#D##################D#
.#GD#GD#GD#GD#GD#GD##.
..##################..""", 22)
TREAD2 = sub(TREAD, {1: "#L#LG#LG#LG#LG#LG#GGD#", 3: "#G#LLW##LLW##LLW##G#D#", 4: "#G#DGL##DGL##DGL##D#D#", 6: ".##GD#GD#GD#GD#GD#GD#."})
MINE = "\n.####.\n#WLLG#\n#L##D#\n#GDDD#\n.####."
def miner(dy=0, t=TREAD, rack=RACK, lamp=LAMP, cab=CAB, x=0):
    q = new(); P(q, ['#DGD##DDGGGGDDDDGGDD#'], 1 + x, 15); P(q, rack, 1 + x, 9 + dy); P(q, lamp, 11 + x, 2 + dy); P(q, cab, 8 + x, 5 + dy); P(q, t, 1 + x, 16); return q
m_idle = miner(); m_w = miner(-1, TREAD2)
m_d1 = miner(0, TREAD, RACK_O, LAMP_ON, x=1); P(m_d1, "W.\n.W", 9, 1); P(m_d1, ".W\nW.", 19, 1)
m_d2 = miner(-1, TREAD2, RACK_O, LAMP_ON, x=1); P(m_d2, MINE, 0, 19); P(m_d2, "L\n.\nL", 1, 15)
MX = sub(CAB, {4: "#WL#W##W#######", 5: "#WL##W#W#W#W###", 6: "#LL#W#W###W####", 7: "#LL##W###W#W###", 8: "#LG###WW#WW####"})
n1 = miner(0, TREAD, RACK, LAMP_ON, MX); P(n1, "W.L\n.W.", 4, 5); P(n1, "L.W", 20, 3)
MG = new(); P(MG, MX, 0, 0); TG = new(); P(TG, TREAD, 0, 0)
n2 = new(); P(n2, half(TG, 0, 0, 11, 8), -1, 15); P(n2, half(TG, 11, 0, 22, 8), 12, 15); P(n2, shear(MX, .2), 6, 3); P(n2, RACK, -1, 7); P(n2, LAMP, 17, 0); P(n2, "W.L\n.W.\nW.W\n.W.", 10, 15)
n3 = new(); P(n3, half(TG, 0, 0, 11, 8), -1, 15); P(n3, half(TG, 11, 2, 22, 8), 12, 16); P(n3, half(MG, 0, 0, 8, 11), 1, 5); P(n3, half(MG, 8, 0, 15, 11), 14, 6); P(n3, "W..L\n.WW.\nL.W.\n..L.", 10, 4); P(n3, "W.\n.L", 11, 12)
n4 = new(); P(n4, half(TG, 0, 2, 22, 8), 0, 17); P(n4, half(MG, 0, 4, 15, 9), 6, 12); P(n4, LAMP, 0, 15); P(n4, ".G.\nG..\n.G.\n..L\n.G.", 12, 6)
miner_death = [n1, n2, n3, n4]

if __name__ == '__main__':
    o = {n: load(n) for n in ('Summoner', 'Chameleon', 'Orbiter', 'Miner')}
    D = lambda n, i0, d: [(f'Ölüm {i+1}', o[n][i0 + i], d[i]) for i in range(4)]
    s, c, r, m = (o[n] for n in o)
    J = [('Çağıran', 'g', [('Duruş', s[0], u_idle), ('Kıpırtı', s[1], u_w), ('Çağırma 1', s[2], u_c1), ('Çağırma 2', s[3], u_c2)] + D('Summoner', 13, summoner_death)),
         ('Bukalemun', 'y', [('Duruş', c[0], c_idle), ('Yürüyüş', c[1], c_w), ('Renk 1', c[17], c_s1), ('Renk 2', c[18], c_s2)] + D('Chameleon', 13, cham_death)),
         ('Yörüngeci', 'n', [('Uçuş 1', r[0], o_f), ('Uçuş 2', r[1], o_f2), ('Dolma 1', r[7], o_w1), ('Dolma 2', r[8], o_w2)] + D('Orbiter', 3, orb_death)),
         ('Kazıcı', 'a', [('Duruş', m[0], m_idle), ('Yürüyüş', m[1], m_w), ('Mayın 1', m[17], m_d1), ('Mayın 2', m[18], m_d2)] + D('Miner', 13, miner_death))]
    f = lambda g: [''.join(x) for x in g]
    json.dump([{'t': t, 'c': k, 'f': [[n, f(a), f(b)] for n, a, b in fr]} for t, k, fr in J], open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
