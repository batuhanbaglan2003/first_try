# Ana karakterin (A tasarımı) bütün kareleri + ölüm + küçük TV yüzü. python player_full.py <dump klasörü> <önizleme.json> <çıktı.lua>
from player_b import *
LUA = sys.argv[3]
NL = '\n'
def rows(t): return t.strip('\n').split('\n')
def J_(r): return '\n' + NL.join(r)
F, SD, B = rows(BA['f']), rows(BA['s']), rows(BA['b'])
HF, HS, HK = HA['f'], HA['s'], HA['b']
SWF = [rows(SC['f']), rows(SC['f'])[:4] + ["......####LWL#..", "...........#WW#.", "...........#LW#.", "............#W#.", ".............#.."], rows(SC['f'])[:4] + ["......###LWL#...", ".........#WW#...", ".........#LW#...", ".........#W#....", "..........#....."]]
SWB = [rows(SC['b']), rows(SC['b'])[:4] + ["....#WL##LW#....", "...#WW#..#WW#...", "...#LW#..#WL#...", "..#W#......#W#..", "...#........#..."], rows(SC['b'])[:4] + ["....#WL##LW#....", "....#WW##WW#....", "....#LW##WL#....", "....#W#..#W#....", ".....#....#....."]]
SWS = [rows(SC['s']), rows(SC['s'])[:3] + [".#WWL#######....", ".#WWL#..........", ".#WL#...........", ".#L#............", "..#............."]]
# ön/arka bacaklar: sol öne, geçiş, sağ öne
def step(b, k): # k: 0 sol ayak yerde, sağ kalkık; 1 tersi
    b = list(b); leg = ["....#DK##DK#....", "....#WL##WWL#...", "...#WWL#.####...", "...####........."]
    if k: leg = ["....#DK##DK#....", "...#WWL##WL#....", "...####.#WWL#...", ".........####..."]
    b[6:10] = leg
    x = (2, 3) if k == 0 else (12, 13) # öne giden kolun eli kısalır
    r = list(b[4]); r[2:4] = '..' if k == 0 else r[2:4]; r[12:14] = r[12:14] if k == 0 else '..'; b[4] = ''.join(r)
    r = list(b[3]); i = 3 if k == 0 else 12; r[i] = 'W'; b[3] = ''.join(r); return b
def fr(h, hy, b, by, sc, sy, legs=None): # gövde, sonra baş; atkı ayrı katman
    p = [(J_(b), by)] + ([(J_(legs), 24 - len(legs))] if legs else []) + [(h, hy)]
    return fig(*p), fig((J_(sc), sy))
def shiftx(g, n): return P(new(16, 24), [''.join(r) for r in g], n, 0) if n > 0 else P(new(16, 24), [''.join(r)[-n:] + '.' * -n for r in g], 0, 0)
X = {}
# bekleme: nefes alırken baş ve atkı 1 iner, ucu salınır
idle = [fr(HF, 1, F, 14, SWF[0], 13), fr(HF, 2, F, 14, SWF[1], 14), fr(HK, 1, B, 14, SWB[0], 13), fr(HK, 2, B, 14, SWB[1], 14), fr(HS, 1, SD, 14, SWS[0], 13), fr(HS, 2, SD, 14, SWS[1], 14)]
def walk(h, b, sw): return [fr(h, 2, step(b, 0), 14, sw[1], 14), fr(h, 1, b, 14, sw[0], 13), fr(h, 2, step(b, 1), 14, sw[2], 14), fr(h, 1, b, 14, sw[0], 13)]
def runs(i):
    y = 2 - i % 2; return fig((RUN[i][0], 20), (HS, y), (TOP, y + 13)), fig((STL[i], y + 12))
# atılma: aşağıda atkı yukarı savrulur, yukarıda arkada uzar; yanda öne eğik
DL = ["...#LWWWWWWL#...", "..#WLWWWWWWLW#..", ".#W##DDDDDD##W#.", "..##DDK##DDK##..", "..#WWL#..#WWL#..", "..####....####.."]
DL2 = ["...#LWWWWWWL#...", ".#WLLWWWWWWLLW#.", "..###DDDDDD###..", "..#DDK#..#DDK#..", ".#WWL#....#WWL#.", ".####......####."]
WR_ = ["....########....", "...#WWWWWWWW#...", "..#WLLWWWWLLW#..", "...##########..."]
def dash_f(k): return fig((J_([DL, DL2][k]), 18), (HF, 4)), fig((J_(WR_), 16), (J_([["..............#.", ".............#W#", ".............#W#", "............#WL#", "............#WW#", "...........#WL#."], ["............##..", "............#W#.", ".............#W#", "............#WL#", "...........#WW#.", "...........#WL#."]][k]), 11))
def dash_b(k): return fig((J_([DL, DL2][k]), 18), (HK, 3)), fig((J_([["....########....", "...#WWWWWWWW#...", "...#LLWWWWLL#...", "...##WL##LW##...", "...#WW#..#WW#...", "...#LW#..#WL#...", "..#WW#....#WW#..", "..#W#......#W#..", "...#........#..."], ["....########....", "...#WWWWWWWW#...", "...#LLWWWWLL#...", "....#WL##LW#....", "....#WW##WW#....", "...#LW#..#WL#...", "...#WW#..#WW#...", "....#W#..#W#....", ".....#....#....."]][k]), 15))
# vurulma: gözler sıkı, baş geri kaçar, atkı savrulur
HFh = sub_(HF, {8: "..#W#WWWWWWW#W#.", 9: "..#WW#WWWWW#WW#.", 10: "..#P#WWWWWWW#P#."}); HSh = sub_(HS, {8: ".#KDDDWWWW#WW#..", 9: ".#KKDWWWWWW#W#..", 10: "..#KKWWWPW#WL#.."})
HT = [fr(HFh, 4, F, 14, SWF[1][:7], 16), fr(HK, 4, B, 14, SWB[1][:7], 16), fr(HSh, 4, SD, 14, SWS[1][:7], 16)]
# ateş: üst gövde 1 piksel teper, ayaklar yerinde
def kick(h, b, sw, dx, dy):
    top, sc = fig((J_(b[:5]), 14 + dy), (h, 1 + dy)), fig((J_(sw), 13 + dy)); q = fig((J_(b[4:]), 18))
    if dx: top, sc = shiftx(top, dx), shiftx(sc, dx)
    return P(q, [''.join(r) for r in top], 0, 0), sc
SH = [kick(HF, F, SWF[2], 0, -1), idle[0], kick(HK, B, SWB[2], 0, 1), idle[2], kick(HS, SD, SWS[1], -1, 0), idle[4]]
BODY = idle + walk(HF, F, SWF) + walk(HK, B, SWB) + [runs(i) for i in range(4)]
def dash_letters(k): # player_b'deki dashf'in harf hâli
    q = fig((HS, 3), (DASH, 16))
    sc = fig(("\n.....#######....\n#####WWWWWWW#...\nWWWWWLLLWWLL#...\nLLLL########....\n####............" if k else "\n#....#######....\nW####WWWWWWW#...\nWWWWWLLLWWLL#...\n#LLL########....\n.###............", 15)); return q, sc
D1, D2 = [[dash_f(k), dash_b(k), dash_letters(k)] for k in (0, 1)]
PL = BODY + D1 + HT + SH + D2
assert len(PL) == 33
# ---- ölüm: sarsılır, dizlerinin üstüne çöker, piksellere dağılır; yerde atkısı kalır
KN = ["..#WLWWWWWWLW#..", "..#WLDDDDDDLW#..", "..##DDK##DDK##..", ".#WWWL####WWWL#.", ".##############."]
d0 = fig((J_(F), 14), (HFh, 2)), fig((J_(SWF[1]), 14))
HD = sub_(HF, {8: "..#WWWWWWWWWWW#.", 9: "..#W##WWWWW##W#."})
d1 = fig((J_(KN), 19), (HD, 7)), fig((J_(rows(SC['f'])[:5]), 18))
LIE = ["....##...###....", "..##WW###WWW##..", ".#WWWLLWWWLLWW#.", "#WLLL#######LLW#", ".####.......###."]
def boxd(q, n): # köşeli dağılma: 2x2 parçalar yukarı uçar
    rnd = random.Random(n); o = new(16, 24); p = (0, .35, .72, .93)[n]
    for y in range(0, 24, 2):
        for x in range(0, 16, 2):
            if rnd.random() < p: continue
            dy = -rnd.randint(0, n * 2); dx = rnd.randint(-n, n) // 2
            for yy in (0, 1):
                for xx in (0, 1):
                    if 0 <= y + yy + dy < 24 and 0 <= x + xx + dx < 16: o[y + yy + dy][x + xx + dx] = q[y + yy][x + xx]
    return o
PD = [d0, d1, (glitch(boxd(d1[0], 1), 2, 0, 5), fig((J_(rows(SC['f'])[:4]), 19))), (boxd(d1[0], 2), fig((J_(LIE), 19))), (boxd(d1[0], 3), fig((J_(LIE), 19))), (new(16, 24), glitch(fig((J_(LIE), 19)), 1, .25, 7))]
PD[5][0][8][5] = PD[5][0][13][11] = 'L'
# ---- küçük TV: ekranın içi 15x10
TVF = ["H....DD.DD.....", "..HHDDDDDDDK...", "..HDDDDDDDDDK..", "..DDWDDDWDDWK..", "..DWWWWWWWWWD..", "..WW#WWWWW#WW..", "..PW#WWWWW#WP..", "...WWWWGWWWW...", "....LWWWWWL....", "...LLWWWWWLL..."]
def tv(old_, k):
    q = [list(r) for r in old_]; g = [list(r) for r in TVF]
    def row(i, t): g[i] = list(t)
    if k == 1: row(5, "..WWWWWWWWWWW.."); row(6, "..P##WWWWW##P..")
    if k == 2: row(5, "..W#WWWWWWW#W.."); row(6, "..PW#WWWWW#WP.."); row(7, "..W#WW###WW#W..")
    if k >= 3: row(5, "..W##WWWWW##W.."); row(6, "..PW#WWWWW#WP.."); row(7, "...WWWGGGWWW..."); 
    if k >= 2:
        g = glitch(g, 1 if k > 2 else 2, .06, k * 5 + 1); rnd = random.Random(k)
        for _ in range(12 if k > 2 else 9):
            x, y = rnd.randint(0, 14), rnd.randint(0, 9)
            if g[y][x] == '.': g[y][x] = rnd.choice('WLGD')
    for y in range(10):
        for x in range(15): q[5 + y][3 + x] = tuple(int(PAL[g[y][x]][i:i+2], 16) for i in (0, 2, 4)) if g[y][x] != '.' else (20, 22, 31)
    return q
HT_ = [r for r in tile('HudTV')]
TV_ = [tv(g, k) for k, g in enumerate(HT_)]
hx = lambda g: hexs(g, PAL)
OUTF = {'Player': [[hx(b), hx(s)] for b, s in PL], 'PlayerDeath': [[hx(b), hx(s)] for b, s in PD], 'HudTV': [[g] for g in TV_]}
if __name__ == '__main__':
    blank = lambda w, hh: [[(38, 42, 64)] * w for _ in range(hh)]; h = lambda s: [['%02x%02x%02x' % tuple(int(v) for v in c) for c in r] for r in s]
    def strip(fs, n, w=16, H=24):
        s = blank((w + 4) * n + 4, H + 4)
        for i, f in enumerate(fs):
            put(s, f[0], 3 + i * (w + 4), 2, (255,) * 3)
            if len(f) > 1: put(s, f[1], 3 + i * (w + 4), 2, neon('r'))
        return s
    N = OUTF['Player']; D = OUTF['PlayerDeath']
    R_ = [('Bekleme: ön, arka, yan', N[:6]), ('Yürüme: ön', N[6:10]), ('Yürüme: arka', N[10:14]), ('Koşu: yan', N[14:18]), ('Atılma: ön, arka, yan (2 kare)', [N[18], N[30], N[19], N[31], N[20], N[32]]), ('Vurulma', N[21:24]), ('Ateş: ön, arka, yan', N[24:30]), ('Ölüm', D)]
    json.dump([dict(t='Ana karakter: bütün kareler', k=6, n=2, f=[[t, h(strip(f, 6))] for t, f in R_]), dict(t='Küçük TV', k=6, n=1, f=[['Eski', h(strip([[g] for g in HT_], 5, 22, 18))], ['Yeni', h(strip(OUTF['HudTV'], 5, 22, 18))]])], open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    enc = lambda g: '"' + ''.join('......' if c is None else '%02x%02x%02x' % c for r in g for c in r) + '"'
    open(LUA, 'w').write('local F={' + ','.join(f'{n}={{' + ','.join('{' + ','.join(enc(g) for g in f) + '}' for f in v) + '}' for n, v in OUTF.items()) + '''}
local pc=app.pixelColor
for name,fr in pairs(F) do
  local sp=app.open(app.params.dir.."/"..name..".aseprite") local w,h=sp.width,sp.height
  while #sp.frames<#fr do sp:newEmptyFrame() end
  assert(#fr==#sp.frames,name) assert(#sp.layers==#fr[1],name)
  local names={"Body","Scarf"}
  for i,f in ipairs(fr) do for li,s in ipairs(f) do local ly for _,l in ipairs(sp.layers) do if l.name==names[li] then ly=l end end
    local im=Image(w,h) for k=0,w*h-1 do local c=s:sub(k*6+1,k*6+6) if c~="......" then im:drawPixel(k%w,k//w,pc.rgba(tonumber(c:sub(1,2),16),tonumber(c:sub(3,4),16),tonumber(c:sub(5,6),16),255)) end end
    local old=ly:cel(i) if old then sp:deleteCel(old) end sp:newCel(ly,i,im,Point(0,0)) end end
  if name=="Player" then local has for _,t in ipairs(sp.tags) do if t.name=="dash2" then has=true end end if not has then local t=sp:newTag(31,33) t.name="dash2" end end
  sp:saveAs(sp.filename) print(name.." "..#sp.frames) sp:close()
end
''')
