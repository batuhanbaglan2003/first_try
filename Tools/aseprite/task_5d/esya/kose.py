# TV köşesi: sehpa, konsol, kol, kasetler (tv3.py oranında). Proje klasöründen: python Tools/aseprite/task_5d/esya/kose.py
import os, random, subprocess
import tv2
from tv3 import C, X, png, tv, kid, cocuk_ev
from ortak import ASE
tv2.W, tv2.H = 160, 110
O = '160E10'
WD = dict(hi='B98556', a='9A6641', b='7F5033', c='68402A', d='4E2F20', e='2A1814')
KS = [('7C3B36', 'A65A4E'), ('3D5470', '5F7C9C'), ('4C5E48', '708568'), ('86683A', 'B0905A'), ('54425E', '7A6486'), ('35383F', '5A5E68')] # soluk kaset renkleri
def board(c, x, y, w, h, t, seed): # damarlı tahta: taban ton + birkaç uzun koyu/açık çizgi
    c.r(x, y, w, h, WD[t]); rnd = random.Random(seed); n = 'hiabcde'
    dk = dict(hi='a', a='b', b='c', c='d')[t]
    for j in range(h):
        i = rnd.randrange(0, 14)
        while i < w - 4:
            L = min(rnd.randrange(6, 22), w - i); c.r(x + i, y + j, L, 1, WD[dk] if rnd.random() < .55 else WD[t]); i += L + rnd.randrange(8, 26)
def spine(c, x, y, k, w=11, lab=True): # yatık kaset: sırtı, etiketi
    a, b = KS[k % len(KS)]; c.r(x, y, w, 4, O); c.r(x + 1, y, w - 2, 3, a); c.r(x + 1, y, w - 2, 1, b)
    if lab: c.r(x + 3, y + 1, w - 6, 1, 'D8CFB8'); c.p(x + 4, y + 1, '7A7264')
def up(c, x, y, k, h=7): # rafta dik kaset
    a, b = KS[k % len(KS)]; c.r(x, y, 3, h, a); c.r(x, y, 1, h, b); c.r(x + 2, y, 1, h, O); c.r(x, y + 2, 2, 2, 'D8CFB8')
def stand(c, cx, by, w): # by: ayak altı. üst yüz 6, ön yüz 15, ayak 3
    x = cx - w // 2; t = by - 24
    c.r(x - 1, t - 1, w + 2, 23, O); board(c, x, t, w, 6, 'a', 2); c.r(x, t, w, 1, WD['b']); c.r(x, t + 5, w, 1, WD['hi']); c.r(x, t + 6, w, 1, WD['c']); c.r(x, t + 7, w, 1, O)
    board(c, x, t + 8, w, 13, 'b', 9); c.r(x, t + 20, w, 1, WD['d']); c.r(x, t + 8, 1, 12, WD['a']); c.r(x + w - 1, t + 8, 1, 12, WD['c'])
    dw = 24
    for a in (x + 2, x + w - 2 - dw): # çekmeceler, iki yanda eş
        c.r(a, t + 9, dw, 10, O); board(c, a + 1, t + 10, dw - 2, 8, 'b', 5); c.r(a + 1, t + 10, dw - 2, 1, WD['a']); c.r(a + 1, t + 17, dw - 2, 1, WD['c']); c.r(a + dw // 2 - 3, t + 13, 6, 2, O); c.r(a + dw // 2 - 3, t + 13, 6, 1, 'C2A05C')
    a, aw = x + dw + 4, w - 2 * dw - 8; c.r(a, t + 9, aw, 10, O); c.r(a + 1, t + 9, aw - 2, 9, WD['e']); c.r(cx - 1, t + 9, 2, 10, WD['c']); c.r(a + 1, t + 18, aw - 2, 1, WD['c'])
    half = aw // 2 - 2
    for i, k in enumerate((1, 0, 3, 2, 5)): up(c, a + 2 + i * 3, t + 11, k)
    for i, k in enumerate((4, 1, 5, 0, 3)): up(c, a + aw - 5 - i * 3, t + 11, k)
    for f in (x + 3, x + w - 9): c.r(f, by - 3, 6, 3, O); c.r(f + 1, by - 3, 4, 2, WD['d'])
    return t
def shadow(c, x, y, w, h=1, k=.62):
    for j in range(h):
        for i in range(w): c.mul(x + i, y + j, k)
def console(c, x, y, on): # 22 geniş; y: taban. üstünde kaset ağzı, önde iki kol girişi
    G_ = dict(hi='D9D3C4', a='BDB6A6', b='9B9486', c='736D62', d='4A463F')
    c.r(x + 1, y - 11, 20, 1, O); c.r(x, y - 10, 22, 11, O); c.r(x + 1, y - 10, 20, 5, G_['a']); c.r(x + 1, y - 10, 20, 1, G_['b']); c.r(x + 1, y - 6, 20, 1, G_['hi'])
    c.r(x + 1, y - 5, 20, 5, G_['b']); c.r(x + 1, y - 1, 20, 1, G_['c']); 
    c.r(x + 5, y - 9, 12, 2, O); c.r(x + 5, y - 7, 12, 1, G_['c'])
    for i in (2, 3, 18, 19): c.r(x + i, y - 9, 1, 2, G_['c'])
    for a in (x + 4, x + 14): c.r(a, y - 4, 4, 2, O); c.r(a + 1, y - 4, 2, 1, G_['d'])
    c.r(x + 10, y - 4, 2, 1, G_['hi']); c.p(x + 10, y - 2, 'E8574A' if on else '5A2A28'); c.p(x + 11, y - 2, G_['c'])
    if on: # hikâyenin sarı kaseti takılı
        c.r(x + 6, y - 15, 10, 8, O); c.r(x + 7, y - 14, 8, 7, 'C99B32'); c.r(x + 7, y - 14, 8, 1, 'F0CC68'); c.r(x + 7, y - 13, 1, 6, 'E2B54A'); c.r(x + 9, y - 12, 4, 3, 'EFE6CC'); c.r(x + 9, y - 10, 4, 1, '8C7A50')
def pad(c, x, y): # kol 13x7
    c.r(x + 1, y, 11, 6, O); c.r(x, y + 1, 13, 4, O); c.r(x + 1, y + 1, 11, 3, 'BDB6A6'); c.r(x + 1, y + 1, 11, 1, 'D9D3C4'); c.r(x + 1, y + 4, 11, 1, '736D62')
    c.r(x + 2, y + 2, 3, 1, O); c.r(x + 3, y + 1, 1, 3, O); c.p(x + 8, y + 3, '8E3A34'); c.p(x + 10, y + 2, '8E3A34'); c.p(x + 6, y + 3, '736D62')
def wire(c, pts):
    for (a, b), (d, e) in zip(pts, pts[1:]):
        n = max(abs(d - a), abs(e - b), 1)
        for i in range(n + 1): X_, Y_ = round(a + (d - a) * i / n), round(b + (e - b) * i / n); c.p(X_, Y_, '221A1C')
def tower(c, x, y, ks, off): # y: taban; üst üste kasetler, hafif kaymış
    for i, k in enumerate(ks): spine(c, x + off[i], y - 4 * (i + 1) + 1, k)
    c.r(x + off[len(ks) - 1], y - 4 * len(ks), 11, 1, O)
def corner(c, cx, by, on, seed=0):
    t = stand(c, cx, by, 104); base = t + 5
    shadow(c, cx - 25, t + 5, 52); tv(c, cx, base, 48, 36, on, seed)
    # solda iki kaset kulesi, sağda konsol: TV'nin iki yanında eş ağırlık
    shadow(c, cx - 49, base, 23); tower(c, cx - 50, base, (5, 2, 0, 1), (0, 1, 0, 1)); tower(c, cx - 38, base, (3, 4), (0, -1))
    shadow(c, cx + 28, base, 23); console(c, cx + 28, base - 1, on)
def bgd(w, h, wl):
    bg, wall = X('8A5A3C'), X('6F8780'); px = [[wall if j < wl else bg for _ in range(w)] for j in range(h)]
    for i in range(w if wl else 0): px[wl - 1][i] = X('3B2A26'); px[wl - 2][i] = X('6B4A3A')
    return px
def put(px, d, ox=0, oy=0):
    for (x, y), q in d.items():
        if 0 <= y + oy < len(px) and 0 <= x + ox < len(px[0]): px[y + oy][x + ox] = q
def sprite(px, g, pal, ox, oy):
    for j in range(24):
        for i in range(16):
            if g[j][i] != '.': px[oy + j][ox + i] = X(pal[g[j][i]])
def big(px, path, k): png(path, [[p for p in r for _ in range(k)] for r in px for _ in range(k)])
def save(path, w, h, layers, tags): # layers: [(ad, [piksel sözlüğü, ...])]
    n = len(layers[0][1]); enc = lambda d: '"' + ''.join('%02x%02x%02x' % tuple(int(v) for v in d[x, y]) if (x, y) in d else '......' for y in range(h) for x in range(w)) + '"'
    lua = f'local W,H,N={w},{h},{n}\nlocal L={{' + ','.join('{"%s",{%s}}' % (a, ','.join(enc(d) for d in f)) for a, f in layers) + '}\nlocal T={' + ','.join('{"%s",%d,%d,%s}' % t for t in tags) + '''}
local s=Sprite(W,H) while #s.frames<N do s:newEmptyFrame() end
for i,l in ipairs(L) do local y=i==1 and s.layers[1] or s:newLayer() y.name=l[1] for f=1,N do local im=Image(W,H) local t=l[2][f]
 for k=0,W*H-1 do local c=t:sub(k*6+1,k*6+6) if c~="......" then im:drawPixel(k%W,k//W,app.pixelColor.rgba(tonumber(c:sub(1,2),16),tonumber(c:sub(3,4),16),tonumber(c:sub(5,6),16),255)) end end
 local o=y:cel(f) if o then s:deleteCel(o) end s:newCel(y,f,im,Point(0,0)) end end
for _,t in ipairs(T) do local g=s:newTag(t[2],t[3]) g.name=t[1] for f=t[2],t[3] do s.frames[f].duration=t[4] end end
s:saveAs(app.params.out) print(app.params.out.." "..#s.frames)'''
    p = path + '.lua'; open(p, 'w').write(lua); r = subprocess.run([ASE, '-b', '--script-param', 'out=' + path, '--script', p], capture_output=True, text=True); os.remove(p); print(r.stdout, r.stderr)
if __name__ == '__main__':
    kg, kp = kid(); D = 'docs/mockups/5d/tv/'
    # 1: köşe, kapalı ve açık
    Wd = 124; px = bgd(Wd * 2, 118, 60)
    for n, on in enumerate((False, True)):
        c = C(); cx = 62; corner(c, cx, 84, on, 2)
        for i in range(-54, 56): px[84][n * Wd + cx + i] = X('5E3C28'); px[85][n * Wd + cx + i] = X('74492F')
        put(px, c.d, n * Wd); w = C()
        if on: wire(w, [(95, 60), (95, 82), (92, 92), (84, 97), (76, 97)]); pad(w, 64, 95); put(px, w.d, n * Wd); sprite(px, cocuk_ev.ACT[-1], kp, n * Wd + 40, 91)
        else: wire(w, [(95, 60), (95, 82), (92, 92), (84, 97), (76, 97)]); pad(w, 64, 95); put(px, w.d, n * Wd); sprite(px, kg.g, kp, n * Wd + 38, 89)
    big(px, D + 'kose_1.png', 5)
    # 2: eşyalar tek tek, yakından
    px = bgd(110, 34, 0); c = C(); tower(c, 6, 27, (5, 2, 0, 1), (0, 1, 0, 1)); console(c, 26, 26, False); console(c, 54, 26, True); pad(c, 84, 20); put(px, c.d); big(px, D + 'kose_2_esyalar.png', 10)
    # onaylı TV (orta boy) dosyaya: Body (gövde, gösterge, ışık) ve Screen (cam). python kose.py kaydet
    import sys
    if 'kaydet' in sys.argv:
        W_, H_ = 52, 44; F = []
        real = tv.__globals__['glass']
        for i, on in enumerate((False, True, True, True)):
            box = {}
            tv.__globals__['glass'] = lambda c, x, y, w, h, o, s=0: (box.update(r=(x, y, w, h)), real(c, x, y, w, h, o, s))
            c = C(); tv(c, W_ // 2, H_, 48, 36, on, i); x, y, w, h = box['r']; ins = lambda k: x <= k[0] < x + w and y <= k[1] < y + h
            F.append(({k: v for k, v in c.d.items() if not ins(k)}, {k: v for k, v in c.d.items() if ins(k)}))
        tv.__globals__['glass'] = real
        assert all(0 <= x < W_ and 0 <= y < H_ for b, s in F for x, y in list(b) + list(s))
        save(D + 'HomeTV.aseprite', W_, H_, [('Body', [f[0] for f in F]), ('Screen', [f[1] for f in F])], [('off', 1, 1, '0.5'), ('on', 2, 4, '0.08')])
