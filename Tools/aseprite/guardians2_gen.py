# Yeni Bekçi çizimleri + Şarapnel parçası (GDD 0.56, docs/ART_HANDOFF.md "Yeni Bekçi çizimleri").
# Etiket adları, kare sayıları, yön satırları (side / _down / _up) ve katmanlar normal dosyalarıyla BİREBİR aynıdır!
# - GuardianShielder 48x48  Body  walk (4), walk_down (4), walk_up (4)                = 12 kare
# - GuardianSummoner 36x36  Body  idle (2), call (2), idle_down (2), call_down (2),
#                                 idle_up (2), call_up (2)                            = 12 kare
# - GuardianPrism    48x48  Body  spin (4), spin_down (4), spin_up (4)                = 12 kare
# - GuardianShard     8x8   Body  spin (2)                                            =  2 kare
# Kullanım:
#   python Tools/aseprite/guardians2_gen.py --preview <klasor>
#   python Tools/aseprite/guardians2_gen.py
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PAL, compose, outlined, write_aseprite, png
from enemies2_gen import rect, disc, poly, put, tags3, volume

BPAL = {
    'O': (0x14, 0x16, 0x1F),
    'E': (0x14, 0x16, 0x1F),
    'H': (0x4A, 0x4F, 0x6E),
    'S': (0x8A, 0x8F, 0xA8),
    'L': (0xC9, 0xCC, 0xD9),
    'W': (0xF2, 0xF2, 0xF2),
}


# ============================================================================
# 1. GuardianShielder (48x48, 12 kare: walk, walk_down, walk_up — her biri 4 kare)
#    Kalkanı iki katı genişlikte, ön ve yanları saran duvar gibi; kalkan kenarında perçinler.
# ============================================================================
def _g_shielder_side(step):
    """Sağa bakan (side) Kalkanlı Bekçi — devasa perçinli duvar-kalkan önde, arkasında ağır zırhlı gövde."""
    bob = 1 if step in (1, 3) else 0
    # Ağır yürüyüş bacakları
    legs = {}
    fl, bl = [(2, 0), (0, 0), (0, 2), (0, 0)][step]
    fx, bx = [(21, 12), (17, 15), (12, 21), (15, 17)][step]
    rect(legs, bx, 35 + bob, bx + 4, 43 - bl, 'S')
    rect(legs, fx, 35 + bob, fx + 4, 43 - fl, 'W')
    rect(legs, fx, 42 - fl, fx + 5, 43 - fl, 'L')

    # Zırhlı gövde & taçlı miğfer baş
    body = {}
    rect(body, 9, 17 + bob, 26, 36 + bob, 'L')
    rect(body, 11, 19 + bob, 24, 34 + bob, 'W')
    rect(body, 9, 31 + bob, 26, 34 + bob, 'S')
    # Omuz zırhı
    disc(body, 11, 19 + bob, 4.5, 'W')
    # Miğfer baş + küçük Bekçi tacı
    rect(body, 11, 7 + bob, 25, 18 + bob, 'W')
    rect(body, 11, 7 + bob, 25, 9 + bob, 'L')
    # Koyu vizör + keskin göz
    rect(body, 18, 11 + bob, 25, 15 + bob, 'E')
    put(body, [(22, 12 + bob), (23, 12 + bob), (23, 13 + bob)], 'W')
    # Bekçi taç sivrisi (üstte)
    crown = {}
    rect(crown, 13, 3 + bob, 23, 5 + bob, 'W')
    put(crown, [(13, 2 + bob), (18, 1 + bob), (18, 2 + bob), (23, 2 + bob)], 'W')

    # İKİ KATI GENİŞLİKTE, ÖN VE YANLARI SARAN PERÇİNLİ DUVAR-KALKAN (sağda!)
    sh = {}
    sx0 = 26 + (1 if step == 2 else 0)
    rect(sh, sx0, 10 + bob, sx0 + 15, 41 + bob, 'W')
    rect(sh, sx0 + 1, 11 + bob, sx0 + 14, 40 + bob, 'L')
    rect(sh, sx0 + 3, 13 + bob, sx0 + 12, 38 + bob, 'W')
    # Kalkan dikey destek kaburgası + vizör yarığı
    rect(sh, sx0 + 7, 13 + bob, sx0 + 8, 38 + bob, 'S')
    rect(sh, sx0 + 11, 16 + bob, sx0 + 14, 21 + bob, 'E')  # ön gözetleme yarığı
    put(sh, [(sx0 + 12, 18 + bob), (sx0 + 13, 18 + bob)], 'W')
    # Kalkan kenarı metal PERÇİNLER!
    for ry in range(12 + bob, 40 + bob, 5):
        sh[(sx0 + 2, ry)] = 'O'; sh[(sx0 + 13, ry)] = 'O'
    for rx in (sx0 + 5, sx0 + 10):
        sh[(rx, 12 + bob)] = 'O'; sh[(rx, 39 + bob)] = 'O'

    return volume(compose(48, 48, legs, body, crown, sh))


def _g_shielder_fb(view, step):
    """Öne (down) ya da arkaya (up) bakan Kalkanlı Bekçi — devasa genişlikte kalkan tüm önü ve yanları sarar!"""
    bob = 1 if step in (1, 3) else 0
    legs = {}
    ll, rl = [(2, 0), (0, 0), (0, 2), (0, 0)][step]
    rect(legs, 13, 36 + bob, 19, 44 - ll, 'L')
    rect(legs, 28, 36 + bob, 34, 44 - rl, 'L')

    body = {}
    rect(body, 11, 16 + bob, 36, 37 + bob, 'W')
    rect(body, 11, 32 + bob, 36, 35 + bob, 'S')
    rect(body, 15, 6 + bob, 32, 17 + bob, 'W')
    crown = {}
    rect(crown, 17, 3 + bob, 30, 5 + bob, 'W')
    put(crown, [(17, 2 + bob), (23, 1 + bob), (24, 1 + bob), (23, 2 + bob), (24, 2 + bob), (30, 2 + bob)], 'W')

    # İki kat genişliğinde ön + yan saran duvar-kalkan (x:4..43!)
    sh = {}
    rect(sh, 4, 15 + bob, 43, 39 + bob, 'W')
    rect(sh, 5, 16 + bob, 42, 38 + bob, 'L')
    rect(sh, 8, 18 + bob, 39, 36 + bob, 'W')
    # Yan kıvrım plakaları (yanları saran zırh hissi)
    rect(sh, 4, 16 + bob, 7, 38 + bob, 'S')
    rect(sh, 40, 16 + bob, 43, 38 + bob, 'S')
    # Perçinler (üst, alt, yan kenarlarda!)
    for rx in range(7, 42, 6):
        sh[(rx, 17 + bob)] = 'O'; sh[(rx, 37 + bob)] = 'O'
    for ry in (22 + bob, 27 + bob, 32 + bob):
        sh[(6, ry)] = 'O'; sh[(41, ry)] = 'O'

    if view == "down":
        # Önden bakış: miğfer vizörü + kalkan ortası dikey zırh kaburgası
        rect(body, 17, 10 + bob, 30, 14 + bob, 'E')
        put(body, [(19, 11 + bob), (20, 11 + bob), (27, 11 + bob), (28, 11 + bob)], 'W')
        rect(sh, 22, 19 + bob, 25, 35 + bob, 'S')
        rect(sh, 19, 25 + bob, 28, 28 + bob, 'L')
        return volume(compose(48, 48, legs, body, crown, sh))
    else:
        # Arkadan bakış: zırhlı sırt önde görünür, dev kalkanın yan kanatları iki yandan taşar!
        rect(body, 13, 18 + bob, 34, 34 + bob, 'L')
        rect(body, 22, 19 + bob, 25, 33 + bob, 'S')
        return volume(compose(48, 48, legs, sh, body, crown))


def guardian_shielder_frames():
    side = [_g_shielder_side(i) for i in range(4)]
    down = [_g_shielder_fb("down", i) for i in range(4)]
    up = [_g_shielder_fb("up", i) for i in range(4)]
    return side + down + up


# ============================================================================
# 2. GuardianSummoner (36x36, 12 kare: idle(2)+call(2) x 3 yön)
#    Etrafında yarım halka hâlinde 3 küçük yavru yuvası; çağırma (call) karesinde yuvalar açık!
# ============================================================================
def _g_summoner(kind, gaze=0):
    """kind: 'idle0', 'idle1', 'call0', 'call1'; gaze: 0=side/center, 1=down, -1=up."""
    calling = kind.startswith("call")
    step = 1 if kind.endswith("1") else 0
    bob = step if not calling else (-1 if step == 0 else -2)

    # Merkez zırhlı Çağıran gövdesi (süzülen cübbe + taç)
    body = {}
    poly(body, [(12, 14 + bob), (23, 14 + bob), (26, 31 + bob), (9, 31 + bob)], 'W')
    rect(body, 14, 17 + bob, 21, 29 + bob, 'L')
    rect(body, 17, 19 + bob, 18, 28 + bob, 'S')
    # Baş + koyu vizör + yöne bakan gözler
    disc(body, 17.5, 11 + bob, 5.2, 'W')
    rect(body, 13, 9 + bob, 22, 13 + bob, 'E')
    gy = 11 + bob + gaze
    if gaze == -1:
        # Yukarı bakarken üst kenara yakın
        put(body, [(15, 9 + bob), (20, 9 + bob)], 'W')
    else:
        put(body, [(15, gy), (16, gy), (19, gy), (20, gy)], 'W')
    # Bekçi tacı
    crown = {}
    rect(crown, 14, 4 + bob, 21, 5 + bob, 'W')
    put(crown, [(14, 3 + bob), (17, 2 + bob), (18, 2 + bob), (21, 3 + bob)], 'W')

    # Etrafında YARIM HALKA hâlinde 3 KÜÇÜK YAVRU YUVASI (sol, alt-orta/üst-orta, sağ)
    pod_coords = [
        (5, 19 + (step if not calling else -1)),
        (17, 29 + (0 if not calling else 2)),
        (30, 19 + ((1 - step) if not calling else -1)),
    ]
    pods = []
    for (px_c, py_c) in pod_coords:
        pod = {}
        if not calling:
            # Kapalı yuva kapsülü
            disc(pod, px_c, py_c, 3.2, 'L')
            rect(pod, px_c - 1, py_c - 1, px_c + 1, py_c + 1, 'W')
            pod[(px_c, py_c)] = 'E'
        else:
            # Çağırma karesinde yuvalar AÇIK ve parlak enerji/yavru parıltılı!
            gap = 1 if step == 0 else 2
            rect(pod, px_c - 3, py_c - 3 - gap, px_c + 3, py_c - 1 - gap, 'L')  # üst kapak açılmış
            rect(pod, px_c - 3, py_c + 1 + gap, px_c + 3, py_c + 3 + gap, 'S')  # alt kapak açılmış
            rect(pod, px_c - 2, py_c - 1, px_c + 2, py_c + 1, 'W')              # iç parlak çekirdek!
            if step == 1:
                pod[(px_c, py_c)] = 'W'
        pods.append(pod)

    # Çağırma sırasında yuvaları bağlayan yarım halka enerji noktaları
    arc_fx = {}
    if calling:
        for (ax, ay) in ((9, 25), (13, 28), (22, 28), (26, 25)):
            arc_fx[(ax, ay)] = 'W' if step == 1 else 'L'

    return volume(compose(36, 36, body, crown, *pods, arc_fx))


def guardian_summoner_frames():
    out = []
    for gaze in (0, 1, -1):
        for k in ('idle0', 'idle1', 'call0', 'call1'):
            out.append(_g_summoner(k, gaze))
    return out


# ============================================================================
# 3. GuardianPrism (48x48, 12 kare: spin(4) x 3 yön)
#    Çok yüzlü, içinde kırılan ışık çizgileri; atak karesinde (step 2-3) ön yüzü parlıyor!
# ============================================================================
def _g_prism(step, gaze=0):
    """48x48 çok yüzlü kristal Prizma Bekçisi; step 0..3 dönüş, step 2-3 ön yüz parlama."""
    bob = 1 if step in (1, 3) else 0
    attack_flare = step in (2, 3)

    # Dış çok yüzlü kristal gövde (dönüşte genişlik hafifçe daralıp genişler)
    hw = [16, 13, 17, 14][step]
    cx, cy = 24, 24 + bob
    crystal = {}
    # 8 köşeli keskin prizma silueti
    pts = [
        (cx, cy - 20),
        (cx + hw - 3, cy - 11),
        (cx + hw, cy),
        (cx + hw - 3, cy + 11),
        (cx, cy + 20),
        (cx - hw + 3, cy + 11),
        (cx - hw, cy),
        (cx - hw + 3, cy - 11),
    ]
    poly(crystal, pts, 'L')

    # Çok yüzlü kristal fasetleri (sol üst parlak W, sağ alt gölge S)
    poly(crystal, [(cx, cy - 20), (cx - hw + 3, cy - 11), (cx - 4, cy), (cx, cy - 8)], 'W')
    poly(crystal, [(cx, cy + 20), (cx + hw - 3, cy + 11), (cx + 4, cy), (cx, cy + 8)], 'S')

    # İçinde KIRILAN IŞIK ÇİZGİLERİ (dönüşe göre kayan diyagonal prizma kırılmaları!)
    shift_x = [-4, 0, 4, 1][step]
    for i in range(-12, 13):
        lx = cx + shift_x + i // 2
        ly = cy + i
        if (lx, ly) in crystal:
            crystal[(lx, ly)] = 'W'
        if (lx + 1, ly) in crystal and not attack_flare:
            crystal[(lx + 1, ly)] = 'S'
    # İkinci kırılma hattı
    for i in range(-9, 10):
        rx = cx - shift_x - i // 2
        ry = cy + i
        if (rx, ry) in crystal:
            crystal[(rx, ry)] = 'W' if attack_flare else 'L'

    # Merkez ön yüz elması — atak/parlama karesinde (step 2-3) bembeyaz parlıyor!
    fw = 7 if attack_flare else 5
    fh = 9 if attack_flare else 7
    front = {}
    poly(front, [(cx, cy - fh), (cx + fw, cy), (cx, cy + fh), (cx - fw, cy)], 'W' if attack_flare else 'L')
    if not attack_flare:
        poly(front, [(cx, cy - fh + 2), (cx + fw - 2, cy), (cx, cy + fh - 2), (cx - fw + 2, cy)], 'W')

    # Göz çekirdeği (yöne bakan soğuk prizma gözü)
    ey = cy + gaze * 2
    rect(front, cx - 3, ey - 2, cx + 3, ey + 2, 'E')
    if attack_flare:
        rect(front, cx - 2, ey - 1, cx + 2, ey + 1, 'W')
    else:
        put(front, [(cx - 1, ey), (cx, ey), (cx + 1, ey)], 'W')

    # Etrafında süzülen 2 küçük uydu prizma kıymığı
    sat = {}
    ang = step * (math.pi / 2.0) + 0.4
    for sgn in (1, -1):
        sx = int(round(cx + math.cos(ang) * 20 * sgn))
        sy = int(round(cy + math.sin(ang) * 14 * sgn))
        rect(sat, sx - 1, sy - 1, sx + 1, sy + 1, 'W' if attack_flare else 'L')

    return volume(compose(48, 48, crystal, front, sat))


def guardian_prism_frames():
    out = []
    for gaze in (0, 1, -1):
        for s in range(4):
            out.append(_g_prism(s, gaze))
    return out


# ============================================================================
# 4. GuardianShard (8x8, 2 kare: spin) — Patlayan Bekçisi şarapnel kıymığı
# ============================================================================
def guardian_shard_frames():
    # Kare 0: çapraz sivri metal kıymık
    f0 = {}
    poly(f0, [(1, 6), (5, 1), (6, 2), (3, 6)], 'W')
    f0[(3, 5)] = 'S'; f0[(4, 4)] = 'L'; f0[(5, 2)] = 'W'
    # Kare 1: 90° dönmüş parlayan metal kıymık
    f1 = {}
    poly(f1, [(1, 2), (6, 5), (5, 6), (1, 4)], 'W')
    f1[(2, 4)] = 'S'; f1[(3, 4)] = 'L'; f1[(5, 5)] = 'W'
    return [compose(8, 8, f0), compose(8, 8, f1)]


SPECS = [
    ("GuardianShielder", 48, 48, guardian_shielder_frames, tags3([("walk", 4)], 150), (0xE4, 0x3B, 0x44)),
    ("GuardianSummoner", 36, 36, guardian_summoner_frames, tags3([("idle", 2), ("call", 2)], 300), (0x3F, 0xBF, 0x5F)),
    ("GuardianPrism",    48, 48, guardian_prism_frames,    tags3([("spin", 4)], 150), (0x3B, 0x7D, 0xDD)),
    ("GuardianShard",     8,  8, guardian_shard_frames,    [("spin", 0, 1, 100)], (0xF4, 0xC4, 0x30)),
]


def _render_strip(path, w, h, frames, tint, scale):
    cols = min(4, len(frames))
    rows_n = (len(frames) + cols - 1) // cols
    gap = 4 if w >= 24 else 2
    cw = cols * (w + gap) + gap
    ch = rows_n * (h + gap) + gap
    bg = (0x16, 0x1A, 0x2A)
    grid = [[bg for _ in range(cw)] for _ in range(ch)]
    for idx, px in enumerate(frames):
        r, c = divmod(idx, cols)
        ox, oy = gap + c * (w + gap), gap + r * (h + gap)
        for (x, y), ch_k in px.items():
            rgb = BPAL[ch_k]
            if ch_k not in ('O', 'E'):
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
        out_dir = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else os.path.join(os.environ.get("TEMP", "."), "guardians2")
        os.makedirs(out_dir, exist_ok=True)
        for name, w, h, fn, tags, tint in SPECS:
            fr = fn()
            p = os.path.join(out_dir, f"{name}_strip.png")
            _render_strip(p, w, h, fr, tint, scale=3 if w >= 36 else 8)
            print(f"Preview {name}: {len(fr)} frames, tags={[(t[0], t[2]-t[1]+1) for t in tags]} -> {p}")
        return

    for name, w, h, fn, tags, _ in SPECS:
        fr = fn()
        out = write_aseprite(name, w, h, ["Body"], [{"Body": f} for f in fr], tags)
        print(f"Exported {out} ({w}x{h}, {len(fr)} frames)")


if __name__ == "__main__":
    main()
