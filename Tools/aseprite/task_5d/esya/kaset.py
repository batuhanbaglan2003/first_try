# Kasetler, boş kutu, camlı dolap. Proje klasöründen: python Tools/aseprite/task_5d/esya/kaset.py
from kose import *
import kose
# (koyu, orta, açık) gövde tonları
KC = dict(o=('24262E', '3A3E4A', '5E6474'), r=('7E2228', 'BE3A40', 'E2686A'), b=('244A86', '3B72C4', '6E9EE2'), y=('97701E', 'D8A930', 'F4D26C'), g=('256A3C', '3B9E56', '70C886'))
IC = dict( # etiketteki boss simgesi 12x9: yumruk, vezir tacı, yarış arabası, mantar
 r="...####..... ..#aaaa###.. .#abbbbaaa#. .#abbbbbbb#. #cabbbbbbb#. #cbbbbbbb#.. .#cbbbbb#... ..#wwwww#... ..#######...",
 b=".....##..... .#..aa..#... #a#.aa.#a#.. #ba#bb#ab#.. #bbabbabb#.. .#bbbbbb#... .#cccccc#... #wwwwwwww#.. ##########..",
 y="............ ....#####... ...#wwbww#.. .##aaaaaa##. #aabbbbbbba# #bbbbbbbbbw# #c##cccc##c# .#ww#..#ww#. ..##....##..",
 g="...#####.... ..#aaabb#... .#aawwbbb#.. #aawwbbwwb#. #bbbbbbwwc#. .#########.. ...#ww#..... ...#wwl#.... ...#####....")
def small(c, x, y, k, h=9): # konsola ve dolaba giren küçük kaset, 10 geniş
    d, m, l = KC[k]; c.r(x, y, 10, h, O); c.r(x + 1, y + 1, 8, h - 1, m); c.r(x + 1, y + 1, 8, 1, l); c.r(x + 1, y + 2, 1, h - 2, l); c.r(x + 8, y + 2, 1, h - 2, d); c.r(x + 2, y + 3, 6, 4, 'E9E0C8')
    if k == 'o':
        for i, q in enumerate('rbyg'): c.r(x + 3 + i, y + 4, 1, 2, KC[q][1])
    else: c.r(x + 3, y + 4, 4, 2, m); c.p(x + 3, y + 4, l); c.p(x + 6, y + 5, d)
    if h > 8: c.r(x + 1, y + h - 1, 8, 1, O if h > 9 else d)
def large(c, x, y, k): # eline alınca / seçerken görünen büyük kaset 26x26
    d, m, l = KC[k]
    c.r(x + 1, y, 24, 24, O); c.r(x, y + 1, 26, 19, O); c.r(x + 1, y + 1, 24, 18, m); c.r(x + 1, y + 1, 24, 1, l); c.r(x + 1, y + 2, 1, 17, l); c.r(x + 24, y + 2, 1, 17, d); c.r(x + 1, y + 18, 24, 1, d)
    for a in (x + 2, x + 22): # tutma çentikleri
        for j in range(4): c.r(a, y + 4 + j * 3, 2, 1, d); c.r(a, y + 5 + j * 3, 2, 1, l)
    c.r(x + 5, y + 3, 16, 14, O); c.r(x + 6, y + 4, 14, 12, 'E9E0C8'); c.r(x + 6, y + 15, 14, 1, 'BFB396')
    if k == 'o':
        for i, q in enumerate('rbyg'): c.r(x + 6, y + 6 + i * 2, 14, 2, KC[q][1]); c.r(x + 6, y + 6 + i * 2, 14, 1, KC[q][2])
    else:
        c.r(x + 6, y + 4, 14, 1, m); P = {'#': O, 'a': l, 'b': m, 'c': d, 'w': 'FFFAEA', 'l': 'CFC4A8'}
        for j, row in enumerate(IC[k].split()):
            for i, ch in enumerate(row):
                if ch != '.': c.p(x + 7 + i, y + 6 + j, P[ch])
    c.r(x + 3, y + 20, 20, 4, O); c.r(x + 4, y + 19, 18, 4, '2A2C34') # bağlantı ucu
    for i in (5, 7, 9, 11, 14, 16, 18, 20): c.r(x + i, y + 20, 1, 3, 'D2A94E')
def case(c, x, y): # boş karton kutu, ağzı yukarı açık, 14x13; y: taban
    c.r(x, y - 12, 14, 13, O); c.r(x + 1, y - 11, 12, 3, '0E0B10'); c.r(x + 1, y - 9, 12, 1, '2A2630'); c.r(x + 1, y - 8, 12, 8, '3A3E4A'); c.r(x + 1, y - 8, 12, 1, '5E6474'); c.r(x + 12, y - 7, 1, 7, '24262E'); c.r(x + 1, y - 7, 1, 7, '5E6474')
    c.r(x + 3, y - 6, 8, 5, 'E9E0C8')
    for i, q in enumerate('rbyg'): c.r(x + 3 + i * 2, y - 5, 2, 3, KC[q][1])
def cabinet(c, cx, y, have): # duvar dolabı: dört yuva, cam kapak; y: üst
    w, h = 62, 22; x = cx - w // 2
    c.r(x - 1, y - 1, w + 2, h + 2, O); board(c, x, y, w, h, 'b', 3); c.r(x, y, w, 2, WD['a']); c.r(x, y, w, 1, WD['hi']); c.r(x, y + h - 1, w, 1, WD['d']); c.r(x, y + 1, 1, h - 2, WD['a']); c.r(x + w - 1, y + 1, 1, h - 2, WD['c'])
    for i, k in enumerate('rbyg'):
        a = cx - 28 + i * 14; c.r(a, y + 3, 14, h - 6, O); c.r(a + 1, y + 4, 12, h - 8, '3A2620'); c.r(a + 1, y + 4, 12, 2, '26181A'); c.r(a + 1, y + h - 6, 12, 1, WD['a'])
        if k in have: small(c, a + 2, y + 7, k, 9)
        else: # boş yuva: kasetin soluk gölgesi ve renkli küçük etiket
            c.r(a + 2, y + 7, 10, 9, '2E1E1C'); c.r(a + 3, y + 8, 8, 8, '342220')
        c.r(a + 5, y + h - 5, 4, 2, KC[k][1] if k in have else KC[k][0])
    for s_ in (0, 28): # cam yansıması: iki kapakta aynı eğik ışık
        for j in range(h - 8):
            for i in (0, 1, 2, 5):
                X_, Y_ = cx - 28 + s_ + 17 + i - j // 2, y + 4 + j; c.mix(X_, Y_, 'DCE8EC', .16)
    for a in (cx - 2, cx + 1): c.r(a, y + 9, 1, 4, 'C2A05C') # iki kulp
def console_k(c, x, y, k): # konsol, takılı kasetle
    console(c, x, y, False)
    small(c, x + 6, y - 15, k, 8); c.r(x + 5, y - 7, 12, 1, '736D62'); c.p(x + 10, y - 2, 'E8574A')
if __name__ == '__main__':
    kg, kp = kid(); D = 'docs/mockups/5d/tv/'
    px = bgd(5 * 30 + 6, 32, 0); c = C()
    for i, k in enumerate('orbyg'): large(c, 5 + i * 30, 4, k)
    put(px, c.d); big(px, D + 'kaset_1_buyuk.png', 8)
    px = bgd(5 * 28 + 24, 24, 0); c = C(); tv2.W = 200; case(c, 5, 19)
    for i, k in enumerate('orbyg'): console_k(c, 26 + i * 27, 19, k)
    put(px, c.d); big(px, D + 'kaset_2_takili.png', 8)
    # dolap: boş, iki boss, dört boss; altında çocuk
    P = 76; px = bgd(P * 3, 66, 46)
    for n, hv in enumerate(('', 'rg', 'rbyg')):
        c = C(); cabinet(c, P // 2, 8, hv)
        for i in range(-31, 33): px[31][n * P + P // 2 + i] = tuple(v * .75 for v in px[31][n * P + P // 2 + i])
        put(px, c.d, n * P); sprite(px, kg.g, kp, n * P + P // 2 - 8, 40)
    big(px, D + 'kaset_3_dolap.png', 5)
    # köşe, yeni kasetlerle: kendi kaseti takılıyken ve kırmızı kaset takılıyken 
    Wd = 124; px = bgd(Wd * 2, 118, 60)
    for n, k in enumerate('or'):
        c = C(); cx = 62; tt = stand(c, cx, 84, 104); base = tt + 5
        shadow(c, cx - 25, base, 52); tv(c, cx, base, 48, 36, True, 2 + n)
        if n:
            for q in list(c.d): # kırmızı kaset: karıncalanma kırmızıya döner
                if cx - 17 <= q[0] <= cx + 16 and base - 34 <= q[1] <= base - 9: v = c.d[q]; g = sum(v) / 3; c.d[q] = (min(255, g * 1.25), g * .42, g * .45)
        shadow(c, cx - 49, base, 23); tower(c, cx - 50, base, (5, 2, 0, 1), (0, 1, 0, 1)); case(c, cx - 39, base)
        if n: small(c, cx - 37, base - 16, 'o', 9); c.r(cx - 38, base - 8, 12, 1, '5E6474'); c.r(cx - 38, base - 9, 12, 2, '0E0B10')
        shadow(c, cx + 28, base, 23); console_k(c, cx + 28, base - 1, k)
        for i in range(-54, 56): px[84][n * Wd + cx + i] = X('5E3C28'); px[85][n * Wd + cx + i] = X('74492F')
        put(px, c.d, n * Wd); w = C(); wire(w, [(95, 60), (95, 82), (92, 92), (84, 97), (76, 97)]); pad(w, 64, 95); put(px, w.d, n * Wd); sprite(px, cocuk_ev.ACT[-1], kp, n * Wd + 40, 91)
    big(px, D + 'kaset_4_kose.png', 5)
