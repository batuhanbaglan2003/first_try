# Ev önü → Unity: EvOnu (arka plan ve eşya katmanları, ışığı çizimde), EvKargo (kurye, araç, paket, ışıklar), EvDuman.
# python Tools/aseprite/task_5d/esya/ev_onu_oyun.py <denetim klasörü>
import math, sys
import parcala
from parcala import ase
import ev_onu as E
from kargo_parca import *
CHK = sys.argv[1]
REAL = E.shadow
ITEMS = [('Bike', lambda c: bike(c, 262, DB + 9)), ('Tree', lambda c: tree(c, 44, 176)), ('BushA', lambda c: bush(c, 352, 168, 20, 11, 6, ('E8E0F0', 'FFFFFF'))),
    ('BushB', lambda c: bush(c, 378, 176, 17, 10, 7, ('E8E0F0', 'FFFFFF'))), ('BushC', lambda c: bush(c, 92, 158, 11, 7, 9)),
    ('Fence', lambda c: fence(c, YF)), ('Mailbox', lambda c: mailbox(c, 242, YF + 7)), ('Lamp', lambda c: streetlamp(c, 352, YS + 14))]
def base(op): # ev, bahçe, yol; eşyaların yalnız yerdeki gölgesi
    names = ('bike', 'tree', 'bush', 'mailbox', 'streetlamp', 'fence'); keep = {n: getattr(E, n) for n in names}
    for n in names: setattr(E, n, lambda *a, **k: None)
    c = E.scene(op); [setattr(E, n, f) for n, f in keep.items()]
    args = []; E.shadow = lambda c, *a: args.append(a); d, em_ = dict(c.d), set(EM)
    for _, f in ITEMS: f(c)
    c.d = d; EM.clear(); EM.update(em_); [REAL(c, *a) for a in args]; return c
pix = lambda c, op: {(x, y): v for y, r in enumerate(lit(c, op)) for x, v in enumerate(r)}
c = base(0); P0 = pix(c, 0); L = [('Back', P0)]; E.shadow = lambda *a: None
prev = P0
for n, f in ITEMS: # her eşya, eklenince değişen piksellerdir
    old = dict(c.d); f(c); cur = pix(c, 0); L.append((n, {q: v for q, v in cur.items() if c.d.get(q) is not old.get(q)}))
E.shadow = REAL; full = {}
for _, d in L: full.update(d)
big([[full[x, y] for x in range(W)] for y in range(H)], CHK + '/evonu.png', 2)
for op in (1, 2, 3): d = pix(base(op), op); L.append((f'Door{op}', {q: v for q, v in d.items() if v != P0[q] and q[1] < 168 + UP}))
ase('EvOnu', W, H, [(a, [d]) for a, d in L])
# ---- kurye 28x34, ayak ortada altta; sağa bakışı çevrilir
at = lambda g, dx, dy: {(x + dx, y + dy): v for (x, y), v in g.items()}
CO = [courier('s', 0, True), courier('s', 1, True)] + [courier('b', i, True) for i in range(4)] + [courier('b', -1, True)] + [courier('b', i) for i in range(4)] + [courier('b')] + [courier('f', i) for i in range(4)] + [courier('s', 0), courier('s', 1)]
def low(g, w, h, px=8): b = max(y for _, y in g); return at(g, w // 2 - px, h - 1 - b)
def ground(g, w, h, rx, ry, px=8): # yerdeki yumuşak gölgesiyle; tuvalin altı ayaktan ry satır aşağıda
    b = low(g, w, h - ry, px); d = {}
    for j in range(-ry, ry + 1):
        for i in range(-rx, rx + 1):
            if (i / (rx + .5)) ** 2 + (j / (ry + .4)) ** 2 <= 1: d[w // 2 + i, h - 1 - ry + j] = (30, 22, 52, 105)
    d.update(b); return d
ase('EvKurye', 28, 36, [('Body', [ground(g, 28, 36, 7, 2) for g in CO])], .1)
ase('EvArac', 112, 64, [('Body', [ground(g, 112, 64, 54, 4, 52) for g in [van(i) for i in range(5)] + [van(0, False)]])], .1)
beam = {}
for i in range(70):
    for j in range(-3 - i // 6, 4 + i // 5): k = round((1 - i / 70) * 10) / 10; beam[71 - i, 16 + j] = (255, 214, 120, int(80 * k))
ase('EvFar', 72, 34, [('Body', [beam])])
ase('EvPaket', 24, 20, [('Closed', [ground(pack(), 24, 20, 10, 2, 9)])])
ring = []
for r in (4, 6, 8, 10): ring.append({(12 + round(s * r * math.cos(a * .12)), 8 + round(r * math.sin(a * .12))): X('FFF2C0') for a in range(-6, 7) for s in (-1, 1)})
ase('EvZil', 24, 17, [('Body', ring)], .1)
sm = []
for t in range(36): # baca dumanı, başa kusursuz döner
    d = {}
    for n in range(4):
        k = (t + n * 9) % 36; x, y, r = round(12 + k * .35 + 2 * math.sin(k * .3 + n)), round(38 - k * .95), 1 + k // 9; a = int(255 * max(0, .5 - k * .0138))
        for j in range(-r, r + 1):
            for i in range(-r, r + 1):
                if i * i + j * j <= r * r + .5 and a: d[x + i, y + j] = (214, 186, 190, a)
    sm.append(d)
ase('EvDuman', 36, 42, [('Body', sm)], .2)
px = [[X('6A6078')] * (19 * 30) for _ in range(140)]
for i, g in enumerate(CO):
    for (x, y), v in low(g, 28, 34).items(): px[y + 2][i * 30 + x] = v
for (x, y), v in low(van(1), 112, 60, 52).items(): px[y + 40][x + 4] = v
for (x, y), v in low(pack(), 24, 20, 9).items(): px[y + 80][x + 130] = v
big(px, CHK + '/parca.png', 3)
