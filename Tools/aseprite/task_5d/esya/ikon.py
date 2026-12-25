# Masaüstü ikonu ve imleç taslakları (paket 20) → docs/mockups/5d/anamenu/ikon_imlec.png
# python -B Tools/aseprite/task_5d/esya/ikon.py <geçici klasör> <oda png klasörü>
import math, sys
sys.path[:0] = ['Tools/aseprite', 'Tools/aseprite/task_5d']
from sahne_ortak import sheet
from menuler import C, X, mix, HUE
from maskot import save
from boss_bar import yazi
def yuv(c, x, y, w, h, k, r=3): # köşesi yuvarlak dolgu, renk yukarıdan aşağı değişebilir
    for j in range(h):
        b = min(j, h - 1 - j); i = max(0, int(r - math.sqrt(max(0, r * r - (r - b) ** 2)) + .5)) if b < r else 0; c.r(x + i, y + j, w - 2 * i, 1, k(j / h) if callable(k) else k)
O, BOS = (16, 18, 30), (1, 2, 3)
def yuzu(ad): # arkadaki düz renk çıkar
    d = sheet(ad, 30)[0]; z = d.get((0, 0)); return {q: v for q, v in d.items() if v != z}
YUZ, YB = yuzu('HomeCocukYuz'), yuzu('HomeCocukYuzRenk')
class I(C): # 48x48 ikon tuvali
    def __init__(s): super().__init__(48, 48, '010203')
def tv():
    c = I(); [c.r(23 - q, 9 - q, 2, 2, O) or c.r(24 + q, 9 - q, 2, 2, O) for q in range(7)]; c.r(15, 1, 4, 4, HUE['r']); c.r(30, 1, 4, 4, HUE['b'])
    yuv(c, 1, 9, 46, 36, O, 6); yuv(c, 2, 10, 44, 34, lambda t: mix('7A7A92', '44445A', t), 5); c.r(7, 11, 34, 1, 'B0B0C8'); yuv(c, 5, 13, 38, 25, O, 5); yuv(c, 6, 14, 36, 23, lambda t: mix('3450A8', '6AACD8', t), 4)
    c.d({q: v for q, v in YUZ.items() if q[1] < 26}, 9, 11)
    c.r(9, 16, 6, 1, 'D8ECFF'); c.r(8, 17, 1, 4, 'D8ECFF'); [c.r(8 + i * 5, 40, 4, 2, HUE[k]) for i, k in enumerate('rbyg')]; c.r(38, 40, 3, 2, '5CF08C'); c.r(9, 45, 6, 2, O); c.r(33, 45, 6, 2, O); return c
def kaset():
    c = I(); yuv(c, 2, 2, 44, 45, O, 4); yuv(c, 3, 3, 42, 43, lambda t: mix('5A5E78', '363A50', t), 3); c.r(6, 3, 36, 1, '9296B4'); [c.r(8 + q * 4, 5, 2, 5, '262A3C') for q in range(8)]
    c.r(6, 12, 36, 26, O)
    for i, k in enumerate('rbyg'): c.r(7 + (i % 2) * 17, 13 + (i // 2) * 12, 17, 12, HUE[k]); c.r(7 + (i % 2) * 17, 13 + (i // 2) * 12, 17, 1, mix(HUE[k], 'FFFFFF', .4))
    for y in range(-9, 10): # ortada oynat işareti
        n = 9 - abs(y); c.r(19, 25 + y, n + 4, 1, O)
    for y in range(-6, 7): c.r(21, 25 + y, 7 - abs(y) + 1, 1, 'FFF6E0')
    [c.r(9 + q * 5, 41, 3, 5, 'E0B860') for q in range(6)]; return c
def cocuk():
    c = I(); yuv(c, 0, 0, 48, 48, O, 8); ic = set(); q = type('q', (), {'r': lambda s, a, b, w, h, k: [ic.add((a + i, b)) for i in range(w)]})(); yuv(q, 1, 1, 46, 46, 0, 7)
    for (x, y) in ic: k = 'rbyg'[(x >= 24) + 2 * (y >= 24)]; c.p(x, y, mix(HUE[k], '000000', .12 if (x + y) % 8 < 4 else .2))
    c.d(YB, 9, 19)
    return c
def kapi():
    c = I()
    for y in range(48):
        for x in range(48):
            a, b = x - 23.5, y - 23.5; d = math.hypot(a, b)
            if d > 23.4: continue
            k = O if d > 22.2 else X('D8DCE8') if d > 18.5 and a + b < 0 else X('8E94AC') if d > 18.5 else O if d > 17.3 or abs(a) < 1.2 or abs(b) < 1.2 else X(HUE['rbyg'[(a > 0) + 2 * (b > 0)]])
            if 1.2 < min(abs(a), abs(b)) < 2.4 and d < 17.3 and (a < 0 or b < 0) and max(a, b) < 0: k = mix(k, 'FFFFFF', .3)
            c.p(x, y, k)
    W = 'FFF6E0'
    for j in range(6): c.r(15 - j // 2 - 1, 12 + j, j // 2 * 2 + 2, 1, W); c.r(33 - min(j, 5 - j) - 1, 12 + j, 2 * min(j, 5 - j) + 2, 1, W) if j else None; c.r(15 - min(j, 5 - j) - 1, 30 + j, 2 * min(j, 5 - j) + 2, 1, W)
    c.r(30, 30, 6, 6, W); return c
def kopya(c, k, x, y, z): [c.r(x + i * z, y + j * z, z, z, v) for j, r in enumerate(k.a) for i, v in enumerate(r) if v != BOS]
def kucuk(c, k, x, y, n): # alan ortalamasıyla küçült (görev çubuğu boyu)
    f = 48 / n
    for j in range(n):
        for i in range(n):
            q = [k.a[b][a] for b in range(int(j * f), int((j + 1) * f)) for a in range(int(i * f), int((i + 1) * f))]; d = [v for v in q if v != BOS]
            if len(d) * 2 >= len(q): c.p(x + i, y + j, tuple(sum(v[t] for v in d) // len(d) for t in range(3)))
c = C(480, 270, '2C4A66')
for y in range(270): c.r(0, y, 480, 1, mix('38607E', '5A7C74', y / 270))
IK = [tv(), kaset(), cocuk(), kapi()]
for i, k in enumerate(IK):
    x = 14 + i * 116; kopya(c, k, x, 24, 2); yazi(c, 'ABCD'[i], x + 48, 4, 'FFFFFF', 1); kucuk(c, k, x + 18, 128, 32); kucuk(c, k, x + 62, 136, 16)
c.r(0, 168, 480, 102, '1E2434'); c.r(0, 168, 480, 1, O)
def ciz(rows, x, y, z, m): [c.r(x + i * z, y + j * z, z, z, m[ch]) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch in m]
OKR = ['#', '##', '#w#', '#ww#', '#www#', '#wwww#', '#wwwww#', '#wwwwww#', '#wwwwwww#', '#wwwww####', '#ww#ww#', '#w##ww#', '##  #ww#', '#   #ww#', '     ##']
EL = ['   ##', '  #ww#', '  #ww#', '  #ww#', '  #ww###', '  #ww#w###', '  #ww#w#w##', '###ww#w#w#w#', '#w#wwwwwwww#', '#wwwwwwwwww#', ' #wwwwwwwww#', '  #wwwwwww#', '  #ssssssss#', '  ##########']
m = {'#': O, 'w': 'FFF6E0', 's': '4F7F7A'}; ciz(OKR, 30, 196, 3, m); ciz(EL, 96, 198, 3, m)
def nis(cx, cy, tip, z=2, k='FFF6E0'):
    P = set()
    for i in range(-11, 12):
        for j in range(-11, 12):
            d = math.hypot(i, j)
            if tip == 1 and ((i == 0 or j == 0) and 3 < max(abs(i), abs(j)) < 9 or i == j == 0): P.add((i, j))
            if tip == 2 and (7.4 < d < 8.6 and min(abs(i), abs(j)) > 2 or i == j == 0 or (i == 0 or j == 0) and 6 < max(abs(i), abs(j)) < 11): P.add((i, j))
            if tip == 3 and (max(abs(i), abs(j)) == 8 and min(abs(i), abs(j)) > 4 or i == j == 0): P.add((i, j))
    for i, j in P: c.r(cx + (i - 1) * z, cy + (j - 1) * z, 3 * z, 3 * z, O)
    for i, j in P: c.r(cx + i * z, cy + j * z, z, z, k)
for n, (x, t) in enumerate(((186, 1), (290, 2), (394, 3))): yazi(c, str(n + 1), x + 26, 172, 'FFFFFF', 1); nis(x, 218, t); nis(x + 52, 218, t, 2, HUE['rby'[n]])
save([[tuple(map(int, p)) for p in r] for r in c.a], 'docs/mockups/5d/anamenu/ikon_imlec.png', 3)
