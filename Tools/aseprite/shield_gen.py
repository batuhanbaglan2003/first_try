# Oyuncunun kalkanı (Görev E - Seçenek C: Kesik Neon): 32x32, ince kesik halka, içi tamamen boş.
# Etiketler ve kare sayıları korundu: idle (2), hit (1), break (3).
# Kullanım: python shield_gen.py [önizleme.png]
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import write_aseprite, preview

S = 32
C = 15.5
R = 13.8


def dashed_ring(phase):
    """İnce 1px kesik neon halka (içi tamamen boş)."""
    px = {}
    for seg in range(12):
        a0 = seg * 30 + phase * 15
        for step in range(16):  # 16 derecelik çizgi, 14 derecelik boşluk
            ang = math.radians(a0 + step)
            x = int(round(C + math.cos(ang) * R))
            y = int(round(C + math.sin(ang) * R))
            if 0 <= x < S and 0 <= y < S:
                # Her parçanın başı parlak W, ortası L, kuyruğu S
                px[(x, y)] = 'W' if step < 6 else ('L' if step < 12 else 'S')
    return px


def hit():
    """Darbe anı: halka parlak beyaz bütünleşir + 4 yönde kısa parıltı."""
    px = {}
    for deg in range(0, 360, 2):
        ang = math.radians(deg)
        x = int(round(C + math.cos(ang) * R))
        y = int(round(C + math.sin(ang) * R))
        if 0 <= x < S and 0 <= y < S:
            px[(x, y)] = 'W'
    for ox, oy in ((15, 0), (16, 0), (15, 31), (16, 31), (0, 15), (0, 16), (31, 15), (31, 16)):
        px[(ox, oy)] = 'L'
    return px


def shatter(k):
    """Kırılma (3 kare): kesik yaylar dışa açılıp kısalır ve söner."""
    px = {}
    r = R + 0.5 + k * 0.85
    span = 14 - k * 4
    col = 'W' if k == 0 else ('L' if k == 1 else 'S')
    for seg in range(12):
        a0 = seg * 30 + 6 + k * 5
        for step in range(0, max(2, span), 2):
            ang = math.radians(a0 + step)
            x = int(round(C + math.cos(ang) * r))
            y = int(round(C + math.sin(ang) * r))
            if 0 <= x < S and 0 <= y < S:
                px[(x, y)] = col
    return px


FRAMES = [dashed_ring(0), dashed_ring(1), hit(), shatter(0), shatter(1), shatter(2)]
TAGS = [("idle", 0, 1, 220), ("hit", 2, 2, 100), ("break", 3, 5, 80)]


def main():
    write_aseprite("Shield", S, S, ["Body"], [{"Body": f} for f in FRAMES], TAGS)
    pngs = [a for a in sys.argv[1:] if a.endswith('.png')]
    if pngs:
        preview(pngs[0], [(S, S, FRAMES)], scale=4)
    print(f"ok Shield: {S}x{S}, {len(FRAMES)} frames")


if __name__ == "__main__":
    main()
