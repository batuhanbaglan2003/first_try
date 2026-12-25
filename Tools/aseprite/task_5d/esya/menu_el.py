# Menüde kaseti konsola takan el (taslak): oyundaki çocuğun küçük, sade eli ve bol turuncu kolu.
# python -B Tools/aseprite/task_5d/esya/menu_el.py <geçici klasör> <oda png klasörü> <kare klasörü>
import math, sys
import menu_taslak as M
from menu_taslak import Ekran, O, K, W, mix, masa, KS, ARK, ON, png
import el_cizim
from menuler import X
EL = {a: ({q: (*X(k), 255) for q, k in el_cizim.arka(a).items()}, {q: (*X(k), 255) for q, k in el_cizim.on(a).items()}) for a in (0, 1)}
Z = {}
def sahne(kx, ky, ex, ey, acik, salla, tak=0): # kasetin yeri, elin yeri, el açık mı, dirseğin geride kalışı, kaset yuvada mı
    if not Z: Z['m'] = masa().a
    s = Ekran(Z['m']); s.baslik(); s.kasetler(sec=-1, atla=(0,)); s.koy(ARK, 0, 186); AR, OB = EL[acik]; AR = el_cizim.salla(AR, salla)
    if not tak: s.koy(ON, 0, 186); h = 5 if ky <= 60 else 9; s.koy(KS[0], kx + h, ky + h + 7, renk=K, a=.35)
    s.koy(AR, ex + 8, ey + 11, renk=K, a=.28); s.koy(AR, ex, ey)
    if acik: # açık el kasetin üstünde değil, yanında
        s.tek(0, kx, ky)
        if tak: s.koy(ON, 0, 186)
        s.koy({q: v for q, v in AR.items() if q[0] + ex >= kx + 100 or tak}, ex, ey); s.koy(OB, ex, ey); return s
    s.tek(0, kx, ky); kaset = {(x + kx, y + ky) for x, y in KS[0]}
    for (x, y) in OB: # başparmağın kasete düşen gölgesi
        q = (x + ex + 2, y + ey + 4)
        if q in kaset: s.p(*q, K, .3)
    if tak: s.koy(ON, 0, 186); s.koy({q: v for q, v in AR.items() if q[0] + ex >= 292}, ex, ey)
    s.koy(OB, ex, ey); return s
yum = lambda t: t * t * (3 - 2 * t)
KARE = [(20, 58, 330, 270, 1, 0, 0, 300)] # masa boş, kaset seçildi
for t in (.35, .65, .85, 1): KARE.append((20, 58, round(330 - 196 * t), round(270 - 150 * t), 1, 34 * t, 0, 50))
KARE += [(20, 58, 126, 116, 1, 38, 0, 90), (20, 58, 120, 116, 0, 38, 0, 110), (20, 56, 120, 114, 0, 38, 0, 60)]
for i in range(1, 9):
    t = yum(i / 8); g = 14 * math.sin(math.pi * i / 8); x, y = round(20 + 168 * t), round(56 + 40 * t - 14 * math.sin(math.pi * t)); KARE.append((x, y, x + 100, y + 58, 0, round(38 - 62 * t + g), 0, 45))
KARE += [(188, 94, 288, 152, 0, -26, 0, 110), (188, 110, 288, 154, 0, -24, 1, 45), (188, 134, 288, 160, 0, -20, 1, 45), (188, 149, 288, 165, 0, -17, 1, 90), (188, 146, 288, 163, 0, -19, 1, 220), (188, 146, 302, 164, 1, -18, 1, 90)]
for t in (.25, .55, .9): KARE.append((188, 146, round(302 + 60 * t), round(164 + 125 * t), 1, round(-18 + 12 * t), 1, 50))
KARE.append((188, 146, 420, 400, 1, 0, 1, 600))
if __name__ == '__main__': # menu_el.py <geçici> <oda> <kare klasörü>
    for n, k in enumerate(KARE):
        s = sahne(*k[:7]); png(f'{sys.argv[3]}/k{n:02d}.png', 960, 540, {(u * 2 + i, v * 2 + j): c for (u, v), c in s.a.items() for i in range(2) for j in range(2)})
    print(','.join(str(k[7]) for k in KARE))
