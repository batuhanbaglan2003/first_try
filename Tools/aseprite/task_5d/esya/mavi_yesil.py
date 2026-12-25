# Son boss'un mavi ve yeşil aşamalarına yeni hareket taslakları → docs/mockups/5d/cekirdek/4_mavi_yeni.png, 5_yesil_yeni.png
# python -B Tools/aseprite/task_5d/esya/mavi_yesil.py <geçici klasör> <oda png klasörü>
import math, random, struct, sys, zlib
sys.path[:0] = ['Tools/aseprite', 'Tools/aseprite/task_5d']
from sahne_ortak import sheet
from menuler import C, X, mix, HUE
from donus import load
from maskot import save
from cekirdek_yuz import govde, S as Y, ramp, AC, O
from boss_bar import yazi
R = sys.argv[2]; W, H, G = 368, 240, 8
def rgba(path): # saydamlı PNG → {(x, y): renk}
    b = open(path, 'rb').read(); w, h = struct.unpack('>II', b[16:24]); i, z = 8, b''
    while i < len(b):
        L = struct.unpack('>I', b[i:i + 4])[0]
        if b[i + 4:i + 8] == b'IDAT': z += b[i + 8:i + 8 + L]
        i += 12 + L
    z = zlib.decompress(z); st = w * 4; prev = bytearray(st); d = {}
    for y in range(h):
        f = z[y * (st + 1)]; r = bytearray(z[y * (st + 1) + 1:(y + 1) * (st + 1)])
        for q in range(st):
            a = r[q - 4] if q >= 4 else 0; u = prev[q]; e = prev[q - 4] if q >= 4 else 0; p = a + u - e
            k = min((abs(p - a), 0, a), (abs(p - u), 1, u), (abs(p - e), 2, e))[2]
            r[q] = (r[q] + (0, a, u, (a + u) // 2, k)[f]) & 255
        prev = r
        for x in range(w):
            if r[x * 4 + 3] > 127: d[x, y] = tuple(r[x * 4:x * 4 + 3])
    return d
P = sheet('Player', 16)[0]; TAS = rgba('Assets/Resources/CoreChess.png'); ADA = rgba('Assets/Resources/BossIsland.png'); MAN = rgba('Assets/Resources/BossShroomParts.png')
kale = {(x, y): v for (x, y), v in TAS.items() if x < 48}; at_ = {(x - 48, y): v for (x, y), v in TAS.items() if x >= 48}
def piyon(k='b'):
    s = Y(); A = ramp(AC[k]); s.kutu(lambda y: (8, 23), 30, 35, A); s.kutu(lambda y: (11 - (y > 27), 20 + (y > 27)), 17, 31, A); s.kap([(15.5, 11, 6.5)], A); s.kutu(lambda y: (9, 22), 17, 20, A); return s.bitir()
def sah():
    s = Y(); A = ramp('E8D9A8'); s.kutu(lambda y: (8, 31), 46, 52, A); s.kutu(lambda y: (11, 28), 41, 46, A); s.kutu(lambda y: (14 - (y > 34), 25 + (y > 34)), 22, 41, A); s.kutu(lambda y: (10 + max(0, y - 16) // 2, 29 - max(0, y - 16) // 2), 14, 23, A)
    s.kutu(lambda y: (18, 21), 1, 14, A); s.kutu(lambda y: (14, 25), 4, 8, A); return s.bitir()
def golge(c, x, y, a, b, t=.45): [c.p(x + i, y + j, mix(c.a[int(y + j)][int(x + i)], '000000', t)) for i in range(-a, a + 1) for j in range(-b, b + 1) if (i / a) ** 2 + (j / b) ** 2 <= 1 and 0 <= x + i < c.w and 0 <= y + j < c.h]
def dol(c, x, y, w, h, k, t): [c.p(i, j, mix(c.a[j][i], k, t)) for j in range(max(0, y), min(c.h, y + h)) for i in range(max(0, x), min(c.w, x + w))]
def halka(c, x, y, r, k, kal=2): [c.p(x + i, y + j, k) for i in range(-r, r + 1) for j in range(-r, r + 1) if r - kal <= math.hypot(i, j) <= r]
def mermi(c, x, y, k): [c.p(x + i, y + j, 'FFFFFF' if math.hypot(i, j) < 2 else HUE[k]) for i in range(-4, 5) for j in range(-4, 5) if math.hypot(i, j) <= 4]
def ok(c, x0, y0, x1, y1, k): # kesikli yol ve ucu
    n = int(math.hypot(x1 - x0, y1 - y0)); an = math.atan2(y1 - y0, x1 - x0)
    [c.r(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n, 2, 2, k) for t in range(n) if t % 9 < 5]
    for q in range(8): [c.r(x1 + math.cos(an + s) * q, y1 + math.sin(an + s) * q, 2, 2, k) for s in (2.5, -2.5)]
def cocuk(c, x, y): golge(c, x, y, 7, 3); c.d(P, x - 8, y - 23)
def dik(c, d, x, y, ayak, gen): golge(c, x + gen // 2, y + ayak - 2, gen // 2, 5); c.d(d, x, y)
# ---- mavi: kareler 32 px; panelin sol üstü bir kare köşesi
def tahta():
    px = load(f'{R}/on_Vezir.png', 1); c = C(W, H, O)
    for y in range(H):
        for x in range(W): c.p(x, y, tuple(min(255, int(v * 1.75 + 8)) for v in px[48 + y][112 + x]))
    return c
kare = lambda i, j: (i * 32, j * 32)
def govdem(c, k, ad, n, x, y): golge(c, x + 52, y + 116, 32, 6); c.d(govde(ad, k, n), x, y)
def mavi1(): # tahta eksilir
    c = tahta(); yok = {(0, 3), (0, 4), (1, 4), (0, 5), (1, 6), (2, 6), (0, 6), (4, 5), (4, 6), (8, 4), (9, 4), (10, 3), (10, 4), (10, 5), (9, 6), (10, 6), (6, 6), (0, 0), (0, 1), (10, 0)}
    for i, j in yok:
        x, y = kare(i, j); c.r(x, y, 32, 32, '080A14')
        if (i, j - 1) not in yok: c.r(x, y, 32, 9, '1C2748'); c.r(x, y, 32, 1, '6C8CD8'); [c.r(x + q, y + 9, 3, 2 + (q * 7) % 5, '141C36') for q in range(1, 30, 6)]
        if (i - 1, j) not in yok: c.r(x, y, 1, 32, '3C54A0')
        if (i + 1, j) not in yok: c.r(x + 31, y, 1, 32, '3C54A0')
        if (i, j + 1) not in yok: c.r(x, y + 31, 32, 1, '3C54A0')
    for i, j in ((3, 4), (3, 5), (5, 6), (7, 6), (8, 5)): # sıradaki: çatlar ve yanar
        x, y = kare(i, j); dol(c, x + 1, y + 1, 30, 30, HUE['b'], .5); rnd = random.Random(i * 9 + j)
        for a in range(4):
            px, py = x + 16, y + 16; an = a * 1.6 + rnd.random()
            for t in range(14): c.p(px, py, 'DCE8FF'); px += math.cos(an); py += math.sin(an); an += rnd.uniform(-.5, .5)
    govdem(c, 'b', 'kibar', 1, 124, 4); dik(c, kale, 88, 105, 45, 48); cocuk(c, 210, 184); return c
def mavi2(): # piyonlar yürür
    c = tahta()
    for i, j in ((1, 4), (3, 3), (7, 4), (9, 3)):
        x, y = kare(i, j); dol(c, x + 1, y + 33, 30, 30, HUE['b'], .42); dik(c, piyon(), x, y - 4, 35, 32)
    x, y = kare(5, 4); dik(c, piyon(), x, y - 4, 35, 32); dol(c, x + 1, y + 33, 30, 30, HUE['b'], .42)
    for q in range(8): a = q * .785; [c.p(x + 16 + math.cos(a) * r, y + 14 + math.sin(a) * r, 'FFF4C8') for r in range(12, 19)]
    dol(c, 0, 208, W, 32, 'F0BC38', .2); [c.r(q, 208, 8, 2, 'F0BC38') for q in range(0, W, 14)]
    [c.r(178 + q % 2, 170 - q * 11, 3, 6, 'FFF6D8') for q in range(0, 1)]
    govdem(c, 'b', 'kibar', 1, 124, 1); cocuk(c, 178, 198); [c.r(177, q, 3, 5, 'FFF0A8') for q in (160, 170)]; return c
def mavi3(): # şahı kovala
    c = tahta(); i, j = 8, 4
    for a in range(-1, 2):
        for b in range(-1, 2):
            if a or b: x, y = kare(i + a, j + b); dol(c, x + 1, y + 1, 30, 30, 'F0BC38', .26)
    for a in range(11): x, y = kare(a, 6); dol(c, x + 1, y + 1, 30, 30, HUE['b'], .45)
    x, y = kare(i, j); dik(c, sah(), x - 4, y - 24, 52, 40); ok(c, x + 14, y + 38, x - 14, y + 46, 'FFE9A8')
    dik(c, at_, 40, 74, 45, 48); govdem(c, 'b', 'kibar', 1, 124, 4); cocuk(c, 176, 176); ok(c, 190, 164, 240, 150, 'FFFFFF'); return c
# ---- yeşil
def asit(seed):
    c = C(W, H, '0F4A26'); rnd = random.Random(seed)
    for y in range(H):
        for x in range(W):
            v = math.sin(x * .05 + math.sin(y * .06) * 1.6) + math.sin(y * .085 + x * .02)
            if v > .9: c.p(x, y, '15602F')
            elif v < -1.1: c.p(x, y, '0C3E20')
    for _ in range(46): x, y = rnd.randrange(W), rnd.randrange(H); halka(c, x, y, rnd.choice((1, 2, 3)), '2F9A4C', 1)
    return c
def ada(c, x, y, z=1, k=None, a=0): # x, y: orta
    [c.p(x - 48 + i, y - 43 + j, '072A14') for (i, j) in ADA]; [c.p(x - 48 + i, y - 48 + j, mix(v, k, a) if k else v) for (i, j), v in ADA.items()]
def mantar(c, x, y, r, k='g', parla=0):
    A = ramp('8C5AA8' if k == 'm' else '4FAE62'); s = Y(); s.kap([(x, y - r * .2, r * .38), (x, y - 2, r * .45)], ramp('CFC6A0')); s.kap([(x - r * .45, y - r, r * .62), (x + r * .45, y - r, r * .62)], A); golge(c, x, y, r, 3); d = s.bitir(); c.d(d, 0, 0)
    for a, b in ((-.5, -1.2), (.2, -1.4), (.6, -.9)): c.r(x + a * r, y + b * r, max(2, r // 5), max(2, r // 5), 'F0FFD8')
    if parla: halka(c, x, y - r * 2 // 3, r * 2 + 6, 'C8FF7C', 1)
def yesil1(): # adalar akıntıda
    c = asit(1)
    for x, y in ((62, 70), (300, 64), (186, 176), (62, 212), (330, 196)): 
        for q in range(3): [c.p(x + 54 + q * 7, y + b, '5CC878') for b in range(-14 + q * 4, 15 - q * 4)]
        ada(c, x, y)
    for y in (118, 126, 134): ok(c, 20 + y % 7 * 9, y, 116 + y % 7 * 9, y, '7CE89A') if y == 126 else None
    govdem(c, 'g', 'zorlama', 3, 144, 2); cocuk(c, 196, 186); return c
def yesil2(): # ada üstünde şişen mantar
    c = asit(2)
    for x, y in ((66, 182), (186, 190), (306, 168), (330, 40), (44, 44)): ada(c, x, y)
    mantar(c, 300, 178, 11); mantar(c, 168, 196, 17, parla=1); mantar(c, 60, 190, 7)
    for q in range(8): a = q * .785 + .2; mermi(c, int(44 + math.cos(a) * 40), int(44 + math.sin(a) * 34), 'g')
    govdem(c, 'g', 'zorlama', 3, 132, 0); cocuk(c, 212, 206); return c
def yesil3(): # çatlak adaya çek
    c = asit(3)
    for x, y in ((56, 60), (60, 196), (316, 50)): ada(c, x, y)
    ada(c, 260, 168, 1, '3A2A20', .35); rnd = random.Random(4)
    for a in range(6):
        px, py = 260, 165; an = a * 1.05
        for t in range(40):
            if (int(px - 212), int(py - 120)) in ADA: c.r(px, py, 2, 2, 'FFD060' if t < 24 else 'E08A38')
            px += math.cos(an); py += math.sin(an); an += rnd.uniform(-.22, .22)
    halka(c, 260, 165, 44, 'B8FF8C', 2); golge(c, 260, 176, 34, 9, .5); c.d(govde('zorlama', 'g', 3), 208, -2)
    for x in (214, 306): [c.r(x, q, 2, 8, '9CF0B0') for q in range(112, 142, 13)]
    ok(c, 226, 186, 128, 194, 'FFFFFF'); cocuk(c, 92, 206); return c
def yan(L, ad): # üç panel yan yana
    px = [sum(([(20, 20, 30)] * G + r for r in rs), []) + [(20, 20, 30)] * G for rs in zip(*(c.a for c in L))]; bos = [[(20, 20, 30)] * len(px[0])] * G
    save([[tuple(map(int, p)) for p in r] for r in bos + px + bos], 'docs/mockups/5d/cekirdek/' + ad, 2)
for L, ad in (((mavi1, mavi2, mavi3), '4_mavi_yeni.png'), ((yesil1, yesil2, yesil3), '5_yesil_yeni.png')):
    K = [f() for f in L]
    for n, c in enumerate(K): c.r(5, 5, 16, 16, '10121E'); c.r(6, 6, 14, 14, 'F0EBDC'); yazi(c, str(n + 1), 13, 5, '10121E', 1, None)
    yan(K, ad)
