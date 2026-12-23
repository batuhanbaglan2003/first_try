# 5d ev ve oda taslakları (kavram çizimi, oyuna girmez). python ev_taslak.py <hub png klasörü> <çıktı klasörü>
import math, os, random, struct, sys, zlib
HUB, OUT = sys.argv[1], sys.argv[2]; W, H, K = 384, 216, 3
X = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def png(path, px):
    h, w = len(px), len(px[0]); raw = b''.join(b'\0' + bytes(min(255, max(0, int(v))) for p in r for v in p) for r in px)
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))
def load(n): # 8 bit RGBA png
    d = open(f'{HUB}/{n}.png', 'rb').read(); i, z = 8, b''
    while i < len(d):
        L, t = struct.unpack('>I4s', d[i:i + 8]); b = d[i + 8:i + 8 + L]; i += 12 + L
        if t == b'IHDR': w, h = struct.unpack('>II', b[:8])
        if t == b'IDAT': z += b
    z = zlib.decompress(z); o, pr, s = [], bytes(w * 4), w * 4
    for y in range(h):
        f, r = z[y * (s + 1)], bytearray(z[y * (s + 1) + 1:(y + 1) * (s + 1)])
        for k in range(s):
            a, b, c = r[k - 4] if k > 3 else 0, pr[k], pr[k - 4] if k > 3 else 0; p = a + b - c
            q = min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2]
            r[k] = (r[k] + (0, a, b, (a + b) // 2, q)[f]) & 255
        o.append([tuple(r[k:k + 4]) for k in range(0, s, 4)]); pr = r
    return o
NEON = dict(r='F4303C', b='2C6FF5', y='F5C430', g='2FE36B')
class S:
    def __init__(s): s.p = [[X('07070D')] * W for _ in range(H)]; s.L = []; s.glow = []; s.top = {}; s.amb = .46; s.tint = (.8, .85, 1.25)
    def px(s, x, y, c):
        if 0 <= int(x) < W and 0 <= int(y) < H:
            s.flush(); s.top.pop((int(x), int(y)), None); s.p[int(y)][int(x)] = X(c) if isinstance(c, str) else c
    def flush(s): # parlayan pikseller çizim sırasına uyar: sonra çizilen eşya üstünü örter
        for x, y, c, k in s.glow: s.top[x, y] = (c, k)
        s.glow.clear()
    def r(s, x, y, w, h, c):
        for j in range(int(h)):
            for i in range(int(w)): s.px(x + i, y + j, c)
    def box(s, x, y, w, h, c, hi=None, lo=None, o='14101A'): # konturlu kutu, üstü açık altı koyu
        s.r(x, y, w, h, o); s.r(x + 1, y + 1, w - 2, h - 2, c)
        if hi: s.r(x + 1, y + 1, w - 2, 1, hi); s.r(x + 1, y + 1, 1, h - 2, hi)
        if lo: s.r(x + 1, y + h - 2, w - 2, 1, lo); s.r(x + w - 2, y + 1, 1, h - 2, lo)
    def shade(s, x, y, w, h, k=.55):
        for j in range(int(h)):
            for i in range(int(w)):
                if 0 <= x + i < W and 0 <= y + j < H: s.p[int(y + j)][int(x + i)] = tuple(v * k for v in s.p[int(y + j)][int(x + i)])
    def spr(s, n, x, y, k=1):
        im = load(n) if isinstance(n, str) else n
        for j, row in enumerate(im):
            for i, c in enumerate(row):
                if c[3] > 128: s.r(x + i * k, y + j * k, k, k, c[:3])
    def light(s, x, y, r, c, k=1., flat=1.): s.L.append((x, y, r, X(c), k, flat))
    def cable(s, pts, c): # yerde kablo: koyu gölge, renk, üstünde parlak atımlar; ışıktan bağımsız parlar
        n, P = 0, []
        for (a, b), (d, e) in zip(pts, pts[1:]):
            m = int(max(abs(d - a), abs(e - b), 1)); P += [(round(a + (d - a) * i / m), round(b + (e - b) * i / m)) for i in range(m)]
        for x, y in P: s.px(x, y + 2, '0A0810'); s.px(x + 1, y + 2, '0A0810')
        for x, y in P:
            n += 1
            for u, v in ((0, 0), (1, 0), (0, 1), (1, 1)): s.glow.append((x + u, y + v, c, 1. if n % 26 < 5 else .55))
    def room(s, x, y, w, h, wall, wall2, floor, plank=8, wh=40): # duvar yüzü + ahşap zemin
        s.r(x - 5, y - 5, w + 10, h + 10, '1B1622'); s.r(x - 1, y - 1, w + 2, h + 2, '0E0B13')
        for j in range(wh):
            for i in range(w): s.px(x + i, y + j, wall2 if i % 12 < 2 or (i % 12 == 7 and j % 10 == 4) else wall)
        s.r(x, y + wh - 5, w, 4, '3B2A26'); s.r(x, y + wh - 5, w, 1, '6B4A3A'); s.r(x, y + wh - 1, w, 1, '0E0B13')
        f = X(floor)
        for j in range(wh, h):
            for i in range(w):
                q = (j - wh) // plank; k = .72 if (j - wh) % plank == 0 or (i + q * 37) % 62 == 0 else 1 + ((q * 7 + (i + q * 37) // 62 * 3) % 5 - 2) * .05
                s.px(x + i, y + j, tuple(v * k for v in f))
        s.shade(x, y + wh, w, 4)
    def rug(s, x, y, w, h, a, b, c):
        s.shade(x + 1, y + 2, w, h); s.r(x, y, w, h, a); s.r(x + 3, y + 3, w - 6, h - 6, b); s.r(x + 5, y + 5, w - 10, h - 10, a)
        for i in range(0, w - 14, 12):
            for j in range(0, h - 14, 12):
                for d in range(5): t = min(d, 4 - d); s.r(x + 10 + i - t, y + 8 + j + d, 1 + 2 * t, 1, c)
        for j in range(0, h, 3): s.r(x - 2, y + j, 2, 1, c); s.r(x + w, y + j, 2, 1, c)
    def out(s, name):
        g = [[None] * W for _ in range(H)]
        s.flush()
        for (x, y), (c, k) in s.top.items():
            if 0 <= x < W and 0 <= y < H: g[y][x] = tuple(v * k for v in X(NEON[c]))
        o = []
        for y in range(H):
            row = []
            for x in range(W):
                l = [s.amb * t for t in s.tint]
                for a, b, r, c, k, fl in s.L:
                    d = math.hypot(x - a, (y - b) * fl) / r
                    if d < 1:
                        t = (1 - d) ** 1.3 * k; t = math.floor(t * 9 + ((x + y) % 2) * .5) / 9
                        for i in range(3): l[i] += t * c[i] / 255
                p = s.p[y][x]; c = tuple(min(255, p[i] * min(l[i], 1.7)) for i in range(3))
                row.append(g[y][x] or c)
            o.append(row)
        png(f'{OUT}/{name}.png', [[p for p in r for _ in range(K)] for r in o for _ in range(K)]); print(name)
# ---------------- eşyalar
def tv(s, x, y, on=True): # büyük tüplü TV, sehpası ve konsol (56x52)
    s.shade(x - 2, y + 48, 60, 8); s.box(x - 2, y + 34, 60, 18, '5A3B2A', '7D553A', '3A251C'); s.r(x + 3, y + 40, 24, 9, '2A1A15'); s.r(x + 30, y + 40, 24, 9, '2A1A15')
    for i, c in enumerate(('C94444', 'E0B040', '4A78C8', '5AA860', 'B0A8B8')): s.r(x + 5 + i * 4, y + 42, 3, 7, c)
    s.r(x + 14, y - 9, 1, 10, '9A96A8'); s.r(x + 15, y - 5, 1, 6, '9A96A8'); s.r(x + 36, y - 10, 1, 11, '9A96A8'); s.r(x + 26, y - 2, 4, 3, '4A4656')
    s.box(x, y, 56, 36, '3E3A48', '6A6478', '2A2632'); s.r(x + 4, y + 4, 38, 28, '0B0B12')
    R = random.Random(x)
    for j in range(24):
        for i in range(34):
            e = min(i, 33 - i, j, 23 - j)
            if e == 0 and min(i, 33 - i) + min(j, 23 - j) < 2: continue
            s.px(x + 6 + i, y + 6 + j, R.choice(('8FB4E8', 'B8D4FF', '5E86C8', 'DDE8FF')) if on else '141A28')
    for i, c in enumerate('rbyg'): s.r(x + 46, y + 6 + i * 5, 6, 3, NEON[c])
    s.r(x + 45, y + 27, 8, 1, '1A1720'); s.r(x + 45, y + 29, 8, 1, '1A1720')
def tvback(s, x, y): # arkadan TV
    s.shade(x - 2, y + 26, 60, 7); s.box(x, y - 4, 56, 32, '34303E', '565064', '221F2A'); s.box(x + 9, y + 2, 38, 24, '2A2632', '4A4456', '1A1720')
    for i in range(6): s.r(x + 14, y + 6 + i * 2, 18, 1, '14121A')
    for i, c in enumerate('rbyg'): s.box(x + 13 + i * 8, y + 19, 6, 6, NEON[c])
def bed(s, x, y, w=44, h=70, c='3F5E8C', c2='5C80B4'):
    s.shade(x + 2, y + 6, w + 3, h); s.box(x, y, w, 12, '6B4630', '8E6242', '4A2F22'); s.box(x, y + 9, w, h - 9, 'D8D2DC', 'F2EEF4', 'A8A0B0')
    s.box(x + 7, y + 12, w - 14, 13, 'EDE9F2', 'FFFFFF', 'BDB4C8'); s.box(x, y + 28, w, h - 32, c, c2, '2A4068')
    for j in range(0, h - 38, 8):
        for i in range(0, w - 6, 8): s.r(x + 3 + i, y + 32 + j, 3, 3, c2)
    s.r(x + 1, y + 28, w - 2, 4, 'E8E2EE'); s.box(x, y + h - 6, w, 8, '6B4630', '8E6242', '4A2F22')
def window(s, x, y, w=40, h=26): # pikselleşmiş gece penceresi
    s.box(x - 2, y - 2, w + 4, h + 4, '7A543C', '9E7250', '4E3426')
    for j in range(0, h, 4):
        for i in range(0, w, 4): s.r(x + i, y + j, min(4, w - i), min(4, h - j), ('24325E', '2C3E74', '1E2A50')[(i * 3 + j * 5) // 4 % 3])
    s.r(x + 8, y + 4, 8, 8, 'F0ECD0'); s.r(x + 28, y + 8, 4, 4, 'C8D4F0'); s.r(x + 20, y + 16, 4, 4, 'E055C8') # ay, yıldız, bozuk piksel
    s.r(x + w // 2 - 1, y, 2, h, '7A543C'); s.r(x - 7, y - 4, 7, h + 9, '8A3F4A'); s.r(x + w, y - 4, 7, h + 9, '8A3F4A')
    for i in (1, 4): s.r(x - 7 + i, y - 4, 1, h + 9, 'B05A64'); s.r(x + w + i, y - 4, 1, h + 9, 'B05A64')
    s.r(x - 10, y - 6, w + 20, 2, 'C09060')
def door(s, x, y, c=None, lock=0, h=37): # duvarda kapı; rengi varsa üstünde lambası ve altından sızan ışık
    s.box(x - 3, y - 3, 32, h + 3, '3A2620', '5A3D30', '241712'); s.box(x, y, 26, h, '744A30', '97653F', '4C2F20'); s.box(x + 4, y + 4, 18, 11, '5E3A26', '4C2F20', '97653F'); s.box(x + 4, y + 18, 18, 14, '5E3A26', '4C2F20', '97653F'); s.r(x + 21, y + 16, 2, 3, 'E8C860')
    if c:
        for i in range(8): s.glow += [(x + 9 + i, y - 7, c, 1.), (x + 9 + i, y - 6, c, .8)]
        for i in range(26): s.glow.append((x + i, y + h - 1, c, .9))
        s.light(x + 13, y + h + 4, 34, NEON[c], .75, 1.5)
    if lock:
        for i, k in enumerate('rbyg'): s.box(x + 3 + i * 5, y + 13, 6, 7, '1A1720'); s.glow += [(x + 5 + i * 5, y + 15, k, .9), (x + 6 + i * 5, y + 15, k, .9), (x + 5 + i * 5, y + 16, k, .9), (x + 6 + i * 5, y + 16, k, .9)]
def shelf(s, x, y, w=36, h=50, seed=1): # kitaplık + gelişim monitörü
    R = random.Random(seed); s.shade(x + 2, y + 4, w + 2, h); s.box(x, y, w, h, '5A3B2A', '7D553A', '3A251C')
    for j in range(3):
        s.r(x + 3, y + 4 + j * 15, w - 6, 12, '1E1418'); i = 0
        while i < w - 9:
            t = R.choice((2, 3, 3, 4)); k = R.randrange(7, 12); s.r(x + 4 + i, y + 16 + j * 15 - k, t, k, R.choice(('A84848', '4A6EA8', 'C8A050', '5A8C5E', '8A6AA0', 'C8BEB0', '3E4A6A'))); i += t + (R.random() < .2) * 2
def desk(s, x, y, w=60): # çalışma masası, lamba, silahlar
    s.shade(x + 2, y + 10, w + 2, 26); s.r(x + 3, y + 18, 4, 14, '3A251C'); s.r(x + w - 7, y + 18, 4, 14, '3A251C'); s.box(x, y + 6, w, 15, '7A4F34', 'A06C48', '4C2F20'); s.box(x + w - 24, y + 19, 21, 11, '5E3A26', '7D553A', '3A251C'); s.r(x + w - 15, y + 24, 4, 1, 'E8C860')
    s.r(x + 6, y - 3, 1, 12, 'B0A8B8'); s.box(x + 3, y - 8, 11, 6, 'C94444', 'F07060', '7A2830'); s.r(x + 4, y + 8, 6, 2, '8A8296')
    s.r(x + 18, y + 11, 14, 4, 'D8D4E4'); s.r(x + 20, y + 15, 3, 3, '8A8296'); s.r(x + 36, y + 10, 16, 3, 'F05048'); s.r(x + 38, y + 13, 3, 3, '9A3038'); s.r(x + 38, y + 16, 9, 2, '4A90F0')
    s.light(x + 10, y + 6, 58, 'FFC070', 1.15)
def chair(s, x, y): s.shade(x + 1, y + 6, 14, 10); s.box(x, y, 13, 6, '7A4F34', 'A06C48', '4C2F20'); s.box(x, y + 5, 13, 8, '8A3F4A', 'B05A64', '5A2830')
def poster(s, x, y, a, b, w=20, h=25): s.r(x + 1, y + 1, w, h, '100C14'); s.r(x, y, w, h, a); s.r(x + 2, y + 2, w - 4, h - 9, b); s.r(x + 3, y + h - 5, w - 6, 2, 'E8E2D0')
def plant(s, x, y, k=1):
    s.shade(x, y + 18, 14, 4); s.box(x + 2, y + 12, 10, 9, 'A85A3C', 'C87850', '6E3828')
    for a, b in ((6, 0), (2, 4), (10, 3), (0, 8), (12, 8), (6, 6), (4, 9), (9, 9)): s.r(x + a, y + b, 3, 4, '3E7A48'); s.r(x + a, y + b, 1, 3, '64A866')
def crt_note(s, x, y): s.r(x, y, 8, 9, 'F0E4B0'); s.r(x + 1, y + 2, 6, 1, '8A7A50'); s.r(x + 1, y + 4, 5, 1, '8A7A50')
def frame(s, x, y, w=16, h=13, px=0): # aile fotoğrafı; px: yüzü bozulmuş
    s.box(x, y, w, h, 'C09060', 'E0B47C', '7A543C'); s.r(x + 2, y + 2, w - 4, h - 4, 'B8B4A0')
    for i in range(3): s.r(x + 3 + i * 4, y + 6, 3, h - 8, ('5A6A8A', '8A4A50', '4A7A5A')[i]); s.r(x + 3 + i * 4, y + 3, 3, 3, 'E8C8A8')
    if px: s.r(x + 3 + (px - 1) * 4, y + 3, 3, 3, '14141C'); s.px(x + 4 + (px - 1) * 4, y + 4, 'E055C8')
def mini_boss_door(s, x, y): pass
# ---------------- ODA A: her şey TV'nin çevresinde
def odaA():
    s = S(); x0, y0, w, h = 56, 22, 272, 172; s.room(x0, y0, w, h, '3E4468', '4A5280', '7A5238', wh=44)
    window(s, 74, 30); s.light(94, 78, 74, '6C8CE0', .75, 1.2)
    s.rug(140, 104, 118, 58, '7A3440', 'B07048', 'C88A58')
    bed(s, 62, 60); s.box(110, 62, 16, 18, '6B4630', '8E6242', '4A2F22'); s.r(114, 56, 8, 7, 'E8D8A0'); s.r(117, 63, 2, 2, '8A8296'); s.light(118, 62, 40, 'FFC070', .9)
    shelf(s, 132, 30, 34, 48); tv(s, 172, 42); s.light(200, 92, 104, '9CC4FF', 1.25, 1.15)
    poster(s, 236, 26, 'C8503C', '2A3A6A'); s.r(242, 34, 8, 8, 'F0D060'); poster(s, 60 + 2, 26, '3C7A68', 'C8D0A0', 0, 0)
    door(s, 276, 29); s.box(276, 29, 13, 37, '0A0810'); s.light(280, 72, 46, 'B070F0', .55)
    for i, c in enumerate('rbyg'): s.cable([(226, 82 + i * 3), (240 + i * 3, 82 + i * 3), (247 + i * 2, 76 + i * 3), (276 + i * 3, 76 + i * 3), (277 + i * 3, 66)], c)
    s.shade(296, 134, 28, 8); s.spr('HubArcade', 296, 100); s.light(306, 122, 36, 'E070E0', .8)
    desk(s, 62, 146); chair(s, 82, 170)
    s.box(186, 108, 22, 9, 'B0A8B8', 'E0DCE8', '6A6478'); s.r(190, 110, 6, 3, 'C94444'); s.r(200, 111, 5, 2, '2A2632') # konsol
    for i in range(24): s.px(196 + i, 118 + int(4 * math.sin(i / 4)), '1A1720')
    s.box(219, 116, 9, 8, '2A2632', '4A4656'); s.r(222, 112, 2, 5, 'C94444')
    for x, y, c in ((160, 118, 'E0B040'), (170, 128, '4A78C8'), (232, 140, '5AA860')): s.box(x, y, 9, 6, c); s.r(x + 2, y + 2, 5, 2, 'E8E2D0')
    s.box(150, 140, 18, 12, '4A6EA8', '6C90C8', '304A78'); s.box(250, 176, 14, 12, '8A3F4A', 'B05A64', '5A2830'); s.r(254, 173, 6, 3, '5A2830') # minder, okul çantası
    s.r(276, 184, 8, 4, 'D8D4E4'); s.r(287, 182, 8, 4, 'D8D4E4'); crt_note(s, 262, 34)
    s.spr('Player', 196, 128); s.out('oda_A')
# ---------------- ODA B: TV sırtı bize dönük, kablolar arkasından kapıya iner
def odaB():
    s = S(); x0, y0, w, h = 68, 20, 248, 176; s.room(x0, y0, w, h, '4A3E50', '5A4C62', '6E4A36', wh=44)
    window(s, 172, 28); s.light(192, 74, 70, '6C8CE0', .8, 1.2)
    # ranza: altı çalışma masası
    s.shade(76, 74, 70, 40); s.box(74, 34, 66, 26, '3F5E8C', '5C80B4', '2A4068'); s.box(76, 32, 18, 14, 'EDE9F2', 'FFFFFF', 'BDB4C8'); s.box(72, 56, 70, 7, '8E6242', 'B07E54', '5A3A28')
    for x in (72, 138): s.box(x, 30, 5, 72, '6B4630', '8E6242', '4A2F22')
    for i in range(5): s.r(144, 40 + i * 12, 10, 2, 'A06C48')
    s.r(143, 34, 2, 66, '6B4630'); s.r(154, 34, 2, 66, '6B4630'); s.r(78, 63, 60, 14, '1C1420'); desk(s, 79, 74, 57)
    shelf(s, 236, 26, 34, 50, 5); s.spr('HubArcade', 284, 38); s.light(296, 74, 40, 'E070E0', .85); poster(s, 160 - 2, 24, '2A5A8A', 'E0A040', 0, 0)
    s.rug(128, 100, 126, 54, '2F5560', 'C89850', '5E98A0')
    s.box(150, 106, 26, 16, 'C89850', 'E8BC74', '8A6434'); s.box(206, 106, 22, 14, '8A3F4A', 'B05A64', '5A2830'); s.box(186, 112, 14, 8, 'B0A8B8', 'E0DCE8', '6A6478'); s.r(189, 114, 4, 2, 'C94444') # minderler, konsol
    tvback(s, 164, 138); s.light(192, 126, 92, '9CC4FF', 1.45, 1.1); s.spr('Player', 184, 108 - 6)
    for x, y, c in ((138, 126, 'E0B040'), (142, 135, '4A78C8'), (236, 130, '5AA860')): s.box(x, y, 9, 6, c); s.r(x + 2, y + 2, 5, 2, 'E8E2D0')
    for i, c in enumerate('rbyg'): s.cable([(180 + i * 8, 162), (180 + i * 8, 172 + (i % 2) * 2), (186 + i * 4, 180), (186 + i * 4, 201)], c)
    s.r(172, 194, 42, 9, '744A30'); s.r(174, 194, 38, 9, '0A0810'); s.light(193, 200, 40, 'B070F0', .7)
    for i, c in enumerate('rbyg'): s.cable([(186 + i * 4, 193), (186 + i * 4, 206)], c)
    plant(s, 292, 160); s.box(76, 150, 30, 22, '7A5A40', 'A07A54', '4C3828'); s.r(80, 146, 6, 6, 'C94444'); s.r(90, 145, 8, 7, 'E0B040'); s.r(99, 147, 4, 5, '4A78C8') # oyuncak sandığı
    s.box(262, 150, 14, 12, '4A6EA8', '6C90C8', '304A78'); s.out('oda_B')
# ---------------- renk odalarının içi (küçük sahneler)
def dio(s, k, x, y, w, h):
    if k == 'r': # abinin odası: iki kollu dövüş oyunu, kum torbası
        s.r(x + w // 2 - 1, y - 14, 2, 10, '8A8296'); s.box(x + w // 2 - 6, y - 5, 13, 27, 'A83840', 'D85A58', '6A2028'); s.shade(x + w // 2 - 6, y + 25, 14, 4)
        poster(s, x + 8, y - 30, 'C8503C', '2A1A2A'); s.box(x + 8, y + 20, 14, 9, '2A2632', '4A4656'); s.box(x + 26, y + 34, 14, 9, '2A2632', '4A4656'); s.r(x + 14, y + 15, 2, 6, 'F05048'); s.r(x + 32, y + 29, 2, 6, '5A5662')
        s.box(x + w - 22, y + 14, 17, 34, '6A4A4A', '8A6262', '3E2A2E')
    if k == 'b': # dedenin odası: yarım kalmış satranç
        s.box(x + w // 2 - 18, y + 8, 36, 30, '5A3B2A', '8E6242', '3A251C')
        for j in range(5):
            for i in range(6): s.r(x + w // 2 - 15 + i * 5, y + 11 + j * 5, 5, 5, 'D8D0C0' if (i + j) % 2 else '3A3450')
        for i, j, c in ((0, 0, 'FFFFFF'), (2, 1, 'FFFFFF'), (4, 3, '14101A'), (5, 4, '14101A'), (3, 2, '6CA0FF')): s.r(x + w // 2 - 14 + i * 5, y + 10 + j * 5, 3, 5, c)
        s.box(x + 5, y + 10, 16, 20, '3E5A7A', '5C80A8', '2A3C54'); shelf(s, x + w - 32, y - 26, 28, 48, 8); s.box(x + 10, y - 30, 14, 26, '5A3B2A', '7D553A', '3A251C'); s.r(x + 13, y - 27, 8, 8, 'E8E2D0'); s.r(x + 17, y - 26, 1, 4, '14101A'); s.r(x + 16, y - 16, 2, 8, 'E0B040')
    if k == 'y': # babanın garajı: oyuncak pist, araba parçası
        for t in range(120):
            a = t * math.tau / 120
            for q in range(6): s.px(x + w / 2 + math.cos(a) * (28 + q), y + 24 + math.sin(a) * (12 + q * .8), '4A4656' if q not in (0, 5) else 'E8E2D0')
        s.r(x + w // 2 - 3, y + 36, 8, 5, 'F5C430'); s.r(x + w // 2 + 12, y + 9, 8, 5, 'C94444')
        for i in range(3): s.box(x + 5, y - 8 + i * 6, 18, 7, '24222C', '4A4656')
        s.box(x + w - 30, y - 24, 25, 16, '6A6478', '8A8296', '3E3A48'); s.r(x + w - 27, y - 20, 2, 9, 'E0B040'); s.r(x + w - 21, y - 20, 6, 2, 'C94444'); s.r(x + w - 14, y - 20, 2, 9, 'B0A8B8')
    if k == 'g': # annenin mutfağı: pencere önü saksıları, soğumuş yemek
        for i in range(3): plant(s, x + 6 + i * 17, y - 20 + (i % 2) * 2)
        s.box(x + w // 2 - 16, y + 14, 40, 22, 'C8B890', 'E8DCB4', '8A7A58'); s.r(x + w // 2 - 10, y + 18, 9, 7, 'F2EEF4'); s.r(x + w // 2 - 8, y + 20, 5, 3, 'B07048'); s.r(x + w // 2 + 8, y + 19, 5, 6, '8AB8D8'); chair(s, x + w // 2 - 2, y + 38)
        s.box(x + w - 24, y - 22, 19, 36, 'D8D4E4', 'F2EEF4', 'A8A0B0'); s.r(x + w - 22, y - 8, 15, 1, '8A8296'); s.r(x + w - 9, y - 16, 2, 6, '8A8296')
# ---------------- EV A: salon, dört kapı, ortada kilitli çocuk odası
def evA():
    s = S(); x0, y0, w, h = 16, 14, 352, 188; s.amb = .5; s.room(x0, y0, w, h, '4A4440', '58504A', '5E4436', wh=46)
    ds = dict(r=34, b=96, y=262, g=324)
    s.rug(134, 104, 116, 52, '5A3A4A', '9A7A58', '8A6A5A')
    for c, x in ds.items(): door(s, x, 22, c)
    door(s, 179, 22, None, 1); s.light(192, 60, 40, 'E8E0FF', .5)
    for i, c in enumerate('rbyg'):
        X0 = 184 + i * 5; Y = 164 + (i if i < 2 else 3 - i) * 6; X1 = ds[c] + 12
        s.cable([(X0, 206), (X0, Y), (X1, Y), (X1, 60)], c)
    frame(s, 136, 26, px=2); frame(s, 156, 32, px=2); frame(s, 214, 28, px=2); s.box(238, 24, 14, 34, '5A3B2A', '7D553A', '3A251C'); s.r(241, 27, 8, 8, 'E8E2D0'); s.r(245, 28, 1, 4, '14101A'); s.r(244, 40, 2, 10, 'E0B040')
    s.box(138, 88, 52, 14, '6A5A68', '8A7888', '463A48'); s.box(134, 98, 60, 18, '7A6878', '9A8898', '504252'); s.r(163, 100, 1, 14, '504252') # örtülü koltuk
    s.box(204, 112, 38, 22, '6B4630', '8E6242', '4A2F22'); s.r(210, 116, 8, 6, 'F2EEF4'); s.r(224, 117, 10, 7, '3A3450'); crt_note(s, 222, 122) # sehpa: tabak, not
    s.box(18, 100, 24, 20, '6B4630', '8E6242', '4A2F22'); s.box(22, 94, 15, 9, 'A83840', 'D85A58', '6A2028'); plant(s, 348, 90); s.box(340, 130, 26, 24, '5A3B2A', '7D553A', '3A251C'); s.box(343, 118, 20, 14, '3E3A48', '6A6478'); s.r(346, 121, 11, 8, '141A28') # telefon, sönük küçük TV
    s.light(192, 130, 130, 'FFD8A0', .55); s.light(192, 200, 60, '9CC4FF', .9)
    s.r(172, 196, 42, 9, '744A30'); s.r(174, 196, 38, 9, '16263E')
    s.spr('Player', 212, 172); s.spr('NpcGuide', 236, 134); s.out('ev_A')
# ---------------- EV B: bütün ev tek haritada, odalar kapısı açılana dek karanlık
def evB():
    s = S(); s.amb = .42
    R = dict(r=(18, 14, 112, 78), b=(18, 118, 112, 82), y=(254, 14, 112, 78), g=(254, 118, 112, 82))
    P = dict(r=('5A3038', '6A3A42', '6A4638'), b=('303C5E', '3A4870', '4E4038'), y=('5A5038', '6A5E42', '4A4850'), g=('38543E', '42644A', '8A8070'))
    s.room(142, 74, 100, 126, '4A4440', '58504A', '5E4436', wh=30); s.room(148, 8, 88, 54, '2E2A40', '383350', '3A2E38', wh=26)
    for c, (x, y, w, h) in R.items():
        s.room(x, y, w, h, *P[c], wh=30); dio(s, c, x + 4, y + 34, w - 8, h - 36)
        if c in 'rb': s.light(x + w / 2, y + 44, 72, 'FFD8A0' if c == 'r' else 'A8C4FF', 1.05)
        left = c in 'rb'; dx = 130 if left else 242; dy = y + (56 if c in 'ry' else 50)
        dy = max(dy, 108) if c in 'ry' else dy
        if c in 'ry': dy = 84 - 6
        for j in range(22): s.r(dx - 1, dy + j, 14, 1, '5E4436' if 2 < j < 20 else '1B1622')
        for j in range(3, 20): s.glow += [(dx + 5, dy + j, c, .8), (dx + 6, dy + j, c, .8)]
        i = 'rbyg'.index(c); X0 = 184 + i * 5
        s.cable([(X0, 208), (X0, dy + 11), (dx + (12 if left else 0), dy + 11), (dx + (-6 if left else 18), dy + 11)], c)
    s.spr('HubBed', 156, 22); s.r(196, 40, 24, 12, '3E3A48'); s.box(198, 28, 22, 17, '3E3A48', '6A6478'); s.r(201, 31, 13, 10, 'E055C8'); s.light(208, 44, 40, 'E055C8', .8)
    s.r(180, 58, 24, 18, '744A30'); s.box(181, 59, 22, 40 - 24, '4C2F20', '744A30')
    for i, k in enumerate('rbyg'): s.glow += [(184 + i * 5, 66, k, 1.), (185 + i * 5, 66, k, 1.), (184 + i * 5, 67, k, 1.), (185 + i * 5, 67, k, 1.)]
    frame(s, 152, 80, px=2); frame(s, 214, 80, px=2); s.box(150, 116, 16, 26, '6A5A68', '8A7888', '463A48'); s.box(220, 124, 16, 18, '6B4630', '8E6242', '4A2F22'); s.r(224, 127, 7, 5, 'A83840'); plant(s, 222, 172)
    s.light(192, 140, 84, 'FFD8A0', .8); s.light(192, 204, 44, '9CC4FF', .9); s.r(176, 197, 34, 9, '16263E')
    s.spr('Player', 208, 144); s.spr('NpcGuide', 158, 152); s.out('ev_B')
if __name__ == "__main__":
    for f in (odaA, odaB, evA, evB): f()
