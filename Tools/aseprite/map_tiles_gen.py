# Görev E - Bölüm 4: 6 Harita Parçası (16x16, köşeli, neon, beyaz/açık gri).
# Kullanım:
#   python Tools/aseprite/map_tiles_gen.py                -> Assets/Art/Aseprite/*.aseprite üretir
#   python Tools/aseprite/map_tiles_gen.py --preview out.png -> sadece önizleme PNG üretir
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from common import PAL, write_aseprite, png

# Arka plan koyu çukur rengi (GDD 14.2: Arka plan 0x0B0B12)
PAL['B'] = (0x0B, 0x0B, 0x12)
PAL['D'] = (0x1C, 0x20, 0x33)  # Zemin koyusu

W, H = 16, 16


def put_rect(px, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < W and 0 <= y < H:
                px[(x, y)] = c


def draw_line(px, x0, y0, x1, y1, c):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        if 0 <= x < W and 0 <= y < H:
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


# 1. ColorBarrier (16x16): dalga renginde ışık duvarı karosu. idle (4: akan ışık)
def build_color_barrier():
    frames = []
    for f in range(4):
        px = {}
        # Koyu enerji tabanı
        put_rect(px, 0, 0, 15, 15, 'O')
        put_rect(px, 2, 0, 13, 15, 'H')
        # Yan neon raylar (dikey döşenebilir)
        for y in range(16):
            px[(0, y)] = 'O'
            px[(1, y)] = 'W' if (y + f) % 4 != 0 else 'L'
            px[(2, y)] = 'L' if (y + f) % 2 == 0 else 'S'
            px[(13, y)] = 'L' if (y + f) % 2 == 0 else 'S'
            px[(14, y)] = 'W' if (y + f) % 4 != 0 else 'L'
            px[(15, y)] = 'O'
        # Akan çapraz / yatay neon ışık bantları (yukarı akış)
        for y in range(16):
            for x in range(3, 13):
                # Simetrik V-akış + parlak merkez çekirdeği
                dist_c = abs(x - 7.5)
                phase = (y + int(dist_c) + f * 2) % 8
                if phase == 0:
                    px[(x, y)] = 'W'
                elif phase in (1, 7):
                    px[(x, y)] = 'L'
                elif phase == 2:
                    px[(x, y)] = 'S'
                elif x in (7, 8) and (y + f) % 2 == 0:
                    px[(x, y)] = 'L'
        frames.append({"Body": px})
    return frames, [("idle", 0, 3, 100)]


# 2. NeonGate (16x16): koridor kapısı karosu. open (1), warn (2), closed (2)
def build_neon_gate():
    def base_caps(lit):
        px = {}
        # Üst ve alt köşeli metalik-neon yayıcı başlıkları
        for y_top in (0, 13):
            put_rect(px, 0, y_top, 15, y_top + 2, 'O')
            put_rect(px, 1, y_top, 14, y_top + 2, 'H')
            # Köşe çıkıntıları
            for x in (1, 2, 13, 14):
                px[(x, y_top + 1)] = 'W' if lit else 'L'
            for x in range(4, 12):
                px[(x, y_top + 1)] = 'L' if lit else 'S'
        # İç kenar çizgisi
        for x in range(1, 15):
            px[(x, 2)] = 'W' if lit else 'S'
            px[(x, 13)] = 'W' if lit else 'S'
        return px

    # open (1): geçit açık, ortada silik kılavuz noktaları
    f_open = base_caps(False)
    for y in (5, 7, 8, 10):
        f_open[(7, y)] = 'H'
        f_open[(8, y)] = 'H'
    for x in (0, 15):
        for y in (3, 12):
            f_open[(x, y)] = 'S'

    # warn (2): kapanmadan önce yanıp sönen kesik lazer uyarısı
    f_warn = []
    for f in range(2):
        px = base_caps(f == 0)
        for y in range(3, 13):
            if (y + f) % 2 == 0:
                px[(7, y)] = 'W' if f == 0 else 'L'
                px[(8, y)] = 'W' if f == 0 else 'L'
                px[(6, y)] = 'S'
                px[(9, y)] = 'S'
            # Yan uyarı çentikleri
            if y in (4, 11):
                c = 'W' if f == 0 else 'S'
                px[(2, y)] = c; px[(3, y)] = c
                px[(12, y)] = c; px[(13, y)] = c
        f_warn.append(px)

    # closed (2): kalın çift neon lazer barı + parlayan enerji çekirdeği
    f_closed = []
    for f in range(2):
        px = base_caps(True)
        for y in range(3, 13):
            # Sol ve sağ ana lazer sütunları
            for cx in (4, 11):
                px[(cx - 1, y)] = 'S'
                px[(cx, y)] = 'W'
                px[(cx + 1, y)] = 'L' if (y + f) % 2 == 0 else 'S'
            # Orta enerji köprüsü
            for x in range(6, 10):
                if (y + f) % 3 == 0:
                    px[(x, y)] = 'L'
                else:
                    px[(x, y)] = 'H'
            # Dış kontur
            px[(2, y)] = 'O'
            px[(13, y)] = 'O'
        # Yatay güç halkaları
        for y in (6, 9):
            for x in range(3, 13):
                px[(x, y)] = 'W' if (y == 6 and f == 0) or (y == 9 and f == 1) else 'L'
        f_closed.append(px)

    frames = [{"Body": f_open}] + [{"Body": p} for p in f_warn] + [{"Body": p} for p in f_closed]
    tags = [("open", 0, 0, 150), ("warn", 1, 2, 110), ("closed", 3, 4, 100)]
    return frames, tags


# 3. SpeedLane (16x16): hız şeridi karosu, sağa bakan oklar. flow (4)
def build_speed_lane():
    frames = []
    # 8 piksellik periyotla iki ok (x mod 8) -> 4 karede her seferinde 2 piksel sağa akar
    for f in range(4):
        px = {}
        put_rect(px, 0, 0, 15, 15, 'D')
        # Üst ve alt neon ray kenarları
        for x in range(16):
            px[(x, 0)] = 'O'
            px[(x, 1)] = 'L' if (x - f * 2) % 4 != 0 else 'W'
            px[(x, 2)] = 'H'
            px[(x, 13)] = 'H'
            px[(x, 14)] = 'L' if (x - f * 2) % 4 != 0 else 'W'
            px[(x, 15)] = 'O'

        # Sağa bakan iki chevron oku (y=4..11, merkez y=7.5)
        for base_x in (f * 2, f * 2 + 8):
            for dy in range(-3, 4):
                y = 7 + dy if dy <= 0 else 8 + dy - 1  # simetrik 8 px yükseklik: y=4..11
                pass
            # Net 8 satırlık simetrik chevron: y=4..11
            offsets = [(4, 0), (5, 1), (6, 2), (7, 3), (8, 3), (9, 2), (10, 1), (11, 0)]
            for y, ox in offsets:
                for thick, col in ((0, 'S'), (1, 'L'), (2, 'W')):
                    x = (base_x + ox + thick) % 16
                    px[(x, y)] = col
        frames.append({"Body": px})
    return frames, [("flow", 0, 3, 85)]


# 4. SlidingBlock (16x16): kayan blok karosu. idle (1), warn (2)
def build_sliding_block():
    def make_block(mode):
        px = {}
        put_rect(px, 0, 0, 15, 15, 'O')
        put_rect(px, 1, 1, 14, 14, 'H')
        # Dış köşeli neon çerçeve
        top_c = 'W'
        bot_c = 'W' if mode == 1 else ('L' if mode == 2 else 'S')
        for i in range(1, 15):
            px[(i, 1)] = top_c
            px[(1, i)] = top_c
            px[(i, 14)] = bot_c
            px[(14, i)] = bot_c
        # İç çerçeve girintisi
        put_rect(px, 2, 2, 13, 13, 'O')
        put_rect(px, 3, 3, 12, 12, 'H')
        # Köşe perçinleri / destekleri
        for cx, cy in ((3, 3), (12, 3), (3, 12), (12, 12)):
            px[(cx, cy)] = 'W' if mode > 0 else 'L'
        # Çapraz kesik çizgiler (köşeli mekanik blok)
        for d in (4, 5):
            px[(d, d)] = 'S'; px[(15 - d, d)] = 'S'
            px[(d, 15 - d)] = 'S'; px[(15 - d, 15 - d)] = 'S'
        # Merkez çekirdek
        dx = 1 if mode == 2 else 0
        core_outer = 'W' if mode == 1 else ('L' if mode == 2 else 'L')
        core_inner = 'W' if mode > 0 else 'S'
        put_rect(px, 6 + dx, 6, 9 + dx, 9, core_outer)
        put_rect(px, 7 + dx, 7, 8 + dx, 8, core_inner)
        if mode == 1:
            # Parlama köşe vurguları
            for x in (4, 5, 10, 11):
                px[(x, 2)] = 'L'; px[(x, 13)] = 'L'
        return px

    frames = [{"Body": make_block(0)}, {"Body": make_block(1)}, {"Body": make_block(2)}]
    tags = [("idle", 0, 0, 150), ("warn", 1, 2, 95)]
    return frames, tags


# 5. ElectricFloor (16x16): elektrikli zemin karosu. off (1), warn (2), on (3: kıvılcımlı)
def build_electric_floor():
    def base_plate(node_c, trace_c):
        px = {}
        put_rect(px, 0, 0, 15, 15, 'D')
        # Dış ince karo çizgisi
        for i in range(16):
            px[(i, 0)] = 'O'; px[(0, i)] = 'O'
            px[(i, 15)] = 'O'; px[(15, i)] = 'O'
        # Devre yolları
        for i in range(3, 13):
            px[(i, 3)] = trace_c; px[(i, 12)] = trace_c
            px[(3, i)] = trace_c; px[(12, i)] = trace_c
        # Merkez bobin halkası
        put_rect(px, 6, 6, 9, 9, trace_c)
        put_rect(px, 7, 7, 8, 8, 'O')
        # 4 köşe elektrot düğümü
        for nx, ny in ((2, 2), (12, 2), (2, 12), (12, 12)):
            put_rect(px, nx, ny, nx + 1, ny + 1, node_c)
        return px

    f_off = base_plate('S', 'H')

    f_warn = []
    for f in range(2):
        px = base_plate('W' if f == 0 else 'L', 'L' if f == 0 else 'S')
        # Merkez bobin şarj oluyor
        put_rect(px, 7, 7, 8, 8, 'W' if f == 0 else 'S')
        # Köşelerden küçük kıvılcım çentikleri
        if f == 0:
            for x, y in ((4, 2), (2, 4), (11, 2), (13, 4), (4, 13), (2, 11), (11, 13), (13, 11)):
                px[(x, y)] = 'L'
        f_warn.append(px)

    # on (3): 3 farklı kırık yıldırım arkı deseni
    arcs = [
        [((2, 2), (6, 5), (9, 4), (13, 2)), ((2, 13), (5, 9), (10, 11), (13, 13)), ((7, 6), (8, 9))],
        [((2, 2), (4, 7), (3, 10), (2, 13)), ((13, 2), (11, 6), (12, 10), (13, 13)), ((5, 7), (10, 8))],
        [((2, 2), (7, 7), (13, 13)), ((13, 2), (9, 6), (6, 10), (2, 13))],
    ]
    f_on = []
    for seg_list in arcs:
        px = base_plate('W', 'S')
        put_rect(px, 7, 7, 8, 8, 'W')
        for pts in seg_list:
            # Önce 1 px L parıltı
            for a, b in zip(pts, pts[1:]):
                draw_line(px, a[0], min(15, a[1] + 1), b[0], min(15, b[1] + 1), 'L')
            # Üstüne keskin W ark çekirdeği
            for a, b in zip(pts, pts[1:]):
                draw_line(px, a[0], a[1], b[0], b[1], 'W')
        f_on.append(px)

    frames = [{"Body": f_off}] + [{"Body": p} for p in f_warn] + [{"Body": p} for p in f_on]
    tags = [("off", 0, 0, 150), ("warn", 1, 2, 100), ("on", 3, 5, 75)]
    return frames, tags


# 6. PitEdge (16x16): çukur kenarı. edge (1), corner_out (1), corner_in (1)
def build_pit_edge():
    # edge: üst kenar parlak neon çizgi, altı derin karanlık çukur
    f_edge = {}
    put_rect(f_edge, 0, 0, 15, 15, 'B')
    for x in range(16):
        f_edge[(x, 0)] = 'O'
        f_edge[(x, 1)] = 'W'
        f_edge[(x, 2)] = 'L'
        f_edge[(x, 3)] = 'S'
        f_edge[(x, 4)] = 'H'
        # Hafif derinlik düşüş çizgisi (çukurun aşağı indiğini hissettirir)
        if x % 4 == 1:
            f_edge[(x, 5)] = 'O'
            f_edge[(x, 6)] = 'O'

    # corner_out: dış köşe (üst ve sol kenar neon çizgi, sağ-alt karanlık çukur)
    f_out = {}
    put_rect(f_out, 0, 0, 15, 15, 'B')
    for y in range(16):
        for x in range(16):
            d = min(x, y)
            if d == 0:
                f_out[(x, y)] = 'O'
            elif d == 1:
                f_out[(x, y)] = 'W'
            elif d == 2:
                f_out[(x, y)] = 'L'
            elif d == 3:
                f_out[(x, y)] = 'S'
            elif d == 4:
                f_out[(x, y)] = 'H'
    # Köşe birleşiminde temiz parlak nokta
    f_out[(1, 1)] = 'W'; f_out[(2, 2)] = 'W'

    # corner_in: iç köşe (tüm karo karanlık çukur, sadece sol-üst köşede zemin ucu)
    f_in = {}
    put_rect(f_in, 0, 0, 15, 15, 'B')
    for y in range(6):
        for x in range(6):
            d = max(x, y)
            if d == 0:
                f_in[(x, y)] = 'O'
            elif d == 1:
                f_in[(x, y)] = 'W'
            elif d == 2:
                f_in[(x, y)] = 'L'
            elif d == 3:
                f_in[(x, y)] = 'S'
            elif d == 4:
                f_in[(x, y)] = 'H'
    f_in[(1, 1)] = 'W'

    frames = [{"Body": f_edge}, {"Body": f_out}, {"Body": f_in}]
    tags = [("edge", 0, 0, 150), ("corner_out", 1, 1, 150), ("corner_in", 2, 2, 150)]
    return frames, tags


TILES = [
    ("ColorBarrier", build_color_barrier),
    ("NeonGate", build_neon_gate),
    ("SpeedLane", build_speed_lane),
    ("SlidingBlock", build_sliding_block),
    ("ElectricFloor", build_electric_floor),
    ("PitEdge", build_pit_edge),
]


def render_preview(out_path):
    scale = 4
    pad = 8
    cols = max(len(fn()[0]) for _, fn in TILES)
    row_h = H * scale + pad
    img_w = pad + cols * (W * scale + pad) + W * scale + pad
    img_h = pad + len(TILES) * row_h
    bg = (0x0B, 0x0B, 0x12)
    canvas = [[bg for _ in range(img_w)] for _ in range(img_h)]
    tints = [
        (0xE4, 0x3B, 0x44),  # Kırmızı
        (0x3B, 0x7D, 0xDD),  # Mavi
        (0xF4, 0xC4, 0x30),  # Sarı
        (0x3F, 0xBF, 0x5F),  # Yeşil
        (0xF4, 0xC4, 0x30),  # Sarı
        (0x3B, 0x7D, 0xDD),  # Mavi
    ]

    def blit(px, ox, oy, tint=(255, 255, 255)):
        for (x, y), c in px.items():
            r, g, b = PAL[c]
            if c not in ('O', 'E', 'B', 'D'):
                r = r * tint[0] // 255
                g = g * tint[1] // 255
                b = b * tint[2] // 255
            col = (r, g, b)
            for sy in range(scale):
                for sx in range(scale):
                    ix = ox + x * scale + sx
                    iy = oy + y * scale + sy
                    if 0 <= ix < img_w and 0 <= iy < img_h:
                        canvas[iy][ix] = col

    for ri, (name, fn) in enumerate(TILES):
        frames, _ = fn()
        oy = pad + ri * row_h
        for fi, fr in enumerate(frames):
            ox = pad + fi * (W * scale + pad)
            blit(fr["Body"], ox, oy)
        ox = pad + cols * (W * scale + pad)
        blit(frames[-1]["Body"], ox, oy, tints[ri])

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    rows = [b"".join(bytes(p) for p in r) for r in canvas]
    png(out_path, img_w, img_h, rows)
    print("preview saved:", out_path)


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--preview":
        render_preview(sys.argv[2])
        return
    for name, fn in TILES:
        frames, tags = fn()
        write_aseprite(name, W, H, ["Body"], frames, tags)
        print(f"ok {name}: {W}x{H}, {len(frames)} frames, tags={[(t[0], t[2]-t[1]+1) for t in tags]}")


if __name__ == "__main__":
    main()
