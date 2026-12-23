# Bitmiş kaseti yeniden oynama: TV ekranındaki seçimin taslakları (160x130). Karakterler oyunun kendi çizimleri, renkle boyanır.
# python Tools/aseprite/task_5d/esya/tekrar.py oyun → Assets/Art/Aseprite/HomeTekrar (B, kanal)
# python Tools/aseprite/task_5d/esya/tekrar.py <TV ekran görüntüsü.png> → docs/mockups/5d/ev2/tekrar_*.png
import os, subprocess, sys, tempfile
sys.path.insert(0, 'Tools/aseprite')
from donus import load, big, C, X
from sandik import rgba, ASE
from kaset import large, KC
from task_p_panel_mockup import FONT_5X7
import tv2
W, H, CREAM = 160, 130, X('FFF6C8')
BOSS = dict(r='BossBrawler', b='BossQueen', y='BossRacer', g='BossShroom'); ROOM = dict(r='BossRoomDev', b='BossRoomVezir', y='BossRoomYarisci', g='BossRoomMantar')
HUE = dict(r='FF5060', b='4E8CFF', y='FFC838', g='4EE08C')
T = tempfile.mkdtemp(); CACHE = {}
def spr(n, *layers):
    if (n, layers) not in CACHE:
        f = f'{T}/{n}{len(layers)}.png'; subprocess.run([ASE, '-b', *sum((['--layer', a] for a in layers), []), f'Assets/Art/Aseprite/{n}.aseprite', '--frame-range', '0,0', '--save-as', f], capture_output=True); CACHE[n, layers] = rgba(f)
    im = CACHE[n, layers]; q = [(x, y) for y, r in enumerate(im) for x, v in enumerate(r) if v[3] > 128]; a, b = min(p[0] for p in q), min(p[1] for p in q)
    return {(x - a, y - b): im[y][x][:3] for x, y in q}, max(p[0] for p in q) - a + 1, max(p[1] for p in q) - b + 1
def tinted(d, k): # oyundaki gibi: gri × renk, parlak yerler beyaza yakın kalır
    h = X(HUE[k]); o = {}
    for q, v in d.items(): m = sum(v) / 765; w = max(0, m - .72) * 1.5; o[q] = tuple(min(255, (v[t] * h[t] / 255) * (1 - w) + 255 * w) for t in range(3))
    return o
def back(k=None): # ekranın zemini; k: kasetin rengine çalar
    px = []
    for j in range(H):
        r = []
        for i in range(W):
            u, v = min(i, W - 1 - i), min(j, H - 1 - j)
            if u < 7 and v < 7 and (7 - u) ** 2 + (7 - v) ** 2 > 49: r.append((22, 24, 40)); continue
            d = (((i - 80) / 80) ** 2 + ((j - 65) / 65) ** 2) ** .5; b = X('20264A'); h = X(HUE[k]) if k else b; s = .16 if k else 0
            r.append(tuple((b[t] * (1 - s) + h[t] * s) * (1.35 - .55 * min(1, d)) for t in range(3)))
        px.append(r)
    return px
def put(px, d, x, y, box=None, dim=1):
    a0, b0, a1, b1 = box or (0, 0, W, H)
    for (i, j), v in d.items():
        if a0 <= x + i < a1 and b0 <= y + j < b1: o = X('20264A'); px[y + j][x + i] = tuple(v[t] * dim + o[t] * (1 - dim) for t in range(3))
def rect(px, x, y, w, h, c): [px[b].__setitem__(a, X(c) if isinstance(c, str) else c) for b in range(max(0, y), min(H, y + h)) for a in range(max(0, x), min(W, x + w))]
def frame(px, x, y, w, h, c): rect(px, x, y, w, 1, c); rect(px, x, y + h - 1, w, 1, c); rect(px, x, y, 1, h, c); rect(px, x + w - 1, y, 1, h, c)
def text(px, s, cx, y, c=CREAM, left=False):
    x = cx if left else cx - (len(s) * 6 - 1) // 2
    for ch in s:
        for j, r in enumerate(FONT_5X7[ch]):
            for i, b in enumerate(r):
                if b == '1': rect(px, x + i, y + j + 1, 1, 1, '10142C'); px[y + j][x + i] = c
        x += 6
def tape(k): tv2.W, tv2.H = 40, 40; c = C(); large(c, 0, 0, k); return c.d
def arrow(px, x, y, s): [rect(px, x + s * i - (s < 0), y - 4 + i, 1, 9 - 2 * i, CREAM) for i in range(5)]
def squad(px, k, cx, b, box, dim=1): # üç düşman, ayakları b'de
    for n, dx, dy in (('Splitter', -9, -19), ('Shooter', 10, -17), ('Runner', 0, 0)):
        d, w, h = spr(n); put(px, tinted(d, k), cx + dx - w // 2, b + dy - h, box, dim)
def cabinet(): return spr('EvSalon', 'Arcade', 'ArcadeGlow', 'ArcadeScreenGlow')
def boss(px, k, cx, b, box, dim=1): d, w, h = spr(BOSS[k]); put(px, tinted(d, k), cx - w // 2, b - h, box, dim)
def machine(px, cx, b, box, dim=1, top=None): d, w, h = cabinet(); put(px, d, cx - w // 2, b - h if top is None else top, box, dim)
def pic(px, i, k, x, y, w, h, dim): # bir seçeneğin resmi, kutuya kırpılır
    box = (x, y, x + w, y + h); cx = x + w // 2
    if i == 0: hh = spr(BOSS[k])[2]; boss(px, k, cx, y + 3 + hh if hh > h - 4 and k != 'y' else y + (h + hh) // 2, box, dim)
    elif i == 1 and h > 30: squad(px, k, cx, y + h - 3, box, dim)
    elif i == 1: d, a, b = spr('Runner'); put(px, tinted(d, k), cx - a // 2, y + (h - b) // 2, box, dim)
    else: machine(px, cx, 0, box, dim, y + 3 if cabinet()[2] > h - 4 else y + (h - cabinet()[2]) // 2)
NAMES = ('BOSS', 'DALGALAR', 'ARCADE')
def optA(k, s): # üç etiket yan yana, üstte kaset
    px = back(); put(px, tape(k), 67, 13)
    for i in range(3):
        x, y, w, h = 8 + i * 49, 52 - 3 * (i == s), 46, 46; d, m, l = KC[k]
        rect(px, x, y, w, h, O_); rect(px, x + 1, y + 1, w - 2, h - 2, m if i == s else d); rect(px, x + 3, y + 3, w - 6, h - 6, '141A36'); pic(px, i, k, x + 3, y + 3, w - 6, h - 6, 1 if i == s else .4)
        if i == s: frame(px, x - 2, y - 2, w + 4, h + 4, CREAM)
    text(px, NAMES[s], 8 + s * 49 + 23, 104); return px
O_ = '10142C'
def optB(k, s): # kanal gibi: ekranın tamamı seçilen oyunun görüntüsü
    px = back(k); im = spr(ROOM[k], 'Floor') if s < 2 else None
    if s < 2:
        d, w, h = im; ox, oy = w // 2 - 80, h // 2 - 70
        for (i, j) in [(i, j) for j in range(H) for i in range(W)]:
            v = d.get((i + ox, j + oy))
            if v and px[j][i] != (22, 24, 40): e = (((i - 80) / 80) ** 2 + ((j - 60) / 65) ** 2) ** .5; m = sum(v) / 765; h_ = X(HUE[k]); px[j][i] = tuple(min(255, ((30, 34, 66)[t] + h_[t] * m * 2.1) * (1.12 - .4 * min(1.2, e))) for t in range(3))
    if s == 0: boss2(px, k)
    elif s == 1:
        for n, x, b in (('Runner', 44, 56), ('Splitter', 80, 46), ('Shooter', 116, 58), ('Runner', 62, 86), ('Splitter', 104, 88)): d, w, h = spr(n); shade(px, x, b, w); put(px, tinted(d, k), x - w // 2, b - h)
    else: shade(px, 80, 96, 40); machine(px, 80, 97, None)
    for j in range(104, H): # alt şerit: ad ve kaçıncı kanal olduğu
        for i in range(W):
            if px[j][i] != (22, 24, 40): px[j][i] = tuple(t * .28 + q * .72 for t, q in zip(px[j][i], X('141A36')))
    text(px, NAMES[s], 80, 109); [rect(px, 72 + i * 7, 121, 3, 3, CREAM if i == s else '58608C') for i in range(3)]
    arrow(px, 148, 60, 1); arrow(px, 12, 60, -1); return px
def shade(px, cx, b, w): [px[b + j].__setitem__(i, tuple(t * .55 for t in px[b + j][i])) for j in range(-3, 3) for i in range(cx - w // 2, cx + w // 2) if ((i - cx) / (w / 2)) ** 2 + (j / 3) ** 2 < 1]
def boss2(px, k): shade(px, 80, 88, 44); boss(px, k, 80, 90, None)
def optC(k, s): # solda iki kat büyük kaset, sağda liste
    px = back(); t = tape(k); put(px, {(2 * i + a, 2 * j + b): v for (i, j), v in t.items() for a in (0, 1) for b in (0, 1)}, 5, 40)
    for i in range(3):
        y = 13 + i * 36; d, m, l = KC[k]; on = i == s; x = 64 - 2 * on
        rect(px, x, y, 90 + 2 * on, 32, O_); rect(px, x + 1, y + 1, 88 + 2 * on, 30, d if on else '1A2044'); pic(px, i, k, x + 2, y + 2, 30, 28, 1 if on else .45); text(px, NAMES[i], x + 36, y + 12, CREAM if on else X('7078A4'), True)
        if on: frame(px, x - 2, y - 2, 96, 36, CREAM)
    return px
def tv(shot, p): # oyunun görüntüsüne yerleştir
    o = [r[:] for r in shot]; x0, x1, y0, y1 = 241, 549, 69, 319
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = p[(y - y0) * H // (y1 - y0)][(x - x0) * W // (x1 - x0)]; o[y][x] = tuple(min(255, t * (.9 if y % 2 else 1.04)) for t in v) if v != (22, 24, 40) else o[y][x]
    return [r[150:640] for r in o[8:368]]
def grid(ims, n, gap=6):
    out = []
    for a in range(0, len(ims), n):
        g = ims[a:a + n]; out += [[(18, 14, 26)] * ((len(g[0][0]) + gap) * n + gap)] * gap
        for y in range(len(g[0])): out.append(sum(([(18, 14, 26)] * gap + im[y] for im in g), []) + [(18, 14, 26)] * gap)
    return out + [out[0]] * gap
NONE = (22, 24, 40) # ekranın köşeleri
def pic2(f): # boş tuvale çizer, yalnız çizilen pikseller
    px = [[None] * W for _ in range(H)]; f(px); return {(i, j): v for j, r in enumerate(px) for i, v in enumerate(r) if v}
def strip(px):
    for j in range(104, H):
        for i in range(W):
            if px[j][i] != NONE: px[j][i] = tuple(t * .28 + q * .72 for t, q in zip(px[j][i], X('141A36')))
    return {(i, j): v for j, r in enumerate(px) for i, v in enumerate(r) if v != NONE}
def shadow(d, cx, b, w): d.update({(i, b + j): (8, 10, 34, 115) for j in range(-3, 3) for i in range(cx - w // 2, cx + w // 2) if ((i - cx) / (w / 2)) ** 2 + (j / 3) ** 2 < 1})
def floor(k):
    px = back(k); d, w, h = spr(ROOM[k], 'Floor'); ox, oy = w // 2 - 80, h // 2 - 70; c = X(HUE[k])
    for j in range(H):
        for i in range(W):
            v = d.get((i + ox, j + oy))
            if v and px[j][i] != NONE: e = (((i - 80) / 80) ** 2 + ((j - 60) / 65) ** 2) ** .5; m = sum(v) / 765; px[j][i] = tuple(min(255, ((30, 34, 66)[t] + c[t] * m * 2.1) * (1.12 - .4 * min(1.2, e))) for t in range(3))
    return strip(px)
def game(): # arcade ekranındakiler bir piksel sağa kayar
    d, w, h = cabinet(); o = dict(d); scr = [q for q in d if 9 <= q[0] <= w - 10 and 18 <= q[1] <= 37]; bg = max(set(d[q] for q in scr), key=lambda v: sum(d[q] == v for q in scr))
    for q in scr: v = d.get((q[0] - 1, q[1]), bg) if q[0] > 9 else bg; o[q] = v if max(v) - min(v) > 90 or min(v) > 170 else (d[q] if not (max(d[q]) - min(d[q]) > 90 or min(d[q]) > 170) else bg)
    return d, o, w, h
def assets():
    import random
    from parcala import ase
    L = []; a, b, w, h = game()
    for k in 'rbyg':
        K = k.upper(); d, bw, bh = spr(BOSS[k]); d = tinted(d, k); fr = []
        for f in (0, 1): o = {}; shadow(o, 80, 88, 44); o.update({(80 - bw // 2 + i, 90 - bh - f + j): v for (i, j), v in d.items()}); fr.append(o)
        L += [('Room' + K, [floor(k)] * 2), ('Arc' + K, [strip(back(k))] * 2), ('Boss' + K, fr)]; fr = []
        for f in (0, 1):
            o = {}
            for n_, (n, x, y) in enumerate((('Runner', 44, 56), ('Splitter', 80, 46), ('Shooter', 116, 58), ('Runner', 62, 86), ('Splitter', 104, 88))):
                e, ew, eh = spr(n); shadow(o, x, y, ew); o.update({(x - ew // 2 + i, y - eh - (f + n_) % 2 + j): v for (i, j), v in tinted(e, k).items()})
            fr.append(o)
        L.append(('Squad' + K, fr))
    fr = []
    for m in (a, b): o = {}; shadow(o, 80, 96, 40); o.update({(80 - w // 2 + i, 97 - h + j): v for (i, j), v in m.items()}); fr.append(o)
    L.append(('Machine', fr)); two = lambda n, f: L.append((n, [pic2(f)] * 2))
    for n, t in (('NameBoss', 'BOSS'), ('NameWaves', 'WAVES'), ('NameDalga', 'DALGALAR'), ('NameArcade', 'ARCADE')): two(n, lambda px: text(px, t, 80, 109))
    for s in range(3): two(f'Dots{s}', lambda px: [rect(px, 72 + i * 7, 121, 3, 3, CREAM if i == s else '58608C') for i in range(3)])
    two('Arrows', lambda px: (arrow(px, 148, 60, 1), arrow(px, 12, 60, -1))); R = random.Random(4); m = back()
    L.append(('Snow', [{(i, j): (v, v, min(255, v + 14)) for j in range(H) for i in range(W) if m[j][i] != NONE for v in ((40, 90, 150, 215)[R.randrange(4)] if j % 2 else R.randrange(30, 120),)} for _ in (0, 1)]))
    ase('HomeTekrar', W, H, L, .3)
if __name__ == '__main__':
    if sys.argv[1] == 'oyun': assets(); sys.exit()
    shot = load(sys.argv[1], 2); D = 'docs/mockups/5d/ev2/tekrar_'
    big(grid([tv(shot, f('b', 0)) for f in (optA, optB, optC)], 3), D + '1_yan_yana.png', 1)
    for n, f in (('2_a_etiket', optA), ('3_b_kanal', optB), ('4_c_liste', optC)): big(grid([f('b', 0), f('b', 1), f('b', 2), f('r', 0), f('y', 0), f('g', 1)], 3), D + n + '.png', 3)
