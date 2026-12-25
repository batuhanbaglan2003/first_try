# Son boss'un yeni gövdesi, altı yüzü ve dev elleri (paket 17 taslağı) -> docs/mockups/5d/cekirdek/
# Kullanım: python cekirdek_yuz.py <geçici klasör>
import math, os, random, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), 'Tools/aseprite', 'Tools/aseprite/task_5d']
X = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(h, str) else h
mix = lambda a, b, t: tuple(int(p + (q - p) * t) for p, q in zip(X(a), X(b)))
HUE = dict(r='E8505A', b='4E8CF0', y='F0BC38', g='48C478')
class C:
    def __init__(s, w, h, bg): s.w, s.h, s.a = w, h, [[X(bg)] * w for _ in range(h)]
    def p(s, x, y, k):
        if 0 <= x < s.w and 0 <= y < s.h: s.a[int(y)][int(x)] = X(k)
    def d(s, d_, x, y): [s.p(x + i, y + j, v) for (i, j), v in d_.items()]
    def sh(s, x, y, t): 0 <= x < s.w and 0 <= y < s.h and s.p(x, y, mix(s.a[y][x], '000000', t))
O = X('14161F'); OUT = 'docs/mockups/5d/cekirdek/'; os.makedirs(OUT, exist_ok=True)
AC = {'r': 'C8464E', 'b': '4676C8', 'y': 'D09A34', 'g': '3F9E62', 'w': '9A9CA8'}
def ramp(k): return [mix(k, '10101C', .68), mix(k, '10101C', .42), mix(k, '000000', .08), mix(k, 'FFF4E0', .28), mix(k, 'FFFFFF', .62)]
METAL = ramp('8088A0'); KOYU = ramp('3A3F56')
class S: # gölgeli piksel yüzeyi: parçaların arası da çizgiyle ayrılır
    def __init__(s, f=lambda x, y: (x, y)): s.v, s.o, s.n, s.f = {}, {}, 0, f # f: şekli çevirir, ışık hep sol üstten kalır
    def put(s, q, v, own): s.v[q] = v; s.o[q] = own
    def kap(s, pts, R): # kapsül zinciri: pts = (x, y, yarıçap)
        s.n += 1; n = s.n; best = {}; pts = [(*s.f(x, y), q) for x, y, q in pts]
        for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:] or pts):
            m = max(r0, r1) + 1
            for y in range(int(min(y0, y1) - m), int(max(y0, y1) + m) + 1):
                for x in range(int(min(x0, x1) - m), int(max(x0, x1) + m) + 1):
                    dx, dy = x1 - x0, y1 - y0; L = dx * dx + dy * dy
                    t = max(0, min(1, ((x - x0) * dx + (y - y0) * dy) / L)) if L else 0
                    r = r0 + (r1 - r0) * t; ex, ey = x - x0 - dx * t, y - y0 - dy * t; d = math.hypot(ex, ey)
                    if d <= r and ((x, y) not in best or d / r < best[x, y][0]): best[x, y] = (d / r, ex / r, ey / r)
        for q, (d, a, b) in best.items():
            l = (-a * .55 - b * .8) + .25 * math.sqrt(max(0, 1 - d * d)); s.put(q, R[4 if l > .93 else 3 if l > .5 else 2 if l > -.12 else 1 if l > -.55 else 0], n)
    def kutu(s, f, y0, y1, R): # f(y) -> (sol, sağ); düz levha, kenar pahlı
        s.n += 1
        for y in range(y0, y1):
            a, b = f(y)
            for x in range(a, b + 1):
                i = 3 if y < y0 + 2 or x < a + 2 else 1 if y >= y1 - 3 or x > b - 4 else 2
                if x < a + 2 and y < y0 + 5: i = 4
                s.put(s.f(x, y), R[i], s.n)
    def bitir(s):
        r = dict(s.v)
        for (x, y), n in s.o.items():
            for i, j in ((1, 0), (0, 1)):
                m = s.o.get((x + i, y + j))
                if m and m != n: r[(x, y) if m > n else (x + i, y + j)] = O
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + i, y + j) not in s.o: r[x + i, y + j] = O
        return r
# ---- yüzler: ekran ortası (0, 0); L parlak renk, W en parlak, D koyu
def yuz(ad, g):
    d = {}
    def p(x, y, k='L'): d[int(round(x)), int(round(y))] = k
    def yay(cx, cy, rx, ry, a0, a1, t=2, k='L'):
        for i in range(int(abs(a1 - a0)) * 2 + 1):
            a = math.radians(a0 + (a1 - a0) * i / (abs(a1 - a0) * 2)); [p(cx + (rx - q * .7) * math.cos(a), cy + (ry - q * .7) * math.sin(a), k) for q in range(t)]
    def elips(cx, cy, rx, ry, k='L'): [p(cx + i, cy + j, k) for i in range(-int(rx) - 1, int(rx) + 2) for j in range(-int(ry) - 1, int(ry) + 2) if (i / rx) ** 2 + (j / ry) ** 2 <= 1]
    def cizgi(x0, y0, x1, y1, t=2, k='L'):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1)); [p(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n + q, k) for i in range(n + 1) for q in range(t)]
    if ad == 'sunucu': # kavisli mutlu gözler, kocaman dişli gülüş, yanaklar
        for s in (-1, 1): yay(s * 13, -3, 6, 7, 180, 360, 3); cizgi(s * 8, -13, s * 17, -14 - 0, 2); [p(s * (20 + i * 2), 3 + j, 'M') for i in range(2) for j in range(2)]
        for x in range(-15, 16):
            h = 9 * math.sqrt(max(0, 1 - (x / 15.5) ** 2)); [p(x, 3 + y, 'L') for y in range(int(h) + 1)]
            for y in range(1, int(h)):
                if y < 4 and abs(x) < 14: p(x, 3 + y, 'W' if x % 5 else 'D')
                elif y >= 4 and y < h - 1: p(x, 3 + y, 'D')
    if ad == 'kibar': # yarı kapalı gözler, tek gözlük, küçük tek yanlı gülümseme
        for s in (-1, 1):
            elips(s * 12, -2, 5, 4); [p(s * 12 + i, -2 + j, 'D') for i in range(-6, 7) for j in range(-6, -2)]; cizgi(s * 12 - 6, -3, s * 12 + 6, -3, 2); [p(s * 12 + i, -1 + j, 'D') for i in (-1, 0, 1) for j in range(3)]
        cizgi(-18, -9, -7, -8, 2); cizgi(6, -11, 18, -13, 2) # kalkık kaş
        yay(12, -1, 9, 8, 0, 360, 1, 'W'); [p(21 + (i > 3), 2 + i, 'M' if i % 2 else 'W') for i in range(10)] # gözlük ve zinciri
        cizgi(-8, 8, 5, 8, 2); cizgi(5, 7, 9, 5, 2)
    if ad == 'telasli': # iri iri açılmış, biri büyük gözler; titreyen ağız, ter
        elips(-12, -3, 8, 8); elips(-12, -3, 6, 6, 'D'); elips(-10, -2, 2, 2, 'W'); elips(13, -3, 6, 6); elips(13, -3, 4, 4, 'D'); elips(14, -3, 1.5, 1.5, 'W')
        cizgi(-19, -13, -8, -15, 2); cizgi(8, -14, 18, -11, 2)
        for i in range(-14, 15): y = 9 + (2 if (i + 14) // 3 % 2 else -1) + (0 if i % 3 else 0); p(i, y); p(i, y + 1); (i + 14) % 3 == 0 and [p(i, 8 + q) for q in range(4)]
        [p(22 + a, -8 + b, 'W') for a, b in ((0, 0), (0, 1), (-1, 2), (0, 2), (1, 2), (-1, 3), (0, 3), (1, 3), (0, 4))]
    if ad == 'zorlama': # gülüş çok geniş, bir göz seğiriyor
        yay(-13, -3, 6, 6, 180, 360, 3); cizgi(8, -5, 18, -5, 3); cizgi(8, -2, 18, -2, 1, 'M'); cizgi(8, -11, 18, -8, 2); cizgi(-18, -13, -8, -13, 2)
        for x in range(-20, 21):
            y = 3 + 6 * (1 - (x / 20) ** 2) if abs(x) < 20 else 2; [p(x, y + q, 'W' if q in (1, 2) and x % 4 else 'D' if q in (1, 2) else 'L') for q in range(4)]
        [p(s * 21, q) for s in (-1, 1) for q in range(0, 4)]
    if ad == 'dusmus': # gülümseme düştü: düz ağız, boş bakış, son bir gülüş parçası ekranda asılı
        for s in (-1, 1): elips(s * 12, -4, 4, 5); elips(s * 12, -3, 1.6, 2.4, 'D')
        cizgi(-11, 8, 11, 8, 2); cizgi(-19, -11, -9, -12, 1, 'M'); cizgi(9, -12, 19, -11, 1, 'M')
        for x in range(-9, 0): p(x - 3, 13 + (x % 3 == 0), 'M')
    if ad == 'kendi': # iki küçük yorgun göz, minik ağız
        for s in (-1, 1):
            [p(s * 7 + i, -2 + j, 'W') for i in (-1, 0, 1) for j in range(4)]; cizgi(s * 7 - 3, -4 + (s > 0) * 0, s * 7 + 3, -4, 1, 'L'); p(s * 7 - s * 0 - 1, 4, 'M'); p(s * 7 + 1, 4, 'M')
        cizgi(-2, 8, 2, 8, 1); p(-3, 9); p(3, 9)
    return d
YUZ = (('sunucu', 'r', 0), ('kibar', 'b', 1), ('telasli', 'y', 2), ('zorlama', 'g', 3), ('dusmus', 'g', 3), ('kendi', 'w', 4))
def govde(ad, k, asama, seed=3): # 104x112, ayak yok: kablolarla asılı
    s = S(); A = ramp(AC[k]); cx = 52; rnd = random.Random(seed); son = k == 'w'
    for i, (x, l) in enumerate(((34, 12), (43, 17), (52, 14), (61, 18), (70, 11))): # sarkan kablolar
        if son: l -= 3
        s.kap([(x + 2 * math.sin(q * .9 + i), 92 + q, 1.6) for q in range(0, l, 2)], KOYU); e = (x + 2 * math.sin((l - 1) * .9 + i), 92 + l); s.kap([(e[0], e[1], 2.6), (e[0], e[1] + 3, 2.6)], METAL)
    for t in (-1, 1): # boynuz: bükülmüş kutu köşeleri
        if son and t > 0: s.kap([(cx + 38, 36, 6), (cx + 43, 31, 4.5)], A); continue
        s.kap([(cx + t * 37, 38, 7), (cx + t * 44, 31, 5.2), (cx + t * 47, 22, 3.4), (cx + t * 46, 13, 1.2)], A)
    for i in range(4): # dört tüp
        x = cx - 24 + i * 16; h = 16 if not son else (7, 11, 5, 9)[i]; s.kutu(lambda y: (x - 4, x + 4), 25 - h, 28, KOYU)
        if not son: s.kap([(x, 25 - h, 4.4)], KOYU)
        else: [s.v.pop((x + q, y), 0) or 1 and s.o.pop((x + q, y), 0) for q in range(-4, 5) for y in range(25 - h, 25 - h + abs((q * 3 + i * 5) % 7 - 3))] # kırık ağız
        s.kutu(lambda y: (x - 6, x + 6), 24, 29, METAL)
    s.kutu(lambda y: (cx - 24, cx + 24), 74, 82, KOYU)
    s.kutu(lambda y: (cx - 27 + (y - 80) // 4, cx + 27 - (y - 80) // 4), 79, 95, A if not son else METAL)
    s.kutu(lambda y: (cx - 38 + max(0, (y - 34) // 7), cx + 38 - max(0, (y - 34) // 7)), 32, 76, A)
    s.kutu(lambda y: (cx - 42 + (y == 27) * 2, cx + 42 - (y == 27) * 2), 27, 34, A)
    r = s.bitir()
    for i in range(4): # tüpün içi: kalan renkler dolu, bitenler boş ve çatlak
        x = cx - 24 + i * 16; h = HUE['rbyg'[i]]
        if i >= asama:
            for y in range(8, 24): [r.__setitem__((x + q, y), mix(h, 'FFFFFF', .55) if q == -2 else mix(h, '000000', .35) if q == 3 else X(h)) for q in range(-3, 4) if y > 8 or abs(q) < 2]
        elif not son: [r.__setitem__((x + a, 10 + b), METAL[4]) for a, b in ((0, 0), (1, 1), (0, 2), (-1, 3), (-2, 4), (0, 4), (1, 5), (2, 6), (1, 7))]
    # ekran
    L = HUE.get(k, 'D8DCE4'); L = mix(L, 'FFFFFF', .22); W = mix(L, 'FFFFFF', .72); M = mix(L, '10101C', .55); BG = mix(L, '08080F', .88)
    def ic(x, y, a, b): return (abs(x) / a) ** 5 + (abs(y) / b) ** 5 <= 1
    for y in range(-22, 23):
        for x in range(-33, 34):
            q = (cx + x, 54 + y)
            if ic(x, y, 27.5, 17.5): r[q] = mix(BG, L, .07 if y % 3 else 0) if not ic(x, y, 8, 5) else mix(BG, L, .1 if y % 3 else .03)
            elif ic(x, y, 29.5, 19.5): r[q] = O
            elif ic(x, y, 31.5, 21): r[q] = KOYU[3] if y + x * .4 > 6 else KOYU[1]
            elif ic(x, y, 32.6, 22): r[q] = O
    if son: # karıncalanan cam
        for _ in range(170):
            x, y = rnd.randint(-26, 26), rnd.randint(-16, 16)
            if ic(x, y, 26, 16) and abs(x) + abs(y) > 15: r[cx + x, 54 + y] = mix(BG, L, rnd.choice((.12, .2, .35)))
    for (x, y), v in yuz(ad, r).items():
        if ic(x, y, 27, 17): r[cx + x, 54 + y] = {'L': L, 'W': W, 'M': M, 'D': BG}[v]
    for i in range(7): r[cx - 23 + i, 41 + (6 - i) // 2] = mix(BG, 'FFFFFF', .35) # cam parlaması
    # göğüs: kaset yuvası, düğmeler, ışık
    for x in range(-11, 12): [r.__setitem__((cx + x, y), O if y in (84, 90) or abs(x) == 11 else KOYU[0] if y != 87 else O) for y in range(84, 91)]
    for t in (-1, 1): [r.__setitem__((cx + t * 18 + a, 87 + b), O if abs(a) + abs(b) > 3 else METAL[3 if a + b < 0 else 1]) for a in range(-3, 4) for b in range(-3, 4) if abs(a) + abs(b) < 5]
    for x, y in ((-36, 37), (36, 37), (-32, 71), (32, 71)): r[cx + x, y] = O; r[cx + x - 1, y - 1] = A[4]
    if son: # çatlaklar ve ezik
        for pts in (((8, -17), (11, -12), (7, -9), (13, -4), (11, 0)), ((-37, -8), (-33, -4), (-35, 1), (-31, 5)), ((22, 23), (19, 26), (23, 28))):
            for (a, b), (e, f) in zip(pts, pts[1:]):
                n = max(abs(e - a), abs(f - b)); [r.__setitem__((cx + round(a + (e - a) * i / n), 54 + round(b + (f - b) * i / n)), W if abs(a) < 20 else O) for i in range(n + 1)]
    return r
# ---- eller: Mickey eldiveni değil, kablolu metal eldiven; 64x64
def el(tip, k, ters=0, sag=0): # ters: bilek yukarıda (yere vuran), sag: sağ el
    yer = lambda x, y: (63 - x if sag else x, 63 - y if ters else y); s = S(yer); A = ramp(AC[k])
    s.kap([(32, 62, 2.4), (32 + 2, 66, 2.4), (30, 70, 2.4)], KOYU)
    if tip == 'acik':
        for a, b, e, f in ((15, 30, 9, 12), (26, 26, 24, 5), (38, 26, 40, 6), (48, 31, 54, 14)): s.kap([(a, b, 5.6), ((a + e) / 2, (b + f) / 2, 5.4), (e, f, 5)], A)
        s.kap([(14, 47, 6.5), (5, 38, 5.6), (1, 30, 4.8)], A)
        s.kap([(24, 38, 13), (40, 38, 13), (36, 46, 12), (28, 46, 12)], A)
    else:
        s.kap([(22, 34, 16), (43, 34, 16), (40, 42, 13), (25, 42, 13)], A)
        for i in range(4): x = 13 + i * 12.6; s.kap([(x, 23 + (i in (0, 3)) * 2, 6.6), (x + (i - 1.5) * -.6, 36 + (i in (0, 3)) * -1, 6)], A)
        s.kap([(8, 44, 6), (20, 47, 6), (32, 46, 5.6)], A)
    s.kutu(lambda y: (17, 47), 54, 62, METAL)
    r = s.bitir()
    for x in (21, 32, 43): a, b = yer(x, 58); r[a, b] = O; r[a, b - 1] = METAL[4]
    if tip == 'acik': # avuç çizgileri
        for pts in (((20, 40), (28, 37), (38, 38), (45, 35)), ((22, 47), (27, 43), (30, 47), (31, 51))):
            for (a, b), (e, g) in zip(pts, pts[1:]): n = max(abs(e - a), abs(g - b)); [r.__setitem__(yer(a + round((e - a) * i / n), b + round((g - b) * i / n)), A[1]) for i in range(n + 1)]
    return r
if __name__ == '__main__':
    from maskot import save
    from sahne_ortak import sheet
    P = sheet('Player', 48)[0]; mx, my = min(a for a, _ in P), max(b for _, b in P)
    yaz = lambda c, p: save([[tuple(map(int, q)) for q in r] for r in c.a], OUT + p, 3)
    c = C(3 * 128, 2 * 128, '262A3A')
    for i, (ad, k, a) in enumerate(YUZ): c.d(govde(ad, k, a), 12 + i % 3 * 128, 8 + i // 3 * 128)
    yaz(c, '1_yuzler.png')
    c = C(4 * 84, 88, '262A3A')
    for i, (t, k) in enumerate((('yumruk', 'r'), ('acik', 'r'), ('yumruk', 'w'), ('acik', 'w'))): c.d(el(t, k), 10 + i * 84, 6)
    yaz(c, '2_eller.png')
    c = C(480, 270, '14141E')
    for (a, b), v in sheet('BossRoomDev', 608)[0].items(): c.p(a - 64, b - 58, v)
    def golge(x, y, a, b): [c.sh(x + i, y + j, .4) for i in range(-a, a + 1) for j in range(-b, b + 1) if (i / a) ** 2 + (j / b) ** 2 <= 1]
    golge(240, 158, 34, 6); golge(126, 206, 26, 6); golge(350, 128, 24, 5)
    def kablo(x0, y0, x1, y1, sark): # elden gövdeye
        n = 160
        for q in ((0, O, 3), (1, KOYU[2], 2)):
            for i in range(n + 1): t = i / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sark * 4 * t * (1 - t); [c.p(int(x) + a, int(y) + b, q[1]) for a in range(-q[2] // 2 + 1, q[2] // 2 + 1) for b in range(-q[2] // 2 + 1, q[2] // 2 + 1)]
    kablo(123, 138, 214, 124, -16); kablo(350, 116, 266, 124, 26)
    c.d(govde('sunucu', 'r', 0), 188, 38); c.d(el('yumruk', 'r', ters=1), 94, 146); c.d(el('acik', 'r', sag=1), 318, 50); c.d(P, 262 - mx, 232 - my)
    yaz(c, '3_oyun_boyu.png')
