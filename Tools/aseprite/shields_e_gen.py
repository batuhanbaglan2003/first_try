# Görev E - Bölüm 2: 3 yeni kalkan dosyası (Kullanıcı seçimleri: Shielder B, Aura A, EnemyBubble B).
# - ShielderShield.aseprite  24x8   Body  idle (2), hit (1), break (3)
# - ColorWardenAura.aseprite 64x64  Body  spin (4)
# - EnemyShieldBubble.aseprite 32x32 Body idle (2), pop (3)
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PAL, outlined, write_aseprite, png


# 1. ShielderShield (24x8) — Seçenek B: hafif kavisli, kenarı perçinli kalkan biçimli parça
def build_shielder_shield():
    W, H = 24, 8

    def curved_body(gleam_x, flash=False, dy=0):
        raw = {}
        # Kavisli üst yay: merkez y=2, uçlar y=5
        for x in range(2, 22):
            dist = abs(x - 11.5)
            y_top = 1 + int(round((dist / 10.0) ** 1.5 * 3.0)) + dy
            for t in range(3):
                y = y_top + t
                if 1 <= y < H - 1:
                    if flash:
                        c = 'W'
                    elif t == 0:
                        c = 'W' if abs(x - gleam_x) <= 3 else 'L'
                    elif t == 1:
                        c = 'W' if abs(x - gleam_x) <= 1 else ('L' if dist < 6 else 'S')
                    else:
                        c = 'S'
                    raw[(x, y)] = c
        # Perçin noktaları (sağ ve sol kanatta koyu/parlak çentik)
        if not flash:
            for rx in (5, 18):
                dist = abs(rx - 11.5)
                ry = 1 + int(round((dist / 10.0) ** 1.5 * 3.0)) + 1 + dy
                if 1 <= ry < H - 1:
                    raw[(rx, ry)] = 'O'
            # Merkez zırh çıkıntısı
            for cx in (11, 12):
                if 1 <= 1 + dy < H - 1:
                    raw[(cx, 1 + dy)] = 'W'
        px = outlined(raw)
        return {k: v for k, v in px.items() if 0 <= k[0] < W and 0 <= k[1] < H}

    # idle (2): hafif parıltı kavis boyunca kayar
    f_idle0 = curved_body(gleam_x=9)
    f_idle1 = curved_body(gleam_x=14)

    # hit (1): parlak beyaz darbe + 1px geri itilme + ön kıvılcım
    f_hit = curved_body(gleam_x=11, flash=True, dy=1)
    for sx, sy in ((10, 0), (13, 0), (8, 1), (15, 1)):
        f_hit[(sx, sy)] = 'W'

    # break (3): çatlama -> 3 parçaya ayrılma -> dağılan küçük parçalar
    b0 = curved_body(gleam_x=11, flash=False, dy=0)
    # Ortada koyu çatlak + beyaz parıltı
    for y in range(1, 5):
        b0[(11, y)] = 'O'
        b0[(12, y)] = 'W'
    b0[(7, 3)] = 'O'; b0[(16, 3)] = 'O'

    # b1: 3 ayrı parça dışa savrulur
    raw1 = {}
    for x, y in ((2, 5), (3, 5), (4, 4), (5, 4), (3, 6), (4, 5)):
        raw1[(x, y)] = 'L'
    for x, y in ((10, 1), (11, 1), (12, 1), (13, 1), (11, 2), (12, 2)):
        raw1[(x, y)] = 'W'
    for x, y in ((18, 4), (19, 4), (20, 5), (21, 5), (19, 5), (20, 6)):
        raw1[(x, y)] = 'L'
    b1 = {k: v for k, v in outlined(raw1).items() if 0 <= k[0] < W and 0 <= k[1] < H}

    # b2: uçlara dağılan sönük parçacıklar
    b2 = {}
    for x, y, c in ((1, 6, 'S'), (2, 6, 'L'), (9, 0, 'L'), (14, 0, 'S'), (21, 6, 'L'), (22, 6, 'S'), (6, 2, 'S'), (17, 2, 'S')):
        b2[(x, y)] = c

    frames = [{"Body": p} for p in (f_idle0, f_idle1, f_hit, b0, b1, b2)]
    tags = [("idle", 0, 1, 240), ("hit", 2, 2, 100), ("break", 3, 5, 80)]
    return W, H, frames, tags


# 2. ColorWardenAura (64x64) — Seçenek A: silik, kesik çizgili, yavaş dönen ince halka
def build_warden_aura():
    S = 64
    C = 31.5
    frames = []
    # 16 kesik yay -> 22.5 derece periyot; 4 karede çeyrek periyot (5.625 deg) dönerek kesintisiz döngü
    for f in range(4):
        px = {}
        phase_deg = f * (22.5 / 4.0)
        # Dış silik kesik halka (r = 29.5)
        for seg in range(16):
            a0 = seg * 22.5 + phase_deg
            for step in range(0, 12, 1):
                ang = math.radians(a0 + step)
                x = int(round(C + math.cos(ang) * 29.5))
                y = int(round(C + math.sin(ang) * 29.5))
                if 0 <= x < S and 0 <= y < S:
                    px[(x, y)] = 'L' if step in (4, 5, 6, 7) else 'S'
        # İç daha silik ofsetli kesik halka (r = 27.5, ters faz)
        for seg in range(16):
            a0 = seg * 22.5 - phase_deg + 11.25
            for step in range(0, 8, 2):
                ang = math.radians(a0 + step)
                x = int(round(C + math.cos(ang) * 27.5))
                y = int(round(C + math.sin(ang) * 27.5))
                if 0 <= x < S and 0 <= y < S and (x, y) not in px:
                    px[(x, y)] = 'H' if step in (0, 6) else 'S'
        frames.append({"Body": px})
    return S, S, frames, [("spin", 0, 3, 180)]


# 3. EnemyShieldBubble (32x32) — Seçenek B: düşmanı saran ince köşe parantezleri, içi boş
def build_enemy_bubble():
    S = 32

    def brackets(m, arm, col_main, col_tip):
        px = {}
        hi = S - 1 - m
        # 4 köşe: (m, m), (hi, m), (m, hi), (hi, hi)
        for k in range(arm):
            c = col_main if k < arm - 1 else col_tip
            # Sol-üst
            px[(m + k, m)] = c
            px[(m, m + k)] = c
            # Sağ-üst
            px[(hi - k, m)] = c
            px[(hi, m + k)] = c
            # Sol-alt
            px[(m + k, hi)] = c
            px[(m, hi - k)] = c
            # Sağ-alt
            px[(hi - k, hi)] = c
            px[(hi, hi - k)] = c
        # Köşe noktası parlak
        for cx, cy in ((m, m), (hi, m), (m, hi), (hi, hi)):
            px[(cx, cy)] = 'W'
        return {k: v for k, v in px.items() if 0 <= k[0] < S and 0 <= k[1] < S}

    # idle (2): hafif 1px nefes alma
    i0 = brackets(m=5, arm=6, col_main='W', col_tip='L')
    i1 = brackets(m=6, arm=6, col_main='L', col_tip='S')

    # pop (3): genişleyip parlar -> kırılıp dışa açılır -> köşe kıvılcımları söner
    p0 = brackets(m=4, arm=7, col_main='W', col_tip='W')
    p1 = brackets(m=2, arm=4, col_main='L', col_tip='S')
    p2 = {}
    for x, y in ((1, 1), (2, 1), (1, 2), (30, 1), (29, 1), (30, 2),
                 (1, 30), (2, 30), (1, 29), (30, 30), (29, 30), (30, 29)):
        p2[(x, y)] = 'S'

    frames = [{"Body": p} for p in (i0, i1, p0, p1, p2)]
    tags = [("idle", 0, 1, 260), ("pop", 2, 4, 75)]
    return S, S, frames, tags


SHIELDS = [
    ("ShielderShield", build_shielder_shield),
    ("ColorWardenAura", build_warden_aura),
    ("EnemyShieldBubble", build_enemy_bubble),
]


def render_preview(out_path):
    import shield_gen
    items = [("Shield", shield_gen.S, shield_gen.S, [{"Body": f} for f in shield_gen.FRAMES])]
    for name, fn in SHIELDS:
        w, h, fr, _ = fn()
        items.append((name, w, h, fr))
    scale = 3
    pad = 10
    img_w = max(pad + len(fr) * (w * scale + pad) for _, w, _, fr in items)
    img_h = pad + sum(h * scale + pad for _, _, h, _ in items)
    bg = (0x0B, 0x0B, 0x12)
    canvas = [[bg for _ in range(img_w)] for _ in range(img_h)]
    oy = pad
    for _, w, h, frames in items:
        for fi, fr in enumerate(frames):
            ox = pad + fi * (w * scale + pad)
            for (x, y), c in fr["Body"].items():
                col = PAL[c]
                for sy in range(scale):
                    for sx in range(scale):
                        canvas[oy + y * scale + sy][ox + x * scale + sx] = col
        oy += h * scale + pad
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    png(out_path, img_w, img_h, [b"".join(bytes(p) for p in r) for r in canvas])
    print("preview saved:", out_path)


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--preview":
        render_preview(sys.argv[2])
        return
    for name, fn in SHIELDS:
        w, h, frames, tags = fn()
        write_aseprite(name, w, h, ["Body"], frames, tags)
        print(f"ok {name}: {w}x{h}, {len(frames)} frames, tags={[(t[0], t[2]-t[1]+1) for t in tags]}")


if __name__ == "__main__":
    main()
