# 14. paketin taslakları: beş boss'un kendi can barı ve balonu → docs/mockups/5d/bar/
# python -B Tools/aseprite/task_5d/esya/boss_bar.py <geçici klasör>
import math, os, sys
sys.path[:0] = ['Tools/aseprite', 'Tools/aseprite/task_5d']
from sahne_ortak import sheet
from menuler import C, X, mix, HUE, tone
from maskot import save
from m5x7 import yaz, en
D = 'docs/mockups/5d/bar/'; os.makedirs(D, exist_ok=True)
O, K1, K2, K3, K4, W = '10121E', '32364E', '4A4F70', '8A8FAE', 'C8CCDC', 'F2F2F2'
def ton(k): return dict(o=mix(k, '000000', .82), d=mix(k, '10101C', .5), m=X(k), l=mix(k, 'FFFFFF', .38), w=mix(k, 'FFFFFF', .8))
def yazi(c, m, x, y, k=W, al=0, golge=O):
    x = int(x - (0, en(m) / 2, en(m))[al])
    if golge: [yaz(lambda a, b: c.p(a, b, golge), m, x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1))]
    yaz(lambda a, b: c.p(a, b, k), m, x, y)
def kes(d, x0, y0, x1, y1): return {(x - x0, y - y0): v for (x, y), v in d.items() if x0 <= x < x1 and y0 <= y < y1}
def kafa(c, d, x, y, k): c.d(d, x, y, 1, tone(k))
def hap(c, x, y, w, h, k, f, son=None, bos='1A1C2A', ters=0): # yuvarlak uçlu cam boru; ters: soldan sağa boşalır
    for j in range(h):
        i = 2 if j in (0, h - 1) else 1 if j in (1, h - 2) else 0
        c.r(x + i, y + j, w - 2 * i, 1, O)
    q = ton(k)
    for j in range(1, h - 1):
        i = 2 if j in (1, h - 2) else 1; n = w - 2 * i; m = max(0, min(n, round((w - 2) * f) - i + 1))
        c.r(x + i, y + j, n, 1, mix(bos, 'FFFFFF', .08 if j == 2 else 0)); c.r(x + i + (n - m) * ters, y + j, m, 1, q['l'] if j <= 2 else q['d'] if j >= h - 3 else q['m'])
        if son and son > f: a = round((w - 2) * son); g = max(0, min(n, a - i + 1) - m); c.r(x + i + (n - m - g if ters else m), y + j, g, 1, W)
        if 0 < m < n: c.p(x + i + (n - m if ters else m - 1), y + j, q['w'])
# ---- Dev: dövüş oyunu barı. Eğik dilimler, iki ucu dikenli omuzluk
def dev(c, x, y, f, son):
    q = ton(HUE['r']); n, dw, h = 10, 17, 11; bx, by = x + 22, y + 10
    for j in range(-3, h + 3): # gövde
        a = (h - j) // 2; L, R = bx + a, bx + a + n * dw + 6; dis = j in (-3, h + 2); c.r(L, by + j, R - L, 1, O)
        if not dis: c.r(L + 1, by + j, R - L - 2, 1, K4 if j == -2 else K3 if j == -1 else K2)
        if 0 <= j < h: c.r(L + 3, by + j, R - L - 6, 1, O)
    for i in range(n):
        for j in range(1, h - 1):
            a = bx + (h - j) // 2 + 4 + i * dw; w = dw - 2; m = max(0, min(w, round((f * n - i) * w))); s = max(0, min(w, round((son * n - i) * w)))
            c.r(a, by + j, w, 1, '241A24'); c.r(a, by + j, s, 1, W); c.r(a, by + j, m, 1, q['l'] if j <= 2 else q['d'] if j >= h - 4 else q['m'])
    for a in (bx + 9, bx + n * dw + 1): c.r(a, by + h, 2, 2, W)
    for sx, m in ((bx + 6, 0), (bx + n * dw - 21, 1)): # omuzluk: kalın plaka, üstünde üç diken
        for i in range(3):
            for j in range(9): v = j // 2; [c.p(sx + 5 + i * 8 + a, by - 13 + j, O if abs(a) == v or j == 0 else W if a < 0 else K4 if a == 0 else K3) for a in range(-v, v + 1)]
        c.r(sx, by - 6, 27, 6, O); c.r(sx + 1, by - 5, 25, 4, K3); c.r(sx + 1, by - 5, 25, 1, K4); c.r(sx + 1, by - 2, 25, 1, K2); [c.p(sx + a, by - 4, W) for a in (3, 23)]
    kafa(c, {q: v for q, v in kes(S_['BossBrawler'][0], 34, 27, 48, 41).items() if q[0] > 1 or q[1] < 9}, bx + n * dw, by - 1, HUE['r']) # sağ uçta yumruğu
    kafa(c, kes(S_['BossBrawler'][0], 14, 0, 35, 21), x + 1, y + 1, HUE['r']); yazi(c, 'DEV', bx + 8, by + h + 1)
# ---- Vezir: kale suru, sekiz kare; her karede bir piyon, gidince kare kararır
PIYON = ['..XX..', '.XXXX.', '.XXXX.', '..XX..', '..XX..', '.XXXX.', 'XXXXXX']
def piyon(c, x, y, k, isik):
    q = {(i, j) for j, r in enumerate(PIYON) for i, v in enumerate(r) if v == 'X'}
    [c.p(x + i + a, y + j + b, O) for i, j in q for a, b in ((1, 0), (-1, 0), (0, -1), (0, 1))]; [c.p(x + i, y + j, isik if i < 3 and j < 3 else k) for i, j in q]
def vezir(c, x, y, f, son):
    q = ton(HUE['b']); n, dw = 8, 20; bx, by = x + 21, y + 11
    c.r(bx - 1, by - 1, n * dw + 6, 14, O); c.r(bx, by, n * dw + 4, 12, K3); c.r(bx, by, n * dw + 4, 1, K4); c.r(bx, by + 10, n * dw + 4, 2, K2)
    for i in range(n):
        a = bx + 2 + i * dw; v = f * n - i; w = dw - 1; m = max(0, min(w, round(v * w))); s = max(0, min(w, round((son * n - i) * w)))
        c.r(a, by + 2, w, 8, O); acik = i % 2 == 0; r = (q['l'], q['m'], q['d']) if acik else (q['m'], q['d'], mix(q['d'], '000000', .35))
        c.r(a + 1, by + 3, w - 2, 6, '1E2234' if acik else '161928'); c.r(a + 1, by + 3, min(s, w - 2), 6, W); [c.r(a + 1, by + 3 + b, min(m, w - 2), d, r[z]) for b, d, z in ((0, 1, 0), (1, 3, 1), (4, 2, 2))]
        if v > 0: piyon(c, a + 7, by - 7, K4, W)
        else: c.r(a + 6, by - 2, 8, 2, O); c.r(a + 7, by - 1, 6, 1, K2)
    tx = bx + n * dw + 1 # kule
    c.r(tx, by - 9, 17, 25, O); c.r(tx + 1, by - 3, 15, 18, K3); c.r(tx + 1, by - 3, 4, 18, K4); c.r(tx + 12, by - 3, 4, 18, K2)
    for a in (1, 7, 13): c.r(tx + a, by - 8, 3, 6, K4 if a < 13 else K3)
    c.r(tx + 4, by - 9, 3, 4, SKY); c.r(tx + 10, by - 9, 3, 4, SKY); c.r(tx + 4, by - 5, 3, 1, O); c.r(tx + 10, by - 5, 3, 1, O); c.r(tx + 7, by + 3, 3, 7, O); c.r(tx + 7, by + 2, 3, 1, O)
    kafa(c, kes(S_['BossQueen'][0], 11, 0, 32, 22), x, y + 1, HUE['b']); yazi(c, 'VEZİR', bx + 5, by + 12)
# ---- Yarışçı: devir göstergesi. Çubuklar sağa doğru uzar, sonda damalı bayrak
def yarisci(c, x, y, f, son):
    q = ton(HUE['y']); n = 40; bx, by = x + 28, y + 22; Hh = lambda i: 5 + round(13 * (i / n) ** 1.35)
    for i in range(-1, n * 4 + 3): h = Hh(max(0, min(n - 1, i / 4))) + 3; c.r(bx + i, by - h, 1, h + 3, O); c.p(bx + i, by - h + 1, K3); c.p(bx + i, by + 1, K2); c.p(bx + i, by - h, O)
    for i in range(n):
        h = Hh(i); on, gec = (i + .5) / n <= f, (i + .5) / n <= son; a = bx + 1 + i * 4; kir = i % 10 == 9
        c.r(a, by - h, 3, h, '26241E'); 
        if on: c.r(a, by - h, 3, h, q['m']); c.r(a, by - h, 3, 2, q['w']); c.r(a, by - 2, 3, 2, q['d']); c.r(a + 2, by - h + 2, 1, h - 4, mix(q['m'], q['d'], .5))
        elif gec: c.r(a, by - h, 3, h, W)
    fx = bx + n * 4 + 3; c.r(fx, by - 23, 2, 27, O); c.r(fx, by - 22, 1, 25, K4) # bayrak
    for i in range(5):
        for j in range(4): dy = (0, 1, 1, 0, -1)[i]; c.r(fx + 2 + i * 4, by - 22 + j * 4 + dy, 4, 4, W if (i + j) % 2 else O)
    for i in range(5): dy = (0, 1, 1, 0, -1)[i]; c.r(fx + 2 + i * 4, by - 23 + dy, 4, 1, O); c.r(fx + 2 + i * 4, by - 6 + dy, 4, 1, O)
    c.r(fx + 22, by - 23, 1, 17, O)
    mx, my, R = x + 11, y + 14, 17 # kadran: içinde kendi yüzü, ibre canla iner
    for a in range(-R - 2, R + 3):
        for b in range(-R - 2, R + 3):
            u = math.hypot(a, b)
            if u <= R + 1.6: c.p(mx + a, my + b, O if u > R + .6 else (K4 if a + b < 0 else K2) if u > R - 1.4 else O if u > R - 2.4 else '26241E')
    kafa(c, {(a, b): v for (a, b), v in kes(S_['BossRacer'][6], 9, 19, 39, 48).items() if math.hypot(a - 15, b - 15) < R - 2}, mx - 15, my - 15, HUE['y'])
    yazi(c, 'YARIŞÇI', bx + 5, by + 2)
# ---- Mantar: uzun sap. Dolu ucunda yaprak, üstünde yavru mantarlar; can geçince solarlar
def mini(c, x, y, k, canli, b):
    q = ton(k) if canli else dict(l=K3, m=K2, d=K1, w=K3); y += 0 if canli else 2; w = 5 + b
    c.r(x - 2, y - 4, 5, 5, O); c.r(x - 1, y - 4, 3, 5, 'E8E0CC' if canli else K2)
    for j, r in enumerate((w - 3, w - 1, w, w)): c.r(x - r - 1, y - 9 + j, 2 * r + 3, 1, O); c.r(x - r, y - 9 + j, 2 * r + 1, 1, (q['l'], q['m'], q['m'], q['d'])[j])
    c.r(x - w + 3, y - 10, 2 * w - 5, 1, O); c.r(x - w, y - 5, 2 * w + 1, 1, O)
    c.r(x - 3, y - 8, 2, 2, q['w']); c.r(x + 2, y - 7, 2, 1, q['w'])
def mantar(c, x, y, f, son):
    q = ton(HUE['g']); bx, by, w = x + 40, y + 13, 164
    for i, b in ((.14, 0), (.33, 1), (.52, 0), (.71, 1), (.9, 0)): mini(c, bx + round(w * i), by + 1, HUE['g'], i <= f, b)
    hap(c, bx - 6, by, w + 6, 12, HUE['g'], f, son, '1C2620')
    for i in range(9): a = bx + 8 + i * 18; ((a - bx) / w < f) and c.r(a, by + 2, 1, 7, q['d']) # boğumlar
    for a, s in ((bx + 30, 1), (bx + 84, -1), (bx + 128, 1)): # alttan sarkan yaprak
        for j in range(5): L = (6, 5, 4, 2, 1)[j]; c.r(a if s > 0 else a - L, by + 11 + j, L + 1, 1, O); L > 1 and c.r(a + 1 if s > 0 else a - L + 1, by + 11 + j, L - 1, 1, q['m'] if j < 2 else q['d'])
    e = bx + w - 1 # kıvrık kök
    for a, b in ((0, 5), (1, 5), (2, 5), (3, 6), (4, 7), (5, 8), (5, 9), (5, 10), (4, 11), (3, 12), (2, 12), (1, 11)): c.r(e + a - 1, by + b - 1, 4, 4, O)
    for a, b in ((0, 5), (1, 5), (2, 5), (3, 6), (4, 7), (5, 8), (5, 9), (5, 10), (4, 11), (3, 12), (2, 12), (1, 11)): c.r(e + a, by + b, 2, 2, K2 if f < 1 else q['m'])
    kafa(c, {(a, b): v for (a, b), v in kes(S_['BossShroom'][0], 0, 0, 48, 36).items() if b < 22 or 12 <= a < 36 and (b < 34 or 14 <= a < 34)}, x - 4, y - 3, HUE['g']); yazi(c, 'MANTAR', bx + 40, by + 11)
# ---- Çekirdek: anakart. Ortada kendisi, iki yanda dört tüp; o anki renk boşalır
def cekirdek(c, x, y, asama, f, son):
    k = 'rbyg'; cx, by = x + 105, y + 8; hu = HUE[k[asama]]; yer = (cx - 105, cx - 64, cx + 25, cx + 66)
    for a in range(4): # devre yolları
        ux = yer[a] + 19; ren = HUE[k[a]] if a == asama else K2; c.r(ux, by + 11, 1, 6, ren); c.r(min(ux, cx), by + 17 + a % 2 * 0, abs(ux - cx), 1, ren) if a == asama else None; c.r(ux - 1, by + 16, 3, 3, ren)
    for a in range(4):
        d = 0 if a < asama else 1 if a > asama else f; hap(c, yer[a], by, 39, 11, HUE[k[a]], d, son if a == asama else None, ters=1)
        for ex in (yer[a] - 1, yer[a] + 35): c.r(ex, by - 1, 6, 13, O); c.r(ex + 1, by, 4, 11, K3); c.r(ex + 1, by, 1, 11, K4); c.r(ex + 4, by, 1, 11, K2)
        if a < asama: [c.p(yer[a] + 14 + i, by + 2 + j, K4) for i, j in ((0, 0), (1, 1), (1, 2), (2, 3), (4, 3), (3, 4), (5, 5), (5, 6), (6, 0), (6, 1), (5, 2))] # çatlak
    kafa(c, kes(S_['BossCekirdek'][0], 0, 0, 48, 31), cx - 24, y - 2, hu); yazi(c, 'ÇEKİRDEK', cx, by + 21, W, 1)
# ---- Çekirdek'in kendi yüzü (son aşama): dört tüp boş, canı ortadaki yüzde. Can azaldıkça yüz parça parça söner, araları çatlar
def kendi(c, x, y, f, son):
    cx, by = x + 105, y + 8
    for a, u in enumerate((cx - 105, cx - 64, cx + 25, cx + 66)):
        c.r(u + 19, by + 11, 1, 6, K2); c.r(u + 18, by + 16, 3, 3, K2); hap(c, u, by, 39, 11, HUE['rbyg'[a]], 0)
        for ex in (u - 1, u + 35): c.r(ex, by - 1, 6, 13, O); c.r(ex + 1, by, 4, 11, K3); c.r(ex + 1, by, 1, 11, K4); c.r(ex + 4, by, 1, 11, K2)
        [c.p(u + 14 + i, by + 2 + j, K4) for i, j in ((0, 0), (1, 1), (1, 2), (2, 3), (4, 3), (3, 4), (5, 5), (5, 6), (6, 0), (6, 1), (5, 2))]
    d = kes(S_['BossCekirdek'][0], 0, 0, 48, 31); kafa(c, d, cx - 24, y - 2, 'D8DCE4')
    # parçalar: merkezlerine en yakın pikseller; dıştan içe söner, son sönen gözlerin arası
    M = ((5, 6), (43, 5), (4, 25), (44, 26), (15, 2), (33, 3), (14, 28), (34, 28), (9, 15), (39, 15), (18, 21), (30, 22), (18, 11), (30, 11), (24, 16)); n = len(M)
    yak = lambda q: min(range(n), key=lambda i: (q[0] - M[i][0]) ** 2 + 1.6 * (q[1] - M[i][1]) ** 2)
    P = {q: yak(q) for q in d}
    for q, i in P.items():
        son_can = 1 - (i + 1) / n; a, b = cx - 24 + q[0], y - 2 + q[1]; kenar = any(P.get((q[0] + u, q[1] + v), i) != i for u, v in ((1, 0), (0, 1)))
        if kenar and f <= son_can + .12: c.p(a, b, O) # önce çatlar
        if f <= son_can: c.p(a, b, W if son > son_can else O if kenar else mix(''.join('%02X' % int(z) for z in d[q]), '12141F', .8))
# ---- Balonlar: her boss'un kendi biçimi
def balon(c, tip, m, cx, alt, k):
    q = ton(k); L = m.split('\n'); w = max(en(l) for l in L) + 14; h = 11 * len(L) + 8; x, y = int(cx - w / 2), alt - h - (11 if tip == 'dev' else 7); zem = '151A2B'; ic, dis = set(), set()
    def koy(a, b): ic.add((a, b))
    if tip == 'dev': # çığlık: testere kenar
        for i in range(-6, w + 6):
            for j in range(-5, h + 5):
                a, b = max(0, -i, i - w + 1), max(0, -j, j - h + 1); u, v = abs((i + 60) % 10 - 5), abs((j + 60) % 8 - 4)
                if (b <= u and not a) or (a <= v and not b): koy(x + i, y + j)
    elif tip == 'vezir': # satranç kutusu: çentikli köşe
        for i in range(w):
            for j in range(h):
                a, b = min(i, w - 1 - i), min(j, h - 1 - j)
                if not (a < 3 and b < 3): koy(x + i, y + j)
    elif tip == 'yarisci': # hız: eğik, arkasında çizgiler
        for j in range(h): [koy(x + i + (h - j) // 3 - h // 6, y + j) for i in range(w)]
    elif tip == 'mantar': # tombul, dalgalı
        for i in range(w):
            for j in range(-2, h + 2):
                a, b = min(i, w - 1 - i), min(j, h - 1 - j); s = 1.6 * math.sin(i * .42)
                if a + max(b, -2) >= 5 - (b > 2) * 9 and b >= s - 1: koy(x + i, y + j)
    else: # bozuk ekran: satırlar yana kaymış
        for j in range(h): s = {3: 3, 4: 3, h - 6: -4, h - 5: -4, h - 4: -4}.get(j, 0); [koy(x + i + s, y + j) for i in range(w)]
    for j in range(8): v = (7 - j) // 2; [koy(int(cx) + a - (j // 2 if tip != 'dev' else 0), y + h - 2 + j + 4 * (tip == 'dev')) for a in range(-v, v + 1)]
    for a, b in ic: [dis.add((a + i, b + j)) for i in (-1, 0, 1) for j in (-1, 0, 1) if (a + i, b + j) not in ic]
    for a, b in dis:
        for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1)): (a + i, b + j) not in ic and (a + i, b + j) not in dis and c.p(a + i, b + j, O)
    if tip == 'cekirdek': [c.p(a - 2, b, HUE['r']) for a, b in dis]; [c.p(a + 2, b, HUE['b']) for a, b in dis]
    [c.p(a, b, zem) for a, b in ic]; [c.p(a, b, q['l']) for a, b in dis]
    if tip == 'vezir': [c.r(x + a, y + b, 1, 1, q['l']) for a in (4, w - 5) for b in (4, h - 5)]
    if tip == 'yarisci': [c.r(x - 14 - 5 * (i % 2), y + 5 + i * 5, 10 + 5 * (i % 2), 1, q['l']) for i in range(h // 5 - 1)]
    for i, l in enumerate(L): yazi(c, l, x + w / 2, y + 1 + i * 11, 'F0EBDC', 1, None)
S_ = {n: sheet(n, 48) for n in ('BossBrawler', 'BossQueen', 'BossRacer', 'BossShroom', 'BossCekirdek', 'Player')}; SKY = '14141E'
ODA = dict(dev='Dev', vezir='Vezir', yarisci='Yarisci', mantar='Mantar', cekirdek='Cekirdek')
def zemin(n):
    if ('BossRoom' + n) not in S_: S_['BossRoom' + n] = sheet('BossRoom' + n, 608)
    return S_['BossRoom' + n][0]
SERIT = []
def sahne(ad, kod, spr, kare, k, soz, bar):
    c = C(480, 270, '14141E'); z = zemin(ODA[kod]); hu = HUE[k]
    for (a, b), v in z.items(): c.p(a - 64, b - 40, v)
    c.d(S_[spr][kare], 216, 112, 1, tone(hu)); [c.sh(224, 160, 32, 3, .35)]
    P = {q: v for q, v in S_['Player'][0].items()}; mx = min(a for a, _ in P); c.d(P, 236 - mx, 200)
    c.sh(0, 0, 480, 46, .35); bar(c, 135); balon(c, kod, soz, 240, 112, hu); SERIT.extend(r[112:368] for r in c.a[:46]); save([[tuple(map(int, p)) for p in r] for r in c.a], D + ad, 3)
if __name__ == '__main__':
    sahne('1_dev.png', 'dev', 'BossBrawler', 0, 'r', 'Bağırsanıza!\nNeden bağırmıyorsunuz?', lambda c, x: dev(c, x, 5, .62, .72))
    sahne('2_vezir.png', 'vezir', 'BossQueen', 0, 'b', 'O kare benim.', lambda c, x: vezir(c, x, 7, .62, .72))
    sahne('3_yarisci.png', 'yarisci', 'BossRacer', 6, 'y', 'Kaçıncı tur bu?', lambda c, x: yarisci(c, x, 6, .62, .72))
    sahne('4_mantar.png', 'mantar', 'BossShroom', 0, 'g', 'Bu sefer ben zıplıyorum.', lambda c, x: mantar(c, x, 6, .62, .7))
    sahne('5_son_boss.png', 'cekirdek', 'BossCekirdek', 0, 'b', 'Sıra sende.\nHep sende olacak.', lambda c, x: cekirdek(c, x, 6, 1, .6, .75))
    save([[tuple(map(int, p)) for p in r] for r in SERIT], D + '0_hepsi.png', 4)
