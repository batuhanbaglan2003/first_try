# Maskotun hareketli önizlemesi ve konuşma kutusu. python .../pilot_sahne.py <yazı klasörü> <geçici klasör> → maskot/pilot_sahne.gif, konusma_kutusu.png
import glob, subprocess
from pilot import *
T, TMP = sys.argv[1:3]
from ortak import ASE
BG = [[tuple(p) for p in r] for r in load('docs/mockups/5d/oda/oda_son2_aksam.png', 4)][16:216]
WID = min(map(len, BG)); BG = [r[:WID] for r in BG]
YZ = {k: [(x, y) for y, r in enumerate(load(f'{T}/{k}.png', 3)) for x, p in enumerate(r) if p[0] > 128] for k in 'abcd'}
def box(px, key, n, mouth, t): # sol: yüz, sağ: yazı; n: yazılan sütun kadarı görünür
    x0, y0, w, h = 52, 158, 228, 34
    for y in range(h):
        for x in range(w):
            c = X('8E96B8') if x in (0, w - 1) or y in (0, h - 1) else X('151A2B')
            if (x in (0, w - 1)) and (y in (0, h - 1)): continue
            px[y0 + y][x0 + x] = c
    for y in range(28): # yüz penceresi
        for x in range(30): px[y0 + 3 + y][x0 + 3 + x] = X('2C3352')
    for (i, j), ch in front(mouth=mouth).items():
        for u in range(4): # yüz iki kat büyük, pencereye kırpılır
            a, b = (j - OY) * 2 - 5 + u // 2, (i - OX) * 2 - 7 + u % 2
            if 0 <= a < 28 and 0 <= b < 30: px[y0 + 3 + a][x0 + 3 + b] = P[ch]
    for x, y in YZ[key]:
        if x < n: px[y0 + 10 + y][x0 + 41 + x] = X('F0EBDC')
    if n > 230 and t % 6 < 3: # devam oku
        for i in range(3):
            for x in range(-2 + i, 3 - i): px[y0 + h - 7 + i][x0 + w - 9 + x] = X('F0EBDC')
FR = []
def shot(g, x, y, air_=0, flip=False, bx=None):
    px = [list(r) for r in BG]; shade(px, x, y, 10 - air_)
    f = {((39 - i) if flip else i, j): c for (i, j), c in g.items()}
    draw(px, f, x - 20, y)
    if bx: box(px, *bx)
    FR.append(px)
def say(key, frames, x, y, n, flip=False):
    for t in range(n): shot(frames[t % len(frames)] if t * 16 < 200 else IDLE[t // 5 % 2], x, y, flip=flip, bx=(key, 999 if t * 16 > 230 else t * 16, [0, 1, 2, 1][t % 4] if t * 16 < 200 else 0, t))
BX, BY = 176, 153
for t in range(12): shot(WB[t // 2 % 4], BX, 192 - min(39, t * 7 // 2))
for t in range(3): shot(IDLE[0], BX, BY)
say('a', TALK, BX, BY, 24)
for g, k in ((JP[0], 2), (JP[1], 1), (JP[2], 2), (JP[3], 1), (JP[4], 1), (JP[3], 2), (JP[2], 4), (JP[4], 1), (JP[5], 3)):
    for _ in range(k): shot(g, BX, BY, 3 if g not in (JP[0], JP[5]) else 0)
for t in range(5): shot(IDLE[4 if t == 2 else 0], BX, BY)
say('b', PT[1:], BX, BY, 26)
for t in range(16): shot(WS[t % 6], BX + t * 4, BY)
for t in range(6): shot(SI[t // 3 % 2], BX + 62, BY)
for t in range(16): shot(WS[t % 6], BX + 62 - t * 4, BY, flip=True)
if __name__ == '__main__':
    for f in glob.glob(TMP + '/s_*.png'): os.remove(f)
    for i, px in enumerate(FR): save(px, f'{TMP}/s_{i:03d}.png', 1)
    lua = f'local s=app.open("{TMP}/s_000.png") print(#s.frames) for _,f in ipairs(s.frames) do f.duration=.09 end s:resize(s.width*2,s.height*2) app.command.ChangePixelFormat{{format="indexed",dithering="none"}} s:saveCopyAs("{OUT}pilot_sahne.gif")'
    open(TMP + '/g.lua', 'w').write(lua); r = subprocess.run([ASE, '-b', '--script', TMP + '/g.lua'], capture_output=True, text=True); print(r.stdout, r.stderr)
    save(FR[25], OUT + 'konusma_kutusu.png', 4); big_ = [FR[i] for i in (6, 36, 46, 92)]; save([sum((q[y] for q in p), []) for p in (big_[:2], big_[2:]) for y in range(len(BG))], TMP + '/ozet.png', 2)
