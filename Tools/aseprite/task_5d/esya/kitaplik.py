# Kitaplık: boş gövde, kitaplar, süsler ve gece (gelişim) hâli. Proje klasöründen: python Tools/aseprite/task_5d/esya/kitaplik.py
from kose import *
from kaset import KC
SW, SHH = 50, 68 # ön yüz genişliği, yüksekliği
BK = [('4A2224', '7A3A38', 'A2605A'), ('22344A', '3C5674', '6A86A4'), ('2C3E2C', '4C6648', '7A9470'), ('5A4020', '8C6A38', 'B8945C'), ('3A2C46', '5E4A6E', '8A7698'), ('4E463C', '857A68', 'B4A890'), ('24262E', '40444F', '686E7C'), ('5A3020', '96573A', 'C4835E')]
def rows(y): return [y + 7, y + 22, y + 37] # üç açık rafın iç üstü; iç yükseklik 13
def body(c, cx, y): # y: ön yüzün üstü
    x = cx - SW // 2; w = SW
    c.r(x + 1, y - 6, w - 2, 1, O); c.r(x, y - 5, w, 5, O); board(c, x + 1, y - 5, w - 2, 5, 'a', 21); c.r(x + 1, y - 5, w - 2, 1, WD['b']) # üst yüz
    c.r(x - 1, y, w + 2, SHH, O); board(c, x, y, w, SHH - 1, 'b', 22)
    c.r(x - 2, y - 1, w + 4, 5, O); c.r(x - 1, y, w + 2, 3, WD['a']); c.r(x - 1, y, w + 2, 1, WD['hi']); c.r(x - 1, y + 3, w + 2, 1, WD['d']) # taç
    c.r(x, y + 4, 1, SHH - 5, WD['a']); c.r(x + w - 1, y + 4, 1, SHH - 5, WD['c'])
    for r in rows(y): # raf boşluğu: arkası koyu, üstü gölgeli, rafın ön kenarı ışıklı
        c.r(x + 3, r - 1, w - 6, 15, O); board(c, x + 4, r, w - 8, 13, 'e', r) if 0 else c.r(x + 4, r, w - 8, 13, '3A2419')
        for i in range(x + 4 + 8, x + w - 5, 9): c.r(i, r, 1, 13, '301D15')
        c.r(x + 4, r, w - 8, 3, '24140F'); c.r(x + 4, r, 1, 13, '1E110D'); c.r(x + w - 5, r + 3, 1, 10, '4A2E20')
        c.r(x + 3, r + 13, w - 6, 2, WD['a']); c.r(x + 3, r + 13, w - 6, 1, WD['hi'])
    d = y + 53; dw = (w - 8) // 2 # altta iki eş kapak
    for a in (x + 3, cx + 1):
        c.r(a, d, dw + 1, 11, O); board(c, a + 1, d + 1, dw - 1, 9, 'b', 31); c.r(a + 1, d + 1, dw - 1, 1, WD['a']); c.r(a + 3, d + 3, dw - 5, 5, WD['d']); c.r(a + 4, d + 4, dw - 6, 4, WD['c']); c.r(a + 1, d + 9, dw - 1, 1, WD['d'])
    for a in (cx - 3, cx + 2): c.r(a, d + 4, 1, 3, 'C2A05C')
    c.r(x, y + SHH - 3, w, 2, WD['d']); c.r(x + 7, y + SHH - 2, w - 14, 1, O)
def book(c, x, b, k, w, h, mark=0, pal=None): # b: rafın iç altı (dahil değil)
    d, m, l = pal or BK[k]; t = b - h
    c.r(x, t, w, h, m); c.r(x, t, 1, h, l); c.r(x + w - 1, t, 1, h, d); c.r(x, t, w, 1, l)
    if mark == 1: c.r(x, t + 2, w, 1, 'D8C08A'); c.r(x, b - 3, w, 1, 'D8C08A')
    if mark == 2 and w > 2: c.r(x + 1, t + 3, w - 2, 3, 'E4DAC2')
    if mark == 3: c.r(x, t + 2, w, 1, l); c.r(x, t + 4, w, 1, l)
    return x + w
def lean(c, x, b, k, h, s=1): # yana yatmış kitap
    d, m, l = BK[k]
    for j in range(h):
        o = (h - 1 - j) // 3 * s
        c.p(x + o, b - h + j, l); c.p(x + o + 1, b - h + j, m); c.p(x + o + 2, b - h + j, d)
    o = (h - 1) // 3 * s; c.r(x + o, b - h, 3, 1, l)
def flat(c, x, b, k, w): d, m, l = BK[k]; c.r(x, b - 3, w, 3, m); c.r(x, b - 3, w, 1, l); c.r(x, b - 1, w, 1, d); c.r(x + w - 1, b - 2, 1, 1, 'E4DAC2'); c.r(x + 2, b - 2, 3, 1, 'D8C08A'); return b - 3
def art(c, x, b, t, P):
    R = t.split()
    for j, row in enumerate(R):
        for i, ch in enumerate(row):
            if ch != '.': c.p(x + i, b - len(R) + j, P[ch])
def globe(c, x, b): art(c, x, b, "...bbbb.... .kaabbgbk.. .abggbbggb. kabgggbbgbk .bbggbbbbd. .kbbgbbbdk. ...bbbdd... ....kk..... ..wwwwww...", dict(b='4C7C9C', a='8CB4C8', g='6E9058', d='2E5270', k='C2A05C', w=WD['a']))
def rocket(c, x, b): art(c, x, b, "...r... ..rrd.. ..wwg.. .wwwwg. .wbbwg. .wbbwg. .wwwwg. rwwwwgd rrwwgdd r.oo..d", dict(r='A8483E', d='74302C', w='E8E2D2', g='B4AC9C', b='4C7C9C', o='D89040'))
def dino(c, x, b): art(c, x, b, ".....ggg.. ....gkggl. ....ggggl. g...gll... gg.gggl... .ggggll... ..gggl.... ..g..g.... ..gg.gg...", dict(g='6E8C56', l='A4BC84', k='1C1410'))
def photo(c, x, b): c.r(x, b - 10, 9, 10, 'A8854C'); c.r(x, b - 10, 9, 1, 'D8B878'); c.r(x + 1, b - 9, 7, 8, '7E9CA4'); c.r(x + 1, b - 3, 7, 2, '5C7A58'); art(c, x + 1, b - 1, "..a.... .aa.b.. .ss.s.. .rr.o.. .rr.o..", dict(a='4A2A20', b='6E4229', s='F2CDA8', r='7A3A38', o='E39A45'))
def radio(c, x, b): c.r(x, b - 8, 14, 8, O); c.r(x + 1, b - 7, 12, 6, '7A2E2C'); c.r(x + 1, b - 7, 12, 1, 'A6504A'); c.r(x + 2, b - 5, 5, 4, '2A1614'); c.r(x + 2, b - 4, 5, 1, '6A5A50'); c.r(x + 2, b - 2, 5, 1, '6A5A50'); c.r(x + 8, b - 5, 4, 2, 'E0D4B0'); c.p(x + 10, b - 5, 'A8483E'); c.r(x + 8, b - 2, 1, 1, 'D8D0C0'); c.r(x + 11, b - 2, 1, 1, 'D8D0C0'); c.r(x + 3, b - 10, 8, 1, '8A8A92'); c.r(x + 2, b - 9, 1, 1, '8A8A92'); c.r(x + 11, b - 9, 1, 1, '8A8A92')
def cup(c, x, b): art(c, x - 2, b, "..#######.. .#lyyyyyo#. ##lyyyyyo## #.#yyyyo#.# ##.#yyo#.## ....#o#.... ...#lyo#... ..#kkkkk#.. ..#kkkkk#..", {'#': O, 'l': 'F2D888', 'y': 'D8B050', 'o': '9C7830', 'k': '5A4636'})
def fill(c, cx, y, glow=False):
    L = cx - SW // 2 + 5; a, b_, d = [r + 13 for r in rows(y)]
    x = L # üst raf: kitaplar, dünya, yaslanan kitap
    for k, w, h, m in ((0, 3, 11, 1), (1, 3, 10, 0), (5, 4, 11, 2), (2, 3, 9, 3), (3, 2, 10, 0), (4, 3, 11, 1)): x = book(c, x, a, k, w, h, m)
    globe(c, L + 19, a); x = L + 31
    for k, w, h, m in ((6, 3, 10, 0), (7, 3, 11, 2), (1, 3, 9, 1)): x = book(c, x, a, k, w, h, m)
    x = L; photo(c, L, b_); x = L + 11 # orta raf: fotoğraf, kitaplar, dinozor yatık kitapların üstünde
    for k, w, h, m in ((3, 3, 10, 3), (7, 3, 11, 0), (0, 2, 9, 0), (4, 4, 10, 2), (2, 3, 11, 1)): x = book(c, x, b_, k, w, h, m)
    t = flat(c, L + 28, b_, 1, 12); dino(c, L + 29, t)
    radio(c, L, d); x = L + 15 # alt raf: radyo, kitaplar, roket
    for k, w, h, m in ((5, 3, 11, 1), (6, 3, 9, 0), (1, 4, 10, 2), (0, 3, 11, 3)): x = book(c, x, d, k, w, h, m)
    lean(c, x, d, 2, 9, -1) if 0 else None
    rocket(c, L + 32, d)
    x0 = cx - SW // 2; top = y - 2 # dolabın üstü: kupa ve kutu
    c.r(x0 + 30, top - 9, 15, 10, O); c.r(x0 + 31, top - 8, 13, 8, 'A07A50'); c.r(x0 + 31, top - 8, 13, 2, 'C49C6C'); c.r(x0 + 36, top - 8, 3, 8, 'D8C8A0'); c.r(x0 + 43, top - 6, 1, 6, '7A5A38')
    cup(c, x0 + 9, top)
def upgrades(c, cx, y): # gece: dört kalın kitap renklenir ve öne çıkar
    L = cx - SW // 2 + 5; a, b_, d = [r + 13 for r in rows(y)]
    for k, x, b in (('r', L + 13, a), ('b', L + 34, a), ('y', L + 19, b_), ('g', L + 22, d)):
        c.r(x - 1, b - 13, 6, 13, O); book(c, x, b, 0, 4, 12, 0, KC[k]); c.r(x + 1, b - 9, 2, 4, 'FFF6DC')
        for i in range(-5, 9):
            for j in range(-16, 3):
                X_, Y_ = x + i, b + j
                if not (x - 1 <= X_ <= x + 4 and -13 <= j < 0): c.mix(X_, Y_, KC[k][2], max(0, .34 - .045 * max(abs(i - 1.5) - 2, abs(j + 6) - 6, 0) - .1))
if __name__ == '__main__':
    tv2.W, tv2.H = 90, 130; kg, kp = kid(); D = 'docs/mockups/5d/kitaplik/'; P = 84
    px = bgd(P * 3, 112, 74)
    for n in range(3):
        c = C(); cx = 32; y = 24; body(c, cx, y)
        if n: fill(c, cx, y)
        if n == 2:
            for q in list(c.d): v = c.d[q]; c.d[q] = (v[0] * .5, v[1] * .56, v[2] * .82)
            upgrades(c, cx, y)
            for j in range(112):
                for i in range(P): v = px[j][n * P + i]; px[j][n * P + i] = (v[0] * .42, v[1] * .5, v[2] * .78)
        for j in range(40, y + SHH + 1):
            for i in range(4): k = n * P + cx + SW // 2 + 1 + i; px[j][k] = tuple(v * .74 for v in px[j][k])
        for i in range(-25, 30): px[y + SHH][n * P + cx + i] = tuple(v * .7 for v in px[y + SHH][n * P + cx + i])
        put(px, c.d, n * P); g = {k: (tuple(v * f for v, f in zip(X(q), (.85, .9, 1))) if n == 2 else X(q)) for k, q in ({**cocuk_ev.WHITE, **cocuk_ev.WCOL['B']} if n == 2 else kp).items()}
        for j in range(24):
            for i in range(16):
                if kg.g[j][i] != '.': px[76 + j][n * P + 64 + i] = g[kg.g[j][i]]
    big(px, D + 'kitaplik_1.png', 5)
    px = bgd(108, 22, 0); c = C(); tv2.W = 120
    globe(c, 4, 18); rocket(c, 20, 18); dino(c, 32, 18); photo(c, 46, 18); radio(c, 60, 18); cup(c, 79, 18); x = 90
    for k, w, h, m in ((0, 3, 11, 1), (5, 4, 11, 2), (2, 3, 9, 3), (1, 3, 10, 0)): x = book(c, x, 18, k, w, h, m)
    put(px, c.d); big(px, D + 'kitaplik_2_parcalar.png', 10)
