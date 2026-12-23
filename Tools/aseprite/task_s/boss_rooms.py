# Boss odaları (GDD 11.1, 0.77): her boss'a kendi zemini ve duvarı. python boss_rooms.py <çıktı klasörü>
# Tonlar gri-lacivert; duvar rengini ve zeminin hafif boyasını kod verir. Zemin 576x352, duvar halkası 16 px (tuval 608x384).
import math, random, struct, sys, zlib
OUT = sys.argv[1]
W, H, B = 576, 352, 16
FT = ['0C0E17', '131624', '1A1E2F', '232840', '2F3655', '414A72', '5A6594', '7D89B8']
WT = dict(zip('WLGMDSK#', ('FFFFFF', 'A0A0A0', '737373', '525252', '3C3C3C', '2A2A2A', '1C1C1C', '121212')))
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
FC, WC = [rgb(h) for h in FT], {k: rgb(v) for k, v in WT.items()}
def png(path, w, h, px): # px: satır satır RGBA
    raw = b''.join(b'\0' + bytes(v for p in r for v in p) for r in px)
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))
def hsh(x, y, s=0):
    n = (x * 374761393 + y * 668265263 + s * 982451653) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535
def noise(x, y, c, s=0):
    gx, gy = x / c, y / c; ix, iy = math.floor(gx), math.floor(gy); fx, fy = gx - ix, gy - iy; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, d, e = hsh(ix, iy, s), hsh(ix + 1, iy, s), hsh(ix, iy + 1, s), hsh(ix + 1, iy + 1, s)
    return (a + (b - a) * fx) * (1 - fy) + (d + (e - d) * fx) * fy
class G:
    def __init__(s, v=2): s.q = [[v] * W for _ in range(H)]
    def dot(s, x, y, v):
        x, y = int(x), int(y)
        if 0 <= x < W and 0 <= y < H: s.q[y][x] = v
    def each(s, f):
        for y in range(H):
            for x in range(W):
                v = f(x - W / 2 + .5, y - H / 2 + .5, s.q[y][x])
                if v is not None: s.q[y][x] = v
    def rect(s, x, y, w, h, v):
        for j in range(int(h)):
            for i in range(int(w)): s.dot(x + i, y + j, v)
    def disc(s, cx, cy, r, v, r0=0):
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                if r0 <= math.hypot(x + .5 - cx, y + .5 - cy) <= r: s.dot(x, y, v)
    def line(s, pts, t, v):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
            for i in range(n + 1): s.rect(round(x0 + (x1 - x0) * i / n) - t // 2, round(y0 + (y1 - y0) * i / n) - t // 2, t, t, v)
    def art(s, rows, x, y, v):
        for j, r in enumerate(rows.strip('\n').split('\n')):
            for i, c in enumerate(r):
                if c == '#': s.dot(x + i, y + j, v)
                elif c == '0': s.dot(x + i, y + j, 0)
    def cracks(s, x, y, rnd, k=5, n=16): # tek kırık hattı: zikzak, bir iki kısa çatal (ışınsal değil, örümceğe benzemesin)
        a = rnd.uniform(-.5, .5) + rnd.choice((0, .9)); P, px, py = [], x - n, y
        for i in range(6):
            b = a + (.55 if i % 2 else -.55)
            for _ in range(rnd.randrange(5, 9)): px += math.cos(b) * 1.5; py += math.sin(b) * 1.5; P.append((px, py))
            if i == 3:
                qx, qy = px, py
                for _ in range(6): qx += math.cos(b - .5) * 1.5; qy += math.sin(b - .5) * 1.5; P.append((qx, qy))
        for p in P: s.dot(p[0], p[1] + 1, 3)
        for p in P: s.dot(p[0], p[1], 0)
CX, CY = W // 2, H // 2
# ---------------- DEV: dövüş ringi
def dev():
    g, R = G(2), random.Random(4)
    def f(x, y, v):
        e = min(W / 2 - abs(x), H / 2 - abs(y))
        if e < 26: return 4 if e >= 23 else 1 if (x + y) % 24 < 12 else 2 # ring kenarı: çapraz bant
        if e < 28: return 1
        c = abs(x) + abs(y) * 1.0 - (W / 2 + H / 2 - 28) # köşe üçgenleri
        if c > -96: return 4 if c < -92 else 3 if (x - y) % 8 < 6 else 2
        if int(x + W / 2) % 96 == 0 or int(y + H / 2 - 32) % 96 == 0: return 1 # branda dikişi
        if int(x + W / 2) % 96 == 1 or int(y + H / 2 - 32) % 96 == 1: return 3
        return 1 if noise(x, y, 30, 1) > .72 and hsh(int(x), int(y)) < .35 else 2 # eskime
    g.each(f)
    g.disc(CX, CY, 92, 4, 88); g.disc(CX, CY, 84, 3, 82); g.disc(CX, CY, 81, 2)
    g.each(lambda x, y, v: 3 if v == 2 and math.hypot(x, y) < 81 and int(math.atan2(y, x) / math.tau * 32) % 2 == 0 and math.hypot(x, y) > 62 else None)
    for o, t, v in ((2, 13, 1), (0, 11, 4)): # VS
        g.line([(CX - 44 + o, CY - 24 + o), (CX - 27 + o, CY + 24 + o), (CX - 10 + o, CY - 24 + o)], t, v)
        g.line([(CX + 42 + o, CY - 24 + o), (CX + 14 + o, CY - 24 + o), (CX + 14 + o, CY + o), (CX + 42 + o, CY + o), (CX + 42 + o, CY + 24 + o), (CX + 12 + o, CY + 24 + o)], t, v)
    for x, y in ((130, 96), (448, 250), (430, 88), (170, 268), (330, 64)): g.cracks(x, y, R, 6, 18)
    return g
# ---------------- VEZİR: satranç salonu (kareler oyundaki 2x2 birimlik karelerle aynı yerde)
PIECES = ["""
......##......
.....####.....
.....####.....
......##......
....######....
.....####.....
.....####.....
....######....
...########...
..##########..""", """
..##..##..##..
..##########..
..##########..
...########...
....######....
....######....
....######....
...########...
..##########..
..##########..""", """
.#...#..#...#.
.##.##..##.##.
.############.
..##########..
..##########..
...########...
....######....
...########...
..##########..
..##########..""", """
......##......
....######....
......##......
.....####.....
....######....
....##.###....
....######....
.....####.....
...########...
..##########.."""]
def vezir():
    g, R = G(1), random.Random(9)
    for cy in range(11):
        for cx in range(18):
            L = (cx + 10 - cy) % 2 == 0; b = 3 if L else 1; x0, y0 = cx * 32, cy * 32
            for y in range(32):
                for x in range(32):
                    d = min(x, y, 31 - x, 31 - y); tl = x + y < 31
                    v = 0 if d == 0 else (b + 1 if tl else max(0, b - 1)) if d == 1 else b
                    if L and d == 5: v = 2
                    if not L and abs(abs(x - 15.5) + abs(y - 15.5) - 9) < .8: v = 2
                    if noise(x0 + x, y0 + y, 9, 3) > .84 and d > 1: v = max(0, v - 1)
                    g.dot(x0 + x, y0 + y, v)
    for i, (cx, cy) in enumerate(((3, 2), (14, 2), (3, 8), (14, 8), (8, 5), (9, 4))): # oyulmuş taşlar
        if (cx + 10 - cy) % 2: cx += 1
        g.art(PIECES[i % 4], cx * 32 + 10, cy * 32 + 12, 1); g.art(PIECES[i % 4], cx * 32 + 9, cy * 32 + 11, 5)
    for x, y in ((118, 246), (400, 62), (500, 210), (250, 90)): g.cracks(x, y, R, 4, 14)
    return g
# ---------------- YARIŞÇI: pist (çizgi, boss'un tur ovaliyle aynı yerde: yarıçapın %78'i)
FLAG = [''.join('#' if (x // 6 + y // 6) % 2 == 0 else '.' for x in range(48)) for y in range(30)]
def yarisci():
    a, b = W / 2 * .78, H / 2 * .78; g = G(1)
    def dist(x, y):
        e = math.hypot(x / a, y / b) or 1e-6
        return (e - 1) * e / (math.hypot(x / a / a, y / b / b) or 1e-6)
    def f(x, y, v):
        d = dist(x, y); s = math.atan2(y / b, x / a) * (a + b) / 2
        if abs(d) < 35:
            if abs(d) >= 32.5: return 5
            if abs(d) < 1.5 and s % 36 < 18: return 4 # orta şerit
            for o, l, m in ((13, 70, 190), (17, 70, 190), (-15, -260, -120), (-19, -260, -120), (22, -60, 10)): # lastik izi
                if abs(d - o - 4 * math.sin(s / 40)) < 1.2 and l < s < m: return 1
            h = hsh(int(x + 999), int(y + 999)); return 3 if h > .965 else 1 if h < .03 else 2
        if abs(d) < 42 and abs(x) > a * .42: return 5 if s % 24 < 12 else 1 # kerb
        if d > 0: return 2 if (x - y) % 28 < 9 else 1 # kaçış alanı
        t = hsh(int(x + 999) // 3, int(y + 999) // 3, 5); return (2 if (x + y * .4) % 64 < 32 else 1) + (1 if t > .97 else 0) # orta çim
    g.each(f)
    for y in range(-34, 34, 6): # bitiş çizgisi (altta)
        for i in range(4): g.rect(CX - 12 + i * 6, CY + b + y, 6, 6, 6 if (i + (y + 34) // 6) % 2 else 1)
    for i in range(1, 4): # başlangıç kutuları
        for o in (-18, 14): x = CX - 20 - i * 26 - (8 if o > 0 else 0); g.rect(x, CY + b + o - 6 - i, 2, 14, 5); g.rect(x, CY + b + o - 6 - i, 9, 2, 5); g.rect(x, CY + b + o + 7 - i, 9, 2, 5)
    for sg in (-1, 1): # iki çapraz damalı bayrak
        for y in range(30):
            for x in range(44):
                X = CX + sg * (10 + x); Y = CY - 34 + y + int(x * .35) + round(2 * math.sin(x / 7))
                g.dot(X, Y, 4 if (x // 7 + y // 6) % 2 else 2)
        g.line([(CX + sg * 9, CY - 36), (CX - sg * 14, CY + 34)], 3, 4)
    for i in range(3): # yön okları
        for sg in (-1, 1):
            for j in range(9): g.rect(CX + sg * (40 + i * 14 + j * sg * 0) + (4 - abs(j - 4)) * -1, CY - b - 4 + j, 4, 1, 5)
    return g
# ---------------- MANTAR: yeraltı bahçesi, taş döşeme ve yosun
SHR = ["""
..####..
.######.
########
..0##0..
...##...
...##...""", """
.###.
#####
.0#0.
..#.."""]
def mantar():
    g, R, C = G(0), random.Random(12), 44; P = {}
    for j in range(-2, 11):
        for i in range(-2, 16): P[i, j] = ((i + .5 + R.uniform(-.3, .3)) * C, (j + .5 + R.uniform(-.3, .3)) * C * .9, R.choice((1, 2, 2, 2)))
    for y in range(H):
        for x in range(W):
            i, j = int(x // C), int(y // (C * .9)); c = sorted((math.hypot(x - p[0], y - p[1]), p) for u in (-1, 0, 1) for w in (-1, 0, 1) for p in [P[i + u, j + w]])
            e = c[1][0] - c[0][0]; p = c[0][1]; m = noise(x, y, 46, 7) * .7 + noise(x, y, 12, 8) * .3
            if e < 4: v = 0
            elif e < 7: v = p[2] + 1 if (x - p[0]) + (y - p[1]) < 0 else max(0, p[2] - 1)
            else: v = p[2]
            edge = min(x, y, W - 1 - x, H - 1 - y); m += max(0, .22 - edge / 260) # kenarlarda yosun çok
            if m > .62: v = 3 if hsh(x // 2, y // 2, 2) > .55 else 2
            if .60 < m <= .62: v = 1
            g.q[y][x] = v
    for _ in range(120): # ot tutamları yalnız yosunda
        x, y = R.randrange(8, W - 8), R.randrange(8, H - 8)
        if noise(x, y, 46, 7) * .7 + noise(x, y, 12, 8) * .3 + max(0, .22 - min(x, y, W - x, H - y) / 260) > .66:
            g.art("\n#...#\n.#.#.\n.###.", x, y, 4)
    for x, y in ((40, 40), (64, 52), (30, 62), (520, 44), (540, 60), (36, 300), (58, 318), (524, 296), (546, 314), (505, 322), (286, 22), (300, 330)):
        k = R.randrange(2); g.art(SHR[k], x + 1, y + 1, 0); g.art(SHR[k], x, y, 5)
    # ortada eski oyundan kalma daire taş: üstünde büyük mantar kabartması
    g.disc(CX, CY, 50, 0); g.disc(CX, CY, 48, 3, 45); g.disc(CX, CY, 44, 1); g.disc(CX, CY, 41, 2)
    for y in range(-26, 28):
        for x in range(-30, 31):
            cap = (x / 29) ** 2 + ((y + 2) / 24) ** 2 <= 1 and y < 4; stem = abs(x) < 12 + (y - 4) * .15 and 4 <= y < 25
            spot = cap and any((x - a) ** 2 + (y - b) ** 2 < r * r for a, b, r in ((5, -16, 6), (-14, -7, 7), (19, -4, 4)))
            if cap: g.dot(CX + x, CY + y, 2 if spot else 4)
            elif stem: g.dot(CX + x, CY + y, 1 if y < 7 else 2 if x > 6 else 3)
    return g
# ---------------- ÇEKİRDEK: konsolun anakartı
def cekirdek():
    g, R = G(1), random.Random(3)
    g.each(lambda x, y, v: 2 if int(x + 999) % 16 == 0 and int(y + 999) % 16 == 0 else v)
    def via(x, y): g.disc(x, y, 4, 4); g.disc(x, y, 1.6, 0)
    def trace(p, v=3): g.line(p, 2, v); via(*p[-1])
    for sg in (-1, 1):
        for i in range(-5, 6): # yanlara: yuvadan çıkar, 45 derece kırılır, düz gider
            y = i * 9; k = abs(i); s = 1 if i > 0 else -1 if i < 0 else 0
            x1 = 96 + (5 - k) * 9; d = k * 7; end = 262 - (k * 37 + (3 if sg > 0 else 0) * 11) % 90
            trace([(CX + sg * 70, CY + y), (CX + sg * x1, CY + y), (CX + sg * (x1 + d), CY + y + s * d), (CX + sg * end, CY + y + s * d)], 4 if k == 2 else 3)
        for i in range(-5, 6): # yukarı ve aşağı
            x = i * 9; k = abs(i); s = 1 if i > 0 else -1 if i < 0 else 0
            y1 = 82 + (5 - k) * 4; d = k * 4; end = 156 - (k * 23) % 40
            trace([(CX + x, CY + sg * 70), (CX + x, CY + sg * y1), (CX + x + s * d, CY + sg * (y1 + d)), (CX + x + s * d, CY + sg * max(end, y1 + d + 6))], 4 if k == 3 else 3)
    def chip(x, y, w, h):
        for i in range(4, w - 4, 8): g.rect(x + i, y - 4, 4, 4, 5); g.rect(x + i, y + h, 4, 4, 4)
        g.rect(x, y, w, h, 0); g.rect(x + 1, y + 1, w - 2, 1, 4); g.rect(x + 1, y + 1, 1, h - 2, 4); g.rect(x + 3, y + 3, w - 6, h - 6, 2); g.disc(x + 8, y + 8, 2, 0)
        for i in range(3): g.rect(x + w // 2 - 10, y + h // 2 - 4 + i * 4, 24 - i * 6, 1, 4)
    for x, y, w, h in ((44, 34, 76, 34), (456, 34, 76, 34), (44, 284, 76, 34), (456, 284, 76, 34)): chip(x, y, w, h)
    for sx in (-1, 1): # dört tüp yuvası: dört köşegende
        for sy in (-1, 1):
            x, y = CX + sx * 128, CY + sy * 112
            g.disc(x, y, 27, 0); g.disc(x, y, 25, 4, 22); g.disc(x, y, 20, 2); g.disc(x, y, 12, 5, 10); g.disc(x, y, 9, 1)
            for k in range(8): g.disc(x + 16 * math.cos(k * math.tau / 8 + .39), y + 16 * math.sin(k * math.tau / 8 + .39), 1.8, 0)
            g.line([(x - sx * 18, y - sy * 18), (CX + sx * 62, CY + sy * 46)], 4, 4)
    for x, y in ((190, 26), (206, 26), (370, 26), (386, 26), (190, 326), (206, 326), (370, 326), (386, 326)): g.disc(x, y, 6, 4); g.disc(x, y, 4, 1); g.rect(x - 3, y - 1, 6, 1, 4) # kondansatör
    def octa(x, y): return max(abs(x), abs(y), (abs(x) + abs(y)) * .72)
    def f(x, y, v): # ortada işlemci yuvası
        o = octa(x, y)
        if o < 70: return 0 if o > 68 else 5 if o > 65 else 2 if o > 58 else 0 if o > 56 else (4 if int(x + 999) % 8 < 3 and int(y + 999) % 8 < 3 and o > 30 else 1 if o > 30 else 3 if o > 27 else 0 if o > 25 else 2)
    g.each(f)
    return g
# ---------------- Duvarlar: d = iç kenardan uzaklık (0..15), s = kenar boyunca
def wall(side, corner):
    w, h = W + 2 * B, H + 2 * B; q = [['.'] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            dx, dy = max(B - 1 - x, x - (w - B), -1), max(B - 1 - y, y - (h - B), -1)
            if dx < 0 and dy < 0: continue
            if dx >= 0 and dy >= 0: q[y][x] = corner(dx, dy)
            else:
                n = W if dy >= 0 else H; s = (x if dy >= 0 else y) - B; d = max(dx, dy)
                q[y][x] = 'W' if d == 0 else 'L' if d == 1 else side(d, min(s, n - 1 - s), y < B) # ortadan aynalı: köşeler eş
    return q
def w_dev(d, s, top): # üç sıra ip, arada direkler
    if s % 96 in range(44, 52): return '#' if s % 96 in (44, 51) else 'L' if s % 96 == 45 else 'G' if d % 4 else 'S'
    for r in (4, 8, 12):
        if d == r: return 'G' if s % 8 < 6 else 'M'
        if d == r + 1: return 'D' if s % 8 < 6 else 'S'
    return '#'
def c_pad(u, v): # köşe minderi
    r = max(u, v)
    return 'W' if u == 0 and v == 0 else 'L' if r < 2 and min(u, v) < 2 else '#' if min(u, v) in (2,) or r == 15 else 'G' if (u + v) % 8 < 4 else 'D'
def w_kale(d, s, top): # mazgal: dış kenarda dişler, içeride tuğla
    if d > 9: return ('#' if s % 24 in (0, 15) or d == 15 else 'L' if d == 10 and False else 'M' if s % 24 < 15 else 'K') if s % 24 < 16 else 'K'
    if d in (2, 9): return '#'
    if d in (5, 6) and d == 5: return '#'
    o = 0 if d < 5 else 6
    if (s + o) % 12 == 0: return '#'
    return 'G' if d in (3, 6) else 'M'
def c_kale(u, v):
    r = math.hypot(u - 7.5, v - 7.5); return 'W' if u == 0 and v == 0 else '#' if r > 7.6 else 'L' if r > 6.4 else 'M' if r > 4 else '#' if r > 3 else 'G'
def w_pist(d, s, top): # lastik bariyeri
    if d < 4: return '#' if d == 2 else ('G' if s % 24 < 12 else 'S')
    r = math.hypot(s % 12 - 5.5, d - 9.5); lit = s // 12 % 4 < 2
    return '#' if r > 5.8 else ('G' if lit else 'D') if r > 4.4 else ('M' if lit else 'S') if r > 2.6 else '#' if r > 1.6 else 'K'
def c_pist(u, v):
    r = math.hypot(u - 8, v - 8); return 'W' if u == 0 and v == 0 else '#' if r > 7.2 else 'L' if r > 5.6 else 'M' if r > 3.4 else '#' if r > 2 else 'K'
def w_bahce(d, s, top): # tuğla blok, iç kenarında sarkan yosun
    m = 3 + int(noise(s, 3, 5, 4) * 6)
    if d < m: return 'G' if hsh(s // 2, d // 2, 6) > .5 else 'M'
    if d == m: return '#'
    if d == 15 or d == 9: return '#'
    if (s + (8 if d > 9 else 0)) % 16 == 0: return '#'
    return 'M' if d in (10, 4) else 'D' if (s + d) % 7 else 'S'
def c_bahce(u, v):
    r = math.hypot(u - 8, v - 8); return 'W' if u == 0 and v == 0 else '#' if r > 7.4 else ('L' if math.hypot(u - 6, v - 6) < 2.3 or math.hypot(u - 11, v - 9) < 1.6 else 'M') if r < 6.6 else 'G'
def w_kart(d, s, top): # kart kenarı: temas parmakları
    if d == 2: return '#'
    if d < 11: return '#' if s % 8 in (0, 7) else 'L' if s % 8 == 1 else 'G' if d < 8 else 'M'
    if d == 11: return '#'
    return 'S' if (s // 4 + d // 2) % 6 else 'M'
def c_kart(u, v):
    r = math.hypot(u - 7.5, v - 7.5); return 'W' if u == 0 and v == 0 else 'S' if r > 6.5 else 'L' if r > 4.8 else '#' if abs(u - v) < 2 or r > 4 else 'G'
ROOMS = [('Dev', dev, w_dev, c_pad, 'F4303C'), ('Vezir', vezir, w_kale, c_kale, '2C6FF5'), ('Yarisci', yarisci, w_pist, c_pist, 'F5C430'), ('Mantar', mantar, w_bahce, c_bahce, '2FE36B'), ('Cekirdek', cekirdek, w_kart, c_kart, 'F4303C')]
if __name__ == '__main__':
    for n, f, a, c, col in ROOMS:
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        g = f().q; w = wall(a, c); T = (0, 0, 0, 0)
        png(f'{OUT}/BossRoom{n}_Floor.png', W + 32, H + 32, [[FC[g[y - B][x - B]] if B <= x < W + B and B <= y < H + B else T for x in range(W + 32)] for y in range(H + 32)])
        png(f'{OUT}/BossRoom{n}_Wall.png', W + 32, H + 32, [[T if p == '.' else WC[p] for p in r] for r in w])
        t = rgb(col); mix = lambda p, k: tuple(int(p[i] * ((1 - k) + k * t[i] / 255)) for i in range(3)) + (255,)
        png(f'{OUT}/on_{n}.png', W + 32, H + 32, [[mix(WC[w[y][x]], .8) if w[y][x] != '.' else mix(FC[g[y - B][x - B]], .3) for x in range(W + 32)] for y in range(H + 32)])
        print(n)
