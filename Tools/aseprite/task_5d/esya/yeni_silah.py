# 7. paketin taslakları: dolan top, seken disk, elektrik küresi, yapışkan bomba.
# python Tools/aseprite/task_5d/esya/yeni_silah.py <geçici klasör> <oda png klasörü> → docs/mockups/5d/silah/
import math, os, random, sys
import menuler as M
from menuler import C, X, mix, O, CREAM, HUE, tone, trim, sheet, dim, save
from sahne_ortak import gif
D = 'docs/mockups/5d/silah/'; os.makedirs(D, exist_ok=True)
SH = dict(W='F2F2F4', L='C8CCDA', M='8A8EA8', D='4C5074')
def cizim(rows): # satırlardan parça, dışına koyu çizgi
    d = {(i, j): X(SH[v]) for j, r in enumerate(rows) for i, v in enumerate(r) if v in SH}; o = {(x + a, y + b) for x, y in d for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(d); return trim({**{q: (22, 18, 28) for q in o}, **d})
SILAH = {
 'r': (['..WWWLL...WWL.', '.WLLLLLLLWL.LM', '.LLMMMMMMLM..M', '.MMMMDDDMM..MD', '.LM......MMMD.', '.MD...........'],
       ['.WWWWWWWWWWWL.', '.LLDDDDDDDLLLL', '.LLDWWWLMDLLLM', '.LMMMMMMMMMMMD', '.LM......MMMD.', '.MD...........']),
 'b': (['....WWWWWW....', '.WWWLLLLLLWWW.', '.LLDDDDDDDDLLL', '.LMMMMMMMMMMMD', '.LM...MMM.....', '.MD...........'],
       ['........WWWL..', '.WWLLLLWL..LM.', '.LLLLLLL.WL.M.', '.LMMMMML.LM.M.', '.LM....MM..MD.', '.MD.....MMMD..']),
 'y': (['.......WWWWLL.', '.WWLLLWL......', '.LLLLLL..WWL..', '.LMMMMM..LLM..', '.LM..MMM......', '.MD....MMMMDD.'],
       ['....WWWWWW....', '.WWLLDLDLDL...', '.LLLLDLDLDLWWL', '.LMMMDMDMDMLLM', '.LM..MMMMMM...', '.MD...........']),
 'g': (['...WWLL.......', '..WL..LM.WWL..', '.WLLLLLLLLL.LM', '.LLMMMMMMMM.MM', '.LM.MMM..MMD..', '.MD...........'],
       ['.WWWWLLLLL....', '.LLLLLLLLLWWL.', '.LLDDDDLLWLLLM', '.LMMMMMMMLLMMM', '.LM.......MMD.', '.MD...........'])}
SILAH = {k: [cizim(v) for v in p] for k, p in SILAH.items()}
# ---- mermiler: ortası (0, 0)
def top(r, t=0): # dolan top: tam yuvarlak, içinde dönen kor, dolunca kenarında alev dilleri
    d = {}; R = int(r) + 4
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            m = math.hypot(x, y); a = math.atan2(y, x); dil = r > 6 and 1.9 * max(0, math.sin(a * 5 - t * 16)) * max(0, math.sin(a * 2 + t * 5) * .5 + .6)
            if m <= r: s = math.hypot(x + r * .22, y + r * .22) / r; kor = r > 4 and m > r * .45 and math.sin(a * 3 + m * .8 - t * 14) > .5; d[x, y] = X('F2F2F4' if s < .42 or kor and s < .8 else 'C8CCDA' if s < .8 else '8A8EA8')
            elif m <= r + dil: d[x, y] = X('C8CCDA')
            elif m <= r + dil + 1: d[x, y] = (22, 18, 28)
    return d
def disk(t): # direksiyon gibi disk: parlak kenar, üç kol, küçük göbek
    d = {}; a = t * 14
    for y in range(-7, 8):
        for x in range(-7, 8):
            m = math.hypot(x, y); kol = m < 1.9 or any(abs(x * math.sin(w) - y * math.cos(w)) < .95 and x * math.cos(w) + y * math.sin(w) > 0 for w in (a, a + 2.094, a + 4.189))
            if m <= 5.8: d[x, y] = X('F2F2F4' if x + y < 3 else 'C8CCDA') if m > 4.3 else X('8A8EA8') if kol else (22, 18, 28)
            elif m <= 6.8: d[x, y] = (22, 18, 28)
    return d
def kure(t):
    d = {}; r = random.Random(int(t * 15))
    for y in range(-8, 9):
        for x in range(-8, 9):
            m = math.hypot(x, y)
            if m <= 3.4: d[x, y] = X('F2F2F4')
            elif m <= 5: d[x, y] = X('C8CCDA')
            elif 6 <= m <= 7.2 and math.sin(math.atan2(y, x) * 3 + t * 8) > -.2: d[x, y] = X('8A8EA8')
    for _ in range(4): # içinde kıvılcım
        a = r.uniform(0, 6.28); [d.__setitem__((round(math.cos(a + (q % 2) * .35) * q), round(math.sin(a + (q % 2) * .35) * q)), X('F2F2F4')) for q in range(4, 9)]
    return d
def bomba(blink, goo=1): # yapışkan bomba: yuvarlak gövde, altında yayılan yapışkan; lamba lamba() ile ayrı çizilir
    d = {}
    for y in range(-6, 7):
        for x in range(-7, 8):
            m = math.hypot(x, y); q = goo and 2 <= y <= 4 and abs(x) <= (4.5, 6.2, 5.2)[y - 2]
            if q: d[x, y] = X('C8CCDA' if y == 2 or (x + y) % 5 == 0 else '8A8EA8')
            elif m <= 4.4: s = math.hypot(x + 1.3, y + 1.5); d[x, y] = X('F2F2F4' if s < 1.5 else 'C8CCDA' if s < 3.2 else '8A8EA8' if s < 5 else '4C5074')
    for x, y in [(x + a, y + b) for x, y in d for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + a, y + b) not in d]: d[x, y] = (22, 18, 28)
    return d
def led(c, x, y, on): x, y = round(x), round(y); c.r(x - 2, y - 7, 5, 4, O); c.r(x - 1, y - 6, 3, 2, 'FF4A4A' if on else '6A1E28'); on and c.p(x - 1, y - 6, 'FFFFFF') # tepede küçük kırmızı lamba
# ---- arena
W, H = 208, 112; FA, FB = sheet('FloorA', 16)[0], sheet('FloorB', 16)[0]; COCUK = sheet('Player', 16)[4]; KOS = [sheet('Runner', 24)[i] for i in range(4)]
HIT = {k: sheet(n, 48) for k, n in (('bomb', 'HitBomb'), ('arc', 'HitLightning'), ('triple', 'HitTriple'))}
DUV = 'A8DCF8'; blok = (112, 40, 32, 28)
def zemin(bloklar):
    c = C(W, H, '0E1018')
    for y in range(H):
        for x in range(W): f = FA if (x // 32 + y // 32) % 2 == 0 else FB; v = f.get((x % 16, y % 16)); v and c.p(x, y, v)
    def duvar(x, y, w, h):
        c.r(x, y, w, h, '18283E'); c.fr(x, y, w, h, DUV); c.fr(x + 1, y + 1, w - 2, h - 2, mix(DUV, '18283E', .55)); c.r(x, y + h, w, 3, '101C30'); c.r(x, y + h + 2, w, 1, '3E78A8')
    duvar(-4, -4, W + 8, 14); duvar(-4, H - 9, W + 8, 14); [duvar(*b) for b in bloklar]; return c
def isik(c, cx, cy, r, k, a): # yumuşak ışık
    k = X(k)
    for y in range(max(0, int(cy - r)), min(c.h, int(cy + r) + 1)):
        for x in range(max(0, int(cx - r)), min(c.w, int(cx + r) + 1)):
            f = a * max(0, 1 - math.hypot(x - cx, y - cy) / r) ** 1.5; c.a[y][x] = tuple(min(255, int(p + q * f)) for p, q in zip(c.a[y][x], k))
def koy(c, d, x, y, k=None): f = tone(HUE[k]) if k else (lambda v: v); [c.p(round(x) + i, round(y) + j, f(v)) for (i, j), v in d.items()]
def parlak(c, d, x, y, k): h = X(HUE[k]); [c.p(round(x) + i, round(y) + j, O if sum(v) < 75 else mix(h, 'FFFFFF', .85) if sum(v) > 690 else mix(h, 'FFFFFF', .25) if sum(v) > 580 else h if sum(v) > 350 else mix(h, '000000', .45)) for (i, j), v in d.items()]
def cocuk(c, x, y, k, g=0, kick=0): c.sh(x - 6, y + 11, 12, 2, .5); koy(c, {(a - 7, b - 12): v for (a, b), v in COCUK.items()}, x, y); koy(c, {(a, b - 4): v for (a, b), v in SILAH[k][g].items()}, x + 3 - kick, y + 4, k)
def dusman(c, x, y, k, t, flash=0): c.sh(int(x) - 7, int(y) + 11, 15, 2, .5); d = {(a - 11, b - 12): v for (a, b), v in KOS[int(t * 8) % 4].items()}; koy(c, {q: (255, 255, 255) if flash and sum(v) > 75 else v for q, v in d.items()}, x, y, k)
def patlama(c, x, y, t, k): # üst üste açılan üç patlama
    for a, b, g in ((0, 0, 0), (11, -8, .04), (-10, 7, .07), (7, 11, .1)): vur(c, 'bomb', x + a, y + b, t - g, k)
def vur(c, tip, x, y, t, k, z=1): # isabet kareleri
    F = HIT[tip]; i = int(t / .06)
    if 0 <= i < len(F) and F[i]: d = F[i]; mx = (min(a for a, _ in d) + max(a for a, _ in d)) // 2; my = (min(b for _, b in d) + max(b for _, b in d)) // 2; [c.r(round(x + (a - mx) * z), round(y + (b - my) * z), z, z, mix(HUE[k], 'FFFFFF', .8) if sum(v) > 690 else HUE[k] if sum(v) > 400 else mix(HUE[k], '000000', .5)) for (a, b), v in d.items()]
def sac(c, x, y, t, k, seed, n=9, sp=60): # saçılan kırıntı
    r = random.Random(seed)
    if 0 <= t < .45:
        for _ in range(n): a = r.uniform(0, 6.28); s = r.uniform(.3, 1) * sp; c.r(round(x + math.cos(a) * s * t), round(y + math.sin(a) * s * t), 2 if t < .2 else 1, 2 if t < .2 else 1, mix(HUE[k], 'FFFFFF', max(0, .6 - t * 2)))
def simsek(c, a, b, k, seed):
    r = random.Random(seed); P = [a] + [(a[0] + (b[0] - a[0]) * i / 5 + r.uniform(-4, 4), a[1] + (b[1] - a[1]) * i / 5 + r.uniform(-4, 4)) for i in range(1, 5)] + [b]
    for w, col in ((1, HUE[k]), (0, 'FFFFFF')):
        for (x0, y0), (x1, y1) in zip(P, P[1:]): n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1; [c.r(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), 1 + w, 1 + w, col) for i in range(n)]
SURE = 3.2
def kirmizi(t):
    c = zemin([]); px, py = 26, 56; mx, my = px + 19, py + 3; dol = min(1, t / 1.0); at = 1.15; E = [(98, 57, 'b'), (134, 55, 'y'), (172, 60, 'g')]; sh = 0
    s = t - at; bx = mx + 6 + s * 150
    for i, (x, y, k) in enumerate(E):
        h = (x - 8 - mx - 6) / 150; x0 = x - max(0, min(t, at + h)) * 5
        if s < h: dusman(c, x0, y, k, t)
        elif s < h + .1: dusman(c, x0 + (s - h) * 90, y, k, t, 1)
        else: vur(c, 'bomb' if i == 2 else 'triple', x0 + 8, y, s - h - .1, 'r'); sac(c, x0 + 8, y, s - h - .1, 'r', i, 14, 90)
    if t < at: r = 2 + 6 * dol; isik(c, mx + r, my, 14 + 26 * dol, HUE['r'], .25 + .5 * dol); cocuk(c, px + (int(t * 30) % 2 if dol > .95 else 0), py, 'r'); parlak(c, top(r, t), mx + r, my, 'r'); rr = random.Random(int(t * 15)); [c.p(round(mx + r + math.cos(a) * q), round(my + math.sin(a) * q), 'FFC0B0') for a, q in ((rr.uniform(0, 6.28), r + 3 + rr.uniform(0, 9)) for _ in range(int(3 + 9 * dol)))]
    else:
        cocuk(c, px - max(0, 5 - s * 14), py, 'r', 0, 3 if s < .1 else 0)
        if bx < W + 20: [(c.sh(round(bx - 8 - q * 5), my - 5 + q // 2, 5, 11 - q, .5 - q * .055, HUE['r'])) for q in range(8) if bx - 8 - q * 5 > mx]; isik(c, bx, my, 42, HUE['r'], .8); parlak(c, top(7.6, t), bx, my, 'r')
        if s < .08: isik(c, mx, my, 40, 'FFE0C0', .9)
    return c
YOL = [(47, 66), (152, 10 + 6), (199, 38.5), (96, 87.7), (60, 97)] # duvardan duvara
def mavi(t):
    bl = []; c = zemin(bl); px, py = 26, 62; cocuk(c, px, py, 'b', 0, 3 if .3 < t < .4 else 0)
    P = [(46, 65)]; v = [150 * .82, -150 * .57]; hits = []; pos = [46., 65.]; tt = 0.; TR = []
    while tt < SURE: # basit sekme benzetimi
        tt += 1 / 120; pos[0] += v[0] / 120; pos[1] += v[1] / 120
        if pos[1] < 16 and v[1] < 0 or pos[1] > H - 16 and v[1] > 0: v[1] *= -1; hits.append((tt, *pos))
        if pos[0] > W - 8 and v[0] > 0: v[0] *= -1; hits.append((tt, *pos))
        TR.append((tt, *pos))
    s = t - .3; E = [(92, 32, 'r'), (147, 36, 'g'), (171, 88, 'y'), (105, 88, 'r')]
    for i, (x, y, k) in enumerate(E):
        h = next((a for a, bx, by in TR if math.hypot(bx - x, by - y) < 14), 9)
        if s < h: dusman(c, x, y, k, t)
        elif s < h + .09: dusman(c, x, y, k, t, 1)
        else: sac(c, x, y, s - h - .09, k, i, 12, 70); vur(c, 'triple', x, y, s - h - .09, 'b')
    for a, x, y in hits[:4]: sac(c, x, y, s - a, 'b', int(a * 99), 7, 55); 0 <= s - a < .12 and isik(c, x, y, 26, '80C0FF', .9)
    son = hits[4][0] if len(hits) > 4 else 9
    if 0 <= s < son:
        n = sum(1 for h in hits if h[0] < s); i = int(s * 120); g = min(1, n / 4)
        for q in range(14, 0, -1):
            if i - q * 3 >= 0: _, x, y = TR[i - q * 3]; z = 3 if q < 6 else 2; c.sh(round(x) - 1, round(y) - 1, z, z, .75 - q * .045, mix(HUE['b'], 'FFFFFF', .2 + g * .5))
        _, x, y = TR[min(i, len(TR) - 1)]; isik(c, x, y, 20 + 12 * g, HUE['b'], .5 + .4 * g); parlak(c, disk(t), x, y, 'b')
    return c
def sari(t):
    c = zemin([]); px, py = 24, 56; cocuk(c, px, py, 'y', 0, 2 if .2 < t < .35 else 0); s = t - .2; x = 46 + s * 48; y = 57; E = [(84, 30, 'r'), (112, 84, 'b'), (128, 34, 'g'), (160, 78, 'r'), (176, 40, 'b')]; vurulan = []
    if s >= 0: isik(c, x, y, 46, HUE['y'], .55 + .1 * math.sin(t * 30)); [c.p(round(x + math.cos(a / 24 * 6.283 + t) * 40), round(y + math.sin(a / 24 * 6.283 + t) * 40), mix(c.a[min(H - 1, max(0, round(y + math.sin(a / 24 * 6.283 + t) * 40)))][min(W - 1, max(0, round(x + math.cos(a / 24 * 6.283 + t) * 40)))], HUE['y'], .5)) for a in range(24)]
    for i, (ex, ey, k) in enumerate(E):
        ex -= t * 4; g = (ex - 34 - 46) / 48 ; d = math.hypot(ex - x, ey - y) < 40 and s >= 0; can = s - g
        ilk = max(0, (E[i][0] - 28 - 46) / 52); yas = s - ilk
        if yas > .75: sac(c, ex, ey, yas - .75, k, i, 14, 70); vur(c, 'arc', ex, ey, yas - .75, 'y'); continue
        z = d and int(t * 15) % 3 != 2; dusman(c, ex + (int(t * 30) % 2 if z else 0), ey, k, 0 if z else t, z and int(t * 15) % 3 == 0)
        if z: vurulan.append((ex, ey))
    if s >= 0: [simsek(c, (x, y), q, 'y', int(t * 15) * 7 + n) for n, q in enumerate(vurulan[:3])]; parlak(c, kure(t), x, y, 'y')
    return c
def yesil(t):
    b = (150, 14, 40, 30); c = zemin([b]); px, py = 26, 62; cocuk(c, px, py, 'g', 0, 3 if .2 < t < .3 or .75 < t < .85 else 0); E = [(118, 66, 'r'), (140, 86, 'b'), (152, 62, 'y'), (176, 66, 'r')]; patla = 2.0
    ex = lambda i: E[i][0] + (min(t, patla) * (9 if i == 0 else -3)); s1 = t - .2; h1 = .55; s2 = t - .75; h2 = .75; P2 = (166, 46)
    for i, (x, y, k) in enumerate(E):
        hedef = patla + (.0 if i < 3 else .35)
        if t < hedef: dusman(c, ex(i), y, k, t, i == 0 and h1 < s1 < h1 + .08)
        elif t < hedef + .08: dusman(c, ex(i), y, k, t, 1)
        else: sac(c, ex(i), y, t - hedef - .08, k, i, 12, 80)
    def yan(kalan): return int(kalan * (4 if kalan > .5 else 12)) % 2 == 0
    def lamba(x, y, kalan): on = yan(kalan); isik(c, x, y - 2, 24 if on else 12, HUE['g'], .7 if on else .25); parlak(c, bomba(0), x, y, 'g'); led(c, x, y, on)
    if 0 <= s1 < h1: x = 46 + (118 - 46 + 5) * s1 / h1; y = 65 - 16 * math.sin(s1 / h1 * math.pi); parlak(c, bomba(0, 0), x, y, 'g')
    elif s1 >= h1 and t < patla: lamba(ex(0) - 7, 64, patla - t)
    if 0 <= s2 < h2: x = 46 + (166 - 46) * s2 / h2; y = 65 - 19 * s2 / h2 - 14 * math.sin(s2 / h2 * math.pi); parlak(c, bomba(0, 0), x, y, 'g')
    elif s2 >= h2 and t < patla + .35: lamba(*P2, patla + .35 - t)
    for (x, y), a in (((ex(0) - 4, 64), patla), (P2, patla + .35)):
        q = t - a
        if 0 <= q < .32: q < .15 and isik(c, x, y, 70, 'C0FFD0', 1 - q * 5); patlama(c, x, y, q, 'g'); sac(c, x, y, q, 'g', int(a * 9), 20, 130)
        if 0 <= q < .5: r = 8 + q * 80; [c.p(round(x + math.cos(e / 60 * 6.283) * r), round(y + math.sin(e / 60 * 6.283) * r), mix(HUE['g'], 'FFFFFF', .5)) for e in range(60) if random.Random(e).random() > q * 1.8]
    return c
SAHNE = dict(r=kirmizi, b=mavi, y=sari, g=yesil); AD = dict(r='DOLAN TOP', b='SEKEN DİSK', y='ELEKTRİK KÜRESİ', g='YAPIŞKAN BOMBA'); AN = dict(r=(.35, 1.05, 1.5, 1.75), b=(.55, 1.15, 1.6, 2.3), y=(.6, 1.2, 1.9, 2.4), g=(.5, 1.15, 1.92, 2.13))
def sayfa(k):
    c = C(W * 2 + 12, 62 + H * 2 + 12, '14131C'); c.t(AD[k], 8, 8, mix(HUE[k], 'FFFFFF', .25))
    for g, x in ((0, 8), (1, 92)): c.r(x, 20, 78, 38, mix(HUE[k], '14131C', .8)); c.fr(x, 20, 78, 38, mix(HUE[k], '14131C', .5)); w, h = dim(SILAH[k][g]); c.d(SILAH[k][g], x + 39 - w * 2, 39 - h * 2, 4, tone(HUE[k])); c.t('AB'[g], x + 4, 24, CREAM)
    P = dict(r=[top(2.5, 0), top(5, .1), top(7.6, .25)], b=[disk(0), disk(.07), disk(.14)], y=[kure(0), kure(.1), kure(.2)], g=[bomba(0, 0), bomba(0), bomba(0)])[k]
    for i, d in enumerate(P): # üç kat büyük
        q = C(20, 20, '010203'); parlak(q, d, 10, 9, k); k == 'g' and i and led(q, 10, 9, i == 2); [c.r(182 + i * 80 + x * 3, 1 + y * 3, 3, 3, q.a[y][x]) for y in range(20) for x in range(20) if q.a[y][x] != X('010203')]
    for i, t in enumerate(AN[k]): f = SAHNE[k](t); ox, oy = 4 + i % 2 * (W + 4), 64 + i // 2 * (H + 4); [c.p(ox + x, oy + y, f.a[y][x]) for y in range(H) for x in range(W)]
    return c
def kare(a): return [[tuple(map(int, v)) for v in r] for r in SAHNE[a[0]](a[1]).a]
if __name__ == '__main__':
    for n, k in enumerate('rbyg'): save([[tuple(map(int, v)) for v in r] for r in sayfa(k).a], f'{D}{n + 1}_{dict(r="kirmizi_dolan_top", b="mavi_seken_disk", y="sari_elektrik_kuresi", g="yesil_yapiskan_bomba")[k]}.png', 3)
    if 'gif' in sys.argv:
        from multiprocessing import Pool
        N = int(SURE * 12); FR = []
        with Pool(4) as p: K = p.map(kare, [(k, i / 12) for i in range(N) for k in 'rbyg'], 4)
        bg = (20, 19, 28)
        for i in range(N): q = K[i * 4:i * 4 + 4]; FR.append([a + [bg] * 4 + b for a, b in zip(q[0], q[1])] + [[bg] * (W * 2 + 4)] * 4 + [a + [bg] * 4 + b for a, b in zip(q[2], q[3])])
        gif(FR, D + '0_dordu_birden.gif', 2, 1 / 12)
