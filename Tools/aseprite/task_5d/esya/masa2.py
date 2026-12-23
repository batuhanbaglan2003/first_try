# Çalışma masası, ikinci tur: gözlü üst raf, işçilikli çekmeceler, sümen ve açık defter, kemerli sandalye, okul çantası.
# Proje klasöründen: python Tools/aseprite/task_5d/esya/masa2.py
from masa import *
import masa
W2, T2, F2, RH = 74, 19, 29, 15 # genişlik, üst yüz derinliği, ön yüz, üst raf yüksekliği
def knob(c, x, y): c.r(x, y, 2, 2, 'C2A05C'); c.p(x, y, 'F0D898'); c.p(x + 1, y + 1, '7A5C2C'); c.r(x, y + 2, 2, 1, WD['e'])
def drawer(c, x, y, w, h, seed, k=2): # pahlı çekmece: dış oyuk, ışıklı üst kenar, içte ikinci çerçeve
    c.r(x, y, w, h, WD['e']); board(c, x + 1, y + 1, w - 2, h - 2, 'b', seed); c.r(x + 1, y + 1, w - 2, 1, WD['hi']); c.r(x + 1, y + 1, 1, h - 2, WD['a']); c.r(x + 1, y + h - 2, w - 2, 1, WD['d']); c.r(x + w - 2, y + 2, 1, h - 3, WD['c'])
    if h > 7: c.r(x + 3, y + 3, w - 6, 1, WD['d']); c.r(x + 3, y + 3, 1, h - 6, WD['d']); c.r(x + 3, y + h - 4, w - 6, 1, WD['a']); c.r(x + w - 4, y + 3, 1, h - 6, WD['a'])
    m = y + h // 2 - 1
    if k == 1: knob(c, x + w // 2 - 1, m)
    else: a = x + w // 2 - 4; c.r(a, m, 8, 1, 'E0BE78'); c.r(a, m + 1, 1, 1, 'A8854C'); c.r(a + 7, m + 1, 1, 1, 'A8854C'); c.r(a + 1, m + 1, 6, 1, WD['e'])
def base(c, cx, y): # y: üst yüzün arkası
    x = cx - W2 // 2; f = y + T2
    # üst yüz: üç geniş tahta, ek yerleri, yuvarlatılmış ön köşe, üç kademeli kenar
    c.r(x - 2, y - 1, W2 + 4, T2 + 5, O)
    for k, (a, h) in enumerate(((0, 6), (6, 7), (13, 6))): board(c, x - 1, y + a, W2 + 2, h, 'a', 60 + k); c.r(x - 1, y + a + h - 1, W2 + 2, 1, WD['b'])
    c.r(x - 1, f - 1, W2 + 2, 1, WD['hi']); c.r(x - 1, f, W2 + 2, 1, 'C99A66'); c.r(x - 1, f + 1, W2 + 2, 1, WD['b']); c.r(x, f + 2, W2, 1, WD['d'])
    for a in (x - 2, x + W2 + 1): c.p(a, f + 3, WD['e']); c.p(a, f + 2, O)
    pw = 22
    # diz boşluğu: arkada tahta perde, yukarıdan inen gölge
    g, gw = x + pw + 1, W2 - 2 * pw - 2
    for i in range(gw):
        for j in range(F2 - 6): c.p(g + i, f + 4 + j, '2E1C16' if i % 8 else '1E110E'); c.mul(g + i, f + 4 + j, .55 + j * .02)
    drawer(c, g + 1, f + 3, gw - 2, 7, 71, 2) # orta çekmece
    for i in range(gw): # altında kemerli pervaz
        h = 3 if i < 3 or i > gw - 4 else 2 if i < 6 or i > gw - 7 else 1
        c.r(g + i, f + 10, 1, h, WD['b']); c.p(g + i, f + 10 + h, O)
    for s in (x, x + W2 - pw): # çekmece blokları
        c.r(s - 1, f + 3, pw + 2, F2 - 4, O); board(c, s, f + 3, pw, F2 - 5, 'b', 63); c.r(s, f + 3, pw, 1, WD['d'])
        for a in (s, s + pw - 2): c.r(a, f + 4, 2, F2 - 6, WD['b']); c.r(a, f + 4, 1, F2 - 6, WD['a']) # köşe çıtaları
        drawer(c, s + 2, f + 4, pw - 4, 6, 64); drawer(c, s + 2, f + 10, pw - 4, 6, 65); drawer(c, s + 2, f + 16, pw - 4, 9, 66)
        c.r(s - 2, f + F2 - 4, pw + 4, 3, O); c.r(s - 1, f + F2 - 4, pw + 2, 2, WD['a']); c.r(s - 1, f + F2 - 4, pw + 2, 1, WD['hi']); c.r(s - 1, f + F2 - 3, pw + 2, 1, WD['c']) # süpürgelik
        for a in (s - 1, s + pw - 4): c.r(a, f + F2 - 2, 5, 3, O); c.r(a + 1, f + F2 - 2, 3, 2, WD['c']); c.p(a + 1, f + F2 - 2, WD['a'])
    return f + F2 + 1
def riser(c, cx, y): # masanın arkasında gözlü raf; y: alt kenarı (masa üstünde)
    w = W2 - 4; x = cx - w // 2; t = y - RH
    c.r(x - 1, t - 4, w + 2, RH + 5, O); board(c, x, t - 3, w, 3, 'a', 81); c.r(x, t - 3, w, 1, WD['b']); c.r(x, t, w, 1, WD['hi']); board(c, x, t + 1, w, RH - 1, 'b', 82); c.r(x, t + 1, 1, RH - 1, WD['a']); c.r(x + w - 1, t + 1, 1, RH - 1, WD['c'])
    cells = [(2, 12), (15, 13), (29, 12), (42, 13), (56, 12)]
    for i, (a, q) in enumerate(cells):
        a += x
        if i in (0, 4): drawer(c, a, t + 2, q, 6, 83, 1); drawer(c, a, t + 8, q, 6, 84, 1)
        else: c.r(a, t + 2, q, 12, O); c.r(a + 1, t + 3, q - 2, 10, '3A2419'); c.r(a + 1, t + 3, q - 2, 2, '1E110D'); c.r(a + 1, t + 13, q - 2, 1, WD['a'])
    c.r(x, y - 1, w, 1, WD['d'])
    a = x + 16; b = y - 2 # sol göz: defterler
    for i, (k, h) in enumerate(((1, 9), (0, 8), (3, 9), (2, 7))): d, m = KS[k]; c.r(a + i * 2 + (i > 1), b - h, 2, h, m); c.p(a + i * 2 + (i > 1), b - h + 2, 'E4DAC2'); c.r(a + i * 2 + 1 + (i > 1), b - h, 1, h, d)
    a = x + 30; c.r(a + 1, b - 7, 8, 7, 'C99B32'); c.r(a + 1, b - 7, 8, 1, 'F0CC68'); c.r(a + 1, b - 3, 8, 1, '7C3B36') # orta göz: boya kutusu
    for i, k in enumerate(('A8483E', '4C7C9C', '6E8C56', 'D8883A')): c.r(a + 1 + i * 2, b - 9, 1, 3, k)
    a = x + 43 # sağ göz: tahta robot değil, küçük kamyon ve rulo kâğıt
    c.r(a + 1, b - 5, 5, 3, 'A8483E'); c.r(a + 6, b - 4, 3, 2, '86A0A8'); c.r(a + 1, b - 2, 9, 1, '3A2A26'); c.r(a + 2, b - 2, 2, 2, '1A1412'); c.r(a + 7, b - 2, 2, 2, '1A1412')
    c.r(a + 1, b - 9, 10, 3, 'E4DAC2'); c.r(a + 1, b - 9, 10, 1, 'F6F0E0'); c.r(a + 1, b - 7, 10, 1, 'B4A88E'); c.r(a + 5, b - 9, 1, 3, 'A8483E')
def clock(c, x, b): # çalar saat 9x10
    for a in (x, x + 6): c.r(a, b - 10, 3, 2, O); c.r(a + 0, b - 10, 3, 1, 'C2A05C')
    art(c, x, b, ".#######. ##wwwww## #wwwkwww# #wwwkwww# #wwwkkkw# #wwwwwww# ##wwwww## .#######. .#.....#.", {'#': '5A2A2A', 'w': 'F0E8D4', 'k': '1E1614'})
def mat(c, cx, y): # sümen, üstünde açık defter
    w, h = 34, 14; x = cx - w // 2; c.r(x, y, w, h, '2A3A3A'); c.r(x + 1, y + 1, w - 2, h - 2, '48615C'); c.r(x + 1, y + 1, w - 2, 1, '64807A')
    for a in (x, x + w - 4): # köşe derileri
        for j in range(4): s = a if a == x else a + j; c.r(s, y + j, 4 - j, 1, 'A8605A'); c.r(s, y + h - 1 - j, 4 - j, 1, '7E3E3C')
    n = cx - 12; c.r(n - 1, y + 1, 26, 12, O); c.r(n, y + 2, 24, 10, 'F2ECDC'); c.r(n, y + 11, 24, 1, 'BDB299'); c.r(cx - 1, y + 2, 2, 10, 'CFC4AC'); c.r(cx, y + 2, 1, 10, 'A89C84')
    c.r(n + 2, y + 9, 8, 1, '7A9A5E'); c.r(n + 3, y + 6, 4, 3, 'C4835E'); c.r(n + 2, y + 5, 6, 1, '8E4A44'); c.r(n + 3, y + 4, 4, 1, '8E4A44'); c.r(n + 9, y + 7, 1, 2, 'D8883A'); c.p(n + 9, y + 6, '6E4229'); c.r(n + 8, y + 3, 2, 2, 'E0B040') # sol sayfa: evin resmi
    for j, w_ in enumerate((8, 7, 8, 5)): c.r(cx + 2, y + 4 + j * 2, w_, 1, '8C94A8') # sağ sayfa: yazı
    for i in range(7): c.p(cx + 6 + i, y + 10 - i // 2, 'C99B32'); c.p(cx + 6 + i, y + 11 - i // 2, '8A6A24')
    c.p(cx + 5, y + 11, '1E1614'); c.r(cx + 13, y + 7, 1, 2, 'D88A84')
def chair2(c, cx, b, scarf=True): # kemerli arkalık, üç çubuk, dolgun minder; 22x32
    x = cx - 11
    c.r(x + 3, b - 16, 16, 9, O); c.r(x + 4, b - 15, 14, 5, '6A3A3C'); c.r(x + 4, b - 15, 14, 1, '9A5E5A'); c.r(x + 4, b - 11, 14, 1, '4A2628'); c.r(x + 4, b - 10, 14, 2, WD['b']); c.r(x + 4, b - 10, 14, 1, WD['a']) # oturak
    for a in (x, x + 18): c.r(a, b - 29, 4, 29, O); c.r(a + 1, b - 28, 2, 27, WD['b']); c.r(a + 1, b - 28, 1, 27, WD['hi'] if a == x else WD['a']); c.r(a + 1, b - 9, 2, 1, WD['d'])
    for a in (x + 6, x + 10, x + 14): c.r(a - 1, b - 27, 4, 13, O); c.r(a, b - 27, 2, 12, WD['b']); c.r(a, b - 27, 1, 12, WD['a'])
    for i in range(22): # kemer
        q = (0 if 6 <= i <= 15 else 1 if 3 <= i <= 18 else 2 if 1 <= i <= 20 else 3); c.r(x + i, b - 34 + q, 1, 8, O)
        if 0 < i < 21: c.r(x + i, b - 33 + q, 1, 6, WD['a']); c.p(x + i, b - 33 + q, 'C99A66'); c.p(x + i, b - 28 + q, WD['c']); c.p(x + i, b - 30 + q, WD['b'] if i % 5 else WD['a'])
    c.r(x + 9, b - 31, 4, 1, WD['d']); c.r(x + 9, b - 30, 4, 1, WD['e'])
    c.r(x + 4, b - 6, 14, 3, O); c.r(x + 4, b - 5, 14, 1, WD['b'])
    if scarf: # arkalığa atılmış atkı
        s = x + 13; c.r(s - 1, b - 35, 7, 4, O); c.r(s, b - 34, 5, 3, 'B4483E'); c.r(s, b - 34, 5, 1, 'D87A68')
        for a, h in ((s, 15), (s + 3, 11)): c.r(a - 1, b - 31, 4 if a == s else 4, h, O); c.r(a, b - 31, 2, h - 1, 'B4483E'); c.r(a, b - 31, 1, h - 1, 'CE6456'); c.r(a, b - 31 + h - 5, 2, 1, 'E8D0B0'); c.r(a, b - 31 + h - 3, 2, 1, 'E8D0B0')
def bag(c, x, b): # yerde okul çantası 17x17
    c.r(x + 5, b - 18, 7, 3, O); c.r(x + 6, b - 17, 5, 1, '8A6A44'); c.r(x + 1, b - 16, 15, 16, O); c.r(x, b - 13, 17, 12, O); c.r(x + 1, b - 14, 15, 13, '4A5A44'); c.r(x + 2, b - 15, 13, 1, '7A8C6A')
    c.r(x + 1, b - 14, 1, 12, '6A7C5C'); c.r(x + 14, b - 13, 2, 12, '364432'); c.r(x + 1, b - 2, 15, 1, '2C3829'); c.r(x + 1, b - 8, 15, 1, '2C3829'); c.r(x + 2, b - 9, 12, 1, '6A7C5C')
    for a in (x + 3, x + 11): c.r(a, b - 15, 3, 10, '7A5638'); c.r(a, b - 15, 1, 10, 'A47C50'); c.r(a, b - 7, 3, 2, 'D8BC78'); c.p(a + 1, b - 6, '4A3420')
def small(c, x, y): # masada dağınıklık: silgi, kalem, buruşuk kâğıt
    c.r(x, y, 4, 2, 'D88A84'); c.r(x, y + 1, 4, 1, 'A85E5C'); c.r(x + 1, y + 5, 6, 1, '4C7C9C'); c.p(x + 7, y + 5, 'E8D8B4')
def plant(c, x, b): # saksıda küçük kaktüs 9x13
    art(c, x, b, "...###... ..#lgg#.. ###lgg#.. #g#lgg### #gglgg#g# .##lggdg# ...lgd##. ..#lgd#.. .#######. .#oooop#. .#aaaap#. ..#aap#.. ..#####..", {'#': O, 'l': '8FB07A', 'g': '5E8656', 'd': '426442', 'o': 'D08A5C', 'a': 'A8623E', 'p': '7A4430'})
def full2(c, cx, y, night=False):
    e = base(c, cx, y); x = cx - W2 // 2
    for i in range(W2 - 4): [c.mul(x + 2 + i, y + 4 + j, .72 + j * .1) for j in range(2)]
    riser(c, cx, y + 4); f = y + T2
    clock(c, cx - 4, y - RH + 4)
    c.r(x + 13, y - RH - 4 + 0, 13, 6, O); c.r(x + 14, y - RH - 3, 11, 4, KS[1][1]); c.r(x + 14, y - RH - 3, 11, 1, '8FA8C0'); c.r(x + 14, y - RH, 11, 1, 'DCD2BA') # rafta yatık kitaplar
    c.r(x + 14, y - RH - 7, 11, 4, O); c.r(x + 15, y - RH - 6, 9, 3, KS[2][1]); c.r(x + 15, y - RH - 4, 9, 1, 'DCD2BA')
    plant(c, x + W2 - 25, y - RH + 3)
    if night: disk(c, cx - 5, f - 2); c.r(cx - 17, f - 3, 34, 1, '2A3A3A') if 0 else None
    else: mat(c, cx, y + 4)
    cup(c, x + 4, f - 5); small(c, x + 12, y + 7)
    lamp(c, x + W2 - 20, f - 4, night)
    return e
def scene2(D, name, items, P, H, wl, k):
    px = bgd(P * len(items), H, wl)
    for n, fn in enumerate(items): fn(px, n * P)
    big(px, D + name, k)
if __name__ == '__main__':
    tv2.W, tv2.H = 130, 150; kg, kp = kid(); D = 'docs/mockups/5d/masa/'; P = 126; H = 134; y = 70; cx = 48
    def draw(n):
        def fn(px, ox):
            night = n == 1; c = C(); cabinet(c, cx, 14, 'rb' if night else ''); e = full2(c, cx, y, night)
            bag(c, cx + W2 // 2 + 3, e); chair2(c, cx + (0 if night else 1), e + (6 if night else 9))
            for i in range(-36, 40): px[e - 1][ox + cx + i] = tuple(v * .66 for v in px[e - 1][ox + cx + i]); px[37][ox + cx + i] = tuple(v * .78 for v in px[37][ox + cx + i]) if i < 36 else px[37][ox + cx + i]
            for j in range(y + 6, e):
                for i in range(3): q = ox + cx + W2 // 2 + 2 + i; px[j][q] = tuple(v * .74 for v in px[j][q])
            if night:
                gl = lambda a, b, s: max(0, 1 - ((a - cx - 20) ** 2 + ((b - y - 12) * 1.15) ** 2) ** .5 / s)
                sh = lambda v, a, b: tuple(min(255, v[i] * ((.42, .5, .76)[i] + int(gl(a, b, 46) * 6) / 6 * (.95, .7, .28)[i] + max(0, 1 - ((a - cx) ** 2 + (b - y - 11) ** 2) ** .5 / 15) * (.35, .5, .7)[i])) for i in range(3))
                for j in range(H):
                    for i in range(P): px[j][ox + i] = sh(px[j][ox + i], i, j)
                for (a, b), v in list(c.d.items()): c.d[a, b] = sh(v, a, b)
                t = C(); lamp(t, cx + W2 // 2 - 20, y + T2 - 4, True); c.d.update({q: v for q, v in t.d.items() if v == X('FFF2B8')})
            put(px, c.d, ox); sprite(px, kg.g, {**cocuk_ev.WHITE, **cocuk_ev.WCOL['B']} if night else kp, ox + 107, 101)
        return fn
    scene2(D, 'masa_3_yeni.png', [draw(0), draw(1)], P, H, 82, 5)
    px = bgd(134, 40, 0); c = C(); tv2.W = 150; chair2(c, 14, 37); bag(c, 32, 36); mat(c, 72, 20); clock(c, 95, 34); lamp(c, 110, 34, False); put(px, c.d); big(px, D + 'masa_4_parcalar.png', 8)
