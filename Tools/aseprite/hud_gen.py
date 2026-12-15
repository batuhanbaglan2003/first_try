# Arena arayüzünün çizimleri (GDD 0.36, 0.38). Gri tonlarda çizilir, renk oyunda verilir (kalp ve bar kırmızı, kalkan açık mavi, orb'lar kendi renginde).
#   HudHeart   16x16  kalp ikonu
#   HudTV      22x18  sol üstte küçük TV, ekranda çocuğun yüzü: normal, göz kırpma, vuruş, az can (2 kare)
#   HudBarFill 84x6   can dolgusu (tarama çizgili, 6 dilim); HudBarBack 86x8 zemin; HudBarNoise hasar karlanması
#   HudArmor   94x16  kalkan zırhı: iç kat, iç kat çatlak, dış kat, dış kat çatlak
#   HudShield  10x10  kare 0 dolu, kare 1 boş kalkan
#   OrbIcons    9x9   kare sırası renk sırası: kırmızı üçgen, mavi damla, sarı elmas, yeşil kare
# Kullanım: python hud_gen.py [önizleme.png]
import sys
from common import write_aseprite, preview, compose, part

def heart():
    rows = [
        "..XXX...XXX..",
        ".XXXXX.XXXXX.",
        "XXXXXXXXXXXXX",
        "XXXXXXXXXXXXX",
        "XXXXXXXXXXXXX",
        ".XXXXXXXXXXX.",
        "..XXXXXXXXX..",
        "...XXXXXXX...",
        "....XXXXX....",
        ".....XXX.....",
        "......X......",
    ]
    px = {}
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == 'X': px[(x + 1, y + 2)] = 'L'
    for (x, y) in list(px):
        if (x, y + 1) not in px or (x + 1, y) not in px and y > 5: px[(x, y)] = 'S'   # alt ve sağ alt kenar koyu
    for p in [(3, 3), (4, 3), (2, 4), (3, 4), (2, 5), (9, 3), (10, 3)]: px[p] = 'W'  # parıltı
    return compose(16, 16, px)

# ---------- 0.38: küçük TV ve zırhlı bar ----------
import random

TVW, TVH = 22, 18

def tv(state, seed=0):
    """Sol üstteki küçük CRT: ekranda çocuğun yüzü. state: normal, blink, hit, low"""
    rnd = random.Random(seed)
    px = {}
    for x in range(TVW):
        for y in range(2, TVH):
            edge = x in (0, TVW - 1) or y in (2, TVH - 1)
            px[(x, y)] = 'O' if edge else ('L' if y == 3 else 'H' if y == TVH - 2 else 'S')
    for (x, y) in [(0, 2), (TVW - 1, 2), (0, TVH - 1), (TVW - 1, TVH - 1)]: px.pop((x, y))
    for (x, y) in [(7, 0), (8, 1), (14, 0), (13, 1)]: px[(x, y)] = 'S'          # anten
    px[(19, 7)] = 'L'; px[(19, 9)] = 'L'; px[(19, 11)] = 'h'                     # düğmeler
    sx, sy, sw, sh = 3, 5, 14, 10
    for x in range(sx - 1, sx + sw + 1):
        for y in range(sy - 1, sy + sh + 1): px[(x, y)] = 'O'
    tear = {"hit": 2, "low": 1}.get(state, 0)
    for yy in range(sh):
        shift = tear if yy in (4, 5) else 0
        for xx in range(sw):
            fx = xx - shift
            c = 'E'
            if 4 <= fx <= 9 and 1 <= yy <= 8:
                c = 'W'                                                           # yüz
                if yy <= 2 or (fx in (4, 9) and yy <= 4): c = 'H'                 # saç
                if yy == 1 and fx in (5, 6): c = 'h'
                if yy == 5 and fx in (5, 8): c = 'E' if state != "blink" else 'L' # gözler
                if state == "blink" and yy == 5 and fx in (5, 8): c = 'S'
                if yy == 6 and fx in (4, 9): c = 'p'                              # yanak
                if yy == 7 and fx in (6, 7): c = 'S'                              # ağız
            if 2 <= fx <= 11 and yy == 9: c = 'H'                                 # omuzlar
            if state == "low" and rnd.random() < 0.42: c = rnd.choice('WLSE')
            if state == "hit" and rnd.random() < 0.25: c = rnd.choice('WWp')
            if c != 'E' or True: px[(sx + xx, sy + yy)] = c
    # camda hafif yansıma (her zaman)
    if state in ("normal", "blink"):
        px[(sx, sy)] = 'h'; px[(sx + 1, sy)] = 'h'; px[(sx, sy + 1)] = 'h'
    return px

BARW = 84

def bar_fill():
    rows = ['W', 'L', 'W', 'L', 'L', 'S']                                         # tarama çizgileri
    px = {(x, y): rows[y] for x in range(BARW) for y in range(6)}
    for t in range(1, 6):
        for y in range(6): px[(round(BARW * t / 6), y)] = 'O'                    # 6 dilim
    return px

def bar_back():
    px = {}
    for x in range(BARW + 2):
        for y in range(8):
            edge = x in (0, BARW + 1) or y in (0, 7)
            px[(x, y)] = 'O' if edge else ('H' if y % 2 else 'h')
    for t in range(1, 6):
        for y in range(1, 7): px[(1 + round(BARW * t / 6), y)] = 'O'
    return px

def bar_noise(seed):
    rnd = random.Random(seed)
    px = {(x, y): rnd.choice('WWLS') for x in range(BARW) for y in range(6) if rnd.random() < 0.7}
    px[(0, 0)] = px[(BARW - 1, 5)] = 'S'                                          # kırpılmasın: tam genişlik
    return px

# Zırh: barın etrafında kalkan başına bir kat çerçeve. Kanvas 94x16 (bar zemini ortada 86x8).
AW, AH = BARW + 10, 16

def armor(layer, crack, seed=0):
    rnd = random.Random(seed)
    d = 1 + layer * 2                                                             # zeminin dışından uzaklık
    x0, y0, x1, y1 = 4 - d, 4 - d, 4 + BARW + 1 + d, 4 + 7 + d
    px = {}
    pts = [(x, y0) for x in range(x0 + 1, x1)] + [(x, y1) for x in range(x0 + 1, x1)] + \
          [(x0, y) for y in range(y0 + 1, y1)] + [(x1, y) for y in range(y0 + 1, y1)]
    for (x, y) in pts:
        c = 'W' if (y == y0 or x == x0) else 'L'
        if crack:
            r = rnd.random()
            if r < 0.4: continue
            if r < 0.6: x += rnd.choice((-1, 1)); y += rnd.choice((-1, 0, 1))
            c = rnd.choice('WLS')
        px[(x, y)] = c
    if not crack:
        for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): px[(x, y)] = 'W'  # köşe perçinleri
        for x in range(x0 + 6, x1 - 4, 14): px[(x, y0)] = 'S'                     # zırh plakası çizgileri
    return px

def shield(full):
    rows = [
        "XXXXXXXX",
        "XXXXXXXX",
        "XXXXXXXX",
        "XXXXXXXX",
        ".XXXXXX.",
        ".XXXXXX.",
        "..XXXX..",
        "...XX...",
    ]
    px = {}
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == 'X': px[(x + 1, y + 1)] = 'L'
    if full:
        for (x, y) in list(px):
            if x >= 5: px[(x, y)] = 'S'                          # sağ yarı gölgede
        for y in range(2, 7): px[(4, y)] = 'W'                   # orta çizgi
        px[(2, 2)] = 'W'; px[(2, 3)] = 'W'
    else:
        px = {p: 'S' for p in px if any((p[0] + dx, p[1] + dy) not in px for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    return compose(10, 10, px)

ORB_SHAPES = [
    ("red", [  # Kırmızı üçgen
        ".........",
        "....W....",
        "...WWL...",
        "...WLL...",
        "..WWLLS..",
        "..WLLLS..",
        ".WWLLLLS.",
        ".SSSSSSS.",
        "........."]),
    ("blue", [  # Mavi damla
        ".........",
        "....W....",
        "...WWL...",
        "..WWLLS..",
        "..WLLLS..",
        ".WWLLLLS.",
        ".WLLLLSS.",
        "..SSSSS..",
        "........."]),
    ("yellow", [  # Sarı elmas
        ".........",
        "....W....",
        "...WWL...",
        "..WWLLS..",
        ".WWLLLLS.",
        "..WLLLS..",
        "...SLS...",
        "....S....",
        "........."]),
    ("green", [  # Yeşil kare
        ".........",
        ".WWWWWWW.",
        ".WWLLLLS.",
        ".WLLLLLS.",
        ".WLLLLLS.",
        ".WLLLLLS.",
        ".WLLLLSS.",
        ".SSSSSSS.",
        "........."]),
]

UPGRADE_SHAPES = [
    ("health", [
        "................",
        "................",
        "...WWW....WWW...",
        "..WWWWW..WWWWW..",
        ".WWLLWWWWWWWWWW.",
        ".WLLWWWWWWWWWWL.",
        ".WWWWWWWWWWWWLS.",
        ".WWWWWWWWWWWLLS.",
        "..WWWWWWWWWWLS..",
        "...WWWWWWWWLS...",
        "....WWWWWWLS....",
        ".....WWWWLS.....",
        "......WWLS......",
        ".......SS.......",
        "................",
        "................"]),
    ("speed", [
        "................",
        "................",
        "........WW......",
        "....WW..WWW.....",
        "....WWW..WWW....",
        "..WW.WWW..WWW...",
        ".....WWWW..WWW..",
        ".WWWWLLLLW.LLWW.",
        ".SSSSLLLLS.LLSS.",
        "..SS.SSSS..SSS..",
        "....SSS..SSS....",
        "....SS..SSS.....",
        "........SS......",
        "................",
        "................",
        "................"]),
    ("magnet", [
        "................",
        ".....W....W.....",
        "....W......W....",
        "................",
        "..WWW......WWW..",
        "..WLL......WLL..",
        "..SSS......SSS..",
        "..WWW......WWW..",
        "..WLL......LLW..",
        "..WLL......LLW..",
        "...WLL....LLS...",
        "...WWLL..LLSS...",
        "....WWLLLLSS....",
        ".....SSSSSS.....",
        "................",
        "................"]),
    ("dash", [
        "................",
        "................",
        ".........WWW....",
        "........WWLLW...",
        "........WWLLW...",
        "....WWWW.WWW....",
        "..WWLLLLWWWWW...",
        "....WWWWWWLLWW..",
        ".WWWWWWWWWWLLW..",
        "...SS..WWWWW....",
        "......WWLL......",
        "....WWLL..WW....",
        "...WLLS....WW...",
        "...SS......SS...",
        "................",
        "................"]),
    ("shield", [
        "................",
        "......WWWW......",
        "...WWWWWWWWWW...",
        "..WWLLWWWWLLWW..",
        "..WLLWWWWWLLSW..",
        "..WLLWWWWWLLSW..",
        "..WLLWWWWWLLSW..",
        "..WLLWWWWWLLSW..",
        "...WLLWWWLLSS...",
        "...WLLWWWLLSS...",
        "....WLLWLLSS....",
        ".....WLLLSS.....",
        "......WLSS......",
        ".......SS.......",
        "................",
        "................"]),
]

def orb(kind):
    return compose(9, 9, part(ORB_SHAPES[kind][1]))

def main():
    hrt = heart()
    sh = [shield(True), shield(False)]
    orbs = [orb(k) for k in range(4)]
    upgs = [compose(16, 16, part(rows)) for _, rows in UPGRADE_SHAPES]
    tvs = [tv("normal"), tv("blink"), tv("hit", 1), tv("low", 2), tv("low", 3)]
    armors = [armor(0, False), armor(0, True, 5), armor(1, False), armor(1, True, 6)]
    noise = [bar_noise(7), bar_noise(8)]
    write_aseprite("HudHeart", 16, 16, ["Body"], [{"Body": hrt}], [("idle", 0, 0, 100)])
    write_aseprite("HudShield", 10, 10, ["Body"], [{"Body": f} for f in sh], [("full", 0, 0, 100), ("empty", 1, 1, 100)])
    write_aseprite("OrbIcons", 9, 9, ["Body"], [{"Body": f} for f in orbs], [("red", 0, 0, 100), ("blue", 1, 1, 100), ("yellow", 2, 2, 100), ("green", 3, 3, 100)])
    write_aseprite("UpgradeIcons", 16, 16, ["Body"], [{"Body": f} for f in upgs], [(n, i, i, 100) for i, (n, _) in enumerate(UPGRADE_SHAPES)])
    write_aseprite("HudTV", TVW, TVH, ["Body"], [{"Body": f} for f in tvs], [("normal", 0, 0, 100), ("blink", 1, 1, 100), ("hit", 2, 2, 100), ("low", 3, 4, 120)])
    write_aseprite("HudBarFill", BARW, 6, ["Body"], [{"Body": bar_fill()}], [("idle", 0, 0, 100)])
    write_aseprite("HudBarBack", BARW + 2, 8, ["Body"], [{"Body": bar_back()}], [("idle", 0, 0, 100)])
    write_aseprite("HudBarNoise", BARW, 6, ["Body"], [{"Body": f} for f in noise], [("noise", 0, 1, 60)])
    write_aseprite("HudArmor", AW, AH, ["Body"], [{"Body": f} for f in armors], [("inner", 0, 0, 100), ("inner_crack", 1, 1, 100), ("outer", 2, 2, 100), ("outer_crack", 3, 3, 100)])
    pngs = [a for a in sys.argv[1:] if a.endswith('.png')]
    if pngs:
        def scene(k, layers, crack=False):
            img = {}
            img.update({(x + 4, y + 4): c for (x, y), c in bar_back().items()})
            img.update({(x + 5, y + 5): c for (x, y), c in bar_fill().items() if x < BARW * k})
            for n in range(layers): img.update(armor(n, crack and n == layers - 1, 9))
            return img
        preview(pngs[0], [(TVW, TVH, tvs), (AW, AH, [scene(1, 2), scene(0.6, 1, True), scene(0.2, 0)])], scale=5)
    print("ok")

if __name__ == "__main__":
    main()
