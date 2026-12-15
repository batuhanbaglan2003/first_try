# Oyuncunun kalkan baloncuğu (GDD 0.31): 32x32, açık mavi tonlu beyaz çizilir, saydamlık oyunda verilir.
# Kareler: bekleme 2 (parıltı kayar), darbe 1, kırılma 3.
# Kullanım: python shield_gen.py [önizleme.png]
import math, sys
from common import write_aseprite, preview

S = 32
C = 15.5      # merkez
R = 14.5      # dış yarıçap

def bubble(phase):
    px = {}
    for y in range(S):
        for x in range(S):
            dx, dy = x - C, y - C
            d = math.hypot(dx, dy)
            if R - 1.0 <= d <= R:                       # ince kenar
                px[(x, y)] = 'W' if dy < 0 else 'L'
            elif d < R - 1.0:
                # altıgen desen: seyrek noktalar, kenara yakın daha sık (küre hissi)
                hx = (x + (y // 3) % 2 * 2) % 4 == 0 and y % 3 == 0
                if hx and d > R * 0.55:
                    px[(x, y)] = 'S'
    # parıltı: sol üstte kayan kısa yay
    for a in range(0, 50, 4):
        ang = math.radians(200 + a + phase * 12)
        rr = R - 3
        px[(int(C + math.cos(ang) * rr), int(C + math.sin(ang) * rr))] = 'W'
    px[(int(C - 5), int(C - 7))] = 'W'
    return px

def hit():
    px = bubble(0)
    for y in range(S):
        for x in range(S):
            d = math.hypot(x - C, y - C)
            if R - 3 <= d < R - 1:
                px[(x, y)] = 'L'
    return px

def shatter(k):
    """Kırılma: kenar parçalara ayrılıp dışa açılır, sonra söner."""
    px = {}
    push = k * 0.8 - 1.5
    for seg in range(12):
        a0 = seg * 30 + 4
        for a in range(a0, a0 + 18 - k * 4, 3):
            ang = math.radians(a)
            r = R - 1 + push - (0 if seg % 2 else 1)
            x, y = int(C + math.cos(ang) * r), int(C + math.sin(ang) * r)
            if 0 <= x < S and 0 <= y < S:
                px[(x, y)] = 'W' if k < 2 else 'S'
    return px

FRAMES = [bubble(0), bubble(1), hit(), shatter(0), shatter(1), shatter(2)]

def main():
    write_aseprite("Shield", S, S, ["Body"], [{"Body": f} for f in FRAMES],
                   [("idle", 0, 1, 300), ("hit", 2, 2, 100), ("break", 3, 5, 80)])
    pngs = [a for a in sys.argv[1:] if a.endswith('.png')]
    if pngs:
        preview(pngs[0], [(S, S, FRAMES)], scale=4)
    print("ok")

if __name__ == "__main__":
    main()
