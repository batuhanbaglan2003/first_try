# İlk turdan sonra pilotun evi gezdirmesi (paket 18 taslağı) → docs/mockups/5d/anamenu/tanitim.png
# python -B Tools/aseprite/task_5d/esya/tanitim.py <geçici klasör> <oda png klasörü> <p_gece.png>
import math, sys
sys.path[:0] = ['Tools/aseprite', 'Tools/aseprite/task_5d']
from sahne_ortak import sheet
from menuler import C, X, mix, HUE
from donus import load
from maskot import save
from konusma import yuv, O, LIGHT
from boss_bar import yazi
from m5x7 import en
W, H, G = 200, 132, 6
ODA = load(sys.argv[3], 1); KOR = load(sys.argv[2] + '/EvKoridor.png', 3)
PIL = [sheet('HomePilot', 1)[0]][0]; CO = sheet('PlayerHomeWhite', 16)
alt = lambda d: max(y for _, y in d) + 1
def panel(px, x0, y0, parlak, isik): # isik: (x, y, yarıçap, renk, güç) odanın kendi koordinatında
    c = C(W, H, O)
    for y in range(H):
        for x in range(W):
            v = px[y0 + y][x0 + x] if 0 <= y0 + y < len(px) and 0 <= x0 + x < len(px[0]) else (16, 14, 22)
            v = tuple(min(255, q * parlak + 3) for q in v)
            for a, b, r, k, g in isik:
                d = math.hypot(x0 + x - a, (y0 + y - b) * 1.15) / r
                if d < 1: s = g * round((1 - d) * 6) / 6; v = tuple(min(255, p * (1 + s) + q * s * .13) for p, q in zip(v, X(k)))
            c.a[y][x] = tuple(int(q) for q in v)
    c.x0, c.y0 = x0, y0; return c
def kisi(c, d, x, y, ters=0):
    xs = [a for a, _ in d]; m = (min(xs) + max(xs)) // 2; h = alt(d); x -= c.x0; y -= c.y0
    [c.p(x + i, y + j, mix(c.a[y + j][x + i], '000000', .45)) for i in range(-9, 10) for j in range(-2, 3) if (i / 9) ** 2 + (j / 2.5) ** 2 <= 1 and 0 <= x + i < W and 0 <= y + j < H]
    c.d({((m - a) if ters else (a - m), b - h): v for (a, b), v in d.items()}, x, y)
def balon(c, m, cx, alt_): # televizyon takımı balon, iki satıra kadar
    L = m.split('\n'); w, h = max(map(en, L)) + 13, 11 * len(L) + 7; cx -= c.x0; alt_ -= c.y0; x = max(3, min(W - w - 3, cx - w // 2)); y = alt_ - h - 5
    yuv(c, x - 1, y - 1, w + 2, h + 2, O, 3); yuv(c, x, y, w, h, '4A4658', 3); c.r(x + 3, y, w - 6, 1, '8A86A0'); yuv(c, x + 2, y + 2, w - 4, h - 4, '141A2E', 2); [c.sh(x + 2, q, w - 4, 1, .22) for q in range(y + 3, y + h - 2, 2)]
    for j in range(5): v = 4 - j; c.r(cx - v - 1, y + h + j, 2 * v + 3, 1, O); c.r(cx - v, y + h + j, 2 * v + 1, 1, '4A4658')
    [yazi(c, l, x + 7, y + 1 + 11 * n, LIGHT, 0, None) for n, l in enumerate(L)]
def ok(c, x, y): # hedefin üstünde zıplayan ok
    x -= c.x0; y -= c.y0
    for e, k in ((1, O), (0, 'F0C850')):
        c.r(x - 2 - e, y - 7 - e, 5 + 2 * e, 6 + 2 * e, k)
        for j in range(5 + e): v = 4 + e - j; c.r(x - v, y - 1 + j, 2 * v + 1, 1, k)
def par(c, x, y, k='FFF2B0'): x -= c.x0; y -= c.y0; c.r(x - 3, y, 7, 1, k); c.r(x, y - 3, 1, 7, k)
def cerceve(c, x, y, w, h, k='FFE9A0'): x -= c.x0; y -= c.y0; [c.r(a, b, p, q, k) for a, b, p, q in ((x, y, 6, 1), (x, y, 1, 6), (x + w - 6, y, 6, 1), (x + w - 1, y, 1, 6), (x, y + h - 1, 6, 1), (x, y + h - 6, 1, 6), (x + w - 6, y + h - 1, 6, 1), (x + w - 1, y + h - 6, 1, 6))]
s = 'FFD9A0'; K = []
c = panel(ODA, 184, 98, 1.25, [(327, 176, 70, s, .7)]); ok(c, 326, 146); kisi(c, PIL, 246, 196); kisi(c, CO[0], 296, 204); balon(c, 'Silahını sandığa koydum.\nBaşkaları da var orada.', 246, 158); K.append(c)
c = panel(ODA, 26, 20, 1.25, [(70, 76, 75, s, .7)]); ok(c, 70, 28); kisi(c, PIL, 164, 128); kisi(c, CO[0], 82, 124); balon(c, 'Işıkları buraya verince\ndaha dayanıklı oluyorsun.', 164, 90); K.append(c)
c = panel(KOR, 140, 34, .8, [(243, 90, 80, 'A8C8FF', .5)]); K.append(c)
c = panel(ODA, 184, 40, 1.25, [(316, 84, 70, s, .7)]); c.box(127, 41, 13, 11, '3C4668'); c.r(130, 42, 7, 3, 'C8CCDC'); c.r(129, 47, 9, 4, 'E9E0C8'); ok(c, 317, 72); kisi(c, PIL, 236, 169); kisi(c, CO[0], 290, 166); balon(c, 'Bırakmak istersen disketi al.\nKaldığın yer durur.', 236, 133); K.append(c)
c = panel(ODA, 92, 26, 1.25, [(192, 70, 85, '9CC8FF', .7)]); ok(c, 192, 35); kisi(c, PIL, 252, 142); kisi(c, CO[0], 192, 144); balon(c, 'Hazır olunca televizyona otur.\nBen buradayım.', 246, 104); K.append(c)
c = panel(ODA, 26, 22, 1.25, [(70, 76, 60, s, .55)]); [par(c, *q) for q in ((52, 48), (90, 82), (78, 100))]; cerceve(c, 41, 32, 57, 78); kisi(c, CO[0], 128, 140); K.append(c)
if __name__ == '__main__':
    k = K[2]; KP = sheet('EvKapi', 1)[1]; k.d({(x - min(a for a, _ in KP), y - alt(KP)): v for (x, y), v in KP.items()}, 243 - 18 - k.x0, 106 - k.y0); kisi(k, PIL, 290, 156); kisi(k, CO[0], 243, 134); balon(k, 'Bir de şu kapılara\nbakalım mı?', 290, 118)
    for n, c in enumerate(K): c.r(4, 4, 14, 15, O); c.r(5, 5, 12, 13, 'F0EBDC'); yazi(c, str(n + 1), 11, 3, O, 1, None)
    B = [(20, 20, 30)]; px = [B * (3 * W + 4 * G)] * G
    for r in (K[:3], K[3:]): px = px + [sum((B * G + q for q in rs), []) + B * G for rs in zip(*(c.a for c in r))] + [B * (3 * W + 4 * G)] * G
    save([[tuple(map(int, X(p))) for p in r] for r in px], 'docs/mockups/5d/anamenu/tanitim.png', 3)
