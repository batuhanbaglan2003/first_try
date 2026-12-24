# Çocuğun konuşma kutusundaki yüzü: öbür boyuttaki kafası iki kat, üç ağız. İfadeleri ve oyun dosyasını yuzler.py çizer
import sys
sys.argv = sys.argv[:1]
from parcala import *
kid(); import cocuk_ev
PAL = {**cocuk_ev.WHITE, **cocuk_ev.WCOL['B']}; col = lambda v: X(v) if isinstance(v, str) else tuple(v)
def face(m):
    r = {(x, y): X('2C3352') for x in range(30) for y in range(28)}
    g = [''.join(q) for q in cocuk_ev.fig((cocuk_ev.BODY['B']['f'], 14), (cocuk_ev.HA['f'], 1))]
    for j, row in enumerate(g):
        for i, ch in enumerate(row):
            if ch == '.' or ch not in PAL: continue
            for u in range(4):
                a, b = i * 2 - 1 + u % 2, j * 2 - 1 + u // 2
                if 0 <= a < 30 and 0 <= b < 28: r[a, b] = col(PAL[ch])
    for w, h in ((), (4, 1), (4, 3))[m:m + 1] if m else (): # ağız: aralık, açık
        for x in range(w):
            for y in range(h): r[15 - w // 2 + x, MY + y] = X('3A3F66') if y < 2 else X('B4607A')
    if not m: r[14, MY] = r[15, MY] = X('6A70A0')
    return r
MY = 21
if __name__ == '__main__':
    for q in cocuk_ev.HA['f']: print(q)
    F = [face(m) for m in (0, 1, 2)]
    big([[c for f in F for c in [f[x, y] for x in range(30)] + [(20, 20, 30)] * 2] for y in range(28)], 'docs/mockups/5d/maskot/cocuk_yuz.png', 8)
