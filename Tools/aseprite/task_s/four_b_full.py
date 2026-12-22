# Çağıran, Bukalemun, Yörüngeci, Kazıcı'nın oyundaki bütün kareleri. python four_b_full.py <dump klasörü> <önizleme.json> <export.lua>
import sys, json
LUA = sys.argv.pop()
from four_b import *
# ---- Çağıran (27): önden düz televizyon, arkadan havalandırmalı kapak
def fr(rows): return {3 + i: "#W#" + r + "#D#" for i, r in enumerate(S(rows, 14))}
TVF = S("""
.##################.
#WWWWWWWWWWWWWWLLLG#
#WL##############GD#
#W#DWW######WW##D#D#
#W###WWWW##WWWW##GD#
#W####WWW##WWW###GD#
#W###############GD#
#W####WWWWWWWW###GD#
#L###############GD#
#L###############GD#
#LL##############GD#
#LGDGDGDGDGG#W#WDDD#
#GGDDDDDDDDDDDDDDDD#
.##################.""", 20)
SNF = fr("\n#W#DWL#D#WDL#W\n#DL#W#DWL#DW#D\n#LD#DW#L#WD##L\n##WLD#WD#LWD#W\n#D#WL#D#WL#L#D\n#WD#LDW#DL#W#L\n##LDW#LDW##D#W")
RGF = fr("\n###LWWWWWWL###\n##WW#DDDD#WW##\n#LW#D#WW#D#WL#\n#LW#DWWWWD#WL#\n#LW#D#WW#D#WL#\n##WW#DDDD#WW##\n###LWWWWWWL###")
DDF = fr("\n#DD#W####W####\n#D#W#W##W#W###\n##W#W####W##W#\n###W##W##W#W##\n#W#WW######WW#\n#####W#WWW#W##\n####W###W##W##")
TVB = S("""
.##################.
#WWWWWWWWWWWWWWLLLG#
#WLLLLLLLLLLLLLLGGD#
#WL#GGGGGGGGGGGG#GD#
#WL#G##########D#GD#
#WL#GGGGGGGGGGDD#GD#
#LL#G##########D#GD#
#LL#GGGG#WL#GGDD#GD#
#LL#GGGG#GD#GDDD#GD#
#LL#DDDDD##DDDDD#GD#
#LL##############GD#
#LGGGGGGGGGGGGGGGDD#
#GGDDDDDDDDDDDDDDDD#
.##################.""", 20)
VENT = {4: "#WL#GWWWWWWWWWWD#GD#", 6: "#LL#GWWWWWWWWWWD#GD#"}; VENT2 = {4: "#WL#WLWLWLWLWLWD#GD#", 6: "#LL#WWLWLWLWLWLD#GD#"}
def sm(tv, snow, ring):
    a, b = summoner(tv=tv), summoner(-1, tv, l=1); c = summoner(-1, sub(tv, snow)); P(c, "W..W\n.WW.", 10, 3)
    d = summoner(0, sub(tv, ring)); P(d, "W....W\n.WWWW.\n......\n.W..W.\n..WW..", 9, 0); return [a, b, c, d]
def shit(tv, x): return summoner(1, sub(tv, x), 2, (-1, 0), (1, 0))
SUM = [u_idle, u_w, u_c1, u_c2] + sm(TVF, SNF, RGF) + sm(TVB, VENT, VENT2) + [shit(TV, DEAD)] + summoner_death + [shit(TVF, DDF)] + summoner_death + [shit(TVB, VENT2)] + summoner_death
# ---- Bukalemun (33)
HF = S("""
...########...
..#WWWWWLLL#..
.#WWWLLLLLGG#.
#WWLLLLLLLGGD#
#L############
#L#WWWWDDDD#D#
#L#W##WDWWD#D#
#L#W##WDWWD#D#
#G#WWWWDDDD#D#
#G#LWWLDDDG#D#
.#G#LWLDDD#D#.
..##########..""", 14)
F_SW = {5: "#L#DDDDWWWW#D#", 6: "#L#DWWDW##W#D#", 7: "#L#DWWDW##W#D#", 8: "#G#DDDDWWWW#D#", 9: "#G#GDDDLWWL#D#", 10: ".#G#DDDLWL#D#."}
F_MX = {5: "#L#WDWDWDWD#D#", 6: "#L#DWWWWWDW#D#", 7: "#L#WWDWDWWD#D#", 8: "#G#DWWWWWDW#D#", 9: "#G#WDWDWDWD#D#", 10: ".#G#WDWDWD#D#."}
F_XX = {5: "#L#WWWWDDWD#D#", 6: "#L#W#W##D#D#D#", 7: "#L#WW#W#WWD#D#", 8: "#G#W#W#DW#W#D#"}
HB = S("""
...########...
..#WWWW#LLG#..
.#WWWL##GGGG#.
#WWLLL##GGGDD#
#WLLLL##GGGDD#
#WLLLL##GGGDD#
#WLLLL##GGDDD#
#LLLLL##GGDDD#
#LLLLG##GGDDD#
#LLGGG##DDDDD#
.#LGGG##DDDD#.
..##########..""", 14)
flip = lambda i: HB[i][:7][:1] + HB[i]
B_SW = {4: "#DGGGG##LLLLW#", 5: "#DGGGG##LLLLW#", 6: "#DGGGG##LLLLW#", 7: "#DDGGG##LLLLL#", 8: "#DDGGG##GLLLL#", 9: "#DDDDD##GGGLL#"}
B_MX = {k: "#" + "WDWDWD"[k % 2:] + "W" * (k % 2) + "WDWDWD"[k % 2:] + "D" * (k % 2) + "#" for k in range(4, 9)}
CB = S("""
..##########..
.#WWLLLLLGGD#.
.#WL######GD#.
.#LL#LGGD#GD#.
.#LG#GDDD#DD#.
.#GGGDDDDDDD#.
..##########..""", 14)
def cset(h, c, sw, mx, xx, csw):
    w = [cham(h=h, c=c), cham(-1, 1, 0, h, c), cham(h=h, c=c), cham(-1, 0, 1, h, c)]
    s1 = cham(1, h=sub(h, mx), c=c, a=1); P(s1, "W.\n.L\nW.\n..\n.W\nL.", 1, 4); P(s1, ".W\nL.\n.W\n..\nW.\n.L", 21, 4)
    s2 = cham(-1, h=sub(h, sw), c=sub(c, csw), a=1); P(s2, "W\n.\nL", 1, 7); P(s2, "W\n.\nL", 22, 5)
    return w, [cham(1, h=sub(h, xx), c=c, a=1, hd=(-1, 1))], [s1, s2]
a, b, d = (cset(HOOD, CHEST, SWAP, MIX, XX, CSWAP), cset(HF, CHEST, F_SW, F_MX, F_XX, CSWAP), cset(HB, CB, B_SW, B_MX, {}, {}))
CHAM = a[0] + b[0] + d[0] + a[1] + cham_death + a[2] + b[1] + cham_death + b[2] + d[1] + cham_death + d[2]
# ---- Yörüngeci (9): silah ayrı katman
GUN2 = S("\n.########.\n#WLLG#WLL#\n#LGGD#LLG#\n#GGDD#GGD#\n.########.", 10)
ORB = [orb(-1, gun=False), orb(0, sub(SAUCER, OFF), 1, gun=False), orb(1, OX, 1, gun=False), orb(0, OX, 1, gun=False), q2, q3, q4, orb(-1, sub(SAUCER, OFF), 0, gun=False), orb(-1, sub(SAUCER, ON), 1, gun=False)]
P(ORB[3], "W.L\n.W.", 3, 4); P(ORB[3], "W..\n.WL", 19, 3)
OGUN = P(new(), GUN2, 11, 10)
# ---- Kazıcı (33): önden iki palet arasında yüz, arkadan mayın kapağı
CF = S("""
.##############.
#WWWWWWWWLLLLLG#
#WLLLLLLLLLLLGD#
#W############D#
#W#WW######WW#D#
#W##WWW##WWW##D#
#L###WW##WW###D#
#L############D#
#L###WWWWWW###D#
#L############D#
#GGGDDDDDDDDDDD#
#WL#WD#WD#WD#GD#
.##############.""", 16)
CX = {4: "#W##W##W#W####D#", 5: "#W###W#W#W#W##D#", 6: "#L##W#W###W###D#", 7: "#L###W##W#W###D#", 8: "#L####WW#WW###D#"}
CBK = sub(CF, {i: "#WLLLLLLLLLLGGD#" for i in range(3, 7)} | {i: "#LLLLLLLLLGGGDD#" for i in range(7, 10)})
RB = S("\n.########.\n#WWLLLGGD#\n#L######D#\n#L##WG##D#\n#L#WLGD#D#\n#G##GD##D#\n#G######D#\n#W#WW#WW##\n##########", 10)
RBO = S("\n.########.\n#WWLLLGGD#\n#LWWWWWWD#\n#LWLLLLWD#\n#LWLLLLWD#\n#GWWWWWWD#\n#G######D#\n#W#WW#WW##\n##########", 10)
# önden palet: dolu blok, yalnızca ince diş çizgileri (çizgili hâli bacağa benziyordu); gövdenin altı kapalı
T1 = "\n.####.\n#WLLG#\n#WLLG#\n#WLGG#\n#GDDD#\n#WLGG#\n#LLGG#\n#LGGD#\n#DDDD#\n#GGDD#\n.####."
T2 = "\n.####.\n#WLLG#\n#GDDD#\n#WLGG#\n#WLGG#\n#LLGG#\n#DDDD#\n#LGGD#\n#GGDD#\n#GGDD#\n.####."
BELLY = ["############", "#GGGGGGGDDD#", "#GDDDDDDDDD#", "#D########D#", "#DDDDDDDDDD#", "############"]
def mf(dy=0, t=T1, cab=CF, lamp=LAMP, rack=None):
    q = new(); P(q, t, 1, 13); P(q, t, 17, 13); P(q, BELLY, 6, 17); P(q, lamp, 9, 3 + dy); P(q, cab, 4, 6 + dy)
    if rack: P(q, rack, 7, 9 + dy)
    return q
def mw(cab, rack=None): return [mf(0, T1, cab, rack=rack), mf(-1, T2, cab, rack=rack), mf(0, T1, cab, rack=rack), mf(-1, T2, cab, rack=rack)]
md1 = mf(1, T1, CF, LAMP_ON); P(md1, "W.\n.W", 5, 2); P(md1, ".W\nW.", 17, 2); md2 = mf(-1, T2, CF, LAMP_ON)
mu1 = mf(1, T1, CBK, LAMP_ON, RBO); P(mu1, "W.\n.W", 5, 2); P(mu1, ".W\nW.", 17, 2); mu2 = mf(-1, T2, CBK, LAMP_ON, RBO); P(mu2, MINE, 9, 18)
hs = miner(0, TREAD, RACK, LAMP, MX, 0); P(hs, "W.\n.W", 3, 5)
MIN = [m_idle, m_w, miner(0, TREAD), miner(-1, TREAD2)] + mw(CF) + mw(CBK, RB) + [hs] + miner_death + [m_d1, m_d2, mf(1, T1, sub(CF, CX))] + miner_death + [md1, md2, mf(1, T1, CBK, LAMP_ON, RB)] + miner_death + [mu1, mu2]
ALL = {'Summoner': SUM, 'Chameleon': CHAM, 'Orbiter': ORB, 'Miner': MIN}
assert [len(v) for v in ALL.values()] == [27, 33, 9, 33], [len(v) for v in ALL.values()]
f = lambda g: [''.join(r) for r in g]
UNIQ = {'Summoner': [0, 4, 5, 6, 7, 8, 9, 10, 11, 12, 17, 22], 'Chameleon': [0, 4, 5, 8, 9, 12, 19, 24, 25, 26, 31, 32], 'Orbiter': range(9), 'Miner': [0, 4, 5, 8, 9, 12, 19, 24, 25, 26, 31, 32]}
json.dump([{'t': n, 'c': c, 'f': [[str(i), None, f(ALL[n][i])] for i in UNIQ[n]]} for n, c in zip(UNIQ, 'gyna')], open(OUT, 'w'))
s = lambda g: '"' + ''.join(''.join(r) for r in g) + '"'
open(LUA, 'w').write('local F={' + ','.join(f'{n}={{' + ','.join(s(g) for g in v) + '}' for n, v in ALL.items()) + '}\nlocal GUN=' + s(OGUN) + '''
local pc=app.pixelColor
local V={["#"]=pc.rgba(20,22,31,255),W=pc.rgba(242,242,242,255),L=pc.rgba(201,204,217,255),G=pc.rgba(138,143,168,255),D=pc.rgba(74,79,110,255)}
for _,name in ipairs{"Summoner","Chameleon","Orbiter","Miner"} do local fr=F[name]
  local sp=app.open(app.params.dir.."/"..name..".aseprite") local w,h=sp.width,sp.height
  assert(#fr[1]==w*h) assert(#fr==#sp.frames,name)
  local body,gun for _,l in ipairs(sp.layers) do if l.name=="Body" then body=l elseif l.name=="Gun" then gun=l end end
  local function put(layer,i,s) local im=Image(w,h) for k=1,w*h do local c=V[s:sub(k,k)] if c then im:drawPixel((k-1)%w,(k-1)//w,c) end end
    local old=layer:cel(i) if old then sp:deleteCel(old) end sp:newCel(layer,i,im,Point(0,0)) end
  local g=0
  for i,s in ipairs(fr) do put(body,i,s) if gun and gun:cel(i) then put(gun,i,GUN) g=g+1 end end
  sp:saveAs(sp.filename) print(name.." "..#sp.frames.." kare, "..#sp.layers.." katman, silah "..g) sp:close()
end
''')
