# Odayı oyun parçalarına ayırır: her eşya kendi katmanında, hepsi aynı tuvalde (yerleri tuvalden gelir).
# python Tools/aseprite/task_5d/esya/parcala.py → Assets/Art/Aseprite/HomeRoom, HomeTvMenu, HomeSit, HomeSitWhite (.aseprite)
import os, struct, sys, tempfile, zlib
from oda_son2 import *
W0, H0 = 332, 240; cx = W0 // 2; x0, x1 = 10, W0 - 10; AL = 95; BA = 81
import os
OUT = os.environ.get('EV_OUT', 'Assets/Art/Aseprite/') # EV_OUT: taslağı oyuna koymadan denemek için
class SC(C): # boş yere düşen gölgeyi ayrıca toplar
    def __init__(s): super().__init__(); s.sh = {}
    def mix(s, x, y, col, a):
        if (x, y) in s.d: C.mix(s, x, y, col, a)
        elif col == '1E1634': s.sh[x, y] = 1 - (1 - s.sh.get((x, y), 0)) * (1 - a)
def rgba_png(path, w, h, d): # d: {(x,y): (r,g,b[,a])}
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            v = d.get((x, y)); raw += bytes((0, 0, 0, 0)) if v is None else bytes(min(255, max(0, int(round(t)))) for t in (*v, 255)[:4])
    k = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + k(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + k(b'IDAT', zlib.compress(bytes(raw))) + k(b'IEND', b''))
def ase(name, w, h, layers, dur=.5): # layers: [(ad, [kare sözlüğü, ...])]
    T = tempfile.mkdtemp().replace('\\', '/'); n = len(layers[0][1])
    for i, (a, fr) in enumerate(layers): [rgba_png(f'{T}/{i}_{f}.png', w, h, d) for f, d in enumerate(fr)]
    lua = f'local s=Sprite({w},{h}) while #s.frames<{n} do s:newEmptyFrame() end\nfor i,a in ipairs({{' + ','.join(f'"{a}"' for a, _ in layers) + f'''}}) do local y=i==1 and s.layers[1] or s:newLayer() y.name=a
 for f=1,{n} do local im=Image{{fromFile="{T}/"..(i-1).."_"..(f-1)..".png"}} local o=y:cel(f) if o then s:deleteCel(o) end s:newCel(y,f,im,Point(0,0)) s.frames[f].duration={dur} end end
s:saveAs("{OUT}{name}.aseprite") print("{name} "..#s.layers.." katman "..#s.frames.." kare")'''
    p = T + '/a.lua'; open(p, 'w', encoding='utf-8').write(lua); r = subprocess.run([ASE, '-b', '--script', p], capture_output=True, text=True); print(r.stdout, r.stderr)
e_ = lambda x: min(x - x0, x1 - 1 - x); c_ = lambda x: abs(x - cx + .5) < AL
R = Room(W0, H0, x0, x1, lambda x: 10 if c_(x) else 24 + max(0, 5 - e_(x)), lambda x: 86 if c_(x) else 100, lambda x: 228 if abs(x - cx + .5) < 19 else 217 - max(0, 14 - e_(x)))
def wall(x, j, up_):
    if up_ == 1: return X('241E2C')
    if up_ <= 6: return X('C4B8A0' if up_ == 6 else 'A0957F')
    if up_ <= 20: return X('6A6474' if (x - cx) % 12 == 0 else 'A89E90' if (x - cx) % 12 == 1 else '938A80')
    if up_ <= 23: return X('CCC0A6' if up_ == 22 else '4A4656' if up_ == 21 else '8E8478')
    if j in (0, 1): return X('8A8478')
    k = (x - cx) % 16; return X('4F7078' if k < 8 else '466570') if k not in (0, 8) else X('5E8288')
SX, DX_ = x0 + 34, x1 - 32
WS = [(cx - 72, 26), (cx + 72, 26)]
def item(f, line=True): # eşyayı boş tuvale çizer → (pikseller, gölge)
    c = SC(); f(c); outline(c, set()) if line else None; return c.d, c.sh
def cush4(c, x, b, k): # oval minder: kenarı dikişli, ortası basık (yaprağa benzemesin)
    d, m_, l = k; ell2(c, x + 1, b, 13, 3)
    for j, q in enumerate((4, 2, 1, 0, 0, 0, 0, 0, 1, 2, 4)):
        y = b - 10 + j; c.r(x - 12 + q - 1, y, 26 - 2 * q, 1, O); c.r(x - 12 + q, y, 24 - 2 * q, 1, m_ if j < 7 else d)
    c.r(x - 8, b - 11, 16, 1, O); c.r(x - 8, b + 1, 16, 1, O); c.r(x - 8, b - 10, 16, 1, l); c.r(x - 11, b - 4, 22, 1, l)
    for i in range(-9, 10, 3): c.p(x + i, b - 2, l)
    for j, w in ((-8, 10), (-7, 14), (-6, 14), (-5, 10)): c.r(x - w // 2, b + j, w, 1, tuple(v * .9 for v in X(m_)))
def spline(pts, n=14): # noktalardan geçen yumuşak, gevşek kablo yolu; ardışık pikseller
    P = [pts[0]] + list(pts) + [pts[-1]]; Q = []
    for a, b, c_, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(n):
            t = i / n; q = tuple(round(.5 * (2 * b[k] + (c_[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c_[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c_[k] + d[k]) * t ** 3)) for k in (0, 1))
            if not Q or Q[-1] != q: Q.append(q)
    out = [Q[0]]
    for q in Q[1:] + [tuple(pts[-1])]: # delikleri kapat, merdiven köşelerini at
        while max(abs(q[0] - out[-1][0]), abs(q[1] - out[-1][1])) > 1: o = out[-1]; out.append((o[0] + (q[0] > o[0]) - (q[0] < o[0]), o[1] + (q[1] > o[1]) - (q[1] < o[1])))
        if len(out) > 1 and abs(q[0] - out[-2][0]) <= 1 and abs(q[1] - out[-2][1]) <= 1 and q != out[-2]: out.pop()
        if q != out[-1]: out.append(q)
    return out
def cord(c, pts): # kolun ince siyah kablosu, altında hafif gölge
    P = spline(pts)
    for q in P: c.p(*q, '241C2C')
def parcel(c, x, b): # oyunun geldiği açık kargo kutusu, 20x15
    c.r(x + 1, b - 10, 18, 11, O); c.r(x + 2, b - 9, 16, 9, 'B08A5C'); c.r(x + 2, b - 9, 16, 1, 'D2AE7C'); c.r(x + 2, b - 1, 16, 1, '86643E'); c.r(x + 17, b - 8, 1, 8, '94704A')
    c.r(x + 2, b - 13, 16, 4, O); c.r(x + 3, b - 12, 14, 3, '3A2A22') # ağzı
    for i, (u, v) in enumerate(((4, 2), (6, 3), (9, 2), (12, 3), (14, 2))): c.r(x + u, b - 9 - v, 2, v, 'E6DCC6' if i % 2 else 'CFC2A6') # buruşuk kâğıt
    for s, a in ((-1, x + 2), (1, x + 17)): # yana açılmış kapaklar
        for i in range(4): c.r(a + s * i, b - 12 + i // 2 - 1, 1, 4, O); c.r(a + s * i, b - 12 + i // 2, 1, 2, 'C49C6C')
    c.r(x + 9, b - 9, 3, 9, 'D8C49A'); c.r(x + 4, b - 6, 4, 3, 'EFE8D6'); c.r(x + 4, b - 5, 3, 1, '8C8478')
def shelf_(c): # kitaplık; üstünde yalnız kupa
    kitaplik.body(c, SX, 42); keep = dict(c.d); kitaplik.fill(c, SX, 42); x = SX - kitaplik.SW // 2
    for q in [q for q in c.d if x + 28 <= q[0] <= x + 46 and q[1] < 41]:
        if q in keep: c.d[q] = keep[q]
        else: del c.d[q]
def tvset2(c, on): # sehpa: solda oyunun kargo kutusu, ortada TV, sağda konsol
    under2(c, cx - 48, 100, 96); t = stand(c, cx, 100, 96); ba = t + 5
    for i in range(4): [tint(c, cx + 25 + i, ba - 1 - j, .35) for j in range(32)]
    tv(c, cx, ba, 48, 36, on, 0); parcel(c, cx - 47, ba); console_k(c, cx + 27, ba - 1, 'o')
def build_layers():
    tv2.W, tv2.H = W0, H0; L = {}; SHA = {}
    def add(n, f, line=True): L[n], s = item(f, line); [SHA.__setitem__(q, 1 - (1 - SHA.get(q, 0)) * (1 - a)) for q, a in s.items()]
    kb = 136
    add('Shelf', lambda c: (under2(c, SX - 25, 110, 50), shelf_(c)))
    add('Tv', lambda c: tvset2(c, False)); on, _ = item(lambda c: (tvset2(c, True), game(c, cx, BA, True)))
    L['ScreenOn'] = {q: v for q, v in on.items() if q[1] < BA and tuple(L['Tv'].get(q, ())) != tuple(v)}
    add('Desk', lambda c: (under2(c, DX_ - 27, 116, 54), full3(c, DX_, 116))); dl, _ = item(lambda c: lamp(c, DX_ + 10, 90, True)); L['DeskGlow'] = {q: v for q, v in dl.items() if tuple(v) == X('FFF2B8')}
    add('Bag', lambda c: bag(c, DX_ + 12, 122)); add('Chair', lambda c: (ell2(c, DX_ - 1, 124, 11, 3), chair4(c, DX_ - 3, 124)))
    add('Bed', lambda c: bed(c, x0 + 3, 174)); add('Nightstand', lambda c: night2(c, x0 + 3, 205))
    L['LampGlow'] = {q: v for q, v in L['Nightstand'].items() if 205 - 40 <= q[1] < 205 - 28 and v[0] > 200 and v[1] > 130}
    add('Chest', lambda c: chest3(c, x1 - 39, 202)); add('Castle', lambda c: castle(c, x1 - 92, 196)); add('Truck', lambda c: truck(c, x1 - 124, 202))
    add('Cushion', lambda c: cush4(c, cx, kb + 1, ('3E5A66', '5A7C88', '7C9CA6'))); add('PadFloor', lambda c: (cord(c, [(cx + 32, BA), (cx + 33, 92), (cx + 33, 100), (cx + 36, 107), (cx + 28, 113), (cx + 19, 111), (cx + 14, 104), (cx + 7, 100), (cx + 1, 104)]), pad(c, cx - 6, 105)), False)
    add('PadCable', lambda c: cord(c, [(cx + 32, BA), (cx + 33, 92), (cx + 33, 100), (cx + 36, 107), (cx + 28, 113), (cx + 18, 113), (cx + 12, 118), (cx + 7, 127)]), False)
    # arka plan: kabuk, pencereler, duvardakiler, halı ve bütün eşya gölgeleri
    c = C(); frame2(c, R, ('17101C', '3E2C38', '5E4450', '9A7468')); fill_room(c, R, wall, planks(['7A5E56', '725850', '80645A'], '4C3A40'))
    dark = X('0E0B16'); sky = {}
    for ev in (True, False):
        t = C(); [win3(t, m, y, ev) for m, y in WS]; S_ = {X(k) for k in '4A4C78 5E5482 7A5C84 9A6680 BC7672 D88C66 E8A868 F2C27C 3A3450 E8E0F0 7EB4D8 8CBEDC 9AC8E0 A8D0E4 B4D8E8 C4E0EA D4E8EC E0F0F0 6E9470 F4F8F8'.split()}
        sky[ev] = {q: v for q, v in t.d.items() if tuple(v) in S_ and any(abs(q[0] - m) < 14 for m, _ in WS)}
    L['SkyEvening'], L['SkyDay'] = sky[True], sky[False]
    [win3(c, m, y, False) for m, y in WS]; bulbs = []; garland(c, x0 + 4, cx - AL - 1, 29, 4, bulbs); garland(c, cx + AL + 1, x1 - 4, 29, 4, bulbs)
    L['BulbGlow'] = {(a + i, b + j): c.d[a + i, b + j] for a, b in bulbs for i in (-1, 0) for j in (-1, 0, 1) if (a + i, b + j) not in L['Shelf']}
    for i in range(62): tint(c, cx - 30 + i, 34, .35); tint(c, cx - 30 + i, 35, .2)
    cabinet(c, cx, 12, ''); poster2(c, DX_ - 21, 40); rug2(c, cx, 90, 124, 64, ('5E2E3C', '34506A', '94504A', 'D2AE78'))
    cush4(c, cx + 30, kb + 1, ('4A6248', '6E8C62', '92AE80')); plate(c, cx - 30, kb); outline(c, set())
    for (x, y), a in SHA.items(): C.mix(c, x, y, '1E1634', a)
    L['Back'] = {q: v for q, v in c.d.items() if tuple(v) != dark}
    b = beam_(R, [m for m, _ in WS], True)[6]; B = [(x, y) for y in range(86, 140) for x in range(x0, x1) if b(x, y)]
    L['BeamEvening'] = {q: (*X('FF9A50'), 62) for q in B}; L['BeamDay'] = {q: (*X('FFE2A0'), 70) for q in B}
    return L, bulbs
def menu(): # TV ekranındaki kaset seçimi, 160x130 (ekrana 5 kat ince)
    tv2.W, tv2.H = 160, 130; L = {}; t = C()
    for j in range(130):
        for i in range(160):
            u, v = min(i, 159 - i), min(j, 129 - j)
            if u < 7 and v < 7 and (7 - u) ** 2 + (7 - v) ** 2 > 49: continue
            d = (((i - 80) / 80) ** 2 + ((j - 65) / 65) ** 2) ** .5; t.p(i, j, tuple(w * (1.35 - .55 * min(1, d)) * (.86 if j % 2 == 0 else 1) for w in X('20264A')))
    L['Back'] = t.d
    for x, k in zip((5, 36, 67, 98, 129), 'rboyg'):
        q = C(); large(q, x, 50, k)
        if k != 'o':
            L['Found' + k.upper()] = dict(q.d) # kaseti bulununca kilitsiz
            for u, col in list(q.d.items()): m = sum(col) / 3; q.d[u] = tuple(col[n] * .22 + X('20264A')[n] * .55 + m * .05 for n in range(3))
            q.r(x + 6, 54, 14, 14, '262C4C') # etiketin üstü kapanır, yalnız kilit görünür
            q.r(x + 9, 60, 8, 7, 'A8B0D0'); q.r(x + 10, 56, 6, 4, 'A8B0D0'); q.r(x + 11, 57, 4, 3, '2A3050'); q.r(x + 12, 62, 2, 3, '2A3050')
        L['Cas' + k.upper()] = q.d
    f = C(); f.r(64, 47, 32, 1, 'FFF6C8'); f.r(64, 76, 32, 1, 'FFF6C8'); f.r(64, 47, 1, 30, 'FFF6C8'); f.r(95, 47, 1, 30, 'FFF6C8'); [f.r(80 - i, 82 + i, 2 * i, 1, 'FFF6C8') for i in range(1, 6)]
    L['Frame'] = f.d; w = C(); [w.p(i, j, 'EAF0FF') for i, j in t.d]; L['Flash'] = w.d; return L
def sit(pal): # 20x28, taban altta
    tv2.W, tv2.H = 20, 28; fr = []
    for dy in (0, 1):
        c = C(); h = cocuk_ev.HA['b']
        for rows_, x, y in ((SIT, 1, 17), (h, 2, 18 - len(h) + dy)):
            for j, r in enumerate(rows_):
                for i, ch in enumerate(r):
                    if ch != '.' and ch in pal: c.p(x + i, y + j, pal[ch])
        fr.append(c.d)
    return fr
if __name__ == '__main__':
    kg, kp = kid(); L, bulbs = build_layers(); ORD = ['Back', 'SkyDay', 'SkyEvening', 'BeamDay', 'BeamEvening', 'BulbGlow', 'Shelf', 'Tv', 'ScreenOn', 'Desk', 'DeskGlow', 'Bag', 'Chair', 'Bed', 'Nightstand', 'LampGlow', 'Chest', 'Castle', 'Truck', 'Cushion', 'PadFloor', 'PadCable']
    assert set(ORD) == set(L), set(ORD) ^ set(L); print({n: len(L[n]) for n in ORD}, bulbs)
    ase('HomeRoom', W0, H0, [(n, [L[n]]) for n in ORD]); M_ = menu(); ase('HomeTvMenu', 160, 130, [(n, [d]) for n, d in M_.items()])
    ase('HomeSit', 20, 28, [('Body', sit(kp))]); ase('HomeSitWhite', 20, 28, [('Body', sit({**cocuk_ev.WHITE, **cocuk_ev.WCOL['B']}))])
    # denetim: gündüz hâli düz birleştirme, oturan çocukla
    P = {}
    for n in ('Back', 'SkyDay', 'BeamDay', 'Shelf', 'Tv', 'Desk', 'Bag', 'Chair', 'Bed', 'Nightstand', 'Castle', 'Truck', 'Chest', 'Cushion', 'PadCable'):
        for q, v in L[n].items(): a = v[3] / 255 if len(v) > 3 else 1; o = P.get(q, (0, 0, 0)); P[q] = tuple(o[t] * (1 - a) + v[t] * a for t in range(3))
    for (x, y), v in sit(kp)[0].items(): P[cx - 10 + x, 136 - 28 + y] = v
    big([[P.get((x, y), (14, 11, 22)) for x in range(W0)] for y in range(H0)], 'docs/mockups/5d/oda/parca_denetim.png', 4)
