# Karakterlere yeni hareketler (docs/ART_HANDOFF.md "Karakterlere yeni hareketler", 16 Aralık).
# Var olan tüm kareler, katmanlar ve etiketler BİREBİR korunur; yeni kareler ve etiketler dosyanın SONUNA eklenir.
# Yön satırı (_down, _up) olan dosyalarda yeni etiketlerin de _down ve _up sürümleri üretilir.
# Kullanım:
#   python Tools/aseprite/add_char_anims.py --preview <klasor>
#   python Tools/aseprite/export.py add_char_anims.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PAL, outlined, write_aseprite, png, shift
import player_gen as pg
import enemies2_gen as e2
import guardians_gen as g1
import guardians2_gen as g2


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
# ORTAK VE TİPE ÖZEL YENİ HAREKET ÜRETİCİLERİ
# ============================================================================
def make_hit(base, w, h, dir_x=-1):
    """Vurulunca geri sarsılma: gövde hafif sıkışmış/yamulmuş, üstte parlak darbe parlaması."""
    x0, y0, x1, y1 = _bbox(base)
    cy = (y0 + y1) // 2
    out = {}
    for (x, y), c in base.items():
        if c == 'O':
            continue
        # Dikey sıkışma + geriye kayma + 1px yamulma
        ny = cy + int((y - cy) * 0.84) + 1
        nx = x + dir_x + (1 if y < cy else 0)
        # Darbe anı üst yarı hafif parlak beyazımsı
        nc = 'W' if (c == 'L' and y < cy) else c
        out[(nx, ny)] = nc
    return _reoutline(out, w, h)


def make_lunge(base, w, h, step, dir_tag=""):
    """Runner saldırıya dalış (2 kare): 0=geriye kurulma, 1=öne fırlama + hız çizgisi."""
    x0, y0, x1, y1 = _bbox(base)
    cy = (y0 + y1) // 2
    out = {}
    if step == 0:
        for (x, y), c in base.items():
            if c == 'O': continue
            nx = x - (1 if dir_tag == "" else 0)
            ny = y + (1 if y < cy else 0)
            out[(nx, ny)] = c
        return _reoutline(out, w, h)
    else:
        for (x, y), c in base.items():
            if c == 'O': continue
            dx = 2 if dir_tag == "" else 0
            dy = (2 if dir_tag == "_down" else (-2 if dir_tag == "_up" else 0))
            skew = (1 if (dir_tag == "" and y < cy) else 0)
            out[(x + dx + skew, y + dy)] = 'W' if (c == 'L' and y < cy) else c
        res = _reoutline(out, w, h)
        # Arkada 2 hız çizgisi
        if dir_tag == "":
            for sy in (cy - 2, cy + 2):
                for sx in (max(0, x0 - 2), max(0, x0 - 1)):
                    res[(sx, sy)] = 'W'
        else:
            hy = max(0, y0 - 2) if dir_tag == "_down" else min(h - 1, y1 + 2)
            res[(max(0, x0 + 2), hy)] = 'W'; res[(min(w - 1, x1 - 2), hy)] = 'W'
        return _clamp(res, w, h)


def make_warn_vibrate(base, w, h, step):
    """Dasher/Orbiter hazırlık (2 kare): yere çömelip titreme + parlama."""
    x0, y0, x1, y1 = _bbox(base)
    cy = (y0 + y1) // 2
    out = {}
    dx = -1 if step == 0 else 1
    for (x, y), c in base.items():
        if c == 'O': continue
        ny = cy + int((y - cy) * 0.88) + 1
        out[(x + dx, ny)] = 'W' if (step == 1 and c in ('L', 'S') and (x + y) % 2 == 0) else c
    return _reoutline(out, w, h)


def make_warn_flash(base, w, h, step):
    """Prism / Shooter hazırlık (2 kare): ön yüz/namlu parlar."""
    out = dict(base)
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    for (x, y), c in list(out.items()):
        if c not in ('O', 'E'):
            if step == 1 or abs(x - cx) <= 4 and abs(y - cy) <= 4:
                out[(x, y)] = 'W'
    # Parlama kıvılcımları
    r = 2 if step == 0 else 4
    for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r)):
        nx, ny = cx + dx, cy + dy
        if 0 <= nx < w and 0 <= ny < h:
            out[(nx, ny)] = 'W'
    return _clamp(out, w, h)


def make_block_flash(base, w, h):
    """Shielder blok (1 kare): kalkana mermi çarpınca kalkan parlar + geri 1px sarsılır."""
    out = {}
    x0, y0, x1, y1 = _bbox(base)
    cx = (x0 + x1) // 2
    for (x, y), c in base.items():
        if c == 'O': continue
        nc = 'W' if (x >= cx - 2 and c != 'E') else c
        out[(x - 1, y)] = nc
    res = _reoutline(out, w, h)
    # Kalkan önünde 3 çarpışma kıvılcımı
    cy = (y0 + y1) // 2
    for sy in (cy - 3, cy, cy + 3):
        if 0 <= x1 < w and 0 <= sy < h:
            res[(min(w - 1, x1), sy)] = 'W'
    return res


def make_shift_glitch(base, w, h, step):
    """Chameleon renk değişimi (2 kare): yatay glitch kayması + titreşim."""
    out = {}
    for (x, y), c in base.items():
        if step == 0:
            sh = 2 if (y % 4 == 0) else (-1 if (y % 4 == 2) else 0)
            nc = 'W' if (y % 4 == 0 and c != 'O') else c
        else:
            sh = -2 if (y % 3 == 0) else (2 if (y % 3 == 1) else 0)
            nc = 'L' if (y % 3 == 0 and c != 'O') else ('W' if (y % 3 == 1 and c != 'O') else c)
        if 0 <= x + sh < w:
            out[(x + sh, y)] = nc
    return _clamp(out, w, h)


def make_cast_aura(base, w, h, step):
    """ColorWarden renk kalkanı verirken (2 kare): yükselme + etrafta halka parıltısı."""
    out = shift(base, 0, -1 if step == 0 else -2)
    x0, y0, x1, y1 = _bbox(out)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    r = (x1 - x0) // 2 + (1 if step == 0 else 3)
    for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r), (r - 2, r - 2), (-r + 2, r - 2), (r - 2, -r + 2), (-r + 2, -r + 2)):
        nx, ny = cx + dx, cy + dy
        if 0 <= nx < w and 0 <= ny < h:
            out[(nx, ny)] = 'W' if step == 1 else 'L'
    return _clamp(out, w, h)


def make_drop_bend(base, w, h, step):
    """Miner mayın bırakırken eğilir (2 kare)."""
    x0, y0, x1, y1 = _bbox(base)
    out = {}
    dy = 2 if step == 0 else 3
    for (x, y), c in base.items():
        if c == 'O': continue
        ny = min(h - 2, y + (dy if y < y1 - 3 else 0))
        out[(x, ny)] = c
    res = _reoutline(out, w, h)
    if step == 1:
        # Yerde beliren küçük mayın parıltısı
        mx = (x0 + x1) // 2
        for dx in (-1, 0, 1):
            if 0 <= mx + dx < w and y1 < h:
                res[(mx + dx, min(h - 1, y1))] = 'W'
    return res


# ---------- ÖLÜM ANİMASYONLARI (her tip kendi tarzında dağılır, son kare neredeyse boş!) ----------
def make_death_roll(base, w, h):
    """Runner ölümü (4 kare): öne yuvarlanıp parçalanır."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    # Kare 0: öne eğilip yuvarlanmaya başlar
    f0 = {}
    for (x, y), c in base.items():
        if c == 'O': continue
        f0[(x + 2, min(h - 2, y + 2))] = c
    f0 = _reoutline(f0, w, h)
    # Kare 1: yere çarpıp yatay yassılaşır + 90° yuvarlanmış gibi
    f1 = {}
    for (x, y), c in base.items():
        if c == 'O': continue
        nx = cx + (y - cy) + 2
        ny = y1 - 2 - (x - cx) // 2
        f1[(nx, ny)] = 'W' if (x + y) % 5 == 0 else c
    f1 = _reoutline(f1, w, h)
    # Kare 2: piksellere dağılma
    f2 = {}
    for (x, y), c in f1.items():
        if (x * 3 + y * 5) % 4 == 0 and c != 'O':
            dx = -2 if x < cx else 2
            dy = -2 if y < cy else 1
            f2[(x + dx, y + dy)] = 'W' if (x + y) % 2 == 0 else 'L'
    f2 = _clamp(outlined(f2), w, h)
    # Kare 3: neredeyse boş (3-4 sönen piksel)
    f3 = _clamp({(cx - 4, y1 - 1): 'S', (cx + 1, y1 - 3): 'L', (cx + 5, y1 - 1): 'S'}, w, h)
    return [f0, f1, f2, f3]


def make_death_split(base, w, h):
    """Splitter ölümü (4 kare): ortadan ikiye yarılır!"""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    frames = []
    for sep, thin in ((1, 1), (3, 1), (5, 2)):
        f = {}
        for (x, y), c in base.items():
            if c == 'O': continue
            if thin == 2 and (x + y) % 2 == 0: continue
            dx = -sep if x <= cx else sep
            dy = sep // 2
            f[(x + dx, y + dy)] = 'W' if abs(x - cx) <= 1 else c
        frames.append(_reoutline(f, w, h))
    # Son kare neredeyse boş
    frames.append(_clamp({(max(1, x0 - 2), cy + 2): 'L', (min(w - 2, x1 + 2), cy + 2): 'L', (cx, cy): 'S'}, w, h))
    return frames


def make_death_shatter(base, w, h):
    """Genel düşman ölümü (4 kare): glitch yarılması -> çökme -> parçalanma -> neredeyse boş."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    # Kare 0: darbe beyaz parlama + yatay kayma
    f0 = {}
    for (x, y), c in base.items():
        sh = 2 if (y % 4 < 2) else -1
        f0[(x + sh, y)] = 'W' if (c == 'L' and y % 3 == 0) else c
    f0 = _clamp(f0, w, h)
    # Kare 1: dikey çökme & yarılma
    f1 = {}
    for (x, y), c in base.items():
        if c == 'O' or y % 4 == 0: continue
        ny = cy + int((y - cy) * 0.7) + 2
        sh = 2 if (y % 2 == 0) else -2
        f1[(x + sh, ny)] = c
    f1 = _reoutline(f1, w, h)
    # Kare 2: dışa saçılan küçük parçacıklar
    f2 = {}
    for (x, y), c in base.items():
        if c != 'O' and (x * 7 + y * 11) % 7 == 0:
            dx = -3 if x < cx else 3
            dy = -2 if y < cy else 2
            f2[(x + dx, y + dy)] = 'W' if (x + y) % 2 == 0 else 'L'
    f2 = _clamp(outlined(f2), w, h)
    # Kare 3: neredeyse boş
    f3 = _clamp({(cx - 3, y1 - 1): 'S', (cx + 3, y1 - 2): 'L', (cx, cy + 2): 'S'}, w, h)
    return [f0, f1, f2, f3]


def make_death_short2(base, w, h):
    """Swarm / Minion kısa ölümü (2 kare): küçük sönme."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    f0 = {}
    for (x, y), c in base.items():
        if c != 'O' and (x + y) % 2 == 0:
            dx = -1 if x < cx else 1
            dy = -1 if y < cy else 1
            f0[(x + dx, y + dy)] = 'W'
    f0 = _clamp(outlined(f0), w, h)
    f1 = _clamp({(cx - 2, cy): 'L', (cx + 2, cy + 1): 'S'}, w, h)
    return [f0, f1]


def make_death_guardian6(base, w, h):
    """Bekçi ölümü (6 kare): büyük, gösterişli glitch + çatlama + parlama + büyük şarapnel patlaması + sönme."""
    x0, y0, x1, y1 = _bbox(base)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    # 0: ağır sarsılma + çatlak parlaması
    f0 = {}
    for (x, y), c in base.items():
        sh = 2 if (y % 5 == 0) else (-2 if (y % 5 == 2) else 0)
        f0[(x + sh, y)] = 'W' if abs(x - cx) <= 1 and c != 'O' else c
    f0 = _clamp(f0, w, h)
    # 1: gövde içten bembeyaz patlamaya şişer
    f1 = {}
    for (x, y), c in base.items():
        if c == 'O': continue
        dx = -1 if x < cx else 1
        dy = -1 if y < cy else 1
        f1[(x + dx, y + dy)] = 'W' if (abs(x - cx) < 6 and abs(y - cy) < 6) else c
    f1 = _reoutline(f1, w, h)
    # 2: 4 köşeye parçalanma başlangıcı
    f2 = {}
    for (x, y), c in base.items():
        if c == 'O' or (abs(x - cx) < 3 or abs(y - cy) < 3): continue
        dx = -3 if x < cx else 3
        dy = -3 if y < cy else 3
        f2[(x + dx, y + dy)] = 'W' if (x + y) % 3 == 0 else c
    f2 = _reoutline(f2, w, h)
    # 3: geniş şarapnel saçılımı
    f3 = {}
    for (x, y), c in base.items():
        if c != 'O' and (x * 5 + y * 7) % 9 == 0:
            dx = -6 if x < cx else 6
            dy = -5 if y < cy else 5
            f3[(x + dx, y + dy)] = 'W'
            f3[(x + dx + 1, y + dy)] = 'L'
    f3 = _clamp(outlined(f3), w, h)
    # 4: sönen kıymıklar
    f4 = {}
    for (sx, sy) in ((cx - 10, cy - 7), (cx + 10, cy - 6), (cx - 9, cy + 8), (cx + 9, cy + 7), (cx, cy - 10), (cx, cy + 9)):
        f4[(sx, sy)] = 'L'
        f4[(sx + 1, sy)] = 'S'
    f4 = _clamp(outlined(f4), w, h)
    # 5: neredeyse boş
    f5 = _clamp({(cx - 8, cy + 6): 'S', (cx + 7, cy - 5): 'S', (cx, cy + 2): 'L'}, w, h)
    return [f0, f1, f2, f3, f4, f5]


# ============================================================================
# 1. PLAYER (16x24, Body + Scarf) — Mevcut 21 kare + hit (3 yön) + shoot (2 kare x 3 yön)
# ============================================================================
def build_player():
    frames = [{"Body": b, "Scarf": s} for (b, s) in pg.F]
    tags = list(pg.TAGS)
    idx = len(frames)

    # Mevcut bekleme referansları: down=0, up=2, side=4
    refs = [("down", pg.F[0]), ("up", pg.F[2]), ("side", pg.F[4])]
    # hit_down (1), hit_up (1), hit_side (1)
    for dname, (b, s) in refs:
        hb = make_hit(b, 16, 24, dir_x=(-1 if dname == "side" else 0))
        hs = _clamp(shift(s, -1 if dname == "side" else 0, 1), 16, 24)
        frames.append({"Body": hb, "Scarf": hs})
        tags.append((f"hit_{dname}", idx, idx, 120))
        idx += 1

    # shoot_down (2), shoot_up (2), shoot_side (2): kare 0 = geri tepme, kare 1 = toparlanma
    for dname, (b, s) in refs:
        dx0 = -1 if dname == "side" else 0
        dy0 = -1 if dname == "down" else (1 if dname == "up" else 0)
        b0 = _clamp(shift(b, dx0, dy0), 16, 24)
        s0 = _clamp(shift(s, dx0 - (1 if dname == "side" else 0), dy0), 16, 24)
        b1 = _clamp(shift(b, 0, 1 if dname == "side" else 0), 16, 24)
        s1 = _clamp(shift(s, -1 if dname == "side" else 0, 0), 16, 24)
        frames.append({"Body": b0, "Scarf": s0})
        frames.append({"Body": b1, "Scarf": s1})
        tags.append((f"shoot_{dname}", idx, idx + 1, 90))
        idx += 2

    return ("Player", 16, 24, ["Body", "Scarf"], frames, tags)


# ============================================================================
# 2. NORMAL DÜŞMANLAR (15 dosya) — Var olan kareler & etiketler %100 korunur!
# ============================================================================
def _append_dir_anims(frames, tags, base_by_dir, w, h, extra_specs, gun_dict=None):
    """base_by_dir: [("", base_side), ("_down", base_down), ("_up", base_up)] veya [("", base_side)]."""
    idx = len(frames)
    for suf, base in base_by_dir:
        for tname, ms, fn in extra_specs:
            new_frs = fn(base, w, h, suf)
            for k, fr in enumerate(new_frs):
                if gun_dict is not None:
                    # Shooter/Orbiter: ölümde silah yere düşer, warn'da namlu parlar!
                    if tname == "death":
                        g = _clamp(shift(gun_dict, 0, min(6, k * 2 + 2)), w, h) if k < 2 else {}
                    elif tname == "warn":
                        g = dict(gun_dict)
                        gx0, gy0, gx1, gy1 = _bbox(g)
                        for gy in range(gy0, gy1 + 1):
                            g[(gx1, gy)] = 'W'
                        if k == 1 and gx1 + 1 < w:
                            g[(gx1 + 1, (gy0 + gy1) // 2)] = 'W'
                    elif tname == "hit":
                        g = _clamp(shift(gun_dict, -1, 1), w, h)
                    else:
                        g = gun_dict
                    frames.append({"Body": fr, "Gun": g})
                else:
                    frames.append({"Body": fr})
            tags.append((tname + suf, idx, idx + len(new_frs) - 1, ms))
            idx += len(new_frs)


def build_normal_enemies():
    results = []
    guns = {"Shooter": e2.shooter_gun(), "Orbiter": e2.orbiter_gun()}

    # Her düşmana eklenecek yeni etiketler (docs/ART_HANDOFF.md tablosuna birebir!)
    specs_map = {
        "Runner": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
            ("death", 110, lambda b, w, h, s: make_death_roll(b, w, h)),
            ("lunge", 110, lambda b, w, h, s: [make_lunge(b, w, h, 0, s), make_lunge(b, w, h, 1, s)]),
        ],
        "Shooter": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
            ("death", 120, lambda b, w, h, s: make_death_shatter(b, w, h)),
            ("warn", 140, lambda b, w, h, s: [make_warn_flash(b, w, h, 0), make_warn_flash(b, w, h, 1)]),
        ],
        "Exploder": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
        ],
        "Dasher": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
            ("death", 120, lambda b, w, h, s: make_death_shatter(b, w, h)),
            ("warn", 110, lambda b, w, h, s: [make_warn_vibrate(b, w, h, 0), make_warn_vibrate(b, w, h, 1)]),
        ],
        "Splitter": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
            ("death", 120, lambda b, w, h, s: make_death_split(b, w, h)),
        ],
        "Swarm": [
            ("death", 100, lambda b, w, h, s: make_death_short2(b, w, h)),
        ],
        "Shielder": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
            ("death", 120, lambda b, w, h, s: make_death_shatter(b, w, h)),
            ("block", 120, lambda b, w, h, s: [make_block_flash(b, w, h)]),
        ],
        "Summoner": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
            ("death", 120, lambda b, w, h, s: make_death_shatter(b, w, h)),
        ],
        "Chameleon": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
            ("death", 120, lambda b, w, h, s: make_death_shatter(b, w, h)),
            ("shift", 120, lambda b, w, h, s: [make_shift_glitch(b, w, h, 0), make_shift_glitch(b, w, h, 1)]),
        ],
        "Orbiter": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
            ("death", 120, lambda b, w, h, s: make_death_shatter(b, w, h)),
            ("warn", 130, lambda b, w, h, s: [make_warn_vibrate(b, w, h, 0), make_warn_vibrate(b, w, h, 1)]),
        ],
        "Prism": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
            ("death", 120, lambda b, w, h, s: make_death_shatter(b, w, h)),
            ("warn", 130, lambda b, w, h, s: [make_warn_flash(b, w, h, 0), make_warn_flash(b, w, h, 1)]),
        ],
        "ColorWarden": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
            ("death", 120, lambda b, w, h, s: make_death_shatter(b, w, h)),
            ("cast", 150, lambda b, w, h, s: [make_cast_aura(b, w, h, 0), make_cast_aura(b, w, h, 1)]),
        ],
        "Miner": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
            ("death", 120, lambda b, w, h, s: make_death_shatter(b, w, h)),
            ("drop", 140, lambda b, w, h, s: [make_drop_bend(b, w, h, 0), make_drop_bend(b, w, h, 1)]),
        ],
        "Minion": [
            ("death", 100, lambda b, w, h, s: make_death_short2(b, w, h)),
        ],
        "Blinker": [
            ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
            ("death", 120, lambda b, w, h, s: make_death_shatter(b, w, h)),
        ],
    }

    all_entries = [(n, fr, tg, 24) for (n, fr, tg) in e2.GROUP1 + e2.GROUP2] + list(e2.GROUP3)
    for name, orig_frames, orig_tags, size in all_entries:
        g_dict = guns.get(name)
        layers = ["Body", "Gun"] if g_dict is not None else ["Body"]
        frames = [{"Body": f, "Gun": g_dict} if g_dict is not None else {"Body": f} for f in orig_frames]
        tags = list(orig_tags)

        has_dirs = any(t[0].endswith("_down") for t in orig_tags)
        if has_dirs:
            per_dir = len(orig_frames) // 3
            base_by_dir = [("", orig_frames[0]), ("_down", orig_frames[per_dir]), ("_up", orig_frames[per_dir * 2])]
        else:
            base_by_dir = [("", orig_frames[0])]

        _append_dir_anims(frames, tags, base_by_dir, size, size, specs_map[name], gun_dict=g_dict)
        results.append((name, size, size, layers, frames, tags))
    return results


# ============================================================================
# 3. 7 BEKÇİ (Guardian*) — Her birine hit (1) + gösterişli death (6 kare)!
# ============================================================================
def build_guardians():
    results = []
    g_extra = [
        ("hit", 120, lambda b, w, h, s: [make_hit(b, w, h)]),
        ("death", 110, lambda b, w, h, s: make_death_guardian6(b, w, h)),
    ]

    # Eski 4 Bekçi (guardians_gen.py, 36x36, 1 yön)
    old4 = [
        ("GuardianRunner", 36, ["Body"], [g1.g_runner(i) for i in range(4)], [("walk", 0, 3, 120)], None),
        ("GuardianShooter", 36, ["Body", "Gun"], [g1.g_shooter_body(k) for k in ('idle0', 'idle1', 'fire')],
         [("idle", 0, 1, 400), ("fire", 2, 2, 100)], g1.g_shooter_gun()),
        ("GuardianExploder", 36, ["Body"],
         [g1.g_exploder(f'walk{i}') for i in range(4)] + [g1.g_exploder(f'swell{i}') for i in range(3)],
         [("walk", 0, 3, 110), ("swell", 4, 6, 100)], None),
        ("GuardianDasher", 36, ["Body"], [g1.g_dasher(k) for k in ('idle0', 'idle1', 'dash')],
         [("idle", 0, 1, 400), ("dash", 2, 2, 100)], None),
    ]
    for name, size, layers, orig_fr, orig_tags, g_dict in old4:
        frames = [{"Body": f, "Gun": g_dict} if g_dict is not None else {"Body": f} for f in orig_fr]
        tags = list(orig_tags)
        _append_dir_anims(frames, tags, [("", orig_fr[0])], size, size, g_extra, gun_dict=g_dict)
        results.append((name, size, size, layers, frames, tags))

    # Yeni 3 Bekçi (guardians2_gen.py, 3 yönlü!)
    for name, w, h, fn, orig_tags, _ in g2.SPECS:
        if name == "GuardianShard":
            continue
        orig_fr = fn()
        frames = [{"Body": f} for f in orig_fr]
        tags = list(orig_tags)
        per_dir = len(orig_fr) // 3
        base_by_dir = [("", orig_fr[0]), ("_down", orig_fr[per_dir]), ("_up", orig_fr[per_dir * 2])]
        _append_dir_anims(frames, tags, base_by_dir, w, h, g_extra, gun_dict=None)
        results.append((name, w, h, ["Body"], frames, tags))

    return results


def render_priority_preview(all_chars, out_path):
    """Öncelik 1 (Player, Runner, Shooter, Dasher, Exploder) + örnek Bekçi yeni karelerini 3x şerit PNG olarak çizer."""
    pick_names = ("Player", "Runner", "Shooter", "Dasher", "Exploder", "Splitter", "Shielder", "GuardianRunner")
    chosen = [c for c in all_chars if c[0] in pick_names]
    cell = 40
    max_cols = 10
    gap = 4
    cw = max_cols * (cell + gap) + gap
    ch = len(chosen) * (cell + gap) + gap
    bg = (0x16, 0x1A, 0x2A)
    grid = [[bg for _ in range(cw)] for _ in range(ch)]

    for r, (name, w, h, layers, frames, tags) in enumerate(chosen):
        # Son eklenen yeni karelerden ilk 10'unu göster
        new_start = 21 if name == "Player" else (12 if name in ("Runner", "Splitter", "Shielder") else (3 if name in ("Shooter", "Dasher") else (21 if name == "Exploder" else 4)))
        show = frames[new_start:new_start + max_cols]
        oy_base = gap + r * (cell + gap) + (cell - h) // 2
        for c_i, fr in enumerate(show):
            ox_base = gap + c_i * (cell + gap) + (cell - w) // 2
            merged = dict(fr.get("Body") or {})
            for extra_l in ("Scarf", "Gun"):
                if fr.get(extra_l):
                    merged.update(fr[extra_l])
            for (x, y), ch_k in merged.items():
                if ch_k in PAL and 0 <= oy_base + y < ch and 0 <= ox_base + x < cw:
                    grid[oy_base + y][ox_base + x] = PAL[ch_k]

    scale = 2
    out = []
    for y in range(ch):
        line = bytearray()
        for x in range(cw):
            line.extend(bytes(grid[y][x]) * scale)
        for _ in range(scale):
            out.append(line)
    png(out_path, cw * scale, ch * scale, out)


def main():
    all_chars = [build_player()] + build_normal_enemies() + build_guardians()

    if "--preview" in sys.argv:
        idx = sys.argv.index("--preview")
        out_path = sys.argv[idx + 1]
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        render_priority_preview(all_chars, out_path)
        for name, w, h, layers, frames, tags in all_chars:
            print(f"{name:18s} {w}x{h} layers={layers} total={len(frames):2d} tags={[t[0] for t in tags]}")
        return

    for name, w, h, layers, frames, tags in all_chars:
        out = write_aseprite(name, w, h, layers, frames, tags)
        print(f"Exported {name:18s} ({w}x{h}, {len(frames):2d} frames) -> {out}")


if __name__ == "__main__":
    main()
