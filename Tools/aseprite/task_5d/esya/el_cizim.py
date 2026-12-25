# Kaseti yandan tutan çocuk eli ve kapşonlu kolu. Yer (0, 0): kasetin sağ kenarında başparmağın hizası.
# arka(): kasetin arkasında kalanlar, on(): kasetin önündeki başparmak. İkisi de {(x, y): renk} verir.
import math
from menuler import mix
O = '2A141A' # sıcak koyu kontur
S1, S2, S3, S4, SL = 'FFE4C6', 'F6CDA4', 'E8AC86', 'C98566', '8C4E44'   # ten: ışık, orta, gölge, koyu gölge, iç çizgi
K1, K2, K3, K4, KL = 'FFC673', 'F0A040', 'CF7A2E', 'A65A26', '7A3C20'   # kumaş
def egri(ps, kapali=True, n=14): # noktalardan geçen yumuşak hat
    m = len(ps); R = []
    for i in range(m if kapali else m - 1):
        a, b, c, d = (ps[(i + q) % m] if kapali else ps[max(0, min(m - 1, i + q))] for q in (-1, 0, 1, 2))
        for q in range(n):
            t = q / n; R.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return R if kapali else R + [ps[-1]]
def dolu(ps, yumusak=True):
    ps = egri(ps) if yumusak else ps; P = set()
    for y in range(math.floor(min(p[1] for p in ps)), math.ceil(max(p[1] for p in ps)) + 1):
        xs = sorted(a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(ps, ps[1:] + ps[:1]) if (a[1] <= y) != (b[1] <= y))
        for a, b in zip(xs[::2], xs[1::2]): P |= {(x, y) for x in range(math.ceil(a - .5), math.floor(b + .5))}
    return P
class Kat:
    def __init__(s): s.a = {}
    def sekil(s, P, k, kenar=O, nerede=None):
        if kenar:
            for x, y in P:
                for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + i, y + j)
                    if q not in P and (nerede is None or nerede(*q)): s.a[q] = kenar
        for q in P: s.a[q] = k
    def boya(s, P, k, icinde): [s.a.__setitem__(q, k) for q in P & icinde]
    def cizgi(s, ps, k, icinde, kalin=(1, 1)): # ucu incelen çizgi
        R = egri(ps, False, 24)
        for i, (x, y) in enumerate(R):
            r = kalin[0] + (kalin[1] - kalin[0]) * i / len(R)
            for u in range(math.floor(x - r), math.ceil(x + r) + 1):
                for v in range(math.floor(y - r), math.ceil(y + r) + 1):
                    if math.hypot(u - x, v - y) <= r * .5 + .25 and (u, v) in icinde: s.a[u, v] = k
KOL = [(18, 30), (13, 38), (15, 45), (21, 49), (17, 56), (20, 65), (27, 72), (30, 90), (35, 112), (46, 150), (56, 200), (118, 200), (108, 160), (97, 126), (88, 100), (82, 80), (76, 66), (68, 57), (68, 48), (60, 38), (54, 33), (53, 23), (46, 14), (40, 9)]
AVUC = [(-6, -24), (1, -27), (9, -26), (17, -21), (25, -12), (32, 0), (35, 10), (28, 22), (19, 27), (10, 20), (3, 12), (-6, 4)]
MANSET = [(9, 28), (15, 24), (24, 16), (30, 7), (33, -1), (39, -3), (46, 2), (46, 12), (39, 23), (30, 32), (21, 38), (12, 36)]
BAS = [(-19, -3), (-18, -8), (-13, -10), (-6, -9), (1, -8), (8, -8), (14, -5), (18, 1), (18, 9), (14, 14), (8, 13), (2, 8), (-5, 4), (-13, 2), (-18, 0)]
BAS_ACIK = [(-15, 14), (-17, 9), (-13, 5), (-7, 4), (-1, 1), (5, -4), (12, -5), (18, 0), (19, 9), (15, 16), (8, 17), (0, 15), (-6, 16), (-11, 18)]
PARMAK = ([(-16, 0), (-14, -5), (-6, -7), (8, -10), (14, 0), (2, 4), (-10, 5)], [(-25, -9), (-23, -14), (-14, -16), (0, -18), (12, -14), (8, -4), (-6, -5), (-19, -5)], [(-22, -23), (-19, -28), (-10, -29), (0, -28), (10, -26), (12, -14), (0, -16), (-10, -18), (-18, -19)]) # yüzük, orta, işaret
def kol(c):
    K = dolu(KOL); c.sekil(K, K2)
    c.boya(dolu([(42, 9), (48, 18), (50, 30), (59, 40), (58, 50), (66, 58), (74, 68), (80, 82), (87, 102), (96, 127), (108, 162), (119, 202), (90, 202), (82, 164), (74, 130), (67, 104), (60, 84), (50, 70), (52, 58), (45, 48), (46, 36), (36, 26), (34, 16)]), K3, K)
    c.boya(dolu([(61, 40), (69, 48), (69, 57), (77, 66), (83, 80), (89, 100), (98, 126), (109, 160), (119, 202), (106, 202), (97, 162), (88, 130), (80, 104), (73, 84), (65, 68), (63, 54)]), K4, K)
    c.boya(dolu([(14, 38), (19, 36), (24, 43), (29, 50), (24, 58), (27, 65), (34, 73), (36, 90), (41, 112), (52, 150), (62, 202), (54, 202), (44, 150), (33, 112), (28, 90), (25, 73), (18, 65), (15, 56), (19, 49), (13, 44)]), K1, K)
    for ust, kal in (([(14, 43), (24, 48), (36, 46), (46, 40)], (3.2, .8)), ([(68, 53), (56, 60), (43, 62), (34, 60)], (3.2, .8)), ([(18, 63), (27, 69), (38, 70)], (2.6, .7)), ([(94, 116), (80, 126), (64, 129)], (2.8, .7)), ([(74, 76), (66, 82), (58, 83)], (1.8, .6))): # bilekte yığılan, dirsekte kırılan kumaş
        c.cizgi([(x, y + 4) for x, y in ust], K3, K, tuple(q + 2.4 for q in kal)); c.cizgi([(x, y + 2) for x, y in ust], K4, K, tuple(q + .8 for q in kal)); c.cizgi(ust, KL, K, kal); c.cizgi([(x, y - 4) for x, y in ust[:-1]], K1, K, (1.2, 2.4))
    M = dolu(MANSET); c.boya({(x + 1, y + 4) for x, y in M} | {(x, y + 2) for x, y in M}, K4, K); c.sekil(M, K2)
    c.boya(dolu([(46, 4), (47, 13), (39, 25), (30, 34), (21, 39), (12, 37), (22, 32), (32, 24), (39, 13), (42, 0)]), K3, M)
    for q in range(9): # lastik: her yivin bir ışıklı bir gölgeli yanı var
        t = (q + .5) / 9; ic = egri([(11, 29), (21, 20), (29, 10), (35, 0)], False, 30); dis = egri([(16, 37), (29, 32), (39, 22), (46, 8)], False, 30); a, b = ic[int(t * (len(ic) - 1))], dis[int(t * (len(dis) - 1))]
        c.cizgi([a, b], K4, M, (.9, .9)); u = min(1, t + .045); a2, b2 = ic[int(u * (len(ic) - 1))], dis[int(u * (len(dis) - 1))]; c.cizgi([a2, ((a2[0] * 1.2 + b2[0]) / 2.2, (a2[1] * 1.2 + b2[1]) / 2.2)], 'FFD896', M, (.7, .7))
def arka(acik=0):
    c = Kat()
    if acik: # kaseti tutmadan önce ve bıraktıktan sonra: parmaklar açık
        for n, f in enumerate(PARMAK):
            P = dolu(f); c.sekil(P, S2); x0 = min(x for x, _ in P)
            c.boya({q for q in P if (q[0], q[1] + 2) not in P or (q[0] - 1, q[1] + 3) not in P}, S3, P); c.boya({q for q in P if (q[0], q[1] - 2) not in P}, S1, P)
            c.cizgi([(x0 + 11, min(y for x, y in P if x == x0 + 11) + 2), (x0 + 12, min(y for x, y in P if x == x0 + 11) + 6)], S3, P, (.8, .6))
    A = dolu(AVUC); K = {q for q in A if q[0] >= 6} if acik else A
    if acik:
        for q in K: c.a[q] = S2
        for x, y in A:
            if x >= 6:
                for i, j in ((1, 0), (0, 1), (0, -1)):
                    if (x + i, y + j) not in A: c.a[x + i, y + j] = O
    else: c.sekil(A, S2)
    A = K
    c.boya(dolu([(-6, -23), (1, -26), (9, -25), (17, -20), (24, -12), (30, -2), (26, -3), (20, -12), (12, -19), (3, -21), (-6, -19)]), S1, A)
    c.boya(dolu([(35, 4), (36, 12), (28, 24), (19, 28), (9, 20), (16, 19), (25, 14), (31, 4)]), S3, A)
    if acik: c.boya(dolu([(4, -6), (12, -9), (20, -2), (22, 8), (18, 18), (12, 20), (14, 6), (6, -2)]), S3, A)
    else:
        c.boya(dolu([(-7, -13), (3, -12), (12, -9), (19, -2), (17, 6), (8, -4), (-7, -7)]), S3, A)
        c.cizgi([(-6, -19), (1, -20), (8, -18), (12, -14)], S4, A, (.7, .7)); c.cizgi([(-6, -18), (1, -19), (7, -17)], S3, A, (.8, .6))
    c.boya({(x - 1, y - 2) for x, y in dolu(MANSET)} | {(x - 2, y - 1) for x, y in dolu(MANSET)}, S4, A); kol(c); return c.a # lastiğin ele düşen gölgesi
def on(acik=0):
    c = Kat(); B = dolu(BAS_ACIK if acik else BAS)
    if acik:
        c.sekil(B, S2, O, lambda x, y: x < 7); up = [q for q in B if (q[0], q[1] - 2) not in B and q[0] < 12]; dn = [q for q in B if (q[0], q[1] + 3) not in B or (q[0] + 1, q[1] + 2) not in B and q[0] > 10]
        c.boya(set(dn), S3, B); c.boya(set(up), S1, B); T = dolu([(-15, 12), (-15, 8), (-11, 7), (-8, 10), (-10, 13), (-13, 15)])
    else:
        c.sekil(B, S2, O, lambda x, y: x < 4 or y < -6 and x < 9)
        c.boya(dolu([(-18, -7), (-13, -10), (-6, -9), (1, -8), (8, -8), (14, -5), (9, -5), (1, -5), (-8, -6), (-15, -6)]), S1, B)
        c.boya(dolu([(-19, -1), (-13, 0), (-5, 1), (3, 4), (9, 9), (15, 10), (18, 6), (17, 12), (13, 15), (7, 14), (1, 9), (-6, 5), (-14, 3)]), S3, B)
        c.cizgi([(10, -8), (15, -5), (18, 0)], SL, B, (1, .6)); c.cizgi([(1, -5), (3, -3), (2, 0)], S3, B, (.8, .6)); c.cizgi([(4, -5), (5, -3)], S3, B, (.6, .6)); T = dolu([(-18, -5), (-16, -8), (-11, -8), (-9, -5), (-11, -2), (-16, -2)])
    ty = min(y for _, y in T); c.boya(T, 'FFD9CC', B); c.boya({q for q in T if q[1] < ty + 3}, 'FFF6EC', B); c.boya({(x + 1, y) for x, y in T if (x + 1, y) not in T}, S4, B)
    return c.a
def salla(a, s): return {(x + round(s * max(0, y - 34) / 100), y): k for (x, y), k in a.items()} # kol omuzdan gelir: el gidince dirsek geride kalır
def dok(png, X): # Assets/Resources/MenuHand.png: 4 hücre 150x235 (kapalı arka, kapalı başparmak, açık arka, açık başparmak), yer (27, 31)
    a = {}
    for n, f in enumerate((arka(0), on(0), arka(1), on(1))):
        for (x, y), k in f.items():
            if 0 <= x + 27 < 150 and 0 <= y + 31 < 235: a[n * 150 + x + 27, y + 31] = (*X(k), 255)
    png('Assets/Resources/MenuHand.png', 600, 235, a)
if __name__ == '__main__': # oyuna dök: el_cizim.py <geçici> <oda> oyun; deneme: el_cizim.py <geçici> <oda> <çıktı.png> <0 kapalı, 1 açık>
    import sys; from menu_taslak import Ekran, KS, X, png, masa
    if sys.argv[3] == 'oyun': dok(png, X); sys.exit()
    s = Ekran({(x, y): (150, 98, 64, 255) for x in range(480) for y in range(270)}); a = int(sys.argv[4]); s.koy({q: (*X(k), 255) for q, k in arka(a).items()}, 140, 60); s.tek(0, 40 - 40 * a, 6); s.koy({q: (*X(k), 255) for q, k in on(a).items()}, 140, 60)
    Z = 5; png(sys.argv[3], 170 * Z, 170 * Z, {((x - 80) * Z + i, y * Z + j): v for (x, y), v in s.a.items() if 80 <= x < 250 and y < 170 for i in range(Z) for j in range(Z)})
