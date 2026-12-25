# Seçilen ikon (A, televizyon) ve imleçlerin oyundaki dosyaları -> Assets/Art/Icon/icon_<boy>.png, Assets/Resources/Cursors.png
# Cursors: 7 kare 32x32 (ok, el, artı: beyaz r b y g). python -B Tools/aseprite/task_5d/esya/ikon_oyun.py <geçici klasör> <oda png klasörü>
import os, sys
sys.path[:0] = ['Tools/aseprite/task_5d/esya']
from ikon import tv, OKR, EL, BOS, O, HUE, X
from menu_kaset import png
k = tv().a; D = 'Assets/Art/Icon/'; os.makedirs(D, exist_ok=True)
for n, boy in ((1024, 1008), (512, 480), (256, 240), (128, 124), (64, 62), (48, 48), (32, 32), (16, 16)):
    a, pay = {}, (n - boy) // 2; f = 48 / boy
    for y in range(boy):
        for x in range(boy): # alan ortalaması: her boyda düzgün
            u0, v0, u1, v1 = x * f, y * f, (x + 1) * f, (y + 1) * f; t = [0, 0, 0, 0]
            for b in range(int(v0), min(48, int(v1 - 1e-9) + 1)):
                for c in range(int(u0), min(48, int(u1 - 1e-9) + 1)):
                    w = (min(u1, c + 1) - max(u0, c)) * (min(v1, b + 1) - max(v0, b)) / (f * f); v = k[b][c]
                    if v != BOS: t = [p + q * w for p, q in zip(t, (*v, 1))]
            if t[3] > .02: a[x + pay, y + pay] = (*(min(255, int(t[i] / t[3] + .5)) for i in range(3)), min(255, int(t[3] * 255 + .5)))
    png(f'{D}icon_{n}.png', n, n, a)
a = {}
def r(n, x, y, h): [a.__setitem__((n * 32 + x * 2 + i, y * 2 + j), (*X(h), 255)) for i in (0, 1) for j in (0, 1) if 0 <= x < 16 and 0 <= y < 16]
m = {'#': O, 'w': 'FFF6E0', 's': '4F7F7A'}
for n, d in enumerate((OKR, EL)): [r(n, i, j, m[ch]) for j, s in enumerate(d) for i, ch in enumerate(s) if ch in m]
P = [(0, 0)] + [(s * q, 0) for q in (4, 5, 6) for s in (1, -1)] + [(0, s * q) for q in (4, 5, 6) for s in (1, -1)]
for n, h in enumerate(('FFF6E0', *(HUE[c] for c in 'rbyg')), 2):
    [r(n, 7 + i + u, 7 + j + v, O) for i, j in P for u in (-1, 0, 1) for v in (-1, 0, 1)]; [r(n, 7 + i, 7 + j, h) for i, j in P]
png('Assets/Resources/Cursors.png', 224, 32, a)
