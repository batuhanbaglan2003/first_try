# TV, üçüncü tur: büyük ve simetrik salon tipi TV. Ayrıntılar çocuğun ölçüsüne göre (kafa 13 piksel, gösterge en çok yarısı).
# Proje klasöründen: python Tools/aseprite/task_5d/esya/tv3.py
import tv2
from tv2 import C, ANT, X, png, glass, screw
from ortak import kid, G
kid(); import cocuk_ev
tv2.W, tv2.H = 100, 80
M = dict(ANT)
def tv(c, cx, by, w, h, on, seed=0): # cx: orta çizgi (w çift), by: alt kenar; her şey cx'e göre aynalı
    x, y = cx - w // 2, by - h; m = M; R = x + w - 1; sp = 5 if w >= 52 else 4 if w >= 46 else 0
    mir = lambda a, b, ww, hh, col: (c.r(a, b, ww, hh, col), c.r(x + R - a - ww + 1, b, ww, hh, col))
    for j in range(6): # üst yüz, arkaya daralır
        k = 5 - j; c.r(x + k, y - 6 + j, w - 2 * k, 1, m['a']); 
        for i in range(x + k, R - k + 1): c.mul(i, y - 6 + j, .84 + .05 * j)
        c.p(x + k - 1, y - 6 + j, m['o']); c.p(R - k + 1, y - 6 + j, m['o'])
    c.r(x + 5, y - 7, w - 10, 1, m['o'])
    for k in range(4): mir(cx - 3 - k * 4 - 1, y - 4, 3, 1, m['e']) # yarıklar
    c.r(x - 1, y, w + 2, h, m['o']); c.r(x, y, w, h - 1, m['b']); c.r(x, y, w, 1, m['hi']); mir(x, y + 1, 1, h - 2, m['a']); c.r(x, y + h - 2, w, 1, m['d']); c.r(x, y + h - 1, w, 1, m['o'])
    if sp: # iki yanda ince hoparlör
        mir(x + 2, y + 2, sp, h - 10, m['e'])
        for j in range(0, h - 11, 2): mir(x + 2, y + 2 + j, sp, 1, m['c'])
    sx, sw, sh = x + 2 + (sp + 1 if sp else 0), w - 4 - (2 * sp + 2 if sp else 0), h - 10
    c.r(sx, y + 2, sw, sh, m['e']); c.r(sx, y + 1 + sh, sw, 1, m['hi']); c.r(sx, y + 2, sw, 1, m['o']); mir(sx, y + 2, 1, sh, m['d'])
    glass(c, sx + 1, y + 3, sw - 2, sh - 2, on, seed)
    # panel: ortada beş tuş, solda gösterge, sağda eş boyda pencere (ışık)
    py = y + h - 7; c.r(x + 2, py, w - 4, 5, m['e'])
    for i in range(5):
        a = cx - 7 + i * 3; c.r(a, py + 1, 2, 3, 'A9ADBA' if i != 2 else 'E6E1CE'); c.r(a, py + 3, 2, 1, '6A6E7C')
    g = x + 4; c.r(g, py + 1, 7, 3, 'D8CFB4' if on else '8E8874'); c.p(g + 5, py + 1, 'B4483C'); c.p(g + 6, py + 1, 'B4483C')
    for a, b in (((3, 3), (4, 2), (5, 1)) if on else ((3, 3), (2, 2), (1, 2))): c.p(g + a, py + b, '1A1816')
    g = R - 10; c.r(g, py + 1, 7, 3, m['o']); c.r(g + 1, py + 2, 3, 1, m['b']); c.p(g + 5, py + 2, '7CF0A0' if on else '2E4A38')
    c.r(cx - 3, y + 2 + sh, 6, 1, 'B4BAC8')
def stand(c, cx, by, w, h): # alçak sehpa (şimdilik ölçü için)
    x = cx - w // 2; o = '1A100E'
    c.r(x - 1, by - h - 4, w + 2, h + 2, o); c.r(x, by - h - 3, w, 3, 'A06C46'); c.r(x, by - h - 3, w, 1, 'BE8A5C'); c.r(x, by - h, w, h - 3, '6E4430'); c.r(x, by - h, w, 1, '4A2C1E')
    n = 3; pw = (w - 4) // n; off = (w - pw * n) // 2
    for k in range(n): a = x + off + k * pw; c.r(a + 1, by - h + 2, pw - 2, h - 6, o if k == 1 else '7E5038'); 
    for k in (0, 2): a = x + off + k * pw; c.r(a + 1, by - h + 2, pw - 2, 1, '966244'); c.r(a + pw // 2 - 1, by - h + (h - 6) // 2 + 2, 2, 1, 'D9A860')
    for a in (x + 2, x + w - 6): c.r(a, by - 3, 4, 3, o); c.r(a + 1, by - 3, 2, 2, '4A2C1E')
def scene(path, cols, k=6, pw=0): # cols: [(genişlik, yükseklik, açık, [(poz, dx, dy)])]
    bg, wall = X('8A5A3C'), X('6F8780'); P = pw or 92; Wd, Hd = P * len(cols), 92; px = [[wall if j < 46 else bg for _ in range(Wd)] for j in range(Hd)]
    for i in range(Wd): px[45][i] = X('3B2A26'); px[44][i] = X('6B4A3A')
    kg, kp = kid(); sit = cocuk_ev.ACT[-1]
    for n, (w, h, on, kids) in enumerate(cols):
        c = C(); cx = P // 2; base = 64
        for i in range(-w // 2 - 3, w // 2 + 5): c.p(cx + i, base, '5E3C28'); c.p(cx + i, base + 1, '74492F')
        stand(c, cx, base, w + 6, 13); tv(c, cx, base - 14, w, h, on, n)
        for (x, y), q in c.d.items():
            if 0 <= x < P: px[y][n * P + x] = q
        for g, dx, dy in kids:
            g = sit if g == 'sit' else kg.g
            for j in range(24):
                for i in range(16):
                    if g[j][i] != '.': px[dy - 24 + j][n * P + cx + dx + i] = X(kp[g[j][i]])
    png(path, [[p for p in r for _ in range(k)] for r in px for _ in range(k)])
if __name__ == '__main__':
    st = lambda w: [('f', -w // 2 - 1, 88)]
    scene('docs/mockups/5d/tv/tv3_boylar.png', [(38, 30, False, st(16)), (48, 36, False, st(16)), (58, 42, False, st(16))], 4)
    scene('docs/mockups/5d/tv/tv3_yakin.png', [(48, 36, False, [('f', -44, 70)]), (48, 36, True, [('sit', -8, 90)])], 6)
