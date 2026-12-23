# Çalışma masası, sandalye, lamba, üstündekiler; üstünde camlı kaset dolabı. Proje klasöründen: python Tools/aseprite/task_5d/esya/masa.py
from kaset import *
MW, TD, FH = 66, 14, 23 # genişlik, üst yüz derinliği, ön yüz yüksekliği
def art(c, x, b, t, P): # b: taban satırının altı
    R = t.split()
    for j, row in enumerate(R):
        for i, ch in enumerate(row):
            if ch != '.': c.p(x + i, b - len(R) + j, P[ch])
def desk(c, cx, y): # y: üst yüzün arkası
    x = cx - MW // 2; f = y + TD
    c.r(x - 1, y - 1, MW + 2, TD + 4, O); board(c, x, y, MW, TD, 'a', 41); c.r(x, y, MW, 1, WD['b']); c.r(x, y + TD - 1, MW, 1, WD['hi']); c.r(x, f, MW, 2, WD['b']); c.r(x, f + 1, MW, 1, WD['c'])
    pw = 19 # iki yanda eş çekmece bloğu, ortası diz boşluğu
    c.r(x + pw + 1, f + 3, MW - 2 * pw - 2, 3, O); c.r(x + pw + 2, f + 3, MW - 2 * pw - 4, 2, WD['c']); c.r(x + pw + 1, f + 6, MW - 2 * pw - 2, FH - 9, '1C1110')
    for s in (x + 1, x + MW - 1 - pw):
        c.r(s - 1, f + 3, pw + 2, FH - 2, O); board(c, s, f + 3, pw, FH - 4, 'b', 43); c.r(s, f + 3, pw, 1, WD['d']); c.r(s, f + 4, 1, FH - 6, WD['a']); c.r(s + pw - 1, f + 4, 1, FH - 6, WD['c'])
        for k, h in ((0, 6), (1, 9)):
            t = f + 5 + k * 7; c.r(s + 2, t, pw - 4, h, WD['d']); board(c, s + 3, t + 1, pw - 6, h - 2, 'b', 45 + k); c.r(s + 3, t + 1, pw - 6, 1, WD['a']); c.r(s + pw // 2 - 2, t + h // 2, 5, 1, 'C2A05C'); c.r(s + pw // 2 - 2, t + h // 2 + 1, 5, 1, WD['e'])
        c.r(s, f + FH - 1, pw, 1, O)
def chair(c, cx, b): # arkadan sandalye, oturağı masanın altına girik; b: ayak altı
    x = cx - 9
    c.r(x, b - 25, 18, 5, O); c.r(x + 1, b - 24, 16, 3, WD['a']); c.r(x + 1, b - 24, 16, 1, WD['hi']); c.r(x + 1, b - 22, 16, 1, WD['c']) # üst kuşak
    for a in (x, x + 14): c.r(a, b - 24, 4, 24, O); c.r(a + 1, b - 23, 2, 22, WD['b']); c.r(a + 1, b - 23, 1, 22, WD['a'])
    c.r(x + 1, b - 24, 16, 1, WD['hi'])
    for a in (x + 6, x + 10): c.r(a - 1, b - 20, 4, 8, O); c.r(a, b - 20, 2, 8, WD['b']); c.r(a, b - 20, 1, 8, WD['a'])
    c.r(x + 3, b - 13, 12, 6, O); c.r(x + 4, b - 12, 10, 3, '5C3436'); c.r(x + 4, b - 12, 10, 1, '86504E'); c.r(x + 4, b - 9, 10, 1, WD['c']) # minderli oturak
    c.r(x + 4, b - 5, 10, 2, O); c.r(x + 4, b - 5, 10, 1, WD['c'])
def lamp(c, x, b, on): # kollu masa lambası, 17x20
    M_ = dict(k='1A1C22', a='4E5A5E', b='74848A', d='343E42')
    c.r(x + 7, b - 4, 10, 4, O); c.r(x + 8, b - 3, 8, 2, M_['a']); c.r(x + 8, b - 3, 8, 1, M_['b'])
    for i in range(7): c.r(x + 12 + i // 3, b - 4 - i, 2, 1, M_['b']); c.p(x + 14 + i // 3, b - 4 - i, M_['d'])
    for i in range(6): c.r(x + 13 - i, b - 11 - i, 2, 1, M_['b']); c.p(x + 13 - i, b - 10 - i, M_['d'])
    c.r(x + 13, b - 12, 3, 3, O); c.p(x + 14, b - 11, 'C2A05C')
    art(c, x - 1, b - 9, "....####... ...#bba##.. ..#bbaaad#. .#bbaaaad#. #bbaaaaadd# ###########", {'#': O, 'b': M_['b'], 'a': M_['a'], 'd': M_['d']})
    c.r(x + 1, b - 9, 7, 1, 'FFF2B8' if on else '9A947C'); 
def cup(c, x, b): # kalemlik
    for a, h, k in ((1, 6, 'A8483E'), (3, 8, 'C99B32'), (5, 5, '4C7C9C')): c.r(x + a, b - 6 - h, 1, h, k); c.p(x + a, b - 7 - h, 'E8D8B4'); c.p(x + a + 1, b - 6 - h + 1, O)
    c.r(x, b - 7, 8, 7, O); c.r(x + 1, b - 6, 6, 5, '56707A'); c.r(x + 1, b - 6, 6, 1, '86A0A8'); c.r(x + 1, b - 6, 1, 5, '86A0A8'); c.r(x + 1, b - 4, 6, 1, 'D8CFB8')
def drawing(c, x, b): # çocuğun resmi: ev, güneş, kendisi
    c.r(x, b - 11, 17, 11, 'F2ECDC'); c.r(x, b - 1, 17, 1, 'B9AE96'); c.r(x + 16, b - 11, 1, 11, 'D2C8B2'); c.r(x + 1, b - 3, 15, 1, '7A9A5E')
    c.r(x + 3, b - 7, 5, 4, 'C4835E'); c.r(x + 4, b - 8, 3, 1, '8E4A44'); c.r(x + 2, b - 7, 7, 1, '8E4A44'); c.p(x + 5, b - 4, '5A3020'); c.r(x + 13, b - 10, 2, 2, 'E0B040'); c.p(x + 12, b - 9, 'E0B040')
    c.r(x + 11, b - 5, 1, 2, 'D8883A'); c.p(x + 11, b - 6, '6E4229')
def notebooks(c, x, b):
    for i, (k, o) in enumerate(((1, 0), (3, 1))):
        d, m = KS[k]; t = b - 3 * (i + 1); c.r(x + o - 1, t - 1, 14, 4, O); c.r(x + o, t, 12, 2, m); c.r(x + o, t, 12, 1, 'E6DEC8') if 0 else None; c.r(x + o, t + 1, 12, 1, 'DCD2BA')
    c.r(x + 1, b - 9, 12, 3, KS[0][1]); c.r(x, b - 10, 14, 1, O); c.r(x, b - 9, 1, 3, O); c.r(x + 13, b - 9, 1, 3, O); c.r(x + 1, b - 9, 12, 1, 'C47A6C')
def crayons(c, x, b):
    for i, (a, k) in enumerate(((0, 'A8483E'), (5, '4C7C9C'), (2, '6E8C56'))): c.r(x + a, b - 1 - i * 2, 4, 1, k); c.p(x + a + 4, b - 1 - i * 2, 'E8D8B4')
def disk(c, x, b): # gece: kaydet disketi 11x11
    c.r(x, b - 11, 11, 11, O); c.r(x + 1, b - 10, 9, 9, '3E4660'); c.r(x + 1, b - 10, 9, 1, '6A7698'); c.r(x + 1, b - 10, 1, 9, '6A7698'); c.r(x + 3, b - 10, 5, 3, 'C8CEDC'); c.r(x + 6, b - 10, 1, 3, '3E4660'); c.r(x + 2, b - 6, 7, 5, 'F0F2F8'); c.r(x + 3, b - 5, 5, 1, '9AA2B8'); c.r(x + 3, b - 3, 4, 1, '9AA2B8')
def full(c, cx, y, on=False, save=False):
    x = cx - MW // 2; desk(c, cx, y); t = y + TD - 2
    for a, w in ((x + 3, 14), (x + 21, 8), (x + 32, 17), (x + 53, 10)): shadow(c, a + 1, t if a != x + 32 else t + 0, w, 1, .72)
    notebooks(c, x + 3, t); cup(c, x + 20, t - 1); 
    if save: disk(c, x + 34, t)
    else: drawing(c, x + 31, t); crayons(c, x + 49, t + 1) if 0 else None
    lamp(c, x + 47, t - 1, on)
if __name__ == '__main__':
    tv2.W, tv2.H = 110, 130; kg, kp = kid(); D = 'docs/mockups/5d/masa/'; P = 104
    px = bgd(P * 3, 118, 70); y = 62; e = y + TD + FH
    for n in range(3):
        c = C(); cx = 42; night = n == 2
        cabinet(c, cx, 14, ['', '', 'rb'][n]); full(c, cx, y, night, night)
        if n == 0: chair(c, cx, e + 5)
        else: chair(c, cx + 2, e + 9) if n == 1 else chair(c, cx, e + 5)
        for i in range(-32, 36): px[e][n * P + cx + i] = tuple(v * .68 for v in px[e][n * P + cx + i]); px[37][n * P + cx + i] = tuple(v * .78 for v in px[37][n * P + cx + i])
        for j in range(y + 8, e + 1):
            for i in range(4): k = n * P + cx + MW // 2 + 1 + i; px[j][k] = tuple(v * .74 for v in px[j][k])
        if night: # kaba gece: lamba ışığı ve disketin parıltısı
            L = lambda a, b: (max(0, 1 - ((a - cx - 18) ** 2 + ((b - y - 6) * 1.2) ** 2) ** .5 / 42), max(0, 1 - ((a - cx - 1) ** 2 + (b - y - 6) ** 2) ** .5 / 16))
            sh = lambda v, a, b: (lambda q: tuple(min(255, v[i] * ((.42, .5, .76)[i] + int(q[0] * 6) / 6 * (.95, .7, .28)[i] + int(q[1] * 5) / 5 * (.25, .4, .6)[i])) for i in range(3)))(L(a, b))
            for j in range(118):
                for i in range(P): px[j][n * P + i] = sh(px[j][n * P + i], i, j)
            for (a, b), v in list(c.d.items()): c.d[a, b] = sh(v, a, b)
            lit = C(); lamp(lit, cx - MW // 2 + 47, y + TD - 3, True); c.d.update({q: v for q, v in lit.d.items() if v == X('FFF2B8')})
        put(px, c.d, n * P); pal = {**cocuk_ev.WHITE, **cocuk_ev.WCOL['B']} if night else kp
        g = kg.g; sprite(px, g, pal, n * P + 83, 84)
    big(px, D + 'masa_1.png', 4)
    px = bgd(128, 32, 0); c = C(); tv2.W = 140
    lamp(c, 3, 28, False); cup(c, 26, 28); notebooks(c, 40, 28); drawing(c, 60, 28); crayons(c, 83, 28); disk(c, 94, 28); chair(c, 117, 30); put(px, c.d); big(px, D + 'masa_2_parcalar.png', 9)
