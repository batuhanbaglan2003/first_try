# Dört düşmanın oyundaki bütün kareleri. python four_full.py <dump klasörü> <önizleme.json> <export.lua>
import sys, json
LUA = sys.argv.pop()
import four as F
from four import *
g24 = lambda *a: new()
# ---- Dalıcı (10 kare)
i2 = dasher(2, eye="\n#WWW#\nWWWW#\nWWW##\n#####"); P(i2, "G\n.\nL", 0, 11)
dh = dasher(1, -1, 0, eye="\n#W#W#\n##W##\n#W#W#\n#####"); P(dh, "W.\n.W\nW.", 21, 4)
DASHER = [d_idle, i2, d_dash, dh, *dasher_death, d_w1, d_w2]
# ---- Patlayan (24 + 4 ölüm)
def exp(r, cy, mood, fuse, feet, view):
    q = exploder(r, cy, mood, fuse, feet, back=view == 'up')
    if view == 'down': # yüzü ortala: ekranı silip yeniden koy
        b = round(cy + r * .38); f = {'calm': ["########", "##W##W##", "##W##W##", "########"], 'mad': ["#########", "##W###W##", "###W#W###", "#########"], 'panic': ["#########", "##WW#WW##", "##WW#WW##", "####W####", "#########"], 'x': ["#########", "##W#W#W##", "###W#W###", "#########"]}[mood]
        y0 = b - len(f) - 1
        base = ball(new(), 12, cy, r)
        for y in range(y0 - 1, b):
            for x in range(24):
                if base[y][x] != '.': q[y][x] = base[y][x]
        P(q, f, 8, y0)
    return q
C2 = [(6, 9), (7, 10), (6, 11), (18, 8), (17, 9), (18, 10)]; C3 = [(4, 9), (5, 10), (4, 11), (5, 12), (19, 7), (18, 8), (19, 9), (18, 10), (8, 4), (9, 5), (8, 6)]
def exp_dir(v):
    w = [exp(8, 13, 'calm', F1, 0, v), exp(8, 12.5, 'calm', F2, 1, v), exp(8, 13, 'calm', F1, 0, v), exp(8, 12.5, 'calm', F2, 3, v)]
    s = [exp(8.6, 13.6, 'mad', F2, 0, v), exp(9.6, 13.4, 'mad', F3, 0, v), exp(10.8, 13, 'panic', F4, None, v)]
    dark(s[1], C2); dark(s[2], C3); return w, s
hitx = [exp(8.6, 13.6, 'x', F2, 0, v) for v in ('side', 'down', 'up')]
(ws, ss), (wd, sd), (wu, su) = exp_dir('side'), exp_dir('down'), exp_dir('up')
EXPLODER = ws + ss + wd + sd + wu + su + hitx + exploder_death
# ---- Bölünen (27)
def R(t, *ab):
    for a, b in ab: assert t.count(a) == 1, a; t = t.replace(a, b)
    return t
LS = R(LH, ('#WL##WW##', '#WL###WW#'), ('#WL##WW#W', '#WL###WWW')); RS = R(RH, ('##WWW#GD#', '###WW#GD#'), ('W##W##GD#', 'W###W#GD#'))
def rows(t, i, new_): a = art(t); a[i:i + len(new_)] = new_; return '\n'.join(a)
LB = rows(LH, 3, ["#WLGGGGG#", "#WLG####W", "#WLGGGGG#", "#WLG####W", "#WLGGGGG#"]); RB = rows(RH, 3, ["#GGGGGGD#", "W####GGD#", "#GGGGGGD#", "W####GGD#", "#GGGGGGD#"])
def swalk(l, r): return [splitter(lh=l, rh=r), splitter(0, -1, 0, 1, 0, lh=l, rh=r), splitter(lh=l, rh=r), splitter(0, 0, -1, 0, 1, lh=l, rh=r)]
HS = "W#\n#W\nW#\n.W\nW.\n#W\nW#\n.W\nW.\n#W\nW#\n.W\nW."
shit = lambda l, r: splitter(1, 1, 1, seam=HS, lh=l, rh=r)
SPLITTER = swalk(LS, RS) + swalk(LH, RH) + swalk(LB, RB) + [shit(XL, XR)] + splitter_death + [shit(XL, XR)] + splitter_death + [shit(LB, RB)] + splitter_death
# ---- Kalkanlı (30, 32x32): 44x36 tuvalden kırpılır
HELM_F = """
...########...
..#WWWWWLLG#..
.#WWWWWLLLGG#.
.#WWLLLLLLGG#.
#DDDDDDDDDDDD#
#L##########D#
#L#WWW##WWW#D#
#LG#WW##WW#GD#
#LLGG####GGDD#
.#LLGG##GGDD#.
.#GGDD##DDDD#.
..##########.."""
HELM_B = """
...########...
..#WWW##LLG#..
.#WWW#LG#LGG#.
.#WWL#LG#LGG#.
#DDDD#GG#DDDD#
#WLL#LGGD#GGD#
#WLL#GGDD#GGD#
#WLGG#GD#GGGD#
#LLGGG##GGGDD#
.#LGGGGGGGDD#.
.#GGDDDDDDDD#.
..##########.."""
TORSO_B = """
.##############.
#WLLLLGGLLLGGGD#
#WLGGGDDGGGGGDD#
#LG#DDDDDDDD#GD#
.##D#LGGGGD#DD#.
..#D#GGDDDD#D#..
..#DD######DD#..
..#GGDDDDDDGG#..
..#GG#DDDD#GG#.."""
PL_F = "\n..####..\n.#WWLG#.\n#WLLGGD#\n#LG##GD#"
HXF = R(HELM_F, ('#L#WWW##WWW#D#', '#L#W#W##W#W#D#'), ('#LG#WW##WW#GD#', '#LG##W##W##GD#'))
def sh32(view, dy=0, lf=0, rf=0, hx=0, hy=0, al=(0, 0), ar=(0, 0), k=0, hurt=False):
    q = new(44, 36); y = 2
    P(q, BOOT, 9 - k, 26 + y - lf); P(q, BOOT_R, 17 + k, 26 + y - rf)
    P(q, TORSO_B if view == 'up' else TORSO, 8, 17 + y + dy)
    H = {'side': HX if hurt else HELM, 'down': HXF if hurt else HELM_F, 'up': HELM_B}[view]
    if view == 'side': P(q, PLUME, 4 + hx, 1 + y + dy + hy)
    else: P(q, PL_F, 12 + hx, 1 + y + dy + hy)
    P(q, H, 9 + hx, 5 + y + dy + hy)
    P(q, PAUL_R, 21 + ar[0], 17 + y + dy + ar[1]); P(q, PAUL, 3 + al[0], 17 + y + dy + al[1])
    return crop(q)
def crop(q): return [r[:32] for r in q[3:35]]
def swk(v): return [sh32(v, 1, 0, 0), sh32(v, 0, 1, 0, ar=(0, 1)), sh32(v, 1, 0, 0), sh32(v, 0, 0, 1, al=(0, 1))]
block = [sh32('side', 3, hx=3, ar=(3, -2), k=2), sh32('down', 3, hy=1, al=(3, 1), ar=(-3, 1), k=2), sh32('up', 3, hy=1, al=(2, -3), ar=(-2, -3), k=2)]
hits = [sh32('side', 2, hx=-2, hy=0, al=(-2, -1), ar=(2, -2), k=1, hurt=True), sh32('down', 2, al=(-2, -1), ar=(2, -1), k=1, hurt=True), sh32('up', 2, al=(-2, -1), ar=(2, -1), k=1)]
b1 = new(44, 36); P(b1, BOOT, 7, 28); P(b1, BOOT_R, 19, 28); P(b1, TORSO, 8, 19); P(b1, PLUME, 1, 3); P(b1, HX, 6, 5); P(b1, PAUL, 0, 15); P(b1, PAUL_R, 24, 14); P(b1, "W..W..L.W\n.W.WL..W.", 11, 17)
b2 = new(44, 36); P(b2, BOOT, 9, 28); P(b2, BOOT_R, 17, 28); P(b2, TORSO, 8, 22); P(b2, "#......#\n.#D#D##.", 12, 21); P(b2, PAUL, -1, 21); P(b2, PAUL_R, 24, 22); P(b2, ccw(HX), 14, 3); P(b2, "W...L\n.W.W.\nL.WW.\n..W.L", 13, 17); P(b2, PLUME, 2, 8)
b3 = new(44, 36); P(b3, "\n...##########...\n.##WWLD##DLGG##.\n#WLLGD#WG#DGGDD#\n#LGGDDDDDDDDGGD#\n#GGDD#LGGD#DDDD#\n.##############.", 5, 29); P(b3, PAUL, -1, 26); P(b3, HX, 18, 17); P(b3, "W..L\n..W.\nL...", 11, 23); P(b3, PLUME, 1, 15)
b4 = new(44, 36); P(b4, "\n....########....\n.###WWLDDLGG###.\n#WLLGDDDDDDGGDD#\n#GGDDDDDDDDDDDD#\n.##############.", 4, 30); P(b4, PLUME, 5, 18); P(b4, HX, 10, 21); P(b4, "\n.######.\n#WWWLLG#\n#LGGGDD#\n.######.", 23, 31); P(b4, "..G\n.G.\n..L", 27, 24)
sd4 = [crop(b) for b in (b1, b2, b3, b4)]
SHIELDER = swk('side') + swk('down') + swk('up') + [hits[0]] + sd4 + [block[0], hits[1]] + sd4 + [block[1], hits[2]] + sd4 + [block[2]]
ALL = {'Dasher': DASHER, 'Exploder': EXPLODER, 'Splitter': SPLITTER, 'Shielder': SHIELDER}
assert [len(v) for v in ALL.values()] == [10, 28, 27, 30], [len(v) for v in ALL.values()]
f = lambda g: [''.join(r) for r in g]
UNIQ = {'Dasher': range(10), 'Exploder': [0, 1, 7, 8, 13, 14, 20, 21, 22, 23], 'Splitter': [0, 1, 4, 7, 8, 9, 12, 17, 22, 15], 'Shielder': [0, 1, 4, 8, 12, 17, 18, 23, 24, 29, 13, 14, 15, 16]}
json.dump([[n, [[i, f(ALL[n][i])] for i in u]] for n, u in UNIQ.items()], open(OUT, 'w'))
s = lambda g: '"' + ''.join(''.join(r) for r in g) + '"'
open(LUA, 'w').write('local F={' + ','.join(f'{n}={{' + ','.join(s(g) for g in v) + '}' for n, v in ALL.items()) + '}\n' + '''local pc=app.pixelColor
local V={["#"]=pc.rgba(20,22,31,255),W=pc.rgba(242,242,242,255),L=pc.rgba(201,204,217,255),G=pc.rgba(138,143,168,255),D=pc.rgba(74,79,110,255)}
for _,name in ipairs{"Dasher","Exploder","Splitter","Shielder"} do local fr=F[name]
  local sp=app.open(app.params.dir.."/"..name..".aseprite") local w,h,n=sp.width,sp.height,#sp.frames
  assert(#fr[1]==w*h) assert(#fr==n or name=="Exploder" and n==24)
  local body for _,l in ipairs(sp.layers) do if l.name=="Body" then body=l end end
  local ends={} for k,t in ipairs(sp.tags) do ends[k]=t.toFrame.frameNumber end
  while #sp.frames<#fr do local x=sp:newEmptyFrame(#sp.frames+1) x.duration=0.12 end
  for k,t in ipairs(sp.tags) do t.toFrame=sp.frames[ends[k]] end -- yeni kare son etiketi uzatmasın
  if #fr>n then local t=sp:newTag(n+1,#fr) t.name="death" end
  for i,s in ipairs(fr) do local im=Image(w,h)
    for k=1,w*h do local c=V[s:sub(k,k)] if c then im:drawPixel((k-1)%w,(k-1)//w,c) end end
    local old=body:cel(i) if old then sp:deleteCel(old) end sp:newCel(body,i,im,Point(0,0)) end
  sp:saveAs(sp.filename) local r=name.." "..#sp.frames.." kare:" for _,t in ipairs(sp.tags) do r=r.." "..t.name.."="..(t.fromFrame.frameNumber-1).."-"..(t.toFrame.frameNumber-1) end print(r) sp:close()
end
''')
