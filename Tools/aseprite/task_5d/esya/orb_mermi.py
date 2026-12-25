# Taslak: yerdeki orb'lar + menü ikonları (üç yön) ve düşman mermileri.
# python Tools/aseprite/task_5d/esya/orb_mermi.py <geçici klasör> <oda png klasörü> → docs/mockups/5d/orb/
import math, os
from yeni_silah import *
D = 'docs/mockups/5d/orb/'; os.makedirs(D, exist_ok=True)
KS, BOY = 'rbyg', (7, 9, 11, 13)
def renk(k): h = X(HUE[k]); t = dict(W=mix(h, 'FFFFFF', .82), L=mix(h, 'FFFFFF', .3), M=h, D=mix(h, '000000', .42), K=mix(h, '000000', .68)); return lambda v: t.get(v, (22, 18, 28))
def cevre(d): return {**{(x + a, y + b): 'O' for x, y in d for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + a, y + b) not in d}, **d}
def koyr(c, d, x, y, k): f = renk(k); [c.p(round(x) + i, round(y) + j, f(v)) for (i, j), v in d.items()]
def ic(k, x, y, r): # menüdeki dört şekil: üçgen, damla, baklava, kare. r: yarıçap
    if k == 'r': return -r <= y <= r * .8 and abs(x) <= (y + r) * .62 + .35
    if k == 'b': return math.hypot(x, y - r * .22) <= r * .82 or -r <= y < 0 and abs(x) <= (y + r) * .72 + .3
    if k == 'y': return abs(x) + abs(y) <= r + .3
    return max(abs(x), abs(y)) <= r * .86 and abs(x) + abs(y) <= r * (1.42 if r > 4 else 1.72)
def tas(k, n, f=0): # kesme taş: ortası parlak yüz, sol üst ışık, sağ alt gölge
    r = n / 2; d = {}; R = int(r) + 1
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            if not ic(k, x, y, r): continue
            q = r * .52
            if ic(k, x, y, q): v = 'W' if x + y < (-q * .3 if not f else q * .5) else 'L'
            else: v = 'L' if x + y < -r * .35 else 'D' if x + y > r * .45 else 'M'
            d[x, y] = v
    return cevre(d)
def misket(k, n, f=0): # cam misket: içinde kıvrılan renk şeridi
    r = n / 2; d = {}; R = int(r) + 1
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            m = math.hypot(x, y)
            if m > r: continue
            w = .5 + f * .5; u, z = (x * math.cos(w) + y * math.sin(w)) / r, (y * math.cos(w) - x * math.sin(w)) / r; e = abs(u - .16 * math.sin(z * 4)) # içindeki yaprak
            v = 'D' if m > r * .7 and x + y > 0 else 'M'
            if e < .46 * (1 - z * z) - .06 and m < r * .84: v = 'W' if e < .16 * (1 - z * z) else 'L'
            if m > r * .7 and x + y > r * .95 and m < r * .95: v = 'L'
            d[x, y] = v
    g = -round(r * .45); d[g, g] = 'W'; n > 8 and d.update({(g + 1, g): 'W', (g, g + 1): 'W'}); n > 12 and d.update({(g + 1, g + 1): 'W', (g - 1, g + 1): 'W'}); return cevre(d)
def jeton(k, n, f=0): # atari jetonu: üstünde rengin şekli; döner
    r = n / 2 + .3; d = {}; R = int(r) + 1; w = (1, .62, .22, .62)[f]
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            u = x / w; m = math.hypot(u, y)
            if m > r: continue
            v = 'L' if m > r * .74 and u + y < 0 else 'D' if m > r * .74 else 'M'
            if m <= r * .74 and ic(k, u, y, r * .56): v = 'W'
            d[x, y] = v
    return cevre(d)
YON = [('A: KESME TAŞ', tas), ('B: CAM MİSKET', misket), ('C: ATARİ JETONU', jeton)]
def orb_sayfa():
    c = C(484, 3 * 128 + 4, '14131C')
    for n, (ad, F) in enumerate(YON):
        oy = 4 + n * 128; c.r(4, oy, 476, 124, '22242E'); c.t(ad, 10, oy + 6)
        for i, k in enumerate(KS): # dört boy
            for j, b in enumerate(BOY): d = F(k, b); [c.r(14 + j * 40 + (x + 8) * 2, oy + 18 + i * 26 + (y + 6) * 2, 2, 2, renk(k)(v)) for (x, y), v in d.items()]
        a = zemin([]); # arenada gerçek boyunda
        for i, k in enumerate(KS):
            for j, b in enumerate(BOY): x, y = 74 + j * 32 + i % 2 * 9, 22 + i * 21; isik(a, x, y, 9 + b, HUE[k], .3); koyr(a, F(k, b, j % 2), x, y, k)
        cocuk(a, 34, 52, 'r')
        for y in range(H):
            for x in range(W): c.p(186 + x, oy + 6 + y, a.a[y][x])
        for i, (k, v) in enumerate(zip(KS, (87, 142, 30, 55))): c.t(str(v), 424, oy + 24 + i * 22); [c.r(404 + x, oy + 28 + i * 22 + y, 1, 1, renk(k)(q)) for (x, y), q in F(k, 7).items()]
        c.t('MENÜ', 400, oy + 8, '9A98A8')
    return c
def parca(rows, ox=None): # uç sağda; ortası (0, 0)
    h, w = len(rows), len(rows[0]); return cevre({(i - w // 2, j - h // 2): v for j, r in enumerate(rows) for i, v in enumerate(r) if v != '.'})
MERMI = [ # (düşman, tuval, renk, ad, iki kare)
 ('Shooter', 24, 'r', 'NİŞANCI', ['.DMML..', 'DMLLWW.', 'KDMLWWW', 'DMLLWW.', '.DMML..'], ['..DML..', '.DMLWW.', 'DKMLWWW', '.DMLWW.', '..DML..']),
 ('GuardianShooter', 48, 'b', 'AĞIR NİŞANCI', ['DM.......', '.DMMMLL..', 'KKMLLLWW.', '.KMLWWWWW', 'KKMLLLWW.', '.DMMMLL..', 'DM.......'], ['.DM......', '.DMMMLL..', '.KMLLLWW.', 'KKMLWWWWW', '.KMLLLWW.', '.DMMMLL..', '.DM......']),
 ('Orbiter', 24, 'y', 'UÇAN DAİRE', ['..MLL..', '.MLWWL.', 'DLW.KWL', 'DLWKKWL', 'DLW.KWL', '.MLWWL.', '..MLL..'], ['..LLM..', '.LWWWM.', 'LWK..LD', 'LWK.KLD', 'LWK..LD', '.LWWWM.', '..LLM..']),
 ('Blinker', 24, 'g', 'HAYALET', ['....DMM..', '..DMMLLL.', '.KDMLWWWL', 'K.DMLWWWL', '..DMMLLL.', '....DMM..'], ['...DDMM..', '.KDMMLLL.', 'K.DMLWWWL', '.KDMLWWWL', '...DMLLL.', '....DMM..']),
 ('GuardianRunner', 48, 'r', 'TOPÇU ŞÖVALYE', ['...M...', '.MLLLD.', '.LWWLM.', 'MLWWLMD', '.LLLMM.', '.DMMMD.', '...D...'], ['M.....D', '.MLLLM.', '.LWWLM.', '.LWWLM.', '.LLLMM.', '.MMMMD.', 'D.....D']),
 ('BossKoc', 64, 'r', 'KOÇ', ['.MLL....', 'MLWWLL..', 'LW..LWL.', 'LW...LWL', 'ML....LW', '.D....ML', '.....DM.'], ['..DM....', '.ML.....', 'ML....D.', 'LW....ML', 'LWL..LWL', '.LWWWWL.', '..LLLM..']),
 ('BossGozcu', 64, 'b', 'GÖZCÜ', ['..MLLL..', '.LWWWWL.', 'MWWWKKWL', 'LWWKKKKW', 'LWWKKLKW', 'MWWWKKWL', '.LWWWWL.', '..MLLM..'], ['..MLLL..', '.MLLLLM.', 'MWWWWWWL', 'LWWKKKKW', 'LWWKKLKW', 'MWWWWWWL', '.MLLLLM.', '..MLLM..']),
 ('BossKovan', 64, 'y', 'FÜZECİ', ['K.......', 'KDMMLL..', '.WMLLWW.', 'WLMLWWWW', '.WMLLWW.', 'KDMMLL..', 'K.......'], ['K.......', 'KDMMLL..', 'WWMLLWW.', '.WMLWWWW', 'WWMLLWW.', 'KDMMLL..', 'K.......']),
 ('BossSpor', 64, 'g', 'MANTAR', ['..ML.LM.', '.LWLMLWL', 'MLLLLMLM', '.MLWWLM.', 'MLLWWLLM', 'LWLLLMLL', 'MLM.MLMD', '.D...M..'], ['.ML..M..', 'LWLMLWL.', 'MLLLLLMM', 'DMLWWLLL', '.LLWWLLM', 'MWLLLLMD', 'LLMLWLM.', '.M..LM..']),
 ('BossCekirdek', 64, 'b', 'ÇEKİRDEK', ['L..M....', '.LWWL..M', '..LWWLW.', 'MLWWWWL.', '.LWWWWLM', '.WLWWL..', 'M..LWWL.', '....M..L'], ['...LM..L', 'M.LWL.W.', '.WLWWLL.', '..WWWWLM', 'MLWWWW..', '.LLWWLW.', '.W.LWL.M', 'L..ML...'])]
def don(d, a): # mermi yönüne çevrilir
    o = {}; ca, sa = math.cos(a), math.sin(a)
    for y in range(-9, 10):
        for x in range(-9, 10):
            v = d.get((round(x * ca + y * sa), round(-x * sa + y * ca)))
            if v and v != 'O': o[x, y] = v
    return cevre(o)
def mermi_sayfa():
    c = C(484, 330, '14131C'); eski = parca(['.MMMM.', 'MMMMMM', 'MMWWMM', 'MMWWMM', 'MMMMMM', '.MMMM.'])
    c.t('ŞU AN: HEPSİ AYNI', 8, 7, '9A98A8'); [koyr(c, {q: v for q, v in eski.items() if v != 'O'}, 130 + i * 14, 10, k) for i, k in enumerate(KS)]
    for i, (n, s, k, ad, a, b) in enumerate(MERMI):
        x, y = 4 + i % 5 * 96, 20 + i // 5 * 96; c.r(x, y, 92, 92, '22242E'); c.t(ad, x + 46, y + 81, CREAM, 1); d = trim(sheet(n, s)[0]); w, h = dim(d); c.d(d, x + 26 - w // 2, y + 42 - h // 2, 1, tone(HUE[k]))
        for j, r in enumerate((a, b)): [c.r(x + 70 + p * 2, y + 26 + j * 30 + q * 2, 2, 2, renk(k)(v)) for (p, q), v in parca(r).items()]
    for m in (0, 1): # arenada: yelpaze ve halka
        a = zemin([]); f = zemin([]) if 0 else a; cocuk(a, 34, 78, 'r')
        E = [(0, 172, 34, 1), (2, 150, 84, 1), (3, 106, 30, 4)] if not m else [(8, 120, 54, 10)]
        for i, ex, ey, nn in E:
            n, s, k, _, p, q = MERMI[i]; d = trim(sheet(n, s)[0]); w, h = dim(d); a.d(d, ex - w // 2, ey - h // 2, 1, tone(HUE[k]))
            for z in range(3 if nn == 1 else 2 if nn > 4 else 1):
                for g in range(nn):
                    an = math.atan2(78 - ey, 34 - ex) if nn == 1 else g * 6.283 / nn + z * .3; r = 26 + z * 30 if nn == 1 else 22 if nn == 4 else 34 + z * 24; bx, by = ex + math.cos(an) * r, ey + math.sin(an) * r
                    if 12 < by < H - 12 and 4 < bx < W - 4: isik(a, bx, by, 12, HUE[k], .45); koyr(a, don(parca((p, q)[(z + g) % 2]), an), bx, by, k)
        for i, (k, b) in enumerate(zip(KS, (7, 7, 9, 7))): koyr(a, tas(k, b), 62 + i * 13, 96, k)
        for y in range(H):
            for x in range(W): c.p(4 + m * 240 + x, 214 + y, a.a[y][x])
    return c
if __name__ == '__main__':
    for f, n in ((orb_sayfa, '1_orb_secenekleri'), (mermi_sayfa, '2_dusman_mermileri')): save([[tuple(map(int, v)) for v in r] for r in f().a], f'{D}{n}.png', 3)
