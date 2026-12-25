# Çekirdek'in oyundaki çizimleri (cekirdek_yuz.py'deki gövde, yüz ve ellerden) -> Assets/Resources
#  CoreBody.png:   7 kare 120x120: kırmızı, mavi, sarı, yeşil, yeşil (gülüşü düşmüş), kendi yüzü, kırmızı (şaşkın: eli takıldı)
#  CoreHands.png:  6 kare 88x88: aşağı vuran yumruk, sol açık el, sağ açık el; sonra aynıları renksiz (son aşama)
#  CoreChess.png:  5 kare 48x48: kale, at, piyon, vezir, şah
#  CoreTile.png:   18 kare 32x32: iki çatlak, sonra 16 çukur (kare no - 2 = sağlam komşular: 1 üst, 2 sağ, 4 alt, 8 sol)
#  CoreCrack.png:  1 kare 96x96: çatlak adanın kızgın çizgileri      CoreMushroom.png: 3 kare 48x48: adada şişen mantar
#                    CoreLink.png: 1 kare 8x8: el kablosunun halkası
#  CorePieces.png: 4 kare 32x32: dış kapının parçaları
#  CoreCars.png:   2 kare 72x72: aşağı giden iki araba      CoreRoad.png: 18 kare 72x72: aşağı akan yol (döşenir, kare başına 4 piksel)
# Kullanım: python cekirdek_oyun.py [önizleme.png]
import math, os, random, struct, sys, zlib
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from cekirdek_yuz import AC, KOYU, METAL, O, S, X, YUZ, el, govde, ramp
def png(path, w, h, px):
    raw = b''.join(b'\0' + b''.join(bytes(px.get((x, y), (0, 0, 0, 0))) for x in range(w)) for y in range(h))
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b''))
def serit(ad, n, kareler, dx, dy):
    px = {}
    for i, k in enumerate(kareler):
        for (x, y), v in k.items():
            x, y = x + dx, y + dy
            assert 0 <= x < n and 0 <= y < n, (ad, i, x, y)
            px[i * n + x, y] = (*X(v), 255)
    png(f'Assets/Resources/{ad}.png', n * len(kareler), n, px); return px, n * len(kareler), n
def kaide(s, A): # taşların ortak ayağı
    s.kutu(lambda y: (9, 38), 38, 45, A); s.kutu(lambda y: (12, 35), 33, 38, A)
def kale():
    s = S(); A = ramp(AC['b']); kaide(s, A)
    s.kutu(lambda y: (16 - (y > 29), 31 + (y > 29)), 15, 33, A); s.kutu(lambda y: (12, 35), 9, 15, A)
    for x in (12, 21, 30): s.kutu(lambda y: (x, x + 5), 3, 9, A)
    return s.bitir()
def at():
    s = S(); A = ramp(AC['b']); kaide(s, A)
    s.kap([(25, 32, 9), (28, 22, 8.5), (25, 13, 7)], A) # boyun
    s.kap([(24, 12, 7), (16, 17, 5.8), (12, 20, 5.4)], A)  # baş ve burun
    s.kap([(28, 7, 2.6), (30, 3, 1.3)], A)               # kulak
    r = s.bitir()
    for x, y in ((21, 12), (22, 12), (21, 13), (22, 13), (9, 20), (9, 24), (10, 24), (11, 24)): r[x, y] = O
    r[21, 12] = X('E8F0FF')
    for i in range(6): r[34 - (i == 5), 13 + i * 3] = A[0]; r[33, 14 + i * 3] = A[0] # yele
    return r
def piyon():
    s = S(); A = ramp(AC['b']); s.kutu(lambda y: (13, 34), 39, 45, A); s.kutu(lambda y: (17 - (y > 35), 30 + (y > 35)), 26, 40, A); s.kap([(23.5, 19, 7.5)], A); s.kutu(lambda y: (15, 32), 26, 29, A); return s.bitir()
def vezir():
    s = S(); A = ramp(AC['b']); kaide(s, A); s.kutu(lambda y: (17 - (y > 28), 30 + (y > 28)), 18, 33, A)
    for x in (12, 18, 24, 30, 35): s.kap([(x, 6 + abs(x - 24) * .18, 2), (24 + (x - 24) * .7, 15, 2.6)], A)
    s.kutu(lambda y: (13 + (y - 12) // 2, 34 - (y - 12) // 2), 12, 19, A); s.kap([(24, 3, 2.6)], ramp('F0D070')); return s.bitir()
def sah():
    s = S(); A = ramp('D8B45C'); kaide(s, A); s.kutu(lambda y: (17 - (y > 28), 30 + (y > 28)), 18, 33, A)
    s.kutu(lambda y: (11 + max(0, y - 13) // 2, 36 - max(0, y - 13) // 2), 10, 20, A); s.kutu(lambda y: (22, 25), 0, 10, A); s.kutu(lambda y: (18, 29), 3, 6, A); return s.bitir()
def catlak(seed, kol=5, n=17, R=16, renk=('DCE8FF', '8FB4F0'), kal=1): # ortadan dallanan çizgiler
    rnd = random.Random(seed); r = {}
    def dal(x, y, a, n, alt=1):
        for t in range(n):
            for i in range(kal + (t < n // 2 and kal > 1)): r[int(x) + i, int(y)] = renk[0] if t < n * .55 else renk[1]
            x += math.cos(a); y += math.sin(a); a += rnd.uniform(-.2, .2)
            if alt and t == n // 2: dal(x, y, a + rnd.choice((-.9, .9)), n // 2, 0)
    for k in range(kol): dal(R, R, k * 2 * math.pi / kol + rnd.uniform(-.3, .3), n)
    return {q: v for q, v in r.items() if 0 <= q[0] < 2 * R and 0 <= q[1] < 2 * R}
def cukur(m): # m: sağlam komşular; üst kenarda tahtanın kalınlığı görünür
    r = {(x, y): '070913' if (x // 2 + y // 2) % 2 or y < 14 else '090C18' for x in range(32) for y in range(32)}; rnd = random.Random(m)
    if m & 1:
        for x in range(32):
            for y in range(9 + (x * 7 + m) % 4): r[x, y] = '5C7CC8' if y == 0 else '2A3868' if y < 3 else '1C2748' if y < 7 else '121A34'
            if x % 9 == 4: r[x, 3] = r[x, 4] = '121A34'
    for b, f in ((2, lambda i: (31, i)), (4, lambda i: (i, 31)), (8, lambda i: (0, i))):
        if m & b:
            for i in range(32): r[f(i)] = '3C54A0'
    return r
def mantar(boy): # adada şişer; büyükken benekleri parlar
    s = S(); q = boy; s.kap([(24, 42 - 3 * q, 3 + q), (24, 39, 4 + q)], ramp('C9C1A0')); y = 37 - 5 * q; w = 6 + 4 * q
    h = lambda t: w * 1.1 * max(0, 1 - ((y + 5 - t) / (w * .75 + 5)) ** 2) ** .5; s.kutu(lambda t: (int(24 - h(t)), int(24 + h(t))), int(y - w * .7), int(y + 5), ramp('4FAE62')); r = s.bitir()
    for a, b, n in ((-.6, 0, 2), (.05, -.4, 3), (.55, .05, 2)):
        for i in range(n + q - 1):
            for j in range(n + q - 1):
                k = int(24 + a * w + i), int(y + b * w + j)
                if k in r: r[k] = 'F4FFDC' if q == 3 else 'CFE8B0'
    return r
def araba(k): # üstten, burnu aşağıda
    s = S(); A = ramp(AC[k]); cx = 36
    for x in (18, 54):
        for y in (20, 50): s.kutu(lambda _: (x - 4, x + 3), y - 6, y + 6, KOYU)
    s.kutu(lambda y: (cx - 15 + max(0, 9 - y) // 2 + max(0, y - 58), cx + 15 - max(0, 9 - y) // 2 - max(0, y - 58)), 5, 66, A)
    s.kutu(lambda y: (cx - 17, cx + 17), 3, 8, KOYU) # arka kanat
    s.kutu(lambda y: (cx - 11, cx + 11), 18, 44, A)
    r = s.bitir()
    for y in range(37, 45): # ön cam
        for x in range(cx - 10 - (y - 37) // 4, cx + 11 + (y - 37) // 4): r[x, y] = X('8FB4D8') if x + y < 72 else X('3A4C70') if y < 43 else O
    for y in range(18, 22):
        for x in range(cx - 9, cx + 10): r[x, y] = X('3A4C70')
    for t in (-1, 1): # farlar ve ortadaki şeritler
        for x in range(3):
            for y in range(3): r[cx + t * 10 - 1 + x, 60 + y] = X('FFF6D8')
        for y in list(range(10, 17)) + list(range(46, 58)) + list(range(23, 36)): r[cx + t * 3, y] = A[4]; r[cx + t * 3 + t, y] = A[4]
    return r
def yol():
    rnd = random.Random(5); T = {}
    for y in range(72):
        for x in range(72): T[x, y] = X('1D202C')
    for _ in range(150): T[rnd.randrange(72), rnd.randrange(72)] = X(rnd.choice(('232736', '191C27')))
    for y in range(72):
        for x in (20, 21, 49, 50):
            if rnd.random() < .5: T[x, y] = X('191B25') # teker izi
    for y in range(40):
        for x in (0, 1, 70, 71): T[x, y] = X('6E7186' if y % 40 > 1 else '4A4D60')
    return [{(x, (y + i * 4) % 72): v for (x, y), v in T.items()} for i in range(18)]
def parca(k): # dış kapının dört parçası (donus.py'deki çizim), geri sarmayı bunlar durdurur
    from donus import C, loose, tv2
    tv2.W, tv2.H = 32, 32; c = C(); c.d = {}; loose(c, 16, 16, k); return {q: v if isinstance(v, str) else '%02X%02X%02X' % tuple(int(z) for z in v[:3]) for q, v in c.d.items()}
halka = S(); halka.kap([(3.5, 3.5, 2.6)], KOYU)
P = [serit('CoreBody', 120, [govde(a, k, n) for a, k, n in YUZ] + [govde('telasli', 'r', 0)], 8, 2),
     serit('CoreHands', 88, [el('yumruk', 'r', ters=1), el('acik', 'r'), el('acik', 'r', sag=1), el('yumruk', 'w', ters=1), el('acik', 'w'), el('acik', 'w', sag=1)], 12, 12),
     serit('CoreChess', 48, [kale(), at(), piyon(), vezir(), sah()], 0, 1), serit('CoreLink', 8, [halka.bitir()], 0, 0),
     serit('CoreCars', 72, [araba('y'), araba('w')], 0, 0), serit('CoreRoad', 72, yol(), 0, 0), serit('CorePieces', 32, [parca(k) for k in 'rbyg'], 0, 0),
     serit('CoreTile', 32, [catlak(3), catlak(8)] + [cukur(m) for m in range(16)], 0, 0),
     serit('CoreCrack', 96, [catlak(5, 7, 38, 48, ('FFD060', 'E08A38'), 2)], 0, 0), serit('CoreMushroom', 48, [mantar(q) for q in (1, 2, 3)], 0, 0)]
if len(sys.argv) > 1:
    W = 1680; q = {}; y0 = 0
    for px, w, h in P:
        for y in range(h * 2):
            for x in range(W): q[x, y0 + y] = px.get((x // 2, y // 2), (38, 42, 58, 255))
        y0 += h * 2
    png(sys.argv[1], W, y0, q)
