# Öbür boyutun evi: odaların eşyaları tek tek. x: sol, b: yere bastığı satır (dahil değil).
# python Tools/aseprite/task_5d/esya/ev_esya.py → docs/mockups/5d/ev/esyalar.png
import math
from ev_odalar import *
WHT = ('FFFFFF', 'E4ECF2', 'B4C4D2', '7E92A8'); CHR = ('F4F8FC', 'B8C2CE', '7C8898', '4A5464'); RED = ('E88874', 'BE4A44', '8A2E34', '5A1C28')
YEL = ('FFE49A', 'E0AE3E', 'A87A28', '6E4C1C'); BLU = ('9CC4E4', '5A88B8', '3A5E8C', '24406A'); GRN = ('A8D09A', '6C9A66', '47704C', '2C4A36'); CRM = ('FFF8E6', 'E8DCC0', 'BCAA88', '86745A')
WOD = (WD['hi'], WD['a'], WD['b'], WD['c']); DRK = ('6A6E7E', '3E424E', '2A2C36', '1A1B22'); PNK = ('F2B8C0', 'CC7E90', '965068', '603048')
def rr(c, x, y, w, h, P, cut=1, o=O): # köşesi yuvarlak, konturlu, dört tonlu gövde
    def ins(j, h_): e = min(j, h_ - 1 - j); return max(0, cut - e)
    for j in range(h): k = ins(j, h); c.r(x + k, y + j, w - 2 * k, 1, o)
    for j in range(1, h - 1):
        k = max(1, ins(j, h) + (1 if 0 < ins(j, h) else 0)) if ins(j, h) else 1; W_ = w - 2 * k
        if W_ <= 0: continue
        c.r(x + k, y + j, W_, 1, P[0] if j == 1 else P[2] if j == h - 2 else P[1])
        if 1 < j < h - 2 and W_ > 4: c.p(x + k, y + j, P[0]); c.p(x + k + W_ - 1, y + j, P[2])
def sp(c, x, b, t, P): art(c, x, b, t, {'#': O, **P}) # harfli küçük çizim, satırlar boşlukla ayrılır
def on(c, n, f): # f, n katmanına çizilir; tek resimde olduğu gibi
    k = getattr(c, 'cur', None); part(c, n); f(); part(c, k)
def alt(c, n, f): # eşyanın öbür hâli: yalnız Unity katmanlarında
    if isinstance(c, LC): on(c, n, f)
def lamp_(c, x, b, on=True): # başucu lambası 15x22
    sp(c, x, b, '....#..... ....#..... ...#a#.... ..#aab#... ..#abb#... ..#abb#... ...#b#.... ..#bbb#... '.replace('.....', '.....'), dict(a='F0D08A', b='B88A44'))
    f = lambda c: [c.r(x - 2 + (11 - j) // 4, b - 20 + j, 13 - 2 * ((11 - j) // 4), 1, ('FFF4C8', 'FFE6A8', 'F8CE84')[0 if j < 4 else 1 if j < 9 else 2] if on else '9A8C80') for j in range(12)]
    for j in range(-1, 13): k = (11 - max(0, min(11, j))) // 4; c.r(x - 3 + k, b - 20 + j, 15 - 2 * k, 1, '7A4E2C')
    glow(c, f) if on else f(c); c.r(x - 2, b - 9, 13, 1, 'C2885A')
# ---- insanlar ve resim çerçevesi
SKN, SKD = 'F0C8A4', 'D09C7C'
def bust(c, x, b, kind): # 7x10 portre: d baba, m anne, k çocuk, s kardeş, n nine
    h, t = dict(d=('4A3024', '4C6490'), m=('6A3A28', 'B84A50'), k=('5E3A28', 'E0903C'), s=('7A4A2C', '6E9A5E'), n=('C8C4C8', '7A5A88'))[kind]; H_ = dict(d=0, m=1, n=1, k=3, s=4)[kind]; y = b - 13 + H_
    c.r(x + 1, y, 5, 5, SKN); c.r(x + 1, y, 5, 2, h); c.p(x + 1, y + 2, h); c.p(x + 5, y + 2, SKD if kind != 'm' else h); c.p(x + 2, y + 3, '3A2420'); c.p(x + 4, y + 3, '3A2420'); c.r(x + 2, y + 5, 3, 1, SKD)
    if kind in 'mn': c.r(x, y + 1, 1, 5 if kind == 'm' else 2, h); c.r(x + 6, y + 1, 1, 5 if kind == 'm' else 2, h)
    if kind == 'd': c.r(x + 2, y + 4, 3, 1, '6A4432')
    if kind == 'n': c.r(x + 2, y - 1, 3, 1, h)
    c.r(x, y + 6, 7, b - y - 6, t); c.r(x + 1, y + 5, 1, 1, t); c.r(x + 5, y + 5, 1, 1, t); c.r(x + 6, y + 6, 1, b - y - 6, tuple(v * .75 for v in X(t))); c.p(x + 3, y + 6, 'F4ECDC' if kind in 'dn' else SKN)
def photo_(c, x, y, who_, bg=('A8C4CC', '7E9EA8'), gap=None, oval=False): # who_: 'dmk'; gap: silinen kişinin yeri
    n = len(who_); w = n * 7 + 7; h = 20; rr(c, x, y, w, h, ('F0D090', 'B88A48', '7E5A2C', ''), 1); c.r(x + 2, y + 2, w - 4, h - 4, '5A3C1E'); c.r(x + 3, y + 3, w - 6, h - 6, bg[0])
    for j in range(h - 6): c.r(x + 3, y + 3 + j, w - 6, 1, bg[0] if j < 7 else bg[1])
    for i, k in enumerate(who_):
        if gap == i: [c.p(x + 4 + i * 7 + u, y + h - 13 + v, 'E4EEF4') for u in range(6) for v in range(10) if (u + v) % 2 == 0 and not (v < 2 and u in (0, 5))]; continue # silik iz
        bust(c, x + 3 + i * 7 + (1 if n == 1 else 0), y + h - 3, k)
    c.p(x + 4, y + 4, 'F4FAFC'); c.p(x + 5, y + 4, 'F4FAFC'); c.p(x + 4, y + 5, 'F4FAFC'); c.r(x + w // 2 - 1, y - 2, 2, 2, 'C2A05C')
def scene_(c, x, y): # manzara resmi 26x18
    rr(c, x, y, 26, 18, ('F0D090', 'B88A48', '7E5A2C', ''), 1); c.r(x + 2, y + 2, 22, 14, '5A3C1E'); c.r(x + 3, y + 3, 20, 12, 'F0B880'); c.r(x + 3, y + 7, 20, 3, 'E89070'); c.r(x + 16, y + 6, 4, 3, 'FFF0B0')
    for i in range(20): h = (2, 3, 4, 5, 6, 5, 4, 4, 3, 2, 2, 3, 4, 4, 5, 4, 3, 2, 2, 1)[i]; c.r(x + 3 + i, y + 12 - h, 1, h, '7A6A98')
    c.r(x + 3, y + 12, 20, 3, '4E8A98'); [c.r(x + 5 + i * 5, y + 13, 3, 1, 'A8D8DC') for i in range(3)]
# ---- mutfak
def toaster(c, x, b, up=False): # 19x14 krom, iki yarık, ekmek
    c.r(x + 2, b - 1, 3, 1, O); c.r(x + 14, b - 1, 3, 1, O)
    for i in (3, 10): k = 5 if up else 2; c.r(x + i, b - 12 - k, 6, k + 1, O); c.r(x + i + 1, b - 11 - k, 4, k, 'D89850'); c.r(x + i + 1, b - 11 - k, 4, 1, 'F0C888')
    rr(c, x, b - 13, 19, 13, CHR, 2); c.r(x + 2, b - 12, 15, 1, 'FFFFFF'); [c.r(x + i, b - 12, 6, 1, '2A2C36') for i in (3, 10)]
    c.r(x + 3, b - 9, 8, 1, 'FFFFFF'); c.r(x + 3, b - 8, 5, 1, 'E4ECF4'); c.r(x + 2, b - 4, 14, 2, '98A4B4'); c.r(x + 13, b - 9, 1, 5, '3A3E4A'); c.r(x + 12, b - 9 if not up else b - 6, 3, 2, O); c.r(x + 15, b - 5, 2, 2, 'D8424E')
def cayd(c, x, b): # çaydanlık: iki katlı, emaye
    sp(c, x, b, '.....##........ ....#rr#....... ..########..... .#haaaaad#.### #haaaaaaad##.# ##aaaaaadd#..# .#haaaaad#.#.# ..########.##.. .#haaaaaad#.... #hwaaaaaaad###. #hwaaaaaaad#.## #haaaaaaaad#..# #haaaaaaadd#.#. .#aaaaaadd##... ..########..... '.strip(), dict(r='E8C060', h='F08878', a='C84A48', d='8C2C38', w='FFF0E8'))
def pot(c, x, b): # kapaklı tencere 19x12
    sp(c, x, b, '........###........ .......#ww#........ ...############.... ..#hhhhhbbbbbdd#... ################### .#hhbbbbbbbbbbbdd#. ##hwbbbbbbbbbbbdd## #.#wbbbbbbbbbbdd#.# ###hbbbbbbbbbbdd### ..#hbbbbbbbbbbdd#.. ..#bbbbbbbbbbddd#.. ...#############... '.strip(), dict(w='F4F8FC', h='A8CCE4', b='5A88B8', d='35587F'))
def jar(c, x, b, P, h=10): rr(c, x, b - h, 8, h, P, 1); c.r(x + 1, b - h - 2, 6, 3, O); c.r(x + 2, b - h - 1, 4, 1, 'E8DCC0'); c.r(x + 2, b - 6, 4, 3, 'FFF8E6'); c.r(x + 3, b - 5, 2, 1, P[2])
def stove(c, x, b): # 32x30 ocak ve fırın
    rr(c, x, b - 29, 32, 29, CRM, 1); c.r(x + 1, b - 28, 30, 7, '3E424E'); c.r(x + 1, b - 28, 30, 1, '7A7E8C')
    for a in (3, 18): c.r(x + a, b - 27, 11, 4, '1E2028'); [c.r(x + a + i, b - 27, 1, 4, '5A5E6C') for i in (2, 5, 8)]; c.r(x + a, b - 26, 11, 1, '5A5E6C')
    c.r(x + 1, b - 21, 30, 1, O); c.r(x + 1, b - 16, 30, 1, 'BCAA88')
    for i in range(5): c.r(x + 3 + i * 6, b - 20, 3, 3, O); c.r(x + 3 + i * 6, b - 20, 2, 2, 'BE4A44' if i != 2 else '7C8898'); c.p(x + 3 + i * 6, b - 20, 'F4F8FC')
    c.r(x + 4, b - 14, 24, 2, '7C8898'); c.r(x + 4, b - 14, 24, 1, 'F4F8FC'); rr(c, x + 4, b - 11, 24, 8, ('5A4A48', '2E2A34', '221E28', ''), 1); [c.p(x + 8 + i, b - 5 - i, '8A7A78') for i in range(4)]; [c.p(x + 10 + i, b - 5 - i, '8A7A78') for i in range(4)]; c.r(x + 2, b - 2, 28, 1, '86745A')
    c.r(x + 18, b - 14, 7, 9, O); c.r(x + 19, b - 14, 5, 8, 'E8DCC0'); c.r(x + 19, b - 9, 5, 1, 'BE4A44'); c.r(x + 19, b - 7, 5, 1, 'BE4A44') # asılı bez
def fridge(c, x, b, op=False): # 32x56 yuvarlak hatlı, kollu
    P = ('FFFFFF', 'DDE8E2', 'A4B8B4', ''); rr(c, x, b - 56, 32, 55, P, 3); c.r(x + 3, b - 2, 4, 2, O); c.r(x + 25, b - 2, 4, 2, O); c.r(x + 28, b - 52, 3, 47, 'BCCCC8'); c.r(x + 2, b - 38, 28, 1, O); c.r(x + 2, b - 37, 28, 1, 'FFFFFF')
    if op: # açık alt kapak: içi ışıklı
        c.r(x + 2, b - 36, 28, 32, O); glow(c, lambda c: (c.r(x + 3, b - 35, 26, 30, 'FFF4D0'), [c.r(x + 3, b - 35 + j, 26, 1, 'B8D0D8') for j in (9, 18, 25)]))
        for i, k, h in ((4, 'FFFFFF', 7), (9, 'E07A40', 6), (15, '6C9A66', 5), (22, 'BE4A44', 6)): c.r(x + i, b - 26 - h, 4, h, O); c.r(x + i + 1, b - 25 - h, 2, h - 1, k)
        for i, k, w in ((4, 'E8B432', 8), (15, 'F2B8C0', 10)): c.r(x + i, b - 21, w, 4, O); c.r(x + i + 1, b - 20, w - 2, 2, k)
        [c.r(x + 5 + i * 5, b - 13, 4, 3, ('D8424E', '6C9A66')[i % 2]) for i in range(4)]
        c.r(x - 8, b - 37, 10, 34, O); c.r(x - 7, b - 36, 8, 32, 'C8D8D4'); c.r(x - 7, b - 36, 1, 32, 'FFFFFF'); [c.r(x - 5, b - j, 6, 2, '9AB0AC') for j in (28, 18, 9)]; c.r(x - 4, b - 33, 3, 5, 'E8F4FC'); return
    for y, h in ((b - 50, 9), (b - 34, 14)): c.r(x + 3, y, 3, h, O); c.r(x + 3, y, 2, h - 1, 'B8C2CE'); c.r(x + 3, y, 1, h - 1, 'FFFFFF')
    c.r(x + 10, b - 51, 11, 11, 'F8F0DC'); c.r(x + 10, b - 41, 11, 1, 'BCAA88'); c.r(x + 12, b - 45, 6, 3, 'BE4A44'); sp(c, x + 12, b - 45, '..aa.. .aaaa.', dict(a='D89850')); c.r(x + 18, b - 49, 2, 2, 'F0C040'); c.r(x + 15, b - 52, 2, 2, '3B72C4')
    c.r(x + 11, b - 31, 6, 8, 'FFF8E6'); [c.r(x + 12, b - 29 + j * 2, 4, 1, 'A8A090') for j in range(3)]; c.r(x + 13, b - 32, 2, 2, 'D8424E'); c.r(x + 20, b - 28, 5, 4, 'F0C040'); c.r(x + 21, b - 27, 3, 2, 'E07A40'); c.r(x + 21, b - 16, 6, 5, '6C9A66'); c.r(x + 22, b - 15, 4, 2, 'F8F0DC')
def dome(c, x, b, up=False): # yemek kapağı, altında tabak; up: kaldırılmış
    c.r(x, b - 4, 22, 4, O); c.r(x + 1, b - 3, 20, 2, 'FFFFFF'); c.r(x + 3, b - 2, 16, 1, 'B4C4D2'); y = b - 4 - (14 if up is True else int(up))
    for j, k in enumerate((8, 5, 4, 3, 2, 2, 1, 1, 1)): c.r(x + k, y - 9 + j, 22 - 2 * k, 1, O); c.r(x + k + 1, y - 9 + j, 20 - 2 * k, 1, 'B8C2CE' if j else O); c.r(x + k + 2, y - 9 + j, 3, 1, 'FFFFFF') if j > 1 else None; c.r(x + 18 - k, y - 9 + j, 3, 1, '7C8898') if j > 1 else None
    c.r(x + 9, y - 12, 4, 4, O); c.r(x + 10, y - 11, 2, 2, 'E0AE3E'); c.r(x + 1, y - 1, 20, 1, '7C8898')
def teaglass(c, x, b): c.r(x, b - 2, 9, 2, O); c.r(x + 1, b - 2, 7, 1, 'FFFFFF'); c.r(x + 1, b - 9, 7, 8, O); c.r(x + 2, b - 9, 5, 2, 'E4F0F4'); c.r(x + 2, b - 7, 5, 5, 'C8502C'); c.r(x + 2, b - 7, 1, 5, 'F09058'); c.p(x + 1, b - 5, 'C8502C') if False else None
def plate(c, x, b, k): c.r(x + 1, b - 6, 12, 6, O); c.r(x, b - 5, 14, 4, O); c.r(x + 1, b - 5, 12, 4, 'F4F8FC'); c.r(x + 3, b - 4, 8, 2, 'D4DEE8'); (sp(c, x + 3, b - 1, '.wwww.. wwyyww. .wwwwbb', dict(w='FFFFFF', y='F8B830', b='B85A40')) if k == 0 else sp(c, x + 3, b - 1, '.oo.gg. oooog.g .oo.ggg', dict(o='2A3A2A', g='D8424E')))
def dishrack(c, x, b): # bulaşıklık 20x12
    for i, (k, h) in enumerate((('FFFFFF', 9), ('9CC4E4', 8), ('FFFFFF', 9), ('F2B8C0', 7))): c.r(x + 2 + i * 4, b - 2 - h, 3, h, O); c.r(x + 3 + i * 4, b - 1 - h, 2, h - 1, k)
    c.r(x, b - 4, 20, 4, O); c.r(x + 1, b - 3, 18, 1, 'F4F8FC'); [c.r(x + 1 + i * 3, b - 4, 1, 3, 'B8C2CE') for i in range(6)]
def wclock(c, x, y): # duvar saati 13
    for v in range(-6, 7):
        for u in range(-6, 7):
            r = (u * u + v * v) ** .5
            if r <= 6.4: c.p(x + 6 + u, y + 6 + v, O if r > 5.5 else 'BE4A44' if r > 4.3 else 'FFF8E6')
    c.r(x + 6, y + 3, 1, 4, O); c.r(x + 6, y + 6, 3, 1, O)
def calend(c, x, y): c.r(x, y, 12, 15, O); c.r(x + 1, y + 1, 10, 4, 'BE4A44'); c.r(x + 1, y + 5, 10, 9, 'FFF8E6'); [c.p(x + 2 + i * 2, y + 6 + j * 2, '86745A' if (i, j) != (3, 2) else 'D8424E') for i in range(5) for j in range(4)]; c.r(x + 5, y - 1, 2, 2, 'C2A05C')
def cars(c, x, y, f=0, only=None): # iki araba pistte, f: 0-23 tur karesi
    pts = []
    for i in range(720):
        a = -.25 - math.pi / 2 + i * math.pi / 360; s, q = math.sin(a), math.cos(a); pts.append((26.5 + 22.7 * abs(q) ** .77 * (1 if q > 0 else -1), 12.5 + 9.3 * abs(s) ** .77 * (1 if s > 0 else -1)))
    L_ = [0]
    for i in range(720): (a, b), (u, v) = pts[i], pts[(i + 1) % 720]; L_.append(L_[-1] + math.hypot(u - a, v - b))
    for h, k in ((0, YEL), (.5, RED)):
        if only is not None and only != (h > 0): continue
        t = ((f / 24 + h) % 1) * L_[-1]; i = min(719, next(i for i in range(720) if L_[i + 1] >= t)); (a, b), (u, v) = pts[i], pts[(i + 8) % 720]
        hor = abs(u - a) >= abs(v - b); w, rows = (6, '.#..#. #hhaa# #awwd# #aadd# .#..#.') if hor else (5, '.###. #haa# .hwa. .awd. #add# .###.'); sp(c, x + round(a - w / 2), y + round(b) + (3 if hor else 3), rows, dict(h=k[0], a=k[1], d=k[2], w='A8D8F0'))
def track(c, x, y): # yerde oyuncak yarış pisti 54x26, iki araba
    for v in range(26):
        for u in range(54):
            a, b_ = (u - 26.5) / 27, (v - 12.5) / 13; r = abs(a) ** 2.6 + abs(b_) ** 2.6; q = (abs((u - 26.5) / 18.5)) ** 2.6 + abs((v - 12.5) / 5.5) ** 2.6
            if r <= 1 and q >= 1: e = r > .84 or q < 1.45; c.p(x + u, y + v, O if r > .93 or q < 1.12 else ('F4F0E4' if (u // 3 + v // 3) % 2 else 'BE4A44') if e else '4A4C5A')
    [c.r(x + 14 + i * 6, y + 3, 3, 1, 'C8CCD8') for i in range(5)]; [c.r(x + 14 + i * 6, y + 22, 3, 1, 'C8CCD8') for i in range(5)]
    if not isinstance(c, LC): cars(c, x, y)
# ---- banyo
def basin(c, x, b): # ayaklı lavabo 30x30
    c.r(x + 13, b - 28, 4, 6, O); c.r(x + 14, b - 28, 2, 6, 'B8C2CE'); c.r(x + 11, b - 28, 5, 3, O); c.r(x + 11, b - 27, 4, 1, 'F4F8FC'); [(c.r(x + a, b - 25, 4, 3, O), c.r(x + a + 1, b - 25, 2, 2, k)) for a, k in ((7, 'D8424E'), (19, '3B72C4'))]
    for j, k in enumerate((1, 0, 0, 0, 1, 2, 4, 7)): c.r(x + k, b - 22 + j, 30 - 2 * k, 1, O); c.r(x + k + 1, b - 22 + j, 28 - 2 * k, 1, WHT[0] if j < 2 else WHT[1] if j < 5 else WHT[2]) if 0 < j < 7 else None
    c.r(x + 5, b - 20, 20, 2, WHT[2]); c.r(x + 6, b - 20, 18, 1, WHT[3]); c.r(x + 2, b - 18, 1, 3, 'FFFFFF')
    for j in range(14): k = 10 if 2 < j < 10 else 9 if j < 12 else 7; c.r(x + k, b - 14 + j, 30 - 2 * k, 1, O); c.r(x + k + 1, b - 14 + j, 28 - 2 * k, 1, WHT[1] if j < 13 else O); (c.r(x + k + 2, b - 14 + j, 2, 1, 'FFFFFF'), c.r(x + 26 - k, b - 14 + j, 3, 1, WHT[2])) if j < 13 else None
    c.r(x + 24, b - 24, 4, 2, 'F2B8C0'); c.r(x + 2, b - 27, 5, 6, O); c.r(x + 3, b - 26, 3, 4, '9CC4E4'); [c.r(x + 2 + i * 2, b - 30 + i % 2, 1, 4, k) for i, k in enumerate(('BE4A44', '3B72C4', 'E0AE3E'))]
def cabinet(c, x, y, op=False, k='b'): # aynalı ecza dolabı 28x28; op: kapağı açık, kaset içeride
    rr(c, x, y, 28, 28, WHT, 1); c.r(x + 1, y + 25, 26, 2, WHT[2])
    if not op:
        c.r(x + 3, y + 3, 22, 21, O); [c.r(x + 4, y + 4 + j, 20, 1, ('9CC4DC', '86B0CC', '6E98B8')[j // 7]) for j in range(19)]; [c.p(x + 7 + i + s, y + 19 - i - j, 'E4F4FC') for i in range(10) for s in (0, 5) for j in (0, 1)]; c.r(x + 25, y + 12, 2, 4, 'C2A05C'); return
    c.r(x + 2, y + 2, 24, 22, O); c.r(x + 3, y + 3, 22, 20, '4A6480'); c.r(x + 3, y + 3, 22, 2, '34485F'); c.r(x + 3, y + 13, 22, 1, 'E4ECF2')
    for i, q, h in ((4, 'E07A40', 6), (8, 'FFFFFF', 7), (13, '6C9A66', 5), (18, 'F2B8C0', 7)): c.r(x + i, y + 13 - h, 4, h, O); c.r(x + i + 1, y + 14 - h, 2, h - 1, q)
    on(c, 'Tape', lambda: glow(c, lambda c: small(c, x + 9, y + 14, k, 9)))
    c.r(x + 27, y - 1, 9, 31, O); c.r(x + 28, y, 7, 29, 'B4C4D2'); c.r(x + 28, y, 1, 29, 'FFFFFF'); c.r(x + 30, y + 3, 4, 22, '86B0CC'); [c.p(x + 30 + i, y + 16 - i, 'E4F4FC') for i in range(4)]
def toilet(c, x, b): # 24x38 önden: depo, kapak, oturak, gövde
    rr(c, x + 2, b - 38, 20, 5, WHT, 1); rr(c, x + 3, b - 34, 18, 13, WHT, 1); c.r(x + 5, b - 32, 4, 2, O); c.r(x + 5, b - 32, 3, 1, 'B8C2CE'); c.r(x + 17, b - 32, 3, 9, WHT[2])
    rr(c, x + 3, b - 23, 18, 6, WHT, 2) # kalkık kapağın dibi
    for v in range(-7, 8):
        for u in range(-11, 12):
            r = (u / 11.4) ** 2 + (v / 7.4) ** 2
            if r <= 1: c.p(x + 12 + u, b - 13 + v, O if r > .86 else 'FFFFFF' if r > .62 and v < 2 else WHT[1] if r > .46 else WHT[3] if r > .36 else '6EA4D0' if v > -1 else '4A7CAC')
    for j, k in enumerate((2, 3, 4, 5, 5, 5, 4, 3)): c.r(x + k, b - 8 + j, 24 - 2 * k, 1, O); c.r(x + k + 1, b - 8 + j, 22 - 2 * k, 1, WHT[1] if j < 7 else O); (c.r(x + k + 2, b - 8 + j, 2, 1, 'FFFFFF'), c.r(x + 20 - k, b - 8 + j, 3, 1, WHT[2])) if j < 7 else None
    for u in range(-9, 10): e = round(7 * (1 - (u / 11.4) ** 2) ** .5); c.p(x + 12 + u, b - 13 + e, O)
def paper_(c, x, y): c.r(x, y, 9, 3, O); c.r(x + 1, y + 1, 7, 1, 'C2A05C'); c.r(x + 1, y + 2, 7, 6, O); c.r(x + 2, y + 2, 5, 5, 'FFF8F0'); c.r(x + 2, y + 6, 5, 4, 'FFF8F0'); c.r(x + 6, y + 3, 1, 7, 'C8C0C0')
def tub_(c, x, b, water='5AA0D8'): # ayaklı küvet 78x30
    for a in (6, 64): sp(c, x + a, b, '#yyyyyy# .#yyyy#. ..#yy#.. ..####.. '.strip(), dict(y='D8B050'))
    for j in range(20): k = (0, 0, 1, 1, 1, 1, 1, 1, 2, 2, 2, 3, 3, 4, 5, 6, 8, 10, 13, 17)[j]; c.r(x + k, b - 24 + j, 78 - 2 * k, 1, O); c.r(x + k + 1, b - 24 + j, 76 - 2 * k, 1, WHT[0] if j < 4 else WHT[1] if j < 13 else WHT[2]) if 0 < j < 19 else None; c.r(x + 68 - k, b - 24 + j, 8, 1, WHT[2]) if 4 < j < 18 else None
    c.r(x + 1, b - 19, 76, 1, WHT[2]); rr(c, x, b - 30, 78, 9, WHT, 2); c.r(x + 4, b - 28, 70, 5, O); [c.r(x + 5, b - 27 + j, 68, 1, (tuple(v * .72 for v in X(water)), water, tuple(min(255, v * 1.15) for v in X(water)))[j]) for j in range(3)]
    for a, w, h in ((8, 10, 4), (16, 8, 6), (22, 9, 4), (54, 9, 4), (61, 7, 5)): [c.r(x + a + max(0, 1 - j), b - 24 - h + j, w - 2 * max(0, 1 - j), 1, 'FFFFFF' if j < h - 2 else 'D8E8F4') for j in range(h)]; c.p(x + a + w - 2, b - 24 - h + 1, 'F2D8F0'); c.p(x + a + 2, b - 22 - h, 'C8E4F8')
def duck(c, x, b): sp(c, x, b, '...###... ..#yyy#.. ..#yky#.. .##yyoo#. #y#yyy##. #yyyyyyy# #yhhyydy# .#######. '.strip(), dict(y='F4C840', k='2A2430', o='E8742C', h='FFEC98', d='C8922C'))
def curtain_(c, x, y, w, h, side=1, n=30): # halkalı perde: uçları duvara vidalı boru, toplanmış kumaş
    c.r(x + 1, y, w - 2, 4, O); c.r(x + 2, y + 1, w - 4, 1, 'F4F8FC'); c.r(x + 2, y + 2, w - 4, 1, '7C8898'); [(rr(c, a, y - 2, 5, 8, CHR, 1)) for a in (x - 1, x + w - 4)]
    X_ = x + w - n - 7; top = lambda i: y + 5 + (0, 0, 1, 2, 2, 1)[i % 6] # halkalar arasında sarkar
    for i in range(n):
        k = i % 6; e = top(i); hh = y + 5 + h + (0, 1, 2, 2, 1, 0)[k] - e; col = X(('A8C8E0', 'DCECF8', 'FFFFFF', 'F0F8FE', 'CCE0F0', '94B8D6')[k])
        for j in range(hh): band = h - 13 <= j < h - 7 or j in (h - 15, h - 5); c.p(X_ + i, e + j, tuple(v * w_ for v, w_ in zip(col, (.42, .62, .86))) if band else col)
        c.p(X_ + i, e - 1, O); c.p(X_ + i, e + hh, O)
    c.r(X_ - 1, y + 5, 1, h, O); c.r(X_ + n, y + 5, 1, h, O)
    for i in range(0, n, 6): c.r(X_ + i, y - 1, 2, 7, O); c.r(X_ + i, y, 1, 5, 'E0AE3E')
    for i in range(2 if n < 40 else 0): c.r(X_ - 7 - i * 5, y, 1, 5, 'E0AE3E') # boşta kalan halkalar
def towels(c, x, y): c.r(x, y, 26, 3, O); c.r(x + 1, y + 1, 24, 1, 'F4F8FC'); [(c.r(x + a, y + 1, w, h, O), c.r(x + a + 1, y + 1, w - 2, h - 1, P[1]), c.r(x + a + 1, y + 1, w - 2, 1, P[0]), c.r(x + a + w - 3, y + 2, 2, h - 2, P[2]), c.r(x + a + 1, y + h - 5, w - 2, 2, P[0])) for a, w, h, P in ((2, 11, 18, BLU), (15, 9, 14, CRM))]
def hamper(c, x, b): # hasır çamaşır sepeti, kapağından gömlek kolu sarkar 22x27
    for j in range(19):
        k = 1 if j > 14 else 0; c.r(x + k, b - 20 + j, 22 - 2 * k, 1, O)
        for i in range(k + 1, 21 - k): c.p(x + i, b - 20 + j, ('E0BC84', 'B88E58', '8E6638')[(0 if (i // 3 + j // 2) % 2 else 1) if i < 17 else 2 if (i // 3 + j // 2) % 2 else 1])
    c.r(x + 1, b - 1, 20, 1, O); rr(c, x - 1, b - 25, 24, 6, ('F4D8A4', 'D0A468', '9A7040', ''), 2); c.r(x + 9, b - 27, 6, 3, O); c.r(x + 10, b - 26, 4, 1, 'D0A468')
    c.r(x + 3, b - 21, 8, 12, O); c.r(x + 4, b - 21, 6, 11, 'E4ECF2'); c.r(x + 4, b - 21, 2, 11, 'FFFFFF'); c.r(x + 4, b - 12, 6, 2, 'BE4A44') # kol
    c.r(x + 13, b - 21, 6, 6, O); c.r(x + 14, b - 21, 4, 5, '5A88B8')
def chessst(c, x, b, mv=0, wb=13, db=0): # taburede satranç 30x30
    [c.r(x + a, b - 9, 4, 9, O) or c.r(x + a + 1, b - 9, 2, 8, WD['b']) for a in (3, 23)]; rr(c, x, b - 21, 30, 13, WOD, 1)
    [c.r(x + 3 + i * 4, b - 19 + j * 3, 4, 3, 'E8DCC0' if (i + j) % 2 else '5A6E90') for i in range(6) for j in range(3)]
    K = dict(w='FFFFFF', d='B4C4D2'); D_ = dict(w='6A9CDC', d='2E5088')
    pawn = '.##. #wd# .##. #wd# #wd# ####'; sp(c, x + 4, b - wb, pawn, K); sp(c, x + 21, b - (db or (12 if mv else 15)), pawn, D_); sp(c, x + 10, b - 12, '#.#.#. #w#w#. #www#. .#w#.. .#w#.. .#d#.. #www#. ######'.replace('######', '#####.'), D_); sp(c, x + 16, b - 11, pawn, K)
# ---- yatak odası
def wardrobe(c, x, b): # 44x58
    c.r(x + 2, b - 3, 5, 3, O); c.r(x + 37, b - 3, 5, 3, O); wood(c, x, b - 54, 44, 52, 'b', 7); rr(c, x - 2, b - 58, 48, 6, WOD, 1); c.r(x + 14, b - 61, 16, 4, O); c.r(x + 15, b - 60, 14, 3, WD['a']); c.r(x + 20, b - 60, 4, 2, 'E0C880')
    for i in (0, 1):
        a = x + 3 + i * 19; rr(c, a, b - 50, 19, 38, WOD, 1); rr(c, a + 3, b - 47, 13, 15, (WD['c'], WD['b'], WD['hi'], ''), 2, WD['d']); rr(c, a + 3, b - 29, 13, 14, (WD['c'], WD['b'], WD['hi'], ''), 1, WD['d']); c.p(a + 9, b - 40, WD['hi']); sp(c, a + 7, b - 37, '..h.. .hah. ..h..', dict(h=WD['hi'], a='E0C880'))
    [(c.r(x + a, b - 33, 2, 6, O), c.r(x + a, b - 33, 1, 5, 'F0D898')) for a in (18, 24)]; rr(c, x + 3, b - 11, 38, 8, WOD, 1); [c.r(x + a, b - 8, 4, 2, 'E0C880') for a in (9, 31)]
    sp(c, x + 34, b - 12, '#### #rh# #rd# #rh# #rd# #rh# #rdr #rh# .##.', dict(r='BE4A44', h='E88874', d='8A2E34')) # kapağa sıkışan etek
def nstand(c, x, b, kind=0): # komodin 22x24 + üstü
    [c.r(x + a, b - 3, 3, 3, O) for a in (1, 18)]; wood(c, x, b - 22, 22, 20, 'b'); rr(c, x - 1, b - 24, 24, 4, WOD, 1)
    for j in (0, 1): rr(c, x + 3, b - 19 + j * 8, 16, 8, WOD, 1); c.r(x + 9, b - 16 + j * 8, 4, 2, O); c.r(x + 9, b - 16 + j * 8, 4, 1, 'F0D898')
    n = 'LampR' if kind else 'LampL'; on(c, n, lambda: lamp_(c, x + (2 if kind == 0 else 9), b - 23)); alt(c, n + 'Off', lambda: lamp_(c, x + (2 if kind == 0 else 9), b - 23, False))
    if kind == 0: sp(c, x + 14, b - 23, '.a..a. .####. #wwww# #w#ww# #w##w# #wwww# .####. #....#', dict(a='E0AE3E', w='FFF8E6')) # çalar saat
    else: c.r(x, b - 26, 9, 4, O); c.r(x + 1, b - 25, 7, 2, '5A88B8'); c.r(x + 1, b - 24, 7, 1, 'FFF8E6'); c.r(x + 1, b - 28, 7, 3, O); c.r(x + 2, b - 27, 5, 1, 'BE4A44') # kitaplar
def vanity(c, x, b): # tuvalet masası 44x52, oval ayna
    for v in range(-15, 16):
        for u in range(-12, 13):
            r = (u / 12.4) ** 2 + (v / 15.4) ** 2
            if r <= 1: c.p(x + 22 + u, b - 36 + v, O if r > .92 else 'F0D090' if r > .80 and u + v < 0 else 'B88A48' if r > .76 else O if r > .70 else ('8E9CC0' if v < -2 else '7A88B0' if v < 6 else '66749C'))
    [c.p(x + 17 + i + s, b - 30 - i * 2 - j, 'DCE8F8') for i in range(6) for j in (0, 1) for s in (0, 1, 5)]; c.r(x + 20, b - 53, 5, 3, O); c.r(x + 21, b - 52, 3, 2, 'BE4A44')
    [(wood(c, x + a, b - 17, 14, 15, 'b'), rr(c, x + a + 2, b - 14, 10, 6, WOD, 1), c.r(x + a + 6, b - 12, 2, 1, 'F0D898'), rr(c, x + a + 2, b - 8, 10, 5, WOD, 1), c.r(x + a + 6, b - 6, 2, 1, 'F0D898'), c.r(x + a + 1, b - 2, 3, 2, O), c.r(x + a + 10, b - 2, 3, 2, O)) for a in (1, 29)]
    rr(c, x - 1, b - 21, 46, 5, WOD, 1); c.r(x + 14, b - 21, 16, 3, 'F2E8DC'); [c.p(x + 14 + i, b - 18, 'F2E8DC') for i in range(0, 16, 2)]
    sp(c, x + 2, b - 20, '.yy. .##. #pp# #ph# #pp# #pp# .##.', dict(y='E0AE3E', p='CC7E90', h='FFE0E8')); sp(c, x + 8, b - 20, '.gg. #ww# #aa# #aa# ####', dict(g='E0AE3E', w='E8F8F0', a='7ABCA8')); sp(c, x + 32, b - 20, '.######. #hhrrdd# #rryyrd# ########', dict(h='E88874', r='BE4A44', d='8A2E34', y='F0D898'))
def stool_(c, x, b): c.r(x + 2, b - 7, 3, 7, O); c.r(x + 17, b - 7, 3, 7, O); c.r(x + 3, b - 7, 1, 6, WD['a']); c.r(x + 18, b - 7, 1, 6, WD['a']); rr(c, x, b - 14, 22, 8, RED, 2); [c.p(x + 5 + i * 4, b - 11, 'F0C870') for i in range(4)]
def bed2(c, m, b, st=0): # çift kişilik yatak 80x70; st 1: yorgan sıyrılmış, kaset görünür
    wood(c, m - 41, b - 68, 82, 34, 'b', 4); [(rr(c, m - 37 + i * 25, b - 63, 24, 20, WOD, 1), rr(c, m - 34 + i * 25, b - 60, 18, 14, (WD['c'], WD['b'], WD['hi'], ''), 2, WD['d'])) for i in range(3)]; rr(c, m - 43, b - 72, 86, 5, WOD, 1); [(rr(c, m + s, b - 77, 7, 9, WOD, 2)) for s in (-44, 37)]
    c.r(m - 38, b - 42, 76, 42, O); c.r(m - 37, b - 41, 74, 40, CRM[1]); c.r(m - 37, b - 41, 74, 1, 'FFFFFF'); [c.r(m - 37 + i * 9, b - 26 + (i % 2), 5, 1, CRM[2]) for i in range(8)]
    for a in (m - 34, m + 4): # yastık: köşeli, ortası çökük
        rr(c, a, b - 46, 30, 16, CRM, 3); c.r(a + 8, b - 40, 13, 5, 'DCCFB4'); c.r(a + 9, b - 41, 11, 1, 'F4ECDA'); c.p(a + 3, b - 34, CRM[2]); [c.p(a + 4 + i * 3, b - 32, 'E88874') for i in range(8)]
    top = b - 24
    for j in range(24): # yorgan: kare kare yamalı
        for i in range(74):
            if st and i > 34 and j < (i - 34) * .55 * st and j < 17: continue
            u, v = (i // 12 + j // 8) % 3, (i % 12, j % 8); k = (RED[1], 'A83A44', 'C8644E')[u]
            if v[0] == 0 or v[1] == 0: k = RED[2]
            elif v in ((6, 4), (5, 4), (6, 3), (5, 3)): k = 'F0C870'
            elif v in ((6, 2), (4, 4), (7, 3), (5, 5)): k = RED[0]
            c.p(m - 37 + i, top + j, k if j < 21 else tuple(t * .72 for t in X(k)))
    c.r(m - 37, top - 3, 74 if not st else 36, 4, RED[0]); c.r(m - 37, top + 1, 74 if not st else 36, 1, RED[3])
    if st:
        for i in range(35, 74): e = min(17, int((i - 34) * .55 * st)); c.r(m - 37 + i, top + e, 1, 3, RED[0]); c.p(m - 37 + i, top + e + 3, RED[3]); c.r(m - 37 + i, top - 3, 1, e + 2, CRM[1])
        on(c, 'Tape', lambda: glow(c, lambda c: small(c, m + 18, b - 27, 'r', 10)))
    c.r(m - 38, b - 1, 76, 1, O)
def sports(c, x, b): on(c, 'Ball', lambda: ball_(c, x, b)); dumb_(c, x, b)
def ball_(c, x, b):
    for v in range(-6, 7):
        for u in range(-6, 7):
            r = (u * u + v * v) ** .5
            if r <= 6.4: c.p(x + 7 + u, b - 7 + v, O if r > 5.5 else 'E08848' if u + v < 3 else 'B4602C')
    c.r(x + 7, b - 12, 1, 11, '6A3018'); c.r(x + 2, b - 7, 11, 1, '6A3018'); c.p(x + 4, b - 10, 'FFC890'); c.p(x + 5, b - 11, 'FFC890')
def dumb_(c, x, b):
    for i, y in enumerate((b, b - 6)): a = x + 17 + i * 3; [(c.r(a + s, y - 7, 5, 7, O), c.r(a + s + 1, y - 6, 3, 5, '5A5E6E'), c.r(a + s + 1, y - 6, 1, 5, '9A9EB0')) for s in (0, 10)]; c.r(a + 5, y - 5, 5, 3, O); c.r(a + 5, y - 4, 5, 1, 'C8CCD8')
# ---- çamaşırlık
def washer(c, x, b, st=0, k='g'): # 34x40; st 0 kapalı, 1 kapağı açık ve kaset içinde
    c.r(x + 2, b - 2, 5, 2, O); c.r(x + 27, b - 2, 5, 2, O); rr(c, x, b - 40, 34, 39, WHT, 1); c.r(x + 29, b - 31, 4, 28, WHT[2]); c.r(x + 1, b - 32, 32, 1, WHT[3]); c.r(x + 1, b - 31, 32, 1, 'FFFFFF')
    rr(c, x + 3, b - 38, 11, 5, WHT, 1, WHT[3]); c.r(x + 6, b - 36, 5, 1, WHT[3])
    for v in range(-2, 3):
        for u in range(-2, 3): c.p(x + 20 + u, b - 36 + v, O if abs(u) + abs(v) > 2 and abs(u) + abs(v) < 4 else 'B8C2CE' if abs(u) + abs(v) < 3 else WHT[1])
    c.p(x + 20, b - 37, O); [c.r(x + 25 + i * 3, b - 37, 2, 2, q) for i, q in enumerate(('3CB464', 'D8424E'))]; X_, Y_ = x + 17, b - 17
    for v in range(-11, 12):
        for u in range(-11, 12):
            r = (u * u + v * v) ** .5
            if r <= 11.3: c.p(X_ + u, Y_ + v, O if r > 10.4 else ('FFFFFF' if u + v < -4 else CHR[1] if u + v < 6 else CHR[2]) if r > 8.4 else O if r > 7.6 else ('22303A' if not st else '3A4A54' if v < 0 else '2C3A44'))
    if not st: # camın arkasında çamaşır, yansıma
        sp(c, X_ - 6, Y_ + 7, '....rr....... ..rrrraabb... .rrraaaabbbb. rrraaaaabbbbb .raaawwabbbb. ..aawwwwbbb..', dict(r='8A4448', a='4A6A8A', b='5E7A54', w='A8A8A0')); [c.p(X_ - 5 + i, Y_ - 1 - i, '8AA8B8') for i in range(5)]; [c.p(X_ - 4 + i, Y_ - 1 - i, '8AA8B8') for i in range(4)]; c.r(X_ + 9, Y_ - 2, 2, 5, O); c.r(X_ + 9, Y_ - 1, 1, 3, 'F4F8FC'); return
    [c.p(X_ + u, Y_ + v, '4E606C') for u in range(-6, 7, 3) for v in range(-5, 6, 3) if u * u + v * v < 40]; on(c, 'Tape', lambda: glow(c, lambda c: small(c, X_ - 5, Y_ - 4, k, 10)))
    for v in range(-11, 12): # sola açılmış kapak, dar elips
        for u in range(-5, 6):
            r = (u / 5.3) ** 2 + (v / 11.3) ** 2
            if r <= 1: c.p(x - 1 + u, Y_ + v, O if r > .82 else CHR[0] if r > .5 and u < 0 else CHR[1] if r > .45 else '9CC4D4' if v < 0 else '7AA4B8')
def bottle(c, x, b, P, h=13, cap='E8DCC0', lab='FFF8E6'): rr(c, x, b - h, 8, h, P, 2); c.r(x + 2, b - h - 3, 4, 4, O); c.r(x + 3, b - h - 2, 2, 2, cap); c.r(x + 1, b - 7, 6, 4, lab); c.r(x + 2, b - 6, 3, 1, P[2])
def boxd(c, x, b, P, h=14): c.r(x, b - h, 11, h, O); c.r(x + 1, b - h + 1, 9, h - 2, P[1]); c.r(x + 1, b - h + 1, 9, 2, P[0]); c.r(x + 9, b - h + 3, 1, h - 4, P[2]); c.r(x + 2, b - h + 4, 6, 6, 'FFF8E6'); sp(c, x + 3, b - h + 9, '.a.. aaa. .aaa ..a.', dict(a=P[2]))
def microsc(c, x, b): sp(c, x, b, '...##....... ..#hh#...... ..#ha##..... ...#aad#.... ....#aad#... .....#ad#... ....##d#a#.. ...#hh#.#a#. ....##..#a#. .########a#. .#wwwwww#a#. ..#####.#a#. ..#aaaaaad#. .#haaaaaaad# .########### '.strip(), dict(h='F4F8FC', a='98A4B4', d='4A5464', w='A8F0C0'))
def specimen(c, x, b, k): # kavanozda örnek: k 0 mantar, 1 yaprak
    c.r(x + 1, b - 14, 9, 3, O); c.r(x + 2, b - 13, 7, 1, 'C2A05C'); c.r(x, b - 12, 11, 12, O); c.r(x + 1, b - 11, 9, 10, 'A8D4C0'); c.r(x + 1, b - 11, 1, 10, 'E8FFF4'); c.r(x + 1, b - 3, 9, 2, '8A6A4A')
    sp(c, x + 2, b - 3, '.rrr... rwrrr.. rrrwr.. ..w..rr ..w..w.', dict(r='D85A4C', w='FFF4E4')) if k == 0 else sp(c, x + 2, b - 3, '...g... .g.g.g. .gggdg. ..gdg.. ...d...', dict(g='4E9A54', d='2C6A3C'))
def line_(c, x, y, w): # çamaşır ipi 96: tişört, pantolon, havlu, çoraplar
    Y = lambda i: y + round(4 * (1 - ((i - w / 2) / (w / 2)) ** 2))
    for i in range(w): c.p(x + i, Y(i), 'F0E8D4'); c.p(x + i, Y(i) + 1, '7A8070')
    [c.r(x + a, y - 2, 2, 5, 'C2A05C') for a in (-1, w - 1)]; peg = lambda a: (c.r(x + a, Y(a) - 2, 2, 6, O), c.r(x + a, Y(a) - 2, 1, 5, 'F0C890'))
    a, e = x + 6, Y(14); S_ = dict(o='E08A44', h='F8B878', d='B4602C', w='FFF8E6'); sp(c, a, e + 20, '..####...####.. .#hooo###oood#. #hoooooooooood# #hooooooooooood #hoooooooooood# .##hooooooood## ..#hooooooood#. ..#hwwwwwwwww#. ..#hwwwwwwwww#. ..#hooooooood#. ..#hooooooood#. ..#hooooooood#. ..#hooooooood#. ..#hooooooood#. ..#hooooooood#. ..#hoooooooodd# ..#ddddddddd#.. ..###########..'.replace('#hooooooooooood', '#hoooooooooood#').replace('#hoooooooodd#', '#hooooooood#.'), S_); peg(9); peg(17)
    a, e = x + 27, Y(33); [c.r(a, e + 1 + j, 14, 1, O) for j in range(24)]; c.r(a + 1, e + 2, 12, 22, '56709C'); c.r(a + 1, e + 2, 2, 22, '8AA4CC'); c.r(a + 11, e + 2, 2, 22, '384E78'); c.r(a + 1, e + 4, 12, 1, '384E78'); [c.p(a + 6, e + 10 + j, O) for j in range(15)]; [c.p(a + 7, e + 10 + j, O) for j in range(15)]; c.r(a + 1, e + 21, 5, 1, '8AA4CC'); c.r(a + 8, e + 21, 5, 1, '8AA4CC'); peg(29); peg(38)
    a, e = x + 47, Y(55); c.r(a, e + 1, 18, 17, O); c.r(a + 1, e + 2, 16, 15, 'F2ECDC'); c.r(a + 1, e + 2, 2, 15, 'FFFFFF'); c.r(a + 15, e + 2, 2, 15, 'C8BC9C'); c.r(a + 1, e + 12, 16, 2, '6C9A66'); c.r(a + 1, e + 15, 16, 1, '6C9A66'); peg(49); peg(61)
    for q in (72, 81): e = Y(q + 2); sp(c, x + q, e + 14, '#####.. #rrr#.. #www#.. #www#.. #wwd#.. #wwd### #wwwwr# #wwwrr# .#####.', dict(w='F4F4EE', r='BE4A44', d='C0C4C8')); peg(q + 1)
def ironb(c, x, b): # ütü masası 52x24 ve ütü
    for i in range(22): c.r(x + 12 + i, b - 1 - round(i * .75), 2, 2, '5A6074'); c.r(x + 38 - i, b - 1 - round(i * .75), 2, 2, '8A90A4')
    c.r(x + 10, b - 2, 7, 2, O); c.r(x + 35, b - 2, 7, 2, O); c.r(x + 3, b - 20, 49, 5, O); c.r(x, b - 19, 52, 3, O); c.r(x + 3, b - 19, 48, 3, '9CB8D4'); c.r(x + 1, b - 18, 3, 1, '9CB8D4'); c.r(x + 3, b - 19, 48, 1, 'E4F0FA'); [c.p(x + 6 + i * 5, b - 17, 'F4F8FC') for i in range(9)]
    on(c, 'Iron', lambda: iron_(c, x, b))
    c.r(x + 6, b - 24, 16, 5, O); c.r(x + 7, b - 23, 14, 2, 'F4F8FC'); c.r(x + 7, b - 21, 14, 1, 'BE4A44') # katlı gömlek
def iron_(c, x, b):
    sp(c, x + 30, b - 19, '....#######... ...#gggggdd#.. ...#g#####gd#. ..#hg#...#gd#. .#hggggggggd#. #hgggggggggdd# #wwwwwwwwwwww# ##############', dict(g='3B9E56', h='9AE8AC', d='24683C', w='D8E0EA')); [c.p(x + 44 + i, b - 24 - i, O) for i in range(4)]
def basket_(c, x, b): # hasır sepet, taşan çamaşır 34x24
    for a, w, h, P in ((2, 13, 8, RED), (11, 12, 11, CRM), (20, 12, 8, BLU)): rr(c, x + a, b - 13 - h, w, h + 5, P, 3); c.r(x + a + 3, b - 9 - h, w - 6, 1, P[2]); c.r(x + a + 5, b - 7 - h, w - 8, 1, P[2])
    for j in range(14):
        k = j // 5; c.r(x + k, b - 14 + j, 34 - 2 * k, 1, O)
        if 0 < j < 13: [c.p(x + i, b - 14 + j, ('E0BC84', 'B88E58', '8E6638')[(0 if (i // 3 + j // 2) % 2 else 1) if i < 27 else 2 if (i // 3 + j // 2) % 2 else 1]) for i in range(k + 1, 33 - k)]
    c.r(x - 1, b - 15, 36, 3, O); c.r(x, b - 14, 34, 1, 'F4D8A4'); sp(c, x + 25, b - 6, '#### #bb# #bb# #bh# ####', dict(b='5A88B8', h='9CC4E4'))
def bucket(c, x, b): # kova ve paspas
    c.r(x + 14, b - 44, 3, 40, O); c.r(x + 15, b - 44, 1, 39, WD['a']); rr(c, x, b - 14, 18, 14, BLU, 2); c.r(x + 1, b - 13, 16, 2, '24406A'); c.r(x + 2, b - 8, 14, 1, BLU[2]); c.r(x + 14, b - 13, 3, 2, O); c.r(x + 3, b - 12, 9, 1, '9CC4E4')
# ---- salon ve koridor
# dış kapının parçaları: dört çeyrek, işaretleri orb sayaçlarındaki gibi
Q = dict(r=(-1, -1), b=(1, -1), y=(-1, 1), g=(1, 1)); SYM = dict(r='..#.. ..#.. .###. .###. #####', b='..#.. .###. ##### ##### .###.', y='..#.. .###. ##### .###. ..#..', g='##### ##### ##### #####')
def quarter(c, x, y, k, full, edge=False): # çeyrek parça; x,y: bütün dairenin ortası
    s, t = Q[k]; d, m, l = CK[k]
    for v in range(1, 12):
        for u in range(1, 12):
            r = math.hypot(u, v)
            if r > 11.4: continue
            rim = r > 10.2 or u == 1 or v == 1; px_, py_ = x + s * u, y + t * v
            if full: # üst-sol ışık alır; iç köşe madeni
                lit = (u if s < 0 else 12 - u) + (v if t < 0 else 12 - v)
                q = 'F0D898' if u + v <= 4 else l if rim and lit > 11 else d if rim else m
                c.p(px_, py_, q)
            else: c.p(px_, py_, d if rim else '14121E')
    a, b_ = x + s * 5 - 2, y + t * 5 - 2
    for j, row in enumerate(SYM[k].split()):
        for i, ch in enumerate(row):
            if ch == '#': c.p(a + i, b_ + j, 'FFF8E6' if full else d)
def exitdoor(c, x, b, on_='', seam=None): # dış kapı 56x66: iki kanat, ortada dört çeyrekli mühür
    rr(c, x, b - 65, 56, 66, ('DCD0B8', 'B0A48C', '7A6E60', ''), 1); c.r(x + 5, b - 60, 46, 60, O)
    c.r(x + 6, b - 59, 44, 59, '3E3454'); c.r(x + 6, b - 59, 44, 1, '7A6C98'); c.r(x + 6, b - 59, 1, 59, '7A6C98'); c.r(x + 49, b - 58, 1, 58, '241E34'); c.r(x + 28, b - 59, 1, 59, O)
    for a in (9, 31): rr(c, x + a, b - 57, 16, 12, ('2A2238', '342B48', '6A5C88', ''), 1, '1E1828'); rr(c, x + a, b - 14, 16, 12, ('2A2238', '342B48', '6A5C88', ''), 1, '1E1828')
    X_, Y_ = x + 28, b - 30
    for v in range(-15, 16):
        for u in range(-15, 16):
            r = math.hypot(u, v)
            if r <= 14.6: c.p(X_ + u, Y_ + v, O if r > 13.5 else 'D8E0EC' if r > 12.4 and u + v < -5 else '5E687C' if r > 12.4 and u + v > 6 else '98A2B4' if r > 11.4 else '241E30')
    for u, v in ((0, -12), (0, 12), (-12, 0), (12, 0)): c.p(X_ + u, Y_ + v, '3A4254')
    for k in 'rbyg':
        if k in on_: glow(c, lambda c: quarter(c, X_, Y_, k, True))
        else: quarter(c, X_, Y_, k, False)
        alt(c, 'Sock' + k.upper(), lambda: glow(c, lambda c: quarter(c, X_, Y_, k, True)))
    for a in (24, 30): c.r(x + a, b - 14, 3, 6, O); c.r(x + a + (0 if a == 24 else 1), b - 13, 2, 4, 'F0D898')
    glow(c, lambda c: c.r(x + 6, b - 1, 44, 1, 'C8D8FF'))
    line = lambda seam: glow(c, lambda c: (c.r(x + 28, b - 59, 1, 14, seam), c.r(x + 28, b - 15, 1, 15, seam), c.r(x + 5, b - 60, 46, 1, seam), c.r(x + 5, b - 60, 1, 60, seam), c.r(x + 50, b - 60, 1, 60, seam)))
    alt(c, 'Seam', lambda: line('FFFFFF')) # parça takılınca parlayan kenarlar; rengi oyunda verilir
    if seam: line(seam)
def odoor(c, x, b): # çocuğun odasının açık kapısı 34x59
    rr(c, x, b - 58, 34, 59, ('DCD0B8', 'B0A48C', '7A6E60', ''), 1); c.r(x + 5, b - 53, 24, 53, O)
    for j in range(52): c.r(x + 6, b - 52 + j, 22, 1, ('5E8288' if j == 0 else '4F7078') if j < 28 else ('CCC0A6' if j == 28 else '938A80') if j < 37 else ('7C5C52', '6A4C46')[j % 5 == 0])
    glow(c, lambda c: [c.r(x + 12 + j // 6, b - 15 + j, 8 + j // 4, 1, '9CC4EC') for j in range(15)]); c.r(x + 6, b - 52, 5, 52, O); c.r(x + 6, b - 52, 4, 52, WD['a']); c.r(x + 6, b - 52, 1, 52, WD['hi']); c.r(x + 8, b - 24, 2, 3, 'F0D898')
# ---- salon ve koridor
def flamp(c, x, b, on=True): # ayaklı lamba, kısa: 19x46
    c.r(x + 3, b - 4, 13, 4, O); c.r(x + 4, b - 3, 11, 2, 'B88A44'); c.r(x + 4, b - 3, 11, 1, 'F0D08A'); c.r(x + 8, b - 32, 3, 29, O); c.r(x + 9, b - 32, 1, 28, 'D8AC5C'); c.r(x + 7, b - 18, 5, 3, O); c.r(x + 8, b - 17, 3, 1, 'F0D08A')
    for j in range(-1, 15): k = (14 - max(0, min(13, j))) // 3; c.r(x + k - 1, b - 46 + j, 21 - 2 * k, 1, '8A5830')
    f = lambda c: [c.r(x + (14 - j) // 3, b - 46 + j, 19 - 2 * ((14 - j) // 3), 1, ('A89A88' if j < 5 else '988A7C') if not on else 'FFF4C8' if j < 5 else 'FFE2A0' if j < 11 else 'F4C27A') for j in range(14)]; glow(c, f) if on else f(c); [c.p(x + i, b - 31, 'C2885A') for i in range(0, 19, 2)]
def phone(c, x, b): # çevirmeli telefon 20x14
    sp(c, x, b, '.##................. ########......###### '.strip().split()[0] + ' ' + '.##################. #hhhaaaaaaaaaaaadd#. #haa############aad# .###.#haaaad#...###. ....#hawwwwad#...... ...#haww#wwwad#..... ...#haw###wwad#..... ..#haaww#wwaaad#.... ..#haaawwwaaadd#.... ..##############.... ', dict(h='F0907C', a='C04A44', d='842C34', w='FFF4E0'))
def vase(c, x, b): sp(c, x, b, '..p....y... .pwp..yoy.. ..p.p..y.r. ..g.pwp.rwr .gg..pg..r. ..gg.g.gg.. ...ggggg... ...#####... ....#h#.... ...#hbb#... ..#hbbbd#.. ..#hbwbd#.. ..#hbbbd#.. ...#bbd#... ...#####...', dict(p='F2A0B0', w='FFF4F4', y='FFD860', o='E07A30', r='D8585C', g='5A9458', h='B8DCF0', b='5A88B8', d='35587F'))
def shelfclock(c, x, b): # kemerli masa saati 18x20
    for j in range(20): k = (6, 4, 3, 2, 1, 1)[j] if j < 6 else 0 if j < 17 else -1; c.r(x + k, b - 20 + j, 18 - 2 * k, 1, O); c.r(x + k + 1, b - 20 + j, 16 - 2 * k, 1, WD['a'] if j < 17 else WD['b']) if 0 < j < 19 else None; c.p(x + k + 1, b - 20 + j, WD['hi']) if 0 < j < 19 else None
    [c.p(x + 9 + u, b - 11 + v, 'C2A05C' if u * u + v * v > 20 else 'FFF8E6') for u in range(-5, 6) for v in range(-5, 6) if u * u + v * v < 30]; c.r(x + 9, b - 14, 1, 4, O); c.r(x + 9, b - 11, 3, 1, O); c.r(x + 6, b - 4, 6, 1, 'E0C880')
def coats(c, x, y): # askılık: çocuğun yağmurluğu, babanın paltosu
    rr(c, x, y, 38, 6, WOD, 1); [(c.r(x + a, y + 4, 3, 4, O), c.r(x + a + 1, y + 4, 1, 3, 'F0D08A')) for a in (7, 26)]
    sp(c, x, y + 31, '.....###...... ....#hyy#..... ...#hyyyd#.... ...#y###yd#... ..##hyyyyd##.. .#hhyyyyyyyd#. #hyyyyydyyyyd# #hy#hyydyyd#yd #hy#hybdybd#yd #hy#hyydyyd#yd #hy#hyydyyd#yd #yd#hybdybd#yd ####hyydyyd### ...#hyydyyd#.. ...#hybdybd#.. ...#hyydyyd#.. ...#hyydyyd#.. ...#hyydyyd#.. ...#hyydyyd#.. ...#yyydydd#.. ...#########..', dict(y='E8B83C', h='FFE48A', d='B4862A', b='5A3E1C')); c.r(x + 14, y + 17, 1, 7, O)
    X_ = x + 16; P = dict(b='66769C', h='94A4C8', d='46547A'); [c.r(X_ + 5 - min(j, 4), y + 8 + j, 11 + 2 * min(j, 4) - 0, 1, O) for j in range(26)]; [c.r(X_ + 6 - min(j, 4), y + 9 + j, 9 + 2 * min(j, 4), 1, P['b']) for j in range(24)]; [c.r(X_ + 2, y + 13 + 0, 1, 20, P['h'])]; c.r(X_ + 5, y + 16, 1, 18, O); c.r(X_ + 15, y + 16, 1, 18, O); c.r(X_ + 1, y + 29, 4, 6, O) if False else None
    c.r(X_ + 5, y + 34, 11, 10, O); c.r(X_ + 6, y + 14, 9, 29, P['b']); c.r(X_ + 6, y + 14, 2, 29, P['h']); c.r(X_ + 13, y + 14, 2, 29, P['d']); c.r(X_ + 10, y + 18, 1, 25, P['d']); [(c.p(X_ + 9 - i, y + 9 + i, P['d']), c.p(X_ + 11 + i, y + 9 + i, P['d'])) for i in range(4)]; c.r(X_ + 9, y + 9, 3, 3, 'BE4A44'); [c.p(X_ + 9, y + 20 + i * 6, 'E0C880') for i in range(4)]; c.r(X_ + 16, y + 13, 3, 20, P['d']); c.r(X_ + 1, y + 33, 5, 1, O); c.r(X_ + 15, y + 33, 5, 1, O)
def shoes_(c, x, b): # ayakkabılık 28x19
    wood(c, x, b - 19, 28, 19, 'b'); [c.r(x + 2, b - 16 + j * 8, 24, 6, WD['e']) for j in (0, 1)]
    for a, e, k, l in ((3, b - 10, 'BE4A44', 'FFFFFF'), (15, b - 10, '5A88B8', 'FFFFFF'), (3, b - 2, '5A3A2C', 'C89A6A'), (15, b - 2, 'E8DCC0', 'BE4A44')): sp(c, x + a, e, '.kk..... kkkkkk.. kkklkkkk wwwwwwww', dict(k=k, l=l, w='F4F0E4' if l == 'FFFFFF' else '2A1814'))
def mirror_(c, x, y): rr(c, x, y, 20, 30, ('F0D090', 'B88A48', '7E5A2C', ''), 3); rr(c, x + 3, y + 3, 14, 24, ('A8BCD8', '8498BC', '6A7EA4', ''), 2, '5A3C1E'); [c.p(x + 6 + i + s, y + 20 - i * 2 - j, 'E4F0FC') for i in range(6) for j in (0, 1) for s in (0, 1)]
def pdoor(c, x, b, k, fill=0., st=0): # renkli kapı 30x54: fill orb doluluğu; st 0 kapalı, 1 aralanmış, 2 açık, 3 görev bitti
    d, m, l = CK[k]; rr(c, x, b - 58, 34, 59, ('DCD0B8', 'B0A48C', '7A6E60', ''), 1); c.r(x + 5, b - 53, 24, 53, O); X_, Y_, W_, H_ = x + 6, b - 52, 22, 52; g = lambda t, q: tuple(u * (1 - q) + v * q for u, v in zip(X(t), X('6A6474')))
    if st: # içerinin ışığı
        glow(c, lambda c: [c.r(X_, Y_ + j, W_, 1, tuple(v * (.22 + .5 * max(0, j - 18) / 34) for v in X(m))) for j in range(H_)]); [c.r(X_, b - 7 + j, W_, 1, tuple(v * (.7 + j * .04) for v in X(m))) for j in range(7)]
    w = {0: W_, 1: 13, 2: 5, 3: W_}[st]; cut = H_ - int(H_ * (1 if st else fill))
    for j in range(H_):
        sk = (0 if w == W_ else round((3 if st == 1 else 5) * 1)); lo = Y_ + j
        if st in (1, 2) and (j < sk or j >= H_ - 0): continue
        on = j >= cut; b0, h0, d0 = (m, l, d) if on else (g(m, .52), g(l, .45), g(d, .45)); b0 = tuple(u * (.80 if on else .62) for u in (X(b0) if isinstance(b0, str) else b0))
        c.r(X_, lo, w, 1, b0); c.p(X_, lo, h0); c.p(X_ + w - 1, lo, d0)
        q = max(1, w // 6); pn = [(5, 21), (26, 46)]
        for a, e in pn:
            if a <= j <= e and w > 6: c.r(X_ + q, lo, w - 2 * q, 1, d0 if j in (a,) else h0 if j == e else tuple(u * .84 for u in b0)); c.p(X_ + q, lo, d0); c.p(X_ + w - 1 - q, lo, h0)
    if st == 0:
        if 0 < fill < 1: glow(c, lambda c: (c.r(X_, Y_ + cut, W_, 1, l), c.r(X_ + 2, Y_ + cut - 1, 5, 1, m), c.r(X_ + 12, Y_ + cut - 1, 6, 1, m)))
        c.r(X_, Y_, W_, 1, l if fill >= 1 else g(l, .6)); orbk = l if fill >= 1 else g(m, .5) # ortadaki yuva: orb buradan girer
        sp(c, X_ + 7, Y_ + 28, '..####.. .#yyyy#. #yoooow# #yoooow# .#wwww#. ..####..'.replace('w', 'y'), dict(y='C2A05C', o='1A1C30')); f = lambda c: (c.r(X_ + 9, Y_ + 24, 4, 2, orbk), c.p(X_ + 9, Y_ + 24, 'FFFFFF' if fill >= 1 else orbk)); glow(c, f) if fill > 0 else f(c)
        c.r(X_ + W_ - 4, Y_ + 31, 3, 4, O); c.r(X_ + W_ - 4, Y_ + 31, 2, 3, 'F0D898')
    elif st == 1: c.r(X_ + w - 3, Y_ + 31, 2, 3, 'F0D898'); c.p(X_ + w, Y_ + 32, O); c.r(X_ + w, Y_ + 3, 1, 49, O)
    elif st == 2: c.r(X_ + w, Y_ + 5, 1, 47, O)
def pillow(c, x, b, P): rr(c, x, b - 13, 17, 13, P, 3); [c.p(x + 4 + i * 4, b - 7 + (i % 2) * 2 - 1, P[0]) for i in range(3)]
def fcup(c, x, b, P): c.r(x, b - 7, 7, 7, O); c.r(x + 1, b - 6, 5, 5, P[1]); c.r(x + 1, b - 6, 1, 5, P[0]); c.r(x + 7, b - 5, 2, 3, O); c.p(x + 7, b - 4, P[1])
if __name__ == '__main__':
    W, H = 470, 330; tv2.W, tv2.H = W, H; c = C(); c.r(0, 0, W, H, '8A7E92')
    for y in (72, 146, 218, 318): c.r(0, y, W, 2, '6E6478')
    b = 72; toaster(c, 8, b); toaster(c, 32, b, True); cayd(c, 56, b); pot(c, 76, b); jar(c, 100, b, RED); jar(c, 110, b, BLU, 8); stove(c, 122, b); fridge(c, 158, b); fridge(c, 204, b, True); dome(c, 242, b); dome(c, 268, b, True); teaglass(c, 294, b); plate(c, 302, b, 0); plate(c, 320, b, 1); dishrack(c, 338, b); wclock(c, 364, 20); calend(c, 382, 20); track(c, 402, 40)
    b = 146; basin(c, 8, b); cabinet(c, 42, 82); cabinet(c, 74, 82, True); toilet(c, 116, b); paper_(c, 144, 110); tub_(c, 158, b); duck(c, 200, b - 23); curtain_(c, 240, 80, 84, 52); towels(c, 330, 90); hamper(c, 362, b); chessst(c, 390, b); sports(c, 422, b)
    b = 218; wardrobe(c, 6, b); nstand(c, 56, b, 0); nstand(c, 86, b, 1); vanity(c, 116, b); stool_(c, 166, b); photo_(c, 194, 160, 'dmks', gap=2); photo_(c, 232, 160, 'dm'); photo_(c, 256, 160, 'n'); scene_(c, 274, 162); phone(c, 194, b); vase(c, 218, b); shelfclock(c, 236, b); coats(c, 306, 160); shoes_(c, 260, b); mirror_(c, 348, 164); flamp(c, 376, b); [pdoor(c, 400 + i * 0, b, 'r', 0) for i in range(1)]; pdoor(c, 436, b, 'b', .45)
    b = 318; washer(c, 4, b); washer(c, 50, b, 1); [bottle(c, 90 + i * 10, b, P) for i, P in enumerate((BLU, YEL, RED))]; boxd(c, 122, b, GRN); microsc(c, 136, b); specimen(c, 150, b, 0); specimen(c, 164, b, 1); line_(c, 90, 250, 96); ironb(c, 178, b); basket_(c, 234, b); pdoor(c, 274, b, 'g', 1); pdoor(c, 310, b, 'y', 1, 1); pdoor(c, 346, b, 'y', 1, 2); bed2(c, 426, b, 1)
    big([[c.d.get((x, y), (0, 0, 0)) for x in range(W)] for y in range(H)], 'docs/mockups/5d/ev/esyalar.png', 4)
