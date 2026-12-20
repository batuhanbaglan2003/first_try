# Görev I (Bölüm 2): 7 Bekçi (Seçenek 2: Bozuk Çekirdek / Siber-Kafes / Süzülen Zırh)
# Var olan etiket adları, kare sayıları, kare sırası ve katman adları BİREBİR korunur;
# yeni etiketler dosyanın SONUNA eklenir.
# Kullanım:
#   python Tools/aseprite/task_i_guardians.py --preview <klasor>
#   python Tools/aseprite/export.py task_i_guardians.py
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PAL, compose, outlined, write_aseprite, png, shift
from enemies2_gen import rect, disc, poly, put, volume


def _clamp(px, w, h):
    return {(x, y): c for (x, y), c in px.items() if 0 <= x < w and 0 <= y < h}


def _reoutline(px, w, h):
    inner = {k: v for k, v in px.items() if v != 'O'}
    return _clamp(outlined(inner), w, h)


def _bbox(px):
    if not px:
        return (0, 0, 0, 0)
    xs = [x for x, _ in px]
    ys = [y for _, y in px]
    return (min(xs), min(ys), max(xs), max(ys))


def _guardian_hit(base, w, h, dx=-2):
    """Keskin Arcade tarzı vurulma: geri sarsılma, çekirdek parlaması, darbe kıvılcımı."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    out = {}
    for (x, y), c in base.items():
        if c == 'O':
            continue
        ny = cy + int((y - cy) * 0.88) + 1
        nx = x + dx + (1 if y < cy else 0)
        nc = 'W' if (c == 'L' and y <= cy) else c
        out[(nx, ny)] = nc
    res = _reoutline(out, w, h)
    # Darbe anı ön/üst kıvılcım
    sx = min(w - 2, x1 + 1) if dx < 0 else max(1, x0 - 1)
    for p in [(sx, cy - 3), (sx, cy + 2), (cx, max(1, y0 - 1))]:
        res[p] = 'W'
    return _clamp(res, w, h)


def _guardian_death6(base, w, h):
    """6 karelik gösterişli Bekçi ölümü (Opt 2 çekirdek aşırı yük + Opt 1 katı parçalar)."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    # Kare 0: Sert darbe, kafes çatlar, merkezde parlak beyaz çapraz çatlak
    f0 = {}
    for (x, y), c in base.items():
        if c == 'O':
            continue
        sh = -1 if y < cy else 1
        nc = 'W' if (abs(x - cx) <= 1 or abs(y - cy) <= 1) else c
        f0[(x + sh, y)] = nc
    f0 = _reoutline(f0, w, h)
    for d in (3, 5, 7):
        for ox, oy in ((d, -d), (-d, -d), (d, d), (-d, d)):
            if 0 <= cx + ox < w and 0 <= cy + oy < h:
                f0[(cx + ox, cy + oy)] = 'W'

    # Kare 1: Çekirdek aşırı yüklenip bembeyaz parlar, süzülen parçalar dışa savrulur
    f1 = {}
    for (x, y), c in base.items():
        if c == 'O':
            continue
        dx = -2 if x < cx else 2
        dy = -2 if y < cy else 2
        f1[(x + dx, y + dy)] = 'W' if math.hypot(x - cx, y - cy) < (w * 0.24) else c
    f1 = _reoutline(f1, w, h)
    disc(f1, cx, cy, w * 0.16, 'W')

    # Kare 2: Kafes 4-6 büyük katı parçaya bölünür + merkez boşalır
    parts2 = []
    quads = [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    for qx, qy in quads:
        p = {}
        px0 = cx + qx * (w // 5)
        py0 = cy + qy * (h // 5)
        rect(p, px0 - 3, py0 - 2, px0 + 3, py0 + 2, 'W' if qy < 0 else 'L')
        rect(p, px0 - 2, py0 + 1, px0 + 2, py0 + 2, 'S')
        parts2.append(p)
    # Üst hale ve çekirdek kıymığı
    p_top = {}
    rect(p_top, cx - 3, max(2, y0 - 1), cx + 3, max(3, y0 + 1), 'W')
    parts2.append(p_top)
    f2 = compose(w, h, *parts2)
    for ox, oy in ((0, -4), (0, 4), (-4, 0), (4, 0)):
        if 0 <= cx + ox < w and 0 <= cy + oy < h:
            f2[(cx + ox, cy + oy)] = 'W'

    # Kare 3: Daha geniş katı parçalar + parlak kıvılcımlar
    parts3 = []
    offsets3 = [
        (-w // 3, -h // 4, 3, 2, 'W'),
        (w // 3, -h // 5, 3, 2, 'L'),
        (-w // 4, h // 3, 3, 2, 'S'),
        (w // 4, h // 3, 2, 2, 'L'),
        (0, -h // 3, 2, 1, 'W'),
        (0, h // 4, 2, 2, 'S'),
    ]
    for ox, oy, rw, rh, col in offsets3:
        p = {}
        rect(p, cx + ox - rw // 2, cy + oy - rh // 2, cx + ox + rw // 2, cy + oy + rh // 2, col)
        parts3.append(p)
    f3 = compose(w, h, *parts3)
    for ox, oy in ((-6, 0), (6, 0), (0, -6), (0, 6)):
        if 0 <= cx + ox < w and 0 <= cy + oy < h:
            f3[(cx + ox, cy + oy)] = 'W'

    # Kare 4: Sönen küçük parçacıklar
    f4 = {}
    for ox, oy, col in [
        (-w // 3, -h // 5, 'L'), (w // 3, -h // 4, 'S'),
        (-w // 4, h // 3, 'S'), (w // 3, h // 4, 'L'),
        (-2, h // 3, 'S'), (3, -h // 3, 'L'),
    ]:
        rect(f4, cx + ox, cy + oy, cx + ox + 1, cy + oy + 1, col)
    f4 = _clamp(outlined(f4), w, h)

    # Kare 5: Neredeyse boş (3-4 sönen piksel)
    f5 = _clamp({
        (cx - w // 4, cy + h // 4): 'S',
        (cx + w // 4, cy + h // 5): 'S',
        (cx, cy + h // 3): 'L',
        (cx + 2, cy - h // 5): 'S',
    }, w, h)
    return [f0, f1, f2, f3, f4, f5]


# ============================================================================
# 1. GuardianRunner (36x36, Body)
#    Var olan: walk(4), hit(1), death(6)
#    Sona: walk_down(4), walk_up(4), hit_down(1), hit_up(1), lunge(2), lunge_down(2), lunge_up(2)
# ============================================================================
def _gr_side(step, lean=0, lunge_step=None):
    bob = 1 if step in (1, 3) else 0
    if lunge_step == 0:
        bob = 2; lean = -2
    elif lunge_step == 1:
        bob = -1; lean = 3
    px = {}
    # İnce enerjili bacaklar + havada duran dizlik
    lx0, ll, rx0, rl = [(10, 0, 22, 2), (14, 0, 19, 0), (22, 2, 10, 0), (19, 0, 14, 0)][step]
    if lunge_step == 0:
        lx0, ll, rx0, rl = 9, 0, 19, 0
    elif lunge_step == 1:
        lx0, ll, rx0, rl = 6, 3, 14, 2
    rect(px, lx0, 26 + bob, lx0 + 2, 33 - ll, 'S')
    rect(px, lx0 - 1, 32 - ll, lx0 + 3, 34 - ll, 'S')
    rect(px, rx0, 26 + bob, rx0 + 2, 33 - rl, 'W')
    rect(px, rx0 - 1, 32 - rl, rx0 + 4, 34 - rl, 'S')
    # Açık siber-kafes gövde + parlak elmas çekirdek
    cx = 18 + lean
    poly(px, [(cx - 6, 16 + bob), (cx + 6, 16 + bob), (cx + 4, 26 + bob), (cx - 4, 26 + bob)], 'E')
    poly(px, [(cx, 17 + bob), (cx + 4, 21 + bob), (cx, 25 + bob), (cx - 4, 21 + bob)], 'W')
    # Kaburga zırh çerçeveleri
    rect(px, cx - 7, 16 + bob, cx - 4, 24 + bob, 'L')
    rect(px, cx + 4, 16 + bob, cx + 7, 24 + bob, 'W')
    # Havada süzülen köşeli omuz plakaları
    sh_y = 1 if step in (1, 2) else 0
    poly(px, [(cx - 14, 13 + bob - sh_y), (cx - 9, 11 + bob - sh_y), (cx - 8, 17 + bob - sh_y), (cx - 13, 18 + bob - sh_y)], 'W')
    poly(px, [(cx + 8, 12 + bob + sh_y), (cx + 14, 14 + bob + sh_y), (cx + 12, 19 + bob + sh_y), (cx + 7, 17 + bob + sh_y)], 'W')
    # Pençeli enerji kolu
    ax = [0, 1, 2, 1][step] + (3 if lunge_step == 1 else (-2 if lunge_step == 0 else 0))
    poly(px, [(cx + 6, 21 + bob), (cx + 14 + ax, 19 + bob), (cx + 15 + ax, 22 + bob), (cx + 8, 24 + bob)], 'W')
    put(px, [(cx + 15 + ax, 18 + bob), (cx + 15 + ax, 23 + bob)], 'L')
    # Baş: kırık maskeli kafa + parlak çekirdek göz
    poly(px, [(cx - 5, 7 + bob), (cx + 5, 7 + bob), (cx + 7, 14 + bob), (cx - 6, 14 + bob)], 'W')
    rect(px, cx - 4, 9 + bob, cx + 6, 13 + bob, 'E')
    put(px, [(cx + 1, 10 + bob), (cx + 2, 10 + bob), (cx + 3, 10 + bob), (cx + 4, 10 + bob),
             (cx + 2, 11 + bob), (cx + 3, 11 + bob)], 'W')
    # Tepede süzülen 3 parçalı hale
    hy = 1 if step in (0, 3) else 0
    halo = {}
    rect(halo, cx - 7, 3 + bob - hy, cx - 4, 4 + bob - hy, 'W')
    rect(halo, cx - 2, 1 + bob - hy, cx + 2, 3 + bob - hy, 'W')
    rect(halo, cx + 4, 3 + bob - hy, cx + 7, 4 + bob - hy, 'W')
    # Arkada glitch izi
    gl = {(max(1, cx - 15), 21 + bob): 'W', (max(1, cx - 14), 21 + bob): 'L',
          (max(1, cx - 16), 25 + bob): 'S', (max(1, cx - 13), 27 + bob): 'W'}
    res = volume(compose(36, 36, px, halo, gl))
    if lunge_step == 1:
        # Keskin Arcade darbe hilali + hız çizgileri
        for p in [(32, 9), (33, 10), (34, 12), (35, 14), (35, 16), (35, 18), (34, 20), (33, 22), (32, 23), (34, 16)]:
            res[p] = 'W'
        for sy in (12, 17, 22):
            for sx in (1, 2, 3, 4):
                res[(sx, sy)] = 'W' if sx >= 3 else 'L'
    return _clamp(res, 36, 36)


def _gr_fb(view, step, lunge_step=None):
    bob = 1 if step in (1, 3) else 0
    if lunge_step == 0:
        bob = 2
    elif lunge_step == 1:
        bob = -1 if view == "up" else 2
    px = {}
    ll, rl = [(2, 0), (0, 0), (0, 2), (0, 0)][step]
    rect(px, 11, 26 + bob, 14, 33 - ll, 'L' if view == "down" else 'S')
    rect(px, 21, 26 + bob, 24, 33 - rl, 'L' if view == "down" else 'S')
    # Siber-kafes gövde + elmas çekirdek
    poly(px, [(11, 16 + bob), (24, 16 + bob), (22, 26 + bob), (13, 26 + bob)], 'E')
    poly(px, [(17, 17 + bob), (21, 21 + bob), (17, 25 + bob), (13, 21 + bob)], 'W' if view == "down" else 'L')
    rect(px, 10, 16 + bob, 13, 24 + bob, 'W')
    rect(px, 22, 16 + bob, 25, 24 + bob, 'W')
    # Süzülen omuz plakaları
    sh_y = 1 if step in (1, 2) else 0
    poly(px, [(3, 13 + bob - sh_y), (8, 11 + bob - sh_y), (9, 18 + bob - sh_y), (4, 19 + bob - sh_y)], 'W')
    poly(px, [(27, 11 + bob + sh_y), (32, 13 + bob + sh_y), (31, 19 + bob + sh_y), (26, 18 + bob + sh_y)], 'W')
    # Baş + hale
    poly(px, [(12, 7 + bob), (23, 7 + bob), (24, 14 + bob), (11, 14 + bob)], 'W')
    if view == "down":
        rect(px, 13, 9 + bob, 22, 13 + bob, 'E')
        put(px, [(14, 10 + bob), (15, 10 + bob), (16, 11 + bob), (19, 11 + bob), (20, 10 + bob), (21, 10 + bob)], 'W')
    else:
        rect(px, 14, 9 + bob, 21, 13 + bob, 'L')
        rect(px, 16, 10 + bob, 19, 12 + bob, 'S')
    hy = 1 if step in (0, 3) else 0
    halo = {}
    rect(halo, 10, 3 + bob - hy, 13, 4 + bob - hy, 'W')
    rect(halo, 15, 1 + bob - hy, 20, 3 + bob - hy, 'W')
    rect(halo, 22, 3 + bob - hy, 25, 4 + bob - hy, 'W')
    res = volume(compose(36, 36, px, halo))
    if lunge_step == 1:
        if view == "down":
            for x in range(11, 25):
                res[(x, 34)] = 'W'
            for x in (13, 14, 21, 22):
                res[(x, 33)] = 'W'
        else:
            for x in range(11, 25):
                res[(x, 1)] = 'W'
            for x in (13, 14, 21, 22):
                res[(x, 2)] = 'W'
    return _clamp(res, 36, 36)


def build_guardian_runner():
    walk_s = [_gr_side(i) for i in range(4)]
    hit_s = [_guardian_hit(walk_s[0], 36, 36, dx=-2)]
    death_s = _guardian_death6(walk_s[0], 36, 36)
    walk_d = [_gr_fb("down", i) for i in range(4)]
    walk_u = [_gr_fb("up", i) for i in range(4)]
    hit_d = [_guardian_hit(walk_d[0], 36, 36, dx=0)]
    hit_u = [_guardian_hit(walk_u[0], 36, 36, dx=0)]
    lunge_s = [_gr_side(0, lunge_step=0), _gr_side(1, lunge_step=1)]
    lunge_d = [_gr_fb("down", 0, lunge_step=0), _gr_fb("down", 1, lunge_step=1)]
    lunge_u = [_gr_fb("up", 0, lunge_step=0), _gr_fb("up", 1, lunge_step=1)]

    frames = [{"Body": f} for f in (walk_s + hit_s + death_s + walk_d + walk_u + hit_d + hit_u + lunge_s + lunge_d + lunge_u)]
    tags = [
        ("walk", 0, 3, 120),
        ("hit", 4, 4, 120),
        ("death", 5, 10, 110),
        ("walk_down", 11, 14, 120),
        ("walk_up", 15, 18, 120),
        ("hit_down", 19, 19, 120),
        ("hit_up", 20, 20, 120),
        ("lunge", 21, 22, 110),
        ("lunge_down", 23, 24, 110),
        ("lunge_up", 25, 26, 110),
    ]
    return ("GuardianRunner", 36, 36, ["Body"], frames, tags)


# ============================================================================
# 2. GuardianShooter (36x36, Body + Gun)
#    Var olan: idle(2), fire(1), hit(1), death(6)
#    Sona: warn(2)
# ============================================================================
def _gs_body(kind):
    bob = 1 if kind == 'idle1' else 0
    fire = (kind == 'fire')
    warn = kind.startswith('warn')
    dx = -2 if fire else 0
    dy = bob
    px = {}
    # Altında süzülen enerji halkası (ayaksız siber nöbetçi!)
    rect(px, 10 + dx, 30 + dy, 25 + dx, 31 + dy, 'W')
    rect(px, 13 + dx, 32 + dy, 22 + dx, 33 + dy, 'L')
    put(px, [(8 + dx, 29 + dy), (27 + dx, 29 + dy)], 'W' if (fire or warn) else 'L')
    # Altıgen dış kafes + merkez çekirdek
    poly(px, [(11 + dx, 8 + dy), (24 + dx, 8 + dy), (29 + dx, 17 + dy),
              (24 + dx, 26 + dy), (11 + dx, 26 + dy), (6 + dx, 17 + dy)], 'W')
    poly(px, [(13 + dx, 11 + dy), (22 + dx, 11 + dy), (25 + dx, 17 + dy),
              (22 + dx, 23 + dy), (13 + dx, 23 + dy), (10 + dx, 17 + dy)], 'E')
    disc(px, 17.5 + dx, 17.0 + dy, 4.2 if (fire or kind == 'warn1') else 3.8, 'W')
    if not fire and kind != 'warn1':
        rect(px, 17 + dx, 16 + dy, 18 + dx, 18 + dy, 'E')
        put(px, [(18 + dx, 16 + dy)], 'W')
    # Üst/yan süzülen stabilizatör kanatları
    wy = -1 if (kind == 'idle1' or warn) else 0
    poly(px, [(14 + dx, 2 + dy + wy), (21 + dx, 2 + dy + wy), (19 + dx, 6 + dy + wy), (16 + dx, 6 + dy + wy)], 'W')
    poly(px, [(2 + dx, 12 + dy), (5 + dx, 10 + dy), (5 + dx, 24 + dy), (2 + dx, 22 + dy)], 'L')
    return volume(compose(36, 36, px))


def _gs_gun(kind='idle'):
    gun = {}
    dx = -2 if kind == 'fire' else 0
    rect(gun, 19 + dx, 13, 33 + dx, 15, 'W')
    rect(gun, 19 + dx, 19, 33 + dx, 21, 'W')
    rect(gun, 21 + dx, 16, 31 + dx, 18, 'E')
    for bx in (22, 26, 30):
        rect(gun, bx + dx, 16, bx + 1 + dx, 18, 'W')
    res = compose(36, 36, gun)
    if kind == 'warn0':
        for p in [(32, 17), (33, 16), (33, 18), (34, 17)]:
            res[p] = 'W'
    elif kind == 'warn1':
        for x in range(21, 35):
            res[(x, 17)] = 'W'
        for p in [(33, 13), (33, 14), (33, 15), (33, 19), (33, 20), (33, 21),
                  (32, 16), (34, 16), (32, 18), (34, 18), (35, 17)]:
            res[p] = 'W'
    elif kind == 'fire':
        # Keskin namlu alevi
        for p in [(32, 15), (33, 16), (34, 17), (33, 18), (32, 19), (33, 17), (35, 17)]:
            res[p] = 'W'
    return _clamp(res, 36, 36)


def build_guardian_shooter():
    b_idle0 = _gs_body('idle0')
    b_idle1 = _gs_body('idle1')
    b_fire = _gs_body('fire')
    b_hit = _guardian_hit(b_idle0, 36, 36, dx=-2)
    b_death = _guardian_death6(b_idle0, 36, 36)
    b_w0 = _gs_body('warn0')
    b_w1 = _gs_body('warn1')

    g_idle = _gs_gun('idle')
    g_fire = _gs_gun('fire')
    g_hit = _clamp(shift(g_idle, -2, 1), 36, 36)
    g_w0 = _gs_gun('warn0')
    g_w1 = _gs_gun('warn1')

    frames = [
        {"Body": b_idle0, "Gun": g_idle},
        {"Body": b_idle1, "Gun": g_idle},
        {"Body": b_fire,  "Gun": g_fire},
        {"Body": b_hit,   "Gun": g_hit},
    ]
    for k, bf in enumerate(b_death):
        if k == 0:
            gd = _clamp(shift(g_idle, 0, 3), 36, 36)
        elif k == 1:
            gd = _clamp(shift(g_idle, 1, 8), 36, 36)
        elif k == 2:
            gd = _clamp(shift(g_idle, 2, 12), 36, 36)
        else:
            gd = {}
        frames.append({"Body": bf, "Gun": gd})
    frames.append({"Body": b_w0, "Gun": g_w0})
    frames.append({"Body": b_w1, "Gun": g_w1})

    tags = [
        ("idle", 0, 1, 400),
        ("fire", 2, 2, 100),
        ("hit", 3, 3, 120),
        ("death", 4, 9, 110),
        ("warn", 10, 11, 130),
    ]
    return ("GuardianShooter", 36, 36, ["Body", "Gun"], frames, tags)


# ============================================================================
# 3. GuardianExploder (36x36, Body)
#    Var olan: walk(4), swell(3), hit(1), death(6)
#    Sona: walk_down(4), swell_down(3), walk_up(4), swell_up(3), hit_down(1), hit_up(1)
# ============================================================================
def _ge_frame(kind, view="side"):
    sw = 0
    bob = 0
    step = 0
    if kind.startswith("walk"):
        step = int(kind[-1])
        bob = 1 if step in (1, 3) else 0
    else:
        sw = int(kind[-1]) + 1  # 1, 2, 3

    cx, cy = 18, 20 + bob
    px = {}
    # İnce enerjili bacaklar
    if sw == 0:
        fl, bl = [(2, 0), (0, 0), (0, 2), (0, 0)][step]
        rect(px, 11, 28 + bob, 14, 34 - bl, 'S')
        rect(px, 21, 28 + bob, 24, 34 - fl, 'W')
    else:
        rect(px, 9 - sw, 29, 12 - sw, 34, 'S')
        rect(px, 23 + sw, 29, 26 + sw, 34, 'S')

    # Açık siber-kafes küre + içte zonklayan kararsız çekirdek
    r_outer = 9.0 + sw * 1.4
    disc(px, cx, cy, r_outer, 'E')
    r_core = 5.2 + sw * 1.5
    disc(px, cx, cy, r_core, 'W' if sw >= 2 else 'L')
    disc(px, cx, cy, max(2.0, r_core - 2.0), 'W')

    # Yüz/çatlak ifadesi (swell'de korkutucu!)
    if view != "up":
        ex_off = 1 if view == "side" else 0
        if sw == 0:
            rect(px, cx - 4 + ex_off, cy - 3, cx - 2 + ex_off, cy - 1, 'E')
            rect(px, cx + 2 + ex_off, cy - 3, cx + 4 + ex_off, cy - 1, 'E')
            put(px, [(cx - 3 + ex_off, cy - 2), (cx + 3 + ex_off, cy - 2)], 'W')
            rect(px, cx - 3 + ex_off, cy + 2, cx + 3 + ex_off, cy + 3, 'E')
        else:
            # Korkutucu açılmış ağız + çatlayan parlak çekirdek damarları
            rect(px, cx - 5 + ex_off, cy - 4, cx - 2 + ex_off, cy - 2, 'E')
            rect(px, cx + 2 + ex_off, cy - 4, cx + 5 + ex_off, cy - 2, 'E')
            rect(px, cx - 4 + ex_off, cy + 1, cx + 4 + ex_off, cy + 4 + (sw // 2), 'E')
            for tx in range(cx - 3 + ex_off, cx + 4 + ex_off, 2):
                px[(tx, cy + 1)] = 'W'
                px[(tx, cy + 4 + (sw // 2))] = 'W'

    # Süzülen 4 tutma kelepçesi (swell'de dışa açılır!)
    clamps = {}
    spread = 9 + sw * 2
    # Sol ve sağ kelepçe
    rect(clamps, max(1, cx - spread - 3), cy - 4, max(2, cx - spread), cy + 4, 'W')
    rect(clamps, min(33, cx + spread), cy - 4, min(34, cx + spread + 3), cy + 4, 'W')
    # Üst süzülen sigorta/hale
    top_y = max(1, int(cy - r_outer - 5))
    rect(clamps, cx - 4, top_y, cx + 4, top_y + 2, 'W')
    put(clamps, [(cx, max(0, top_y - 2)), (cx - 2, max(0, top_y - 1)), (cx + 2, max(0, top_y - 1))], 'W')

    res = volume(compose(36, 36, px, clamps))
    if sw >= 2:
        # Fışkıran kıvılcımlar
        for ox, oy in [(-13, -8), (13, -8), (-14, 5), (14, 5), (0, -14)]:
            sx, sy = cx + ox, cy + oy
            if 0 <= sx < 36 and 0 <= sy < 36:
                res[(sx, sy)] = 'W'
    return _clamp(res, 36, 36)


def build_guardian_exploder():
    w_s = [_ge_frame(f'walk{i}', "side") for i in range(4)]
    sw_s = [_ge_frame(f'swell{i}', "side") for i in range(3)]
    h_s = [_guardian_hit(w_s[0], 36, 36, dx=-2)]
    d_s = _guardian_death6(w_s[0], 36, 36)

    w_d = [_ge_frame(f'walk{i}', "down") for i in range(4)]
    sw_d = [_ge_frame(f'swell{i}', "down") for i in range(3)]
    w_u = [_ge_frame(f'walk{i}', "up") for i in range(4)]
    sw_u = [_ge_frame(f'swell{i}', "up") for i in range(3)]
    h_d = [_guardian_hit(w_d[0], 36, 36, dx=0)]
    h_u = [_guardian_hit(w_u[0], 36, 36, dx=0)]

    frames = [{"Body": f} for f in (w_s + sw_s + h_s + d_s + w_d + sw_d + w_u + sw_u + h_d + h_u)]
    tags = [
        ("walk", 0, 3, 110),
        ("swell", 4, 6, 100),
        ("hit", 7, 7, 120),
        ("death", 8, 13, 110),
        ("walk_down", 14, 17, 110),
        ("swell_down", 18, 20, 100),
        ("walk_up", 21, 24, 110),
        ("swell_up", 25, 27, 100),
        ("hit_down", 28, 28, 120),
        ("hit_up", 29, 29, 120),
    ]
    return ("GuardianExploder", 36, 36, ["Body"], frames, tags)


# ============================================================================
# 4. GuardianDasher (36x36, Body)
#    Var olan: idle(2), dash(1), hit(1), death(6)
#    Sona: warn(2)
# ============================================================================
def _gd_frame(kind):
    dash = (kind == 'dash')
    warn = kind.startswith('warn')
    p = 1 if kind == 'idle1' else 0
    dx = -2 if kind == 'warn0' else (-1 if kind == 'warn1' else (2 if dash else 0))
    px = {}
    # Açık siber-kafes gövde + merkez parlak yatay elmas çekirdek
    poly(px, [(7 + dx, 11), (20 + dx, 10), (20 + dx, 25), (7 + dx, 24)], 'E')
    rect(px, 6 + dx, 10, 9 + dx, 25, 'L')
    poly(px, [(14 + dx, 13), (20 + dx, 17), (14 + dx, 22), (9 + dx, 17)], 'W')
    if not dash and kind != 'warn1':
        rect(px, 13 + dx, 16, 15 + dx, 18, 'E')
        put(px, [(15 + dx, 17)], 'W')
    # Üst ve altta süzülen ayrık zırh kanatları
    wy = 2 if warn else (0 if dash else p)
    poly(px, [(7 + dx, 4 + wy), (18 + dx, 5 + wy), (25 + dx, 8 + wy), (11 + dx, 8 + wy)], 'W')
    poly(px, [(7 + dx, 31 - wy), (18 + dx, 30 - wy), (25 + dx, 27 - wy), (11 + dx, 27 - wy)], 'L')
    # Önde keskin enerji mızrağı ucu
    tip = 35 if dash else (31 + dx)
    poly(px, [(20 + dx, 12), (tip, 17.5), (20 + dx, 23)], 'W')
    rect(px, 21 + dx, 16, min(33, tip - 3), 19, 'E')
    rect(px, 22 + dx, 17, min(34, tip - 1), 18, 'W')
    # Arkada süzülen itici halkası / jet
    jet = {}
    if dash:
        rect(jet, 0, 12, 6, 23, 'W')
        rect(jet, 0, 15, 3, 20, 'L')
        for sy in (6, 29):
            rect(jet, 1, sy, 6, sy + 1, 'W')
    elif warn:
        rect(jet, 2, 13, 4, 22, 'W')
        put(jet, [(1, 14), (1, 17), (1, 21)], 'W' if kind == 'warn1' else 'L')
    else:
        rect(jet, 2, 13 + p, 4, 22 - p, 'L')
        put(jet, [(1, 17)], 'W')
    res = volume(compose(36, 36, jet, px))
    if kind == 'warn1':
        # Titreme & şarj kıvılcımları
        for pxy in [(33, 17), (32, 15), (32, 19), (14, 2), (14, 33)]:
            res[pxy] = 'W'
    elif dash:
        # Keskin hız hilali
        for pxy in [(33, 11), (34, 13), (35, 15), (35, 20), (34, 22), (33, 24)]:
            res[pxy] = 'W'
    return _clamp(res, 36, 36)


def build_guardian_dasher():
    i0, i1, d0 = _gd_frame('idle0'), _gd_frame('idle1'), _gd_frame('dash')
    h0 = _guardian_hit(i0, 36, 36, dx=-2)
    death = _guardian_death6(i0, 36, 36)
    w0, w1 = _gd_frame('warn0'), _gd_frame('warn1')
    frames = [{"Body": f} for f in ([i0, i1, d0, h0] + death + [w0, w1])]
    tags = [
        ("idle", 0, 1, 400),
        ("dash", 2, 2, 100),
        ("hit", 3, 3, 120),
        ("death", 4, 9, 110),
        ("warn", 10, 11, 110),
    ]
    return ("GuardianDasher", 36, 36, ["Body"], frames, tags)


# ============================================================================
# 5. GuardianShielder (48x48, Body)
#    Var olan: walk(4), walk_down(4), walk_up(4), hit(1), death(6), hit_down(1), death_down(6), hit_up(1), death_up(6)
#    Sona: block(1), block_down(1), block_up(1)
# ============================================================================
def _gsh_side(step, blocking=False):
    bob = 1 if step in (1, 3) else 0
    dx = -2 if blocking else 0
    legs = {}
    fl, bl = [(2, 0), (0, 0), (0, 2), (0, 0)][step]
    fx, bx = [(20, 11), (16, 14), (11, 20), (14, 16)][step]
    rect(legs, bx + dx, 36 + bob, bx + 3 + dx, 44 - bl, 'S')
    rect(legs, fx + dx, 36 + bob, fx + 3 + dx, 44 - fl, 'W')

    body = {}
    # Açık siber-kafes gövde + elmas çekirdek
    rect(body, 9 + dx, 18 + bob, 24 + dx, 35 + bob, 'E')
    rect(body, 8 + dx, 18 + bob, 11 + dx, 34 + bob, 'L')
    rect(body, 21 + dx, 18 + bob, 24 + dx, 34 + bob, 'W')
    poly(body, [(16 + dx, 20 + bob), (20 + dx, 26 + bob), (16 + dx, 32 + bob), (12 + dx, 26 + bob)], 'W')
    # Süzülen omuz plakası + kırık maske baş + hale
    poly(body, [(3 + dx, 14 + bob), (9 + dx, 12 + bob), (10 + dx, 19 + bob), (4 + dx, 20 + bob)], 'W')
    rect(body, 11 + dx, 8 + bob, 23 + dx, 16 + bob, 'W')
    rect(body, 15 + dx, 10 + bob, 23 + dx, 14 + bob, 'E')
    put(body, [(19 + dx, 11 + bob), (20 + dx, 11 + bob), (21 + dx, 11 + bob), (20 + dx, 12 + bob)], 'W')
    halo = {}
    rect(halo, 10 + dx, 3 + bob, 13 + dx, 4 + bob, 'W')
    rect(halo, 15 + dx, 1 + bob, 19 + dx, 3 + bob, 'W')
    rect(halo, 21 + dx, 3 + bob, 24 + dx, 4 + bob, 'W')

    # Süzülen enerji-kafes duvar-kalkan (sağda!)
    sh = {}
    sx0 = 26 + (1 if step == 2 else 0) + dx
    col_main = 'W' if blocking else 'L'
    rect(sh, sx0, 10 + bob, sx0 + 15, 42 + bob, 'W')
    rect(sh, sx0 + 2, 12 + bob, sx0 + 13, 40 + bob, 'E' if not blocking else 'W')
    rect(sh, sx0 + 4, 14 + bob, sx0 + 11, 38 + bob, col_main)
    # Kalkan ortasında parlayan çekirdek sütunu + perçinler
    rect(sh, sx0 + 7, 13 + bob, sx0 + 8, 39 + bob, 'W')
    for ry in (12 + bob, 20 + bob, 32 + bob, 40 + bob):
        sh[(sx0 + 1, ry)] = 'O'; sh[(sx0 + 14, ry)] = 'O'

    res = volume(compose(48, 48, legs, body, halo, sh))
    if blocking:
        # Keskin darbe parıltısı ve kıvılcımlar kalkan önünde
        for sy in range(14, 38, 4):
            res[(min(47, sx0 + 17), sy)] = 'W'
            res[(min(47, sx0 + 18), sy + 1)] = 'W'
    return _clamp(res, 48, 48)


def _gsh_fb(view, step, blocking=False):
    bob = 1 if step in (1, 3) else 0
    legs = {}
    ll, rl = [(2, 0), (0, 0), (0, 2), (0, 0)][step]
    rect(legs, 14, 36 + bob, 18, 44 - ll, 'L')
    rect(legs, 29, 36 + bob, 33, 44 - rl, 'L')

    body = {}
    rect(body, 13, 17 + bob, 34, 36 + bob, 'E')
    rect(body, 12, 17 + bob, 15, 35 + bob, 'W')
    rect(body, 32, 17 + bob, 35, 35 + bob, 'W')
    poly(body, [(23, 19 + bob), (29, 26 + bob), (23, 33 + bob), (17, 26 + bob)], 'W' if view == "down" else 'L')
    rect(body, 16, 7 + bob, 31, 16 + bob, 'W')
    if view == "down":
        rect(body, 18, 10 + bob, 29, 14 + bob, 'E')
        put(body, [(20, 11 + bob), (21, 11 + bob), (26, 11 + bob), (27, 11 + bob)], 'W')
    halo = {}
    rect(halo, 15, 3 + bob, 18, 4 + bob, 'W')
    rect(halo, 21, 1 + bob, 26, 3 + bob, 'W')
    rect(halo, 29, 3 + bob, 32, 4 + bob, 'W')

    # İki kat genişliğinde süzülen enerji duvar-kalkan
    sh = {}
    rect(sh, 4, 16 + bob, 43, 40 + bob, 'W')
    rect(sh, 6, 18 + bob, 41, 38 + bob, 'E' if not blocking else 'W')
    rect(sh, 9, 20 + bob, 38, 36 + bob, 'W' if blocking else 'L')
    # Yan süzülen kanatlar + orta çekirdek çizgisi
    rect(sh, 4, 17 + bob, 7, 39 + bob, 'S')
    rect(sh, 40, 17 + bob, 43, 39 + bob, 'S')
    rect(sh, 22, 18 + bob, 25, 38 + bob, 'W')
    for rx in range(8, 41, 8):
        sh[(rx, 17 + bob)] = 'O'; sh[(rx, 39 + bob)] = 'O'

    if view == "down":
        res = volume(compose(48, 48, legs, body, halo, sh))
    else:
        res = volume(compose(48, 48, legs, sh, body, halo))
    if blocking:
        for sx in range(8, 41, 6):
            res[(sx, 42 if view == "down" else 13)] = 'W'
    return _clamp(res, 48, 48)


def build_guardian_shielder():
    w_s = [_gsh_side(i) for i in range(4)]
    w_d = [_gsh_fb("down", i) for i in range(4)]
    w_u = [_gsh_fb("up", i) for i in range(4)]
    h_s = [_guardian_hit(w_s[0], 48, 48, dx=-2)]
    d_s = _guardian_death6(w_s[0], 48, 48)
    h_d = [_guardian_hit(w_d[0], 48, 48, dx=0)]
    d_d = _guardian_death6(w_d[0], 48, 48)
    h_u = [_guardian_hit(w_u[0], 48, 48, dx=0)]
    d_u = _guardian_death6(w_u[0], 48, 48)
    b_s = [_gsh_side(0, blocking=True)]
    b_d = [_gsh_fb("down", 0, blocking=True)]
    b_u = [_gsh_fb("up", 0, blocking=True)]

    frames = [{"Body": f} for f in (w_s + w_d + w_u + h_s + d_s + h_d + d_d + h_u + d_u + b_s + b_d + b_u)]
    tags = [
        ("walk", 0, 3, 150),
        ("walk_down", 4, 7, 150),
        ("walk_up", 8, 11, 150),
        ("hit", 12, 12, 120),
        ("death", 13, 18, 110),
        ("hit_down", 19, 19, 120),
        ("death_down", 20, 25, 110),
        ("hit_up", 26, 26, 120),
        ("death_up", 27, 32, 110),
        ("block", 33, 33, 120),
        ("block_down", 34, 34, 120),
        ("block_up", 35, 35, 120),
    ]
    return ("GuardianShielder", 48, 48, ["Body"], frames, tags)


# ============================================================================
# 6. GuardianSummoner (36x36, Body)
#    Var olan: idle(2), call(2), idle_down(2), call_down(2), idle_up(2), call_up(2),
#              hit(1), death(6), hit_down(1), death_down(6), hit_up(1), death_up(6)
#    Sona: yok
# ============================================================================
def _gsum_frame(kind, gaze=0):
    calling = kind.startswith("call")
    step = 1 if kind.endswith("1") else 0
    bob = step if not calling else (-1 if step == 0 else -2)

    body = {}
    # Altıgen süzülen siber-kafes gövde + dikey parlak elmas çekirdek
    poly(body, [(12, 13 + bob), (23, 13 + bob), (26, 24 + bob), (17, 32 + bob), (9, 24 + bob)], 'E')
    poly(body, [(17, 15 + bob), (22, 22 + bob), (17, 29 + bob), (12, 22 + bob)], 'W')
    # Dış kafes çerçeveleri
    poly(body, [(11, 14 + bob), (13, 14 + bob), (11, 25 + bob), (9, 24 + bob)], 'L')
    poly(body, [(22, 14 + bob), (24, 14 + bob), (26, 24 + bob), (24, 25 + bob)], 'W')
    # Baş + maske + yöne bakan göz
    poly(body, [(13, 6 + bob), (22, 6 + bob), (23, 13 + bob), (12, 13 + bob)], 'W')
    rect(body, 14, 8 + bob, 21, 12 + bob, 'E')
    if gaze == -1:
        put(body, [(15, 8 + bob), (20, 8 + bob)], 'W')
    else:
        gy = 10 + bob + (1 if gaze == 1 else 0)
        put(body, [(15, gy), (16, gy), (19, gy), (20, gy)], 'W')
    # 3 parçalı süzülen hale
    halo = {}
    rect(halo, 10, 3 + bob, 13, 4 + bob, 'W')
    rect(halo, 15, 1 + bob, 20, 3 + bob, 'W')
    rect(halo, 22, 3 + bob, 25, 4 + bob, 'W')

    # Etrafında yarım halka hâlinde 3 süzülen açık siber-kapsül yavru yuvası
    pod_coords = [
        (5, 19 + (step if not calling else -2)),
        (17, 31 + (0 if not calling else 1)),
        (30, 19 + ((1 - step) if not calling else -2)),
    ]
    pods = []
    for (pcx, pcy) in pod_coords:
        pod = {}
        if not calling:
            rect(pod, pcx - 2, pcy - 2, pcx + 2, pcy + 2, 'E')
            rect(pod, pcx - 3, pcy - 1, pcx - 2, pcy + 1, 'L')
            rect(pod, pcx + 2, pcy - 1, pcx + 3, pcy + 1, 'W')
            pod[(pcx, pcy)] = 'W'
        else:
            gap = 1 if step == 0 else 2
            rect(pod, pcx - 3, pcy - 3 - gap, pcx + 3, pcy - 1 - gap, 'W')
            rect(pod, pcx - 3, pcy + 1 + gap, pcx + 3, pcy + 3 + gap, 'L')
            rect(pod, pcx - 2, pcy - 1, pcx + 2, pcy + 1, 'W')
        pods.append(pod)

    arc = {}
    if calling:
        for (ax, ay) in ((9, 25), (12, 28), (23, 28), (26, 25)):
            arc[(ax, ay)] = 'W' if step == 1 else 'L'
        if step == 1:
            for (ax, ay) in ((17, 0), (17, 1), (8, 5), (27, 5)):
                arc[(ax, ay)] = 'W'
    return volume(compose(36, 36, body, halo, *pods, arc))


def build_guardian_summoner():
    base_list = []
    bases_dir = []
    for gaze in (0, 1, -1):
        i0 = _gsum_frame('idle0', gaze)
        i1 = _gsum_frame('idle1', gaze)
        c0 = _gsum_frame('call0', gaze)
        c1 = _gsum_frame('call1', gaze)
        base_list.extend([i0, i1, c0, c1])
        bases_dir.append(i0)

    extra = []
    for idx_d, b0 in enumerate(bases_dir):
        extra.append(_guardian_hit(b0, 36, 36, dx=(-2 if idx_d == 0 else 0)))
        extra.extend(_guardian_death6(b0, 36, 36))

    frames = [{"Body": f} for f in (base_list + extra)]
    tags = [
        ("idle", 0, 1, 300), ("call", 2, 3, 300),
        ("idle_down", 4, 5, 300), ("call_down", 6, 7, 300),
        ("idle_up", 8, 9, 300), ("call_up", 10, 11, 300),
        ("hit", 12, 12, 120), ("death", 13, 18, 110),
        ("hit_down", 19, 19, 120), ("death_down", 20, 25, 110),
        ("hit_up", 26, 26, 120), ("death_up", 27, 32, 110),
    ]
    return ("GuardianSummoner", 36, 36, ["Body"], frames, tags)


# ============================================================================
# 7. GuardianPrism (48x48, Body)
#    Var olan: spin(4), spin_down(4), spin_up(4), hit(1), death(6), hit_down(1), death_down(6), hit_up(1), death_up(6)
#    Sona: warn(2), warn_down(2), warn_up(2)
# ============================================================================
def _gpr_frame(step, gaze=0, warn_step=None):
    bob = 1 if step in (1, 3) else 0
    cx, cy = 24, 24 + bob
    # Siber-kafes dış prizma çerçevesi (dönüşle daralıp genişler)
    hw = [15, 12, 16, 13][step] if warn_step is None else (17 if warn_step == 1 else 15)
    crystal = {}
    pts = [
        (cx, cy - 19), (cx + hw - 2, cy - 10), (cx + hw, cy),
        (cx + hw - 2, cy + 10), (cx, cy + 19),
        (cx - hw + 2, cy + 10), (cx - hw, cy), (cx - hw + 2, cy - 10),
    ]
    poly(crystal, pts, 'W')
    # İç koyu kafes boşluğu
    inner = [
        (cx, cy - 15), (cx + hw - 5, cy - 7), (cx + hw - 3, cy),
        (cx + hw - 5, cy + 7), (cx, cy + 15),
        (cx - hw + 5, cy + 7), (cx - hw + 3, cy), (cx - hw + 5, cy - 7),
    ]
    poly(crystal, inner, 'E')
    # Kırılan ışık çizgileri
    shx = [-3, 0, 3, 1][step]
    for i in range(-11, 12):
        lx = cx + shx + i // 2
        ly = cy + i
        if (lx, ly) in crystal:
            crystal[(lx, ly)] = 'W' if warn_step is not None else 'L'

    # Merkez parlak çekirdek elması + yöne bakan göz
    core = {}
    cw = 8 if warn_step == 1 else (6 if warn_step == 0 else 5)
    ch = 11 if warn_step == 1 else (9 if warn_step == 0 else 8)
    poly(core, [(cx, cy - ch), (cx + cw, cy), (cx, cy + ch), (cx - cw, cy)], 'W')
    if warn_step != 1:
        ey = cy + gaze * 2
        rect(core, cx - 3, ey - 2, cx + 3, ey + 2, 'E')
        put(core, [(cx - 1, ey), (cx, ey), (cx + 1, ey)], 'W')

    # Yörüngede dönen 4 süzülen kristal kıymığı
    sat = {}
    base_ang = step * (math.pi / 4.0)
    rad = 21 if warn_step is None else (19 if warn_step == 0 else 17)
    for k in range(4):
        a = base_ang + k * (math.pi / 2.0)
        sx = int(round(cx + math.cos(a) * rad))
        sy = int(round(cy + math.sin(a) * (rad - 3)))
        rect(sat, sx - 1, sy - 1, sx + 1, sy + 1, 'W' if warn_step is not None else 'L')

    res = volume(compose(48, 48, crystal, core, sat))
    if warn_step is not None:
        # Keskin Arcade ön yüz yıldız parlaması
        reach = 11 if warn_step == 0 else 17
        for d in range(4, reach):
            for ox, oy in ((d, 0), (-d, 0), (0, d), (0, -d)):
                if 0 <= cx + ox < 48 and 0 <= cy + oy < 48:
                    res[(cx + ox, cy + oy)] = 'W'
        if warn_step == 1:
            for d in range(4, 11):
                for ox, oy in ((d, d), (-d, d), (d, -d), (-d, -d)):
                    if 0 <= cx + ox < 48 and 0 <= cy + oy < 48:
                        res[(cx + ox, cy + oy)] = 'W'
    return _clamp(res, 48, 48)


def build_guardian_prism():
    s_s = [_gpr_frame(i, 0) for i in range(4)]
    s_d = [_gpr_frame(i, 1) for i in range(4)]
    s_u = [_gpr_frame(i, -1) for i in range(4)]
    h_s = [_guardian_hit(s_s[0], 48, 48, dx=-2)]
    d_s = _guardian_death6(s_s[0], 48, 48)
    h_d = [_guardian_hit(s_d[0], 48, 48, dx=0)]
    d_d = _guardian_death6(s_d[0], 48, 48)
    h_u = [_guardian_hit(s_u[0], 48, 48, dx=0)]
    d_u = _guardian_death6(s_u[0], 48, 48)
    w_s = [_gpr_frame(0, 0, 0), _gpr_frame(2, 0, 1)]
    w_d = [_gpr_frame(0, 1, 0), _gpr_frame(2, 1, 1)]
    w_u = [_gpr_frame(0, -1, 0), _gpr_frame(2, -1, 1)]

    frames = [{"Body": f} for f in (s_s + s_d + s_u + h_s + d_s + h_d + d_d + h_u + d_u + w_s + w_d + w_u)]
    tags = [
        ("spin", 0, 3, 150),
        ("spin_down", 4, 7, 150),
        ("spin_up", 8, 11, 150),
        ("hit", 12, 12, 120),
        ("death", 13, 18, 110),
        ("hit_down", 19, 19, 120),
        ("death_down", 20, 25, 110),
        ("hit_up", 26, 26, 120),
        ("death_up", 27, 32, 110),
        ("warn", 33, 34, 130),
        ("warn_down", 35, 36, 130),
        ("warn_up", 37, 38, 130),
    ]
    return ("GuardianPrism", 48, 48, ["Body"], frames, tags)


def build_all():
    return [
        build_guardian_runner(),
        build_guardian_shooter(),
        build_guardian_exploder(),
        build_guardian_dasher(),
        build_guardian_shielder(),
        build_guardian_summoner(),
        build_guardian_prism(),
    ]


def main():
    items = build_all()
    if "--preview" in sys.argv:
        for name, w, h, layers, frames, tags in items:
            t_str = [(t[0], t[2] - t[1] + 1) for t in tags]
            print(f"{name:18s} {w}x{h} L={layers} F={len(frames):2d} T={t_str}")
        return
    for name, w, h, layers, frames, tags in items:
        out = write_aseprite(name, w, h, layers, frames, tags)
        print(f"Exported {name:18s} ({w}x{h}, {len(frames):2d} frames) -> {out}")


if __name__ == "__main__":
    main()
