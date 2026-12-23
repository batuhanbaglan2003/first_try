# Oyuncak sandığı: kapalı, açık (oyuncaklar), gece (oyunun gerçek silahları). Proje klasöründen: python Tools/aseprite/task_5d/esya/sandik.py
import struct, tempfile, zlib
from masa import *
CW = 54 # genişlik
PT = dict(hi='8EA6BC', a='64809C', b='4A6480', c='384E68', d='28394E') # solmuş mavi boya
IR = dict(hi='C9A25E', a='98743C', b='6E5228', d='3E2C18') # pirinç kuşak
def rgba(path): # 8 bit RGBA PNG okur
    d = open(path, 'rb').read(); i, z = 8, b''
    while i < len(d):
        L, t = struct.unpack('>I4s', d[i:i + 8]); q = d[i + 8:i + 8 + L]; i += 12 + L
        if t == b'IHDR': w, h, bd, ct = struct.unpack('>IIBB', q[:10]); assert (bd, ct) == (8, 6), (bd, ct)
        if t == b'IDAT': z += q
    z = zlib.decompress(z); o, pr, s = [], bytes(w * 4), w * 4
    for y in range(h):
        f, r = z[y * (s + 1)], bytearray(z[y * (s + 1) + 1:(y + 1) * (s + 1)])
        for k in range(s):
            a, b, c = r[k - 4] if k > 3 else 0, pr[k], pr[k - 4] if k > 3 else 0; p = a + b - c
            r[k] = (r[k] + (0, a, b, (a + b) // 2, min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2])[f]) & 255
        o.append([tuple(r[k:k + 4]) for k in range(0, s, 4)]); pr = r
    return o
def weapons():
    f = os.path.join(tempfile.mkdtemp(), 'w.png'); subprocess.run([ASE, '-b', 'Assets/Art/Aseprite/Weapons.aseprite', '--sheet', f, '--sheet-type', 'horizontal'], capture_output=True)
    im = rgba(f); return {n: [r[i * 16:i * 16 + 16] for r in im] for i, n in enumerate('single triple sniper auto bomb shotgun ice lightning mines flame laser boomerang rocket'.split())}
def weapon(c, im, x, y, up=False): # up: namlu yukarı
    if up: im = [[im[j][15 - i] for j in range(8)] for i in range(16)]
    H_, W_ = len(im), len(im[0])
    for j in range(H_):
        for i in range(W_):
            if im[j][i][3] > 128:
                for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    if not (0 <= j + b < H_ and 0 <= i + a < W_ and im[j + b][i + a][3] > 128): c.p(x + i + a, y + j + b, O)
    for j in range(H_):
        for i in range(W_):
            if im[j][i][3] > 128: c.p(x + i, y + j, im[j][i][:3])
def paint(c, x, y, w, h, seed): # boyalı tahta: ek yerleri, solma, köşelerde dökülmüş boya
    rnd = random.Random(seed); c.r(x, y, w, h, PT['b'])
    for j in range(h):
        i = rnd.randrange(12)
        while i < w - 4: L = min(rnd.randrange(5, 16), w - i); c.r(x + i, y + j, L, 1, PT['a'] if rnd.random() < .4 else PT['c'] if rnd.random() < .35 else PT['b']); i += L + rnd.randrange(8, 20)
    for j in range(6, h, 7): c.r(x, y + j, w, 1, PT['d']); c.r(x, y + j + 1, w, 1, PT['a'])
def chips(c, pts):
    for x, y, w in pts: c.r(x, y, w, 1, WD['a']); c.r(x, y + 1, max(1, w - 1), 1, WD['c'])
def strap(c, x, y, h): # pirinç kuşak, perçinli
    c.r(x, y, 5, h, IR['a']); c.r(x, y, 1, h, IR['hi']); c.r(x + 4, y, 1, h, IR['b']); c.r(x - 1, y, 1, h, PT['d']); c.r(x + 5, y, 1, h, PT['d'])
    for j in range(2, h - 1, 6): c.p(x + 2, y + j, 'F0D898'); c.p(x + 2, y + j + 1, IR['d'])
def front(c, cx, b, H_=22): # gövde önü; b: taban altı
    x = cx - CW // 2; y = b - H_ - 2
    c.r(x - 1, y - 1, CW + 2, H_ + 2, O); paint(c, x, y, CW, H_, 7); c.r(x, y, CW, 1, PT['hi']); c.r(x, y, 1, H_, PT['a']); c.r(x + CW - 1, y, 1, H_, PT['d']); c.r(x, y + H_ - 1, CW, 1, PT['d'])
    for a in (x + 5, x + CW - 10): strap(c, a, y, H_)
    for a, s in ((x, 1), (x + CW - 1, -1)): # köşe pirinçleri
        for j in range(5): c.r(a if s > 0 else a - 4 + j, y + H_ - 1 - j, 5 - j, 1, IR['a'] if j else IR['b'])
    # ortada yıldız (çocuk boyamış) ve iki çıkartma
    art(c, cx - 5, y + 18, ".....w..... ....www.... ....wwv.... wwwwwwvvvvv .wwwwwwvvv. ..wwwwvvv.. ...wwvvv... ..wwwvvvv.. ..ww...vv.. .ww.....vv.", dict(w='EAD9A4', v='C9AE70'))
    chips(c, [(x + 14, y + 1, 3), (x + 36, y + 20, 4), (x + 40, y + 9, 2), (x + 13, y + 15, 2)])
    for a in (x + 3, x + CW - 9): c.r(a, b - 2, 6, 3, O); c.r(a + 1, b - 2, 4, 2, WD['c'])
    for a, s in ((x - 3, 0), (x + CW, 1)): c.r(a, y + 6, 3, 8, O); c.r(a + 1, y + 7, 1, 6, 'B09A70') # halat kulplar
    return y
def lid_closed(c, cx, y): # y: gövdenin üstü. bombeli kapak
    x = cx - CW // 2 - 1; w = CW + 2; h = 15
    for j in range(h):
        k = (6, 4, 3, 2, 1, 1)[j] if j < 6 else 0
        c.r(x - 1 + k, y - h + j - 1, w + 2 - 2 * k, 1, O)
    for j in range(h - 1):
        k = (6, 4, 3, 2, 1, 1)[j] if j < 6 else 0; t = 'hi' if j < 2 else 'a' if j < 6 else 'b' if j < 11 else 'c'; c.r(x + k, y - h + j, w - 2 * k, 1, PT[t])
        rnd = random.Random(j + 3); i = k + rnd.randrange(10)
        while i < w - k - 8: L = rnd.randrange(4, 12); c.r(x + i, y - h + j, min(L, w - k - i), 1, PT[{'hi': 'a', 'a': 'b', 'b': 'a' if j % 2 else 'c', 'c': 'd'}[t]]); i += L + rnd.randrange(8, 18)
    for j in (4, 9): c.r(x + 1, y - h + j, w - 2, 1, PT['c'])
    for a in (x + 6, x + w - 11):
        strap(c, a, y - h + 1, h - 2); c.r(a, y - h + 1, 5, 1, IR['hi'])
    c.r(x - 1, y - 2, w + 2, 1, O); c.r(x, y - 1, w, 1, PT['hi'])
    chips(c, [(x + 22, y - 14, 4), (x + 38, y - 5, 3)])
    c.r(cx - 5, y - 6, 10, 10, O); c.r(cx - 4, y - 5, 8, 8, IR['a']); c.r(cx - 4, y - 5, 8, 1, IR['hi']); c.r(cx - 4, y + 2, 8, 1, IR['b']); c.r(cx - 1, y - 2, 2, 3, IR['d']) # kilit dili
def lid_open(c, cx, y, rack=None): # arkaya açılmış kapağın içi
    x = cx - CW // 2 - 1; w = CW + 2; h = 21; t = y - 9 - h
    for j in range(h):
        k = (5, 3, 2, 1, 1)[j] if j < 5 else 0; c.r(x - 1 + k, t + j - 1, w + 2 - 2 * k, 1, O); 
    for j in range(h - 1):
        k = (5, 3, 2, 1, 1)[j] if j < 5 else 0; c.r(x + k, t + j, w - 2 * k, 1, PT['a'] if j < 2 else PT['c'])
    c.r(x + 4, t + 3, w - 8, h - 4, O); board(c, x + 5, t + 4, w - 10, h - 5, 'c', 91); c.r(x + 5, t + 4, w - 10, 2, WD['e']); c.r(x + 5, t + 4, 1, h - 5, WD['d'])
    if rack: # gece: silahlar kapağın içinde asılı, 2x2 simetrik
        for n, k in enumerate(('shotgun', 'auto', 'sniper', 'rocket')):
            a, q = cx - 20 + (n % 2) * 24, t + 6 + (n // 2) * 9 - (1 if n > 1 else 0); weapon(c, rack[k], a, q)
        return
    # kapağın içindeki çıkartmalar: gezegen, şimşek, dinozor izi yerine araba
    c.r(x + 11, t + 8, 9, 7, 'E4DAC2'); c.r(x + 13, t + 9, 5, 5, '4C7C9C'); c.r(x + 12, t + 11, 7, 1, 'D8B050')
    c.r(x + 36, t + 7, 9, 9, 'E4DAC2'); art(c, x + 38, t + 15, '..aa. .aa.. aaaa. ..aa. .aa.. .a...', dict(a='D8883A'))
def mouth(c, cx, y, glow): # açık ağız
    x = cx - CW // 2; c.r(x - 1, y - 10, CW + 2, 10, O); c.r(x, y - 9, CW, 9, PT['c']); c.r(x, y - 9, CW, 1, PT['a']); c.r(x + 2, y - 8, CW - 4, 8, '2A1A16'); c.r(x + 2, y - 8, CW - 4, 2, '180E0C')
    if glow:
        for j in range(8): c.r(x + 2, y - 8 + j, CW - 4, 1, ('4A5E80', '6A84AC', '8EA8CE', 'B4CAE8', 'D6E6FA', 'EAF4FF', 'F4FAFF', 'FFFFFF')[j])
def toys(c, cx, y): # y: gövdenin üst kenarı; altları gövdenin arkasında kalır
    x = cx - CW // 2; H0 = dict(c.d)
    for a, w, h, k, l in ((3, 14, 5, '5E4A6E', '8A7698'), (15, 13, 4, '4C6648', '7A9470'), (27, 13, 5, '8C6A38', 'B8945C'), (38, 13, 4, '7A3A38', 'A2605A')): # arkadaki yumuşak oyuncak ve kumaş yığını
        for q in range(w): e = 2 if q in (0, w - 1) else 1 if q in (1, w - 2) else 0; c.r(x + a + q, y - h - 1 + e, 1, h + 1 - e, k); c.p(x + a + q, y - h - 1 + e, l)
    for i in range(18): q = i // 2; c.r(x + 39 + q, y - 4 - i, 5, 1, O); c.r(x + 40 + q, y - 4 - i, 3, 1, 'D0A468'); c.p(x + 40 + q, y - 4 - i, 'EACB94') # tahta kılıç
    c.r(x + 48, y - 23, 5, 2, O); c.r(x + 49, y - 22, 3, 1, 'EACB94')
    c.r(x + 34, y - 8, 14, 4, O); c.r(x + 35, y - 7, 12, 2, '8E5A34'); c.r(x + 35, y - 7, 12, 1, 'B47C4C'); c.r(x + 38, y - 5, 4, 5, O); c.r(x + 39, y - 4, 2, 4, '8E5A34')
    art(c, x + 3, y, "....#####.... ..##hhaaa##.. .#hhaaaaaab#. .#haaaaaaab#. #wwwwwwwwwww# #wwwwwwwwwvv# #aaaaaaaaabb# .#aaaaaaabb#. .#aaaaaabbb#. ..##aabbb##..", {'#': O, 'h': 'E89878', 'a': 'BE5A46', 'b': '8A3A30', 'w': 'F0E4CC', 'v': 'C8B898'}) # top
    art(c, x + 18, y, ".....##..... .....rr..... ..########.. .#hhmmmmmd#. .#hmmmmmmd#. .#wwwmmwww#. .#wkwmmwkw#. .#mmmmmmdd#. .#mkkkkkkd#. ..########.. #####mm##### #hhmmmmmmdd# #hmrrmyymdd# #hmmmmmmmdd# #hmmmmmmmdd#", {'#': O, 'h': 'D8E0E4', 'm': '98A4AA', 'd': '66727A', 'w': 'F6F0DC', 'k': '2A2E34', 'r': 'BE4A40', 'y': 'D8B050'}) # teneke robot
def cube(c, x, y, u, v, l, ch): # harfli küp 11x11
    F = dict(A=".#. #.# ### #.#", B="##. ##. #.# ##.", C=".## #.. #.. .##")[ch].split()
    c.r(x, y, 11, 11, O); c.r(x + 1, y + 1, 9, 9, u); c.r(x + 1, y + 1, 9, 1, l); c.r(x + 1, y + 1, 1, 9, l); c.r(x + 1, y + 9, 9, 1, v); c.r(x + 9, y + 2, 1, 8, v)
    for j, row in enumerate(F):
        for i, q in enumerate(row):
            if q == '#': c.p(x + 4 + i, y + 3 + j, 'F6EDD6')
def floor_toys(c, x, y): # tahta kamyon: iki büyük yuvarlak teker; harfli küpler
    c.r(x, y - 13, 15, 9, O); c.r(x + 1, y - 12, 13, 7, 'A8483E'); c.r(x + 1, y - 12, 13, 1, 'D87A68'); c.r(x + 1, y - 9, 13, 1, '7A302A'); c.r(x + 1, y - 6, 13, 1, '7A302A')
    c.r(x + 14, y - 12, 9, 8, O); c.r(x + 15, y - 11, 7, 6, 'D0A468'); c.r(x + 15, y - 11, 7, 1, 'EACB94'); c.r(x + 18, y - 10, 3, 2, '9AB8C0'); c.p(x + 21, y - 6, 'F6E8B0')
    c.r(x, y - 5, 23, 2, O)
    for a in (x + 2, x + 14): art(c, a, y + 1, "..###.. .#kkk#. #kkkkk# #kkgkk# #kkkkk# .#kkk#. ..###..", {'#': O, 'k': '4A3A34', 'g': 'D0A468'})
    cube(c, x + 27, y - 10, '5470A0', '3A4E74', '8CA4CC', 'A'); cube(c, x + 38, y - 10, 'C99B32', '94701E', 'F0CC68', 'C'); cube(c, x + 32, y - 20, 'A8483E', '7A302A', 'D87A68', 'B')
if __name__ == '__main__':
    tv2.W, tv2.H = 130, 110; kg, kp = kid(); D = 'docs/mockups/5d/sandik/'; wp = weapons(); P = 98; H = 86; cx = 36; b = 66
    px = bgd(P * 3, H, 22)
    for n in range(3):
        c = C(); night = n == 2; y = b - 24
        if n == 0: front(c, cx, b); lid_closed(c, cx, y)
        else:
            lid_open(c, cx, y, wp if night else None); mouth(c, cx, y, night); (None if night else toys(c, cx, y)); front(c, cx, b); c.r(cx - 4, y, 8, 5, O); c.r(cx - 3, y, 6, 4, IR['a']); c.r(cx - 3, y, 6, 1, IR['hi']); c.r(cx - 1, y + 1, 2, 2, IR['d'])
        if n < 2: floor_toys(c, 10, b + 16) if n == 0 else None
        for i in range(-27, 32): px[b + 1][n * P + cx + i] = tuple(v * .66 for v in px[b + 1][n * P + cx + i])
        for j in range(b - 22, b + 1):
            for i in range(4): q = n * P + cx + CW // 2 + 2 + i; px[j][q] = tuple(v * .74 for v in px[j][q])
        if night: # kaba gece: sandıktan yükselen soğuk beyaz ışık
            gl = lambda i, j: int(max(0, 1 - (((i - cx) / 1.25) ** 2 + ((j - y + 8) * 1.0) ** 2) ** .5 / 34) * 7) / 7
            keep = {q for q in c.d if q[1] < y and sum(c.d[q]) > 330 and q[1] > y - 27 and max(c.d[q]) - min(c.d[q]) < 90}
            for j in range(H):
                for i in range(P): g = gl(i, j); px[j][n * P + i] = tuple(min(255, v * ((.42, .5, .76)[t] + g * (.55, .65, .75)[t])) for t, v in enumerate(px[j][n * P + i]))
            for q, v in list(c.d.items()):
                if q not in keep: g = gl(*q); c.d[q] = tuple(min(255, v_ * ((.42, .5, .76)[t] + g * (.5, .55, .6)[t])) for t, v_ in enumerate(v))
        put(px, c.d, n * P); sprite(px, kg.g, {**cocuk_ev.WHITE, **cocuk_ev.WCOL['B']} if night else kp, n * P + 74, 52)
    big(px, D + 'sandik_1.png', 5)
