# Odanın kutularla yerleşimi (1 piksel = oyundaki 1 piksel). Proje klasöründen: python Tools/aseprite/task_5d/esya/yerlesim.py
# Kutu: (ad, sol, taban, genişlik, derinlik, yükseklik, yön, renk). taban = ön alt kenar. yön: hangi tarafa bakıyor.
import json, sys
from masa2 import *
from kaset import *
import kitaplik
W3, H3, WL, M = 400, 236, 78, 8 # tuval, duvar yüksekliği (tuvalde), kenar
tv2.W, tv2.H = W3, H3; CX = W3 // 2; FL = M + WL # zeminin başladığı satır
BOX = [
 ('KİTAPLIK', 14, FL + 12, 52, 8, 68, 's', '9A6A48'), ('TV KÖŞESİ', CX - 52, FL + 10, 104, 9, 16, 's', '8A6A54'), ('MASA', 308, FL + 28, 78, 22, 28, 's', '9A6A48'),
 ('YATAK', 12, FL + 94, 70, 38, 14, 'd', '4C5684'), ('KOMODİN', 12, FL + 124, 20, 12, 15, 'd', '9A6A48'), ('SANDIK', 354, FL + 125, 32, 44, 20, 'a', '5A7690'),
]
DOOR = (CX - 18, 36)
def room(c):
    c.r(0, 0, W3, H3, '15121A'); c.r(M, M, W3 - 2 * M, WL, '6F8780'); c.r(M, FL, W3 - 2 * M, H3 - FL - M, '8A5A3C'); c.r(M, FL - 2, W3 - 2 * M, 1, '6B4A3A'); c.r(M, FL - 1, W3 - 2 * M, 1, '3B2A26')
    c.r(DOOR[0], H3 - M, DOOR[1], M, '8A5A3C')
    for i in range(M, W3 - M, 16):
        for j in range(FL, H3 - M): c.mix(i, j, '000000', .08)
    for j in range(FL, H3 - M, 16):
        for i in range(M, W3 - M): c.mix(i, j, '000000', .08)
def box(c, x, b, w, d, h, col): # üst yüz (derinlik) + ön yüz (yükseklik)
    k = X(col); T = tuple(min(255, v * 1.3) for v in k); y = b - h - d
    shadow(c, x + w, b - min(h, 14), 4, min(h, 14), .7); c.r(x - 1, y - 1, w + 2, d + h + 2, O); c.r(x, y, w, d, T); c.r(x, y + d, w, h, k); c.r(x, y + d, w, 1, tuple(v * .75 for v in k))
    return y
def arrow(c, x, y, dr): # sarımsı beyaz ok
    for i in range(12):
        for q in (-1, 0, 1): a, b = {'s': (x + q, y + i), 'd': (x + i, y + q), 'a': (x - i, y + q)}[dr]; c.p(a, b, 'FFF4C8')
    for i in range(5):
        for q in range(-(4 - i), 5 - i): a, b = {'s': (x + q, y + 12 + i), 'd': (x + 12 + i, y + q), 'a': (x - 12 - i, y + q)}[dr]; c.p(a, b, 'FFF4C8')
def rug_(c): c.r(CX - 57, FL + 36, 114, 66, O); c.r(CX - 56, FL + 37, 112, 64, '8C4A4A'); c.r(CX - 52, FL + 41, 104, 56, '9E5A56')
def cush(c):
    for a, k in ((CX - 34, '4F6E78'), (CX + 14, 'B98A48')): box(c, a, FL + 78, 20, 10, 5, k)
def path(c): # kapıdan her durağa yürüme yolu: kesik çizgi
    y0 = H3 - 12; hub = (CX, FL + 114)
    for pts in ([(CX, y0), hub, (CX, FL + 24)], [hub, (104, FL + 114), (104, FL + 28), (42, FL + 28)], [hub, (334, FL + 114), (334, FL + 46), (346, FL + 46)], [(104, FL + 78), (86, FL + 78)], [(334, FL + 90), (350, FL + 90)]):
        n = 0
        for (a, b), (d, e) in zip(pts, pts[1:]):
            L = max(abs(d - a), abs(e - b), 1)
            for i in range(L):
                n += 1
                if n % 6 < 3: X_, Y_ = a + (d - a) * i // L, b + (e - b) * i // L; c.p(X_, Y_, 'F4E8B0'); c.p(X_ + 1, Y_, 'F4E8B0')
def windows(c):
    for a in (92, 268): c.r(a - 1, M + 13, 42, 38, O); c.r(a, M + 14, 40, 36, 'D8CDB4'); c.r(a + 3, M + 17, 34, 30, 'A8C4D4'); c.r(a + 19, M + 17, 2, 30, 'D8CDB4'); c.r(a + 3, M + 31, 34, 2, 'D8CDB4')
def dump(c, name): px = [[c.d.get((x, y), (0, 0, 0)) for x in range(W3)] for y in range(H3)]; big(px, name, 3)
if __name__ == '__main__':
    D = 'docs/mockups/5d/yerlesim/'; kg, kp = kid(); LB = []
    def child(c, x, b):
        for j in range(24):
            for i in range(16):
                if kg.g[j][i] != '.': c.p(x + i, b - 24 + j, kp[kg.g[j][i]])
    c = C(); room(c); windows(c); rug_(c); path(c); LB += [('PENCERE', 112, M + 8), ('PENCERE', 288, M + 8), ('HALI', CX, FL + 94), ('KAPI', CX, H3 - 5)]
    for n, x, b, w, d, h, dr, k in sorted(BOX, key=lambda q: q[2]):
        y = box(c, x, b, w, d, h, k)
        if n == 'TV KÖŞESİ': box(c, CX - 24, b - 17, 48, 7, 36, '565B6D'); LB.append(('TV', CX, b - 40))
        if n == 'MASA': box(c, x + 8, M + 27, 62, 1, 21, '7A5238'); LB.append(('KASET DOLABI', x + 39, M + 16))
        m = b - h // 2; LB.append((n, x + w // 2, {'YATAK': b - 34, 'SANDIK': b - 52, 'KOMODİN': b - 20}.get(n, m if n != 'KİTAPLIK' else b - 44)))
        if dr == 's': arrow(c, x + w // 2, b + (3 if n != 'KİTAPLIK' else 1), 's')
        else: arrow(c, x + w + 3 if dr == 'd' else x - 4, b - h - d // 2, dr)
    cush(c); LB.append(('MİNDER', CX, FL + 60)); child(c, CX - 8, H3 - 14); dump(c, D + 'oda_kutular.png')
    # hazır eşyalar yerlerinde
    c = C(); room(c); windows(c); rug_(c); q = {n: (x, b, w, d, h, k) for n, x, b, w, d, h, _, k in BOX}
    s = q['KİTAPLIK']; shadow(c, s[0] + 51, s[1] - 14, 4, 14, .7); kitaplik.body(c, s[0] + 26, s[1] - 68); kitaplik.fill(c, s[0] + 26, s[1] - 68)
    b = q['TV KÖŞESİ'][1]; t = stand(c, CX, b, 104); ba = t + 5; shadow(c, CX - 25, ba, 52); tv(c, CX, ba, 48, 36, False, 0); tower(c, CX - 50, ba, (5, 2, 0, 1), (0, 1, 0, 1)); case(c, CX - 39, ba); console_k(c, CX + 28, ba - 1, 'o')
    s = q['MASA']; mx = s[0] + 39; cabinet(c, mx, M + 3, ''); e = full2(c, mx, s[1] - 49); chair2(c, mx, e + 7)
    for n in ('YATAK', 'KOMODİN', 'SANDIK'): s = q[n]; box(c, *s)
    cush(c); child(c, CX - 8, H3 - 14); dump(c, D + 'oda_hazir_esyalar.png')
    json.dump([[a, x * 3, y * 3] for a, x, y in LB], open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False)
