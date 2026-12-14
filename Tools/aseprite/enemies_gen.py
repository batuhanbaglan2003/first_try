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

ENEMIES = [
    ("Runner", [runner_frame(i) for i in range(4)], [("walk", 0, 3, 120)]),
    ("Shooter", [shooter_frame(k) for k in ('idle0', 'idle1', 'fire')], [("idle", 0, 1, 400), ("fire", 2, 2, 100)]),
    ("Exploder", [exploder_frame(k) for k in ('walk0', 'walk1', 'swell0', 'swell1', 'swell2')], [("walk", 0, 1, 200), ("swell", 2, 4, 200)]),
    ("Dasher", [dasher_frame(k) for k in ('idle0', 'idle1', 'dash')], [("idle", 0, 1, 400), ("dash", 2, 2, 100)]),
]

def main():
    for name, frames, tags in ENEMIES:
        write_aseprite(name, W, H, ["Body"], [{"Body": f} for f in frames], tags)
    if len(sys.argv) > 1: preview(sys.argv[1], [(W, H, [f for _, fr, _ in ENEMIES for f in fr])], scale=6)
    print("ok", sum(len(f) for _, f, _ in ENEMIES), "frames")

if __name__ == "__main__":
    main()
