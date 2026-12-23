# Üç farklı oda denemesi: girintili, çatı katı, yeşil 90'lar. Proje klasöründen: python Tools/aseprite/task_5d/esya/odalar.py
# İnternet taramasından çıkan kurallar: oda dikdörtgen değil ve duvarı kalın; tek baskın renk + tek vurgu; gölge mora kayar; eşyalar üst üste biner; büyük sakin alanlar.
import oda as A_
from oda import *
import yatak
def tint(c, x, y, a, col='1E1634'): c.mix(x, y, col, a)
def ell2(c, cx, cy, rx, ry, k=.6):
    for j in range(-ry, ry + 1):
        for i in range(-rx, rx + 1):
            q = (i / rx) ** 2 + (j / ry) ** 2
            if q <= 1: tint(c, cx + i, cy + j, (1 - k) * (1 if q < .6 else .5))
def under2(c, x, b, w, d=6):
    for j in range(-3, d):
        for i in range(-2, w + 6): tint(c, x + i, b + j, (.55 if j < 1 else .42 if j < 3 else .2) if 0 <= i < w + 3 else .2)
A_.under, A_.ell = under2, ell2
class Room: # sütun sütun: tavan, zemin çizgisi, alt sınır
    def __init__(s, w, h, x0, x1, top, fl, bot): s.w, s.h, s.x0, s.x1, s.top, s.fl, s.bot = w, h, x0, x1, top, fl, bot
    def inside(s, x, y): return s.x0 <= x < s.x1 and s.top(x) <= y < s.bot(x)
def frame(c, R, cap): # kalın duvar: dış çizgi, gövde, içe bakan ışıklı kenar
    o, d, m, l = cap; T = 7; ins = {(x, y) for x in range(R.x0, R.x1) for y in range(R.top(x), R.bot(x))}
    c.r(0, 0, R.w, R.h, '0E0B16')
    dist = {q: 0 for q in ins}; cur = ins
    for n in range(1, T + 1):
        nx = set()
        for x, y in cur:
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    q = (x + a, y + b)
                    if q not in dist: dist[q] = n; nx.add(q)
        cur = nx
    for (x, y), n in dist.items():
        if n: c.p(x, y, o if n in (1, T) else l if n == 2 else d if n == T - 1 else m)
    for x in range(R.x0 - T, R.x1 + T): # alt kenarın ön yüzü
        y = max(b for a, b in dist if a == x)
        for j in range(4): c.p(x, y + j, d if j < 3 else o)
def fill_room(c, R, wall, floor):
    for x in range(R.x0, R.x1):
        t, f, b = R.top(x), R.fl(x), R.bot(x)
        for y in range(t, f): c.p(x, y, wall(x, y - t, f - y))
        for y in range(f, b): c.p(x, y, floor(x, y))
        for j in range(8): tint(c, x, f + j, .42 - j * .05); tint(c, x, t + j, .30 - j * .035)
    for x in range(R.x0, R.x1): # köşeler ve girinti kenarları
        for s in range(1, 7):
            for q in (x - s, x + s):
                for y in range(R.top(x), R.bot(x), 1):
                    if not R.inside(q, y) and (R.inside(q + (1 if q < x else -1), y)): tint(c, x, y, .30 - s * .045)
def planks(tones, line, h=8, seed=5, far=420): # sakin tahta zemin: az ek yeri, seyrek damar
    rnd = random.Random(seed); rows_ = {}
    def f(x, y):
        n, j = divmod(y, h)
        if n not in rows_:
            r = []; a = -rnd.randrange(60)
            while a < far: L = rnd.randrange(64, 110); r.append((a, a + L, X(rnd.choice(tones)), [(a + rnd.randrange(L), rnd.randrange(6, 16), rnd.randrange(2, h - 2)) for _ in range(2)])); a += L
            rows_[n] = r
        for a, e, t, g in rows_[n]:
            if a <= x < e:
                if j == h - 1 or x == a: return X(line)
                k = 1.08 if j == 0 else 1
                for u, L, v in g:
                    if v == j and u <= x < u + L: k = .93
                return tuple(v * k for v in t)
    return f
def rug2(c, cx, y, w, h, P, rnd_=False): # P: kenar, şerit, zemin, vurgu
    e_, s_, z, v = P; b = y + h // 2
    for j in range(h + 3):
        for i in range(-2, w + 4):
            if rnd_ and (((i - w / 2) / (w / 2 + 2)) ** 2 + ((j - 2 - h / 2) / (h / 2 + 2)) ** 2) > 1: continue
            tint(c, cx - w // 2 + i, y + j, .35)
    for j in range(h):
        for i in range(w):
            u, q = (i - w / 2 + .5) / (w / 2), (j - h / 2 + .5) / (h / 2)
            if rnd_:
                r = (u * u + q * q) ** .5
                if r > 1: continue
                k = e_ if r > .93 else s_ if r > .84 else z if r > .60 else v if r > .54 else z if r > .2 else s_
            else:
                e = min(i, w - 1 - i, j, h - 1 - j); k = e_ if e < 2 else s_ if e < 5 else v if e == 5 else z
                if e > 9 and (i - w // 2) % 16 == 0 and (j - h // 2) % 12 == 0: k = v
                if e in (3,) and (i + j) % 6 < 3: k = v
            c.p(cx - w // 2 + i, y + j, tuple(t * (.95 if j % 2 else 1.02) for t in X(k)))
    if not rnd_:
        for j in range(1, h - 1, 2): c.r(cx - w // 2 - 3, y + j, 3, 1, 'BCAE92'); c.r(cx + w // 2, y + j, 3, 1, 'BCAE92')
def win3(c, m, y, ev, cur=('8A3F40', 'A5524C', '6E3036')): # A_.window, istenen yükseklikte
    old = A_.M; A_.M = y - 14; t = C(); A_.window(t, m, ev); A_.M = old; q = {X(a): X(b) for a, b in zip(('8A3F40', 'A5524C', '6E3036'), cur)}
    for k, v in t.d.items(): c.p(*k, q.get(tuple(v), v))
# --- yaşanmışlık parçaları
def plant2(c, x, b, s=1): # yerde saksı, iri yapraklı; 20x32
    ell2(c, x + 10, b, 9, 3); c.r(x + 4, b - 11, 13, 12, O); c.r(x + 5, b - 10, 11, 10, 'A8623E'); c.r(x + 5, b - 10, 11, 2, 'D08A5C'); c.r(x + 13, b - 8, 3, 8, '7A4430')
    for a, e, dx, L in ((10, 11, -1, 12), (10, 11, 1, 12), (9, 14, -1, 9), (11, 14, 1, 9), (10, 14, 0, 14)):
        for i in range(L):
            X_ = x + a + dx * i * 3 // 4; Y_ = b - e - i + (max(0, i - 7) if dx else 0); w = 4 if 2 < i < L - 3 else 2
            c.r(X_ - w // 2 - 1, Y_, w + 2, 2, '1E3428')
        for i in range(L):
            X_ = x + a + dx * i * 3 // 4; Y_ = b - e - i + (max(0, i - 7) if dx else 0); w = 4 if 2 < i < L - 3 else 2
            c.r(X_ - w // 2, Y_, w, 1, '5E8E5A'); c.p(X_ - (w // 2 if dx <= 0 else 0), Y_, '94BC78')
def clothes(c, x, b): # yere atılmış tişört 18x9
    ell2(c, x + 9, b, 10, 3); art(c, x, b, "..####....####.... .#aabb####aabb#... #aaaabbbbaaaabb#.. #abbaaaaaaabbabb#. .##aaaccaaaaab##.. ..#aabccbaaaabb#.. ..#aaabbaaaaaab##. ...############...", {'#': O, 'a': 'C8785A', 'b': '9A5446', 'c': 'EAD9A4'})
def slippers(c, x, b): 
    for a in (0, 8): art(c, x + a, b, ".####. #aabb# #aaab# #cccc# #cccc# .####.", {'#': O, 'a': '6E8CA8', 'b': '4C6684', 'c': '3A4A62'})
def ball(c, x, b): ell2(c, x + 5, b, 6, 2); art(c, x, b, "...####... .##hhaa##. .#hhaaaab# #wwwwwwwvv# #wwwwwwwvv# .#aaaaabb# .##aabbb#. ...####...".replace('#wwwwwwwvv# #wwwwwwwvv#', '#wwwwwwvv# #wwwwwwvv#'), {'#': O, 'h': 'F0B060', 'a': 'D08838', 'b': '94581E', 'w': 'F0E4CC', 'v': 'C8B898'})
def mags(c, x, b): # açık dergi ve kaset kutusu
    c.r(x, b - 6, 15, 7, O); c.r(x + 1, b - 5, 6, 5, '5F7C9C'); c.r(x + 8, b - 5, 6, 5, 'EDE5D0'); c.r(x + 2, b - 4, 4, 2, 'E0B040'); [c.r(x + 9, b - 4 + j * 2, 4, 1, '9A94A0') for j in range(2)]
def stack(c, x, b): # yerde yatık kitap yığını
    ell2(c, x + 8, b, 10, 3)
    for i, (k, w, o) in enumerate(((0, 16, 0), (1, 14, 1), (3, 15, 0), (2, 12, 2))): c.r(x + o, b - 4 - i * 3, w, 4, O); c.r(x + o + 1, b - 3 - i * 3, w - 2, 2, KS[k][1]); c.r(x + o + w - 4, b - 3 - i * 3, 3, 2, 'E4DAC2'); 
def garland(c, x0, x1, y, dip, bulbs): # ampul dizisi
    n = x1 - x0; P = []
    for i in range(n): Y_ = round(y + dip * (1 - ((i - n / 2) / (n / 2)) ** 2)); c.p(x0 + i, Y_, '241C28'); (P.append((x0 + i, Y_ + 1)) if i % 11 == 5 else None)
    for a, b in P: c.r(a - 1, b, 2, 3, 'FFE6A0'); c.p(a - 1, b, 'D89848'); bulbs.append((a, b + 1))
def pennants(c, x0, x1, y, dip):
    n = x1 - x0
    for i in range(n): Y_ = round(y + dip * (1 - ((i - n / 2) / (n / 2)) ** 2)); q = i % 10; c.p(x0 + i, Y_, 'D8CDB4'); h = 6 - 2 * abs(q - 4) + 1 if q < 9 else 0; [c.p(x0 + i, Y_ + 1 + j, ('B4584A', 'D0A048', '5E8AA0', '7A9A5E')[i // 10 % 4]) for j in range(max(0, h))]
def poster2(c, x, y): t = A_.posters; g = A_.DX, A_.M; A_.DX, A_.M = x + 22, y - 12; t(c); A_.DX, A_.M = g
def clock2(c, cx, cy):
    for j in range(-6, 7):
        for i in range(-6, 7):
            r = (i * i + j * j) ** .5
            if r <= 6.3: c.p(cx + i, cy + j, O if r > 5.4 else 'C2A05C' if r > 4.3 else 'F0E8D4')
    c.r(cx, cy - 3, 1, 4, '2A2430'); c.r(cx, cy, 3, 1, '2A2430')
def basket(c, x, b): # hasır sepet, içinden rulo kâğıt ve oyuncak
    ell2(c, x + 9, b, 11, 3); c.r(x + 3, b - 23, 4, 14, O); c.r(x + 4, b - 22, 2, 13, 'EDE5D0'); c.r(x + 9, b - 20, 4, 12, O); c.r(x + 10, b - 19, 2, 11, '6E8CA8'); c.r(x, b - 12, 18, 13, O); c.r(x + 1, b - 11, 16, 11, 'B08A54')
    for j in range(11):
        for i in range(16):
            if (i // 2 + j // 2) % 2: c.p(x + 1 + i, b - 11 + j, '8E6A3C')
    c.r(x + 1, b - 11, 16, 2, 'D0AC74')
def tvset(c, cx, by, on, w=92, have=''):
    under2(c, cx - w // 2, by, w); t = stand(c, cx, by, w); ba = t + 5
    for i in range(4): [tint(c, cx + 25 + i, ba - 1 - j, .35) for j in range(32)]
    tv(c, cx, ba, 48, 36, on, 0); tower(c, cx - w // 2 + 2, ba, (5, 2, 0, 1), (0, 1, 0, 1)); case(c, cx - 38, ba) if w > 95 else None; console_k(c, cx + w // 2 - 21, ba - 1, 'o'); return ba
def child_sit(c, cx, b, kg, kp, white=False):
    s = cocuk_ev.ACT[-1]; K = set()
    for j in range(24):
        for i in range(16):
            if s[j][i] != '.': q = (cx - 8 + i, b - 25 + j); c.p(*q, kp[s[j][i]]); K.add(q)
    return K
def ctrl(c, cx, y0, y1): # konsoldan mindere kol kablosu
    for i in range(y1 - y0): c.p(cx + round(3 * math.sin(i / 7)), y0 + i, '2A2430')
    pad(c, cx - 5, y1)
def beam_(R, ms, ev): # yere düşen eğik pencere ışığı
    def f(x, y):
        for m in ms:
            if not R.inside(m, y): continue
            r = y - R.fl(m) - 1; a = x - (m - 11) - r // 2
            if 0 <= r < 32 and 0 <= a < 22 and a not in (10, 11) and r not in (15, 16): return True
        return False
    return (0, 0, 1e6, 1e6, (1.0, .55, .20) if ev else (.42, .38, .20), .38 if ev else 1, f)
def finish(c, R, K, ev, lamps, wins, ba, cx, amb, bulbs=()):
    outline(c, K)
    scr = {(x, y) for x in range(cx - 17, cx + 17) for y in range(ba - 30, ba - 7)} if ev else set()
    SKY = {X(k) for k in '4A4C78 5E5482 7A5C84 9A6680 BC7672 D88C66 E8A868 F2C27C 3A3450 E8E0F0 7EB4D8 8CBEDC 9AC8E0 A8D0E4 B4D8E8 C4E0EA D4E8EC E0F0F0 6E9470 F4F8F8'.split()}
    win = {(m + i, y + j) for m, y in wins for i in range(-13, 13) for j in range(2, 36) if tuple(c.d.get((m + i, y + j), ())) in SKY} # yalnız gökyüzü
    out = {q for q in c.d if not (R.x0 - 8 <= q[0] < R.x1 + 8)}
    bl = {(a + i, b + j) for a, b in bulbs for i in (-1, 0) for j in (-1, 0, 1)}
    sh = set()
    L = [beam_(R, [m for m, _ in wins], ev)]
    if ev:
        for a, b, rx, ry, g in lamps: L.append((a, b, rx, ry, (.80, .50, .14), g, None))
        L += [(cx, ba + 20, 96, 64, (.26, .42, .54), 1, lambda x, y: y > ba - 2), (cx, ba - 18, 60, 44, (.20, .32, .44), .8, lambda x, y: y <= ba - 2)] + [(a, b, 15, 13, (.7, .42, .1), .8, None) for a, b in bulbs]
        for a, b, *_ in lamps: sh |= {(a + i, b + j) for i in range(-12, 13) for j in range(-8, 6) if (a + i, b + j) in c.d and q_in(c, a + i, b + j)}
    else: L += [(m, R.fl(m) + 6, 96, 78, (.24, .20, .08), 1, None) for m, _ in wins]
    light(c, amb if ev else (.98, .96, 1.0), L, scr | win | bl | sh)
def start(R): tv2.W, tv2.H = R.w, R.h; return C()
# --- 1: girintili oda. mavi-yeşil duvar, kiremit vurgu
def room1(kg, kp, ev):
    w = 332; cx = w // 2; x0, x1 = 10, w - 10; al = 95
    c_ = lambda x: abs(x - cx + .5) < al
    R = Room(w, 226, x0, x1, lambda x: 10 if c_(x) else 24, lambda x: 86 if c_(x) else 100, lambda x: 214 if abs(x - cx + .5) < 19 else 204)
    def wall(x, j, up_):
        if up_ == 1: return X('241E2C')
        if up_ <= 6: return X('C4B8A0' if up_ == 6 else 'A0957F')
        if up_ <= 20: return X('6A6474' if (x - cx) % 12 == 0 else 'A89E90' if (x - cx) % 12 == 1 else '938A80')
        if up_ <= 23: return X('CCC0A6' if up_ == 22 else '4A4656' if up_ == 21 else '8E8478')
        if j in (0, 1): return X('8A8478')
        k = (x - cx) % 16; return X('4F7078' if k < 8 else '466570') if k not in (0, 8) else X('5E8288')
    c = start(R); frame(c, R, ('17101C', '3E2C38', '5E4450', '9A7468')); fill_room(c, R, wall, planks(['735A56', '6C5452', '785F58'], '4A3840'))
    ws = [(cx - 72, 26), (cx + 72, 26)]; [win3(c, m, y, ev) for m, y in ws]
    for i in range(62): tint(c, cx - 30 + i, 34, .35); tint(c, cx - 30 + i, 35, .2)
    cabinet(c, cx, 12, '')
    sx, dx = x0 + 34, x1 - 32
    rug2(c, cx, 116, 118, 58, ('5E2E3C', '34506A', '94504A', 'D2AE78'))
    under2(c, sx - 25, 110, 50); kitaplik.body(c, sx, 42); kitaplik.fill(c, sx, 42)
    ba = tvset(c, cx, 100, ev, 96); ctrl(c, cx + 34, 101, 124)
    poster2(c, dx - 21, 30); under2(c, dx - 27, 116, 54); full3(c, dx, 116); lamp(c, dx + 10, 90, ev); ell2(c, dx + 1, 124, 11, 3); chair4(c, dx, 124)
    bed(c, x0 + 3, 170); stand_n(c, x0 + 4, 201)
    stack(c, x0 + 62, 196)
    chest(c, x1 - 38, 200); bag(c, x1 - 60, 150); ball(c, x1 - 54, 196)
    S.floor_toys(c, cx + 24, 192); mags(c, cx - 50, 166); basket(c, cx - 118 + 26, 104) if 0 else None
    cushion(c, cx - 18, 142, ('3E5A66', '5A7C88', '7C9CA6')); cushion(c, cx + 16, 142, ('4A6248', '6E8C62', '92AE80'))
    K = child_sit(c, cx - 18, 142, kg, kp)
    finish(c, R, K, ev, [(x0 + 14, 170, 78, 62, 1.0), (dx + 8, 92, 56, 44, .95)], ws, ba, cx, (.70, .66, .84)); return c, R
# --- 2: çatı katı. eğik tavan, mürdüm tahta duvar, ampuller, hardal vurgu
def room2(kg, kp, ev):
    w = 320; cx = w // 2; x0, x1 = 10, w - 10
    e = lambda x: min(x - x0, x1 - 1 - x)
    R = Room(w, 220, x0, x1, lambda x: 10 + max(0, 46 - e(x)), lambda x: 90, lambda x: 208 if abs(x - cx + .5) < 19 else 198)
    def wall(x, j, up_):
        if up_ == 1: return X('20161F')
        if up_ <= 5: return X('A98468' if up_ == 5 else '7E5C50')
        k = (x - cx) % 10
        if j < 3: return X('7A5A50' if j else 'A07A62')
        return X('4C3650' if k == 0 else '8A6684' if k == 1 else '785874' if (x - cx) // 10 % 3 else '72526E')
    c = start(R); frame(c, R, ('170E18', '3E2630', '66443C', 'A87C58')); fill_room(c, R, wall, planks(['6E5058', '674A54', '74565C'], '46303E'))
    for s in (-1, 1): # görünen kirişler
        a = cx + s * 104 - 2; c.r(a - 1, R.top(a), 6, 80, O); c.r(a, R.top(a), 4, 80, '7E5C48'); c.r(a, R.top(a), 1, 80, 'A47C5C'); c.r(a + 3, R.top(a), 1, 80, '5A3E38')
    ws = [(cx + 76, 26)]; win3(c, cx + 76, 26, ev, ('B07A34', 'D09A4C', '885A28'))
    for i in range(62): tint(c, cx - 30 + i, 36, .35)
    cabinet(c, cx, 14, ''); bulbs = []; garland(c, x0 + 50, cx - 34, 15, 8, bulbs)
    rug2(c, cx, 116, 124, 66, ('7A4A2C', 'D8B070', 'B8863C', '8E4E40'), True)
    sx = x0 + 72; under2(c, sx - 25, 100, 50); kitaplik.body(c, sx, 32 + 0); kitaplik.fill(c, sx, 32)
    basket(c, x0 + 22, 102); stack(c, x0 + 3, 110)
    ba = tvset(c, cx, 104, ev, 92); ctrl(c, cx + 34, 105, 126)
    dx = cx + 82; under2(c, dx - 27, 106, 54); full3(c, dx, 106); lamp(c, dx + 10, 80, ev); ell2(c, dx + 1, 114, 11, 3); chair4(c, dx, 114)
    plant2(c, x1 - 28, 106)
    bed(c, x0 + 3, 166); stand_n(c, x0 + 4, 196)
    chest(c, x1 - 38, 192); ball(c, x1 - 62, 150); bag(c, x1 - 62, 190)
    S.floor_toys(c, cx + 14, 194); mags(c, cx - 46, 172)
    cushion(c, cx - 18, 144, ('4A3A5E', '6E5A88', '8E7AA8')); cushion(c, cx + 16, 144, ('7A3A34', 'A8544A', 'C87A66'))
    K = child_sit(c, cx - 18, 144, kg, kp)
    finish(c, R, K, ev, [(x0 + 14, 165, 78, 62, 1.0), (dx + 8, 82, 56, 44, .9)], ws, ba, cx, (.74, .66, .82), bulbs if ev else ()); return c, R
# --- 3: yeşil 90'lar. basık geniş oda, yatak karşıdan, duvardan duvara halı
def room3(kg, kp, ev):
    w = 340; x0, x1 = 10, w - 10; cx = 164
    R = Room(w, 206, x0, x1, lambda x: 24 if x < x0 + 54 else 10, lambda x: 100 if x < x0 + 54 else 86, lambda x: 194 if abs(x - cx + .5) < 19 else 184)
    def wall(x, j, up_):
        if up_ == 1: return X('1C1A1E')
        if up_ <= 5: return X('A47A50' if up_ == 5 else '7A5436')
        if up_ <= 24: return X('5E3E2C' if x % 9 == 0 else '966A46' if x % 9 == 1 else '865C3C')
        if up_ <= 27: return X('B88C5C' if up_ == 27 else '704A32')
        if j < 2: return X('B0A47C')
        u, v = x % 12, j % 12; return X('A8AC68' if (u, v) in ((3, 4), (2, 5), (4, 5), (3, 6), (9, 10), (8, 11), (10, 11)) or (u, v) == (9, 0) else '7E8A54' if u in (0, 6) else '8A9660')
    def carpet(x, y): n = (x * 7 + y * 13 + x * y) % 23; return X('A08A6C' if n < 2 else '8C785E' if n == 5 else '968064')
    c = start(R); frame(c, R, ('16120E', '3A2C26', '5C4634', 'A08258')); fill_room(c, R, wall, carpet)
    ws = [(x0 + 88, 24)]; win3(c, x0 + 88, 24, ev, ('C0704A', 'DC9468', '94503A')); 
    pennants(c, x0 + 3, x0 + 51, 32, 5); clock2(c, cx + 47, 24)
    for i in range(62): tint(c, cx - 30 + i, 34, .35)
    cabinet(c, cx, 12, '')
    under2(c, x0 + 6, 168, 42); yatak.bed(c, x0 + 27, 85, 'C')
    rug2(c, cx + 4, 116, 112, 54, ('3E4A3A', 'D8B878', '5E7A68', 'C0704A'))
    ba = tvset(c, cx, 100, ev, 92); ctrl(c, cx + 34, 101, 124)
    stand_n(c, x0 + 57, 104); plant2(c, x0 + 80, 100)
    sx, dx = x1 - 86, x1 - 31; under2(c, sx - 25, 98, 50); kitaplik.body(c, sx, 30); kitaplik.fill(c, sx, 30)
    poster2(c, dx - 20, 16); under2(c, dx - 27, 104, 54); full3(c, dx, 104); lamp(c, dx + 10, 78, ev); ell2(c, dx + 1, 112, 11, 3); chair4(c, dx, 112)
    chest(c, x1 - 38, 180); bag(c, x1 - 62, 146); ball(c, x1 - 56, 178); S.floor_toys(c, cx + 34, 182)
    basket(c, x0 + 52, 134); stack(c, x0 + 56, 176); mags(c, cx - 44, 164)
    cushion(c, cx - 18, 142, ('8A4632', 'B8664A', 'D68C68')); cushion(c, cx + 16, 142, ('34506A', '4E7490', '7298B0'))
    K = child_sit(c, cx - 18, 142, kg, kp)
    finish(c, R, K, ev, [(x0 + 67, 72, 74, 60, 1.0), (dx + 8, 80, 56, 44, .95)], ws, ba, cx, (.74, .68, .80)); return c, R
def shot(c, R): return [[c.d.get((x, y), (0, 0, 0)) for x in range(R.w)] for y in range(R.h)]
if __name__ == '__main__':
    kg, kp = kid(); D = 'docs/mockups/5d/oda/'; import sys; pick = "".join(sys.argv[1:]) or "123"
    for n, f in (('1_girintili', room1), ('2_cati', room2), ('3_yesil', room3)):
        if n[0] not in pick: continue
        for m, ev in (('gunduz', False), ('aksam', True)): c, R = f(kg, kp, ev); big(shot(c, R), f'{D}oda{n}_{m}.png', 4)
