# Pilotun TV'den fırlaması, alttaki kutu ve baş üstü balon. python .../pilot_giris.py <yazı klasörü> <geçici klasör> → docs/mockups/5d/maskot/giris_*.gif|png
import glob, math, random, subprocess
from pilot import *
from ortak import ASE
T, TMP = sys.argv[1:3]
SCR = (151, 49, 31, 24) # TV camı
def lit(x, y): # öbür boyutun ışığı: serin, TV'nin çevresi parlak
    d = math.hypot(x - 166, (y - 90) * 1.2) / 150; g = max(0, 1 - d); g = round(g * 8) / 8
    return .74 + .28 * g, .75 + .28 * g, .96 + .12 * g
RAW = load('docs/mockups/5d/ev2/cocuk_odasi.png', 4); WID = min(map(len, RAW))
BG = [[tuple(min(255, int(v * f)) for v, f in zip(p, (1, 1, 1) if SCR[0] <= x < SCR[0] + SCR[2] and SCR[1] <= y < SCR[1] + SCR[3] else lit(x, y))) for x, p in enumerate(r[:WID])] for y, r in enumerate(RAW)]
HH = len(BG); INK, EDGE, LIGHT = X('151A2B'), X('8E96B8'), X('F0EBDC')
def txt(k): return [(x, y) for y, r in enumerate(load(f'{T}/{k}.png', 3)) for x, p in enumerate(r) if p[0] > 128]
Y = {os.path.basename(f)[:-4]: txt(os.path.basename(f)[:-4]) for f in glob.glob(T + '/*.png')}
rnd = random.Random(4)
def new(): return [list(r) for r in BG]
def dot(px, x, y, c, a=1):
    x, y = int(x), int(y)
    if 0 <= y < HH and 0 <= x < WID: px[y][x] = tuple(int(p + (q - p) * a) for p, q in zip(px[y][x], c))
def snow(px, a=1, glow=1): # karıncalanan ekran, odaya vuran ışık
    x0, y0, w, h = SCR
    for y in range(h):
        for x in range(w):
            v = rnd.choice((60, 110, 170, 225)); dot(px, x0 + x, y0 + y, (v, v, min(255, v + 14)), a)
    k = rnd.choice((.10, .16, .2)) * glow
    for y in range(76, 175):
        for x in range(70, 262):
            d = math.hypot((x - 166) / 92, (y - 92) / 80)
            if d < 1: dot(px, x, y, (190, 210, 255), k * round((1 - d) * 5) / 5)
def kid(px, x, y, f): shade(px, x + 9, y, 7); child(px, x, y, f)
def pilot(px, g, x, y, flip=False, air_=0):
    shade(px, x, y, max(4, 10 - air_)); draw(px, {((39 - i) if flip else i, j): c for (i, j), c in g.items()}, x - 20, y)
def scaled(px, g, cx, cy, k, rot=0): # merkezi cx,cy; k: boy; rot: çeyrek dönüş
    for v in range(-30, 31):
        for u in range(-30, 31):
            a, b = u / k, v / k
            for _ in range(rot): a, b = b, -a
            c = g.get((round(19.5 + a), round(OY + 15 + b)))
            if c: dot(px, cx + u, cy + v, P[c])
def puff(px, x, y, t): # toz
    for i in (-1, 1):
        for q in range(3):
            a, r = x + i * (8 + t * 2 + q * 3), 3 - t // 2 - q % 2
            for v in range(-r, r + 1):
                for u in range(-r, r + 1):
                    if u * u + v * v <= r * r: dot(px, a + u, y - 2 - q * 2 - t // 2 + v, X('C8BCC4'), .55 - .1 * t)
def panel(px, x0, y0, w, h):
    for y in range(h):
        for x in range(w):
            if (x in (0, w - 1)) and (y in (0, h - 1)): continue
            px[y0 + y][x0 + x] = EDGE if x in (0, w - 1) or y in (0, h - 1) else INK
def box(px, key, n, mouth, t): # A: ara sahne kutusu
    x0, y0, w, h = 52, 197, 228, 34; panel(px, x0, y0, w, h)
    for y in range(28):
        for x in range(30): px[y0 + 3 + y][x0 + 3 + x] = X('2C3352')
    for (i, j), ch in front(mouth=mouth).items():
        for u in range(4):
            a, b = (j - OY) * 2 - 5 + u // 2, (i - OX) * 2 - 7 + u % 2
            if 0 <= a < 28 and 0 <= b < 30: px[y0 + 3 + a][x0 + 3 + b] = P[ch]
    for x, y in Y[key]:
        if x < n: px[y0 + 10 + y][x0 + 41 + x] = LIGHT
    if n > 230 and t % 6 < 4:
        for i in range(3):
            for x in range(-2 + i, 3 - i): px[y0 + h - 7 + i][x0 + w - 9 + x] = LIGHT
def balloon(px, keys, x, head, n=999, away=0): # B: başın üstünde, en çok iki satır; away: çocuğun olmadığı yana kayar
    L = [Y[k] for k in keys]; W2 = max(max(a for a, _ in l) for l in L) + 1; top = min(b for l in L for _, b in l); w, h = W2 + 12, 11 * len(L) + 7
    x0 = max(14, min(WID - 14 - w, x - w // 2 + away * (w // 2 - 9))); y0 = head - h - 5; panel(px, x0, y0, w, h)
    for i in range(4): # kuyruk
        for u in range(-3 + i, 4 - i): px[y0 + h - 1 + i][x + u] = EDGE if abs(u) == 3 - i else INK
    px[y0 + h + 3][x] = EDGE
    for r, l in enumerate(L):
        for a, b in l:
            if a + r * 90 < n: px[y0 + 2 + r * 11 + b - top + 2][x0 + 6 + a] = LIGHT
FR = []
def cut(fn, n=1):
    for t in range(n): px = new(); fn(px, t); FR.append(px)
KX, KY, PX, PY = 122, 160, 196, 172 # çocuk ve pilot
def talk(key, sets, n, flip=False, kf=2):
    def f(px, t):
        kid(px, KX, KY, kf); on = t * 16 < 200; pilot(px, sets[t % len(sets)] if on else IDLE[t // 5 % 2], PX, PY, flip); box(px, key, 999 if t * 16 > 230 else t * 16, [0, 1, 2, 1][t % 4] if on else 0, t)
    cut(f, n)
# 1 uyanış, sessizlik; TV karıncalanır, çocuk döner
cut(lambda px, t: kid(px, 157, KY, 7), 12)
cut(lambda px, t: (snow(px, 1, .6) if t in (0, 1, 4, 5) else None, kid(px, 157, KY, 7)), 7)
cut(lambda px, t: (snow(px), kid(px, 157, KY, 11)), 6)
cut(lambda px, t: (snow(px), kid(px, 157 - t * 4, KY + 1, 5 if 0 else [9, 8][t % 2]) if 0 else kid(px, 157 - t * 4, KY, 11)), 9)
# 2 eldiven camdan çıkar, kenara tutunur
def hand(px, x, y): draw_(px, rim(GL, 0, 0), x, y)
def draw_(px, g, x, y): [dot(px, x + i - OX, y + j - OY, P[c]) for (i, j), c in g.items()]
cut(lambda px, t: (snow(px), kid(px, KX, KY, 11), hand(px, 152, 71 - (t < 2)), hand(px, 176, 71 - (t < 2)) if t > 4 else None), 9)
cut(lambda px, t: (snow(px), kid(px, KX, KY, 11), scaled(px, front(), 166, 68 - t // 2, .5 + .04 * t), hand(px, 150, 71), hand(px, 178, 71)), 5)
# 3 fırlar, havada döner, yüzüstü düşer
def fly(px, t):
    k = t / 9; snow(px, 1, 1 - k * .5); x = 166 + (PX - 166) * k; y = 66 + (PY - 10 - 66) * k - 34 * math.sin(math.pi * k); shade(px, int(x), int(110 + (PY - 110) * k), 5 + t // 3)
    kid(px, KX, KY, 11 if t < 3 else 2); scaled(px, front(mouth=2), x, y, .62 + .38 * k, t // 2 % 4)
cut(fly, 10)
def flat(px, t): # yüzüstü: arkadan görünüş, yana yatık
    if t < 4: snow(px, .6 - t * .12, .4)
    shade(px, PX, PY, 15); kid(px, KX, KY, 2); g = back(0)
    for (i, j), c in g.items(): dot(px, PX - 15 + (j - OY), PY - 21 + (i - OX) + (1 if t == 1 else 0), P[c])
    if t < 5: puff(px, PX, PY, t)
cut(flat, 12)
# 4 kalkar, tozunu silker, konuşur
cut(lambda px, t: (kid(px, KX, KY, 2), pilot(px, crouch(), PX, PY)), 3)
cut(lambda px, t: (kid(px, KX, KY, 2), pilot(px, WF[[0, 2][t // 2 % 2]], PX, PY)), 6)
A1 = len(FR) + 12
talk('a', TALK, 22)
for g, k in ((JP[0], 2), (JP[1], 1), (JP[2], 2), (JP[3], 1), (JP[4], 1), (JP[3], 2), (JP[2], 4), (JP[4], 1), (JP[5], 3)): cut(lambda px, t: (kid(px, KX, KY, 2), pilot(px, g, PX, PY, air_=0 if g in (JP[0], JP[5]) else 3)), k)
cut(lambda px, t: (kid(px, KX, KY, 2), pilot(px, IDLE[4 if t == 3 else 0], PX, PY)), 6)
talk('e', TALK, 22)
# 5 önden yürür, çocuk izler; konuşma balonda
B1 = len(FR) + 13
def lead(px, t):
    x, y = PX - min(t, 9) * 3, PY + max(0, min(t - 9, 13)) * 3; kx, ky = KX + min(6, max(0, t - 8) * 3), KY + max(0, min(t - 18, 9)) * 3
    g = WS[t % 6] if t < 9 else WF[t // 2 % 4] if t < 22 else front(); parts = [(ky, lambda: kid(px, kx, ky, t % 6 if 8 < t < 11 else 6 + t // 2 % 4 if 18 <= t < 27 else 2)), (y, lambda: pilot(px, g, x, y, t < 9))]
    [f() for _, f in sorted(parts, key=lambda q: q[0])]; balloon(px, ['f'], x, y - 31, t * 14, 1)
cut(lead, 32)
if __name__ == '__main__':
    for f in glob.glob(TMP + '/*'): os.remove(f)
    for i, px in enumerate(FR): save(px, f'{TMP}/s_{i:03d}.png', 1)
    lua = f'local s=app.open("{TMP}/s_000.png") print(#s.frames) for _,f in ipairs(s.frames) do f.duration=.09 end s:resize(s.width*2,s.height*2) app.command.ChangePixelFormat{{format="indexed",dithering="none"}} s:saveCopyAs("{OUT}giris_sahnesi.gif")'
    open(TMP + '/g.lua', 'w').write(lua); r = subprocess.run([ASE, '-b', '--script', TMP + '/g.lua'], capture_output=True, text=True); print(r.stdout, r.stderr)
    save(FR[A1], OUT + 'giris_kutu.png', 4); px = new(); kid(px, 128, 166, 2); pilot(px, point(1, 1), 222, 160, True); balloon(px, ['g', 'h'], 222, 129, 999, 1); save(px, OUT + 'giris_balon.png', 4)
    pick = [20, 41, 46, 52, 60, 72]; save([sum((FR[i][y][40:290] for i in p), []) for p in (pick[:3], pick[3:]) for y in range(30, 200)], TMP + '/ozet.png', 2)
    print(len(FR), A1, B1)
