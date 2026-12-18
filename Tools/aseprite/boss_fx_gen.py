# Görev E - Bölüm 5: 7 Boss Saldırı Efekti (beyaz/açık gri, neon, karanlık zemin).
# Kullanım:
#   python Tools/aseprite/boss_fx_gen.py                   -> Assets/Art/Aseprite/*.aseprite üretir
#   python Tools/aseprite/boss_fx_gen.py --preview out.png -> sadece önizleme PNG üretir
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PAL, outlined, write_aseprite, png


def draw_line(px, x0, y0, x1, y1, c, w, h):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        if 0 <= x < w and 0 <= y < h:
            px[(x, y)] = c
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy


def put_disk(px, cx, cy, r, c, w, h):
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            if 0 <= x < w and 0 <= y < h:
                if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r:
                    px[(x, y)] = c


# 1. FxShockwave (48x48): Dev'in şok dalgası. play (5)
def build_shockwave():
    W, H = 48, 48
    cx, cy = 24.0, 24.0
    specs = [
        (5.0, 9.5, False, 0),
        (9.5, 14.5, False, 1),
        (14.0, 18.5, False, 2),
        (17.5, 21.5, True, 3),
        (20.5, 22.8, True, 4),
    ]
    frames = []
    for r_in, r_out, broken, fi in specs:
        px = {}
        for y in range(H):
            for x in range(W):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                d = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                # Hafif sekizgen / arcade darbe dalgalanması
                wobble = 0.6 * math.cos(8 * ang + fi * 0.4)
                d_eff = d + wobble
                if r_in <= d_eff <= r_out:
                    if broken:
                        # Son karelerde kesik şok yayları
                        seg = int((ang + math.pi) / (math.pi / 8))
                        if fi == 4 and seg % 2 == 1:
                            continue
                        if fi == 3 and seg % 4 == 3 and d_eff < r_in + 1.5:
                            continue
                    t = (d_eff - r_in) / max(0.001, (r_out - r_in))
                    if t > 0.68:
                        px[(x, y)] = 'W' if fi < 4 else 'L'
                    elif t > 0.35:
                        px[(x, y)] = 'L' if fi < 4 else 'S'
                    else:
                        px[(x, y)] = 'S' if fi < 3 else 'H'
        # İlk 3 karede dışa sıçrayan keskin darbe kıvılcımları
        if fi < 3:
            sp_r = r_out + 2.2
            for k in range(8):
                a = k * (math.pi / 4) + (0.2 if fi % 2 else 0.0)
                sx = int(round(cx + math.cos(a) * sp_r))
                sy = int(round(cy + math.sin(a) * sp_r))
                if 1 <= sx < W - 1 and 1 <= sy < H - 1:
                    px[(sx, sy)] = 'W'
                    px[(int(round(cx + math.cos(a) * (sp_r - 1.2))),
                        int(round(cy + math.sin(a) * (sp_r - 1.2))))] = 'L'
        frames.append({"Body": px})
    return W, H, frames, [("play", 0, 4, 70)]


# 2. FxPunchCone (32x32): Dev'in yumruk öncesi koni uyarısı (sağa bakan). play (3)
def build_punch_cone():
    W, H = 32, 32
    ox, oy = 2.0, 16.0
    max_r = 27.5
    half_ang = math.radians(34)
    frames = []
    for fi in range(3):
        px = {}
        # Koni yan kenarları ve dış yay (ince neon çizgi)
        for y in range(H):
            for x in range(W):
                dx, dy = x + 0.5 - ox, y + 0.5 - oy
                if dx < 0:
                    continue
                r = math.hypot(dx, dy)
                if r < 2.5 or r > max_r:
                    continue
                ang = abs(math.atan2(dy, dx))
                if ang > half_ang:
                    continue
                # Dış sınır kenarları (yan duvarlar + ön yay)
                dist_edge = (half_ang - ang) * r
                dist_arc = max_r - r
                if dist_edge < 1.3 or dist_arc < 1.5:
                    px[(x, y)] = 'W' if fi != 1 else 'L'
                elif dist_edge < 2.3 or dist_arc < 2.6:
                    px[(x, y)] = 'S'
                else:
                    # İlerleyen iç uyarı yayları (chevron/dalga)
                    wave_r = (r - fi * 3.5) % 9.0
                    if 0.0 <= wave_r < 1.5:
                        px[(x, y)] = 'W' if r > 14 else 'L'
                    elif 1.5 <= wave_r < 2.7:
                        px[(x, y)] = 'S'
        # Merkez hizalama noktası (orijin kıvılcımı)
        px[(3, 15)] = 'W'; px[(3, 16)] = 'W'; px[(4, 15)] = 'L'; px[(4, 16)] = 'L'
        frames.append({"Body": px})
    return W, H, frames, [("play", 0, 2, 95)]


# 3. FxChessLine (16x16, döşenebilir): Vezir'in ışın çizgisi. warn (2), play (3)
def build_chess_line():
    W, H = 16, 16
    frames = []
    # warn (2): ince yanıp sönen hedef çizgisi + satranç baklava düğümleri
    for f in range(2):
        px = {}
        for x in range(W):
            if (x + f * 2) % 4 != 3:
                px[(x, 7)] = 'W' if f == 0 else 'L'
                px[(x, 8)] = 'L' if f == 0 else 'S'
            if (x + f * 4) % 8 == 3:
                px[(x, 6)] = 'L' if f == 0 else 'S'
                px[(x, 9)] = 'L' if f == 0 else 'S'
        frames.append({"Body": px})

    # play (3): kalın, parlak, akan satranç enerji ışını
    for f in range(3):
        px = {}
        for x in range(W):
            # Üst ve alt dalgalı enerji sınırı
            edge_jit = 1 if (x + f * 3) % 5 == 0 else 0
            y_top = 3 + edge_jit
            y_bot = 12 - edge_jit
            px[(x, y_top)] = 'S'
            px[(x, y_top + 1)] = 'L'
            px[(x, y_bot - 1)] = 'L'
            px[(x, y_bot)] = 'S'
            for y in range(y_top + 2, y_bot - 1):
                px[(x, y)] = 'W'
            # İçte akan parlak baklava çekirdek deseni
            if (x + f * 5) % 8 in (0, 1):
                px[(x, 4)] = 'W'
                px[(x, 11)] = 'W'
            if (x + f * 5) % 8 == 4:
                px[(x, 7)] = 'L'
                px[(x, 8)] = 'L'
        frames.append({"Body": px})

    return W, H, frames, [("warn", 0, 1, 90), ("play", 2, 4, 65)]


# 4. FxElectricTrail (16x16, döşenebilir): Yarışçı'nın elektrik izi. play (4)
def build_electric_trail():
    W, H = 16, 16
    frames = []
    # 4 karelik yatay döşenebilir kıvılcımlı tekerlek-elektrik izi
    bolt_shapes = [
        [4, 5, 6, 8, 9, 10, 9, 7, 5, 4, 5, 7, 9, 10, 8, 6],
        [10, 9, 7, 5, 4, 6, 8, 10, 11, 9, 7, 5, 4, 5, 7, 9],
        [6, 8, 10, 11, 9, 7, 5, 4, 6, 8, 10, 9, 7, 5, 4, 5],
        [8, 6, 4, 5, 7, 9, 11, 10, 8, 6, 4, 5, 7, 9, 10, 9],
    ]
    for f in range(4):
        px = {}
        # İki ince paralel lastik/enerji izi (y=3 ve y=12)
        for x in range(W):
            if (x + f * 2) % 4 != 0:
                px[(x, 3)] = 'S' if (x + f) % 2 == 0 else 'L'
                px[(x, 12)] = 'S' if (x + f + 1) % 2 == 0 else 'L'
        # Ana kırık elektrik arkı
        ys = bolt_shapes[f]
        for x in range(W):
            y = ys[x]
            # 1px parıltı
            if y - 1 >= 0: px[(x, y - 1)] = 'L'
            if y + 1 < H: px[(x, y + 1)] = 'S'
            px[(x, y)] = 'W'
            # Komşu x ile dikey bağlantı
            yn = ys[(x + 1) % W]
            if abs(yn - y) > 1:
                step = 1 if yn > y else -1
                for yy in range(y + step, yn, step):
                    px[(x, yy)] = 'W'
        # Sıçrayan küçük kıvılcımlar
        for k in range(3):
            sx = (k * 5 + f * 3) % W
            sy = 2 if (k + f) % 2 == 0 else 13
            px[(sx, sy)] = 'W'
        frames.append({"Body": px})
    return W, H, frames, [("play", 0, 3, 70)]


# 5. FxAcidPool (32x32): Mantar'ın asit havuzu. spawn (3), idle (2)
def build_acid_pool():
    W, H = 32, 32
    cx, cy = 16.0, 16.0

    def organic_puddle(rx, ry, wobble_phase, bubbles):
        raw = {}
        for y in range(2, H - 2):
            for x in range(2, W - 2):
                dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                ang = math.atan2(dy, dx)
                mod = 1.0 + 0.14 * math.sin(3 * ang + wobble_phase) + 0.09 * math.cos(5 * ang - wobble_phase)
                d = math.hypot(dx, dy) / mod
                if d <= 1.0:
                    if d > 0.80:
                        raw[(x, y)] = 'L'
                    elif d > 0.58:
                        raw[(x, y)] = 'S'
                    else:
                        raw[(x, y)] = 'H'
        px = outlined(raw)
        # Parlak yüzey halkaları / asit kabarcıkları
        for bx, by, br, popped in bubbles:
            if not popped:
                put_disk(px, bx, by, br, 'W', W, H)
                if br >= 1.5:
                    px[(int(bx), int(by))] = 'L'
            else:
                # Patlayan kabarcık halkası
                for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1)):
                    px[(int(bx + ox), int(by + oy))] = 'W'
        return {k: v for k, v in px.items() if 0 <= k[0] < W and 0 <= k[1] < H}

    # spawn (3): sıçrayıp yayılan havuz
    f0 = organic_puddle(5.0, 4.0, 0.2, [(16, 15, 1.5, False)])
    for sx, sy in ((10, 11), (22, 12), (12, 21), (21, 20)):
        f0[(sx, sy)] = 'W'
    f1 = organic_puddle(9.5, 7.5, 0.4, [(13, 14, 1.5, False), (19, 17, 1.2, False)])
    for sx, sy in ((6, 13), (26, 14), (15, 7), (18, 24)):
        f1[(sx, sy)] = 'L'
    f2 = organic_puddle(12.5, 10.5, 0.5, [(11, 13, 1.8, False), (20, 18, 1.5, True), (15, 19, 1.2, False)])

    # idle (2): fokurdayan havuz
    i0 = organic_puddle(12.5, 10.5, 0.5, [(11, 14, 1.8, False), (20, 13, 1.4, False), (16, 20, 1.2, True)])
    i1 = organic_puddle(12.5, 10.5, 0.7, [(11, 14, 1.6, True), (19, 14, 1.7, False), (14, 19, 1.5, False)])

    frames = [{"Body": p} for p in (f0, f1, f2, i0, i1)]
    tags = [("spawn", 0, 2, 85), ("idle", 3, 4, 180)]
    return W, H, frames, tags


# 6. FxSporeBall (12x12): Mantar'ın spor topu. idle (2), pop (3)
def build_spore_ball():
    W, H = 12, 12
    cx, cy = 6.0, 6.0

    def orb(r, nubs):
        raw = {}
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if d <= r:
                    if d < r * 0.48:
                        raw[(x, y)] = 'W'
                    elif d < r * 0.80:
                        raw[(x, y)] = 'L'
                    else:
                        raw[(x, y)] = 'S'
        for nx, ny in nubs:
            raw[(nx, ny)] = 'W'
        px = outlined(raw)
        return {k: v for k, v in px.items() if 0 <= k[0] < W and 0 <= k[1] < H}

    i0 = orb(3.2, [(5, 2), (9, 5), (6, 9), (2, 6)])
    i1 = orb(3.6, [(3, 3), (8, 3), (8, 8), (3, 8)])

    # pop (3): patlayıp dağılan spor bulutu
    p0 = {}
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if 2.2 <= d <= 4.3:
                p0[(x, y)] = 'W' if d > 3.2 else 'L'
    p1 = {}
    for bx, by in ((3, 2), (8, 2), (10, 6), (8, 9), (3, 9), (1, 6)):
        put_disk(p1, bx, by, 1.3, 'L', W, H)
        p1[(bx, by)] = 'W'
    p2 = {}
    for bx, by in ((2, 1), (9, 1), (10, 6), (9, 10), (2, 10), (1, 5)):
        p2[(bx, by)] = 'S'
    for bx, by in ((5, 2), (9, 7), (4, 9)):
        p2[(bx, by)] = 'L'

    frames = [{"Body": p} for p in (i0, i1, p0, p1, p2)]
    tags = [("idle", 0, 1, 120), ("pop", 2, 4, 70)]
    return W, H, frames, tags


# 7. FxVineWall (16x16, döşenebilir): Mantar'ın sarmaşık duvarı. warn (2), idle (2)
def build_vine_wall():
    W, H = 16, 16
    frames = []

    # warn (2): zeminde çatlaklar ve çıkan keskin diken uçları
    for f in range(2):
        px = {}
        # Dikey çatlak hattı
        for y in range(H):
            cx = 7 + ((y // 3 + f) % 2)
            px[(cx, y)] = 'W' if f == 1 else 'L'
            px[(cx + 1, y)] = 'S' if f == 1 else 'H'
            if y % 4 == 1:
                px[(cx - 2, y)] = 'L' if f == 1 else 'S'
                px[(cx + 3, y)] = 'L' if f == 1 else 'S'
        frames.append({"Body": px})

    # idle (2): dikey döşenebilir kalın örgülü dikenli sarmaşık duvarı
    for f in range(2):
        raw = {}
        for y in range(H):
            # İki örgü dalı (sinüs dalgası, periyot 16 -> tam döşenebilir)
            a = (y / 16.0) * 2 * math.pi
            x1 = int(round(7.5 + 2.2 * math.sin(a + f * 0.4)))
            x2 = int(round(7.5 - 2.2 * math.sin(a + f * 0.4)))
            for cx in (x1, x2):
                raw[(cx - 1, y)] = 'S'
                raw[(cx, y)] = 'L'
                raw[(cx + 1, y)] = 'W' if cx == x1 else 'L'
            # Gövde iç dolgusu
            lo, hi = min(x1, x2), max(x1, x2)
            for x in range(lo, hi + 1):
                if (x, y) not in raw:
                    raw[(x, y)] = 'H'
            # Dışa çıkan keskin dikenler
            if y % 4 == (0 if f == 0 else 1):
                raw[(max(1, lo - 2), y)] = 'W'
                raw[(max(1, lo - 3), y)] = 'L'
            if y % 4 == (2 if f == 0 else 3):
                raw[(min(14, hi + 2), y)] = 'W'
                raw[(min(14, hi + 3), y)] = 'L'
        px = outlined(raw)
        # Üst/alt döşeme sınırında yatay kontur çizgisini temizle ki bloklar kesintisiz birleşsin
        for x in range(W):
            if px.get((x, 0)) == 'O' and (x, 1) in raw:
                px[(x, 0)] = raw[(x, 1)]
            if px.get((x, 15)) == 'O' and (x, 14) in raw:
                px[(x, 15)] = raw[(x, 14)]
        frames.append({"Body": {k: v for k, v in px.items() if 0 <= k[0] < W and 0 <= k[1] < H}})

    return W, H, frames, [("warn", 0, 1, 110), ("idle", 2, 3, 180)]


FX_LIST = [
    ("FxShockwave", build_shockwave),
    ("FxPunchCone", build_punch_cone),
    ("FxChessLine", build_chess_line),
    ("FxElectricTrail", build_electric_trail),
    ("FxAcidPool", build_acid_pool),
    ("FxSporeBall", build_spore_ball),
    ("FxVineWall", build_vine_wall),
]


def render_preview(out_path):
    scale = 3
    pad = 10
    rows_data = [(name, *fn()) for name, fn in FX_LIST]
    img_w = max(pad + len(fr) * (w * scale + pad) for _, w, _, fr, _ in rows_data)
    img_h = pad + sum(h * scale + pad for _, _, h, _, _ in rows_data)
    bg = (0x0B, 0x0B, 0x12)
    canvas = [[bg for _ in range(img_w)] for _ in range(img_h)]

    oy = pad
    for name, w, h, frames, _ in rows_data:
        for fi, fr in enumerate(frames):
            ox = pad + fi * (w * scale + pad)
            # Hafif çerçeve kutusu
            for x in range(ox - 1, ox + w * scale + 1):
                if 0 <= x < img_w:
                    if 0 <= oy - 1 < img_h: canvas[oy - 1][x] = (0x25, 0x2A, 0x40)
                    if 0 <= oy + h * scale < img_h: canvas[oy + h * scale][x] = (0x25, 0x2A, 0x40)
            for (x, y), c in fr["Body"].items():
                col = PAL[c]
                for sy in range(scale):
                    for sx in range(scale):
                        ix = ox + x * scale + sx
                        iy = oy + y * scale + sy
                        if 0 <= ix < img_w and 0 <= iy < img_h:
                            canvas[iy][ix] = col
        oy += h * scale + pad

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    png(out_path, img_w, img_h, [b"".join(bytes(p) for p in r) for r in canvas])
    print("preview saved:", out_path)


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--preview":
        render_preview(sys.argv[2])
        return
    for name, fn in FX_LIST:
        w, h, frames, tags = fn()
        write_aseprite(name, w, h, ["Body"], frames, tags)
        print(f"ok {name}: {w}x{h}, {len(frames)} frames, tags={[(t[0], t[2]-t[1]+1) for t in tags]}")


if __name__ == "__main__":
    main()
