# Yeni 4 Renk Boss'u + Piyon üreticisi (GDD 0.55, docs/ART_HANDOFF.md "Yeni renk boss'ları").
# Seçilen konseptler:
#   - BossBrawler (48x48, 14 kare): 1A Perçinli Dev Boksör
#   - BossQueen   (48x48,  7 kare): 2B Prizma Mızraklı Vezir
#   - BossPawn    (24x24,  5 kare): 2B Mızraklı Nöbetçi Piyon
#   - BossRacer   (48x48, 17 kare): 3A 80'ler Geniş Turbo (tam üstten, 8 yön)
#   - BossShroom  (48x48,  9 kare): 4B Yarılmış Şapkalı Kök Canavarı
# Hepsi beyaz/açık gri paletle çizilir (renk koddan), ana katman "Body".
# Kullanım:
#   python Tools/aseprite/bosses_new_gen.py --preview <klasor>  (sadece önizleme PNG'leri)
#   python Tools/aseprite/bosses_new_gen.py                     (Assets/Art/Aseprite/Boss*.aseprite üretir)
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PAL, outlined, write_aseprite, png

# Beyaz/gri arcade paleti (common.PAL ile birebir uyumlu)
BPAL = {
    'O': (0x14, 0x16, 0x1F),
    'H': (0x4A, 0x4F, 0x6E),
    'S': (0x8A, 0x8F, 0xA8),
    'L': (0xC9, 0xCC, 0xD9),
    'W': (0xF2, 0xF2, 0xF2),
}


def cel_ellipse(cx, cy, rx, ry, base='W', mid='L', dark='S'):
    px = {}
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx = (x + 0.5 - cx) / max(0.5, rx)
            ny = (y + 0.5 - cy) / max(0.5, ry)
            if nx * nx + ny * ny <= 1.0:
                if ny > 0.52 or (nx > 0.58 and ny > 0.1): c = dark
                elif ny > 0.18 or nx > 0.38: c = mid
                else: c = base
                px[(x, y)] = c
    return px


def cel_rect(x0, y0, x1, y1, base='W', mid='L', dark='S', r=2):
    px = {}
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            dx = max(0, (x0 + r) - x, x - (x1 - r))
            dy = max(0, (y0 + r) - y, y - (y1 - r))
            if dx * dx + dy * dy > r * r + 0.5:
                continue
            if y >= y1 - 1 or x >= x1 - 1: c = dark
            elif y >= y1 - 3 or x >= x1 - 3: c = mid
            else: c = base
            px[(x, y)] = c
    return px


def cel_poly(pts, fn):
    px = {}
    ys = [p[1] for p in pts]
    ymin, ymax = int(math.floor(min(ys))), int(math.ceil(max(ys)))
    n = len(pts)
    for y in range(ymin, ymax + 1):
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(math.floor(xs[i])), int(math.ceil(xs[i + 1])) + 1):
                c = fn(x, y) if callable(fn) else fn
                if c is not None:
                    px[(x, y)] = c
    return px


def cel_thick_line(x0, y0, x1, y1, r, base='W', mid='L', dark='S'):
    px = {}
    vx, vy = x1 - x0, y1 - y0
    vlen2 = max(1e-6, vx * vx + vy * vy)
    for y in range(int(min(y0, y1) - r) - 1, int(max(y0, y1) + r) + 2):
        for x in range(int(min(x0, x1) - r) - 1, int(max(x0, x1) + r) + 2):
            t = max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / vlen2))
            cx, cy = x0 + vx * t, y0 + vy * t
            dx, dy = (x - cx) / max(0.5, r), (y - cy) / max(0.5, r)
            if dx * dx + dy * dy <= 1.0:
                px[(x, y)] = dark if dy > 0.45 else (mid if dy > 0.05 else base)
    return px


def compose_parts(w, h, parts, glitch=None):
    img = {}
    for p in parts:
        if p:
            img.update(outlined(p))
    img = {k: v for k, v in img.items() if 0 <= k[0] < w and 0 <= k[1] < h}
    if glitch:
        y0, y1, dx, notch = glitch
        moved = {}
        for (x, y), c in list(img.items()):
            if y0 <= y <= y1:
                del img[(x, y)]
                if 0 <= x + dx < w:
                    moved[(x + dx, y)] = c
        img.update(moved)
        if notch:
            nx0, ny0, nx1, ny1 = notch
            for y in range(ny0, ny1 + 1):
                for x in range(nx0, nx1 + 1):
                    img.pop((x, y), None)
    return img


# ============================================================================
# 1. BossBrawler (48x48) — 1A Perçinli Dev Boksör
#    Etiketler: idle (2), walk (4), charge (2), jump (1), land (1), punch (2), stun (2) = 14 kare
# ============================================================================
def _brawler_frame(dy=0, leg_l_dy=0, leg_r_dy=0, fist_l_off=(0, 0), fist_r_off=(0, 0),
                   head_off=(0, 0), wide=0, slam_fx=False, punch_fx=False, stun_step=None, lean=0):
    llx0, lly0 = 12 - wide, 35 + leg_l_dy
    rlx0, rly0 = 27 + wide, 35 + leg_r_dy
    leg_l = cel_rect(llx0, lly0, llx0 + 8, min(45, lly0 + 9), 'L', 'S', 'H', r=2)
    leg_r = cel_rect(rlx0, rly0, rlx0 + 8, min(45, rly0 + 9), 'L', 'S', 'H', r=2)
    for x in range(llx0 + 1, llx0 + 8):
        if lly0 + 5 < 46: leg_l[(x, lly0 + 5)] = 'O'; leg_l[(x, lly0 + 6)] = 'H'
    for x in range(rlx0 + 1, rlx0 + 8):
        if rly0 + 5 < 46: leg_r[(x, rly0 + 5)] = 'O'; leg_r[(x, rly0 + 6)] = 'H'

    ty = 15 + dy
    torso = cel_rect(11 - wide, ty, 36 + wide, ty + 21 - wide, 'W', 'L', 'S', r=4)
    for x in range(15, 33): torso[(x, ty + 9)] = 'S'; torso[(x, ty + 10)] = 'L'
    for y in range(ty + 3, ty + 10): torso[(23 + lean, y)] = 'S'; torso[(24 + lean, y)] = 'L'
    by = ty + 16 - wide
    for x in range(12 - wide, 36 + wide):
        torso[(x, by)] = 'O'; torso[(x, by + 1)] = 'H'; torso[(x, by + 2)] = 'H'; torso[(x, by + 3)] = 'O'
    for y in range(by, by + 4):
        for x in range(21 + lean, 27 + lean): torso[(x, y)] = 'W' if y < by + 3 else 'L'
    torso[(23 + lean, by + 1)] = 'O'; torso[(24 + lean, by + 1)] = 'O'

    sh_l = cel_ellipse(11 - wide + lean, 19 + dy, 6.8, 5.6)
    sh_r = cel_ellipse(36 + wide + lean, 19 + dy, 6.8, 5.6)
    sh_l[(8 - wide + lean, 17 + dy)] = 'O'; sh_l[(11 - wide + lean, 16 + dy)] = 'O'
    sh_r[(36 + wide + lean, 16 + dy)] = 'O'; sh_r[(39 + wide + lean, 17 + dy)] = 'O'

    flx, fly = 2 + fist_l_off[0], 26 + dy + fist_l_off[1]
    frx, fry = 33 + fist_r_off[0], 26 + dy + fist_r_off[1]
    fist_l = cel_rect(flx, fly, flx + 12, fly + 13, 'W', 'L', 'S', r=3)
    fist_r = cel_rect(frx, fry, frx + 12, fry + 13, 'W', 'L', 'S', r=3)
    for x in range(flx + 1, flx + 12): fist_l[(x, fly + 2)] = 'H'; fist_l[(x, fly + 3)] = 'O'; fist_l[(x, fly + 8)] = 'S'
    for x in range(frx + 1, frx + 12): fist_r[(x, fry + 2)] = 'H'; fist_r[(x, fry + 3)] = 'O'; fist_r[(x, fry + 8)] = 'S'
    for kx in (flx + 2, flx + 5, flx + 8): fist_l[(kx, fly + 10)] = 'O'; fist_l[(kx, fly + 9)] = 'W'
    for kx in (frx + 3, frx + 6, frx + 9): fist_r[(kx, fry + 10)] = 'O'; fist_r[(kx, fry + 9)] = 'W'

    hx, hy = 17 + head_off[0] + lean, 6 + dy + head_off[1]
    head = cel_rect(hx, hy, hx + 13, hy + 12, 'W', 'L', 'S', r=3)
    for y in range(hy + 1, hy + 4): head[(hx + 6, y)] = 'L'; head[(hx + 7, y)] = 'S'
    for y in range(hy + 5, hy + 9):
        for x in range(hx + 2, hx + 12): head[(x, y)] = 'O'
    if stun_step is not None:
        # Sersemlemiş titreyen X/çizgi gözler
        head[(hx + 3, hy + 6 + (stun_step % 2))] = 'W'
        head[(hx + 9, hy + 7 - (stun_step % 2))] = 'W'
    else:
        head[(hx + 3, hy + 6)] = 'W'; head[(hx + 4, hy + 6)] = 'W'; head[(hx + 4, hy + 7)] = 'W'
        head[(hx + 9, hy + 6)] = 'W'; head[(hx + 10, hy + 6)] = 'W'; head[(hx + 9, hy + 7)] = 'W'
    for x in range(hx + 4, hx + 10): head[(x, hy + 10)] = 'H'

    fx = {}
    if slam_fx:
        # Yere vurma şok dalgası pikselleri
        for sx in (1, 2, 16, 23, 30, 45, 46):
            fx[(sx, 44)] = 'W'; fx[(sx, 45)] = 'L'
        fx[(20, 43)] = 'W'; fx[(27, 43)] = 'W'
    if punch_fx:
        # Yumruk hız çizgileri (sağ yumruk ileri!)
        for sx in range(28, 35):
            fx[(sx, 24)] = 'W'; fx[(sx, 33)] = 'L'
    if stun_step is not None:
        # Baş üstünde dönen 2 sersemleme yıldızı
        ox = 16 + stun_step * 4
        fx[(ox, 2)] = 'W'; fx[(ox + 1, 2)] = 'W'
        fx[(31 - stun_step * 4, 3)] = 'L'; fx[(32 - stun_step * 4, 3)] = 'W'

    parts = [leg_l, leg_r, torso, sh_l, sh_r, head, fist_l, fist_r]
    if fx:
        parts.append(fx)
    return compose_parts(48, 48, parts, glitch=(16 + dy, 17 + dy, 2, (39, 14 + dy, 41, 15 + dy)))


def boss_brawler_frames():
    return [
        # idle (2): 0..1
        _brawler_frame(dy=0),
        _brawler_frame(dy=1, fist_l_off=(0, 1), fist_r_off=(0, 1)),
        # walk (4): 2..5
        _brawler_frame(dy=0, leg_l_dy=-2, leg_r_dy=1, fist_l_off=(0, -2), fist_r_off=(0, 2)),
        _brawler_frame(dy=1, leg_l_dy=0, leg_r_dy=0),
        _brawler_frame(dy=0, leg_l_dy=1, leg_r_dy=-2, fist_l_off=(0, 2), fist_r_off=(0, -2)),
        _brawler_frame(dy=1, leg_l_dy=0, leg_r_dy=0),
        # charge (2): 6..7 — öne eğilmiş ağır koşu
        _brawler_frame(dy=2, leg_l_dy=-3, leg_r_dy=1, fist_l_off=(-1, -4), fist_r_off=(1, 1), head_off=(0, 2), lean=1),
        _brawler_frame(dy=2, leg_l_dy=1, leg_r_dy=-3, fist_l_off=(-1, 1), fist_r_off=(1, -4), head_off=(0, 2), lean=-1),
        # jump (1): 8 — havada büyük gövde, yumruklar yukarıda!
        _brawler_frame(dy=-4, leg_l_dy=-4, leg_r_dy=-4, fist_l_off=(1, -12), fist_r_off=(-1, -12), head_off=(0, -1)),
        # land (1): 9 — yere vurmuş çömelme + şok dalgası!
        _brawler_frame(dy=5, leg_l_dy=2, leg_r_dy=2, fist_l_off=(-1, 1), fist_r_off=(1, 1), head_off=(0, 2), wide=2, slam_fx=True),
        # punch (2): 10..11 — 1. kare geri çekiş, 2. kare dev yumruk ileri!
        _brawler_frame(dy=1, fist_l_off=(2, -3), fist_r_off=(1, -7), head_off=(-1, 0), lean=-1),
        _brawler_frame(dy=0, fist_l_off=(-2, 1), fist_r_off=(-9, -4), head_off=(2, 0), lean=2, punch_fx=True),
        # stun (2): 12..13 — sersemleme
        _brawler_frame(dy=3, fist_l_off=(1, 2), fist_r_off=(-1, 2), head_off=(-1, 2), stun_step=0),
        _brawler_frame(dy=3, fist_l_off=(1, 3), fist_r_off=(-1, 1), head_off=(1, 2), stun_step=1),
    ]


# ============================================================================
# 2. BossQueen (48x48) — 2B Prizma Mızraklı Vezir
#    Etiketler: idle (2), aim (1), cast (2), vanish (2) = 7 kare
# ============================================================================
def _queen_frame(dy=0, crown_dy=0, mode="idle", step=0):
    base2 = cel_rect(10, 41 + dy, 35, 45 + dy, 'L', 'S', 'H', r=1)
    base1 = cel_rect(13, 38 + dy, 32, 41 + dy, 'W', 'L', 'S', r=1)
    robe = cel_poly([(16, 18 + dy), (29, 18 + dy), (33, 39 + dy), (12, 39 + dy)],
                    lambda x, y: 'W' if x < 20 else ('L' if x < 26 else 'S'))
    for y in range(20 + dy, 38 + dy):
        robe[(22, y)] = 'O'; robe[(23, y)] = 'W'; robe[(24, y)] = 'O'
    for y in (25 + dy, 31 + dy):
        for x in range(15, 21): robe[(x, y)] = 'H'
        for x in range(26, 31): robe[(x, y)] = 'H'

    shoulders = cel_poly([(8, 17 + dy), (17, 14 + dy), (28, 14 + dy), (37, 17 + dy), (31, 22 + dy), (14, 22 + dy)],
                         lambda x, y: 'W' if x < 21 else ('L' if x < 29 else 'S'))
    for x in range(11, 35): shoulders[(x, 17 + dy)] = 'L' if x < 23 else 'H'

    head = cel_rect(18, 9 + dy, 27, 17 + dy, 'W', 'L', 'S', r=2)
    for y in range(11 + dy, 15 + dy):
        for x in range(19, 27): head[(x, y)] = 'O'
    for x in range(20, 26): head[(x, 12 + dy)] = 'W'

    cy = dy + crown_dy
    crown = cel_poly([(16, 6 + cy), (15, 2 + cy), (19, 5 + cy), (23, 1 + cy), (27, 5 + cy), (31, 2 + cy), (30, 6 + cy)],
                     lambda x, y: 'W' if x < 23 else 'L')
    crown[(23, 4 + cy)] = 'O'

    shards = {}
    if mode == "idle":
        ly = dy + (0 if step == 0 else -1)
        lance = cel_poly([(40, 8 + ly), (43, 15 + ly), (40, 36 + ly), (37, 15 + ly)],
                         lambda x, y: 'W' if x <= 40 else 'L')
        for y in (15 + ly, 19 + ly, 23 + ly): lance[(40, y)] = 'O'
        shards = {(36, 9 + ly): 'W', (44, 11 + ly): 'L'}
    elif mode == "aim":
        # Mızrak öne/sağa nişanda, ucunda parlayan nişan ışını!
        lance = cel_poly([(24, 24), (45, 22), (45, 25), (24, 26)],
                         lambda x, y: 'W' if y <= 24 else 'L')
        shards = {(46, 23): 'W', (46, 24): 'W', (44, 20): 'L', (44, 27): 'L'}
    elif mode == "cast":
        # Mızrak başın yukarısında, 8 yönlü büyü parıltısı!
        ly = -2 if step == 0 else -3
        lance = cel_poly([(40, 2 + ly), (43, 9 + ly), (40, 30 + ly), (37, 9 + ly)],
                         lambda x, y: 'W' if x <= 40 else 'L')
        # 8 yönlü ışık kıvılcımları
        r_fx = 4 if step == 0 else 6
        for dx, dy2 in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
            shards[(23 + dx * r_fx, 4 + dy2 * (r_fx // 2))] = 'W'
        shards[(40, 1)] = 'W'; shards[(36, 4)] = 'W'; shards[(44, 4)] = 'W'
    else:
        lance = cel_poly([(40, 8), (43, 15), (40, 36), (37, 15)], lambda x, y: 'W' if x <= 40 else 'L')

    img = compose_parts(48, 48, [base2, base1, robe, shoulders, head, crown, lance, shards],
                        glitch=(35 + dy, 36 + dy, -2, None))

    if mode == "vanish":
        # Işınlanırken yatay dilimlere parçalanıp kaybolma!
        out = {}
        for (x, y), c in img.items():
            if step == 0:
                # Yarı parçalanmış: her 3 satırdan biri kayık, bazıları boş
                if y % 4 == 0:
                    continue
                sh = 3 if (y % 2 == 0) else -3
                if 0 <= x + sh < 48:
                    out[(x + sh, y)] = 'W' if (y % 5 == 0 and c != 'O') else c
            else:
                # Neredeyse tamamen kaybolmuş: seyrek ince glitch dilimleri & taç kırıntısı
                if y % 5 == 0 and (x % 3 != 0):
                    sh = 5 if (y % 2 == 0) else -5
                    if 0 <= x + sh < 48:
                        out[(x + sh, y)] = 'W' if c != 'O' else 'L'
        return out
    return img


def boss_queen_frames():
    return [
        _queen_frame(dy=0, crown_dy=0, mode="idle", step=0),     # idle 0
        _queen_frame(dy=-1, crown_dy=-1, mode="idle", step=1),   # idle 1
        _queen_frame(dy=0, crown_dy=0, mode="aim", step=0),      # aim 0
        _queen_frame(dy=-1, crown_dy=-1, mode="cast", step=0),   # cast 0
        _queen_frame(dy=-1, crown_dy=-1, mode="cast", step=1),   # cast 1 (taç üstten kesilmez!)
        _queen_frame(dy=0, crown_dy=0, mode="vanish", step=0),   # vanish 0
        _queen_frame(dy=0, crown_dy=0, mode="vanish", step=1),   # vanish 1
    ]


# ============================================================================
# 3. BossPawn (24x24) — 2B Mızraklı Nöbetçi Piyon
#    Etiketler: idle (2), walk (2), fire (1) = 5 kare
# ============================================================================
def _pawn_frame(dy=0, spear_mode="idle", step=0):
    base2 = cel_rect(3, 20 + dy, 17, 22 + dy, 'L', 'S', 'H', r=1)
    base1 = cel_rect(5, 17 + dy, 15, 20 + dy, 'W', 'L', 'S', r=1)
    body = cel_rect(6, 10 + dy, 14, 18 + dy, 'W', 'L', 'S', r=1)
    for x in range(7, 14): body[(x, 14 + dy)] = 'H'
    body[(10, 12 + dy)] = 'O'; body[(10, 16 + dy)] = 'O'
    crest = cel_poly([(10, 2 + dy), (15, 10 + dy), (5, 10 + dy)], lambda x, y: 'W' if x <= 10 else 'L')
    for x in range(7, 14): crest[(x, 7 + dy)] = 'O'; crest[(x, 8 + dy)] = 'O'
    crest[(8, 7 + dy)] = 'W'; crest[(9, 7 + dy)] = 'W'; crest[(11, 7 + dy)] = 'W'; crest[(12, 7 + dy)] = 'W'

    fx = {}
    if spear_mode == "fire":
        # Mızrağı öne/sağa yatay uzatmış, ucunda parlama!
        spear = cel_poly([(11, 12), (22, 11), (22, 13), (11, 14)], lambda x, y: 'W' if y <= 12 else 'L')
        fx[(23, 12)] = 'W'; fx[(22, 10)] = 'L'; fx[(22, 14)] = 'L'
    else:
        sy = dy + (0 if step == 0 else -1)
        spear = cel_poly([(20, 3 + sy), (22, 7 + sy), (20, 21 + sy), (18, 7 + sy)], lambda x, y: 'W' if x <= 20 else 'L')
        spear[(20, 7 + sy)] = 'O'
    return compose_parts(24, 24, [base2, base1, body, crest, spear, fx], glitch=(14 + dy, 14 + dy, -1, None))


def boss_pawn_frames():
    return [
        _pawn_frame(dy=0, spear_mode="idle", step=0),   # idle 0
        _pawn_frame(dy=0, spear_mode="idle", step=1),   # idle 1
        _pawn_frame(dy=-1, spear_mode="idle", step=0),  # walk 0 (hafif satranç taşı sıçraması)
        _pawn_frame(dy=0, spear_mode="idle", step=1),   # walk 1
        _pawn_frame(dy=0, spear_mode="fire", step=0),   # fire 0 (mızrak öne uzanmış)
    ]


# ============================================================================
# 4. BossRacer (48x48) — 3A 80'ler Geniş Turbo (TAM ÜSTTEN, 8 YÖN!)
#    Etiketler: drive (8), boost (8), stun (1) = 17 kare
#    Yön sırası: 0:sağ, 1:sağ-üst, 2:üst, 3:sol-üst, 4:sol, 5:sol-alt, 6:alt, 7:sağ-alt
# ============================================================================
def _racer_base_down(boost=False, stun=False):
    """Aşağı (alt, 270°) bakan temel 3A 80'ler Geniş Turbo (iç pikseller, kontur sonra eklenir)."""
    tires = []
    for (x0, y0, x1, y1) in ((5, 11, 10, 19), (37, 11, 42, 19), (5, 29, 10, 37), (37, 29, 42, 37)):
        t = cel_rect(x0, y0, x1, y1, 'H', 'H', 'O', r=1)
        for ty in range(y0 + 1, y1, 2):
            t[(x0 + 1, ty)] = 'S'; t[(x0 + 3, ty)] = 'S'
        tires.append(t)

    ex1 = cel_rect(14, 4, 17, 7, 'S', 'H', 'O', r=0)
    ex2 = cel_rect(30, 4, 33, 7, 'S', 'H', 'O', r=0)

    flames = {}
    if boost:
        # Daha belirgin ikiz turbo egzoz alevi (beyaz çekirdek + açık gri kuyruk)
        for bx in (14, 30):
            for y in range(1, 7):
                w_f = 4 if y >= 4 else (2 if y >= 2 else 1)
                ox_f = bx + (4 - w_f) // 2
                for x in range(ox_f, ox_f + w_f):
                    flames[(x, y)] = 'W' if y >= 3 else 'L'

    body = cel_rect(10, 9, 37, 42, 'W', 'L', 'S', r=4)
    for y in range(11, 36):
        if y in (19, 20, 28, 29):
            body[(11, y)] = 'S'; body[(12, y)] = 'S'; body[(35, y)] = 'H'; body[(36, y)] = 'H'
    for gy in (12, 14):
        for x in range(16, 32): body[(x, gy)] = 'H'
    for y in range(29, 34):
        body[(21, y)] = 'L'; body[(26, y)] = 'L'
    for y in range(30, 33):
        for x in range(22, 26): body[(x, y)] = 'O' if y == 32 else 'H'

    mir_l = cel_rect(7, 21, 10, 24, 'W', 'L', 'S', r=0)
    mir_r = cel_rect(37, 21, 40, 24, 'L', 'S', 'H', r=0)

    wing = cel_rect(8, 6, 39, 10, 'W', 'L', 'S', r=1)
    for y in range(6, 11): wing[(9, y)] = 'H'; wing[(38, y)] = 'H'

    cockpit = cel_rect(14, 16, 33, 27, 'O', 'O', 'O', r=2)
    for y in range(17, 26):
        for x in range(15, 33): cockpit[(x, y)] = 'H' if y > 20 else 'O'
    for x in range(16, 32): cockpit[(x, 20)] = 'S'
    for i in range(6):
        cockpit[(16 + i, 24 - i // 2)] = 'W'
        cockpit[(17 + i, 24 - i // 2)] = 'L'

    # Öfkeli far-gözler + ön ızgara (alt kenar)
    for i in range(8):
        body[(12 + i, 34 + i // 3)] = 'O'; body[(12 + i, 35 + i // 3)] = 'O'
        body[(35 - i, 34 + i // 3)] = 'O'; body[(35 - i, 35 + i // 3)] = 'O'
        fc = 'S' if stun else 'W'
        body[(12 + i, 36 + i // 3)] = fc; body[(12 + i, 37 + i // 3)] = 'L' if (i < 2 or stun) else 'W'
        body[(35 - i, 36 + i // 3)] = fc; body[(35 - i, 37 + i // 3)] = 'L' if (i < 2 or stun) else 'W'
    for y in range(39, 42):
        for x in range(16, 32): body[(x, y)] = 'O'
    for gx in (18, 21, 24, 27, 30):
        body[(gx, 40)] = 'W' if not stun else 'S'

    parts = [flames, ex1, ex2] + tires + [mir_l, mir_r, body, wing, cockpit]
    if stun:
        # Çarpma/sersemleme: kaputta duman/kıvılcım + belirgin glitch kayması
        sparks = {(14, 43): 'W', (16, 44): 'L', (31, 44): 'W', (33, 43): 'L', (23, 30): 'W', (25, 29): 'L'}
        parts.append(sparks)
        return compose_parts(48, 48, parts, glitch=(22, 24, 3, (35, 7, 38, 9)))
    return compose_parts(48, 48, parts, glitch=(12, 13, -1, None))


def _rotate_racer(base_px, deg_ccw):
    """Temel 'alt' (270°) arabasını temiz en-yakın-komşu döndürmeyle 8 yöne çevirir."""
    deg = deg_ccw % 360
    if deg == 0:
        return dict(base_px)
    if deg == 90:   # alt -> sağ
        return {(y, 47 - x): c for (x, y), c in base_px.items()}
    if deg == 180:  # alt -> üst
        return {(47 - x, 47 - y): c for (x, y), c in base_px.items()}
    if deg == 270:  # alt -> sol
        return {(47 - y, x): c for (x, y), c in base_px.items()}

    # 45° çapraz yönler: ters dönüşüm + temiz 1px dış kontur
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)
    cx = cy = 23.5
    inner = {}
    for y in range(48):
        for x in range(48):
            dx, dy = x - cx, y - cy
            # Ekran koordinatlarında (y aşağı) CCW dönüş: sx = cx + dx*ca - dy*sa, sy = cy + dx*sa + dy*ca
            sx = int(round(cx + dx * ca - dy * sa))
            sy = int(round(cy + dx * sa + dy * ca))
            c = base_px.get((sx, sy))
            if c is not None and c != 'O':
                inner[(x, y)] = c
    out = outlined(inner)
    return {k: v for k, v in out.items() if 0 <= k[0] < 48 and 0 <= k[1] < 48}


def boss_racer_frames():
    # Temel çizim 'alt' (index 6) yönüne bakıyor.
    # İstenen sıra: 0:sağ, 1:sağ-üst, 2:üst, 3:sol-üst, 4:sol, 5:sol-alt, 6:alt, 7:sağ-alt
    # 'alt'tan CCW açılar: sağ=90, sağ-üst=135, üst=180, sol-üst=225, sol=270, sol-alt=315, alt=0, sağ-alt=45
    angles = [90, 135, 180, 225, 270, 315, 0, 45]
    base_drive = _racer_base_down(boost=False)
    base_boost = _racer_base_down(boost=True)
    drive = [_rotate_racer(base_drive, a) for a in angles]
    boost = [_rotate_racer(base_boost, a) for a in angles]
    stun = [_racer_base_down(boost=False, stun=True)]
    return drive + boost + stun


# ============================================================================
# 5. BossShroom (48x48) — 4B Yarılmış Şapkalı Kök Canavarı
#    Etiketler: idle (2), crouch (1), air (1), land (1), spit (2), roots (2) = 9 kare
# ============================================================================
def _shroom_frame(dy=0, cap_split=0, cap_rx=11.5, cap_ry=9.0, vine_pose="idle", root_mode="normal",
                  spit_step=None, land_fx=False):
    # 3 çatallı kök tabanı (tüm kareler x:3..44 içinde, kenardan kesilmez!)
    ry = 38 + dy
    if root_mode == "air":
        r1 = cel_rect(13, 36, 19, 44, 'L', 'S', 'H', r=2)
        r2 = cel_rect(21, 37, 27, 46, 'L', 'S', 'H', r=2)
        r3 = cel_rect(29, 36, 35, 44, 'L', 'S', 'H', r=2)
    elif root_mode == "planted":
        r1 = cel_rect(6, 39, 17, 45, 'L', 'S', 'H', r=2)
        r2 = cel_rect(19, 40, 29, 46, 'L', 'S', 'H', r=2)
        r3 = cel_rect(31, 39, 42, 45, 'L', 'S', 'H', r=2)
    else:
        r1 = cel_rect(11, ry, 18, min(46, ry + 6), 'L', 'S', 'H', r=2)
        r2 = cel_rect(21, ry + 1, 27, min(46, ry + 7), 'L', 'S', 'H', r=2)
        r3 = cel_rect(30, ry, 37, min(46, ry + 6), 'L', 'S', 'H', r=2)

    stalk = cel_rect(16, 22 + dy, 32, min(43, 41 + dy), 'L', 'S', 'H', r=4)
    for y in range(30 + dy, min(41, 40 + dy)):
        stalk[(20, y)] = 'H'; stalk[(24, y)] = 'H'; stalk[(28, y)] = 'S'

    # Sarmaşık kollar — sol kol gövdenin yanında, kafanın/şapkanın ALTINDA (asla şapkaya girmez, kenardan kesilmez!)
    if vine_pose == "crouch":
        vine_l = cel_thick_line(16, 34, 8, 37, 2.2, 'W', 'L', 'S')
        vine_r = cel_thick_line(32, 34, 40, 37, 2.2, 'W', 'L', 'S')
    elif vine_pose == "air":
        vine_l = cel_thick_line(16, 28, 8, 36, 2.0, 'W', 'L', 'S')
        vine_r = cel_thick_line(32, 28, 40, 36, 2.0, 'W', 'L', 'S')
    elif vine_pose == "roots":
        vine_l = cel_thick_line(16, 32, 8, 41, 2.2, 'W', 'L', 'S')
        vine_l.update(cel_thick_line(8, 41, 5, 32, 1.8, 'W', 'L', 'S'))
        vine_r = cel_thick_line(32, 32, 40, 41, 2.2, 'W', 'L', 'S')
        vine_r.update(cel_thick_line(40, 41, 43, 32, 1.8, 'W', 'L', 'S'))
    else:
        sw = 0 if vine_pose == "idle" else 2
        vine_l = cel_thick_line(16, 31 + dy, 8, 35 + dy - sw, 2.2, 'W', 'L', 'S')
        vine_l.update(cel_thick_line(8, 35 + dy - sw, 6, 28 + dy - sw, 1.8, 'W', 'L', 'S'))
        vine_r = cel_thick_line(32, 31 + dy, 40, 36 + dy + sw, 2.2, 'W', 'L', 'S')
        vine_r.update(cel_thick_line(40, 36 + dy + sw, 42, 29 + dy + sw, 1.8, 'W', 'L', 'S'))

    face = cel_rect(16, 23 + dy, 32, 29 + dy, 'O', 'O', 'O', r=2)
    for gx in range(18, 31, 3): face[(gx, 28 + dy)] = 'H'
    face[(19, 25 + dy)] = 'W'; face[(20, 25 + dy)] = 'W'; face[(21, 26 + dy)] = 'W'; face[(20, 26 + dy)] = 'W'
    face[(29, 25 + dy)] = 'W'; face[(28, 25 + dy)] = 'W'; face[(27, 26 + dy)] = 'W'; face[(28, 26 + dy)] = 'W'

    # İki loblu yarılmış şapka — x:2..45 aralığında tam sığar (sol/sağ kesilme YOK!)
    cap_l = cel_ellipse(16 - cap_split, 14 + dy, cap_rx, cap_ry, 'W', 'L', 'S')
    cap_r = cel_ellipse(32 + cap_split, 15 + dy, cap_rx - 0.5, cap_ry - 0.5, 'W', 'L', 'S')
    for (vx, vy) in ((11 - cap_split, 12 + dy), (18 - cap_split, 10 + dy), (15 - cap_split, 16 + dy)):
        cap_l[(vx, vy)] = 'O'; cap_l[(vx + 1, vy)] = 'O'; cap_l[(vx, vy + 1)] = 'H'
    for (vx, vy) in ((30 + cap_split, 11 + dy), (35 + cap_split, 15 + dy), (32 + cap_split, 18 + dy)):
        cap_r[(vx, vy)] = 'O'; cap_r[(vx + 1, vy)] = 'O'; cap_r[(vx, vy + 1)] = 'H'

    fx = {}
    if spit_step == 0:
        # Yarık içinde biriken parlak spor parıltısı
        for y in range(8 + dy, 18 + dy):
            fx[(23, y)] = 'W'; fx[(24, y)] = 'W'
        fx[(22, 6 + dy)] = 'L'; fx[(25, 6 + dy)] = 'L'
    elif spit_step == 1:
        # Yarıktan yukarı & yanlara patlayan spor bulutu!
        for (sx, sy) in ((23, 2), (24, 2), (20, 4), (27, 4), (17, 2), (30, 2), (24, 6), (22, 8), (25, 8)):
            fx[(sx, sy)] = 'W'
            fx[(sx, sy + 1)] = 'L'
    else:
        fx = {(16, 3 + max(0, dy)): 'W', (24, 2 + max(0, dy)): 'W', (33, 4 + max(0, dy)): 'W'}

    if land_fx:
        for sx in (5, 7, 40, 42):
            fx[(sx, 44)] = 'W'; fx[(sx, 45)] = 'L'

    return compose_parts(48, 48, [r1, r2, r3, vine_l, vine_r, stalk, face, cap_l, cap_r, fx],
                         glitch=(29 + dy, 30 + dy, -2, (8, 9 + dy, 10, 10 + dy)))


def boss_shroom_frames():
    return [
        # idle (2): 0..1
        _shroom_frame(dy=0, vine_pose="idle"),
        _shroom_frame(dy=1, cap_split=1, vine_pose="idle2"),
        # crouch (1): 2 — zıplamaya hazırlık
        _shroom_frame(dy=4, cap_rx=11.5, cap_ry=7.5, vine_pose="crouch"),
        # air (1): 3 — havada
        _shroom_frame(dy=-3, cap_rx=10.0, cap_ry=9.5, vine_pose="air", root_mode="air"),
        # land (1): 4 — yere çarpma
        _shroom_frame(dy=5, cap_rx=12.0, cap_ry=7.0, vine_pose="crouch", root_mode="planted", land_fx=True),
        # spit (2): 5..6 — şapka yarığından spor püskürtme
        _shroom_frame(dy=1, cap_split=1, cap_rx=11.0, spit_step=0),
        _shroom_frame(dy=-1, cap_split=2, cap_rx=11.0, spit_step=1),
        # roots (2): 7..8 — kökleri yere saplamış (sarmaşık duvarı)
        _shroom_frame(dy=2, vine_pose="roots", root_mode="planted"),
        _shroom_frame(dy=3, cap_split=1, vine_pose="roots", root_mode="planted", land_fx=True),
    ]


# ============================================================================
# ÖNİZLEME VE ASEPRITE ÇIKTISI
# ============================================================================
BOSS_SPECS = [
    ("BossBrawler", 48, 48, boss_brawler_frames, (0xE4, 0x3B, 0x44), [
        ("idle", 0, 1, 320), ("walk", 2, 5, 160), ("charge", 6, 7, 110),
        ("jump", 8, 8, 180), ("land", 9, 9, 180), ("punch", 10, 11, 140), ("stun", 12, 13, 220),
    ]),
    ("BossQueen", 48, 48, boss_queen_frames, (0x3B, 0x7D, 0xDD), [
        ("idle", 0, 1, 340), ("aim", 2, 2, 200), ("cast", 3, 4, 150), ("vanish", 5, 6, 130),
    ]),
    ("BossPawn", 24, 24, boss_pawn_frames, (0x3B, 0x7D, 0xDD), [
        ("idle", 0, 1, 340), ("walk", 2, 3, 180), ("fire", 4, 4, 180),
    ]),
    ("BossRacer", 48, 48, boss_racer_frames, (0xF4, 0xC4, 0x30), [
        ("drive", 0, 7, 140), ("boost", 8, 15, 100), ("stun", 16, 16, 200),
    ]),
    ("BossShroom", 48, 48, boss_shroom_frames, (0x3F, 0xBF, 0x5F), [
        ("idle", 0, 1, 320), ("crouch", 2, 2, 160), ("air", 3, 3, 180),
        ("land", 4, 4, 180), ("spit", 5, 6, 150), ("roots", 7, 8, 180),
    ]),
]


def _render_strip(path, w, h, frames, tint, scale=3):
    cols = min(9, len(frames))
    rows_n = (len(frames) + cols - 1) // cols
    gap = 4
    cw = cols * (w + gap) + gap
    ch = rows_n * (h + gap) + gap
    bg = (0x16, 0x1A, 0x2A)
    grid = [[bg for _ in range(cw)] for _ in range(ch)]
    for idx, px in enumerate(frames):
        r, c = divmod(idx, cols)
        ox, oy = gap + c * (w + gap), gap + r * (h + gap)
        for (x, y), ch_k in px.items():
            rgb = BPAL[ch_k]
            if ch_k != 'O':
                rgb = (rgb[0] * tint[0] // 255, rgb[1] * tint[1] // 255, rgb[2] * tint[2] // 255)
            grid[oy + y][ox + x] = rgb
    out = []
    for y in range(ch):
        line = bytearray()
        for x in range(cw):
            line.extend(bytes(grid[y][x]) * scale)
        for _ in range(scale):
            out.append(line)
    png(path, cw * scale, ch * scale, out)


def main():
    if "--preview" in sys.argv:
        idx = sys.argv.index("--preview")
        out_dir = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else os.path.join(os.environ.get("TEMP", "."), "boss_strips")
        os.makedirs(out_dir, exist_ok=True)
        for name, w, h, fn, tint, tags in BOSS_SPECS:
            fr = fn()
            p = os.path.join(out_dir, f"{name}_strip.png")
            _render_strip(p, w, h, fr, tint, scale=3 if w == 48 else 4)
            print(f"Preview {name}: {len(fr)} frames, tags={[(t[0], t[2]-t[1]+1) for t in tags]} -> {p}")
        return

    for name, w, h, fn, tint, tags in BOSS_SPECS:
        fr = fn()
        out = write_aseprite(name, w, h, ["Body"], [{"Body": f} for f in fr], tags)
        print(f"Exported {out} ({w}x{h}, {len(fr)} frames)")


if __name__ == "__main__":
    main()
