# 14. paketin konuşma kutusu taslakları: A televizyon, B kaset etiketi, C oyun kartuşu → docs/mockups/5d/bar/
# python -B Tools/aseprite/task_5d/esya/konusma.py <geçici klasör> <oda png klasörü>. Zemin: p_gece.png (384x240)
import os, sys
sys.path[:0] = ['Tools/aseprite', 'Tools/aseprite/task_5d']
from sahne_ortak import sheet
from menuler import C, X, mix
from donus import load
from maskot import save
from boss_bar import yazi, D
from m5x7 import yaz, en
O, INK, LIGHT = '10121E', '151A2B', 'F0EBDC'
YUZ = {n: sheet(n, 30) for n in ('HomePilotYuz', 'HomeCocukYuzRenk', 'HomeCocukYuz')}
def yuv(c, x, y, w, h, k, r=2): # köşesi yuvarlak dolgu
    for j in range(h): b = min(j, h - 1 - j); i = max(0, r - b) if b < r else 0; c.r(x + i, y + j, w - 2 * i, 1, k)
def ok(c, x, y, k): [c.r(x + i, y + i, 7 - 2 * i, 1, k) for i in range(4)]
def bant(c, x, y, m, k='E8DFC4', ink='3A3440', egim=1): # maskeleme bandına yazılmış isim
    w = en(m) + 10
    for i in range(w): d = (i * 2 // w) * egim; c.r(x + i, y + d, 1, 11, k); c.p(x + i, y + d, mix(k, 'FFFFFF', .4)); c.p(x + i, y + 10 + d, mix(k, '000000', .25))
    [c.p(a, y + j, mix(k, '000000', .15)) for j in range(1, 10, 2) for a in (x, x + w - 1)]; yazi(c, m, x + 5, y - 1, ink, 0, None)
def yuz(c, n, i, x, y, w=30, h=28): c.d({q: v for q, v in YUZ[n][i].items() if q[0] < w and q[1] < h}, x, y)
# ---- A: televizyon. Yüz küçük bir ekranda, yanında yazının aktığı cam; kasada düğmeler
def kutu_a(c, ad, n, i, m, sag=0):
    x, y, w, h = 56, 178, 272, 54; yuv(c, x - 1, y - 1, w + 2, h + 2, O, 3); yuv(c, x, y, w, h, '4A4658', 3); c.r(x + 3, y, w - 6, 1, '8A86A0'); c.r(x + 3, y + 1, w - 6, 1, '5E5A70'); c.r(x + 2, y + h - 3, w - 4, 2, '2E2B3A')
    fx = x + w - 48 if sag else x + 6; tx = x + 6 if sag else x + 52; tw = 214 # ekranlar
    for a, b in ((fx, 42), (tx, tw)): yuv(c, a, y + 5, b, 40, O, 3); yuv(c, a + 1, y + 6, b - 2, 38, '2A3350', 3); yuv(c, a + 3, y + 8, b - 6, 34, '141A2E', 3)
    yuz(c, n, i, fx + 6, y + 11)
    for a, b in ((fx, 42), (tx, tw)): [c.sh(a + 3, q, b - 6, 1, .22) for q in range(y + 9, y + 42, 2)]; c.r(a + 5, y + 8, 7, 1, '6A7AA8'); c.r(a + 4, y + 9, 1, 4, '6A7AA8')
    for j, l in enumerate(m.split('\n')): yazi(c, l, tx + 11, y + 12 + 12 * j, LIGHT, 0, None)
    ok(c, tx + tw - 15, y + 36, LIGHT); [c.r(x + 100 + q * 4, y + h - 5, 2, 2, '1C1A26') for q in range(18)] # hoparlör
    c.r(x + w - 12, y + h - 6, 4, 3, 'E8505A'); bant(c, fx - 2 if not sag else fx + 44 - en(ad) - 10, y - 6, ad)
# ---- B: kaset etiketi. Kâğıt etiket, renk şeridi, elle yazılmış isim; yüz kasetin penceresinde
def kutu_b(c, ad, n, i, m, sag=0, serit='4E9A8C'):
    x, y, w, h = 56, 178, 272, 54; yuv(c, x - 1, y - 1, w + 2, h + 2, O, 3); yuv(c, x, y, w, h, '2C2A36', 3); c.r(x + 3, y, w - 6, 1, '5C586C'); c.r(x + 3, y + h - 2, w - 6, 1, '1C1A24')
    [(c.r(a, b, 3, 3, O), c.p(a + 1, b + 1, '8A86A0')) for a in (x + 3, x + w - 6) for b in (y + 3, y + h - 6)] # vidalar
    ex, ew = x + 9, w - 18; c.r(ex, y + 5, ew, h - 10, 'EDE3C8'); c.r(ex, y + 5, ew, 1, 'FFF8E4'); c.r(ex, y + h - 6, ew, 1, 'BFAE88'); c.r(ex, y + 18, ew, 2, serit); c.r(ex, y + 21, ew, 1, serit)
    [c.r(ex + 3, y + 34 + 12 * j, ew - 6, 1, 'D2C5A2') for j in range(2)]
    fx = x + w - 47 if sag else x + 13; yuv(c, fx, y + 8, 36, 38, O, 3); yuv(c, fx + 1, y + 9, 34, 36, '3A3648', 3); c.r(fx + 3, y + 13, 30, 28, '1A1E30'); yuz(c, n, i, fx + 3, y + 13)
    tx = ex + 6 if sag else fx + 42; yazi(c, ad, tx, y + 5, '3A3440', 0, None)
    for j, l in enumerate(m.split('\n')): yazi(c, l, tx, y + 23 + 12 * j, '2C2430', 0, None)
    ok(c, x + w - 60 if sag else x + w - 20, y + h - 13, '2C2430')
# ---- C: oyun kartuşu. Üstü tırtıklı kart, koyu etiket, altında bakır uçlar
def kutu_c(c, ad, n, i, m, sag=0):
    x, y, w, h = 56, 178, 272, 54; yuv(c, x - 1, y - 1, w + 2, h + 2, O, 2); yuv(c, x, y, w, h, '8C8A98', 2); c.r(x + 2, y, w - 4, 1, 'C4C2CE'); c.r(x + 1, y + h - 8, w - 2, 7, '6A6878')
    [c.r(a + q * 4, y + 2, 2, 5, '6A6878') for a in (x + 6, x + w - 34) for q in range(7)]
    [(c.r(x + 24 + q * 9, y + h - 6, 6, 6, 'C89A48'), c.r(x + 24 + q * 9, y + h - 6, 6, 1, 'F0D088')) for q in range(25)]
    ex, ew = x + 6, w - 12; yuv(c, ex, y + 9, ew, 37, O, 2); yuv(c, ex + 1, y + 10, ew - 2, 35, INK, 2); fx = x + w - 42 if sag else x + 10
    c.r(fx, y + 12, 32, 31, '0E1120'); yuz(c, n, i, fx + 1, y + 13); tx = ex + 7 if sag else fx + 39
    for j, l in enumerate(m.split('\n')): yazi(c, l, tx, y + 14 + 12 * j, LIGHT, 0, None)
    ok(c, x + w - 56 if sag else x + w - 20, y + 38, LIGHT); q = en(ad) + 14; a = x + 44 if not sag else x + w - 44 - q; yuv(c, a, y - 4, q, 13, O, 2); yuv(c, a + 1, y - 3, q - 2, 11, 'B8434A', 2); c.r(a + 3, y - 3, q - 6, 1, 'E8808A'); yazi(c, ad, a + 7, y - 4, 'FFF1D0', 0, None)
def sahne():
    z = load(sys.argv[1].rsplit('/', 1)[0] + '/p_gece.png', 1); c = C(len(z[0]), len(z), '000000'); c.a = [[tuple(p) for p in r] for r in z]; return c
def balon_ev(c, tur, m, cx, alt): # oynarken baştaki küçük balon, kutuyla aynı takım
    w, h = en(m) + 14, 17; x, y = int(cx - 14), alt - h - 5; k = dict(a=('4A4658', '141A2E', LIGHT, '8A86A0'), b=('2C2A36', 'EDE3C8', '2C2430', '5C586C'), c=('8C8A98', INK, LIGHT, 'C4C2CE'))[tur]
    yuv(c, x - 1, y - 1, w + 2, h + 2, O, 3); yuv(c, x, y, w, h, k[0], 3); c.r(x + 3, y, w - 6, 1, k[3]); yuv(c, x + 2, y + 2, w - 4, h - 4, k[1], 2)
    if tur == 'a': [c.sh(x + 2, q, w - 4, 1, .22) for q in range(y + 3, y + h - 2, 2)]
    if tur == 'b': c.r(x + 3, y + h - 4, w - 6, 1, '4E9A8C')
    for j in range(5): v = 4 - j; c.r(cx - v - 1, y + h + j, 2 * v + 3, 1, O); c.r(cx - v, y + h + j, 2 * v + 1, 1, k[0])
    yazi(c, m, x + 7, y + 1 - (tur == 'b'), k[2], 0, None)
if __name__ == '__main__':
    for tur, f, ad in (('a', kutu_a, 'A_televizyon'), ('b', kutu_b, 'B_kaset'), ('c', kutu_c, 'C_kartus')):
        P = sheet('HomePilot', 1)[0]; kare = []
        for q in range(2):
            c = sahne()
            if q: f(c, 'Sen', 'HomeCocukYuzRenk', 0, 'Dolarsa açılır mı?', 1); balon_ev(c, tur, 'Bu taraftan!', 250, 118)
            else: f(c, 'Bulut', 'HomePilotYuz', 0, 'Silahını sandığa koydum.\nBaşkaları da var orada.')
            kare.append(c)
        G = [(24, 22, 30)]; px = [a + G * 6 + b for a, b in zip(kare[0].a, kare[1].a)]
        save([[tuple(map(int, p)) for p in r] for r in px], f'{D}konusma_{ad}.png', 2)
