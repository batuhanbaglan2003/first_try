# Görev I (Bölüm 3): Karakter saldırı ve ölüm kareleri (Seçenek 1: Keskin Arcade)
# Var olan etiket adları, kare sayıları, kare sırası ve katman adları %100 korunur.
# Hedef karakterler:
#   Öncelik A: Player, Runner, Shooter, Dasher, Exploder, BossBrawler
#   Öncelik B: Splitter, Shielder, Summoner, Chameleon, Orbiter, Prism, ColorWarden, Miner, Blinker, Swarm, Minion
# Kullanım:
#   python Tools/aseprite/task_i_moves.py --preview
#   python Tools/aseprite/export.py task_i_moves.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PAL, compose, outlined, write_aseprite, shift, ellipse
import player_gen as pg
import enemies2_gen as e2
import bosses_new_gen as bn

rect = e2.rect
disc = e2.disc
poly = e2.poly
put = e2.put
volume = e2.volume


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


# ============================================================================
# KESKİN ARCADE ORTAK YARDIMCILAR (OPT 1)
# ============================================================================
def arcade_hit(base, w, h, dir_x=-1):
    """Keskin Arcade vurulma: net geri sarsılma, parlak üst vurgu + darbe kıvılcımı."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    out = {}
    for (x, y), c in base.items():
        if c == 'O':
            continue
        ny = cy + int((y - cy) * 0.85) + 1
        nx = x + dir_x + (1 if y < cy else 0)
        nc = 'W' if (c == 'L' and y <= cy) else c
        out[(nx, ny)] = nc
    res = _reoutline(out, w, h)
    # Darbe yönünde keskin 3 piksellik kıvılcım
    sx = min(w - 2, x1 + 1) if dir_x <= 0 else max(1, x0 - 1)
    for p in [(sx, max(1, cy - 2)), (sx, min(h - 2, cy + 1)), (cx, max(1, y0 - 1))]:
        res[p] = 'W'
    return _clamp(res, w, h)


def arcade_death_chunks(base, w, h):
    """Keskin Arcade 4 karelik genel ölüm: darbe yıldızı -> çöküp yarılma -> 4-5 katı parça -> neredeyse boş."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    bw, bh = max(4, x1 - x0), max(4, y1 - y0)

    # Kare 0: Sert darbe + geriye/aşağı yamulma + darbe yıldızı
    f0 = {}
    for (x, y), c in base.items():
        if c == 'O':
            continue
        dx = -1 if y < cy else 1
        nc = 'W' if abs(x - cx) <= 1 else c
        f0[(x + dx, y)] = nc
    f0 = _reoutline(f0, w, h)
    sx, sy = max(2, x0), max(2, y0 + 2)
    for p in [(sx, sy), (sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)]:
        if 0 <= p[0] < w and 0 <= p[1] < h:
            f0[p] = 'W'

    # Kare 1: Gövde 2 ana blok hâlinde çöker
    p_l, p_r = {}, {}
    rect(p_l, max(1, cx - bw // 2), min(h - 4, cy + 1), max(2, cx - 1), min(h - 2, y1), 'W')
    rect(p_l, max(1, cx - bw // 2), min(h - 3, y1 - 1), max(2, cx - 1), min(h - 2, y1), 'S')
    rect(p_r, min(w - 3, cx + 1), min(h - 4, cy + 2), min(w - 2, cx + bw // 2), min(h - 2, y1), 'L')
    rect(p_r, min(w - 3, cx + 1), min(h - 3, y1 - 1), min(w - 2, cx + bw // 2), min(h - 2, y1), 'S')
    f1 = compose(w, h, p_l, p_r)
    for p in [(cx, max(1, cy - 2)), (cx - 2, max(1, cy - 3)), (cx + 2, max(1, cy - 2))]:
        f1[p] = 'W'

    # Kare 2: 4-5 net katı parçaya dağılma
    parts = []
    for ox, oy, pw, ph, col in [
        (-bw // 3, bh // 4, 3, 2, 'W'),
        (bw // 3, bh // 4, 3, 2, 'L'),
        (-bw // 4, -bh // 6, 2, 1, 'L'),
        (bw // 4, -bh // 6, 2, 1, 'W'),
        (0, bh // 3, 2, 1, 'S'),
    ]:
        p = {}
        px0, py0 = max(1, min(w - 3, cx + ox)), max(1, min(h - 3, cy + oy))
        rect(p, px0, py0, min(w - 2, px0 + pw - 1), min(h - 2, py0 + ph - 1), col)
        parts.append(p)
    f2 = compose(w, h, *parts)
    for p in [(max(1, cx - 3), max(1, cy - 1)), (min(w - 2, cx + 3), max(1, cy - 1))]:
        f2[p] = 'W'

    # Kare 3: Neredeyse boş (3-4 piksel)
    f3 = _clamp({
        (max(1, cx - bw // 3), min(h - 2, y1 - 1)): 'S',
        (cx, min(h - 2, y1)): 'L',
        (min(w - 2, cx + bw // 3), min(h - 2, y1 - 1)): 'S',
    }, w, h)
    return [f0, f1, f2, f3]


def arcade_death_short2(base, w, h):
    """Swarm / Minion için 2 karelik keskin kıvılcım ölümü."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    f0 = {}
    for ox, oy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
        nx, ny = cx + ox, cy + oy
        if 0 <= nx < w and 0 <= ny < h:
            f0[(nx, ny)] = 'W'
    for ox, oy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
        nx, ny = cx + ox, cy + oy
        if 0 <= nx < w and 0 <= ny < h:
            f0[(nx, ny)] = 'L'
    f0 = _clamp(outlined(f0), w, h)
    f1 = _clamp({(max(1, cx - 2), cy): 'S', (min(w - 2, cx + 2), min(h - 2, cy + 1)): 'L'}, w, h)
    return [f0, f1]


# ============================================================================
# ÖNCELİK A — 1. PLAYER (16x24, Body + Scarf)
# ============================================================================
def _player_recoil(dir_, legs, head_dx, head_dy, torso_dx, torso_dy, scarf_px, scarf_dx=0, scarf_dy=0):
    """16x24 sınırlarından taşmadan/kesilmeden oyuncu gövde + atkı karesi üretir."""
    torso = pg.TORSO['side' if dir_ == 'side' else 'front']
    body = pg.compose(
        pg.part(pg.LEGS[legs], 20),
        pg.shift(pg.part(torso, 14), torso_dx, torso_dy),
        pg.shift(pg.part(pg.HEAD[dir_], 3), head_dx, head_dy),
    )
    sc = pg.compose(pg.shift(scarf_px, scarf_dx, scarf_dy))
    return _clamp(body, 16, 24), _clamp(sc, 16, 24)


def build_player():
    frames = [{"Body": b, "Scarf": s} for (b, s) in pg.F]
    tags = list(pg.TAGS)
    idx = len(frames)

    # hit_down (1), hit_up (1), hit_side (1)
    # Kafa ve gövde 16x24 sınırları içinde geri/aşağı sıkışır; hiçbir karede boş cel veya kesilme olmaz.
    hit_specs = [
        ("down", _player_recoil('down', 'stand', 0, 2, 0, 1, pg.scarf_down(1), 0, 1)),
        ("up",   _player_recoil('up',   'stand', 0, 2, 0, 1, pg.scarf_up(1),   0, 1)),
        ("side", _player_recoil('side', 'sstand', -1, 2, -1, 1, pg.part(pg.SIDE_SCARF['walkA'], 14), -1, 1)),
    ]
    for dname, (hb, hs) in hit_specs:
        frames.append({"Body": hb, "Scarf": hs})
        tags.append((f"hit_{dname}", idx, idx, 120))
        idx += 1

    # shoot_down (2), shoot_up (2), shoot_side (2)
    # Kare 0: temiz 1px geri tepme + atkı gövdeyle hizalı savrulur (kenardan kesilme yok)
    # Kare 1: öne toparlanma
    shoot_specs = [
        ("down",
         (_clamp(shift(pg.F[0][0], 0, -1), 16, 24), _clamp(shift(pg.F[0][1], 0, -1), 16, 24)),
         pg.frame('down', 'stand', 1, 0, pg.scarf_down(-1))),
        ("up",
         _player_recoil('up', 'stand', 0, 1, 0, 1, pg.scarf_up(-1), 0, 1),
         pg.frame('up', 'stand', 0, 0, pg.scarf_up(1))),
        ("side",
         (_clamp(shift(pg.F[4][0], -1, 0), 16, 24), _clamp(pg.compose(pg.shift(pg.part(pg.SIDE_SCARF['walkA'], 14), -1, 0)), 16, 24)),
         pg.frame('side', 'sstand', 1, 0, pg.part(pg.SIDE_SCARF['idle0'], 14))),
    ]
    for dname, (b0, s0), (b1, s1) in shoot_specs:
        frames.append({"Body": b0, "Scarf": s0})
        frames.append({"Body": b1, "Scarf": s1})
        tags.append((f"shoot_{dname}", idx, idx + 1, 90))
        idx += 2

    return ("Player", 16, 24, ["Body", "Scarf"], frames, tags)


# ============================================================================
# ÖNCELİK A — 2. RUNNER (24x24, Body) — Opt 1 taslağı birebir + down/up!
# ============================================================================
def _runner_lunge(step, suf):
    px = {}
    if suf == "":
        if step == 0:
            rect(px, 6, 19, 8, 22, 'S'); rect(px, 12, 19, 14, 22, 'W')
            rect(px, 7, 15, 14, 20, 'W'); rect(px, 7, 19, 14, 20, 'S')
            rect(px, 4, 16, 6, 18, 'S')
            e2.helmet_dome(px, 10, 9)
            rect(px, 9, 4, 10, 6, 'L')
            rect(px, 4, 10, 16, 15, 'W'); rect(px, 6, 11, 15, 15, 'E')
            put(px, [(10, 13), (11, 13), (13, 13), (14, 13)], 'W')
            return compose(24, 24, px)
        else:
            rect(px, 5, 17, 9, 20, 'S')
            rect(px, 9, 12, 17, 17, 'W'); rect(px, 9, 16, 17, 17, 'S')
            rect(px, 16, 12, 20, 14, 'W')
            e2.helmet_dome(px, 15, 7)
            rect(px, 13, 2, 14, 4, 'L')
            rect(px, 9, 8, 20, 12, 'W'); rect(px, 12, 9, 19, 12, 'E')
            put(px, [(14, 10), (15, 10), (17, 10), (18, 10)], 'W')
            res = compose(24, 24, px)
            for p in [(21, 7), (22, 8), (23, 9), (23, 10), (23, 11), (22, 12), (21, 13), (22, 10)]:
                res[p] = 'W'
            for p in [(1, 11), (2, 11), (3, 11), (2, 14), (3, 14), (4, 14), (1, 17), (2, 17)]:
                res[p] = 'W' if p[0] > 1 else 'L'
            return _clamp(res, 24, 24)
    else:
        orig_runner = next(fr for (n, fr, _) in e2.GROUP1 if n == "Runner")
        base = orig_runner[4] if suf == "_down" else orig_runner[8]
        if step == 0:
            res = _clamp(shift(base, 0, -2 if suf == "_down" else 2), 24, 24)
            return res
        else:
            res = _clamp(shift(base, 0, 2 if suf == "_down" else -2), 24, 24)
            hy = 23 if suf == "_down" else 0
            hy2 = 22 if suf == "_down" else 1
            for x in range(7, 17):
                res[(x, hy)] = 'W'
            for x in (9, 10, 13, 14):
                res[(x, hy2)] = 'W'
            # Arkada hız çizgileri
            ty = 2 if suf == "_down" else 21
            for x in (8, 12, 15):
                res[(x, ty)] = 'W'; res[(x, ty + (1 if suf == "_down" else -1))] = 'L'
            return _clamp(res, 24, 24)


def _runner_death(suf):
    # Kare 0: sert darbe öne eğilme + yıldız
    px0 = {}
    rect(px0, 8, 18, 10, 22, 'S'); rect(px0, 13, 18, 15, 22, 'W')
    rect(px0, 9, 13, 17, 18, 'W')
    e2.helmet_dome(px0, 15 if suf == "" else 12, 8)
    rect(px0, 10 if suf == "" else 7, 9, 20 if suf == "" else 17, 13, 'W')
    if suf != "_up":
        rect(px0, 13 if suf == "" else 9, 10, 19 if suf == "" else 15, 13, 'E')
    f0 = compose(24, 24, px0)
    for p in [(6, 9), (7, 10), (5, 10), (6, 11), (4, 8), (8, 8)]:
        f0[p] = 'W'
    # Kare 1: öne yuvarlanma, miğfer fırlıyor
    h_px = {}
    e2.helmet_dome(h_px, 17 if suf == "" else 13, 10, 4.5, 3.8)
    if suf != "_up":
        rect(h_px, 14 if suf == "" else 10, 11, 20 if suf == "" else 16, 14, 'E')
    b_px = {}
    rect(b_px, 7, 14, 14, 19, 'W'); rect(b_px, 7, 18, 14, 19, 'S')
    rect(b_px, 4, 16, 6, 19, 'S')
    f1 = compose(24, 24, b_px, h_px)
    # Kare 2: 4-5 net katı parçaya bölünme
    p1 = {(17, 16): 'W', (18, 16): 'W', (19, 16): 'L', (18, 17): 'S', (17, 17): 'E'}
    p2 = {(9, 17): 'W', (10, 17): 'W', (11, 17): 'L', (10, 18): 'S'}
    p3 = {(5, 14): 'L', (6, 14): 'S'}
    p4 = {(14, 11): 'W', (15, 11): 'L'}
    p5 = {(12, 20): 'S', (13, 20): 'S'}
    f2 = compose(24, 24, p1, p2, p3, p4, p5)
    put(f2, [(8, 12), (20, 12), (14, 18)], 'W')
    # Kare 3: neredeyse boş
    f3 = {(6, 19): 'S', (11, 20): 'L', (17, 19): 'S', (19, 20): 'O'}
    return [_clamp(f0, 24, 24), _clamp(f1, 24, 24), _clamp(f2, 24, 24), f3]


# ============================================================================
# ÖNCELİK A — 3. SHOOTER (24x24, Body + Gun) — Opt 1 taslağı birebir!
# ============================================================================
def _shooter_custom():
    g_base = e2.shooter_gun()
    b_idle0 = e2.shooter('idle0')
    b_idle1 = e2.shooter('idle1')
    # fire: belirgin geri tepme + namlu alevi
    b_fire = _clamp(shift(e2.shooter('fire'), -1, 0), 24, 24)
    g_fire = _clamp(shift(g_base, -1, 0), 24, 24)
    for p in [(21, 10), (22, 11), (23, 12), (22, 13), (21, 14), (22, 12)]:
        g_fire[p] = 'W'
    # hit
    b_hit = arcade_hit(b_idle0, 24, 24, dir_x=-1)
    g_hit = _clamp(shift(g_base, -1, 1), 24, 24)
    # death (4): silah düşer, gövde çatlayıp çöker
    d0_b = _clamp(shift(e2.shooter('fire'), -1, 0), 24, 24)
    d0_g = {}; rect(d0_g, 14, 15, 21, 17, 'W'); rect(d0_g, 14, 17, 21, 17, 'S')
    d0_g = compose(24, 24, d0_g)

    b1 = {}; rect(b1, 5, 14, 11, 21, 'W'); rect(b1, 5, 19, 11, 21, 'S')
    b2 = {}; rect(b2, 13, 15, 18, 21, 'L'); rect(b2, 13, 19, 18, 21, 'S')
    d1_b = compose(24, 24, b1, b2)
    put(d1_b, [(12, 12), (10, 10), (14, 11)], 'W')
    g1 = {}; rect(g1, 15, 20, 22, 22, 'W')
    d1_g = compose(24, 24, g1)

    p1 = {}; rect(p1, 6, 19, 10, 21, 'S')
    p2 = {}; rect(p2, 12, 20, 16, 21, 'L')
    d2_b = compose(24, 24, p1, p2)
    put(d2_b, [(9, 16), (15, 17)], 'W')
    p3 = {}; rect(p3, 18, 20, 22, 21, 'S')
    d2_g = compose(24, 24, p3)

    d3_b = {(7, 21): 'S', (13, 21): 'L'}
    d3_g = {(19, 21): 'L', (20, 21): 'S'}

    # warn (2): namlu ucunda keskin yıldız parlaması
    w0_b = b_idle1
    w0_g = dict(g_base)
    for x in range(15, 22): w0_g[(x, 12)] = 'W'
    for p in [(21, 12), (22, 11), (22, 13), (23, 12)]: w0_g[p] = 'W'

    w1_b = b_idle1
    w1_g = dict(g_base)
    for x in range(13, 23): w1_g[(x, 12)] = 'W'
    for p in [(22, 9), (22, 10), (22, 11), (22, 13), (22, 14), (22, 15),
              (20, 12), (21, 12), (23, 12), (21, 11), (23, 11), (21, 13), (23, 13)]:
        w1_g[p] = 'W'

    frames = [
        {"Body": b_idle0, "Gun": g_base},
        {"Body": b_idle1, "Gun": g_base},
        {"Body": b_fire,  "Gun": g_fire},
        {"Body": b_hit,   "Gun": g_hit},
        {"Body": d0_b,    "Gun": d0_g},
        {"Body": d1_b,    "Gun": d1_g},
        {"Body": d2_b,    "Gun": d2_g},
        {"Body": d3_b,    "Gun": d3_g},
        {"Body": w0_b,    "Gun": _clamp(w0_g, 24, 24)},
        {"Body": w1_b,    "Gun": _clamp(w1_g, 24, 24)},
    ]
    tags = [("idle", 0, 1, 400), ("fire", 2, 2, 100), ("hit", 3, 3, 120), ("death", 4, 7, 120), ("warn", 8, 9, 140)]
    return ("Shooter", 24, 24, ["Body", "Gun"], frames, tags)


# ============================================================================
# ÖNCELİK A — 4. DASHER (24x24, Body)
# ============================================================================
def _dasher_custom():
    i0 = e2.dasher('idle0')
    i1 = e2.dasher('idle1')
    # dash: keskin hız hilali + güçlü arka itici
    d0 = dict(e2.dasher('dash'))
    for p in [(22, 7), (23, 9), (23, 11), (23, 12), (23, 14), (22, 16)]:
        d0[p] = 'W'
    for sy in (9, 12, 15):
        d0[(0, sy)] = 'W'; d0[(1, sy)] = 'W'
    d0 = _clamp(d0, 24, 24)
    # warn (2): yere çömelip titreme + ok şarj parlaması
    w0 = {}
    for (x, y), c in i0.items():
        if c == 'O': continue
        ny = 12 + int((y - 12) * 0.82) + 1
        w0[(x - 2, ny)] = c
    w0 = _reoutline(w0, 24, 24)
    w0[(21, 12)] = 'W'; w0[(20, 11)] = 'W'; w0[(20, 13)] = 'W'

    w1 = {}
    for (x, y), c in i0.items():
        if c == 'O': continue
        ny = 12 + int((y - 12) * 0.78) + 2
        w1[(x - 1, ny)] = 'W' if (x > 13 and c != 'E') else c
    w1 = _reoutline(w1, 24, 24)
    for p in [(22, 12), (21, 10), (21, 14), (2, 10), (2, 14), (1, 12)]:
        w1[p] = 'W'

    h0 = arcade_hit(i0, 24, 24, dir_x=-2)
    death = arcade_death_chunks(i0, 24, 24)
    frames = [{"Body": f} for f in ([i0, i1, d0, h0] + death + [w0, w1])]
    tags = [("idle", 0, 1, 400), ("dash", 2, 2, 100), ("hit", 3, 3, 120), ("death", 4, 7, 120), ("warn", 8, 9, 110)]
    return ("Dasher", 24, 24, ["Body"], frames, tags)


# ============================================================================
# ÖNCELİK A — 5. EXPLODER (24x24, Body) — Korkutucu swell (3) + hit (1), 3 yön!
# ============================================================================
def _exploder_swell_scary(idx, view="side"):
    """O10: daha korkutucu şişme — büyüyen küre, açılan dişli ağız, parlak çatlaklar, kıvılcımlar."""
    r = [7.2, 8.4, 9.6][idx]
    cx = 12.0 + ([-0.6, 0.6, 0.0][idx])
    cy = 13.0
    body = ellipse(cx, cy, r, r - 0.5)
    # Parlak çatlak damarları (şişme arttıkça tüm yüzeyi kaplar)
    if idx >= 1:
        for d in range(-4, 5):
            if (int(cx) + d, int(cy) + d) in body:
                body[(int(cx) + d, int(cy) + d)] = 'W'
            if idx == 2 and (int(cx) - d, int(cy) + d) in body:
                body[(int(cx) - d, int(cy) + d)] = 'W'
    if view != "up":
        ex = 1 if view == "side" else 0
        # Kızgın eğik gözler
        rect(body, 8 + ex, 9, 10 + ex, 11, 'E')
        rect(body, 14 + ex, 9, 16 + ex, 11, 'E')
        body[(9 + ex, 10)] = 'W'; body[(15 + ex, 10)] = 'W'
        # Korkutucu açılan dişli ağız
        mh = 2 + idx
        rect(body, 8 + ex, 13, 16 + ex, min(20, 13 + mh), 'E')
        for tx in (9 + ex, 12 + ex, 15 + ex):
            body[(tx, 13)] = 'W'
            if mh >= 3:
                body[(tx - 1, min(20, 13 + mh))] = 'W'
    # Tepede patlamaya hazır dev fitil kıvılcımı
    top = max(1, int(cy - r) - 1)
    spark = {}
    spark[(12, top)] = 'W'
    for ox, oy in [(-2, -1), (2, -1), (0, -2)]:
        if 0 <= 12 + ox < 24 and 0 <= top + oy < 24:
            spark[(12 + ox, top + oy)] = 'W'
    res = volume(compose(24, 24, body, spark))
    if idx == 2:
        for p in [(2, 6), (21, 6), (1, 15), (22, 15), (12, 0)]:
            res[p] = 'W'
    return _clamp(res, 24, 24)


def _exploder_custom():
    orig_exp = next(fr for (n, fr, _) in e2.GROUP1 if n == "Exploder")
    w_s = orig_exp[0:4]
    sw_s = [_exploder_swell_scary(i, "side") for i in range(3)]
    w_d = orig_exp[7:11]
    sw_d = [_exploder_swell_scary(i, "down") for i in range(3)]
    w_u = orig_exp[14:18]
    sw_u = [_exploder_swell_scary(i, "up") for i in range(3)]
    h_s = [arcade_hit(w_s[0], 24, 24, dir_x=-1)]
    h_d = [arcade_hit(w_d[0], 24, 24, dir_x=0)]
    h_u = [arcade_hit(w_u[0], 24, 24, dir_x=0)]

    frames = [{"Body": f} for f in (w_s + sw_s + w_d + sw_d + w_u + sw_u + h_s + h_d + h_u)]
    tags = [
        ("walk", 0, 3, 120), ("swell", 4, 6, 120),
        ("walk_down", 7, 10, 120), ("swell_down", 11, 13, 120),
        ("walk_up", 14, 17, 120), ("swell_up", 18, 20, 120),
        ("hit", 21, 21, 120), ("hit_down", 22, 22, 120), ("hit_up", 23, 23, 120),
    ]
    return ("Exploder", 24, 24, ["Body"], frames, tags)


# ============================================================================
# ÖNCELİK A — 6. BossBrawler (48x48, Body) — punch(2), charge(2), land(1)
# ============================================================================
def build_boss_brawler():
    orig = bn.boss_brawler_frames()
    # Var olan etiketler: idle(2):0..1, walk(4):2..5, charge(2):6..7, jump(1):8, land(1):9, punch(2):10..11, stun(2):12..13
    # charge (6..7): iyice öne eğilmiş ağır boğa koşusu + keskin hız çizgileri
    c0 = bn._brawler_frame(dy=3, leg_l_dy=-4, leg_r_dy=2, fist_l_off=(-2, -5), fist_r_off=(2, 2), head_off=(1, 3), lean=2)
    c1 = bn._brawler_frame(dy=3, leg_l_dy=2, leg_r_dy=-4, fist_l_off=(-2, 2), fist_r_off=(2, -5), head_off=(-1, 3), lean=-2)
    for cf, sy_off in ((c0, 0), (c1, 2)):
        for sy in (14 + sy_off, 22 + sy_off, 30 + sy_off):
            for sx in (0, 1, 2, 3):
                cf[(sx, sy)] = 'W' if sx >= 2 else 'L'

    # land (9): derin çömelme + geniş keskin şok dalgası yayı
    land = bn._brawler_frame(dy=6, leg_l_dy=2, leg_r_dy=2, fist_l_off=(-2, 2), fist_r_off=(2, 2), head_off=(0, 3), wide=3, slam_fx=True)
    for sx in range(1, 47):
        if sx % 2 == 0:
            land[(sx, 46)] = 'W'
    for sx in (3, 4, 10, 11, 36, 37, 43, 44):
        land[(sx, 43)] = 'W'; land[(sx, 44)] = 'W'

    # punch (10..11): 0 = abartılı geri çekiş + parlayan yumruk, 1 = dev yumruk ileri + keskin beyaz darbe hilali!
    p0 = bn._brawler_frame(dy=1, fist_l_off=(3, -4), fist_r_off=(3, -9), head_off=(-2, 0), lean=-2)
    for pxy in [(43, 16), (45, 18), (44, 21), (46, 20)]:
        p0[pxy] = 'W'
    p1 = bn._brawler_frame(dy=0, fist_l_off=(-3, 2), fist_r_off=(-12, -5), head_off=(3, 0), lean=3, punch_fx=True)
    # Dev yumruğun önünde keskin beyaz darbe hilali
    for pxy in [
        (16, 17), (15, 19), (14, 21), (14, 23), (14, 25), (14, 27), (15, 29), (16, 31),
        (15, 21), (15, 23), (15, 25), (15, 27),
        (17, 16), (17, 32),
    ]:
        p1[pxy] = 'W'

    orig[6] = _clamp(c0, 48, 48)
    orig[7] = _clamp(c1, 48, 48)
    orig[9] = _clamp(land, 48, 48)
    orig[10] = _clamp(p0, 48, 48)
    orig[11] = _clamp(p1, 48, 48)

    tags = [
        ("idle", 0, 1, 420), ("walk", 2, 5, 150), ("charge", 6, 7, 110),
        ("jump", 8, 8, 180), ("land", 9, 9, 180), ("punch", 10, 11, 130), ("stun", 12, 13, 220),
    ]
    return ("BossBrawler", 48, 48, ["Body"], [{"Body": f} for f in orig], tags)


# ============================================================================
# ÖNCELİK B — TİPE ÖZEL ÖLÜM VE SALDIRI HAREKETLERİ (OPT 1)
# ============================================================================
def _death_split_arcade(base, w, h):
    """Splitter ölümü (4): ortadan keskin yarılma -> iki yarı açılır -> 4 küçük parça -> neredeyse boş."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    # Kare 0: ortada dikey beyaz yarık
    f0 = dict(base)
    for y in range(max(1, y0 - 1), min(h - 1, y1 + 2)):
        f0[(cx, y)] = 'W'
    # Kare 1: iki yarı 3px ayrılır
    f1 = {}
    for (x, y), c in base.items():
        if c == 'O': continue
        dx = -3 if x <= cx else 3
        f1[(x + dx, y + 1)] = 'W' if abs(x - cx) <= 1 else c
    f1 = _reoutline(f1, w, h)
    # Kare 2: her yarı ikiye kırılır (4 katı parça)
    p1, p2, p3, p4 = {}, {}, {}, {}
    rect(p1, max(1, cx - 7), cy - 2, max(2, cx - 5), cy, 'W')
    rect(p2, max(1, cx - 8), cy + 3, max(2, cx - 5), cy + 5, 'L')
    rect(p3, min(w - 3, cx + 5), cy - 2, min(w - 2, cx + 7), cy, 'W')
    rect(p4, min(w - 3, cx + 5), cy + 3, min(w - 2, cx + 8), cy + 5, 'L')
    f2 = compose(w, h, p1, p2, p3, p4)
    # Kare 3: neredeyse boş
    f3 = _clamp({(max(1, cx - 6), cy + 4): 'S', (min(w - 2, cx + 6), cy + 4): 'S', (cx, cy + 2): 'L'}, w, h)
    return [_clamp(f0, w, h), f1, f2, f3]


def _block_arcade(base, w, h, suf):
    """Shielder block (1): kalkan bembeyaz parlar + geri 1px sarsılma + keskin darbe kıvılcımları."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    out = {}
    dx = -1 if suf == "" else 0
    for (x, y), c in base.items():
        if c == 'O': continue
        front = (x >= cx - 1) if suf == "" else (y >= cy if suf == "_down" else y <= cy)
        out[(x + dx, y)] = 'W' if (front and c != 'E') else c
    res = _reoutline(out, w, h)
    if suf == "":
        sx = min(w - 2, x1 + 1)
        for sy in (cy - 5, cy - 2, cy + 1, cy + 4):
            if 0 <= sy < h: res[(sx, sy)] = 'W'
        if sx + 1 < w:
            res[(sx + 1, cy - 3)] = 'W'; res[(sx + 1, cy + 2)] = 'W'
    else:
        sy = min(h - 2, y1 + 1) if suf == "_down" else max(1, y0 - 1)
        for sx in (cx - 5, cx - 1, cx + 3, cx + 6):
            if 0 <= sx < w: res[(sx, sy)] = 'W'
    return _clamp(res, w, h)


def _summoner_call_arcade(base, w, h, step):
    """Summoner call (2): yükselme + tepede keskin çağırma yıldızı."""
    res = _clamp(shift(base, 0, -1 if step == 0 else -2), w, h)
    x0, y0, x1, y1 = _bbox(res)
    cx = (x0 + x1) // 2
    ty = max(2, y0 - 2)
    if step == 0:
        for p in [(cx, ty), (cx - 2, ty + 1), (cx + 2, ty + 1)]:
            if 0 <= p[0] < w and 0 <= p[1] < h: res[p] = 'W'
    else:
        for p in [(cx, ty), (cx - 1, ty), (cx + 1, ty), (cx, ty - 1), (cx, ty + 1),
                  (cx - 3, ty), (cx + 3, ty), (cx - 2, ty + 2), (cx + 2, ty + 2)]:
            if 0 <= p[0] < w and 0 <= p[1] < h: res[p] = 'W'
    return _clamp(res, w, h)


def _chameleon_shift_arcade(base, w, h, step):
    """Chameleon shift (2): keskin diyagonal faz parlaması + hafif kayma."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    out = {}
    for (x, y), c in base.items():
        if c == 'O': continue
        sh = (1 if (y // 3) % 2 == 0 else -1) * (1 if step == 0 else 2)
        band = abs((x - cx) - (y - cy) + (3 if step == 0 else -3)) <= 2
        out[(x + sh, y)] = 'W' if band else c
    res = _reoutline(out, w, h)
    if step == 1:
        for p in [(max(1, x0 - 1), cy - 3), (min(w - 2, x1 + 1), cy + 3)]:
            res[p] = 'W'
    return _clamp(res, w, h)


def _prism_warn_arcade(base, w, h, step):
    """Prism warn (2): ön yüz bembeyaz yıldız parlaması."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    res = dict(base)
    rad = 4 if step == 0 else 7
    for (x, y), c in list(res.items()):
        if c not in ('O', 'E') and abs(x - cx) <= rad and abs(y - cy) <= rad:
            res[(x, y)] = 'W'
    reach = 7 if step == 0 else 12
    for d in range(3, reach):
        for ox, oy in ((d, 0), (-d, 0), (0, d), (0, -d)):
            if 0 <= cx + ox < w and 0 <= cy + oy < h:
                res[(cx + ox, cy + oy)] = 'W'
    if step == 1:
        for d in range(3, 8):
            for ox, oy in ((d, d), (-d, d), (d, -d), (-d, -d)):
                if 0 <= cx + ox < w and 0 <= cy + oy < h:
                    res[(cx + ox, cy + oy)] = 'W'
    return _clamp(res, w, h)


def _warden_cast_arcade(base, w, h, step):
    """ColorWarden cast (2): yükselme + etrafta keskin kalkan halkası."""
    res = _clamp(shift(base, 0, -1 if step == 0 else -2), w, h)
    x0, y0, x1, y1 = _bbox(res)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    r = 10 if step == 0 else 13
    for ox, oy in ((r, 0), (-r, 0), (0, r), (0, -r),
                   (r - 3, r - 3), (-r + 3, r - 3), (r - 3, -r + 3), (-r + 3, -r + 3)):
        nx, ny = cx + ox, cy + oy
        if 0 <= nx < w and 0 <= ny < h:
            res[(nx, ny)] = 'W'
            if step == 1 and 0 <= nx + (1 if ox > 0 else -1) < w:
                res[(nx + (1 if ox > 0 else -1), ny)] = 'L'
    return _clamp(res, w, h)


def _miner_drop_arcade(base, w, h, step):
    """Miner drop (2): belirgin öne eğilme + yerde parlayan mayın."""
    x0, y0, x1, y1 = _bbox(base)
    cx = (x0 + x1) // 2
    out = {}
    dy = 2 if step == 0 else 3
    for (x, y), c in base.items():
        if c == 'O': continue
        ny = min(h - 3, y + (dy if y < y1 - 2 else 0))
        out[(x, ny)] = c
    res = _reoutline(out, w, h)
    my = min(h - 2, y1)
    if step == 0:
        res[(cx, my)] = 'L'
    else:
        rect(res, cx - 2, my - 1, cx + 2, my, 'W')
        res[(cx, my - 2)] = 'W'
    return _clamp(res, w, h)


def _blinker_fade_arcade(base, w, h, step):
    """Blinker fade (3): keskin faz çıkışı -> daralan dikey ışık sütunu -> ince sönen çizgi."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if step == 0:
        out = {}
        for (x, y), c in base.items():
            if c == 'O': continue
            nx = cx + int((x - cx) * 0.72)
            out[(nx, y)] = 'W' if abs(x - cx) <= 2 else c
        return _reoutline(out, w, h)
    elif step == 1:
        col = {}
        rect(col, cx - 1, max(2, y0), cx + 1, min(h - 3, y1), 'W')
        col[(cx - 2, cy)] = 'L'; col[(cx + 2, cy)] = 'L'
        return compose(w, h, col)
    else:
        res = {}
        for y in range(max(3, y0 + 2), min(h - 3, y1 - 1), 2):
            res[(cx, y)] = 'W' if abs(y - cy) <= 3 else 'L'
        return _clamp(res, w, h)


def _orbiter_custom():
    g_base = e2.orbiter_gun()
    f0 = e2.orbiter(0)
    f1 = e2.orbiter(1)
    h0 = arcade_hit(f0, 24, 24, dir_x=-1)
    gh = _clamp(shift(g_base, -1, 1), 24, 24)
    death_b = arcade_death_chunks(f0, 24, 24)
    death_g = [
        _clamp(shift(g_base, 0, 3), 24, 24),
        _clamp(shift(g_base, 1, 7), 24, 24),
        {},
        {},
    ]
    # warn (2): namlu + halka yıldız parlaması
    w0_b = dict(f0)
    w0_g = dict(g_base)
    gx0, gy0, gx1, gy1 = _bbox(w0_g)
    for gy in range(gy0, gy1 + 1): w0_g[(gx1, gy)] = 'W'
    w1_b = _prism_warn_arcade(f1, 24, 24, 0)
    w1_g = dict(w0_g)
    if gx1 + 1 < 24:
        midy = (gy0 + gy1) // 2
        for p in [(gx1 + 1, midy), (gx1, midy - 2), (gx1, midy + 2)]:
            if 0 <= p[0] < 24 and 0 <= p[1] < 24: w1_g[p] = 'W'

    frames = [
        {"Body": f0, "Gun": g_base},
        {"Body": f1, "Gun": g_base},
        {"Body": h0, "Gun": gh},
    ]
    for db, dg in zip(death_b, death_g):
        frames.append({"Body": db, "Gun": dg})
    frames.append({"Body": w0_b, "Gun": _clamp(w0_g, 24, 24)})
    frames.append({"Body": w1_b, "Gun": _clamp(w1_g, 24, 24)})
    tags = [("fly", 0, 1, 200), ("hit", 2, 2, 120), ("death", 3, 6, 120), ("warn", 7, 8, 130)]
    return ("Orbiter", 24, 24, ["Body", "Gun"], frames, tags)


def build_remaining_enemies():
    out = []
    out.append(_shooter_custom())
    out.append(_dasher_custom())
    out.append(_exploder_custom())
    out.append(_orbiter_custom())

    # Kalan 11 normal düşman (Runner dahil) — var olan kareler korunur, hedef etiketler yeniden çizilir
    all_entries = [(n, fr, tg, 24) for (n, fr, tg) in e2.GROUP1 + e2.GROUP2] + list(e2.GROUP3)
    skip = {"Shooter", "Dasher", "Exploder", "Orbiter"}

    for name, orig_frames, orig_tags, size in all_entries:
        if name in skip:
            continue
        frames = [{"Body": f} for f in orig_frames]
        tags = list(orig_tags)
        has_dirs = any(t[0].endswith("_down") for t in orig_tags)
        if has_dirs:
            per_dir = len(orig_frames) // 3
            base_by_dir = [("", orig_frames[0]), ("_down", orig_frames[per_dir]), ("_up", orig_frames[per_dir * 2])]
        else:
            base_by_dir = [("", orig_frames[0])]

        # Mevcut etiketler içinde yeniden çizilecek olanlar: Summoner(call), Blinker(fade)
        if name == "Summoner":
            for d_idx, (suf, base) in enumerate(base_by_dir):
                # idle(2), call(2) her yönde
                c_start = d_idx * 4 + 2
                frames[c_start] = {"Body": _summoner_call_arcade(base, size, size, 0)}
                frames[c_start + 1] = {"Body": _summoner_call_arcade(base, size, size, 1)}
        elif name == "Blinker":
            for d_idx, (suf, base) in enumerate(base_by_dir):
                # float(2), fade(3) her yönde
                f_start = d_idx * 5 + 2
                for k in range(3):
                    frames[f_start + k] = {"Body": _blinker_fade_arcade(base, size, size, k)}

        # Sona eklenen etiketler (add_char_anims sırasıyla birebir!)
        idx = len(frames)
        for suf, base in base_by_dir:
            dx = -1 if suf == "" else 0
            if name == "Runner":
                specs = [
                    ("hit", 120, [arcade_hit(base, size, size, dx)]),
                    ("death", 110, _runner_death(suf)),
                    ("lunge", 110, [_runner_lunge(0, suf), _runner_lunge(1, suf)]),
                ]
            elif name == "Splitter":
                specs = [
                    ("hit", 120, [arcade_hit(base, size, size, dx)]),
                    ("death", 120, _death_split_arcade(base, size, size)),
                ]
            elif name == "Shielder":
                specs = [
                    ("hit", 120, [arcade_hit(base, size, size, dx)]),
                    ("death", 120, arcade_death_chunks(base, size, size)),
                    ("block", 120, [_block_arcade(base, size, size, suf)]),
                ]
            elif name == "Summoner":
                specs = [
                    ("hit", 120, [arcade_hit(base, size, size, dx)]),
                    ("death", 120, arcade_death_chunks(base, size, size)),
                ]
            elif name == "Chameleon":
                specs = [
                    ("hit", 120, [arcade_hit(base, size, size, dx)]),
                    ("death", 120, arcade_death_chunks(base, size, size)),
                    ("shift", 120, [_chameleon_shift_arcade(base, size, size, 0), _chameleon_shift_arcade(base, size, size, 1)]),
                ]
            elif name == "Prism":
                specs = [
                    ("hit", 120, [arcade_hit(base, size, size, dx)]),
                    ("death", 120, arcade_death_chunks(base, size, size)),
                    ("warn", 130, [_prism_warn_arcade(base, size, size, 0), _prism_warn_arcade(base, size, size, 1)]),
                ]
            elif name == "ColorWarden":
                specs = [
                    ("hit", 120, [arcade_hit(base, size, size, dx)]),
                    ("death", 120, arcade_death_chunks(base, size, size)),
                    ("cast", 150, [_warden_cast_arcade(base, size, size, 0), _warden_cast_arcade(base, size, size, 1)]),
                ]
            elif name == "Miner":
                specs = [
                    ("hit", 120, [arcade_hit(base, size, size, dx)]),
                    ("death", 120, arcade_death_chunks(base, size, size)),
                    ("drop", 140, [_miner_drop_arcade(base, size, size, 0), _miner_drop_arcade(base, size, size, 1)]),
                ]
            elif name == "Blinker":
                specs = [
                    ("hit", 120, [arcade_hit(base, size, size, dx)]),
                    ("death", 120, arcade_death_chunks(base, size, size)),
                ]
            elif name in ("Minion", "Swarm"):
                specs = [
                    ("death", 100, arcade_death_short2(base, size, size)),
                ]
            else:
                specs = []

            for tname, ms, new_frs in specs:
                for fr in new_frs:
                    frames.append({"Body": fr})
                tags.append((tname + suf, idx, idx + len(new_frs) - 1, ms))
                idx += len(new_frs)

        out.append((name, size, size, ["Body"], frames, tags))
    return out


def build_all():
    return [build_player(), build_boss_brawler()] + build_remaining_enemies()


def main():
    items = build_all()
    if "--preview" in sys.argv:
        for name, w, h, layers, frames, tags in items:
            t_str = [(t[0], t[2] - t[1] + 1) for t in tags]
            print(f"{name:14s} {w}x{h} L={layers} F={len(frames):2d} T={t_str}")
        return
    for name, w, h, layers, frames, tags in items:
        out = write_aseprite(name, w, h, layers, frames, tags)
        print(f"Exported {name:14s} ({w}x{h}, {len(frames):2d} frames) -> {out}")


if __name__ == "__main__":
    main()
