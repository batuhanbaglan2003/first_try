# Açılış, içeri çekilme ve uyanış. python .../icine_cekilme.py <geçici klasör> [kaydet] → docs/mockups/5d/acilis/icine_cekilme.gif
import math, random
from sahne_ortak import *
import oda_son2 as OS, yuru, donus
from ortak import kid, X
OUT = 'docs/mockups/5d/acilis/'; W, H = 332, 232
kg, kp = kid(); OS.child = lambda *a: set() # oda çocuksuz çizilir, çocuk kare kare eklenir
def room(pose, pad): c, R, *_ = OS.room_v2(kp, True, pose, pad_on=pad); return [[tuple(int(v) for v in p) for p in r] for r in OS.shot(c, R)]
FULL, BARE, SIT = room('stand', True), room(None, True), room('sit', False)
SCR = (151, 49, 31, 24); CX, CY = 166, 61; COL = [X(k) for k in ('E8505C', '4A8CF0', 'F0BC3C', '46C878')]
INS = lambda x, y: min(x - 151, 181 - x) + min(y - 49, 72 - y) > 1 # köşeler yuvarlak
GLASS = [(x, y) for x in range(151, 182) for y in range(49, 73) if INS(x, y)]
for B in (FULL, BARE, SIT):
    for x in range(151, 182):
        for y in range(49, 73): B[y][x] = (12, 12, 20)
for B in (FULL, BARE, SIT): # konsol boş: içindeki kaset silinir, yuva kalır
    for x in range(198, 210):
        for y in range(64, 69): B[y][x] = B[y][x + 12]
        for y in range(69, 74): B[y][x] = B[y][197] if y == 69 else B[70][198]
    for x in range(200, 208): B[70][x] = X('1E1A28'); B[71][x] = X('3A3648')
CASE = {}
for j, r in enumerate(('##########', '#aaaaaaaa#', '#awwwwwwb#', '#awrsygwb#', '#awrsygwb#', '#awwwwwwb#', '#abbbbbbb#', '##########')): # dört şeritli koyu gri kaset
    for i, ch in enumerate(r): CASE[i, j] = X({'#': '14101C', 'a': '6A6A80', 'b': '44445A', 'w': 'E9E0C8', 'r': 'D8505A', 's': '4A80D8', 'y': 'E0B040', 'g': '48A868'}[ch])
def put(px, g, x, y, k=(1, 1, 1), clip=999):
    for (i, j), v in g.items():
        a, b = x + i, y + j
        if 0 <= a < W and 0 <= b < min(H, clip): px[b][a] = tuple(min(255, int(p * q)) for p, q in zip(v, k))
def dot(px, x, y, c, a=1.):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H: px[y][x] = tuple(int(p + (q - p) * a) for p, q in zip(px[y][x], c))
def shade(px, cx, y, w, a=.35):
    for j in range(-2, 3):
        for i in range(-w, w + 1):
            if (i / w) ** 2 + (j / 2.4) ** 2 < 1: dot(px, cx + i, y + j, (30, 22, 52), a)
KID, WALK = sheet('PlayerHome', 16), sheet('HomeWalk', 18); K_ = (.92, .87, .96)
rnd = random.Random(7)
def snow(px, a=1.):
    for x, y in GLASS: v = rnd.choice((70, 120, 170, 215)); dot(px, x, y, (v, v, min(255, v + 14)), a)
def dark(px):
    for x, y in GLASS: k = 1.3 - .025 * (x - 151) - .02 * (y - 49); px[y][x] = tuple(int(v * k) for v in (30, 36, 50))
    for j in range(12):
        for i in range(4): dot(px, 158 + i - j // 3, 51 + j, (120, 130, 150), .22)
def swirl(px, t, a=1.): # dört renk ekranda döner, ortası aydınlık
    for x, y in GLASS:
        u, v = x - CX, (y - 60.5) * 1.25; d = math.hypot(u, v); n = int((math.atan2(v, u) / 6.2832 * 4 + d * .10 - t * .35)) % 4; c = COL[n]
        w = max(0, 1 - d / 9); w = round(w * 3) / 3; dot(px, x, y, tuple(p + (255 - p) * w for p in c), a)
# ışık: camdan yelpaze gibi açılır; her renk kendi dilimini boyar, uzaklaştıkça basamak basamak söner
FAN = []
for y in range(H):
    for x in range(W):
        if FULL[y][x][0] + FULL[y][x][1] + FULL[y][x][2] < 60 and (x < 12 or x > 319 or y < 12 or y > 208): continue
        u, v = x - CX, (y - 66) * 1.15; d = math.hypot(u, v); g = 1 - d / 205
        if g <= 0 or (x, y) in GLASS: continue
        a = math.atan2(abs(v) if v > -8 else -v, u) / math.pi # 0 sağ, 1 sol
        s = (1 - a) * 4 - .5; n = max(0, min(3, int(math.floor(s)))); f = min(1, max(0, s - n)); f = f * f * (3 - 2 * f); m = min(3, n + 1)
        c = [p * (1 - f) + q * f for p, q in zip(COL[n], COL[m])]; g = math.ceil(g * 7 - ((x + y) % 2) * .5) / 7 * (.62 if y < 86 else 1)
        FAN.append((x, y, c[0] / 255 * g, c[1] / 255 * g, c[2] / 255 * g))
def fan(px, k):
    if k <= 0: return
    for x, y, r, g, b in FAN: p = px[y][x]; px[y][x] = (min(255, int(p[0] * (1 - .25 * k) + (p[0] * 1.1 + 46) * r * k)), min(255, int(p[1] * (1 - .25 * k) + (p[1] * 1.1 + 46) * g * k)), min(255, int(p[2] * (1 - .25 * k) + (p[2] * 1.1 + 46) * b * k)))
def ribbon(px, n, t, grow, tx, ty, front=None): # camdan çıkan ışık şeridi; sonunda hedefin çevresine dolanır
    sx = CX - 11 + n * 7.3; sy = 69; side = (-1, -.45, .45, 1)[n]; L = 74; c = COL[n]; pts = []
    for i in range(int(L * grow) + 1):
        k = i / L
        if k < .68: q = k / .68; x = sx + (tx + side * 11 - sx) * q + side * 34 * math.sin(math.pi * q) + 2.2 * math.sin(q * 9 - t * .8 + n); y = sy + (ty - sy) * q + 1.6 * math.cos(q * 8 - t * .7 + n * 2); z = True
        else: q = (k - .68) / .32; an = (0 if side > 0 else math.pi) + q * 5.4 * (1 if side > 0 else -1); x = tx + 11 * math.cos(an); y = ty + 2 - q * 7 + 3 * math.sin(an) - n % 2; z = math.sin(an) >= 0
        pts.append((x, y, z))
    for (x0, y0, z), (x1, y1, _) in zip(pts, pts[1:]):
        if front is not None and z != front: continue
        m = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5))
        for s in range(m):
            x, y = x0 + (x1 - x0) * s / m, y0 + (y1 - y0) * s / m
            dot(px, x, y - 1, c, .75); dot(px, x, y + 1, c, .75); dot(px, x + 1, y, c, .8); dot(px, x, y, tuple(p + (255 - p) * .55 for p in c))
def body(px, g, cx, cy, k, rot=0): # g: 16x24; merkezinden küçülür / çeyrek döner
    for v in range(-15, 16):
        for u in range(-15, 16):
            a, b = u / k, v / k
            for _ in range(rot % 4): a, b = b, -a
            c = g.get((round(7.5 + a), round(11.5 + b)))
            if c: dot(px, cx + u, cy + v, tuple(min(255, p * q) for p, q in zip(c, K_)))
def cushion(px, x, y): # minder, FULL/BARE farkından
    for (i, j), v in CU.items(): dot(px, x + i, y + j, v)
CU = {(x - CX, y - 138): FULL[y][x] for y in range(126, 142) for x in range(152, 180) if FULL[y][x] != BARE[y][x]}
PADK = {(x, y) for y in range(119, 127) for x in range(159, 174) if BARE[y][x] != room.__defaults__} if 0 else set()
def openbox(px, x, y): # açılmış paket: kapaklar yana, içi boş
    for j, r in enumerate(('..##############..', '.#dddddddddddddd#.', '.#dddddddddddddd#.', '##eeeeeeeeeeeeee##', 'kk##############kk', 'kkkbbbbbllbbbbbkkk', '.##bbbbbllbbbbB##.', '..#wwwbbllbbbbB#..', '..#wSwbbllbbbbB#..', '..#wwwbbllbbbBB#..', '..#BBBBBllBBBBB#..', '..##############..')):
        for i, ch in enumerate(r):
            if ch != '.': dot(px, x + i, y + j, tuple(p * q for p, q in zip(X({'#': '14101C', 'd': '5A3E30', 'e': '7A5640', 'k': 'E0B47C', 'b': 'C8925A', 'B': '9A683C', 'l': 'E8DCC4', 'w': 'F0E8DC', 'S': 'B8A8A0'}[ch]), K_)))
FR = []; MARK = {}
def cut(n, bg, fn, zoom=None):
    for t in range(n):
        px = [list(r) for r in bg]; shade(px, 125, 114, 10, .3); openbox(px, 116, 102); fn(px, t)
        if zoom: x0, y0 = zoom; px = [[px[y0 + y // 2][x0 + x // 2] for x in range(W)] for y in range(H)]
        FR.append(px)
Z = (118, 28)
def cased(px, y=62): put(px, CASE, 199, y, (.95, .92, 1), 70 if y > 62 else 71)
def stands(px, f, x=196, b=112): shade(px, x, b, 7); put(px, KID[f], x - 8, b - 23, K_)
def hold(px, y): cased(px, y); stands(px, 37)
# 1 yakın plan: kaset konsola girer, ekran karıncalanır
cut(6, FULL, lambda px, t: (dark(px), put(px, CASE, 199, 58, (.95, .92, 1)), stands(px, 37)), Z)
cut(4, FULL, lambda px, t: (dark(px), hold(px, 59 + t * 2)), Z)
cut(5, FULL, lambda px, t: (dark(px), cased(px, 65), stands(px, 2)), Z)
MARK['takti'] = len(FR) + 5
cut(9, FULL, lambda px, t: (snow(px, min(1, .3 + t * .2)), cased(px, 65), stands(px, 2)), Z)
# 2 mindere oturur; ekran bir an durur, dört renk uyanır
def sits(px, t=0): put(px, KID[39 + t // 6 % 2], 158, 113, K_)
cut(12, SIT, lambda px, t: (snow(px), cased(px, 65), sits(px, t)))
cut(12, SIT, lambda px, t: (fan(px, t / 11 * .3), swirl(px, t, min(1, .25 + t * .12)), cased(px, 65), sits(px, 0)))
# 3 renkler odaya taşar, çocuğa dolanır
def spill(px, t):
    k = min(1, t / 17); fan(px, .3 + .7 * k); swirl(px, 12 + t); cased(px, 65); [ribbon(px, n, t, max(0, min(1, k * 1.25 - n % 2 * .12)), CX, 131, False) for n in range(4)]
    sits(px, 0); [ribbon(px, n, t, max(0, min(1, k * 1.25 - n % 2 * .12)), CX, 131, True) for n in range(4)]
MARK['tasti'] = len(FR) + 14; MARK['sardi'] = len(FR) + 21; cut(24, SIT, spill)
# 4 minderle birlikte ekrana sürüklenir, minder düşer, kendisi camdan girer
def drag(px, t):
    y = 137 - 30 * (t / 11) ** 1.6; fan(px, 1); swirl(px, 36 + t * 1.4); cased(px, 65); j = (t % 2) * 2 - 1 if t < 5 else 0
    shade(px, CX, round(y) + 2, 13); [ribbon(px, n, t, 1, CX, y - 6, False) for n in range(4)]; cushion(px, CX + j, round(y)); put(px, KID[39], 158 + j, round(y) - 24, K_); [ribbon(px, n, t, 1, CX, y - 6, True) for n in range(4)]
    for i in range(3): dot(px, CX - 15 + i * 15, y + 4 + i % 2, (230, 200, 200), .4)
cut(12, BARE, drag)
def fly(px, t):
    k = t / 10; fan(px, 1); swirl(px, 53 + t * 1.8); cased(px, 65); cy = 95 + (CY - 95) * k - 9 * math.sin(math.pi * k); cu = round(107 + min(1, t / 4) * 7); shade(px, CX, cu + 2, 12); cushion(px, CX, cu)
    for n in range(4):
        x0 = CX - 11 + n * 7.3; s = (-1, -.45, .45, 1)[n]
        for i in range(15): q = i / 14; dot(px, x0 + (CX + s * 9 * (1 - k) - x0) * q + s * 7 * math.sin(math.pi * q), 69 + (cy - 69) * q, COL[n], .9)
    body(px, KID[36 if t < 3 else 0], CX, cy, 1.05 - .72 * k, t // 2)
    for i in range(10): # gövdeden kopan renkli kareler
        a = i * .9 + t * .5; r = 13 * (1 - k) + 3; dot(px, CX + r * math.cos(a), cy + r * .9 * math.sin(a), COL[i % 4]); dot(px, CX + r * math.cos(a) + 1, cy + r * .9 * math.sin(a), COL[i % 4], .7)
MARK['girdi'] = len(FR) + 5; cut(11, BARE, fly)
# 5 ekran toplanıp söner, oda sessiz kalır
def close(px, t):
    fan(px, max(0, .9 - t * .3)); shade(px, CX, 116, 12); cushion(px, CX, 114); cased(px, 65)
    if t < 2: swirl(px, 70 + t * 3)
    else:
        dark(px); w = [15, 15, 9, 3, 1][min(4, t - 2)]; h = [5, 1, 0, 0, 0][min(4, t - 2)]
        if t < 8: [dot(px, CX + i, 60 + j, (240, 246, 255)) for i in range(-w, w + 1) for j in range(-h, h + 1) if (CX + i, 60 + j) in GS]
GS = set(GLASS); MARK['bos'] = len(FR) + 14; cut(20, BARE, close)
# 6 kısa karıncalanma, öbür boyutun odası, çocuk beyaz ve minderde yatıyor
NIGHT = donus.load('docs/mockups/5d/ev2/cocuk_odasi.png', 4); NW = min(map(len, NIGHT)); NIGHT = [r[:NW] for r in NIGHT]
def nlit(x, y): g = max(0, 1 - math.hypot(x - 166, (y - 90) * 1.2) / 150); g = round(g * 8) / 8; return .74 + .28 * g, .75 + .28 * g, .96 + .12 * g
NB = [[tuple(min(255, int(v * f)) for v, f in zip(p, (1, 1, 1) if (x, y) in GS else nlit(x, y))) for x, p in enumerate(r)] for y, r in enumerate(NIGHT)][4:4 + H]; NB = [(r + [r[-1]] * W)[:W] for r in NB]
for x in range(151, 182):
    for y in range(49, 73): NB[y - 4][x] = (12, 12, 20)
for x, y in GLASS:
    k = 1.3 - .025 * (x - 151) - .02 * (y - 49); NB[y - 4][x] = tuple(int(v * k) for v in (30, 36, 50))
def white(f, shut=False):
    g = dict(yuru.FR[f])
    if shut:
        for x in (6, 12): g.pop((x, 10)); g[x, 10] = 'W'; g[x, 11] = 'G'
        for x in (5, 7, 11, 13): g[x, 11] = 'G' if g.get((x, 11)) == 'W' else g.get((x, 11), 'W')
    return {q: X(donus.WP[c]) for q, c in g.items()}
FULLSNOW = []
def nsnow(px, a=1.):
    for x, y in GLASS: v = rnd.choice((70, 120, 170, 215)); dot(px, x, y - 4, (v, v, min(255, v + 14)), a)
def veil(px, a): # bütün kareyi örten iri karıncalanma
    for y in range(0, H, 2):
        for x in range(0, W, 4):
            if rnd.random() < a:
                v = rnd.choice((96, 122, 148, 172))
                for j in range(2):
                    for i in range(4): dot(px, x + i, y + j, (v, v, v + 12), .9)
for a in (.35, .8): px = [list(r) for r in FR[-1]]; veil(px, a); FR.append(px)
def cutn(n, fn):
    for t in range(n): px = [list(r) for r in NB]; fn(px, t); FR.append(px)
def lie(px, shut=True, dx=0): # sırtüstü: başı minderde, sola yatık
    shade(px, 156, 121, 13)
    for (i, j), v in white(7, shut).items(): dot(px, 144 + j + dx, 123 - i, v)
def up(px, f, x=148, y=121): shade(px, x + 9, y, 7); put(px, white(f), x, y - 23)
cutn(2, lambda px, t: (lie(px), veil(px, (.8, .35)[t])))
MARK['yatiyor'] = len(FR) + 6
cutn(16, lambda px, t: lie(px))
cutn(4, lambda px, t: lie(px, t in (1, 2)))
cutn(6, lambda px, t: lie(px, t == 3))
cutn(8, lambda px, t: up(px, 7))
def look(px, t): # sağa, sola bakar
    g = white(2); f = {(17 - x, y): v for (x, y), v in g.items()}; shade(px, 157, 121, 7); put(px, g if t < 7 else f, 148, 98)
MARK['bakiyor'] = len(FR) + 16; cutn(14, look); cutn(8, lambda px, t: up(px, 7))
MARK['tv'] = len(FR) + 8; cutn(12, lambda px, t: (nsnow(px, 1 if t not in (2, 3) else .2), up(px, 7 if t < 4 else 11)))
if __name__ == '__main__':
    print(len(FR), MARK); P = [FR[MARK[k]] for k in ('takti', 'tasti', 'sardi', 'girdi', 'bos', 'yatiyor', 'bakiyor', 'tv')]
    big([sum((p[y] for p in q), []) for q in (P[:3], P[3:6]) for y in range(H)], TMP + '/ozet.png', 2); big(P[2], TMP + '/sardi.png', 4); big(P[5], TMP + '/yat.png', 4)
    if len(sys.argv) > 2:
        gif(FR, OUT + 'icine_cekilme.gif')
        for k in ('sardi', 'girdi', 'yatiyor'): big(FR[MARK[k]], f'{OUT}cekilme_{k}.png', 4)
