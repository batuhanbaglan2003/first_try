# Yeni ev etkileşimlerinin taslağı (5. paket): her etkileşim bir satır, kareleri yan yana. Zemin odaların 3 kat büyük çıktısı.
# python Tools/aseprite/task_5d/esya/etkilesim2.py <oda png klasörü> → docs/mockups/5d/etkilesim/
import math, os, random, sys
from sahne_ortak import sheet
from donus import load
from maskot import save
SRC, D = sys.argv[1], 'docs/mockups/5d/etkilesim/'; os.makedirs(D, exist_ok=True)
X = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(h, str) else h
O = '1A1420'
class P: # üstüne çizilen oda parçası
    def __init__(s, name): s.a = [r[:] for r in name] if isinstance(name, list) else load(f'{SRC}/{name}.png')
    def cp(s): return P(s.a)
    def p(s, x, y, k):
        x, y = round(x), round(y)
        if 0 <= y < len(s.a) and 0 <= x < len(s.a[0]): s.a[y][x] = tuple(int(max(0, min(255, v))) for v in X(k)[:3])
    def r(s, x, y, w, h, k): [s.p(x + i, y + j, k) for j in range(round(h)) for i in range(round(w))]
    def box(s, x, y, w, h, k, hi=None, lo=None):
        s.r(x, y, w, h, O); s.r(x + 1, y + 1, w - 2, h - 2, k); hi and s.r(x + 1, y + 1, w - 2, 1, hi); lo and s.r(x + 1, y + h - 2, w - 2, 1, lo)
    def art(s, x, y, t, pal): [s.p(x + i, y + j, pal[ch]) for j, r in enumerate(t.split()) for i, ch in enumerate(r) if ch != '.']
    def mul(s, x, y, f): x, y = round(x), round(y); s.a[y][x] = tuple(int(min(255, v * f)) for v in s.a[y][x])
    def crop(s, x, y, w, h): return [r[x:x + w] for r in s.a[y:y + h]]
    def cut(s, x, y, w, h, f=lambda v: True): return {(i, j): s.a[y + j][x + i] for j in range(h) for i in range(w) if f(s.a[y + j][x + i])}
    def put(s, d, x, y): [s.p(x + i, y + j, v) for (i, j), v in d.items()]
    def clone(s, x, y, w, h, dx, dy=0): t = s.crop(x + dx, y + dy, w, h); [s.p(x + i, y + j, t[j][i]) for j in range(h) for i in range(w)]
def note(c, x, y): c.art(x, y, '..nnn ..n.n ..n.n .nn.nn .nn.nn', {'n': 'FFE49A'})
def steam(c, x, y, r=2): [c.p(x + i, y + j, tuple(v * .35 + 160 for v in c.a[round(y) + j][round(x) + i])) for j in range(-r, r + 1) for i in range(-r, r + 1) if i * i + j * j <= r * r + 1]
def dust(c, x, y): c.art(x, y, '.aa.. aaab. .bb..', {'a': 'D8C8B4', 'b': 'A8968A'})
ROWS = []
def add(sheet_, fr, x, y, w, h): ROWS.append((sheet_, [f.crop(x, y, w, h) for f in fr]))
# ---- ipucu çizimleri: çocuğun pastel boya resimleri
def draw(k, small=False):
    rnd = random.Random(k); W, H = 64, 48; c = P([[(0, 0, 0)] * W for _ in range(H)]); c.r(0, 0, W, H, O); c.r(1, 1, W - 2, H - 2, 'F4ECD8'); [c.p(rnd.randrange(1, W - 1), rnd.randrange(1, H - 1), 'E6DAC0') for _ in range(70)]
    def ln(x0, y0, x1, y1, col, t=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        for i in range(n + 1): [c.p(x0 + (x1 - x0) * i / n + a, y0 + (y1 - y0) * i / n + (rnd.random() < .12), col) for a in range(t)]
    def blob(x, y, a, b, col, dk):
        for j in range(-b, b + 1):
            for i in range(-a, a + 1):
                q = (i / a) ** 2 + (j / b) ** 2
                if q <= 1.05: c.p(x + i, y + j, dk if q > .72 else col if (i + j) % 4 else 'F4ECD8')
    def kid(x, y): blob(x, y, 3, 3, 'F0C8A0', '6A4630'); ln(x, y + 4, x, y + 9, 'E08838', 2); ln(x, y + 9, x - 2, y + 13, '4A5A78'); ln(x + 1, y + 9, x + 3, y + 13, '4A5A78'); ln(x - 3, y + 6, x + 4, y + 6, 'E08838')
    def arrow(x0, y0, x1, y1, col): ln(x0, y0, x1, y1, col, 2); s = 1 if x1 > x0 else -1; [ln(x1, y1, x1 - 4 * s, y1 + d, col, 2) for d in (-4, 4)]
    if k == 'r': # Dev duvara çarpınca başı döner
        c.r(53, 4, 7, 40, 'A87860'); [ln(53, y, 59, y, '6E4838') for y in range(6, 44, 6)]
        blob(42, 25, 9, 10, 'E06058', '9A2C30'); blob(33, 29, 4, 4, 'E06058', '9A2C30'); blob(50, 30, 4, 4, 'E06058', '9A2C30'); [(ln(x - 2, y - 2, x + 2, y + 2, '3A2028'), ln(x + 2, y - 2, x - 2, y + 2, '3A2028')) for x, y in ((38, 22), (46, 22))]
        for x, y in ((32, 9), (41, 6), (50, 9)): ln(x - 3, y, x + 3, y, 'E8A828'); ln(x, y - 3, x, y + 3, 'E8A828')
        [ln(8 + i * 3, 18 + i * 7, 26, 18 + i * 7, 'C89088') for i in range(3)]; kid(10, 30 - 25 + 2)
    if k == 'b': # Vezir'in ışınından sütunun arkasına saklan
        blob(12, 27, 6, 10, '6088D8', '2C4488'); c.art(6, 8, 'b..b..b bb.b.bb bbbbbbb bbbbbbb', {'b': 'E0B040'}); c.p(14, 23, '1A2040'); c.p(10, 23, '1A2040'); [ln(20, 26 + i, 36, 26 + i, '58B0F0') for i in (0, 1, 2)]; [ln(36, 27, 36 - a, 27 + b, '58B0F0') for a, b in ((4, -7), (4, 7), (2, -10), (2, 10))]
        c.r(38, 7, 9, 36, 'A8A49C'); [ln(38, y, 46, y, '6E6A68') for y in (7, 12, 38, 42)]; ln(38, 7, 38, 42, '6E6A68'); ln(46, 7, 46, 42, '6E6A68'); kid(54, 22)
    if k == 'y': # Yarışçı'nın izine basma
        for i in range(44): y = 34 - 8 * math.sin(i / 44 * math.pi); c.r(6 + i, y, 1, 3, 'F0C030' if i % 5 else 'FFF0A0'); i % 6 == 0 and ln(6 + i, y - 2, 8 + i, y - 6, 'E89020')
        blob(50, 31, 8, 5, 'F0C030', '9A7018'); [blob(x, 37, 2, 2, '3A3440', '1A1420') for x in (45, 55)]; c.r(50, 27, 5, 3, '90C0E0'); kid(24, 6); ln(14, 40, 24, 44, 'D04848', 2); ln(24, 40, 14, 44, 'D04848', 2)
    if k == 'g': # Mantar havadayken gölgesinden kaç
        blob(24, 12, 13, 7, '58A858', '245C38'); [blob(x, y, 2, 1, 'F4ECD8', 'D8E8C0') for x, y in ((18, 11), (26, 8), (31, 13))]; c.r(19, 19, 11, 6, 'E8D8B0'); c.p(22, 21, '1A2040'); c.p(27, 21, '1A2040'); [ln(x, 27, x, 32, '88A888') for x in (17, 24, 31)]
        blob(24, 40, 13, 3, '8A8490', '5A5464'); kid(44, 28); arrow(50, 38, 58, 38, 'D04848')
    return c.a
MINI = dict(r='............ .....rrr.nn. .c..rrrr.nn. ooo.rrrrrnn. .o...rrr.nn. .b.b.r.r.nn. ............', b='............ .bb.....n... bbbb....n.c. bbbbllllnooo bbbb....n.o. .bb.....nb.b ............', y='............ ....c....... ...ooo...yy. ....o...yyyy ..yyyyyykyky yy.......... ............', g='............ ..ggg....... .ggggg...c.. ..www...ooo. .........o.. .kkkkk..b.b. ............')
def mini(c, k, x, y, w=12, h=9): # duvardaki küçük hâli
    c.box(x, y, w + 2, h + 2, 'F4ECD8', 'FFFAEC'); c.art(x + 1, y + 1 + (h - 7) // 2, MINI[k], dict(r='D85A50', b='4E78D0', y='E8B020', g='4E9A50', o='E08838', c='D8A078', n='948C88', l='58B0F0', w='D8C8A0', k='5A5464'))
# ---- 1-5 çocuğun odası
H = P('HomeRoom'); B = P('HomeBack')
def lampoff():
    c = H.cp()
    for y in range(120, 232):
        for x in range(4, 96): d = math.hypot(x - 20, (y - 172) * 1.2); d < 74 and c.mul(x, y, .52 + .48 * (d / 74) ** 1.6)
    for y in range(164, 178):
        for x in range(10, 30):
            v = H.a[y][x]
            if v[0] > 200 and v[1] > 130: m = sum(v) / 3; c.p(x, y, (m * .62, m * .58, m * .56))
    return c
def bearset():
    q = H.cut(25, 142, 14, 16, lambda v: v[0] > v[2] * 1.32 or sum(v) < 150); b = H.cp(); [b.p(25 + i, 142 + j, 'E2DCD0' if 25 + i < 35 else H.a[142 + j][39]) for i, j in q]; [b.p(x, y, 'E9E4DA' if x < 33 else 'D6D0C4' if x < 35 else H.a[140][x]) for y in range(143, 159) for x in range(28, 40)]
    def f(dy, sq=0, arm=0):
        c = b.cp(); d = {(i, j + (sq if j < 7 else 0)): v for (i, j), v in sorted(q.items(), key=lambda e: -e[0][1])}; c.put(d, 25, 142 - dy)
        if arm: a = 'A8703C'; y = 142 - dy; c.r(35, y + 4 - arm, 4, 7, O); c.r(36, y + 5 - arm, 2, 6, a); c.r(36, y + 5 - arm, 2, 2, 'D8A468')
        return c
    return [f(0), f(0, 2), f(6), f(3, 0, 1), f(0, 0, 3), f(0)]
def drawer(n): # yandan: çekmece sağa açılır, içi üstten görünür
    c = H.cp(); x = 33; w = 4 + n
    c.r(x, 191, w + 2, 9, O); c.r(x, 192, w, 7, 'A06C3E'); c.r(x, 192, w, 1, 'C99A66'); c.r(x, 198, w, 1, '6E4628'); c.r(x + w, 194, 2, 3, 'E0BE78')
    if n > 4:
        c.r(x, 188, w, 4, O); c.r(x, 189, w - 1, 3, '2A1A18')
        n > 9 and (c.art(x + 1, 184, '.######. #ssmskk# #sddskk# #rrgg.k# ', {'#': 'E8E0D0', 's': 'A8C4CC', 'm': '6A4630', 'd': '4A6A9A', 'r': 'BE4A44', 'g': '7A9A58', 'k': 'C8CCD4', '.': 'E8E0D0'}), [c.p(x + a, 190, k) for a, k in ((10, '58B0F0'), (12, 'E0585A'), (11, '58C070'))], c.art(x + 9, 188, '.##.. #bb#. #bb##', {'#': O, 'b': '58B0F0'}))
    return c
def ball(c, x, h, t): # kırmızı beyaz top, yerde
    [c.mul(x + i, 206 + j, .7) for j in range(-1, 2) for i in range(-5, 6) if (i / 5.5) ** 2 + (j / 1.5) ** 2 <= 1]
    for j in range(-6, 7):
        for i in range(-6, 7):
            r = math.hypot(i, j)
            if r > 6.2: continue
            u = i * math.cos(t) + j * math.sin(t); c.p(x + i, 200 - h + j, O if r > 5.2 else ('F4ECDC' if abs(u) < 1.8 else 'D05A4C') if i + j < 3 else ('C8BCAC' if abs(u) < 1.8 else '9A3A34'))
    c.p(x - 2, 197 - h, 'FFFFFF'); return c
cas = P('HomeCastle')
def castle_(st): # küpler dağılır, kendi kendine değil: E ile yeniden dizilir
    c = H.cp(); c.clone(224, 164, 48, 36, 0); [c.p(x, y, B.a[y][x]) for y in range(164, 202) for x in range(224, 272)]
    BL = [('B4584A', 'D87A68', 229, 196), ('5A8C54', '84B47A', 256, 196), ('4E6EA8', '7C9CD0', 229, 188), ('D0A038', 'F0C868', 256, 188), ('5A8C54', '84B47A', 243, 183)]; T = {1: [(229, 196, 0), (257, 196, 0), (224, 190, 1), (262, 189, 1), (243, 190, 0)], 2: [(230, 197, 0), (258, 198, 0), (221, 200, 1), (269, 200, 1), (243, 199, 0)]}[st]
    if st == 1: c.r(236, 190, 19, 4, O); c.r(237, 191, 17, 2, 'D8B088')
    if st == 2: c.r(236, 203, 19, 4, O); c.r(237, 204, 17, 2, 'D8B088'); dust(c, 226, 186); dust(c, 262, 184); dust(c, 248, 188)
    for (k, l, _, _), (x, y, t) in zip(BL, T): c.box(x, y - 9, 10, 10, k, l)
    for x, y, k in (((232, 172, 'D87A68'), (260, 170, '8CA4CC')) if st == 1 else ((238, 192, 'D87A68'), (252, 194, '8CA4CC'))): [(c.r(x - i // 2 - 1, y + i, 3 + i // 2 * 2, 1, O), i and c.r(x - i // 2, y + i, 1 + i // 2 * 2, 1, k)) for i in range(6)]
    return c
add('oda', [H, lampoff(), H], 6, 136, 66, 72); add('oda', [drawer(0), drawer(5), drawer(14)], 6, 160, 66, 46); add('oda', bearset(), 14, 132, 40, 32)
add('oda', [ball(H.cp(), x, h, x * .17) for x, h in ((112, 0), (124, 11), (139, 0), (150, 6), (162, 0))], 100, 178, 72, 34); add('oda', [H, castle_(1), castle_(2), H], 214, 162, 66, 48)
# ---- 6-8 koridor ve salon
K = P('EvKoridor'); KID = sheet('PlayerHome', 16)
def mir(k, dx=0): # ayna: içi x 388-401, y 22-46
    c = K.cp(); g = c.cut(387, 21, 14, 24)
    if k is None: return c
    [c.p(387 + i, 21 + j, ('8EA2C4' if j < 12 else '7E92B8')) for (i, j), v in g.items() if sum(v) > 330]
    for (i, j), v in KID[0].items():
        x, y = 386 + i + dx, 23 + j
        if 388 <= x < 400 and 23 <= y < 44: c.p(x, y, tuple(a * .72 + b * .28 for a, b in zip(v, X('8EA2C4'))))
    if k == 2: q = [(x, y) for y in range(32, 38) for x in range(394, 400) if sum(c.a[y][x]) < 330]; [c.p(x, y, c.a[y][x - 2]) for x, y in q]; c.r(395, 35, 4, 1, '4A3A4C'); c.r(392, 38, 4, 1, 'A85A58') # tek gözünü kırpar
    if k == 3: rnd = random.Random(3); [c.p(388 + rnd.randrange(12), 23 + rnd.randrange(21), rnd.choice(('FFFFFF', 'C8D4E0', '5A6A80'))) for _ in range(130)]
    return c
shoe = K.cut(382, 68, 10, 6, lambda v: v[0] > 90 and (v[0] > v[1] * 1.6 or min(v) > 170))
def shoes(x, y, back=False):
    c = K.cp(); [c.p(382 + i, 68 + j, '2A1C1E') for i, j in shoe]; q = {(i + a, j + b): X(O) for i, j in shoe for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))}; c.put({**q, **shoe}, x, y); return c
add('koridor', [mir(None), mir(1), mir(2, 0), mir(3)], 374, 12, 44, 44); add('koridor', [K, shoes(376, 66), shoes(369, 84), shoes(362, 88)], 352, 58, 62, 40)
V = P('EvSalon')
def buf(n): # büfe: sol kapak açılır; içinde kutu oyunları ve tabaklar
    c = V.cp(); x, y, w, h = 269, 78, 24, 24
    c.r(x, y, w, h, O); c.r(x + 1, y + 1, w - 2, h - 2, '2A1A18'); c.r(x + 1, y + 12, w - 2, 1, '8A5A38'); c.box(x + 3, y + 6, 14, 4, '4E78B8', '88B0E0'); c.box(x + 4, y + 3, 12, 4, 'C85048', 'F08870'); [c.box(x + 3 + i * 5, y + 15, 5, 8, 'E8ECF0') for i in range(2)]; c.box(x + 14, y + 17, 8, 6, 'D8B050', 'F4DC90'); w2 = {1: 12, 2: 5}[n]
    c.box(x - (3 if n == 2 else 0), y - 1, w2 + 1, h + 2, 'A06C3E', 'C99A66', '6E4628'); w2 > 6 and c.box(x + 3, y + 3, w2 - 5, h - 6, '8A5A38'); return c
add('koridor', [V, buf(1), buf(2)], 256, 60, 70, 48)
# ---- 9-10 mutfak
M = P('EvMutfak'); lid = M.cut(164, 53, 19, 6, lambda v: v[2] > v[0] * 1.15 or sum(v) < 170 or min(v) > 180)
def pot(h, s=0):
    c = M.cp(); 
    if h: c.clone(164, 53, 19, 6, 36); c.r(166, 59, 15, 1, O); c.r(167, 59, 13, 1, 'F0E0C0'); c.put(lid, 164 + s, 53 - h)
    for i, (a, b) in enumerate(((168, 48), (176, 44), (171, 38))[:h]): steam(c, a + s, b - i, 2 if i else 1)
    return c
def cal(n): # takvim yaprağı kalkar, arkasından çizim çıkar
    c = M.cp(); x, y = 192, 24
    if n: mini(c, 'y', x - 1, y + 4)
    if n == 1: c.r(x - 1, y + 6, 14, 5, O); c.r(x, y + 7, 12, 3, 'FFF8E6')
    if n == 2: c.r(x, y - 5, 12, 6, O); c.r(x + 1, y - 4, 10, 4, 'E8E0CC')
    return c
add('mutfak', [M, pot(1), pot(3, 1), pot(2, -1), M], 146, 26, 48, 44); add('mutfak', [M, cal(1), cal(2)], 180, 12, 36, 32)
# ---- 11-12 banyo
N = P('EvBanyo'); tow = N.cut(181, 26, 13, 19, lambda v: v[2] - v[0] > 75 or sum(v) < 200)
def towel(n):
    c = N.cp(); c.clone(180, 29, 15, 22, -32)
    n and mini(c, 'b', 180, 31)
    if n == 1: c.put({(i + (j // 5), j + 4): v for (i, j), v in tow.items() if j > 2}, 181, 26)
    if n == 2: c.r(178, 72, 18, 7, O); c.r(179, 73, 16, 5, '5A88B8'); c.r(181, 72, 9, 1, '88B4DC'); c.r(180, 76, 14, 1, '3E6494')
    return c
def roll(n): # rulo dönerek yere boşalır, yerde kıvrılır
    c = N.cp(); x = 182; L_ = 5 + n * 5
    if n > 2: # yerdeki şerit: tek parça, dalgalı
        W_ = (n - 2) * 13; Y = lambda i: 92 + round(1.6 * math.sin(i * .55))
        [c.r(x - 1 - i, Y(i) - 1, 3, 7, O) for i in range(W_)]; [(c.r(x - i, Y(i), 1, 5, 'FFF8F0' if math.cos(i * .55) > -.3 else 'E0D8D0')) for i in range(W_)]; [c.r(x - i, Y(i), 1, 5, 'CFC6BE') for i in range(8, W_, 9)]
    if n: L_ = min(L_, 24); c.r(x - 1, 72, 7, L_ + 1, O); c.r(x, 72, 5, L_, 'FFF8F0'); c.r(x + 4, 72, 1, L_, 'D8D0C8'); [c.r(x, 76 + j, 5, 1, 'DCD2CA') for j in range(2, L_ - 4, 6)]; n > 2 and c.r(x, 72 + L_ - 1, 5, 2, 'FFF8F0')
    return c
add('banyo', [N, towel(1), towel(2)], 166, 18, 44, 66); add('banyo', [N, roll(1), roll(3), roll(4)], 154, 54, 52, 48)
# ---- 13-15 anne babanın odası
Q = P('EvYatak')
def music(n): # makyaj masasındaki kutu: kapağı arkaya açılır, dansçı döner
    c = Q.cp(); x, y = 240, 67
    c.box(x - 1, y - 9, 12, 10, '7A2830', 'E88874'); c.r(x + 1, y - 7, 8, 7, 'F0D8C0'); c.r(x + 1, y - 7, 8, 1, 'C8A890'); c.box(x - 1, y, 12, 5, 'BE4A44', 'E88874', '8A2E34'); c.r(x + 4, y + 2, 2, 2, 'F0D898')
    c.art(x + 2, y - 9, ('..k.. ..s.. s.p.s .sps. ..p.. .ppp. ppppp ..s.. ..s..', '..k.. ..s.. .sps. .sps. ..p.. .ppp. .ppp. ..s.. ..s..', 's.k.s s.s.s .sps. ..p.. ..p.. .ppp. ppppp ..s.. ..s..')[n], {'k': '4A3028', 's': 'D8A080', 'p': 'E06890'}); [note(c, *q) for q in (((229, 50),), ((230, 42), (251, 50)), ((226, 36), (250, 40)))[n]]; return c
def drw(n): # sağ komodinin üst çekmecesi
    c = Q.cp(); x, y = 182, 73
    if n: c.r(x, y, 16, 3, O); c.r(x + 1, y + 1, 14, 2, '2A1A18'); c.box(x - 1, y + 1 + n * 2, 18, 8, 'A06C3E', 'C99A66', '6E4628'); c.r(x + 6, y + 4 + n * 2, 4, 2, 'F0D898'); n > 1 and mini(c, 'r', x + 1, y - 6)
    return c
wt = Q.cut(36, 118, 20, 15, lambda v: abs(v[0] - v[2]) < 60 and v[2] >= v[0] - 4)
def dumb(h, s=0):
    c = Q.cp(); [c.p(36 + i, 118 + j, Q.a[118 + j - 0][60 + i % 4]) for i, j in wt]; c.put(wt, 36 + s, 118 - h)
    [c.p(a, b, c.a[b][a - 14]) for b in range(131, 134) for a in range(38, 58) if sum(c.a[b][a]) < 120] if h else None
    if h == 0: [dust(c, a, 128) for a in (29, 57)]
    return c
add('yatak', [Q, music(0), music(1), music(2)], 200, 32, 58, 62); add('yatak', [Q, drw(1), drw(2)], 170, 56, 40, 40); add('yatak', [Q, dumb(1, 1), dumb(2, -1), dumb(0)], 24, 104, 48, 36)
# ---- 16-17 çamaşırlık
Z = P('EvCamasir'); bx = Z.cut(80, 27, 11, 13)
def det(n):
    c = Z.cp()
    c.clone(80, 27, 11, 13, 14); mini(c, 'g', 78, 29); c.put(bx, 80 - (5, 14)[n - 1], 27); return c # kutu sola kayar, raftan taşmaz
def bucket(n):
    c = Z.cp(); rnd = random.Random(n)
    F = [(107, 76, 2), (111, 74 - n % 2, 3), (116, 75, 3), (119, 76, 2)]; [c.p(a + u, b + v, O) for a, b, q in F for v in range(-q - 1, q + 2) for u in range(-q - 1, q + 2) if math.hypot(u, v) <= q + 1.2 and b + v < 79]; [c.p(a + u, b + v, 'FFFFFF' if u + v < 1 else 'D0E8F4') for a, b, q in F for v in range(-q, q + 1) for u in range(-q, q + 1) if math.hypot(u, v) <= q + .3 and b + v < 79]
    for i in range(3 + n * 3): x, y, r = 104 + rnd.randrange(20), 72 - rnd.randrange(8 + n * 13), rnd.choice((1, 2, 2)); [c.p(x + a, y + b, 'E8F8FF' if a + b < 0 else 'A8D8F0') for b in range(-r, r + 1) for a in range(-r, r + 1) if abs(math.hypot(a, b) - r) < .6]
    return c
add('camasir', [Z, det(1), det(2)], 60, 18, 56, 36); add('camasir', [Z, bucket(0), bucket(1), bucket(2)], 92, 34, 44, 62)
# ---- sayfalar: solda sıra numarası
NUM = {n: t.split() for n, t in zip('0123456789', ('### #.# #.# #.# ###', '.#. ##. .#. .#. ###', '### ..# ### #.. ###', '### ..# ### ..# ###', '#.# #.# ### ..# ..#', '### #.. ### ..# ###', '### #.. ### #.# ###', '### ..# ..# .#. .#.', '### #.# ### #.# ###', '### #.# ### ..# ###'))}
BG = (30, 28, 38)
def page(rows, path, k=4, first=1):
    W = max(sum(len(f[0]) + 3 for f in r) for r in rows) + 16; out = [[BG] * W for _ in range(3)]
    for n, r in enumerate(rows):
        h = len(r[0]); g = [[BG] * W for _ in range(h + 4)]
        for a, ch in enumerate(str(first + n)): [g[2 + j].__setitem__(4 + a * 4 + i, (240, 232, 214)) for j, l in enumerate(NUM[ch]) for i, q in enumerate(l) if q == '#']
        x = 14
        for f in r:
            for j in range(h): g[j][x:x + len(f[0])] = f[j]
            x += len(f[0]) + 3
        out += g
    save(out, path, k)
names = [r[0] for r in ROWS]
for i, s in enumerate(('oda', 'koridor', 'mutfak', 'banyo', 'yatak', 'camasir')): page([r[1] for r in ROWS if r[0] == s], f'{D}{i + 1}_{s}.png', 4, names.index(s) + 1)
allr = []
for i, q in enumerate(('oda', 'koridor', 'mutfak', 'banyo', 'yatak', 'camasir')): allr += load(f'{D}{i + 1}_{q}.png', 4)
m = max(map(len, allr)); save([r + [BG] * (m - len(r)) for r in allr], D + '0_hepsi.png', 3)
a = [draw(k) for k in 'rbyg']; page([a[:2], a[2:]], D + '7_ipucu_cizimleri.png', 6)
