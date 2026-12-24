# Açılış, kargo sahnesi. python .../ev_onu_kargo.py <geçici klasör> [kareler] → docs/mockups/5d/acilis/kargo_sahnesi.gif
import glob, math, os, subprocess, sys, tempfile
from ev_onu import *
import ev_onu as E
from sahne_ortak import *
KID, WALK = sheet('PlayerHome', 16), sheet('HomeWalk', 18)
from kargo_parca import *
# ---- ışık haritası: sprite'lar da zeminle aynı ışığı alır
def lightmap(op):
    white = CC(); E.tv2.W, E.tv2.H = W, H; keep = set(EM); EM.clear(); white.d = {(x, y): (255 * .5,) * 3 for x in range(W) for y in range(H)}; m = lit(white, op); EM.update(keep); return [[tuple(min(1.22 - .06 * n, v / 127.5) for n, v in enumerate(p)) for p in r] for r in m]
BG = {}; LM = {o: lightmap(o) for o in (0, 1)}
for op in range(4): BG[op] = lit(scene(op), op)
def draw(px, g, x, y, op=0, flip=0, em_=False, clip=None):
    L = LM[1 if op else 0]
    for (i, j), v in g.items():
        a, b = x + ((flip - 1 - i) if flip else i), y + j + UP
        if 0 <= a < W and 0 <= b < H and (clip is None or clip(a, b - UP)): l = L[b][a]; px[b][a] = v if em_ else tuple(min(255, p * q) for p, q in zip(v, l))
def dim(px, cx, cy, rx, ry, a=.42):
    for j in range(-ry, ry + 1):
        for i in range(-rx, rx + 1):
            x, y = cx + i, cy + j + UP
            if 0 <= x < W and 0 <= y < H and (i / rx) ** 2 + (j / ry) ** 2 <= 1: px[y][x] = tuple(p * (1 - a) + q * a for p, q in zip(px[y][x], (30, 22, 52)))
def man(px, g, x, y, w=16, h=30, op=0, flip=False): dim(px, x, y, 7, 2); draw(px, g, x - w // 2, y - h + 1, op, w if flip else 0)
def smoke(px, t):
    for n in range(4):
        k = (t * .5 + n * 9) % 36; x, y, r = round(255 + k * .35 + 2 * math.sin(k * .3 + n)), round(3 - k * .8), 1 + int(k // 9); a = .5 - k * .013
        for j in range(-r, r + 1):
            for i in range(-r, r + 1):
                if i * i + j * j <= r * r + .5 and 0 <= y + j + UP < 30: p = px[y + j + UP][x + i]; px[y + j + UP][x + i] = tuple(u * (1 - a) + v * a for u, v in zip(p, (214, 186, 190)))
VB = 240 # aracın tekerlek altı
def truck(px, x, t, lamp=True, empty=False):
    if lamp: # far ışığı, yola düşer
        for i in range(70):
            for j in range(-3 - i // 6, 4 + i // 5):
                a, b = x - i, VB - 6 + j + UP
                if 0 <= a < W and 0 <= b < H: k = math.ceil((1 - i / 70) * 4 - bay(a, b) * .9) / 4; px[b][a] = tuple(min(255, p + q * k) for p, q in zip(px[b][a], (70, 56, 28)))
    dim(px, x + 53, VB + 1, 54, 4, .5); draw(px, EMPTY if empty else VAN[t % 5], x, VB - 51, clip=None)
    if lamp:
        for j in range(4): 
            for i in range(3):
                a = x + 1 + i
                if 0 <= a < W: px[VB - 22 + j + UP][a] = (255, 246, 208)
def key(px, x, y): # etkileşim tuşu, oyundakiyle aynı
    for j in range(12):
        for i in range(12): px[y + j + UP][x + i] = X(O) if i in (0, 11) or j in (0, 11) else X('F4F0E8') if j < 9 else X('B8B0B8')
    for j, r in enumerate(('1111', '1...', '111.', '1...', '1111')):
        for i, q in enumerate(r):
            if q == '1': px[y + 2 + j + UP][x + 4 + i] = X('1E1A28')
FR = []
def cut(n, fn, op=0):
    for t in range(n):
        o = op(t) if callable(op) else op; px = [list(r) for r in BG[o]]; smoke(px, len(FR)); fn(px, t); FR.append(px)
PK = pack(); VX = 236; KX, BX = DX, 217
box_ = lambda px, op=0: (dim(px, BX, 146, 10, 2), draw(px, PK, BX - 9, 134, op))
ease = lambda k: 1 - (1 - k) ** 2
cut(10, lambda px, t: None)
cut(26, lambda px, t: truck(px, round(420 + (VX - 420) * ease((t + 1) / 26)), 25 - t))
cut(5, lambda px, t: truck(px, VX, 0))
def out(px, t): # aracın önünden çıkar, kaldırımda yürür
    man(px, courier('s', t, True), 252 - t * 5, 213, flip=True); truck(px, VX, 0, empty=True)
cut(10, out)
cut(16, lambda px, t: (truck(px, VX, 0, empty=True), man(px, courier('b', t, True), 202 + min(t, 4), 210 - t * 4)))
cut(3, lambda px, t: (truck(px, VX, 0, empty=True), man(px, courier('b', -1, True), 206, 147)))
cut(4, lambda px, t: (truck(px, VX, 0, empty=True), box_(px), man(px, courier('b'), 204, 149)))
def ring(px, t):
    truck(px, VX, 0, empty=True); box_(px); man(px, courier('b', t if t < 3 else -1), max(186, 204 - t * 6), 148)
    if t > 3: # zil: iki küçük yay
        for r in (4 + (t - 4) % 4 * 2,):
            for a in range(-6, 7):
                for s in (-1, 1): x, y = round(176 + s * r * math.cos(a * .12)), round(106 + r * math.sin(a * .12)); px[y + UP][x] = X('FFF2C0')
cut(12, ring)
cut(15, lambda px, t: (truck(px, VX, 0, empty=True), box_(px), man(px, courier('f', t), min(200, 186 + t * 3), 150 + t * 4)))
cut(9, lambda px, t: (box_(px), man(px, courier('s', t), 203 + t * 5, 213), truck(px, VX, 0, empty=True)))
cut(4, lambda px, t: (box_(px), truck(px, VX, 0)))
cut(22, lambda px, t: (box_(px), truck(px, round(VX - 360 * ((t + 1) / 22) ** 2), t)))
CARGO_END = len(FR)
cut(5, lambda px, t: box_(px, 1), lambda t: min(3, t))
def exit_(px, t): man(px, WALK[6 + t % 4] if t < 7 else KID[t // 4 % 2], KX, 131 + min(t, 7) * 2, 18 if t < 7 else 16, 24, 1); box_(px, 1)
cut(14, exit_, 3)
cut(12, lambda px, t: (box_(px, 1), man(px, KID[4 + t // 5 % 2], KX, 145, 16, 24, 1), key(px, BX - 6, 117 - (t // 4 % 2))), 3)
cut(9, lambda px, t: (man(px, KID[18 + t // 4 % 2], KX, 145, 16, 24, 1), draw(px, PK, KX - 9, 132 + t // 4 % 2, 1)), 3) # paketi kucaklar
KEEP = len(FR) - 3
cut(8, lambda px, t: man(px, KID[28 + t % 4], KX, 145 - t * 2, 16, 24, 1), 3)
cut(4, lambda px, t: None, lambda t: 3 - t)
cut(10, lambda px, t: None)
if __name__ == '__main__':
    print(len(FR), len(KID), len(WALK)); pick = [30, 48, 60, 72, 122, 150, 160, 172]
    crop = lambda px: [r[120:340] for r in px[84:262]]
    big([sum((crop(FR[min(i, len(FR) - 1)])[y] for i in p), []) for p in (pick[:4], pick[4:]) for y in range(178)], TMP + '/ozet.png', 2)
    big(FR[48], TMP + '/k48.png', 3); big(FR[KEEP], TMP + '/keep.png', 3)
    if len(sys.argv) > 2: gif(FR, OUT + 'kargo_sahnesi.gif'); big(FR[48], OUT + 'kargo_geliyor.png', 3); big(FR[150], OUT + 'paketi_alir.png', 3)
