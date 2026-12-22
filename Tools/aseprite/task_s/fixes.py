# Küçük düzeltmeler: Vezir ve piyonun mızrağını tutan el, Mantar şapkasının altındaki solungaçlar, oyuncunun ateş duruşu.
# python fixes.py <dump klasörü> <export.lua>   (dump: dump.lua çıktısı)
import re, sys
D, OUT = sys.argv[1:3]
PAL = {'#': '14161F', 'W': 'F2F2F2', 'L': 'C9CCD9', 'G': '8A8FA8', 'D': '4A4F6E'}
def load(n):
    t = open(f'{D}/{n}.txt').read(); m = dict(re.findall(r'@(.)=(\w{6})', t)); o = {}
    for b in re.split(r'--- ', re.sub(r'@.=.*\n', '', t))[1:]:
        h, *r = b.strip('\n').split('\n'); f, l = h.split(' ', 1); o[int(f[1:]), l] = [[m.get(c) for c in x] for x in r]
    return o
def P(g, a, x, y):
    for j, r in enumerate(a.strip('\n').split('\n')):
        for i, c in enumerate(r):
            if c != '.' and 0 <= y + j < len(g) and 0 <= x + i < len(g[0]): g[y + j][x + i] = PAL[c]
out = []
# Vezir: kol gövdeden çıkar, yumruk mızrağı sarar
q = load('BossQueen')
ARM = "\n.##########.\n#GLLL#WWWWL#\n#GGLL#W#W#G#\n#DGGG#LLLGG#\n#DDDD#G#G#D#\n.##########."
for f, y in ((0, 20), (1, 19), (3, 15), (4, 15)): P(q[f, 'Body'], ARM, 33, y); out.append(('BossQueen', f, 'Body', q[f, 'Body']))
P(q[2, 'Body'], "\n.######.\n#WWWWLG#\n#WLLLGG#\n#W#L#GD#\n#L#G#DD#\n#LGGGDD#\n.######.", 33, 21); out.append(('BossQueen', 2, 'Body', q[2, 'Body']))
# Piyon
p = load('BossPawn')
ARM = "\n.########.\n#GLL#WWLG#\n#DGG#L#LG#\n#DDD#GGGD#\n.########."
for f, y in ((0, 11), (1, 11), (2, 10), (3, 11)): P(p[f, 'Body'], ARM, 13, y); out.append(('BossPawn', f, 'Body', p[f, 'Body']))
P(p[4, 'Body'], "\n.####.\n#WWLG#\n#W#LG#\n#L#GD#\n#LGGD#\n.####.", 13, 10); out.append(('BossPawn', 4, 'Body', p[4, 'Body']))
# Mantar: iki yarım şapkanın altını tek solungaç kuşağı bağlar, yüz ona oturur
s = load('BossShroom')
GILL = "\n.#############################.\n##GDGDGDGDGDGDGDGDGDGDGDGDGDG##\n.###DGDGDGDGDGDGDGDGDGDGDGD###.\n...#########################..."
for f in range(9):
    g = s[f, 'Body']; B = PAL['#']; W = PAL['W']; e = cx = None
    for y in range(16, 34):
        for x in range(10, 30):
            r = g[y][x:x + 11]
            if e is None and r[0] == r[1] == W and r[9] == r[10] == W and all(c == B for c in r[2:9]) and g[y][x - 1] == B: e, cx = y, x + 5
    assert e, f
    P(g, GILL, cx - 15, e - 4); out.append(('BossShroom', f, 'Body', g)); print('mantar', f, e, cx)
# Oyuncu: ayaklar yerinde, yalnız üst gövde 1 piksel geri teper; ikinci kare duruşa döner
pl = load('Player')
def mix(up, low, cut): return [r[:] for r in up[:cut]] + [r[:] for r in low[cut:]]
def shift(g, dx, dy):
    h, w = len(g), len(g[0]); return [[g[y - dy][x - dx] if 0 <= y - dy < h and 0 <= x - dx < w else None for x in range(w)] for y in range(h)]
for idle, a in ((0, 24), (2, 26), (4, 28)):
    b, c = pl[idle, 'Body'], pl[idle, 'Scarf']
    if a == 24: nb, nc = mix(shift(b, 0, -1), b, 17), shift(c, 0, -1)
    elif a == 26: nb, nc = mix(shift(b, 0, 1), b, 15), c
    else: nb, nc = mix(shift(b, -1, 0), b, 19), shift(c, -1, 0)
    for f, x, z in ((a, nb, nc), (a + 1, b, c)): out += [('Player', f, 'Body', x), ('Player', f, 'Scarf', z)]
names = list(dict.fromkeys(o[0] for o in out))
row = lambda g: '"' + ''.join(c or '......' for r in g for c in r) + '"'
open(OUT, 'w').write('local E={' + ','.join('{"%s",%d,"%s",%s}' % (n, f + 1, l, row(g)) for n, f, l, g in out) + '}\nfor _,name in ipairs{' + ','.join(f'"{n}"' for n in names) + '''} do
  local sp=app.open(app.params.dir.."/"..name..".aseprite") local w,h,k=sp.width,sp.height,0
  for _,e in ipairs(E) do if e[1]==name then local ly for _,l in ipairs(sp.layers) do if l.name==e[3] then ly=l end end
    assert(#e[4]==w*h*6) local im=Image(w,h)
    for i=0,w*h-1 do local s=e[4]:sub(i*6+1,i*6+6) if s~="......" then im:drawPixel(i%w,i//w,app.pixelColor.rgba(tonumber(s:sub(1,2),16),tonumber(s:sub(3,4),16),tonumber(s:sub(5,6),16),255)) end end
    local old=ly:cel(e[2]) if old then sp:deleteCel(old) end sp:newCel(ly,e[2],im,Point(0,0)) k=k+1 end end
  sp:saveAs(sp.filename) print(name.." "..#sp.frames.." kare, degisen "..k) sp:close() end
''')
