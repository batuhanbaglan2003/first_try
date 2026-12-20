# Görev I (Bölüm 4): 13 Silah Mermisi ve Vuruş Efektleri (Seçenek 1: Parlak Neon Çekirdek)
# 26 yeni .aseprite dosyası, katman: Body, beyaz/açık gri (rengi oyun verir), yarı saydam piksel yok.
# Mermiler sağa bakar (BeamLaser yatay döşenebilir).
# Kullanım:
#   python Tools/aseprite/task_i_bullets.py --preview
#   python Tools/aseprite/export.py task_i_bullets.py
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import write_aseprite
import enemies2_gen as e2

rect = e2.rect
disc = e2.disc
poly = e2.poly
put = e2.put


def _clamp(px, w, h):
    return {(x, y): c for (x, y), c in px.items() if 0 <= x < w and 0 <= y < h}


# ============================================================================
# MERMİLER (13 dosya, sağa bakar, Seçenek 1: Parlak Neon Çekirdek)
# ============================================================================
def bullet_single(f):
    # 6x3, fly(2)
    px = {}
    rect(px, 1, 1, 5, 1, 'W')
    put(px, [(0, 1), (2, 0), (3, 0), (4, 0), (2, 2), (3, 2), (4, 2)], 'L')
    if f == 1:
        put(px, [(0, 1), (5, 0), (5, 2)], 'S')
    return _clamp(px, 6, 3)


def bullet_triple(f):
    # 6x3, fly(2): keskin ok/kama
    px = {}
    put(px, [(0, 0), (0, 2), (1, 0), (1, 2), (2, 0), (2, 2), (3, 0), (3, 2)], 'L')
    rect(px, 1, 1, 5, 1, 'W')
    if f == 1:
        put(px, [(4, 0), (4, 2), (0, 1)], 'S')
    return _clamp(px, 6, 3)


def bullet_auto(f):
    # 6x3, fly(2): ince hızlı tracer
    px = {}
    rect(px, 0, 1, 5, 1, 'W')
    put(px, [(0, 1), (1, 1)], 'L' if f == 0 else 'S')
    put(px, [(4, 0), (4, 2)], 'L')
    return _clamp(px, 6, 3)


def bullet_sniper(f):
    # 12x2, fly(2): uzun delici iğne
    px = {}
    rect(px, 0, 0, 11, 1, 'L')
    rect(px, 3, 0, 11, 0, 'W')
    rect(px, 6, 1, 10, 1, 'W')
    if f == 1:
        put(px, [(0, 0), (1, 1), (11, 1)], 'S')
    return _clamp(px, 12, 2)


def bullet_shotgun(f):
    # 5x5, fly(2): iri parlak saçma
    px = {}
    disc(px, 2.5, 2.5, 2.2, 'L')
    rect(px, 1, 1, 3, 3, 'W')
    if f == 1:
        put(px, [(0, 2), (4, 2), (2, 0), (2, 4)], 'W')
    return _clamp(px, 5, 5)


def bullet_ice(f):
    # 6x3, fly(2): buz kristali
    px = {}
    put(px, [(0, 1), (1, 0), (1, 2), (2, 0), (2, 2), (3, 0), (3, 2), (4, 1), (5, 1)], 'L')
    rect(px, 1, 1, 4, 1, 'W')
    if f == 1:
        put(px, [(2, 0), (3, 2), (5, 1)], 'W')
    return _clamp(px, 6, 3)


def bullet_flame(f):
    # 8x8, fly(4): büyüyüp sönen alev
    px = {}
    r = [2.2, 3.2, 3.6, 2.4][f]
    disc(px, 4.0, 4.0, r, 'L' if f < 3 else 'S')
    if f < 3:
        disc(px, 4.5, 4.0, max(1.0, r - 1.3), 'W')
    put(px, [(1, 3 + (f % 2)), (0, 4)], 'S')
    if f == 2:
        put(px, [(2, 1), (2, 6)], 'L')
    return _clamp(px, 8, 8)


def bullet_lightning(f):
    # 12x4, fly(3): titreşen ark parçası
    px = {}
    ys = [
        [2, 2, 1, 1, 2, 2, 3, 2, 1, 1, 2, 2],
        [1, 2, 2, 3, 2, 1, 1, 2, 2, 3, 2, 1],
        [2, 1, 1, 2, 3, 2, 2, 1, 2, 2, 1, 2],
    ][f]
    for x, y in enumerate(ys):
        px[(x, y)] = 'W'
        if y > 0:
            px[(x, y - 1)] = 'L'
    return _clamp(px, 12, 4)


def bullet_boomerang(f):
    # 8x8, spin(4)
    px = {}
    shapes = [
        [(1, 1), (2, 1), (3, 1), (4, 2), (5, 3), (5, 4), (4, 5), (3, 6), (2, 6)],
        [(6, 1), (6, 2), (6, 3), (5, 4), (4, 5), (3, 5), (2, 4), (1, 3), (1, 2)],
        [(6, 6), (5, 6), (4, 6), (3, 5), (2, 4), (2, 3), (3, 2), (4, 1), (5, 1)],
        [(1, 6), (1, 5), (1, 4), (2, 3), (3, 2), (4, 2), (5, 3), (6, 4), (6, 5)],
    ][f]
    for i, p in enumerate(shapes):
        px[p] = 'W' if i in (3, 4, 5) else 'L'
    return _clamp(px, 8, 8)


def bullet_bomb(f):
    # 6x6, fly(2)
    px = {}
    disc(px, 3.0, 3.0, 2.5, 'L')
    rect(px, 2, 2, 3, 3, 'W')
    if f == 1:
        put(px, [(5, 1), (4, 0)], 'W')
    else:
        put(px, [(4, 0)], 'L')
    return _clamp(px, 6, 6)


def bullet_rocket(f):
    # 8x4, fly(2): egzoz alevi
    px = {}
    rect(px, 2, 1, 6, 2, 'W')
    put(px, [(7, 1), (7, 2)], 'W')
    put(px, [(2, 0), (3, 0), (2, 3), (3, 3)], 'S')
    if f == 0:
        put(px, [(0, 1), (1, 1), (1, 2)], 'W')
    else:
        put(px, [(0, 2), (1, 1), (1, 2), (0, 1)], 'L')
    return _clamp(px, 8, 4)


def bullet_mines(f):
    # 8x8, idle(2): yanıp sönen ışık
    px = {}
    rect(px, 1, 2, 6, 5, 'L')
    rect(px, 2, 1, 5, 6, 'L')
    rect(px, 2, 2, 5, 5, 'S')
    rect(px, 3, 3, 4, 4, 'W' if f == 1 else 'E')
    if f == 1:
        put(px, [(3, 1), (4, 1), (3, 6), (4, 6)], 'W')
    return _clamp(px, 8, 8)


def beam_laser(f):
    # 16x6, flow(3), yatay döşenebilir
    px = {}
    rect(px, 0, 1, 15, 4, 'L')
    rect(px, 0, 2, 15, 3, 'W')
    off = f * 5
    for x in range(16):
        if (x + off) % 8 < 2:
            px[(x, 0)] = 'L'
            px[(x, 5)] = 'L'
        if (x + off + 3) % 8 == 0:
            px[(x, 1)] = 'W'
            px[(x, 4)] = 'W'
    return _clamp(px, 16, 6)


# ============================================================================
# VURUŞ EFEKTLERİ (13 dosya, Seçenek 1: Parlak Neon Çekirdek)
# ============================================================================
def hit_single(f):
    # 12x12, play(3)
    px = {}
    if f == 0:
        disc(px, 6, 6, 3.0, 'L'); disc(px, 6, 6, 1.8, 'W')
    elif f == 1:
        for d in range(1, 5):
            for ox, oy in ((d, 0), (-d, 0), (0, d), (0, -d)):
                px[(6 + ox, 6 + oy)] = 'W' if d <= 2 else 'L'
        for ox, oy in ((3, 3), (-3, 3), (3, -3), (-3, -3)):
            px[(6 + ox, 6 + oy)] = 'L'
    else:
        for ox, oy in ((5, 0), (-5, 0), (0, 5), (0, -5), (4, 4), (-4, -4), (4, -4), (-4, 4)):
            px[(6 + ox, 6 + oy)] = 'S'
    return _clamp(px, 12, 12)


def hit_triple(f):
    # 12x12, play(3): 3'lü açılı kıvılcım yıldızı
    px = {}
    if f == 0:
        disc(px, 6, 6, 2.8, 'L'); disc(px, 6, 6, 1.6, 'W')
        put(px, [(3, 3), (9, 3), (6, 10)], 'W')
    elif f == 1:
        for p in [(6, 6), (5, 5), (4, 4), (3, 3), (7, 5), (8, 4), (9, 3), (6, 7), (6, 8), (6, 9), (6, 10)]:
            px[p] = 'W' if math.hypot(p[0] - 6, p[1] - 6) < 3 else 'L'
        put(px, [(2, 6), (10, 6)], 'L')
    else:
        for p in [(2, 2), (10, 2), (6, 11), (1, 7), (11, 7)]:
            px[p] = 'S'
    return _clamp(px, 12, 12)


def hit_auto(f):
    # 8x8, play(2)
    px = {}
    if f == 0:
        rect(px, 3, 3, 4, 4, 'W')
        for p in [(2, 3), (5, 3), (3, 2), (3, 5)]:
            px[p] = 'L'
    else:
        for p in [(1, 2), (6, 1), (6, 6), (2, 6)]:
            px[p] = 'L'
    return _clamp(px, 8, 8)


def hit_sniper(f):
    # 16x16, play(4): delip geçen çizgi
    px = {}
    if f == 0:
        rect(px, 1, 7, 14, 8, 'W')
        rect(px, 6, 4, 9, 11, 'L')
        rect(px, 7, 6, 8, 9, 'W')
    elif f == 1:
        rect(px, 0, 7, 15, 8, 'L')
        rect(px, 2, 7, 13, 7, 'W')
        for d in (3, 5):
            put(px, [(8, 7 - d), (8, 8 + d)], 'W' if d == 3 else 'L')
    elif f == 2:
        for x in range(1, 15, 2):
            px[(x, 7)] = 'L'
        put(px, [(8, 2), (8, 13), (5, 5), (11, 10)], 'S')
    else:
        put(px, [(2, 7), (13, 7), (8, 1), (8, 14)], 'S')
    return _clamp(px, 16, 16)


def hit_shotgun(f):
    # 12x12, play(3): geniş saçma darbe halkası
    px = {}
    if f == 0:
        disc(px, 6, 6, 3.6, 'L'); disc(px, 6, 6, 2.2, 'W')
    elif f == 1:
        for y in range(12):
            for x in range(12):
                d = math.hypot(x + 0.5 - 6, y + 0.5 - 6)
                if 3.2 <= d <= 4.8:
                    px[(x, y)] = 'W' if (x + y) % 2 == 0 else 'L'
        put(px, [(5, 5), (6, 6)], 'W')
    else:
        for p in [(1, 4), (10, 4), (4, 1), (8, 10), (2, 9), (9, 2)]:
            px[p] = 'S'
    return _clamp(px, 12, 12)


def hit_ice(f):
    # 16x16, play(4): kırılan buz
    px = {}
    if f == 0:
        poly(px, [(8, 2), (13, 8), (8, 13), (3, 8)], 'L')
        poly(px, [(8, 4), (11, 8), (8, 11), (5, 8)], 'W')
    elif f == 1:
        for ox, oy in [(-3, -3), (3, -3), (-3, 3), (3, 3)]:
            rect(px, 7 + ox, 7 + oy, 8 + ox, 8 + oy, 'W')
            px[(8 + ox + (1 if ox > 0 else -1), 8 + oy)] = 'L'
    elif f == 2:
        for ox, oy in [(-5, -4), (5, -5), (-5, 5), (5, 4), (0, -6), (0, 6)]:
            px[(7 + ox, 7 + oy)] = 'W'; px[(8 + ox, 7 + oy)] = 'L'
    else:
        for p in [(2, 3), (13, 2), (3, 13), (13, 12)]:
            px[p] = 'S'
    return _clamp(px, 16, 16)


def hit_flame(f):
    # 12x12, play(3): kıvılcım
    px = {}
    if f == 0:
        disc(px, 6, 6, 2.5, 'W')
        for p in [(3, 4), (9, 3), (8, 9), (3, 9)]:
            px[p] = 'L'
    elif f == 1:
        for p in [(2, 3), (3, 3), (9, 2), (10, 3), (9, 9), (2, 8), (6, 1), (6, 10)]:
            px[p] = 'W' if (p[0] + p[1]) % 2 == 0 else 'L'
    else:
        for p in [(1, 2), (10, 2), (10, 10), (2, 10), (6, 11)]:
            px[p] = 'S'
    return _clamp(px, 12, 12)


def hit_lightning(f):
    # 16x16, play(3): çakma
    px = {}
    if f == 0:
        disc(px, 8, 8, 2.5, 'W')
        for pts in [[(8, 8), (5, 4), (3, 2)], [(8, 8), (11, 5), (14, 3)],
                    [(8, 8), (5, 11), (2, 13)], [(8, 8), (12, 11), (14, 14)]]:
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                for t in range(5):
                    x = x0 + (x1 - x0) * t // 4
                    y = y0 + (y1 - y0) * t // 4
                    px[(x, y)] = 'W' if t < 3 else 'L'
    elif f == 1:
        for p in [(4, 3), (5, 4), (11, 3), (12, 4), (3, 12), (4, 11), (12, 12), (11, 11), (8, 2), (8, 13)]:
            px[p] = 'W' if (p[0] + p[1]) % 2 == 0 else 'L'
    else:
        for p in [(2, 2), (13, 3), (3, 13), (14, 13)]:
            px[p] = 'S'
    return _clamp(px, 16, 16)


def hit_boomerang(f):
    # 12x12, play(3): keskin eğik kesik/hilal vuruşu
    px = {}
    if f == 0:
        for i in range(-4, 5):
            px[(6 + i, 6 - i)] = 'W'
            px[(6 + i, 5 - i)] = 'L'
        disc(px, 6, 6, 1.8, 'W')
    elif f == 1:
        for p in [(2, 9), (3, 8), (8, 3), (9, 2), (3, 3), (8, 8)]:
            px[p] = 'W' if (p[0] + p[1]) % 2 == 0 else 'L'
    else:
        for p in [(1, 10), (10, 1), (2, 2), (9, 9)]:
            px[p] = 'S'
    return _clamp(px, 12, 12)


def hit_bomb(f):
    # 32x32, play(5): dairesel neon şok dalgası patlaması
    px = {}
    cx, cy = 16.0, 16.0
    if f == 0:
        disc(px, cx, cy, 7.0, 'L'); disc(px, cx, cy, 4.5, 'W')
    elif f == 1:
        disc(px, cx, cy, 12.0, 'L'); disc(px, cx, cy, 8.0, 'W')
    elif f == 2:
        for y in range(32):
            for x in range(32):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if 10.5 <= d <= 14.5:
                    px[(x, y)] = 'W' if d > 12.5 else 'L'
                elif 5.0 <= d <= 7.0 and (x + y) % 2 == 0:
                    px[(x, y)] = 'L'
    elif f == 3:
        for y in range(32):
            for x in range(32):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if 13.0 <= d <= 15.2 and ((x // 2 + y // 2) % 2 == 0):
                    px[(x, y)] = 'L'
    else:
        for ang in range(0, 360, 45):
            r = 14.0
            px[(int(cx + math.cos(math.radians(ang)) * r), int(cy + math.sin(math.radians(ang)) * r))] = 'S'
    return _clamp(px, 32, 32)


def hit_rocket(f):
    # 32x32, play(5): 8 kollu yıldızlı neon şok patlaması
    px = hit_bomb(f)
    cx, cy = 16, 16
    if f in (0, 1):
        reach = 11 if f == 0 else 15
        for d in range(5, reach):
            for ox, oy in ((d, 0), (-d, 0), (0, d), (0, -d)):
                px[(cx + ox, cy + oy)] = 'W'
    elif f == 2:
        for d in range(8, 15):
            for ox, oy in ((d, d), (-d, d), (d, -d), (-d, -d)):
                if 0 <= cx + ox < 32 and 0 <= cy + oy < 32:
                    px[(cx + ox, cy + oy)] = 'W' if d < 12 else 'L'
    return _clamp(px, 32, 32)


def hit_mines(f):
    # 32x32, play(5): keskin elmas şok halkası + saçılan kıvılcımlar
    px = {}
    cx, cy = 16, 16
    if f == 0:
        poly(px, [(16, 7), (25, 16), (16, 25), (7, 16)], 'L')
        disc(px, 16.0, 16.0, 5.2, 'W')
    elif f == 1:
        disc(px, 16.0, 16.0, 11.5, 'L')
        poly(px, [(16, 4), (28, 16), (16, 28), (4, 16)], 'W')
        disc(px, 16.0, 16.0, 7.5, 'W')
    elif f == 2:
        for y in range(32):
            for x in range(32):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if 10.0 <= d <= 14.2:
                    px[(x, y)] = 'W' if (x == 16 or y == 16 or abs(x - 16) == abs(y - 16)) else 'L'
    elif f == 3:
        for ang in range(0, 360, 30):
            r = 13.5
            x, y = int(cx + math.cos(math.radians(ang)) * r), int(cy + math.sin(math.radians(ang)) * r)
            px[(x, y)] = 'W' if ang % 60 == 0 else 'L'
    else:
        for ang in range(0, 360, 60):
            r = 14.5
            px[(int(cx + math.cos(math.radians(ang)) * r), int(cy + math.sin(math.radians(ang)) * r))] = 'S'
    return _clamp(px, 32, 32)


def hit_laser(f):
    # 12x12, play(3): yanık noktası
    px = {}
    if f == 0:
        disc(px, 6, 6, 3.2, 'L'); disc(px, 6, 6, 1.8, 'W')
    elif f == 1:
        for y in range(12):
            for x in range(12):
                d = math.hypot(x + 0.5 - 6, y + 0.5 - 6)
                if 2.2 <= d <= 3.6:
                    px[(x, y)] = 'W'
        px[(6, 6)] = 'W'
    else:
        for p in [(5, 5), (6, 5), (5, 6), (6, 6), (4, 6), (7, 5)]:
            px[p] = 'S'
    return _clamp(px, 12, 12)


SPECS = [
    ("BulletSingle",    6,  3, "fly",  2,  80, bullet_single),
    ("HitSingle",      12, 12, "play", 3,  60, hit_single),
    ("BulletTriple",    6,  3, "fly",  2,  80, bullet_triple),
    ("HitTriple",      12, 12, "play", 3,  60, hit_triple),
    ("BulletAuto",      6,  3, "fly",  2,  60, bullet_auto),
    ("HitAuto",         8,  8, "play", 2,  55, hit_auto),
    ("BulletSniper",   12,  2, "fly",  2,  70, bullet_sniper),
    ("HitSniper",      16, 16, "play", 4,  55, hit_sniper),
    ("BulletShotgun",   5,  5, "fly",  2,  80, bullet_shotgun),
    ("HitShotgun",     12, 12, "play", 3,  60, hit_shotgun),
    ("BulletIce",       6,  3, "fly",  2,  90, bullet_ice),
    ("HitIce",         16, 16, "play", 4,  65, hit_ice),
    ("BulletFlame",     8,  8, "fly",  4,  70, bullet_flame),
    ("HitFlame",       12, 12, "play", 3,  60, hit_flame),
    ("BulletLightning",12,  4, "fly",  3,  55, bullet_lightning),
    ("HitLightning",   16, 16, "play", 3,  55, hit_lightning),
    ("BulletBoomerang", 8,  8, "spin", 4,  60, bullet_boomerang),
    ("HitBoomerang",   12, 12, "play", 3,  60, hit_boomerang),
    ("BulletBomb",      6,  6, "fly",  2,  90, bullet_bomb),
    ("HitBomb",        32, 32, "play", 5,  60, hit_bomb),
    ("BulletRocket",    8,  4, "fly",  2,  70, bullet_rocket),
    ("HitRocket",      32, 32, "play", 5,  60, hit_rocket),
    ("BulletMines",     8,  8, "idle", 2, 260, bullet_mines),
    ("HitMines",       32, 32, "play", 5,  60, hit_mines),
    ("BeamLaser",      16,  6, "flow", 3,  65, beam_laser),
    ("HitLaser",       12, 12, "play", 3,  60, hit_laser),
]


def main():
    if "--preview" in sys.argv:
        for name, w, h, tag, count, ms, fn in SPECS:
            frs = [fn(i) for i in range(count)]
            print(f"{name:16s} {w:2d}x{h:<2d} L=['Body'] F={len(frs)} T=[('{tag}', {count})]")
        return

    for name, w, h, tag, count, ms, fn in SPECS:
        frs = [{"Body": fn(i)} for i in range(count)]
        out = write_aseprite(name, w, h, ["Body"], frs, [(tag, 0, count - 1, ms)])
        print(f"Exported {name:16s} ({w:2d}x{h:<2d}, {count} frames, tag='{tag}') -> {out}")


if __name__ == "__main__":
    main()
