# Bombacı Bekçisinin bombası: 2 kare 20x20, gri tonlu (oyunda renkle boyanır) -> Assets/Resources/GuardianBomb.png
import struct, zlib
N = 20; px = [[(0, 0, 0, 0)] * (N * 2) for _ in range(N)]
def p(x, y, v, a=255): px[y][x] = (v, v, v, a)
for f in range(2):
    o = f * N
    for y in range(N):
        for x in range(N):
            d = ((x - 9) ** 2 + (y - 12) ** 2) ** .5
            if d < 6.9:
                v = 70 if d > 5.7 else 205 if (x - 6) ** 2 + (y - 9) ** 2 < 6 else 120 if (x - 9) + (y - 12) > 4 else 165
                p(o + x, y, v)
    for x in range(6, 13): p(o + x, 13, 235 if x % 2 == 0 else 60)   # dişli ağız
    for x in range(7, 12): p(o + x, 14, 60)
    for x, y in ((6, 11), (7, 11), (11, 11), (12, 11)): p(o + x, y, 60)
    for x in range(8, 11): p(o + x, 4, 90); p(o + x, 5, 130)          # fitil yuvası
    for x, y in ((10, 3), (11, 3), (12, 2)): p(o + x, y, 150)
    for x, y in (((13, 1), (14, 2), (13, 3)) if f == 0 else ((13, 1), (14, 0), (15, 1), (14, 2), (15, 3), (13, 3), (16, 2))): p(o + x, y, 255)
raw = b''.join(b'\0' + b''.join(bytes(q) for q in r) for r in px)
ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
open('Assets/Resources/GuardianBomb.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', N * 2, N, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b''))
