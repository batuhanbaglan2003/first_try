# Görev S denemesi: asker (Runner) ve nişancı (Shooter) için yeni saldırı ve ölüm kareleri.
# python draw.py <Runner.txt> <Shooter.txt> <çıktı.lua> : eski karelerle yan yana hareketli önizleme betiği yazar.
# Harfler: # koyu, W beyaz, L açık gri, G gri, . boş, , silgi (boş yapar)
import re, sys
N = 24
def load(p, m):
    t = re.sub(r'@.*\n', '', open(p).read()); out = {}
    for b in re.split(r'--- ', t)[1:]:
        h, *r = b.strip('\n').split('\n'); i, lay = h.split()
        out.setdefault(int(i[1:]), {})[lay] = [''.join(m.get(c, c) for c in x) for x in r]
    return out
R = load(sys.argv[1], {'=': 'W', '+': 'L', 'o': 'G'})
S = load(sys.argv[2], {'=': 'G', '+': 'L', 'o': 'W'})
def new(): return [['.'] * N for _ in range(N)]
def put(g, art, x, y):
    if isinstance(art, str): art = art.strip('\n').split('\n')
    for j, r in enumerate(art):
        for i, c in enumerate(r):
            if c != '.' and 0 <= x + i < N and 0 <= y + j < N: g[y + j][x + i] = '.' if c == ',' else c
    return g
def cut(f, x0, y0, x1, y1): return [''.join(r[x0:x1]) for r in f[y0:y1]]
def lean(art, k): # satırları kaydırır: k>0 üst taraf sağa yatar
    h = len(art); w = max(map(len, art)); out = []
    for j, r in enumerate(art):
        s = round((h - 1 - j) * k); s = s if k > 0 else s + round((h - 1) * -k)
        out.append('.' * s + r)
    return out
def ccw(a):
    w = max(map(len, a)); a = [r.ljust(w, '.') for r in a]
    return [''.join(a[j][i] for j in range(len(a))) for i in range(w - 1, -1, -1)]
def cw(a):
    w = max(map(len, a)); a = [r.ljust(w, '.') for r in a]
    return [''.join(a[j][i] for j in range(len(a) - 1, -1, -1)) for i in range(w)]

# ---- ASKER ----
f0 = R[0]['Body']
helm = cut(f0, 4, 0, 23, 14)                      # yan kask
helm_d = cut(R[4]['Body'], 4, 1, 21, 15)          # ön kask
helm_u = cut(R[8]['Body'], 4, 1, 21, 15)          # arka kask
FIST = """
.####.
#WWWW#
#WLWL#
#WWWW#
#LGGG#
.####."""
TORSO = """
############
#GGLWWLWWWW#
#GGLWWLWWWL#
#GGLWWLWWWL#
.#GGGGGGGG#."""
# 1: yaylanır: çömelir, geriye yaslanır, yumruğu arkaya çeker
a = new()
put(a, """
.###LL####LWW#...
#GGL#...#LWWL#...
#GG#....#LWL#....
#GGG#...#GGG#....
.####....####....""", 5, 19)
put(a, TORSO, 5, 15); put(a, lean(helm, -.12), 2, 3); put(a, FIST, 0, 15); put(a, "##\nWL\nGG\n##", 6, 16)
# 2: vurur: gövde öne uzar, yumruk karşıda, arka bacak geride
b = new()
put(b, """
......##GGGGGG#...
....##GG#LWWWL#...
..##GGL#..#LWWL#..
.#GGG##....#LWL#..
.#GG#.......#GGG#.
..##.........####.""", 0, 18)
put(b, lean([r for r in TORSO.strip('\n').split('\n')], .4), 4, 14)
put(b, helm, 2, 0)
put(b, "######\nWWWWWL\nLLLLLG\n######", 12, 14); put(b, FIST, 18, 13)
put(b, "WW\n..\n..\nLWW", 0, 9)
# ön
c = new()
put(c, "#LLL#..#LLL#\n#GWL#..#LWG#\n#GGG#..#GGG#\n.###....###.", 6, 20)
put(c, "##############\n#LWWWWLLWWWWL#\n#LWWWWLLWWWWL#\n.#GGGGGGGGGG#.", 5, 16)
put(c, helm_d, 4, 3); put(c, FIST, 1, 14); put(c, FIST, 17, 14)
d = new()
put(d, "#LWL#..\n#GWG#..\n#GGG#..\n.###...", 6, 20); put(d, "#GG#\n####", 15, 19)
put(d, "##############\n#LWWWWLLWWWWL#\n#LWWWWLLWWWWL#\n.#GGGGGGGGGG#.", 4, 16); put(d, helm_d, 3, 1)
put(d, """
.########.
##WWWWWW##
#WWWWWWWW#
#WL#WL#WL#
#WL#WL#WL#
#WWWWWWWW#
#LLWWWWLL#
##GGGGGG##
.########.""", 11, 13)
# arka
e = new()
put(e, "#LLL#..#LLL#\n#GWL#..#LWG#\n#GGG#..#GGG#\n.###....###.", 6, 20)
put(e, "##############\n#LWWLLLLLLWWL#\n#LWWLGLLGLWWL#\n.#GGGGGGGGGG#.", 5, 16)
put(e, helm_u, 4, 3); put(e, FIST, 0, 16)
g = new()
put(g, "#LWL#....\n#GWG##...\n#GGG#GG#.\n.###.###.", 7, 20)
put(g, ".############.\n#LWWLLLLLLWWL#\n#LWWLGLLGLWWL#\n.#GGGGGGGGGG#.", 4, 16)
put(g, helm_u, 0, 3); put(g, "\n".join(["#WL#"]*11+["WWL#","LL#.","##.."]), 18, 5); put(g, FIST, 17, 0)
lunge = [a, b]; lunge_d = [c, d]; lunge_u = [e, g]
# ölüm 1: vurulur, kask yukarı atar, içi boş zırhtan bozuk pikseller çıkar
XEYE = helm[:9] + [r for r in helm[9:]]
def dead_visor(h): # gözler söner, camda çatlak
    o = [list(r) for r in h]
    for j in range(9, 14):
        for i in range(6, 15):
            if i < len(o[j]) and o[j][i] in 'WG' and 6 <= i <= 14 and j < 13: o[j][i] = '#'
    for j, i in ((9, 8), (10, 9), (10, 10), (11, 11), (12, 11)): o[j][i] = 'L'
    return [''.join(r) for r in o]
dh = dead_visor(helm)
k1 = new()
put(k1, "#GGG###LWL#..\n.#GG#..#LWL#.\n.#GG#...#LL#.\n#GGG#...#GGG#\n.###.....###.", 6, 19)
put(k1, TORSO, 5, 15)
put(k1, "###\nWW#\nLL#\n##.", 17, 14); put(k1, "###.\n#WW#\n#LL#\n.###", 1, 14)
put(k1, "W.#W#L.W\n.W.WL.W.", 7, 13); put(k1, lean(dh, -.2), 0, -1)
# ölüm 2: kask havada yan döner, gövde diz çöker, boyundan pikseller fışkırır
k2 = new()
put(k2, "##LWL######\n#GGLLWWL#GG#\n#GGG##GGGGG#\n.###..#####.", 7, 20)
put(k2, """
...#######....
.##G#####G##..
#WLWWLWWWWLW#.
#L#GLWLWWL#LW#
##.#GLWLWWL#L#
...#GGGGGGG##.""", 5, 14)
put(k2, "W..L\n.WG.\n.W.W\nL.W.\n.WL.", 11, 9)
put(k2, ccw(dh), 0, -4); put(k2, "L...\n..W.\n...G", 18, 7)
# ölüm 3: kask yere çarpar (toz), gövde yığılır
k3 = new()
put(k3, """
.....####......
..###LWWL###...
##WWLLWWWLGG##.
#LWWLGGGLLGGGG#
.#############.""", 9, 19)
put(k3, ccw(dh), -1, 6); put(k3, "L.W\n.G.", 0, 21); put(k3, "W....\n...G.\n.L..W", 17, 13)
# ölüm 4: kask doğrulup kalır, camı kırık; gövdeden dağılan parçalar
k4 = new()
put(k4, """
...##.....##..
.##WL##..#GG#.
#LWLLGG#.####.
.######.......""", 12, 20)
put(k4, lean(dh, -.1), 0, 10); put(k4, "W\n.\n.", 20, 15); put(k4, "G.L", 17, 18)
r_death = [k1, k2, k3, k4]

# ---- NİŞANCI ---- (gövde; namlu ayrı katman)
body = S[0]['Body']; GUN = [r[11:] for r in S[0]['Gun'][10:15]]
def visor(gr, w, y0=14, glow='W'):
    for x in range(*w): gr[y0][x] = glow
def shooter(bx, by, wide, glow, vent):
    q = new()
    legs = """
..####......####..
.#GG###....###GG#.
.#GG#........#GG#.
#GGGG#......#GGGG#
.####........####.""" if wide else None
    put(q, legs, 2, 19)
    put(q, [r for r in body[6:19]], bx, by)
    for x in range(8, 16): q[by + 9][x + bx] = glow if x % 3 else 'W'
    for x in range(7, 17):
        if q[by + 8][x + bx] == '#' : q[by + 8][x + bx] = '#'
    put(q, vent, 0, by + 2)
    return q
# hazırlık 1: bacaklarını açıp çöker, göz yanar; 2: geriye basar, arkadan buhar atar
w1 = shooter(0, 8, True, 'L', "")
w2 = shooter(-1, 9, True, 'W', "")
put(w2, "L.\n.W\nL.", 1, 6); put(w2, "W", 4, 4)
# ateş: gövde geriye savrulur, ön ayak havada
fr = new()
put(fr, ".####.......###..\n.#GG##....##GG#..\n#GGG#....#GGG#...\n#GGGG#....###....\n.####............", 1, 19)
put(fr, lean([r for r in body[6:19]], -.12), -3, 6); put(fr, "W.L\n.L.\nW..", 0, 4)
FLASH = 'W..\n.WW\nWWW\n.WW\nW..'
def gun(gr, x, y, k=0): return put(gr, lean(GUN, k) if k else GUN, x, y)
def charge(gr, dx, dy, big):
    q = put([r[:] for r in gr], GUN, 11 + dx, 10 + dy)
    return put(q, ".W.\nWWW\nWWW\nWWW\n.W." if big else "L..\n.W.\nWWW\n.W.\nL..", 21, 10 + dy)
# ölüm 1: kubbe çatlar, namlu düşer, içerden ışık
def dome(): return cut(body, 4, 6, 19, 14)
m1 = new(); put(m1, body[6:], 0, 6)
for x, y in ((9, 8), (9, 9), (10, 10), (9, 11), (8, 12), (9, 13)): m1[y][x] = '#'
for x, y in ((10, 9), (11, 10), (10, 11), (9, 12), (10, 13)): m1[y][x] = 'W'
put(m1, "W..W\n.WW.\nW.W.", 9, 3)
put(m1, ["###########..", "#WWWWWGWWWL##", ".##WWWGWWWL##", "...##GGGGGLL#", ".....########"], 11, 14)
# ölüm 2: kubbe havaya fırlar, gövde açık kalır
m2 = new()
put(m2, lean(dome(), .15), 3, -3)
put(m2, """
..W..L...W......
.L..W.WW...L....
###.#W#W#.###...
#LL#########L#..
#LLW##GG##WWL#..
#GGGGGGGGGGGGG#.
#GGGGGGGGGGGGG#.
.###GG####GG###.
...#GG#..#GG#...
..#GGGG##GGGG#..
...####..####...""", 4, 13)
m2 = put(m2, ["##########", "#WWWGWWWL#", "#GGGGGGLL#", "##########"], 14, 20)
# ölüm 3: kubbe ters düşer, bacaklar açılır
m3 = new()
put(m3, """
....W....L......
.##.#.#W#..##...
#LL#########L#..
#GGWGGGGGGGGGG#.
.#GGGGGGGGGGG#..
#GG##########GG#
#GGG#......#GGG#
.###........###.""", 6, 16)
put(m3, [r for r in reversed(dome())], -2, 9)
put(m3, "L..\n.W.\nL..", 13, 11); put(m3, ["#######", "#WWGWL#", "#GGGGL#", "#######"], 17, 20)
# ölüm 4: hurda: yarım gövde, yerde namlu ve kubbe parçası, ince duman
m4 = new()
put(m4, """
......L..........
.....L...........
......G..........
.....L...........
..##.#..##.......
.#LL####LG#......
#GGGLGGGGGG#.....
#GGGGGGGGGG##....
.###########.....""", 7, 15)
put(m4, """
.......
.###...
#WWL##.
#LWWLL#
.#LGGG#
..####.""", 0, 18)
put(m4, ["######", "#WGWL#", "######"], 18, 21)
s_death = [m1, m2, m3, m4]

# ---- önizleme: her karede (süre, sol eski, sağ yeni) ----
def old(src, i, gun_=False):
    q = new(); put(q, src[i]['Body'], 0, 0)
    if gun_ and 'Gun' in src[i]: put(q, src[i]['Gun'], 0, 0)
    return q
def G(gr, dx=0, dy=0):
    q = [r[:] for r in gr]; return put(q, GUN, 11 + dx, 10 + dy)
walk = [old(R, i) for i in range(4)]; wd = [old(R, i) for i in range(4, 8)]; wu = [old(R, i) for i in range(8, 12)]
def seq(*p): return [x for s in p for x in s]
def hold(fr, n): return [fr] * n
# zaman birimi 35 ms
def anim(frames, each): return seq(*[hold(f, each) for f in frames])
E_ = new()
T = {}
T['asker_saldiri'] = (seq(anim(walk, 3), anim([old(R, 17), old(R, 18)] * 3, 3)), seq(anim(walk, 3), anim([a, b] * 3, 3)))
T['asker_on'] = (seq(anim(wd, 3), anim([old(R, 24), old(R, 25)] * 3, 3)), seq(anim(wd, 3), anim(lunge_d * 3, 3)))
T['asker_arka'] = (seq(anim(wu, 3), anim([old(R, 31), old(R, 32)] * 3, 3)), seq(anim(wu, 3), anim(lunge_u * 3, 3)))
T['asker_olum'] = (seq(hold(walk[0], 6), anim([old(R, i) for i in range(13, 17)], 2), hold(E_, 16)), seq(hold(walk[0], 6), hold(k1, 3), hold(k2, 4), hold(k3, 4), hold(k4, 10), hold(E_, 3)))
i0, i1 = old(S, 0, 1), old(S, 1, 1)
T['nisanci_saldiri'] = (seq(hold(i0, 6), anim([old(S, 8, 1), old(S, 9, 1)] * 3, 2), hold(old(S, 2, 1), 3), hold(i1, 9)), seq(hold(i0, 6), anim([charge(w1, -1, 2, 0), charge(w2, -3, 3, 1)] * 3, 2), hold(put(G(fr, -3, 0), FLASH, 21, 10), 3), hold(i1, 9)))
T['nisanci_olum'] = (seq(hold(i0, 6), anim([old(S, i, 1) for i in range(4, 8)], 2), hold(E_, 16)), seq(hold(i0, 6), hold(m1, 3), hold(m2, 4), hold(m3, 4), hold(m4, 10), hold(E_, 3)))
STILL = [[old(R, i) for i in (17, 18, 24, 25, 31, 32, 13, 14, 15, 16)], [a, b, c, d, e, g, *r_death],
         [old(S, i, 1) for i in (8, 9, 2, 4, 5, 6, 7)], [charge(w1, -1, 2, 0), charge(w2, -3, 3, 1), put(G(fr, -3, 0), FLASH, 21, 10), *s_death]]
if __name__ == '__main__':
    enc = lambda gr: ''.join(''.join(r) for r in gr)
    out = ['local D={']
    for n, (o, w) in T.items():
        out.append(f'{n}={{o={{' + ','.join(f'"{enc(x)}"' for x in o) + '},w={' + ','.join(f'"{enc(x)}"' for x in w) + '}},')
    out.append('}\nlocal STILL={' + ','.join('{' + ','.join(f'"{enc(x)}"' for x in row) + '}' for row in STILL) + '}')
    open(sys.argv[3], 'w').write('\n'.join(out) + open(__file__.replace('draw.py', 'preview.lua')).read())

    # Gif'i kendimiz yazarız: Aseprite koyu çerçeveyi saydam indeksle kaydediyor
    import os, struct
    def lzw(px):
        # 3 bit: sık sık temizle kodu, sözlük büyümez (4 bitlik kodlar)
        bits = n = 0; o = bytearray()
        def w(c):
            nonlocal bits, n
            bits |= c << n; n += 4
            while n >= 8: o.append(bits & 255); bits >>= 8; n -= 8
        w(8)
        for k, v in enumerate(px):
            if k and k % 6 == 0: w(8)
            w(v)
        w(9)
        if n: o.append(bits & 255)
        return bytes([3]) + b''.join(bytes([len(o[a:a + 255])]) + bytes(o[a:a + 255]) for a in range(0, len(o), 255)) + b'\0'
    BASE = {'#': (20, 22, 31), 'W': (242,) * 3, 'L': (201, 204, 217), 'G': (138, 143, 168)}
    K = 5
    for name, tint, anims in (('asker', (228, 59, 68), ['asker_saldiri', 'asker_on', 'asker_arka', 'asker_olum']), ('nisanci', (59, 125, 221), ['nisanci_saldiri', 'nisanci_olum'])):
        W, H = 28 * len(anims) + 4, 60
        pal = [(16, 17, 28), (58, 63, 92)] + [tuple(a * b // 255 for a, b in zip(BASE[c], tint)) for c in '#WLG'] + [(0, 0, 0)] * 2
        idx = {c: i + 2 for i, c in enumerate('#WLG')}
        d = b'GIF89a' + struct.pack('<HHBBB', W * K, H * K, 0xF2, 0, 0) + bytes(v for c in pal for v in c) + b'\x21\xff\x0bNETSCAPE2.0\x03\x01\0\0\0'
        n = len(T[anims[0]][0])
        frames = []
        for i in range(n):
            im = [[1 if y == 29 else 0] * W for y in range(H)]
            for j, a in enumerate(anims):
                for row, y0 in ((T[a][0], 3), (T[a][1], 33)):
                    for y, r in enumerate(row[i % len(row)]):
                        for x, c in enumerate(r):
                            if c in idx: im[y0 + y][4 + j * 28 + x] = idx[c]
            if frames and frames[-1][0] == im: frames[-1][1] += 1
            else: frames.append([im, 1])
        for im, rep in frames:
            t = round(rep * 3.5) # 35 ms = 3,5 yüzde saniye
            px = [v for r in im for _ in range(K) for v in r for _ in range(K)]
            d += b'\x21\xf9\x04\x04' + struct.pack('<H', t) + b'\0\0' + b'\x2c' + struct.pack('<HHHHB', 0, 0, W * K, H * K, 0) + lzw(px)
        open(os.path.join('docs/mockups/S', name + '.gif'), 'wb').write(d + b'\x3b')
        print(name, [len(T[a][0]) for a in anims], [len(T[a][1]) for a in anims])
