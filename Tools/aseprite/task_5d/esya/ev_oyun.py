# Evdeki eşyaların hareketleri, kare kare (Assets/Art/Aseprite/Ev*Oyun.aseprite). Karelerin sırası ve hızı BuilderHouse.cs'te.
# python Tools/aseprite/task_5d/esya/ev_oyun.py <denetim klasörü> [koridor salon mutfak banyo yatak camasir oda bits]
# "Hide": kasetin saklandığı eşya, kapalıdan açığa. İlk karesi boş olan katman yalnız çalışırken görünür.
import ev_odalar; ev_odalar.LAYERED = True
from ev_yeni import *
def R(f): # tek kare → (pikseller, ışıkta sabit kalanlar)
    c = LC(); GLOW.clear(); part(c, 'X'); f(c); part(c, 'Back'); t = C(); t.d = dict(c.L['X']); outline(t, set()); g = {q for q in c.G.get('X', ()) if q in t.d}; GLOW.clear(); return t.d, g
NONE = ({}, set())
def over(a, b): return {**a[0], **b[0]}, (a[1] - set(b[0])) | b[1]
def cut(a, f): d = {q: v for q, v in a[0].items() if f(*q)}; return d, a[1] & set(d)
def shift(a, dx=0, dy=0, f=None): # f: yalnız bu pikseller kayar
    m = lambda q: (q[0] + dx, q[1] + dy) if f is None or f(*q) else q; d = {q: v for q, v in a[0].items() if m(q) == q}; d.update({m(q): v for q, v in a[0].items() if m(q) != q}); return d, {m(q) for q in a[1]}
def squash(a, x0, x1, w, ax): # x0..x1 sütunlarını w genişliğe sıkıştırır (dönen kapak), sol ucu ax
    d, g, n = {}, set(), x1 - x0 + 1
    for i in range(w):
        s = x0 if i == 0 else x1 if i == w - 1 else x0 + int((i + .5) * n / w)
        for (x, y), v in a[0].items():
            if x == s: d[ax + i, y] = v; (x, y) in a[1] and g.add((ax + i, y))
    return d, g
def warp(a, f): d = {(q[0] + f(*q), q[1]): v for q, v in a[0].items()}; return d, {(q[0] + f(*q), q[1]) for q in a[1]}
def mix(a, b, k): return {q: tuple(X(v)[i] * (1 - k) + X(b[0].get(q, v))[i] * k if isinstance(v, str) else v[i] * (1 - k) + (b[0].get(q, v) if not isinstance(b[0].get(q, v), str) else X(b[0][q]))[i] * k for i in range(3)) for q, v in a[0].items()}, a[1]
# ---- mutfak
def m_fridge():
    x, b = 18, 92; a, z = R(lambda c: fridge(c, x, b)), R(lambda c: fridge(c, x, b, True)); base = over(cut(z, lambda u, v: u >= x + 2), cut(a, lambda u, v: u < x + 2)); leaf = cut(a, lambda u, v: x + 2 <= u <= x + 29 and b - 36 <= v <= b - 5)
    return [a] + [over(base, squash(leaf, x + 2, x + 29, w, x + 2)) for w in (24, 15, 7)] + [over(base, squash(cut(z, lambda u, v: u <= x + 1 and v <= b - 3), x - 8, x + 1, 5, x - 3)), z]
def m_toaster():
    x, b = 190, 69
    def f(h, lev=False, hot=0, dx=0):
        def g(c):
            X_ = x + dx; c.r(X_ + 2, b - 1, 3, 1, O); c.r(X_ + 14, b - 1, 3, 1, O)
            for i, q in ((3, h), (10, h * 4 // 5 if h > 5 else h)):
                if q <= 0: continue
                k = min(q + 1, 9); y = b - 12 - q; c.r(X_ + i, y, 6, k, O); c.r(X_ + i + 1, y + 1, 4, k - (2 if q > 7 else 1), 'D89850'); c.r(X_ + i + 1, y + 1, 4, 1, 'F0C888'); q > 5 and c.p(X_ + i + 2, y + 4, 'B4703C')
            rr(c, X_, b - 13, 19, 13, CHR, 2); c.r(X_ + 2, b - 12, 15, 1, 'FFFFFF'); [c.r(X_ + i, b - 12, 6, 1, '2A2C36') for i in (3, 10)]; c.r(X_ + 3, b - 9, 8, 1, 'FFFFFF'); c.r(X_ + 3, b - 8, 5, 1, 'E4ECF4'); c.r(X_ + 2, b - 4, 14, 2, '98A4B4'); c.r(X_ + 13, b - 9, 1, 5, '3A3E4A'); c.r(X_ + 12, b - (5 if lev else 9), 3, 2, O); c.r(X_ + 15, b - 5, 2, 2, 'FF7060' if lev else 'D8424E')
            if hot: glow(c, lambda c: [(c.r(X_ + i, b - 12, 6, 1, ('FF9A3C', 'FFC060')[hot - 1]), c.r(X_ + i + 1, b - 13, 4, 1, ('C8502C', 'FF8A3C')[hot - 1])) for i in (3, 10)])
        return R(g)
    return [f(2), f(1, True), f(0, True, 1), f(0, True, 2), f(0, True, 1, 1)] + [f(h) for h in (8, 15, 19, 20, 18, 13, 7, 5)]
def m_kettle():
    a = R(lambda c: cayd(c, 151, 65)); y0 = min(q[1] for q in a[0]); lid = lambda u, v: v < y0 + 3; return [a, shift(a, 0, -1, lid), shift(a, 1), shift(shift(a, 0, -2, lid), 1)]
def m_tap(): # musluktan akan su
    def f(i):
        def g(c):
            [c.r(94 + (j + i) % 3 // 2, 61 + j, 2, 1, ('D8F2FF', '8CCBF4', 'B4E0FC')[(j + i) % 3]) for j in range(7)]; [c.p(95 + s * (2 + (i + (s > 0)) % 3), 67 - (i + (s > 0)) % 2, 'E8F8FF') for s in (-1, 1)]; c.r(90, 68, 11, 1, '9CD0F4'); c.r(91 + i * 2, 68, 4, 1, 'E8F8FF')
        return R(g)
    return [NONE, f(0), f(1), f(2)]
def m_car(k): return [R(lambda c: cars(c, 24, 134, i, k)) for i in range(24)]
# ---- banyo
def m_curtain():
    x, y, w, h = 16, 20, 86, 56
    def f(n, sw=0.):
        def g(c):
            c.r(x + 1, y, w - 2, 4, O); c.r(x + 2, y + 1, w - 4, 1, 'F4F8FC'); c.r(x + 2, y + 2, w - 4, 1, '7C8898'); [(rr(c, a, y - 2, 5, 8, CHR, 1)) for a in (x - 1, x + w - 4)]
            X_ = x + w - n - 7; fold = n / 12
            for j in range(h + 3): # satır satır: etek halkaların gerisinden gelir
                o = round(sw * (j / h) ** 2)
                for i in range(-1, n + 1):
                    k = int(i * 6 / max(6, fold * 6 / 5)) % 6 if False else i % 6; top = (0, 0, 1, 2, 2, 1)[k]; bot = h + (0, 1, 2, 2, 1, 0)[k]
                    if j < top or j > bot: continue
                    edge = i in (-1, n) or j == top or j == bot; col = X(('A8C8E0', 'DCECF8', 'FFFFFF', 'F0F8FE', 'CCE0F0', '94B8D6')[k]); band = h - 13 <= j < h - 7 or j in (h - 15, h - 5)
                    c.p(X_ + i + o, y + 5 + j, O if edge else tuple(v * w_ for v, w_ in zip(col, (.42, .62, .86))) if band else col)
            for i in range(0, n, max(6, n // 5)): c.r(X_ + i, y - 1, 2, 7, O); c.r(X_ + i, y, 1, 5, 'E0AE3E')
        return R(g)
    return [f(30), f(30, 3), f(36, 6), f(44, 8), f(52, 8), f(60, 7), f(67, 5), f(72, 2), f(72, -2), f(72, 1), f(72)]
def duck_(c, x, b, flip=False):
    rows = '...###... ..#yyy#.. ..#yky#.. .##yyoo#. #y#yyy##. #yyyyyyy# #yhhyydy# .#######.'.split(); sp(c, x, b, ' '.join(r[::-1] if flip else r for r in rows), dict(y='F4C840', k='2A2430', o='E8742C', h='FFEC98', d='C8922C'))
def m_duck(): # zıplar, küvetin öbür ucuna yüzer, döner, geri gelir
    P = [(50, 0, 0), (50, 3, 0), (50, 6, 0), (50, 4, 0), (50, -1, 0)] + [(52 + i * 2, (0, 0, 1, 1)[i % 4], 0) for i in range(14)] + [(78, 0, 1)] + [(76 - i * 2, (0, 0, 1, 1)[i % 4], 1) for i in range(14)] + [(50, 1, 0)]
    def f(x, h, fl):
        def g(c):
            duck_(c, x, 81 - h, fl)
            if h <= 1: c.r(x + (8 if fl else -4), 81, 5, 1, 'D8F2FF') # suda bıraktığı iz
        return R(g)
    return [R(lambda c: duck_(c, 50, 81))] + [f(*p) for p in P[1:]]
def m_chess(): return [R(lambda c: chessst(c, 22, 152, wb=w, db=d)) for w, d in ((13, 15), (15, 15), (18, 15), (19, 15), (17, 15), (16, 15), (16, 18), (16, 18), (16, 15), (16, 12))]
def m_cabinet():
    x, y = 111, 24; a, z = R(lambda c: cabinet(c, x, y)), R(lambda c: cabinet(c, x, y, True)); base = over(cut(z, lambda u, v: u < x + 27), cut(a, lambda u, v: u >= x + 27)); leaf = cut(a, lambda u, v: x + 2 <= u <= x + 26 and y + 2 <= v <= y + 24)
    return [a] + [over(base, squash(leaf, x + 2, x + 26, w, x + 27 - w)) for w in (20, 12, 5)] + [over(base, squash(cut(z, lambda u, v: u >= x + 27), x + 27, x + 35, 5, x + 27)), z]
def m_hamper(): # kapak kalkar, içinden çorap fırlar
    x, b = 182, 148; a = R(lambda c: hamper(c, x, b)); lid = cut(a, lambda u, v: v <= b - 20 and not (v == b - 20 and x + 3 <= u <= x + 10)); body = cut(a, lambda u, v: v > b - 21); fr = [a]
    for k, h in ((2, 0), (5, 3), (7, 9), (7, 14), (7, 15), (7, 12), (6, 5), (3, 0)):
        t = R(lambda c: (c.r(x + 1, b - 21 - min(k, 2), 20, min(k, 2) + 2, '2E2018'), h and sp(c, x + 8, b - 19 - h + 6, '#####.. #rrr#.. #www#.. #www#.. #wwd#.. #wwd### #wwwwr# #wwwrr# .#####.', dict(w='F4F4EE', r='5A88B8', d='C0C4C8')))); fr.append(over(over(shift(lid, 0, -k), t), body))
    return fr
def m_flush(): # sifon: kol iner, su döner, çekilir, dolar
    def f(i, lv=0):
        def g(c):
            c.r(156, 65, 3, 3, O); c.r(157, 65, 1, 2, 'B8C2CE')
            for v in range(-5, 6):
                for u in range(-7, 8):
                    r = (u / 11.4) ** 2 + (v / 7.4) ** 2
                    if r > .36: continue
                    s = (math.atan2(v * 1.5, u) / math.pi * 2 + r * 9 - i) % 2; c.p(163 + u, 84 + v, ('F4FCFF' if s < .5 else '8CC4EC' if s < 1.2 else '4A7CAC') if lv == 0 else ('24405C' if r < (.12 if lv == 2 else .30) else '7E92A8') if lv == 1 else ('5A90C0' if v > -1 else '3C6A98'))
        return R(g)
    return [NONE] + [f(i * .5) for i in range(4)] + [f(0, 1), f(0, 2)]
# ---- yatak odası
def m_lamp(f): a, z = R(lambda c: f(c, True)), R(lambda c: f(c, False)); return [a, mix(a, z, .55), z]
def m_ball(): # seker, döner, yere değince yassılır
    def f(h, a, sq=0):
        def g(c):
            ca, sa = math.cos(a), math.sin(a); W, H = 6.4 + sq, 6.4 - sq
            for v in range(-8, 9):
                for u in range(-9, 10):
                    U, V = u * 6.4 / W, v * 6.4 / H; r = (U * U + V * V) ** .5
                    if r > 6.4: continue
                    p, q = U * ca + V * sa, V * ca - U * sa; k = O if r > 5.5 else '6A3018' if abs(p) < .6 or abs(q) < .6 else 'E08848' if u + v < 3 else 'B4602C'; c.p(27 + u, 125 - h + round(sq) + v, k)
            c.p(24, 122 - h, 'FFC890'); c.p(25, 121 - h, 'FFC890')
        return R(g)
    H = (0, 8, 14, 18, 20, 19, 15, 9, 0, 6, 10, 12, 11, 7, 0, 4, 6, 4, 0); return [f(h, i * .35, 1.2 if h == 0 and 0 < i < 18 else 0) if i < 18 else f(0, 0) for i, h in enumerate(H)]
def m_wardrobe():
    x, b = 16, 92; a = R(lambda c: wardrobe(c, x, b))
    def inn(c):
        c.r(x + 3, b - 50, 38, 38, O); c.r(x + 4, b - 49, 36, 36, '2C1C22'); c.r(x + 4, b - 49, 36, 3, '1E1218'); c.r(x + 4, b - 45, 36, 1, 'C2A05C')
        for i, w, h, P in ((6, 8, 24, RED), (15, 7, 17, WHT), (22, 7, 26, BLU), (30, 7, 20, YEL)): c.r(x + i + w // 2, b - 46, 1, 3, 'D8DCE4'); rr(c, x + i, b - 43, w, h, P, 1); c.r(x + i + w // 2, b - 40, 1, h - 5, P[2])
        c.r(x + 5, b - 16, 9, 3, O); c.r(x + 6, b - 16, 7, 2, '8A5A3C'); c.r(x + 27, b - 16, 9, 3, O); c.r(x + 28, b - 16, 7, 2, '5A3A4C')
    base = over(a, R(inn)); L_ = cut(a, lambda u, v: x + 3 <= u <= x + 21 and b - 50 <= v <= b - 13); R_ = cut(a, lambda u, v: x + 22 <= u <= x + 40 and b - 50 <= v <= b - 13)
    return [a] + [over(over(base, squash(L_, x + 3, x + 21, w, x + 3)), squash(R_, x + 22, x + 40, w, x + 41 - w)) for w in (15, 10, 6, 4)]
def m_bed(): return [R(lambda c: takim.bed3(c, 134, 138, s)) for s in (0, .2, .45, .75, 1.06, 1)]
# ---- çamaşırlık
def m_washdoor():
    x, b = 57, 92; X_, Y_ = x + 17, b - 17; a, z = R(lambda c: washer(c, x, b, 0)), R(lambda c: washer(c, x, b, 1)); near = lambda u, v: u < x + 6 and Y_ - 12 <= v <= Y_ + 12; base = over(cut(z, lambda u, v: not near(u, v)), cut(a, near)); leaf = cut(a, lambda u, v: (u - X_) ** 2 + (v - Y_) ** 2 <= 127)
    return [a] + [over(base, squash(leaf, X_ - 11, X_ + 11, w, X_ - 11)) for w in (17, 10, 5)] + [z]
def m_washer(): # çalışan makine: 1-8 döner, 9-16 köpürür ve sallanır
    x, b = 20, 92; a = R(lambda c: washer(c, x, b, 0)); fr = [a]
    for i in range(16):
        def g(c):
            for v in range(-7, 8):
                for u in range(-7, 8):
                    r = (u * u + v * v) ** .5; q = (math.atan2(v, u) / math.pi * 4 + i + r * .18) % 8
                    if r <= 7.5: c.p(37 + u, 75 + v, '22303A' if r < 2.4 or q % 2 < .5 else ('8A4448', '4A6A8A', '5E7A54', 'A8A8A0')[int(q // 2)])
                    if r <= 7.5 and i > 7 and v > 1 + (u * 3 + i) % 3 - 1: c.p(37 + u, 75 + v, ('FFFFFF', 'D8ECF8', 'B8D8EC')[(u * 2 + v * 3 + i) % 3])
            [c.p(32 + s, 74 - s, '8AA8B8') for s in range(5)]; c.p(46, 55, '8CFFB0' if i % 4 < 2 else '3CB464')
        fr.append(shift(over(a, R(g)), (0, 1, 0, -1)[i % 4] if i > 7 else 0))
    return fr
def m_lens(): # mikroskop: görüntü büyüyerek açılır, yeşil tanecikler hücrelerin içinde gezinir
    def f(R0, i):
        def g(c):
            for v in range(-18, 19):
                for u in range(-18, 19):
                    r = (u * u + v * v) ** .5
                    if r > R0: continue
                    row = (v + 40) // 7; k = u + 40 + (4 if row % 2 else 0); e = (v + 40) % 7 == 0 or k % 9 == 0; a = (i + k // 9 * 3 + row * 5) % 8; px, py = (2, 4, 6, 6, 6, 4, 2, 2)[a], (2, 2, 2, 3, 4, 5, 5, 3)[a]
                    c.p(54 + u, 62 + v, O if r > R0 - 1.1 else '98A4B4' if r > R0 - 2.8 else '3E7A4C' if e else '5CA85C' if (k % 9 - px) in (0, 1) and ((v + 40) % 7 - py) in (0, 1) else 'BCE8A8')
        return R(lambda c: glow(c, g))
    return [NONE, f(5, 0), f(11, 0), f(18, 0)] + [f(17.4, i) for i in range(8)]
def m_iron(): return [shift(R(lambda c: iron_(c, 150, 100)), -i * 2) for i in range(5)]
def sway(a, parts, y0, L_, amps): # asılı kumaşlar sırayla sallanır; parts: (x0, x1), y0(i): asıldığı yer
    fr = [a]
    for i, A in enumerate(amps):
        def f(u, v):
            for n, (p, q) in enumerate(parts):
                if p <= u <= q and v > y0(n): return round(A * ((v - y0(n)) / L_) * math.sin(i * math.pi / 4 - n * .8))
            return 0
        fr.append(warp(a, f))
    return fr
def m_line(): return sway(R(lambda c: line_(c, 104, 20, 96)), [(109, 126), (130, 146), (150, 170), (175, 183), (184, 193)], lambda n: 26, 16, [3] * 8 + [2.2] * 8 + [1.2] * 8)
# ---- koridor
def m_coats(): return sway(R(lambda c: coats(c, 276, 24)), [(275, 291), (292, 316)], lambda n: 33, 24, [3.4] * 8 + [2.2] * 8 + [1.1] * 8)
def m_plant(x): a = R(lambda c: plant2(c, x, 182)); return [a] + [warp(a, lambda u, v: round(A * max(0, 171 - v) / 14 * math.sin(i * math.pi / 2 + (u > x + 10) * .9))) for A in (2.2, 1.4) for i in range(4)]
def m_phone(): # 1-2 çalar, 3-4 ahize kalkar, 5-7 içinden cızırtı gelir
    x, b = 431, 91; a = R(lambda c: phone(c, x, b)); y0 = min(q[1] for q in a[0]); hand = lambda u, v: v < y0 + 3 or (v == y0 + 3 and (u < x + 5 or u > x + 14)); H_, B_ = cut(a, hand), cut(a, lambda u, v: not hand(u, v)); B_ = over(R(lambda c: (c.r(x + 5, y0 + 2, 9, 1, O), c.r(x + 8, y0 + 1, 3, 2, O))), B_); fr = [a]; rnd = random.Random(4)
    for i in (0, 1):
        s = 1 if i else -1; m = R(lambda c: glow(c, lambda c: [(c.r(x + e, y0 - 2 - q * 2, 1, 2, 'FFE49A'), c.p(x + e + (1 if e > 9 else -1), y0 - 3 - q * 2, 'FFE49A')) for e, q in ((-2 - i, 0), (-4, i), (21 + i, 0), (23, i))])); fr.append(over(over(B_, shift(H_, s, -1 - i)), m))
    cord = lambda h: R(lambda c: [c.p(x + 2 + (1 if (j // 2) % 2 else 0), y0 + 5 - j, '842C34') for j in range(h + 2)])
    for h, n in ((4, 0), (9, 0), (9, 1), (10, 2), (9, 3)): fr.append(over(over(over(B_, cord(h)), shift(H_, 0, -h)), R(lambda c: glow(c, lambda c: [c.p(x + rnd.randrange(-3, 23), y0 - h - 3 - rnd.randrange(7), rnd.choice(('FFFFFF', '9CC4FF', 'C8D0E0'))) for _ in range(n and 16)]))))
    return fr
# ---- salon
def m_clock(): # akrep ve yelkovan bir tur döner, sonra vurur (24-25)
    x, b = 274, 71; a = R(lambda c: shelfclock(c, x, b)); fr = [a]
    def f(i):
        def g(c):
            [c.p(x + 9 + u, b - 11 + v, 'FFF8E6') for u in range(-4, 5) for v in range(-4, 5) if u * u + v * v <= 20]
            for L_, t in ((3.6, i * 30), (2.4, 90 + i * 15)): s = math.radians(t); [c.p(x + 9 + round(math.sin(s) * q / 2), b - 11 - round(math.cos(s) * q / 2), O) for q in range(int(L_ * 2) + 1)]
        return over(a, R(g))
    return fr + [f(i) for i in range(1, 24)] + [shift(a, -1), shift(a, 1)]
def m_pillow(): # kanepenin kırlenti: ezilir (ortadan satır eksilir), zıplar
    a = R(lambda c: takim.cushion(c, 133, 120, BLU))
    def f(h, s): q = cut(a, lambda u, v: not 112 <= v < 112 + s); return shift(shift(q, 0, s, lambda u, v: v < 112), 0, -h)
    return [f(*p) for p in ((0, 0), (0, 3), (4, 0), (8, 0), (10, 0), (9, 0), (5, 0), (0, 3), (2, 0), (3, 0), (0, 1))]
def m_book(): # dergide sayfa çevrilir
    def f(w, h): # w: sayfanın ucu, sırttan sağa ya da sola
        def g(c): a = min(0, w); n = abs(w); [(c.r(169 + a - (1 if w < 0 else 0), 150 - h * (abs(i - (0 if w > 0 else n)) and 1) + j, n + 2, 1, O if j in (0, 7) else 'FFFFFF' if w > 0 else 'E4E0F0') if i == 0 else None) for i in range(1) for j in range(8)]; n > 3 and c.r(169 + a + 1, 153 - h, n - 2, 1, '8C90A0')
        return R(g)
    return [NONE, f(7, 1), f(5, 2), f(2, 3), f(-2, 3), f(-5, 2), f(-7, 1)]
def m_noise(x, y, gap): # fotoğraftaki silik iz karıncalanır
    rnd = random.Random(x); fr = []
    for i in range(6): fr.append(R(lambda c: glow(c, lambda c: [c.p(x + 4 + gap * 7 + u + (1 if (v + i * 3) % 10 < 2 and u < 5 else 0), y + 7 + v, rnd.choice(('C8D4E0', '8494A8', 'E8F0F8', '5A6A80'))) for u in range(6) for v in range(10) if rnd.random() < .55 and not (v < 2 and u in (0, 5))])))
    return fr
MOVES = dict(
    mutfak=dict(Fridge=m_fridge, Toaster=m_toaster, Kettle=m_kettle, Tap=m_tap, CarY=lambda: m_car(False), CarR=lambda: m_car(True), Hide=lambda: [R(lambda c: dome(c, 167, 139, u)) for u in (0, 2, 6, 11, 16, 14)]),
    banyo=dict(Curtain=m_curtain, Duck=m_duck, Chess=m_chess, Hamper=m_hamper, Flush=m_flush, Hide=m_cabinet),
    yatak=dict(LampL=lambda: m_lamp(lambda c, o: lamp_(c, 69, 69, o)), LampR=lambda: m_lamp(lambda c, o: lamp_(c, 188, 69, o)), Ball=m_ball, Wardrobe=m_wardrobe, Hide=m_bed, Noise=lambda: m_noise(117, 24, 2)),
    camasir=dict(WasherL=m_washer, MicroView=m_lens, Iron=m_iron, Line=m_line, Hide=m_washdoor),
    koridor=dict(Phone=m_phone, Coats=m_coats, PlantL=lambda: m_plant(108), PlantR=lambda: m_plant(534), Noise=lambda: m_noise(180, 54, 2)),
    salon=dict(Clock=m_clock, FloorLamp=lambda: m_lamp(lambda c, o: flamp(c, 95, 134, o)), Pillow=m_pillow, Book=m_book, Noise=lambda: m_noise(272, 29, 3)))
SIZE = dict(mutfak=('EvMutfakOyun', 268, 204), banyo=('EvBanyoOyun', 220, 196), yatak=('EvYatakOyun', 268, 204), camasir=('EvCamasirOyun', 220, 196), koridor=('EvKoridorOyun', 660, 262), salon=('EvSalonOyun', 340, 214))
def write(f, W, H, S, chk): # katman başına kareler, kısa olanın sonu boş
    n = max(len(v) for v in S.values()); L = []
    for a, fr in S.items():
        fr = fr + [NONE] * (n - len(fr)); L.append((a, [{q: v for q, v in d.items() if q not in g} for d, g in fr]))
        if any(g for _, g in fr): L.append((a + 'Glow', [{q: d[q] for q in g} for d, g in fr]))
    ase(f, W, H, L, .08); rows = [] # denetim: her eşya bir satır, kareleri yan yana
    for a, fr in S.items():
        P = [q for d, _ in fr for q in d]; x0, y0, x1, y1 = min(q[0] for q in P) - 2, min(q[1] for q in P) - 2, max(q[0] for q in P) + 3, max(q[1] for q in P) + 3; w = x1 - x0; per = max(1, 620 // w); step = max(1, len(fr) // per + (len(fr) % per > 0)); use = fr[::step][:per]
        rows += [[v for d, _ in use for v in [d.get((x, y), (110, 100, 120)) for x in range(x0, x1)]] for y in range(y0, y1)] + [[(40, 34, 50)]]
    m = max(len(r) for r in rows); big([r + [(40, 34, 50)] * (m - len(r)) for r in rows], f'{chk}/{f}.png', 2)
def bits(): # 9x9 parçacıklar, 4'er kare
    def s(rows, P): return R(lambda c: glow(c, lambda c: art(c, 0, 8, rows, P)))
    pad = lambda t: ' '.join((r + '.' * 9)[:9] for r in t.split()); W_ = dict(w='FFFFFF', l='D8E4F0', d='A8B8CC')
    return dict(
        Steam=[s(pad(t), W_) for t in ('...... ...ww. ..wwl. ...l.', '..ww... .wwwl.. .wwll.. ..ll...', '..ww.... .w..wl.. .w...l.. ..lld...', '..l..... ......d. .l...... ...d....')],
        Bubble=[s(pad(t), dict(w='FFFFFF', l='A8DCF8')) for t in ('.ll. lw.l l..l .ll.', '.lll. lw..l l...l .lll.', '.lll. lw..l l...l l...l .lll.', 'l...l ..... l...l')],
        Note=[s(pad(t), dict(y='FFE49A', o='E0AE3E')) for t in ('..yy. ..y.y ..y.. yyy.. yoy..', '.yyyyy .y...y .y...y yy..yy yo..yo', '..yy. ..y.y ..y.. yyy.. yoy..', '..o. .... o..o')],
        Drop=[s(pad(t), dict(w='FFFFFF', b='8CCBF4')) for t in ('.w. wbb .b.', '.w. .b.', 'w.b', '.b.')],
        Dust=[s(pad(t), dict(a='D8C8B4', b='A8968A')) for t in ('.aa. aaab .bb.', '.aa.. aa.ab .b.b.', 'a..a. ...b. .b...', '.a... ....b')],
        Spark=[s(pad(t), dict(w='FFFFFF', y='FFE49A')) for t in ('..w.. ..w.. wwyww ..w.. ..w..', '..w.. .wyw. ..w..', '..y.. .y.y. ..y..', '..y..')])
def oda(): # çocuğun odası: kurmalı kamyon, geri çekilir, ileri fırlar
    from parcala import truck, x1
    a = R(lambda c: truck(c, x1 - 124, 202)); return dict(TruckMove=[shift(a, d) for d in range(-14, 6)])
if __name__ == '__main__':
    chk = sys.argv[1]
    for n in sys.argv[2:]:
        if n == 'bits': write('EvBits', 9, 9, bits(), chk)
        elif n == 'oda': write('HomeOyun', 332, 240, oda(), chk)
        else: tv2.W, tv2.H = SIZE[n][1:]; write(*SIZE[n], {a: f() for a, f in MOVES[n].items()}, chk)
