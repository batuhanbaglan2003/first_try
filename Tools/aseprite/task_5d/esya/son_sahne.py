# 13. paketin taslakları: son sahne (SENARYO 12) ve renkli kaseti odaya taşıyıp elle takma (GDD 12.0).
# python Tools/aseprite/task_5d/esya/son_sahne.py <geçici klasör> <zemin klasörü> → docs/mockups/5d/final/
# Zeminler HomeNight'tan alınmış 384x240 görüntüler (p_*.png), yazılar m5x7 ile yz/*.png
import math, os, pickle, random, sys
ANA = __name__ == '__main__'; TMP, SRC = sys.argv[1:3] if ANA else ('', ''); OUT = 'docs/mockups/5d/final/'; os.makedirs(OUT, exist_ok=True)
from sahne_ortak import sheet, big
from donus import load
from maskot import X
import pilot as PL, kaset, tv2
from tv2 import C
FW, FH = 256, 160; INK, EDGE, LIGHT = X('151A2B'), X('8E96B8'), X('F0EBDC'); DARK = X('17131E'); rnd = random.Random(7)
kaset.KC['d'] = ('6A6258', '948A7A', 'B4AA98') # tozlu kaset
kaset.IC['d'] = '............ ...aaa...... ..aaaaa.aa. .aaaaaaaaaa ....##...... ....bb...... ...cbbc..... ....bb...... ............' # kaymış baskı: bulut ve pilot
rd = lambda p: load(p, 1)
T = {k: [(x, y) for y, r in enumerate(rd(f'{SRC}/yz/{k}.png')) for x, v in enumerate(r) if v[0] > 128] for k in ('yemek', 'anne', 'buldum', 'al', 'tak', 'otur', 'l1', 'l2', 'l3', 'l4', 'l5', 'l6', 'son')} if ANA else {}
bay = lambda x, y: (((x & 1) << 1 | (x ^ y) & 1) * 4 + (((x >> 1) & 1) << 1 | ((x ^ y) >> 1) & 1)) / 16
def dot(px, x, y, c, a=1):
    x, y = int(x), int(y)
    if 0 <= y < len(px) and 0 <= x < len(px[0]): px[y][x] = tuple(int(p + (q - p) * a) for p, q in zip(px[y][x], c))
def rect(px, x, y, w, h, c, a=1): [dot(px, x + i, y + j, c, a) for j in range(h) for i in range(w)]
def write(px, k, x, y, c=LIGHT, a=1): b0 = min(b for _, b in T[k]); [dot(px, x + i, y + j - b0, c, a) for i, j in T[k]]
def wid(k): return max(x for x, _ in T[k]) + 1
def balloon(px, k, x, head, left=0): # ucu x, head'de
    w, h = wid(k) + 13, 17; x0 = int(x - w // 2 + left); y0 = head - h - 4
    for j in range(h):
        for i in range(w):
            if (i in (0, w - 1)) and (j in (0, h - 1)): continue
            dot(px, x0 + i, y0 + j, EDGE if i in (0, w - 1) or j in (0, h - 1) else INK)
    for i in range(4): [dot(px, x + u, y0 + h - 1 + i, EDGE if abs(u) == 3 - i else INK) for u in range(-3 + i, 4 - i)]
    write(px, k, x0 + 7, y0 + 5)
def halo(px, x, y, rx, ry, col, a): # ışık: altındakini aydınlatır, sis yapmaz
    k = X(col)
    for j in range(int(y - ry), int(y + ry) + 1):
        for i in range(int(x - rx), int(x + rx) + 1):
            d = math.hypot((i - x) / rx, (j - y) / ry)
            if d < 1 and 0 <= j < len(px) and 0 <= i < len(px[0]):
                t = (1 - d) * 7; s = a * (int(t) + (1 if t % 1 > bay(i, j) else 0)) / 7; p = px[j][i]; px[j][i] = tuple(min(255, int(v * (1 + 1.5 * s * q / 255) + q * s * .16)) for v, q in zip(p, k))
def shade(px, x, y, r=7): [dot(px, x + i, y + j, (0, 0, 0), .38) for j in range(-2, 3) for i in range(-r, r + 1) if (i / r) ** 2 + (j / 2.4) ** 2 < 1]
def spr(px, d, x, base, f=(1, 1, 1), flip=False): # ortası x'te, ayağı base'de
    w = max(i for i, _ in d) + 1; h = max(j for _, j in d) + 1
    for (i, j), v in d.items(): dot(px, x - w // 2 + ((w - 1 - i) if flip else i), base - h + 1 + j, tuple(min(255, t * q) for t, q in zip(v, f)))
def pil(px, g, x, base, f=(1, 1, 1), flip=False):
    shade(px, x, base, 10)
    for (i, j), ch in PL.fringe(g).items(): dot(px, x - 20 + ((39 - i) if flip else i), base - PL.G0 + j, tuple(min(255, t * q) for t, q in zip(PL.PF[ch], f)), .55 if ch in '12' else 1)
def tape(px, x, y, k, f=1): # küçük kaset, sol üstü x,y
    tv2.W, tv2.H = 40, 40; c = C(); kaset.small(c, 4, 4, k, 10); [dot(px, x + i - 4, y + j - 4, tuple(min(255, t * f) for t in v)) for (i, j), v in c.d.items()]
def bigtape(px, x, y, k): tv2.W, tv2.H = 40, 40; c = C(); kaset.large(c, 4, 4, k); [dot(px, x + i - 4, y + j - 4, v) for (i, j), v in c.d.items()]
def arrow(px, x, y):
    for j, n in enumerate((9, 9, 7, 5, 3, 1)): [dot(px, x + i, y + j, DARK if abs(i) > n // 2 or j == 0 else X('F8F4E8')) for i in range(-(n // 2) - 1, n // 2 + 2)]
def crop(px, x, y): return [(r[x:x + FW] + [(0, 0, 0)] * FW)[:FW] for r in (px[y:y + FH] + [[(0, 0, 0)] * FW] * FH)[:FH]]
W_, K_, SITK = sheet('HomeWalkWhite', 1), sheet('HomeWalk', 1), sheet('HomeSit', 1) # 0-5 yan (sağa), 6-9 ön, 10-13 arka
cp = lambda p: [list(r) for r in p]
P = {n: rd(f'{SRC}/p_{n}.png') for n in ('oda', 'bos', 'kablo', 'gece', 'gecetv', 'tv4', 'kapi', 'kapi0', 'kirmizi')} if ANA else {}
SKY = [X(k) for k in ('36486C', '4A5E84', '6C7A98', '9A9298', 'C4A08A', 'E0AA78', 'F0C084', 'F8D698')]
# ---- 1: kapı açık
def exit_(px): # kanatlar içeri açılmış, arkasında akşam sokağı
    x0, x1, y0, y1 = 184, 230, 5, 64
    for y in range(y0, y1):
        for x in range(x0, x1):
            t = min(6.99, (y - y0) / 34 * 7); n = int(t); c = SKY[n + (1 if t - n > bay(x, y) else 0)]
            if y > 38: c = X('4E7A4C') if y % 5 or (x * 7 + y) % 3 else X('6E9458') # çimen
            hx = 33 + round(2 * math.sin(x * .7) + 2 * math.sin(x * .31))
            if hx <= y <= 39: c = X('2E4A48') if (x * 3 + y * 5) % 7 else X('46685A')
            m = 207 + 0; half = 5 + (y - 39) * .42
            if y > 39 and abs(x - m) < half: c = X('B4A898') if (y - 40) % 6 and (x + ((y - 40) // 6) * 5) % 9 else X('847A78')
            px[y][x] = c
    for x in range(x0 + 5, x1 - 5): px[37][x] = px[42][x] = X('EDE8DC') if abs(x - 207) > 6 else px[37][x]
    for x in range(x0 + 6, x1 - 6, 4):
        if abs(x - 207) > 6: rect(px, x, 34, 2, 11, X('DCD8D0'))
    for s in (0, 1): # açık kanat: dar ve koyu, kenarında ışık
        a = x0 if s == 0 else x1 - 9
        rect(px, a, y0, 9, y1 - y0, X('2A2238')); rect(px, a + 1, y0 + 1, 7, y1 - y0 - 1, X('3E3454'))
        for v, h in ((4, 13), (21, 17), (43, 12)): rect(px, a + 2, y0 + v, 5, h, X('2E2644'))
        rect(px, a + (8 if s == 0 else 0), y0, 1, y1 - y0, X('FFD9A0'))
def light_floor(px): # kapıdan içeri düşen akşam ışığı
    for y in range(64, 150):
        w = 23 + (y - 64) * .62; k = (1 - (y - 64) / 92)
        for x in range(int(207 - w), int(207 + w) + 1):
            e = min(1, (w - abs(x - 207)) / 9); s = k * e; s = (int(s * 6) + (1 if s * 6 % 1 > bay(x, y) else 0)) / 6; p = px[y][x]
            px[y][x] = tuple(min(255, int(v * (1 + s * q) + z * s)) for v, q, z in zip(p, (2.0, 1.35, .7), (54, 34, 12)))
    halo(px, 207, 40, 78, 62, 'FFC890', .42)
def f1():
    px = cp(P['kapi']); light_floor(px); exit_(px)
    shade(px, 207, 72); spr(px, W_[1], 207, 72, (1, .95, .86)) # eşikte dönüp geri bakar
    pil(px, PL.front(), 254, 118, (.92, .84, .80)); return crop(px, 79, 0)
# ---- 2-3: ev önü
def street():
    f = TMP + '/sokak_acik.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    old = sys.argv; import sokak as S; d = S.door; S.door = lambda c, op=0: d(c, 3); S.E.LAMPS = S.E.LAMPS + [(S.OX + 200, 150, 46, 40, (.7, .42, .14))]
    px = S.lit(S.scene()); px = [r[620:920] for r in px]; pickle.dump(px, open(f, 'wb')); return px
ST = street() if ANA else None; GX, GY = 760 - 620, None # kapının ortası
def f2(): px = cp(ST); shade(px, GX, DOORY + 22); spr(px, K_[7], GX, DOORY + 22, (.98, .92, .88)); balloon(px, 'yemek', GX + 8, DOORY - 40, 34); return crop(px, GX - 128, OYS)
def f3(): px = cp(ST); shade(px, GX, DOORY + 9); spr(px, K_[10], GX, DOORY + 9, (1, .94, .86)); balloon(px, 'anne', GX - 6, DOORY - 18, -24); return crop(px, GX - 128, OYS)
import ev_onu as EO; DOORY, OYS = EO.DB + EO.UP, max(0, EO.DB + EO.UP - 112)
# ---- 4: gece odası (gerçek ev)
def f4():
    px = cp(P['gece']); halo(px, 153, 62, 34, 28, 'FFD9A0', .5)
    shade(px, 146, 134); spr(px, K_[7], 146, 134, (.86, .80, .82)); halo(px, 146, 96, 30, 26, 'FFE2B0', .45); bigtape(px, 133, 82, 'd') # kutudan çıkan kaset
    for x, y in ((129, 86), (163, 82), (127, 98), (165, 100), (139, 78), (156, 77), (150, 74)): dot(px, x, y, X('E8DCC0'), .85) # toz
    return crop(px, 40, 6)
# ---- 5-7: televizyon yakından. ekran 128..255 x 42..143
SX0, SX1, SY0, SY1 = 129, 254, 43, 142
def glass(f, tint_): # f(x, y) → renk; ekranı doldurur, odaya ışık vurur
    px = cp(P['tv4']); g = X(tint_)
    for y in range(240):
        for x in range(384):
            if SX0 <= x <= SX1 and SY0 <= y <= SY1: continue
            d = math.hypot((x - 192) / 210, (y - 100) / 150); t = max(0, 1 - d) * 9; s = (int(t) + (1 if t % 1 > bay(x // 4, y // 4) else 0)) / 9; px[y][x] = tuple(min(255, int(v * (1 + s * 1.1 * q / 255))) for v, q in zip(px[y][x], g))
    w, h = SX1 - SX0 + 1, SY1 - SY0 + 1; sc = [[f(x, y) for x in range(w)] for y in range(h)]; return px, sc
def seal(px, sc): # taramalar ve yuvarlak köşeler
    w, h = len(sc[0]), len(sc)
    for y in range(h):
        for x in range(w):
            u, v = min(x, w - 1 - x), min(y, h - 1 - y)
            if u < 6 and v < 6 and (6 - u) ** 2 + (6 - v) ** 2 > 38: continue
            q = .88 if y % 2 else 1.03; d = 1 - .22 * max(0, math.hypot((x - w / 2) / w * 1.7, (y - h / 2) / h * 1.7) - .7); px[SY0 + y][SX0 + x] = tuple(min(255, int(t * q * d)) for t in sc[y][x])
    return px
def f5():
    px, sc = glass(lambda x, y: X('1A2242'), '9AB0F0'); w = len(sc[0])
    for n, k in enumerate(('l2', 'l3', 'l4', 'l5', 'l6')):
        y = 13 + n * 16
        if k == 'l5': rect(sc, 10, y - 4, w - 26, 15, X('E8DDB8')); write(sc, k, 17, y, X('1A2242'))
        else: write(sc, k, 17, y, X('8A96BE'), 1 if n not in (0, 4) else .55)
    rect(sc, w - 11, 9, 3, 80, X('303A64')); rect(sc, w - 11, 84, 3, 5, X('C8CEE4')) # liste çok uzun: çubuk en dipte
    return crop(seal(px, sc), 64, 12)
CLOUD = [(-30, 6, 10, 7), (-19, 1, 12, 11), (-5, -7, 14, 13), (11, -3, 13, 12), (24, 3, 11, 9), (34, 7, 8, 6), (0, 6, 26, 8)]
def sky(x, y): # akşam göğü, arkada büyük bulut, önde tepe
    t = min(4.99, y / 78 * 5); K = [X(k) for k in ('24305A', '33457A', '4C6292', '7486A4', 'A49EA0', 'C8AC98')]; n = int(t); c = K[n + (1 if t - n > bay(x, y) else 0)]
    a, b = x - 63, y - 32; q = [(u, v, rx, ry) for u, v, rx, ry in CLOUD if ((a - u) / rx) ** 2 + ((b - v) / ry) ** 2 < 1]
    if q and b < 12:
        u, v, rx, ry = min(q, key=lambda k: k[1] + (0 if k is not CLOUD[-1] else 99)); l = -(b - v) / ry * .75 - (a - u) / rx * .45 # ışık sol üstten
        if b > 7: l -= .5
        l += (bay(x, y) - .5) * .3; c = X('FAF3E6') if l > .32 else X('E2DEE2') if l > -.15 else X('BFC2D2') if l > -.7 else X('9CA3BE')
    h = 80 + round(((x - 63) / 63) ** 2 * 7)
    if y >= h: c = X('8AA872') if y == h else X('5E8058') if y < h + 4 and (x * 5 + y * 3) % 4 else X('3E5E50') if (x // 6 + y // 5) % 2 else X('365448')
    for sx, sy in ((11, 9), (27, 20), (104, 8), (115, 24), (88, 14)):
        if (x, y) == (sx, sy): c = X('E8EAF4')
    return c
def wave(up): # el sallar: sağ kol havada, iki açı
    g = PL.front(mouth=1); [g.pop((PL.OX + x, PL.OY + y), None) for y in range(16, 26) for x in range(18, 25)]
    for y in range(18, 26): g[PL.OX + 17, PL.OY + y] = '#'
    for y in range(20, 26): g[PL.OX + 18, PL.OY + y] = 'c' if y < 24 else 'C'; g[PL.OX + 19, PL.OY + y] = '#'
    s = 3 if up else 0; a = PL.rim(['..tt', '.ttu', 'ttu.', 'tu..'] if up else ['.tt', '.tu', 'ttu', 'tu.'], 18, 14)
    return {**g, **a, **PL.rim(['.ww.w', 'wMwww', 'wwwwW', '.wWW.'], 19 + s, 9 + (1 if up else 0))}
def tvpil(g, line=None):
    px, sc = glass(sky, 'C8C4D8'); pil(sc, g, 63, 84); seal(px, sc)
    if line: # çocuk ekranın önünde, sözü başının üstünde
        halo(px, 192, 160, 60, 30, 'C8D0F0', .3)
    return px
RENK = {X(a): X(b) for a, b in dict(F2F2F5='F2BC92', C6C9DA='D2946E', **{'4A5070': '6E452C', '6B7194': '94603C', '343853': '4A2C1E', '9297B4': 'B87C5C', '3A3F66': '4A2C1E'}, E8A0A8='E08A78').items()} # gerçek evdeki renkli çocuk
def talkbox(px, k): # alttaki konuşma kutusu, sağda çocuğun yüzü
    x0, y0, w, h = 14, 119, 228, 34
    for y in range(h):
        for x in range(w):
            if x in (0, w - 1) and y in (0, h - 1): continue
            dot(px, x0 + x, y0 + y, EDGE if x in (0, w - 1) or y in (0, h - 1) else INK)
    write(px, k, x0 + 12, y0 + 12); face = {q: RENK.get(v, v) for q, v in sheet('HomeCocukYuz', 1)[12].items()}; fw = max(i for i, _ in face) + 1; fh = max(j for _, j in face) + 1
    [dot(px, x0 + w - 3 - fw + i, y0 + (h - fh) // 2 + j, v) for (i, j), v in face.items()]
def f6(): return crop(tvpil(PL.back(0)), 64, 12)
def f7(): px = crop(tvpil(PL.front()), 64, 12); talkbox(px, 'buldum'); return px
def f7b(): return crop(tvpil(wave(1)), 64, 12)
def f8(): # oda, geri çekilen kamera: çocuk minderde, televizyonda pilot
    px = cp(P['gece']); a, b, w, h = 176, 46, 32, 25
    halo(px, 192, 84, 104, 78, 'C0CCF0', .8)
    for y in range(h):
        for x in range(w):
            u, v = min(x, w - 1 - x), min(y, h - 1 - y)
            if u + v < 2: continue
            c = sky(int(x * 126 / w), int(y * 100 / h)); px[b + y][a + x] = c
    # küçük pilot: baş, gövde, pelerin, havada el
    for j, r in enumerate(('..hhh...', '.hGGGh..', '.hssshw.', '..sss.w.', 'cTTTTt..', 'cTTTT...', '.p..p...')):
        for i, ch in enumerate(r):
            if ch != '.': dot(px, a + 12 + i, b + 13 + j, PL.P[ch])
    tape(px, 224, 63, 'd'); rect(px, 223, 71, 12, 1, X('736D62'))
    spr(px, SITK[0], 191, 137, (.92, .90, 1)); return crop(px, 64, 6)
def grid(fr, n, gap=6):
    bg = (18, 16, 24); out = [[bg] * ((FW + gap) * n + gap)] * gap
    for a in range(0, len(fr), n):
        g = fr[a:a + n]; out = out + [sum(([bg] * gap + f[y] for f in g), []) + [bg] * (gap + (n - len(g)) * (FW + gap)) for y in range(FH)] + [[bg] * ((FW + gap) * n + gap)] * gap
    return out
# ---- kaseti taşıma
R1, R2 = 'FF5058', 'r'
def hold(px, x, base, fr, dx, dy, f=(1, 1, 1), flip=False, behind=False): # kaset göğüs hizasında, çevresi kendi renginde aydınlık
    halo(px, x + dx, base - 6, 42, 27, R1, .55); shade(px, x, base)
    if behind: tape(px, x - 5 + dx, base - 14 + dy, R2, 1.05)
    spr(px, W_[fr], x, base, f, flip)
    if not behind: # iki elle tutar
        tape(px, x - 5 + dx, base - 11 + dy, R2, 1.1); [rect(px, x + dx + s, base - 7 + dy, 2, 3, X('E8ECF8')) for s in (-6, 4)]
def k1(): px = cp(P['kirmizi']); hold(px, 92, 134, 7, 0, 0); return crop(px, 40, 14)
def k2(): px = cp(P['kapi0']); hold(px, 150, 118, 0, -8, -1, flip=True); return crop(px, 0, 0)
def k3(): px = cp(P['oda']); halo(px, 229, 74, 26, 20, 'FFF0C8', .6); hold(px, 229, 114, 10, 7, 0, behind=True); arrow(px, 229, 53); key(px, 'tak', 229, 34); return crop(px, 78, 8)
def key(px, k, x, y): w = wid(k) + 12; rect(px, x - w // 2, y, w, 14, EDGE); rect(px, x - w // 2 + 1, y + 1, w - 2, 12, INK); write(px, k, x - w // 2 + 6, y + 3)
def k4(): # gri kaset kutusuna döner
    px = cp(P['bos']); hold(px, 229, 112, 10, 7, 0, behind=True)
    for t in range(1, 6): q = t / 6; halo(px, 228 - 72 * q, 62 - 34 * math.sin(q * math.pi), 4, 4, 'E8E4FF', .5)
    halo(px, 172, 36, 12, 12, 'E8E4FF', .6); tape(px, 167, 32, 'o', 1.1); return crop(px, 78, 8)
def redscreen(px, a=1):
    for y in range(47, 72):
        for x in range(177, 208): v = rnd.choice((50, 110, 180, 235)); dot(px, x, y, (v, v * .34, v * .36), a)
def k5(): # yerine oturur: kıvılcım, kablo boyunca akan ışık, kırmızı karıncalanma
    px = cp(P['kablo']); tape(px, 224, 63, 'r', 1.15); rect(px, 223, 71, 12, 1, X('736D62')); redscreen(px); halo(px, 192, 76, 96, 70, R1, .5); halo(px, 229, 66, 24, 22, 'FF8A80', .9)
    for a in range(8): [dot(px, 229 + math.cos(a * .785 + .3) * r, 66 + math.sin(a * .785 + .3) * r * .9, X('FFF0D8') if r < 14 else X('FF7A78')) for r in (12, 13, 16)]
    red = [(x, y) for y in range(90, 230) for x in range(170, 280) if px[y][x][0] > 110 and px[y][x][0] > px[y][x][1] * 1.75 and px[y][x][0] > px[y][x][2] * 1.45 and (x > 254 or y > 160) and not (205 < x < 235 and y > 180)]
    for x, y in red: px[y][x] = X('FF6A6A') if (x + y) % 9 else X('FFE8D8')
    for x, y in red[::9]: halo(px, x, y, 7, 6, R1, .3)
    shade(px, 218, 116); spr(px, W_[11], 218, 116, (1, .86, .88)); return crop(px, 78, 20)
def k6(): # seçim ekranında kırmızı kasetin kilidi açılmış
    px = cp(P['kablo']); tape(px, 224, 63, 'r'); rect(px, 223, 71, 12, 1, X('736D62')); rect(px, 177, 47, 31, 25, X('2A1420'))
    for y in range(47, 72):
        for x in range(177, 208): d = math.hypot((x - 192) / 20, (y - 58) / 15); dot(px, x, y, X('8E2C38'), max(0, .75 - .6 * d))
    tape(px, 187, 53, 'r', 1.2); halo(px, 192, 78, 90, 62, R1, .34); halo(px, 191, 131, 22, 12, 'FFF0C8', .6)
    arrow(px, 191, 112); shade(px, 222, 140); spr(px, W_[1], 222, 140, (1, .9, .92), True); return crop(px, 78, 8)
if __name__ == '__main__':
    A = [f() for f in (f1, f2, f3, f4, f5, f6, f7, f7b, f8)]; big(grid(A, 3), OUT + 'son_sahne.png', 3)
    B = [f() for f in (k1, k2, k3, k4, k5, k6)]; big(grid(B, 3), OUT + 'kaset_tasima.png', 3)
