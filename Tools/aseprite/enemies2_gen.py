# Düşmanların çizimleri (GDD 0.31+): bozuk konsol teması, böcek yok, canlı 4 kare animasyonlar ve Matkap Kapsül Dasher.
# Normal düşmanlar 24x24, güçlüler 32x32, kalabalık gelenler küçük. Sağa bakar (oyunda aynalanır), beyaz çizilir.
# Kullanım: python enemies2_gen.py önizleme.png            (sadece önizleme, oyundaki dosyalara dokunmaz)
#           python enemies2_gen.py --write Runner Shooter    (adı verilenlerin .aseprite dosyasını yazar)
import math, sys
from common import compose, write_aseprite, preview, ellipse, shift

# ---------- yardımcılar ----------
def rect(px, x0, y0, x1, y1, c='W'):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[(x, y)] = c

def disc(px, cx, cy, r, c='W'):
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r:
                px[(x, y)] = c

def poly(px, pts, c='W'):
    """Dolu çokgen (çift-tek kuralı)."""
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        yc = y + 0.5
        xs = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            if (y0 <= yc < y1) or (y1 <= yc < y0):
                xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(int(math.ceil(a - 0.5)), int(math.floor(b - 0.5)) + 1):
                px[(x, y)] = c

def put(px, pts, c):
    for p in pts: px[p] = c

def shade_left(px, col=1):
    """Gövdenin sol kenarındaki beyazları açık gölge yapar (ışık sol üstten)."""
    rows = {}
    for (x, y), c in px.items():
        if c == 'W': rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        for x in sorted(xs)[:col]: px[(x, y)] = 'L'

# ---------- ayrıntı turu (0.35+) ----------
LOOK = 0   # göz takibi: +1 aşağı (oyuncu altta), -1 yukarı; simetrik düşmanların gözleri buna göre kayar

def looking(dy, fn):
    """fn()'i gözler dy kadar kaymış olarak çizer."""
    global LOOK
    old, LOOK = LOOK, dy
    try: return fn()
    finally: LOOK = old

def volume(img):
    """Hacim: gövdenin alt kenarındaki beyazlar açık gölge, alttan ikinci sıra yer yer ara ton; üst kenar parlak kalır."""
    out = dict(img)
    body = lambda q: q in img and img[q] != 'O'
    for (x, y), c in img.items():
        if c != 'W': continue
        if not body((x, y + 1)): out[(x, y)] = 'L'
        elif not body((x, y + 2)) and (x + y) % 2 == 0: out[(x, y)] = 'L'
        elif not body((x + 1, y)) and body((x, y - 1)): out[(x, y)] = 'L'
    return out

def helmet_dome(px, cx, hy, rx=6.3, ry=5.0):
    for y in range(hy - 4, hy + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - hy - 1) / ry) ** 2 <= 1: px[(x, y)] = 'W'

# ---------- Koşucu: bozuk piyon (canlı 4 kare yürüyüş, 3 yön) ----------
def runner(step):
    px = {}
    body_bob = 1 if step in (1, 3) else 0
    head_bob = body_bob
    lean = 1 if step in (0, 2) else 0

    fx, fl, bx, bl = [(14, 1, 7, 0), (11, 0, 10, 0), (7, 0, 14, 1), (10, 0, 11, 0)][step]
    rect(px, bx, 18 + body_bob, bx + 1, 22 - bl, 'S')
    rect(px, bx, 22 - bl, bx + 2, 22 - bl, 'S')
    rect(px, fx, 18 + body_bob, fx + 1, 22 - fl, 'W')
    rect(px, fx, 22 - fl, fx + 2, 22 - fl, 'S')

    x0 = 8 + lean
    rect(px, x0, 13 + body_bob, x0 + 8, 19 + body_bob)
    rect(px, x0, 18 + body_bob, x0 + 8, 18 + body_bob, 'S')
    rect(px, x0 + 4, 14 + body_bob, x0 + 4, 17 + body_bob, 'L')

    if step == 0:
        rect(px, x0 - 2, 14 + body_bob, x0 - 1, 16 + body_bob, 'S')
        rect(px, x0 + 6, 15 + body_bob, x0 + 8, 16 + body_bob, 'W')
        put(px, [(x0 + 9, 15 + body_bob), (x0 + 9, 16 + body_bob)], 'L')
    elif step == 1:
        rect(px, x0 - 1, 14 + body_bob, x0 - 1, 16 + body_bob, 'S')
        rect(px, x0 + 8, 14 + body_bob, x0 + 10, 15 + body_bob, 'W')
        put(px, [(x0 + 11, 14 + body_bob), (x0 + 11, 15 + body_bob)], 'L')
    elif step == 2:
        rect(px, x0 - 2, 15 + body_bob, x0 - 1, 17 + body_bob, 'S')
        rect(px, x0 + 8, 14 + body_bob, x0 + 10, 15 + body_bob, 'W')
        put(px, [(x0 + 11, 14 + body_bob), (x0 + 11, 15 + body_bob)], 'L')
    else:
        rect(px, x0 - 1, 14 + body_bob, x0 - 1, 16 + body_bob, 'S')
        rect(px, x0 + 7, 14 + body_bob, x0 + 9, 15 + body_bob, 'W')
        put(px, [(x0 + 10, 14 + body_bob), (x0 + 10, 15 + body_bob)], 'L')

    shade_left(px)
    hx, hy = 12 + lean, 6 + head_bob
    helmet_dome(px, hx, hy)
    rect(px, hx - 6, hy + 1, hx - 5, hy + 6, 'W')
    rect(px, hx + 5, hy + 1, hx + 6, hy + 6, 'W')
    rect(px, hx - 6, hy + 1, hx + 6, hy + 1, 'S')
    rect(px, hx - 4, hy + 2, hx + 4, hy + 6, 'E')
    put(px, [(hx, hy + 4), (hx + 1, hy + 4), (hx + 3, hy + 4), (hx + 4, hy + 4)], 'W')
    static_pts = [
        [(hx - 3, hy + 3), (hx - 2, hy + 6), (hx + 2, hy + 6)],
        [(hx - 3, hy + 5), (hx - 1, hy + 3), (hx + 3, hy + 6)],
        [(hx - 2, hy + 3), (hx - 3, hy + 6), (hx + 1, hy + 6)],
        [(hx - 3, hy + 4), (hx - 2, hy + 5), (hx + 2, hy + 6)],
    ][step]
    put(px, static_pts, 'S')
    cdx = -1 if step in (0, 2) else 0
    rect(px, hx - 1 + cdx, hy - 5, hx + cdx, hy - 3, 'L')
    put(px, [(hx - 5, hy - 1), (hx - 4, hy - 2)], 'L')

    gl_cfg = [
        ([(hx - 8, hy + 2), (hx - 8, hy + 3)], 'W'),
        ([(hx - 9, hy + 3), (hx - 8, hy + 4)], 'L'),
        ([(hx - 8, hy + 1), (hx - 9, hy + 2)], 'W'),
        ([(hx - 8, hy + 3), (hx - 9, hy + 4)], 'S'),
    ][step]
    put(px, gl_cfg[0], gl_cfg[1])
    if step in (0, 2):
        put(px, [(hx + 8, hy + 3)], 'L')
    return compose(24, 24, px)

def runner_fb(view, step):
    """Piyon önden (down) ya da arkadan (up), canlı 4 kare koşu."""
    px = {}
    body_bob = 1 if step in (1, 3) else 0
    head_bob = body_bob
    lifts = [(2, 0), (0, 0), (0, 2), (0, 0)][step]
    for (lx, lift) in zip((9, 13), lifts):
        rect(px, lx, 18 + body_bob, lx + 1, 22 - lift, 'W')
        rect(px, lx, 22 - lift, lx + 1, 22 - lift, 'S')
    rect(px, 8, 13 + body_bob, 15, 18 + body_bob)
    rect(px, 8, 18 + body_bob, 15, 18 + body_bob, 'S')
    sw = [2, 0, -2, 0][step]
    rect(px, 6, 14 + body_bob + sw // 2, 7, 17 + body_bob + sw // 2, 'W')
    rect(px, 16, 14 + body_bob - sw // 2, 17, 17 + body_bob - sw // 2, 'W')
    put(px, [(6, 17 + body_bob + sw // 2), (17, 17 + body_bob - sw // 2)], 'S')
    if view == 'down':
        rect(px, 11, 14 + body_bob, 12, 17 + body_bob, 'L')
        put(px, [(11, 18 + body_bob), (12, 18 + body_bob)], 'L')
    else:
        bp_dy = 1 if step in (1, 2) else 0
        rect(px, 9, 14 + bp_dy, 14, 17 + bp_dy, 'L')
        rect(px, 9, 17 + bp_dy, 14, 17 + bp_dy, 'S')
        put(px, [(10, 15 + bp_dy), (13, 15 + bp_dy)], 'S')
    shade_left(px)
    hy = 6 + head_bob
    helmet_dome(px, 11.5, hy)
    rect(px, 5, hy + 1, 6, hy + 6, 'W'); rect(px, 17, hy + 1, 18, hy + 6, 'W')
    rect(px, 5, hy + 1, 18, hy + 1, 'S')
    if view == 'down':
        rect(px, 7, hy + 2, 16, hy + 6, 'E')
        put(px, [(9, hy + 4), (10, hy + 4), (13, hy + 4), (14, hy + 4)], 'W')
        st = [[(8, hy + 3), (12, hy + 6)], [(15, hy + 3), (11, hy + 6)],
              [(8, hy + 5), (15, hy + 5)], [(12, hy + 3), (15, hy + 6)]][step]
        put(px, st, 'S')
    else:
        rect(px, 7, hy + 2, 16, hy + 5, 'W')
        rect(px, 7, hy + 5, 16, hy + 5, 'S')
        put(px, [(8, hy + 3), (15, hy + 3)], 'L')
    cdx = 1 if step == 0 else (-1 if step == 2 else 0)
    rect(px, 11 + cdx, hy - 4, 12 + cdx, hy - 2, 'L')
    put(px, [(6, hy - 1), (7, hy - 2)], 'L')
    gl_x = 19 + (step % 2)
    put(px, [(gl_x, hy + 2 + (step % 2)), (gl_x, hy + 3 + (step % 2))], 'W' if step in (0, 2) else 'L')
    return compose(24, 24, px)

# ---------- Nişancı: bozuk taret (bekleme 2, ateş 1); namlu ayrı katman ----------
def shooter(kind):
    px = {}
    bob = 1 if kind == 'idle1' else 0
    fire = (kind == 'fire')
    leg_spread = 1 if fire else 0
    for lx, sgn in ((8, -1), (14, 1)):
        x = lx + sgn * leg_spread
        rect(px, x, 18 + (1 if fire else 0), x + 1, 21, 'S')
        rect(px, x - 1, 22, x + 2, 22, 'S')
    dy = 1 if (bob or fire) else 0
    dx = -1 if fire else 0
    for y in range(8 + dy, 19 + dy):
        for x in range(4 + dx, 21 + dx):
            if ((x + 0.5 - (12 + dx)) / 7.5) ** 2 + ((y + 0.5 - (14 + dy)) / 5.8) ** 2 <= 1:
                px[(x, y)] = 'W'
    rect(px, 5 + dx, 17 + dy, 19 + dx, 18 + dy, 'S')
    shade_left(px, 2)
    rect(px, 8 + dx, 14 + dy, 16 + dx, 15 + dy, 'E')
    if fire:
        rect(px, 9 + dx, 14 + dy, 15 + dx, 15 + dy, 'W')
    elif bob == 0:
        put(px, [(11, 14 + dy), (12, 14 + dy)], 'W')
    else:
        put(px, [(12, 14 + dy), (13, 14 + dy)], 'W')
    disc(px, 12 + dx, 12 + dy, 2.6, 'S')
    put(px, [(11 + dx, 11 + dy)], 'W' if fire else 'L')
    if fire:
        put(px, [(7 + dx, 9 + dy), (5 + dx, 9 + dy), (4 + dx, 8 + dy)], 'S')
        put(px, [(3 + dx, 8 + dy)], 'W')
    elif bob == 0:
        put(px, [(7, 9), (6, 8)], 'S'); put(px, [(5, 7)], 'W')
    else:
        put(px, [(7, 10), (7, 9)], 'S'); put(px, [(6, 8)], 'L')
    for p in [(16 + dx, 10 + dy), (17 + dx, 10 + dy), (17 + dx, 11 + dy)]: px.pop(p, None)
    if bob or fire:
        put(px, [(18 + dx, 9 + dy)], 'W' if fire else 'L')
    return compose(24, 24, px)

def shooter_gun():
    """Namlu: kanvasın ortasından (12,12) sağa uzanır; oyunda bu noktanın etrafında döner."""
    px = {}
    rect(px, 12, 11, 21, 13, 'W')
    rect(px, 12, 13, 21, 13, 'S')
    rect(px, 17, 11, 17, 13, 'S')
    rect(px, 21, 11, 22, 13, 'L')
    put(px, [(22, 12)], 'E')
    return compose(24, 24, px)

# ---------- Patlayan: fitilli şişkin balon (canlı 4 kare yürüyüş, 3 kare şişme) ----------
def exploder(kind):
    if kind.startswith('walk'):
        step = int(kind[-1])
        rx, ry, cy = [(7.0, 6.5, 13.0), (7.5, 6.0, 14.0), (7.0, 6.5, 13.0), (7.5, 6.0, 14.0)][step]
        body = ellipse(12.0, cy, rx, ry)
        ey = int(cy) - 2 + LOOK
        ex_off = 1 if step == 0 else (-1 if step == 2 else 0)
        rect(body, 13 + ex_off, ey, 13 + ex_off, ey + 2, 'E')
        rect(body, 16 + ex_off, ey, 16 + ex_off, ey + 2, 'E')
        put(body, [(14 + ex_off, ey + 4), (15 + ex_off, ey + 4)], 'E')
        put(body, [(8, int(cy) - 4), (9, int(cy) - 5)], 'W')
        top = int(cy - ry)
        fdx = [-1, 0, 1, 0][step]
        fuse = {(12 + fdx, top - 1): 'S', (13 + fdx, top - 2): 'S', (13 + fdx, top - 3): 'S'}
        sparks = [
            {(14 + fdx, top - 4): 'W', (13 + fdx, top - 5): 'W', (15 + fdx, top - 5): 'L'},
            {(14 + fdx, top - 4): 'W', (12 + fdx, top - 4): 'L', (15 + fdx, top - 4): 'W'},
            {(14 + fdx, top - 4): 'W', (14 + fdx, top - 6): 'W', (16 + fdx, top - 4): 'L'},
            {(13 + fdx, top - 4): 'W', (15 + fdx, top - 5): 'W'},
        ][step]
        feet = {}
        fpos = [((7, 0), (16, 1)), ((9, 0), (14, 0)), ((16, 0), (7, 1)), ((14, 0), (9, 0))][step]
        for fx, lift in fpos:
            rect(feet, fx, int(cy + ry - 0.5), fx + 1, int(cy + ry + 1.0) - lift, 'S')
        return compose(24, 24, {**feet, **body}, fuse, sparks)
    idx = int(kind[-1])
    swell = [0.9, 1.8, 2.6][idx]
    jit = [-1, 1, 0][idx]
    cy = 13.0
    body = ellipse(12.0 + jit * 0.5, cy, 7.0 + swell, 6.5 + swell)
    ey = int(cy) - 2 + LOOK
    if idx >= 1:
        put(body, [(12, ey + 1), (13, ey), (16, ey), (17, ey + 1)], 'E')
        rect(body, 13, ey + 4, 16, ey + 4, 'E')
        put(body, [(14, ey + 4)], 'W')
    else:
        rect(body, 13, ey, 13, ey + 2, 'E'); rect(body, 16, ey, 16, ey + 2, 'E')
        put(body, [(14, ey + 4), (15, ey + 4)], 'E')
    put(body, [(8, int(cy) - 4), (9, int(cy) - 5)], 'W')
    top = int(cy - 6.5 - swell)
    fuse = {(13, top - 1): 'S', (14, top - 2): 'S'}
    spark = {(14, top - 3): 'W', (13, top - 4): 'W', (15, top - 4): 'W'}
    if idx == 2:
        spark.update({(12, top - 3): 'W', (16, top - 3): 'W', (14, top - 5): 'W'})
    return compose(24, 24, body, fuse, spark)

# ---------- Atılan: Matkap Kapsülü, yukarıdan (bekleme 2, atılma 1); oyunda gittiği yöne döner ----------
def dasher(kind):
    px = {}
    dash = (kind == 'dash')
    p = 1 if kind == 'idle1' else 0
    rect(px, 4, 7, 12, 16, 'W')
    rect(px, 4, 14, 12, 16, 'S')
    rect(px, 4, 7, 5, 16, 'L')
    rect(px, 5, 5, 9, 6, 'L'); rect(px, 5, 17, 9, 18, 'S')
    rect(px, 6, 9, 10, 14, 'E')
    if dash:
        put(px, [(8, 10), (9, 11), (9, 12), (8, 13)], 'W')
    else:
        put(px, [(8, 10 + p), (9, 11 + p), (8, 12 + p)], 'W')
    poly(px, [(13, 7), (23, 12), (13, 17)], 'W')
    if dash:
        for x in (14, 17, 20):
            for y in range(8, 16):
                if (x, y) in px: px[(x, y)] = 'L'
    else:
        off = 0 if p == 0 else 1
        for x in (14 + off, 17 + off, 20):
            for y in range(8, 16):
                if (x, y) in px:
                    px[(x, y)] = 'S' if (y + x) % 2 == 0 else 'L'
    jet = {}
    if dash:
        rect(jet, 0, 9, 3, 14, 'W')
        rect(jet, 0, 10, 1, 13, 'L')
    else:
        rect(jet, 2, 9, 3, 14, 'S')
        put(jet, [(1, 10 + p), (1, 13 - p)], 'L')
    return compose(24, 24, jet, px)

# ---------- Mayıncı: tekerlekli bomba robotu (canlı 4 kare yürüyüş, 3 yön) ----------
def miner(step):
    px = {}
    bob = [0, 1, 0, 1][step]
    spoke_angles = [
        [(0, -2), (0, 1), (-1, -1), (1, 0)],
        [(1, -2), (-1, 1), (-1, -2), (1, 1)],
        [(1, -1), (-1, 0), (0, -2), (0, 1)],
        [(-1, -1), (1, 0), (1, -2), (-1, 1)],
    ][step]
    for wx in (7, 17):
        disc(px, wx, 19.5, 3.2, 'S')
        put(px, [(wx + dx, 19 + dy) for dx, dy in spoke_angles], 'L')
        put(px, [(wx, 19)], 'E')
    rect(px, 6, 8 + bob, 20, 16 + bob)
    put(px, [(6, 8 + bob), (20, 8 + bob)], 'L')
    rect(px, 6, 16 + bob, 20, 16 + bob, 'S')
    shade_left(px)
    rect(px, 13, 10 + bob, 19, 14 + bob, 'E')
    put(px, [(14, 11 + bob), (15, 12 + bob), (18, 11 + bob), (17, 12 + bob)], 'W')
    if step == 2: put(px, [(16, 13 + bob)], 'S')
    rect(px, 5, 11 + bob, 6, 15 + bob, 'S')
    by = [14, 15, 17, 18][step]
    bomb = {}
    disc(bomb, 3, by, 2.3, 'E')
    put(bomb, [(2, by - 1)], 'S')
    put(bomb, [(3, by - 3), (4, by - 4)], 'S')
    put(bomb, [(5, by - 5)], 'W' if step % 2 == 0 else 'L')
    adx = [-1, 0, 1, 0][step]
    put(px, [(10, 7 + bob), (10 + adx, 6 + bob), (10 + adx, 5 + bob)], 'S')
    put(px, [(10 + adx, 4 + bob), (11 + adx, 4 + bob)], 'W' if step in (0, 2) else 'L')
    gx = 7 + (step % 2)
    for x in range(gx, gx + 5): px[(x, 12 + bob)] = 'S'
    return compose(24, 24, px, bomb)

def miner_fb(view, step):
    px = {}
    bob = [0, 1, 0, 1][step]
    for wx in (4, 17):
        rect(px, wx, 15, wx + 2, 21, 'S')
        for y in range(15 + (step % 2), 22, 2): px[(wx + 1, y)] = 'E'
    rect(px, 6, 8 + bob, 17, 16 + bob)
    put(px, [(6, 8 + bob), (17, 8 + bob)], 'L')
    rect(px, 6, 16 + bob, 17, 16 + bob, 'S')
    shade_left(px)
    parts = [px]
    if view == 'down':
        rect(px, 8, 10 + bob, 15, 14 + bob, 'E')
        put(px, [(9, 11 + bob), (10, 12 + bob), (14, 11 + bob), (13, 12 + bob)], 'W')
    else:
        rect(px, 9, 11 + bob, 14, 15 + bob, 'S')
        put(px, [(8, 9 + bob), (15, 9 + bob), (8, 15 + bob), (15, 15 + bob)], 'S')
        bomb = {}
        by = [16, 17, 18, 19][step]
        disc(bomb, 11.5, by, 2.3, 'E'); put(bomb, [(11, by - 1)], 'S')
        put(bomb, [(12, by - 3)], 'W' if step % 2 == 0 else 'L')
        parts.append(bomb)
    adx = [-1, 0, 1, 0][step]
    put(px, [(11, 7 + bob), (11 + adx, 6 + bob), (11 + adx, 5 + bob)], 'S')
    put(px, [(11 + adx, 4 + bob), (12 + adx, 4 + bob)], 'W' if step in (0, 2) else 'L')
    return compose(24, 24, *parts)

# ---------- Bölünen: çift görüntü (canlı 4 kare yürüyüş) ----------
def splitter_body(bob):
    px = {}
    for y in range(6 + bob, 19 + bob):
        for x in range(5, 20):
            if ((x + 0.5 - 12.5) / 7.0) ** 4 + ((y + 0.5 - 12.5 - bob) / 6.5) ** 4 <= 1: px[(x, y)] = 'W'
    return px

def splitter(step):
    bob = [0, 1, 0, 1][step]
    body = splitter_body(bob)
    gdx, gdy = [(-3, -1), (-4, -2), (-2, -1), (-3, 0)][step]
    ghost = {(x + gdx, y + gdy): 'S' for (x, y) in body}
    px = dict(body)
    shade_left(px)
    for y in range(6 + bob, 19 + bob):
        if (y + step) % 3 != 0: px[(12 + ((y + step) // 2) % 2, y)] = 'E'
    rect(px, 5, 17 + bob, 19, 18 + bob, 'S')
    e = bob + LOOK
    rect(px, 9, 10 + e, 10, 11 + e, 'E'); rect(px, 15, 10 + e, 16, 11 + e, 'E')
    put(px, [(9, 14 + e), (10, 15 + e), (11, 15 + e), (14, 15 + e), (15, 15 + e), (16, 14 + e)], 'E')
    if step in (0, 2): put(px, [(12, 15 + e), (13, 15 + e)], 'E')
    feet = {}
    fpos = [((7, 0), (16, 1)), ((9, 0), (14, 0)), ((16, 0), (7, 1)), ((14, 0), (9, 0))][step]
    for fx, lift in fpos:
        rect(feet, fx, 19 + bob, fx + 1, 21 - lift, 'S')
    return compose(24, 24, ghost, {**feet, **px})

# ---------- Bukalemun: palet hatası (canlı 4 kare yürüyüş) ----------
def chameleon(step):
    px = {}
    bob = [0, 1, 0, 1][step]
    for y in range(4 + bob, 20):
        for x in range(5, 20):
            if ((x + 0.5 - 12) / 6.5) ** 2 + ((y + 0.5 - 12 - bob * 0.5) / 8.0) ** 2 <= 1:
                band = (y + step) // 2 % 3
                px[(x, y)] = 'WLS'[band]
    shade_left(px)
    e = bob + LOOK
    rect(px, 9, 8 + e, 17, 10 + e, 'E')
    ex = 1 if step == 2 else 0
    put(px, [(12 + ex, 9 + e), (13 + ex, 9 + e), (15 + ex, 9 + e), (16 + ex, 9 + e)], 'W')
    asw = [-1, 0, 1, 0][step]
    rect(px, 4, 13 + bob + asw, 4, 15 + bob + asw, 'S')
    rect(px, 19, 12 + bob - asw, 20, 13 + bob - asw, 'W')
    lpos = [((7, 0), (15, 1)), ((9, 0), (13, 0)), ((15, 0), (7, 1)), ((13, 0), (9, 0))][step]
    for lx, lift in lpos:
        rect(px, lx, 19, lx + 1, 22 - lift, 'S')
    gy = 14 + step
    put(px, [(21, gy), (22, gy)], 'W' if step % 2 == 0 else 'L')
    return compose(24, 24, px)

# ---------- Yörüngeci: UFO (uçma 2 + namlu) ----------
def orbiter(step):
    px = {}
    bob = step
    for y in range(5 + bob, 12 + bob):
        for x in range(7, 18):
            if ((x + 0.5 - 12.5) / 5.0) ** 2 + ((y + 0.5 - 11 - bob) / 5.5) ** 2 <= 1: px[(x, y)] = 'E'
    rect(px, 11, 8 + bob, 14, 9 + bob, 'W')
    put(px, [(13 if step == 0 else 12, 8 + bob)], 'E')
    put(px, [(9, 7 + bob), (10, 6 + bob)], 'S')
    for y in range(11 + bob, 17 + bob):
        for x in range(1, 24):
            if ((x + 0.5 - 12.5) / 11.0) ** 2 + ((y + 0.5 - 13.5 - bob) / 3.0) ** 2 <= 1: px[(x, y)] = 'W'
    rect(px, 3, 14 + bob, 21, 15 + bob, 'S')
    rect(px, 2, 13 + bob, 2, 13 + bob, 'L')
    for i, x in enumerate(range(4, 22, 3)):
        px[(x, 14 + bob)] = 'W' if (i + step) % 2 == 0 else 'E'
    glow = {}
    if step == 0: put(glow, [(9, 18), (12, 19), (15, 18)], 'L')
    else: put(glow, [(10, 19), (14, 19)], 'W')
    return compose(24, 24, glow, px)

def orbiter_gun():
    """UFO'nun önündeki kısa top: ortadan (12,12) sağa."""
    px = {}
    rect(px, 12, 11, 18, 13, 'W')
    rect(px, 12, 13, 18, 13, 'S')
    rect(px, 18, 11, 19, 13, 'L')
    put(px, [(19, 12)], 'E')
    return compose(24, 24, px)

# ---------- Çağıran: tüplü TV (bekleme 2, çağırma 2) ----------
def summoner(kind):
    px = {}
    bob = 1 if kind in ('idle1', 'call1') else 0
    call = kind.startswith('call')
    dx = -1 if kind == 'call0' else (1 if kind == 'call1' else 0)
    rect(px, 3 + dx, 7 + bob, 20 + dx, 19 + bob)
    rect(px, 3 + dx, 19 + bob, 20 + dx, 19 + bob, 'S')
    rect(px, 3 + dx, 7 + bob, 3 + dx, 19 + bob, 'L')
    rect(px, 5 + dx, 9 + bob, 15 + dx, 17 + bob, 'E')
    if not call:
        e = bob + LOOK
        put(px, [(8, 12 + e), (9, 13 + e), (13, 12 + e), (12, 13 + e)], 'W')
        rect(px, 9, 15 + e, 12, 15 + e, 'W' if bob else 'S')
    elif kind == 'call0':
        for y in range(9 + bob, 18 + bob):
            for x in range(5 + dx, 16 + dx):
                if (x * 7 + y * 13) % 4 == 0: px[(x, y)] = 'W'
                elif (x * 3 + y * 11) % 5 == 0: px[(x, y)] = 'S'
    else:
        rect(px, 8 + dx, 11 + bob, 12 + dx, 13 + bob, 'W')
        rect(px, 7 + dx, 13 + bob, 13 + dx, 13 + bob, 'S')
        rect(px, 8 + dx, 14 + bob, 12 + dx, 16 + bob, 'L')
        put(px, [(10 + dx, 15 + bob), (12 + dx, 15 + bob)], 'W')
    put(px, [(18 + dx, 10 + bob), (18 + dx, 13 + bob)], 'W' if call else 'S')
    rect(px, 17 + dx, 16 + bob, 19 + dx, 16 + bob, 'S')
    aw = 1 if bob else 0
    put(px, [(9 + dx, 6 + bob), (8 + dx - aw, 5 + bob), (7 + dx - aw, 4 + bob)], 'S')
    put(px, [(14 + dx, 6 + bob), (15 + dx + aw, 5 + bob), (16 + dx + aw, 4 + bob)], 'S')
    put(px, [(6 + dx - aw, 3 + bob), (17 + dx + aw, 3 + bob)], 'W' if call or not bob else 'L')
    rect(px, 5, 20, 6, 21, 'S'); rect(px, 17, 20, 18, 21, 'S')
    return compose(24, 24, px)

# ---------- Işınlanan: kasma hayaleti (süzülme 2, kaybolma 3) ----------
def blinker_base(step):
    px = {}
    bob = step
    trail = {}
    tdx = -5 if step == 1 else -3
    for y in range(5 + bob, 18):
        for x in range(6, 18):
            if ((x + 0.5 - 12) / 5.5) ** 2 + ((y + 0.5 - 10 - bob) / 6.5) ** 2 <= 1 and (x + y + step) % 2 == 0:
                trail[(x + tdx, y)] = 'S'
    for y in range(4 + bob, 20):
        for x in range(5, 19):
            dx, dy = (x + 0.5 - 12) / 6.0, (y + 0.5 - 10 - bob) / 7.0
            if dx * dx + dy * dy <= 1 or (y > 10 + bob and abs(x + 0.5 - 12) < 6.0 - (y - 10 - bob) * 0.45):
                if y > 15 and (x * 5 + y * 3 + step * 2) % 3 == 0: continue
                px[(x, y)] = 'W'
    shade_left(px)
    e = bob + LOOK
    rect(px, 12, 8 + e, 13, 10 + e, 'E'); rect(px, 15, 8 + e, 16, 10 + e, 'E')
    rect(px, 13, 13 + e, 15, 14 + e, 'E')
    return trail, px

def blinker(kind):
    if kind.startswith('float'):
        trail, px = blinker_base(int(kind[-1]))
        return compose(24, 24, trail, px)
    k = int(kind[-1]) + 1
    trail, px = blinker_base(0)
    out = {}
    for (x, y), c in px.items():
        if ((x * 37 + y * 91 + x * y * 7) % 13) >= k * 4 - (20 - y) // 4:
            dy = -k if (x + y) % 3 == 0 else 0
            out[(x, max(1, y + dy))] = c
    return compose(24, 24, out)

# ---------- Kalkanlı: bozuk şövalye, 32x32 (canlı 4 kare yürüyüş, 3 yön) ----------
def shielder(step):
    px = {}
    bob = [0, 1, 0, 1][step]
    hbob = bob
    bx, bl, fx, fl = [(11, 0, 18, 1), (13, 0, 16, 0), (18, 1, 11, 0), (16, 0, 13, 0)][step]
    rect(px, bx, 23 + bob, bx + 2, 29 - bl, 'S')
    rect(px, bx - 1, 29 - bl, bx + 2, 29 - bl, 'S')
    rect(px, fx, 23 + bob, fx + 2, 29 - fl, 'W')
    rect(px, fx, 29 - fl, fx + 3, 29 - fl, 'S')
    rect(px, 11, 13 + bob, 21, 23 + bob)
    rect(px, 15, 15 + bob, 16, 20 + bob, 'L'); rect(px, 13, 17 + bob, 18, 17 + bob, 'L')
    rect(px, 11, 22 + bob, 21, 22 + bob, 'S')
    shade_left(px)
    p_l = 1 if step == 0 else 0
    p_r = 1 if step == 2 else 0
    disc(px, 10.5, 14.5 + bob + p_l, 3.0, 'W'); disc(px, 22.5, 14.5 + bob + p_r, 3.0, 'W')
    put(px, [(9, 13 + bob + p_l), (21, 13 + bob + p_r)], 'L')
    sdx = [-1, 0, 1, 0][step]
    rect(px, 7 + sdx, 9 + bob, 7 + sdx, 23 + bob, 'L')
    rect(px, 5 + sdx, 20 + bob, 9 + sdx, 20 + bob, 'S')
    rect(px, 7 + sdx, 21 + bob, 7 + sdx, 24 + bob, 'S')
    rect(px, 12, 3 + hbob, 22, 12 + hbob)
    put(px, [(12, 3 + hbob), (22, 3 + hbob)], 'L')
    rect(px, 12, 3 + hbob, 12, 12 + hbob, 'L')
    rect(px, 14, 7 + hbob, 22, 8 + hbob, 'E')
    put(px, [(19, 7 + hbob), (20, 7 + hbob)], 'W')
    for y in (10, 11): put(px, [(19, y + hbob), (21, y + hbob)], 'S')
    pdy = [0, 1, -1, 0][step]
    put(px, [(14, 2 + hbob), (13, 1 + hbob), (12, 1 + hbob + pdy), (11, 2 + hbob + pdy),
             (10, 3 + hbob + pdy), (10, 4 + hbob + pdy), (13, 2 + hbob), (12, 2 + hbob)], 'L')
    put(px, [(8, 4 + hbob + pdy), (8, 5 + hbob + pdy)], 'W' if step in (0, 2) else 'L')
    return compose(32, 32, px)

def shielder_fb(view, step):
    px = {}
    bob = [0, 1, 0, 1][step]
    hbob = bob
    cape = {}
    sw = [-1, 0, 1, 0][step]
    if view == 'up':
        rect(cape, 10 + sw, 13 + bob, 21 + sw, 25, 'S')
        for x in (13 + sw, 18 + sw): rect(cape, x, 18 + bob, x, 24, 'L')
        rect(cape, 10 + sw, 25, 21 + sw, 25, 'E')
    else:
        rect(cape, 9 + sw, 14 + bob, 22 + sw, 23 + bob, 'S')
    lifts = [(2, 0), (0, 0), (0, 2), (0, 0)][step]
    for lx, lift in zip((12, 17), lifts):
        rect(px, lx, 23 + bob, lx + 2, 29 - lift, 'W')
        rect(px, lx, 29 - lift, lx + 2, 29 - lift, 'S')
    if view == 'down':
        rect(px, 11, 13 + bob, 20, 23 + bob)
        rect(px, 15, 15 + bob, 16, 20 + bob, 'L'); rect(px, 13, 17 + bob, 18, 17 + bob, 'L')
        rect(px, 11, 22 + bob, 20, 22 + bob, 'S')
    shade_left(px)
    for cx in (10.5, 21.5): disc(px, cx, 14.5 + bob, 3.0, 'W')
    put(px, [(9, 13 + bob), (20, 13 + bob)], 'L')
    rect(px, 11, 3 + hbob, 20, 12 + hbob)
    rect(px, 11, 3 + hbob, 11, 12 + hbob, 'L')
    put(px, [(11, 3 + hbob), (20, 3 + hbob)], 'L')
    if view == 'down':
        rect(px, 12, 7 + hbob, 19, 8 + hbob, 'E')
        put(px, [(13, 7 + hbob), (14, 7 + hbob), (17, 7 + hbob), (18, 7 + hbob)], 'W')
        for y in (10, 11): put(px, [(14, y + hbob), (17, y + hbob)], 'S')
        rect(px, 25, 10 + bob + sw, 25, 24 + bob + sw, 'L')
        rect(px, 23, 21 + bob + sw, 27, 21 + bob + sw, 'S')
    else:
        rect(px, 15, 4 + hbob, 16, 12 + hbob, 'L')
        rect(px, 11, 11 + hbob, 20, 11 + hbob, 'S')
        put(px, [(23, 4 + bob), (24, 3 + bob), (22, 5 + bob)], 'L')
        rect(px, 22, 4 + bob, 22, 6 + bob, 'S')
    put(px, [(15 + sw, 2 + hbob), (16 + sw, 2 + hbob), (15 + sw, 1 + hbob), (16 + sw, 0 + hbob)], 'L')
    put(px, [(8, 4 + hbob), (8, 5 + hbob)], 'W' if step in (0, 2) else 'L')
    return compose(32, 32, cape, px)

# ---------- Prizma: bozuk kristal, 32x32 (dönme 4 + süzülme) ----------
def prism(step):
    px = {}
    bob = [0, -1, 0, 1][step]
    ridge = [16, 20, 16, 12][step]
    w = 10
    for y in range(2, 30):
        t = 1 - abs(y - 15.5) / 13.5
        half = w * t
        for x in range(int(16 - half), int(16 + half) + 1):
            if 0 <= y + bob < 32:
                if x < ridge: px[(x, y + bob)] = 'L' if x > ridge - 3 else 'W'
                else: px[(x, y + bob)] = 'W' if x < ridge + 2 else 'S'
    for y in range(3, 29):
        if 0 <= y + bob < 32: px[(ridge, y + bob)] = 'W' if step % 2 == 0 else 'L'
    rect(px, 6, 15 + bob, 26, 15 + bob, 'S')
    for y in range(12, 19):
        for x in range(11, 22):
            if ((x + 0.5 - 16.5) / 5.0) ** 2 + ((y + 0.5 - 15.5) / 3.0) ** 2 <= 1:
                px[(x, y + bob)] = 'E'
    ex = (1 if step == 1 else (-1 if step == 3 else 0))
    rect(px, 15 + ex, 14 + LOOK + bob, 17 + ex, 16 + LOOK + bob, 'W')
    shards = {}
    for k in range(2):
        a = math.radians(step * 90 + k * 180 + 30)
        cx, cy = 16 + math.cos(a) * 13, 16 + bob + math.sin(a) * 6
        col = 'W' if math.sin(a) >= 0 else 'S'
        poly(shards, [(cx - 1.5, cy + 1.5), (cx + 1.5, cy + 1.5), (cx, cy - 2)], col)
    for p in [(22, 8 + bob), (23, 9 + bob), (22, 9 + bob)]: px.pop(p, None)
    return compose(32, 32, px, shards)

# ---------- Renk Kalkancısı: çanak antenli verici, 32x32 (canlı 4 kare, 3 yön) ----------
def warden(step):
    px = {}
    bob = [0, 1, 0, 1][step]
    for lx in (8, 18):
        rect(px, lx, 26, lx + 6, 29, 'S')
        for x in range(lx + (step % 2), lx + 7, 2): px[(x, 29)] = 'E'
    rect(px, 7, 14 + bob, 24, 25 + bob)
    rect(px, 7, 14 + bob, 7, 25 + bob, 'L')
    rect(px, 7, 24 + bob, 24, 25 + bob, 'S')
    rect(px, 9, 21 + bob, 14, 21 + bob, 'S'); rect(px, 9, 23 + bob, 12, 23 + bob, 'S')
    rect(px, 15, 16 + bob, 22, 21 + bob, 'E')
    put(px, [(17, 18 + bob), (18, 18 + bob), (20, 18 + bob), (21, 18 + bob)], 'W')
    put(px, [(18, 20 + bob), (19, 20 + bob), (20, 20 + bob)], 'W' if step == 2 else 'S')
    rect(px, 15, 10 + bob, 16, 13 + bob, 'S')
    for y in range(4 + bob, 11 + bob):
        for x in range(7, 26):
            outer = ((x + 0.5 - 16) / 8.5) ** 2 + ((y + 0.5 - 6 - bob) / 4.5) ** 2 <= 1
            inner = ((x + 0.5 - 16) / 7.5) ** 2 + ((y + 0.5 - 4.5 - bob) / 4.0) ** 2 <= 1
            if outer and not inner and y >= 5 + bob: px[(x, y)] = 'S' if y >= 9 + bob else 'W'
    rect(px, 16, 3 + bob, 16, 8 + bob, 'S')
    put(px, [(15, 2 + bob), (16, 2 + bob), (17, 2 + bob), (16, 1 + bob)], 'W' if step in (0, 2) else 'L')
    waves = {}
    r = [3, 5, 7, 9][step]
    col = ['W', 'W', 'L', 'S'][step]
    for dy in range(-2, 3):
        dx = r - (1 if abs(dy) == 2 else 0)
        for sx in (-1, 1):
            x, y = 16 + sx * dx, 1 + bob + dy
            if 0 <= x < 32 and 0 <= y < 32: waves[(x, y)] = col
    return compose(32, 32, px, waves)

def warden_fb(view, step):
    px = {}
    bob = [0, 1, 0, 1][step]
    for lx in (6, 21):
        rect(px, lx, 24, lx + 4, 29, 'S')
        for y in range(24 + (step % 2), 30, 2): px[(lx + 2, y)] = 'E'
    rect(px, 8, 14 + bob, 23, 25 + bob)
    rect(px, 8, 14 + bob, 8, 25 + bob, 'L')
    rect(px, 8, 24 + bob, 23, 25 + bob, 'S')
    if view == 'down':
        rect(px, 12, 16 + bob, 19, 21 + bob, 'E')
        put(px, [(13, 18 + bob), (14, 18 + bob), (17, 18 + bob), (18, 18 + bob)], 'W')
        put(px, [(14, 20 + bob), (15, 20 + bob), (16, 20 + bob), (17, 20 + bob)], 'W' if step == 2 else 'S')
    else:
        for y in (17, 19, 21): rect(px, 11, y + bob, 20, y + bob, 'S')
    rect(px, 15, 10 + bob, 16, 13 + bob, 'S')
    for y in range(4 + bob, 11 + bob):
        for x in range(7, 26):
            outer = ((x + 0.5 - 16) / 8.5) ** 2 + ((y + 0.5 - 6 - bob) / 4.5) ** 2 <= 1
            inner = ((x + 0.5 - 16) / 7.5) ** 2 + ((y + 0.5 - 4.5 - bob) / 4.0) ** 2 <= 1
            if outer and not inner and y >= 5 + bob: px[(x, y)] = 'S' if y >= 9 + bob else 'W'
    rect(px, 16, 3 + bob, 16, 8 + bob, 'S')
    put(px, [(15, 2 + bob), (16, 2 + bob), (17, 2 + bob), (16, 1 + bob)], 'W' if step in (0, 2) else 'L')
    waves = {}
    r = [3, 5, 7, 9][step]
    col = ['W', 'W', 'L', 'S'][step]
    for dy in range(-2, 3):
        dx = r - (1 if abs(dy) == 2 else 0)
        for sx in (-1, 1):
            x, y = 16 + sx * dx, 1 + bob + dy
            if 0 <= x < 32 and 0 <= y < 32: waves[(x, y)] = col
    return compose(32, 32, px, waves)

# ---------- Küçük koşucu (minyon): küçük piyon, 12x12 (canlı 4 kare, 3 yön) ----------
def minion(step):
    px = {}
    bob = 1 if step in (1, 3) else 0
    for y in range(0 + bob, 4 + bob):
        for x in range(2, 10):
            if ((x + 0.5 - 6) / 3.8) ** 2 + ((y + 0.5 - 4 - bob) / 3.6) ** 2 <= 1: px[(x, y)] = 'W'
    rect(px, 2, 3 + bob, 9, 3 + bob, 'S')
    rect(px, 3, 4 + bob, 8, 5 + bob, 'E')
    put(px, [(6, 4 + bob), (8, 4 + bob)], 'W')
    rect(px, 4, 6 + bob, 8, 8 + bob)
    ax = [9, 10, 10, 9][step]
    rect(px, 8, 6 + bob, ax, 6 + bob, 'W')
    put(px, [(4, 6 + bob), (4, 7 + bob)], 'L')
    legs = [((3, 0), (8, 1)), ((5, 0), (6, 0)), ((8, 0), (3, 1)), ((6, 0), (5, 0))][step]
    for lx, lift in legs:
        rect(px, lx, 9, lx, 10 - lift, 'S')
    return compose(12, 12, px)

def minion_fb(view, step):
    px = {}
    bob = 1 if step in (1, 3) else 0
    for y in range(0 + bob, 4 + bob):
        for x in range(2, 10):
            if ((x + 0.5 - 6) / 3.8) ** 2 + ((y + 0.5 - 4 - bob) / 3.6) ** 2 <= 1: px[(x, y)] = 'W'
    rect(px, 2, 3 + bob, 9, 3 + bob, 'S')
    if view == 'down':
        rect(px, 3, 4 + bob, 8, 5 + bob, 'E'); put(px, [(4, 4 + bob), (7, 4 + bob)], 'W')
    else:
        rect(px, 3, 4 + bob, 8, 5 + bob, 'W'); rect(px, 3, 5 + bob, 8, 5 + bob, 'S')
    rect(px, 3, 6 + bob, 8, 8 + bob)
    sw = 1 if step == 0 else (-1 if step == 2 else 0)
    put(px, [(2, 6 + bob + max(0, sw)), (9, 6 + bob + max(0, -sw))], 'W')
    lifts = [(1, 0), (0, 0), (0, 1), (0, 0)][step]
    for lx, lift in zip((4, 7), lifts):
        rect(px, lx, 9, lx, 10 - lift, 'S')
    return compose(12, 12, px)

# ---------- Sürü: parazit kareleri, 10x10 (uçma 2) ----------
def swarm(step):
    px = {}
    dy = step
    rect(px, 2, 2 + dy, 7, 7 + dy)
    for p in ([(2, 2 + dy), (7, 7 + dy)] if step == 0 else [(7, 2 + dy), (2, 7 + dy)]): px.pop(p, None)
    for y in range(2 + dy, 8 + dy):
        for x in range(2, 8):
            if (x, y) in px and (x * 3 + y * 5 + step * 2) % 4 == 0: px[(x, y)] = 'S'
    put(px, [(5 if step == 0 else 4, 4 + dy)], 'E')
    put(px, [(9, 1), (0, 7)] if step == 0 else [(0, 8), (9, 2)], 'W' if step == 0 else 'L')
    return compose(10, 10, px)

# ---------- Kare listeleri ----------
def eyes3(fn_list):
    return fn_list() + looking(1, fn_list) + looking(-1, fn_list)

def V(frames): return [volume(f) for f in frames]

def tags3(parts, ms):
    out, i = [], 0
    for suffix in ("", "_down", "_up"):
        for name, n in parts:
            out.append((name + suffix, i, i + n - 1, ms)); i += n
    return out

GROUP1 = [
    ("Runner", V([runner(i) for i in range(4)] + [runner_fb(v, i) for v in ("down", "up") for i in range(4)]), tags3([("walk", 4)], 120)),
    ("Shooter", V([shooter(k) for k in ('idle0', 'idle1', 'fire')]), [("idle", 0, 1, 400), ("fire", 2, 2, 100)]),
    ("Exploder", V(eyes3(lambda: [exploder(f'walk{i}') for i in range(4)] + [exploder(f'swell{i}') for i in range(3)])), tags3([("walk", 4), ("swell", 3)], 100)),
    ("Dasher", V([dasher(k) for k in ('idle0', 'idle1', 'dash')]), [("idle", 0, 1, 400), ("dash", 2, 2, 100)]),
    ("Miner", V([miner(i) for i in range(4)] + [miner_fb(v, i) for v in ("down", "up") for i in range(4)]), tags3([("walk", 4)], 125)),
]

GROUP2 = [
    ("Splitter", V(eyes3(lambda: [splitter(i) for i in range(4)])), tags3([("walk", 4)], 125)),
    ("Chameleon", V(eyes3(lambda: [chameleon(i) for i in range(4)])), tags3([("walk", 4)], 100)),
    ("Orbiter", V([orbiter(i) for i in range(2)]), [("fly", 0, 1, 250)]),
    ("Summoner", V(eyes3(lambda: [summoner(k) for k in ('idle0', 'idle1', 'call0', 'call1')])), tags3([("idle", 2), ("call", 2)], 300)),
    ("Blinker", V(eyes3(lambda: [blinker(k) for k in ('float0', 'float1', 'fade0', 'fade1', 'fade2')])), tags3([("float", 2), ("fade", 3)], 200)),
]

GROUP3 = [
    ("Shielder", V([shielder(i) for i in range(4)] + [shielder_fb(v, i) for v in ("down", "up") for i in range(4)]), tags3([("walk", 4)], 150), 32),
    ("Prism", V(eyes3(lambda: [prism(i) for i in range(4)])), tags3([("spin", 4)], 150), 32),
    ("ColorWarden", V([warden(i) for i in range(4)] + [warden_fb(v, i) for v in ("down", "up") for i in range(4)]), tags3([("walk", 4)], 150), 32),
    ("Minion", V([minion(i) for i in range(4)] + [minion_fb(v, i) for v in ("down", "up") for i in range(4)]), tags3([("walk", 4)], 60), 12),
    ("Swarm", [swarm(i) for i in range(2)], [("fly", 0, 1, 80)], 10),
]

def player_ref():
    try:
        import player_gen
        body, scarf = player_gen.F[4]
        return shift({**body, **(scarf or {})}, 4, 0)
    except Exception:
        return {}

def main():
    args = sys.argv[1:]
    if '--write' in args:
        names = [a for a in args if a != '--write' and not a.endswith('.png')]
        if not names or 'all' in names:
            names = [g[0] for g in GROUP1 + GROUP2] + [g[0] for g in GROUP3]
        guns = {"Shooter": shooter_gun(), "Orbiter": orbiter_gun()}
        for name, frames, tags in GROUP1 + GROUP2:
            if name in names:
                if name in guns:
                    write_aseprite(name, 24, 24, ["Body", "Gun"], [{"Body": f, "Gun": guns[name]} for f in frames], tags)
                else:
                    write_aseprite(name, 24, 24, ["Body"], [{"Body": f} for f in frames], tags)
        for name, frames, tags, size in GROUP3:
            if name in names:
                write_aseprite(name, size, size, ["Body"], [{"Body": f} for f in frames], tags)
    pngs = [a for a in args if a.endswith('.png')]
    if pngs:
        ref = player_ref()
        sheets = []
        for name, fr, _ in GROUP1 + GROUP2:
            sheets.append((24, 24, [ref] + fr))
        for name, fr, _, sz in GROUP3:
            sheets.append((sz, sz, fr))
        preview(pngs[0], sheets, scale=3)
    print("ok")

if __name__ == "__main__":
    main()
