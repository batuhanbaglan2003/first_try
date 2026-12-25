# Ana menü taslakları: aynı kaset düzeni, altı ayrı sahne -> docs/mockups/5d/anamenu/yeni_<n>.png
# python -B Tools/aseprite/task_5d/esya/menu_taslak.py <geçici klasör> <oda png klasörü> <1-6>
import math, random, sys
sys.path[:0] = ['Tools/aseprite/task_5d/esya', 'Tools/aseprite', 'Tools/aseprite/task_5d']
from menu_kaset import T, X, mix, HUE, O, W, K, masa, konsol, kaset, baslik, png, yaz, en
AD = ('1_cocugun_elleri', '2_masanin_kenari', '3_oda_esyalari', '4_arena', '5_hali', '6_raf')
KEY = 'gbyr'; TX = [20 + i * 112 for i in range(4)]; YAZI = ('Continue', 'New game', 'Settings', 'Quit')
class Ekran(T):
    def __init__(s, zemin=None): super().__init__(480, 270); s.a = dict(zemin or {})
    def koy(s, px, dx, dy, ton=1, renk=None, a=1):
        for (x, y), v in px.items():
            q = (x + dx, y + dy)
            if v[3] and 0 <= q[0] < 480 and 0 <= q[1] < 270:
                k = X(renk) if renk else tuple(int(c * ton) for c in v[:3]); s.a[q] = (*mix(s.a.get(q, (0, 0, 0))[:3], k, v[3] / 255 * a), 255)
    def kasetler(s, y=66, sec=0, atla=(), golge=(5, 6), kalk=8):
        for i in range(4):
            if i in atla: continue
            u = kalk if i == sec else 0; s.koy(KS[i], TX[i] + golge[0], y - u + golge[1] + u, renk=K, a=.35); s.tek(i, TX[i], y - u, 1 if i == sec else .86)
    def tek(s, i, x, y, ton=1):
        s.koy(KS[i], x, y, ton); yaz(lambda u, v: s.p(x + 52 - en(YAZI[i]) // 2 + u, y + 66 + v, '2C2430'), YAZI[i], 0, 0)
    def baslik(s, y=10): s.koy(BT, 240 - BW // 2, y)
KS = [kaset(i) for i in range(4)]; BW, BT = baslik('CHROMA RUSH'); ARK, ON, _ = konsol()
def el(s, ayna): # ekranın altından gelen kapşonlu kol, kaseti yanından tutan el (sol; ayna: sağ)
    fx = (lambda x: 479 - x) if ayna else (lambda x: x)
    def cok(ps, k, kenar=1): # çokgen doldur
        P = set()
        for y in range(int(min(p[1] for p in ps)), int(max(p[1] for p in ps)) + 1):
            xs = sorted(a[0] + (y + .5 - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(ps, ps[1:] + ps[:1]) if (a[1] <= y + .5) != (b[1] <= y + .5))
            for a, b in zip(xs[::2], xs[1::2]): P |= {(x, y) for x in range(round(a), round(b))}
        if kenar: [s.p(fx(x + i), y + j, O) for x, y in P for i in (-1, 0, 1) for j in (-1, 0, 1) if (x + i, y + j) not in P]
        for x, y in P: s.p(fx(x), y, k(x, y) if callable(k) else k)
        return P
    ten, tg, tk = 'F2C49C', 'D89A74', 'FFDDBC'
    kol = lambda x, y: (lambda d: 'F8C06A' if d < -19 else 'F0A848' if d < -4 else 'E0923A' if d < 11 else 'B86C2A')((x - 118) * .74 + (y - 236) * .68)
    cok([(60, 275), (96, 226), (128, 196), (152, 184), (170, 204), (158, 224), (140, 250), (128, 275)], kol)
    for a, b in (((102, 236), (126, 262)), ((118, 222), (142, 242))): [s.p(fx(round(a[0] + (b[0] - a[0]) * t / 30)), round(a[1] + (b[1] - a[1]) * t / 30), 'A65E24') for t in range(31)] # kumaş kıvrımı
    cok([(146, 186), (156, 176), (180, 198), (170, 210)], lambda x, y: 'F6BE68' if (x - y) % 4 < 2 else 'D88A38') # lastikli bilek
    cok([(156, 178), (160, 156), (170, 146), (186, 144), (194, 152), (194, 184), (178, 198)], lambda x, y: tk if x + y < 324 else ten if x * .5 + y < 272 else tg) # avuç
    for q in range(4): # kasetin arkasına dolanan parmakların kökü
        y = 143 + q * 9; cok([(176, y), (190, y - 2), (193, y + 2), (193, y + 6), (178, y + 8)], lambda u, v, y=y: tk if v < y + 2 else ten if v < y + 6 else tg)
def parmak(s, ayna): # kasetin önündeki başparmak
    fx = (lambda x: 479 - x) if ayna else (lambda x: x)
    P = {(x, y) for x in range(176, 212) for y in range(150, 186) if abs((x - 180) * .34 + (y - 172)) < 6.2 and 178 <= x < 204 or math.hypot(x - 203.5, y - 164) < 6.4}
    for x, y in P:
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if (x + i, y + j) not in P and x + i > 180: s.p(fx(x + i), y + j, O)
    for x, y in P: d = (x - 180) * .34 + y - 172; s.p(fx(x), y, 'FFDDBC' if d < -2.5 else 'F2C49C' if d < 3 else 'D89A74')
    for x in range(203, 209):
        for y in range(160, 165): s.p(fx(x), y, 'FFEBDA')
def bir():
    s = Ekran(masa().a); s.baslik(); s.kasetler(sec=-1, atla=(0,))
    s.koy(ARK, 0, 186); s.koy(KS[0], 188 + 6, 106, renk=K, a=.3); el(s, 0); el(s, 1); s.tek(0, 188, 100); s.koy({q: v for q, v in ON.items()}, 0, 186)
    # kollar konsolun önünden geçer
    el2 = Ekran(); el(el2, 0); el(el2, 1); s.koy({q: v for q, v in el2.a.items() if not (188 <= q[0] < 292)}, 0, 0); parmak(s, 0); parmak(s, 1); return s
def iki():
    s = Ekran(masa().a); s.baslik(6); s.kasetler(y=58)
    alt = {**ARK, **{q: v for q, v in ON.items()}}; s.r(22, 236, 442, 8, K, .4)
    s.koy({(x, y): v for (x, y), v in alt.items() if y < 69}, 0, 170); s.r(16, 239, 448, 1, O); s.r(15, 237, 450, 2, '6E695E')
    for x in (40, 410): s.r(x, 240, 30, 3, '1A1822')
    rnd = random.Random(2)
    for y in range(246, 257): # masanın yuvarlak ön kenarı
        for x in range(480): q = (y - 246) / 10; s.p(x, y, mix(mix('C08A5C', '5E3826', q), '4A2A1E', .22 if math.sin(x / 37 + y * .9 + math.sin(x / 90) * 2) > .7 else 0))
    s.r(0, 245, 480, 1, 'D8A070'); s.r(0, 257, 480, 1, O)
    for y in range(258, 270): # aşağıda, gölgede kalan halı
        for x in range(480):
            k = '6E3440'
            if y in (262, 263): k = '3A5678'
            if y == 266 and x % 14 < 8: k = 'C8A070'
            s.p(x, y, mix(k, '140C1C', max(.12, .62 - (y - 258) * .06)))
    return s
def uc():
    m = masa(); s = Ekran(m.a); temiz = T(480, 270)
    # kupa ve defterin yerine tahtayı sürdür
    for y in range(0, 84):
        for x in list(range(0, 64)) + list(range(380, 480)): s.a[x, y] = m.a[(x * 7 + 90) % 230 + 90, y] if 0 else m.a[90 + x % 140 if x < 64 else 90 + (x - 380), y]
    for (x, y), v in list(s.a.items()): # abajurun sıcak ışığı sağ üstten
        d = math.hypot(x - 452, (y - 22) * 1.2); a = round(max(0, 1 - d / 330) * 8) / 8; s.a[x, y] = (*mix(mix(v[:3], '1A1230', .30), 'FFC868', a * .42), 255)
    # abajur, tepeden
    s.disk(456, 26, 41, K, .25); s.disk(450, 20, 38, O); s.disk(450, 20, 37, lambda a, b: 'F8DC90' if a + b > 12 else 'FFEAB0' if a + b > -22 else 'E8B860')
    for q in range(20): n = q * math.pi / 10; [s.p(450 + math.cos(n) * d, 20 + math.sin(n) * d, 'D8A850') for d in range(17, 37)]
    s.disk(450, 20, 15, 'C89040'); s.disk(450, 20, 13, 'FFF8DC'); s.disk(450, 20, 5, 'C89040'); s.disk(450, 20, 3, 'FFE8A0')
    # oyuncak ayı, sırtüstü yatıyor
    A, B, C, D = 'C88848', 'A86A34', 'E8B878', '7A4824'
    def top(x, y, r, k=A, ry=None):
        ry = ry or r; [s.p(a, b, O) for b in range(int(y - ry - 2), int(y + ry + 3)) for a in range(int(x - r - 2), int(x + r + 3)) if ((a - x) / (r + 1.2)) ** 2 + ((b - y) / (ry + 1.2)) ** 2 <= 1]
        for b in range(int(y - ry - 1), int(y + ry + 2)):
            for a in range(int(x - r - 1), int(x + r + 2)):
                if ((a - x) / r) ** 2 + ((b - y) / ry) ** 2 <= 1: q = (a - x) / r * .7 + (b - y) / ry; s.p(a, b, mix(k, W, .16) if q < -.6 else k if q < .55 else mix(k, '5A2E20', .35))
    for x, y, r in ((32, 34, 26), (30, 6, 20)): s.disk(x + 5, y + 6, r, K, .25)
    top(8, 30, 7, A, 9); top(54, 30, 7, A, 9); top(17, 53, 9); top(45, 53, 9); s.disk(17, 55, 4.5, C); s.disk(45, 55, 4.5, C)
    top(31, 36, 17, A, 16); s.disk(31, 38, 10, C); top(15, 0, 7); top(47, 0, 7); s.disk(15, 0, 3.6, C); s.disk(47, 0, 3.6, C); top(31, 10, 19, A, 15); s.disk(31, 15, 8, C)
    for x in (22, 38): s.r(x, 6, 3, 4, '2A1810'); s.p(x, 6, W)
    s.r(29, 11, 5, 3, '4A2818'); s.r(31, 14, 1, 4, '4A2818'); s.r(28, 18, 3, 1, '4A2818'); s.r(32, 18, 3, 1, '4A2818')
    for j in range(6): s.r(21, 25 + j, 9 - abs(j - 3), 1, 'C8444C'); s.r(33 + abs(j - 3), 25 + j, 9 - abs(j - 3), 1, 'C8444C')
    s.r(29, 26, 5, 4, 'E86A6A'); s.r(20, 24, 1, 8, O)
    s.baslik(); s.koy(ARK, 0, 186); s.kasetler(); s.koy(ON, 0, 186); return s
def dort(): # arena: koyu zemin, artı işaretleri, dört renk neon duvar
    s = Ekran(); s.r(0, 0, 480, 270, '10121F'); rnd = random.Random(7)
    for y in range(270):
        for x in range(480):
            k = '141726' if (x // 32 + y // 32) % 2 else '10131F'
            d = math.hypot((x - 240) / 300, (y - 120) / 170); s.p(x, y, mix(k, '2A3260', round(max(0, 1 - d) * 6) / 6 * .5))
    for x in range(16, 480, 32):
        for y in range(16, 270, 32): s.r(x - 1, y, 3, 1, '343C62'); s.r(x, y - 1, 1, 3, '343C62')
    def duvar(x, y, w, h, k): # neon kenarlı blok
        for g in range(9, 0, -1): s.yuv(x - g, y - g, w + 2 * g, h + 2 * g, k, 4 + g, .035)
        s.yuv(x, y, w, h, O, 2); s.yuv(x + 1, y + 1, w - 2, h - 2, k, 2); s.r(x + 2, y + 1, w - 4, 1, mix(k, W, .6)); s.r(x + 3, y + 3, w - 6, h - 6, mix(k, '0A0A14', .78))
        for a in range(x + 6, x + w - 8, 8): [s.r(a, b, 4, 1, mix(k, '0A0A14', .55)) for b in range(y + 5, y + h - 4, 4)]
    r, b, y_, g = (HUE[q] for q in 'rbyg')
    duvar(-8, -8, 70, 20, r); duvar(-8, -8, 20, 62, r); duvar(418, -8, 70, 20, b); duvar(468, -8, 20, 62, b)
    for i in range(4): # kasetler kendi renginde ışır
        k = HUE[KEY[i]]; u = 8 * (i == 0); [s.yuv(TX[i] - g2, 66 - u - g2, 104 + 2 * g2, 108 + 2 * g2, k, 8 + g2, .055 if i == 0 else .028) for g2 in range(12, 0, -2)]
    s.baslik(); koyu = lambda px: {q: (int(v[0] * .33), int(v[1] * .41), int(v[2] * .56), v[3]) for q, v in px.items()}; s.koy(koyu(ARK), 0, 186); s.kasetler(golge=(3, 4)); s.koy(koyu(ON), 0, 186)
    for x in range(14, 466): s.p(x, 187, '8E9AD8', .5)
    for q, k in enumerate('rbyg'): [s.yuv(208 + q * 17 - n, 236 - n, 13 + 2 * n, 7 + 2 * n, HUE[k], 2 + n, .12) for n in range(4, 0, -1)]; s.yuv(208 + q * 17, 236, 13, 7, mix(HUE[k], W, .15), 2)
    return s
def bes(): # çocuğun halısı
    s = Ekran()
    for y in range(270):
        for x in range(480):
            ic = min(x - 16, 463 - x, y + 30); q = math.sin(x * 1.9) * math.sin(y * 2.3); k = mix('9A4650', '84394A', .5 + .5 * q)
            if (x // 2 + y // 2) % 2: k = mix(k, '6E2E3E', .10)
            if ic < 0: k = '7A5038' if (y // 27) % 2 else '70482F'; k = mix(k, '3A2018', .8) if y % 27 == 0 else k
            elif ic < 3: k = '4A2030'
            elif ic < 15:
                k = '34567E' if q > -.4 else '2C4A70'
                if 8 <= ic < 10 and (y if ic == min(x - 16, 463 - x) else x) % 14 < 8: k = 'E0BC84'
            elif ic < 17: k = 'D8AE74'
            s.p(x, y, k)
    for y in range(0, 270, 4): s.r(4, y, 12, 2, 'E4D4B0'); s.r(464, y, 12, 2, 'E4D4B0'); s.r(4, y + 2, 12, 1, '4A2A1E', .6); s.r(464, y + 2, 12, 1, '4A2A1E', .6)
    for j, y in enumerate(range(18, 200, 24)): # küçük dokuma baklavalar
        for x in range(56 + (j % 2) * 24, 440, 48):
            for d in range(4): s.r(x - d, y - 3 + d, 2 * d + 1, 1, 'D8AE74', .55); s.r(x - d, y + 3 - d, 2 * d + 1, 1, 'D8AE74', .55)
    for (x, y), v in list(s.a.items()): d = math.hypot((x - 240) / 300, (y - 120) / 190); a = round(max(0, 1 - d) * 7) / 7; s.a[x, y] = (*mix(mix(v[:3], 'FFC890', a * .22), '1A0C1C', min(.5, max(0, d - .7) * .9)), 255)
    s.baslik(); s.koy(ARK, 0, 186); s.kasetler(); s.koy(ON, 0, 186); return s
def alti(): # televizyonun yanındaki raf: kasetler dik durur, konsol alt gözde
    s = Ekran()
    for y in range(270):
        for x in range(480): k = '3E6478' if (x // 10) % 2 else '456E82'; k = mix(k, '7AA0AC', .35) if x % 20 == 0 else k; d = math.hypot((x - 240) / 290, (y - 60) / 150); s.p(x, y, mix(mix(k, 'FFD898', round(max(0, 1 - d) * 6) / 6 * .22), '101426', min(.5, max(0, d - .7) * .6)))
    def tahta(x, y, w, h, k='8A5634', dik=0):
        for b in range(h):
            for a in range(w): n = math.sin((a if dik else b) * 1.3 + 1.4 * math.sin((b if dik else a) / 47)); s.p(x + a, y + b, mix(k, '4E2C1C', .28 if n > .75 else .08 if n > .2 else 0))
        s.r(x, y, w, 1, 'C88C5C')
    for b in range(58, 270): # rafın içi
        for a in range(8, 472): k = '3A2220' if (a - 8) % 58 else '2A1614'; s.p(a, b, mix(k, '8A5634', max(0, .30 - abs(a - 240) / 900)))
    s.r(8, 64, 464, 5, K, .35); s.r(8, 186, 464, 8, K, .4)
    tahta(0, 56, 480, 9, '9A6038'); s.r(0, 65, 480, 1, O); s.r(0, 55, 480, 1, O); tahta(0, 66, 9, 204, '7E4C2E', 1); tahta(471, 66, 9, 204, '7E4C2E', 1); s.r(9, 66, 1, 204, O); s.r(470, 66, 1, 204, O)
    s.baslik(5)
    for i in range(4): u = 0; s.koy(KS[i], TX[i] + 4, 72 + 1, renk=K, a=.35); s.tek(i, TX[i], 72, 1 if i == 0 else .82)
    k = HUE['g'] # seçilen: çevresinde ince ışık
    kenar = {q for q in KS[0]}; [s.p(TX[0] + x + i, 72 + y + j, 'FFF4D0') for x, y in kenar for i, j in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, 1), (1, -1), (-1, -1)) if (x + i, y + j) not in kenar]
    s.tek(0, TX[0], 72)
    tahta(9, 181, 462, 8, '9A6038'); s.r(9, 189, 462, 1, O); s.r(9, 180, 462, 1, O)
    s.koy({(x, y): v for (x, y), v in {**ARK, **ON}.items() if y < 69}, 0, 193); s.r(9, 262, 462, 8, '8A5634'); s.r(9, 262, 462, 1, O); s.r(9, 263, 462, 1, 'C88C5C'); return s
if __name__ == '__main__':
    n = int(sys.argv[3]); s = (bir, iki, uc, dort, bes, alti)[n - 1]()
    png(f'docs/mockups/5d/anamenu/yeni_{AD[n - 1]}.png', 960, 540, {(x * 2 + i, y * 2 + j): v for (x, y), v in s.a.items() for i in range(2) for j in range(2)})
