# İlk 4 düşmanın taslağı (GDD 14.5, aşama 2): 16x16, sağa bakar (sola giderken oyunda aynalanır).
# Beyaz ve gri çizilir, rengi oyunda düşmanın renginden gelir. Her düşman ayrı dosya, tek katman "Body".
import sys
from common import part, shift, compose, ellipse, write_aseprite, preview

W = H = 16

def eyes(px, coords):
    for c in coords: px[c] = 'E'
    return px

# ---------- Koşucu: kısa bacaklı yuvarlak böcek, paytak koşar (yürüme 4) ----------
def runner_frame(step):
    bob = 1 if step in (1, 3) else 0
    body = ellipse(8.0, 8.0 + bob, 5.5, 4.2)
    eyes(body, [(10, 7 + bob), (10, 8 + bob), (12, 7 + bob), (12, 8 + bob)])
    antenna = {(10, 3 + bob): 'W', (10, 2 + bob): 'W', (13, 3 + bob): 'W', (13, 2 + bob): 'W'}
    legs = {
        0: [".....W..W..W....", "....W..W..W....."],
        1: [".....W..W..W....", ".....W..W..W...."],
        2: [".....W..W..W....", "......W..W..W..."],
        3: [".....W..W..W....", ".....W..W..W...."],
    }[step]
    # Bacak, anten ve gövde tek siluet: kontur aralarına girmez
    return compose(W, H, {**part(legs, 12 + bob), **antenna, **body})

# ---------- Nişancı: dik kutu gövde, ağzında küçük namlu (bekleme 2, ateş 1) ----------
SHOOTER = [
    ".....WWWWWW.....",
    "....WWWWWWWW....",
    "....WWWEWWEW....",
    "....WWWEWWEW....",
    "....WLWWWWWW....",
    "....WLWWWWWW....",
    "....WLWWWWWW....",
    "....WLLWWWWW....",
    "....WSLLLLLW....",
    "....SSSSSSSS....",
]
def shooter_frame(kind):
    squash = 1 if kind == 'idle1' else 0
    body = part(SHOOTER, 2 + squash)
    recoil = -1 if kind == 'fire' else 0
    body = shift(body, recoil, 0)
    barrel_len = 4 if kind == 'fire' else 3
    barrel = {(12 + recoil + i, 8 + squash + r): ('W' if r == 0 else 'S') for i in range(barrel_len) for r in range(2)}
    feet = part([".....WW..WW.....", ".....SS..SS....."], 12)
    parts = [{**feet, **body}, barrel]
    if kind == 'fire':
        parts.append({(15, 7 + squash): 'W', (15, 10 + squash): 'W'})  # namlu ağzında kıvılcım
    return compose(W, H, *parts)

# ---------- Patlayan: tepesinde fitil olan şişkin balon (yürüme 2, şişme 3) ----------
def exploder_frame(kind):
    swell = {'walk0': 0, 'walk1': 0, 'swell0': 0.6, 'swell1': 1.2, 'swell2': 1.8}[kind]
    bob = 1 if kind == 'walk1' else 0
    cy = 9.0 + bob
    body = ellipse(8.0, cy, 5.0 + swell, 4.5 + swell)
    ey = int(cy) - 1
    if kind.startswith('swell') and kind != 'swell0':
        eyes(body, [(9, ey), (12, ey)])  # sıkılmış gözler
        body[(10, ey + 2)] = 'E'; body[(11, ey + 2)] = 'E'
    else:
        eyes(body, [(9, ey), (9, ey + 1), (12, ey), (12, ey + 1)])
    top = int(cy - 4.5 - swell)
    fuse = {(9, top - 1): 'S', (10, top - 2): 'S'}
    spark = {(10, top - 3): 'W', (11, top - 3): 'W', (10, top - 4): 'W'} if kind != 'swell2' else \
            {(10, top - 3): 'W', (11, top - 3): 'W', (12, top - 3): 'W', (11, top - 4): 'W', (11, top - 2): 'W'}
    parts = [body, fuse, spark]
    if kind.startswith('walk'):
        feet = [".....W....W.....", ".....W....W....."] if kind == 'walk0' else ["......W..W......", "......W..W......"]
        parts[0] = {**part(feet, int(cy + 4.5)), **body}
    return compose(W, H, *parts)

# ---------- Atılan: ok başı biçimli, öne eğik sivri gövde (bekleme 2, atılma 1) ----------
DASHER = [
    "...WW...........",
    "...WWWW.........",
    "...WLWWWW.......",
    "....WLWWWWW.....",
    "....WLWWWEWWW...",
    "....WLWWWEWWWW..",
    "....WLWWWWWW....",
    "...WLWWWWW......",
    "...WSWWW........",
    "...SS...........",
]
def dasher_frame(kind):
    if kind == 'dash':
        body = part(DASHER, 3, 1)
        streaks = {(0, 7): 'S', (1, 7): 'S', (0, 9): 'S', (1, 10): 'S', (2, 10): 'S'}  # hız çizgileri
        return compose(W, H, body, streaks)
    return compose(W, H, part(DASHER, 3 + (1 if kind == 'idle1' else 0)))


# ================= Aşama 3: kalan düşmanlar =================

def legs2(step, a, b, top):
    """İki bacak: step 0'da a, 1'de b konumunda (x listeleri)."""
    xs = a if step == 0 else b
    return {(x, top + r): ('W' if r == 0 else 'S') for x in xs for r in range(2)}

# Bölünen: ortasında çatlak olan jöle (yürüme 2: yayılıp toplanır)
def splitter_frame(step):
    rx, ry, cy = (6.0, 4.6, 10.0) if step == 0 else (6.6, 4.0, 10.5)
    body = ellipse(8.0, cy, rx, ry)
    top = int(cy - ry)
    for x, y in ((8, top + 1), (8, top + 2), (7, top + 3), (8, top + 4)): body[(x, y)] = 'E'  # çatlak
    body[(5, top + 2)] = 'W'; body[(4, top + 3)] = 'W'  # jöle parlaması
    ey = int(cy)
    eyes(body, [(10, ey), (10, ey - 1), (12, ey), (12, ey - 1)])
    return compose(W, H, body)

# Sürü: minik kanat çırpan sinek (8x8, uçma 2)
def swarm_frame(step):
    body = ellipse(4.0, 4.6, 2.4, 1.9)
    body[(5, 4)] = 'E'
    wings = {(2, 1): 'L', (3, 1): 'L', (3, 2): 'L', (5, 1): 'L', (4, 2): 'L'} if step == 0 else \
            {(0, 3): 'L', (1, 3): 'L', (1, 2): 'L', (7, 3): 'L'}
    return compose(8, 8, {**wings, **body})

# Kalkanlı: küçük şövalye kutusu, miğferde göz yarığı (yürüme 2; kalkan kodda)
KNIGHT = [
    "......WW........",
    ".....WWWW.......",
    "....WWWWWWWW....",
    "....WLWWWWWW....",
    "....WLEEEEEW....",
    "....WLWWWWWW....",
    "....WLWWWWWW....",
    "....WLLWWWWW....",
    "....WSLLLLLW....",
    "....SSSSSSSS....",
]
def shielder_frame(step):
    bob = step
    body = part(KNIGHT, 2 + bob)
    legs = legs2(step, [5, 6, 9, 10], [4, 5, 10, 11], 12)
    return compose(W, H, {**legs, **body})

# Çağıran: tüplü TV kafalı (bekleme 2, çağırma 2: ekran karlanır, sonra Koşucu "yayınlar")
def summoner_frame(kind):
    ears = {(4, 1): 'W', (5, 2): 'W', (6, 3): 'W', (10, 1): 'W', (9, 2): 'W', (8, 3): 'W'}
    if kind == 'idle1': ears = {(3, 2): 'W', (4, 2): 'W', (5, 3): 'W', (6, 3): 'W', (11, 1): 'W', (10, 2): 'W', (9, 3): 'W'}
    box = part([
        "..WWWWWWWWWWW...",
        "..WLLLLLLLLLW...",
        "..WL.......LWW..",
        "..WL.......LW...",
        "..WL.......LWW..",
        "..WLLLLLLLLLW...",
        "..WWWWWWWWWWW...",
        "..SSSSSSSSSSS...",
    ], 4)
    for y in range(6, 9):
        for x in range(4, 11):
            box[(x, y)] = 'E'
    if kind.startswith('idle'):
        box[(6, 7)] = 'W'; box[(9, 7)] = 'W'  # ekrandaki gözler
    elif kind == 'call0':
        for y in range(6, 9):
            for x in range(4, 11):
                if (x * 3 + y * 5) % 4 == 0: box[(x, y)] = 'L'  # kar
                elif (x + y) % 3 == 0: box[(x, y)] = 'W'
    else:
        for (x, y) in [(6, 7), (7, 6), (8, 6), (9, 7), (7, 7), (8, 7), (6, 8), (9, 8)]: box[(x, y)] = 'W'  # minik böcek
    legs = {(4, 12): 'W', (10, 12): 'W', (4, 13): 'S', (10, 13): 'S'}
    return compose(W, H, {**legs, **ears, **box})

# Bukalemun: kıvrık kuyruklu kertenkele (yürüme 2)
LIZARD = [
    ".WW.......WWW...",
    "W..W.....WWWEW..",
    "W.WW..WWWWWWWWW.",
    ".WWWWWWLWWLWWW..",
    "....WLLLLLLLW...",
    ".....SSSSSSS....",
]
def chameleon_frame(step):
    body = part(LIZARD, 5)
    legs = legs2(step, [5, 10], [6, 11], 11)
    return compose(W, H, {**legs, **body})

# Yörüngeci: antenli, güneş panelli küçük uydu (uçma 2: paneller eğilir)
def orbiter_frame(step):
    core = part([
        ".......W........",
        "......W.........",
        ".......WW.......",
        "......WWWW......",
        ".....WWWEWW.....",
        "....WWWWWWWW....",
        ".....WWWWWW.....",
        ".......WW.......",
    ], 3)
    pl = 7 if step == 0 else 6
    pr = 7 if step == 0 else 8
    panels = {}
    for dy in range(3):
        for dx in range(3):
            panels[(1 + dx, pl + dy)] = 'S' if (dx == 1 and dy == 1) else 'L'
            panels[(12 + dx, pr + dy)] = 'S' if (dx == 1 and dy == 1) else 'L'
    return compose(W, H, {**panels, **core})

# Prizma: üçgen kristal, ortasında göz (dönme 4: yüzey parlaması kayar)
def prism_frame(step):
    px = {}
    for y in range(2, 14):
        half = (y - 2) * 0.55 + 0.5
        for x in range(16):
            if abs(x + 0.5 - 8) <= half:
                px[(x, y)] = 'W'
    shine = [4, 6, 9, 11][step]
    for (x, y) in list(px):
        if x == shine or x == shine + 1 and y > 8: px[(x, y)] = 'L'
        if y == 13: px[(x, y)] = 'S'
    px[(7, 9)] = 'E'; px[(8, 9)] = 'E'; px[(7, 10)] = 'E'; px[(8, 10)] = 'E'
    px[(8, 9)] = 'W'  # gözde parıltı
    return compose(W, H, px)

# Renk Kalkancısı: şemsiye gibi kubbe başlıklı kısa yaratık (yürüme 2)
def warden_frame(step):
    dome = part([
        ".....WWWWWW.....",
        "...WWWWWWWWWW...",
        "..WWLLWWWWLLWW..",
        ".WWWWWWWWWWWWWW.",
        ".SWSWSWSWSWSWSW.",
    ], 2 + step)
    body = part([
        "......WWWW......",
        ".....WWEWEW.....",
        ".....WWWWWW.....",
        ".....LWWWWL.....",
    ], 7 + step)
    legs = legs2(step, [6, 9], [7, 10], 11 + step)
    return compose(W, H, {**legs, **body, **dome})

# Mayıncı: kabuklu kaplumbağa (yürüme 2; mayın kodda)
SHELL = [
    "....WWWWWW......",
    "...WLWWLWWW.....",
    "..WLWWLWWLWW....",
    "..WWLLWWLLWW.WW.",
    "..WWWWWWWWWWWWE.",
    "..SSSSSSSSSSSS..",
]
def miner_frame(step):
    body = part(SHELL, 5)
    legs = legs2(step, [3, 4, 10, 11], [4, 5, 11, 12], 11)
    return compose(W, H, {**legs, **body})

# Işınlanan: alt kısmı piksel piksel dağılmış hayalet (süzülme 2, kaybolma 3)
GHOST = [
    ".....WWWWW......",
    "....WWWWWWW.....",
    "...WLWWWWWWW....",
    "...WLWWEWWEW....",
    "...WLWWEWWEW....",
    "...WLWWWWWWW....",
    "...WLWWWWWWW....",
    "...WWWWWWWWW....",
]
def blinker_frame(kind):
    bob = 1 if kind == 'float1' else 0
    body = part(GHOST, 2 + bob)
    tail = [(3, 10), (5, 10), (6, 10), (8, 10), (9, 10), (11, 10), (4, 11), (7, 11), (10, 11), (6, 12), (11, 12)] if kind != 'float1' else \
           [(4, 10), (5, 10), (7, 10), (8, 10), (10, 10), (11, 10), (3, 11), (6, 11), (9, 11), (5, 12), (10, 12)]
    for (x, y) in tail: body[(x, y + bob)] = 'W' if y == 10 else 'L'
    if kind.startswith('fade'):
        k = int(kind[-1]) + 1  # 1..3: giderek daha çok piksel dağılır
        body = {(x, y): c for (x, y), c in body.items() if ((x * 37 + y * 91 + x * y * 7) % 13) >= k * 3 + (12 - y) // 3}
    return compose(W, H, body)

STAGE3 = [
    ("Splitter", [splitter_frame(i) for i in range(2)], [("walk", 0, 1, 250)]),
    ("Swarm", [swarm_frame(i) for i in range(2)], [("fly", 0, 1, 80)]),
    ("Shielder", [shielder_frame(i) for i in range(2)], [("walk", 0, 1, 300)]),
    ("Summoner", [summoner_frame(k) for k in ('idle0', 'idle1', 'call0', 'call1')], [("idle", 0, 1, 400), ("call", 2, 3, 250)]),
    ("Chameleon", [chameleon_frame(i) for i in range(2)], [("walk", 0, 1, 200)]),
    ("Orbiter", [orbiter_frame(i) for i in range(2)], [("fly", 0, 1, 250)]),
    ("Prism", [prism_frame(i) for i in range(4)], [("spin", 0, 3, 150)]),
    ("ColorWarden", [warden_frame(i) for i in range(2)], [("walk", 0, 1, 300)]),
    ("Miner", [miner_frame(i) for i in range(2)], [("walk", 0, 1, 250)]),
    ("Blinker", [blinker_frame(k) for k in ('float0', 'float1', 'fade0', 'fade1', 'fade2')], [("float", 0, 1, 400), ("fade", 2, 4, 200)]),
]

ENEMIES = [
    ("Runner", [runner_frame(i) for i in range(4)], [("walk", 0, 3, 120)]),
    ("Shooter", [shooter_frame(k) for k in ('idle0', 'idle1', 'fire')], [("idle", 0, 1, 400), ("fire", 2, 2, 100)]),
    ("Exploder", [exploder_frame(k) for k in ('walk0', 'walk1', 'swell0', 'swell1', 'swell2')], [("walk", 0, 1, 200), ("swell", 2, 4, 200)]),
    ("Dasher", [dasher_frame(k) for k in ('idle0', 'idle1', 'dash')], [("idle", 0, 1, 400), ("dash", 2, 2, 100)]),
]

def main():
    # Kullanıcının düzelttiği dosyanın üstüne yazılmaz (GDD 14.4): sadece adı verilenler ya da hepsi (--all)
    only = [a for a in sys.argv[1:] if not a.endswith('.png')]
    for name, frames, tags in ENEMIES + STAGE3:
        if only and name not in only and '--all' not in only: continue
        size = 8 if name == "Swarm" else W
        write_aseprite(name, size, size, ["Body"], [{"Body": f} for f in frames], tags)
    pngs = [a for a in sys.argv[1:] if a.endswith('.png')]
    if pngs:
        sheets = [(W, H, [f for _, fr, _ in ENEMIES for f in fr])]
        sheets += [(W, H, [f for n, fr, _ in STAGE3 if n != "Swarm" for f in fr])]
        sheets += [(8, 8, [f for n, fr, _ in STAGE3 if n == "Swarm" for f in fr])]
        preview(pngs[0], sheets, scale=6)
    print("ok")

if __name__ == "__main__":
    main()
