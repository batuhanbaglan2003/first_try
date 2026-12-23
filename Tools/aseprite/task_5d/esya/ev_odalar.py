# Öbür boyutun evi, taslaklar: koridor+antre, salon, mutfak, banyo, anne baba odası, çamaşırlık.
# python Tools/aseprite/task_5d/esya/ev_odalar.py [ad ...] → docs/mockups/5d/ev/*.png
import random
from gece import *
import yuru
from kaset import small
class LC(C): # katmanlı tuval: her eşya kendi katmanında; başka yere düşen gölge zemine (Back) gider
    def __init__(s): s.L, s.G, s.cur = {'Back': {}}, {}, 'Back'; s.d = s.L['Back']
    def _on(s, f, x, y, *a):
        k = s.d
        if (x, y) not in k: s.d = s.L['Back']
        f(s, x, y, *a); s.d = k
    def mix(s, *a): s._on(C.mix, *a)
    def mul(s, *a): s._on(C.mul, *a)
LAYERED, ROPES = False, []
def part(c, n): # bundan sonrası bu katmana çizilir (tek resimde etkisiz)
    if not isinstance(c, LC): return
    c.G.setdefault(c.cur, set()).update(GLOW); GLOW.clear(); GLOW.update(c.G.get(n, ())); c.cur = n; c.d = c.L.setdefault(n, {})
CAP = ('17101C', '3E2C38', '5E4450', '9A7468'); GLOW = set()
def bx(c, x, y, w, h, p, o=O): # konturlu kutu: üst ışık, sağ ve alt gölge
    l, m, d = p; c.r(x, y, w, h, o); c.r(x + 1, y + 1, w - 2, h - 2, m); c.r(x + 1, y + 1, w - 2, 1, l); c.r(x + w - 2, y + 2, 1, h - 3, d); c.r(x + 1, y + h - 2, w - 2, 1, d)
def wood(c, x, y, w, h, t='b', s=3): c.r(x, y, w, h, O); board(c, x + 1, y + 1, w - 2, h - 2, t, s); c.r(x + 1, y + 1, w - 2, 1, WD['hi']); c.r(x + 1, y + h - 2, w - 2, 1, WD['d'])
def glow(c, f): # f'nin çizdiği pikseller ışıkta sabit kalır
    b = dict(c.d); f(c); GLOW.update(q for q, v in c.d.items() if b.get(q) != v)
def make(w, h, wall, floor, top=14, fl=78, bot=None, x0=10, x1=None, cap=CAP):
    GLOW.clear(); ROPES.clear(); x1 = x1 or w - 10; t_ = top if callable(top) else lambda x: top; f_ = fl if callable(fl) else lambda x: fl
    e = lambda x: min(x - x0, x1 - 1 - x); b_ = bot or (lambda x: h - 16 - max(0, 11 - e(x)))
    R = Room(w, h, x0, x1, lambda x: t_(x) + max(0, 4 - e(x)), f_, b_); c = start(R); c = LC() if LAYERED else c; frame2(c, R, cap); fill_room(c, R, wall, floor); return c, R
def paper(a, b, l, base, s=16, wains=20): # duvar kâğıdı + lambri
    bl, bm, bd = base
    def f(x, j, u):
        if u == 1: return X('241E2C')
        if u <= 6: return X(bl if u == 6 else bm)
        if u <= wains: return X(bd if x % 12 == 0 else bl if x % 12 == 1 else bm)
        if u <= wains + 3: return X(bl if u == wains + 2 else bd)
        if j < 2: return X(bm)
        k = x % s; return X(l) if k in (0, s // 2) else X(a if k < s // 2 else b)
    return f
def tiles(a, b, line, s=10): return lambda x, y: X(line) if x % s == 0 or y % s == 0 else X(a if (x // s + y // s) % 2 else b)
def wtile(a, l, line, band=None): # fayans duvar
    def f(x, j, u):
        if u == 1: return X('241E2C')
        if band and 26 <= u <= 29: return X(band)
        if (u % 8 == 0) or ((x + (4 if (u // 8) % 2 else 0)) % 12 == 0): return X(line)
        return X(l if u % 8 == 7 else a)
    return f
def finish2(c, amb, L):
    if isinstance(c, LC): part(c, 'Back'); c.lit = (amb, L); return
    outline(c, set()); light(c, amb, L, set(GLOW))
def who(c, x, b, pose=7): # beyaz çocuk, ölçü için
    if isinstance(c, LC): return
    p = {**cocuk_ev.WHITE, **cocuk_ev.WCOL['B']}; ell2(c, x, b, 7, 2)
    for (i, j), ch in yuru.FR[pose].items(): c.p(x - 9 + i, b - 23 + j, p[ch]); GLOW.add((x - 9 + i, b - 23 + j))
def rope(c, pts, k): # renkli kablo
    part(c, 'Cables'); P = spline(pts); ROPES.append((k, P))
    for a, b in P:
        for u, v in ((-1, 0), (1, 0), (0, -1)): c.p(a + u, b + v, '2A1C30') if (a + u, b + v) in GLOW else None
        c.p(a, b + 1, '1E1428'); isinstance(c, LC) and GLOW.add((a, b + 1))
    for j, (a, b) in enumerate(P): c.p(a, b, CK[k][1] if j % 11 > 1 else CK[k][2]); GLOW.add((a, b))
def tape(c, x, b, k): # bulunan kaset
    part(c, 'Tape')
    glow(c, lambda c: small(c, x - 5, b - 10, k, 10))
def frame_(c, x, y, w, h, art_='', gap=False): # çerçeveli aile fotoğrafı; gap: biri yok
    bx(c, x, y, w, h, ('D8B878', 'A8854C', '7A5C30')); c.r(x + 2, y + 2, w - 4, h - 4, '8AA4A8'); c.r(x + 2, y + h - 5, w - 4, 3, '5C7A58'); n = (w - 5) // 4
    for i in range(n):
        if gap and i == n // 2: continue
        tall = (3, 2, 1, 2)[i % 4]; a = x + 3 + i * 4; c.r(a, y + h - 7 - tall, 3, 3, 'E8C4A0'); c.r(a, y + h - 8 - tall, 3, 1, '4A2A20'); c.r(a, y + h - 4 - tall, 3, 1 + tall, ('7A3A38', '4C5E80', 'C98A3A', '5E7A4C')[i % 4])
def lampw(c, x, y): # duvar apliği
    c.r(x - 1, y + 7, 3, 5, O); c.r(x, y + 7, 1, 4, 'C2A05C')
    glow(c, lambda c: [c.r(x - 3 - j // 3, y + j, 7 + 2 * (j // 3), 1, 'FFE6A8' if j < 6 else 'F2C878') for j in range(8)])
def door_f(c, x, b, k=None, op=False, fill=.6): # arka duvarda kapı 30x54; k: renk
    bx(c, x, b - 54, 30, 55, ('CCC0A6', 'A0957F', '6E6458')); c.r(x + 4, b - 50, 22, 50, O)
    if op: c.r(x + 5, b - 49, 20, 49, '1C2450'); [c.r(x + 5, b - 49 + j, 20, 1, '2A3A78') for j in range(24, 49, 3)]; return
    if LAYERED and k: [c.r(x + 5, b - 49 + j, 20, 1, tuple(u * (.30 + .5 * max(0, j - 24) / 25) for u in X(CK[k][1]))) for j in range(49)]; part(c, 'Door' + k.upper()) # açılınca görünen eşik
    d, m, l = CK[k] if k else (WD['c'], WD['b'], WD['hi']); mm = tuple(u * .62 + v * .38 for u, v in zip(X(m), X('4A3440'))); c.r(x + 5, b - 49, 20, 49, mm); c.r(x + 5, b - 49, 20, 1, l); c.r(x + 5, b - 49, 1, 49, l); c.r(x + 24, b - 48, 1, 48, d)
    for y, h in ((b - 45, 17), (b - 24, 19)): c.r(x + 8, y, 14, h, d); c.r(x + 9, y + 1, 12, h - 2, tuple(v * .86 for v in mm)); c.r(x + 9, y + h - 2, 13, 1, l); c.r(x + 21, y + 1, 1, h - 2, l)
    c.r(x + 21, b - 26, 3, 3, O); c.p(x + 22, b - 25, 'F0D898')
    if k: part(c, 'Back'); tube_(c, x + 32, b - 11, k, fill)
def tube_(c, x, b, k, fill): # orb tüpü 8x32: dolunca kapı açılır; dolgusu oyunda ayrı
    cur = getattr(c, 'cur', ''); _, m, l = CK[k]; c.r(x, b - 33, 8, 32, O); c.r(x + 1, b - 32, 6, 3, '8A8FA4'); c.r(x + 1, b - 5, 6, 3, '8A8FA4'); c.r(x + 1, b - 29, 6, 24, '1A1C30'); n = int(24 * fill)
    part(c, 'Yok'); glow(c, lambda c: (c.r(x + 1, b - 5 - n, 6, n, m), c.r(x + 1, b - 5 - n, 6, 1, l), c.r(x + 2, b - 5 - n, 1, n, l))); part(c, cur)
def plant(c, x, b): plant2(c, x, b)
def chair_b(c, x, b, p=None): # arkadan sandalye 15x24
    chair4(c, x, b, False)
def rugz(c, cx_, y, w, h, P): rug2(c, cx_, y, w, h, P)
TOPS = dict(mutfak_sari='Table', banyo_mavi='Tub', anne_baba_kirmizi='Bed', camasirlik_yesil='Washers') # kablo bu eşyanın üstüne çıkar
FILES = dict(koridor_antre='EvKoridor', salon='EvSalon', mutfak_sari='EvMutfak', banyo_mavi='EvBanyo', anne_baba_kirmizi='EvYatak', camasirlik_yesil='EvCamasir')
def save_(c, R, n, k=4):
    if not isinstance(c, LC): big([[c.d.get((x, y), (14, 11, 22)) for x in range(R.w)] for y in range(R.h)], f'docs/mockups/5d/ev/{n}.png', k); print(n); return
    top = TOPS.get(n); cab = c.L.get('Cables', {})
    if top: # eşyanın üstünden geçen kablo o eşyanın katmanına
        for q in [q for q in cab if q in c.L[top]]: c.L[top][q] = cab.pop(q); c.G.setdefault(top, set()).add(q)
    out = []; dark = tuple(X('0E0B16'))
    for a, d in c.L.items():
        if a == 'Yok': continue
        t = C(); t.d = d; outline(t, set()); g = c.G.get(a, set())
        if a == 'Back': t.d = {q: v for q, v in t.d.items() if tuple(v) != dark}
        for s, e in ((a, {q: v for q, v in t.d.items() if q not in g}), (a + 'Glow', {q: v for q, v in t.d.items() if q in g})):
            if e: out.append((s, e))
    ase(FILES[n], R.w, R.h, [(a, [e]) for a, e in out]); print(' '.join(a for a, _ in out))
    if ROPES: ase(FILES[n] + 'Akis', R.w, R.h, [('Flow', [{q: X(CK[k_][2]) for k_, P in ROPES for j, q in enumerate(P) if (j - f * 3) % 48 < 3 and q in cab} for f in range(16)])], .06)
    t = C(); gl = set() # denetim: katmanlar üst üste, taslağın ışığıyla
    for a, e in out: t.d.update(e); gl = (gl - set(e)) | (set(e) if a.endswith('Glow') else set())
    light(t, c.lit[0], c.lit[1], gl); big([[t.d.get((x, y), (14, 11, 22)) for x in range(R.w)] for y in range(R.h)], f'{DENETIM}/{FILES[n]}.png', 2)

def koridor():
    W, H = 560, 232; A = 424 # A'dan sonrası antre: tavanı ve zemini yukarıda
    top = lambda x: 12 if x >= A else 48; fl = lambda x: 76 if x >= A else 108; g = {116: 'g', 232: None, 356: 'y'}
    def bot(x):
        for m in g:
            if abs(x - m + .5) < (34 if m == 232 else 17): return 216
        return 204 - max(0, 11 - min(x - 10, W - 11 - x))
    c, R = make(W, H, paper('6A5E78', '625670', '7C6E8A', ('A89A9C', '8A7E86', '5E5464')), (lambda P: lambda x, y: P(x if x < 400 else x - 390, y))(planks(['7A5E56', '725850', '80645A'], '4C3A40')), top, fl, bot)
    for a, b in ((250, 330),): rugz(c, 218, 134, 372, 38, ('3A2A4C', '8A6A3C', '5A3E62', 'C8A45C'))
    b = 108 # üst duvar
    door_f(c, 30, b, None, True); [c.r(35, b - 49 + j, 20, 1, ('35606A', '3C6C74')[j % 2] if j < 30 else '2A3A4C' if j < 32 else ('7A5C54', '6E5250')[j % 4 == 0]) for j in range(49)]; [c.r(43 + j // 9, b - 17 + j, 4 + j // 6, 1, '8AB4E8') for j in range(17)]; GLOW.update((x, y) for x in range(35, 55) for y in range(b - 49, b)); c.r(55, b - 48, 2, 48, WD['a'])
    frame_(c, 78, 58, 20, 17); frame_(c, 104, 62, 15, 14); frame_(c, 124, 57, 24, 18, gap=True)
    door_f(c, 166, b, 'b', fill=.45); part(c, 'Back'); lampw(c, 228, 62)
    part(c, 'Phone'); x = 246; under2(c, x, b + 6, 40); wood(c, x, b - 16, 40, 5, 'a'); wood(c, x + 1, b - 12, 38, 8, 'b'); c.r(x + 18, b - 9, 4, 1, 'C2A05C'); [c.r(a, b - 5, 4, 12, O) or c.r(a + 1, b - 5, 2, 11, WD['b']) for a in (x + 1, x + 35)] # telefon masası
    c.r(x + 5, b - 22, 15, 7, O); c.r(x + 6, b - 21, 13, 5, 'A8483E'); c.r(x + 6, b - 21, 13, 1, 'D87A68'); c.r(x + 4, b - 25, 17, 4, O); c.r(x + 5, b - 24, 15, 2, 'BE5A46'); c.r(x + 10, b - 20, 5, 3, 'E8DCC4') # ahizeli telefon
    c.r(x + 27, b - 24, 8, 9, O); c.r(x + 28, b - 23, 6, 7, '6E8CA8'); c.r(x + 28, b - 23, 1, 7, '9AB8CC'); [c.r(x + 27 + i * 2, b - 30 + abs(i - 1) * 2, 2, 7 - abs(i - 1) * 2, '6E9A5E') for i in range(4)]; c.r(x + 28, b - 32, 2, 3, 'E8A0A8'); c.r(x + 32, b - 31, 2, 3, 'F0C870')
    part(c, 'Back'); frame_(c, 254, 56, 22, 18)
    door_f(c, 306, b, 'r', fill=.8); part(c, 'Back'); lampw(c, 366, 62); frame_(c, 380, 60, 19, 16)
    # antre: dış kapı, dört yuva
    b = 76; q = 468; bx(c, q - 4, b - 62, 52, 63, ('CCC0A6', 'A0957F', '6E6458')); part(c, 'ExitDoor'); c.r(q, b - 58, 44, 58, O); c.r(q + 1, b - 57, 42, 57, '3A3048'); c.r(q + 1, b - 57, 42, 1, '6A5C80'); c.r(q + 1, b - 57, 1, 57, '6A5C80')
    for i in (0, 1): bx(c, q + 5 + i * 18, b - 54, 16, 14, ('54486A', '2E263C', '221C2E')); bx(c, q + 5 + i * 18, b - 18, 16, 15, ('54486A', '2E263C', '221C2E'))
    c.r(q + 8, b - 38, 28, 18, O); c.r(q + 9, b - 37, 26, 16, '8A8FA4'); c.r(q + 9, b - 37, 26, 1, 'C2C6D8'); c.r(q + 9, b - 22, 26, 1, '5A5E74')
    for i, k in enumerate('rbyg'): # parça yuvaları, boş; kenarı kendi renginde
        a, e = q + 11 + (i % 2) * 13, b - 36 + (i // 2) * 7; c.r(a, e, 9, 6, CK[k][0]); c.r(a + 1, e + 1, 7, 4, '14121E'); glow(c, lambda c: c.r(a, e, 9, 1, CK[k][1]))
    if LAYERED: # takılan parça, oyunda boss yenilince görünür
        for i, k in enumerate('rbyg'): a, e = q + 11 + (i % 2) * 13, b - 36 + (i // 2) * 7; part(c, 'Sock' + k.upper()); glow(c, lambda c: (c.r(a + 1, e + 1, 7, 4, CK[k][1]), c.r(a + 1, e + 1, 7, 1, CK[k][2]), c.r(a + 3, e + 2, 3, 2, 'F4F0E0')))
        part(c, 'ExitDoor')
    glow(c, lambda c: c.r(q + 1, b - 1, 42, 1, 'C8D8FF')) # eşikten sızan ışık
    part(c, 'Back'); c.r(q + 2, b + 5, 40, 14, O); c.r(q + 3, b + 6, 38, 12, '6A5648'); [c.r(q + 3, b + 6 + j, 38, 1, '7C6654') for j in range(0, 12, 2)]; c.r(q + 10, b + 11, 24, 2, 'C8A45C') # paspas
    x = 434 # askılık: çocuğun yağmurluğu
    c.r(x, b - 46, 28, 5, O); c.r(x + 1, b - 45, 26, 3, WD['a']); [c.r(a, b - 42, 2, 3, 'C2A05C') for a in (x + 4, x + 13, x + 22)]
    c.r(x + 1, b - 39, 13, 24, O); c.r(x + 2, b - 38, 11, 22, 'C99B32'); c.r(x + 2, b - 38, 3, 22, 'F0CC68'); c.r(x + 7, b - 36, 1, 20, '94701E'); c.r(x + 4, b - 41, 7, 5, O); c.r(x + 5, b - 40, 5, 4, 'D8AE40')
    c.r(x + 16, b - 39, 12, 30, O); c.r(x + 17, b - 38, 10, 28, '5A6484'); c.r(x + 17, b - 38, 2, 28, '7C88AC'); c.r(x + 22, b - 36, 1, 26, '3A4260')
    part(c, 'Shoes'); x = 520; under2(c, x, b + 8, 22); wood(c, x, b - 6, 24, 15, 'b'); [c.r(x + 2, b - 4 + j * 6, 20, 5, WD['e']) for j in (0, 1)] # ayakkabılık
    for j, i, k in ((0, 3, 'A8483E'), (0, 12, '4C5E80'), (1, 3, 'E6DCC6'), (1, 12, '6A4A34')): c.r(x + i, b - 2 + j * 6, 7, 3, k); c.r(x + i, b - 3 + j * 6, 3, 1, k)
    part(c, 'Back'); bx(c, x + 2, b - 46, 20, 30, ('D8B878', 'A8854C', '7A5C30')); c.r(x + 5, b - 43, 14, 24, '6E88A0'); [c.p(x + 7 + i, b - 24 - i * 2 - j, 'B8D0DC') for i in range(8) for j in (0, 1, 2)] # ayna
    c.r(518, b - 14, 0, 0, O)
    # alt kapılar: renkli paspas ve içeriden ışık
    for m, k in ((116, 'g'), (356, 'y')):
        c.r(m - 14, 196, 28, 9, O); c.r(m - 13, 197, 26, 7, CK[k][0]); c.r(m - 13, 197, 26, 1, CK[k][1]); [c.r(m - 11 + i * 4, 200, 2, 2, CK[k][1]) for i in range(6)]
        d, n_, l = CK[k]; part(c, 'Door' + k.upper()); mm = tuple(u * .62 + v * .38 for u, v in zip(X(n_), X('4A3440'))); c.r(m - 17, 205, 34, 9, O); c.r(m - 16, 206, 32, 2, l); c.r(m - 16, 208, 32, 5, mm); c.r(m - 16, 212, 32, 1, d); [c.r(m + s, 209, 12, 3, d) for s in (-14, 2)] # üstten görünen kapı
        part(c, 'Tube' + k.upper()); ell2(c, m - 27, 201, 7, 2); tube_(c, m - 32, 203, k, .3); part(c, 'Back')
    rope(c, [(40, 110), (36, 122), (52, 130), (70, 122), (96, 132), (118, 124), (112, 116), (104, 124), (124, 134), (150, 122), (172, 128), (186, 118), (182, 109)], 'b')
    rope(c, [(44, 110), (50, 120), (40, 130), (58, 140), (92, 136), (130, 146), (168, 134), (210, 142), (226, 128), (214, 122), (206, 134), (236, 144), (280, 130), (304, 136), (326, 124), (322, 109)], 'r')
    rope(c, [(48, 110), (46, 118), (58, 126), (50, 142), (62, 156), (54, 168), (76, 180), (92, 170), (88, 160), (76, 168), (98, 186), (112, 190), (116, 214)], 'g')
    rope(c, [(52, 110), (62, 118), (66, 134), (56, 150), (80, 176), (130, 182), (170, 172), (208, 184), (250, 176), (290, 188), (318, 176), (310, 166), (298, 176), (330, 190), (352, 192), (356, 214)], 'y')
    who(c, 404, 150)
    finish2(c, (.66, .64, .92), [(45, 112, 80, 60, (.10, .30, .62), 1, None), (228, 70, 70, 60, (.55, .36, .12), .9, None), (366, 70, 70, 60, (.55, .36, .12), .9, None), (490, 78, 74, 50, (.34, .38, .60), 1, None), (116, 212, 60, 40, (.06, .46, .20), 1, None), (356, 212, 60, 40, (.50, .36, .06), 1, None), (232, 216, 80, 40, (.40, .22, .40), 1, None), (201, 84, 30, 34, (.06, .20, .50), 1, None), (341, 84, 30, 34, (.50, .08, .12), 1, None)]); save_(c, R, 'koridor_antre', 3)

def mutfak():
    W, H = 268, 204; c, R = make(W, H, paper('C8A858', 'BE9C4E', 'DCC078', ('E0D4B4', 'C4B48E', '8E7C5C')), tiles('C8B48C', 'A8845A', '8A6A48', 12))
    b = 78; door_f(c, 20, b, None, True)
    part(c, 'Counter'); x = 62; under2(c, x, b + 10, 172)
    for i, w in ((0, 30), (30, 34), (64, 36)): # alt dolaplar
        c.r(x + i, b - 14, w, 25, O); c.r(x + i + 1, b - 6, w - 2, 15, '8FA08A'); c.r(x + i + 1, b - 6, w - 2, 1, 'B4C4AC'); [bx(c, x + i + 3 + q * ((w - 6) // 2 + 0), b - 3, (w - 6) // 2, 11, ('A8B8A0', '86977F', '62725E')) for q in (0, 1)]; c.r(x + i + w // 2 - 3, b + 1, 1, 3, 'E0C880'); c.r(x + i + w // 2 + 2, b + 1, 1, 3, 'E0C880')
    c.r(x, b - 15, 100, 10, O); c.r(x + 1, b - 14, 98, 7, 'D8CCB0'); c.r(x + 1, b - 14, 98, 1, 'F2E8D0'); c.r(x + 1, b - 7, 98, 1, 'A89878') # tezgâh
    c.r(x + 36, b - 13, 22, 5, O); c.r(x + 37, b - 12, 20, 4, '8A98A0'); c.r(x + 37, b - 12, 20, 1, '5E6C76'); c.r(x + 46, b - 21, 2, 8, 'B8C4CC'); c.r(x + 46, b - 21, 6, 2, 'D8E0E4'); c.r(x + 50, b - 19, 2, 2, 'B8C4CC') # evye
    part(c, 'Back'); win3(c, x + 47, 20, False, ('A8623E', 'D08A4C', '7E4630'))
    q = [k for k, v in c.d.items() if x + 34 <= k[0] <= x + 60 and 22 <= k[1] <= 60 and v in [X(h) for h in '7EB4D8 8CBEDC 9AC8E0 A8D0E4 B4D8E8 C4E0EA D4E8EC E0F0F0 6E9470 F4F8F8'.split()]]
    rnd = random.Random(3); [(c.p(*k, 'F4F6FF' if rnd.random() < .04 else '6E4A9A' if abs((k[0] + k[1]) % 40 - 20) < 4 else '30306E'), GLOW.add(k)) for k in q]
    for a in (x - 2, x + 70): wood(c, a, 22, 27, 20, 'a'); [bx(c, a + 2 + i * 12, 25, 12, 15, (WD['hi'], WD['b'], WD['c'])) for i in (0, 1)]; c.r(a + 11, 32, 1, 3, 'E0C880'); c.r(a + 16, 32, 1, 3, 'E0C880') # üst dolaplar
    part(c, 'Counter'); c.r(x + 6, b - 24, 9, 11, O); c.r(x + 7, b - 23, 7, 9, 'BE5A46'); c.r(x + 7, b - 23, 7, 2, 'E8DCC4'); c.r(x + 18, b - 22, 7, 9, O); c.r(x + 19, b - 21, 5, 7, '6E8CA8'); c.r(x + 19, b - 21, 5, 2, 'E8DCC4') # kavanozlar
    c.r(x + 70, b - 25, 22, 12, O); c.r(x + 71, b - 24, 20, 10, 'C8CCD0'); c.r(x + 71, b - 24, 20, 1, 'F0F2F4'); c.r(x + 74, b - 25, 5, 2, '5A3A28'); c.r(x + 83, b - 25, 5, 2, '5A3A28'); c.r(x + 88, b - 19, 2, 3, '3A3E48') # ekmek kızartma
    a = 162; c.r(a, b - 16, 32, 27, O); c.r(a + 1, b - 15, 30, 8, '4A4E5A'); c.r(a + 1, b - 15, 30, 1, '7A7E8C'); [c.r(a + 3 + i * 14, b - 13, 11, 4, '22242C') for i in (0, 1)]; c.r(a + 1, b - 7, 30, 17, 'E4E0D4'); c.r(a + 1, b - 7, 30, 1, 'FFFDF2'); c.r(a + 5, b - 1, 22, 8, O); c.r(a + 6, b, 20, 6, '2E2A34'); [c.r(a + 5 + i * 6, b - 5, 3, 2, 'A8483E') for i in range(4)] # ocak
    c.r(a + 3, b - 23, 14, 10, O); c.r(a + 4, b - 22, 12, 8, 'A8483E'); c.r(a + 4, b - 22, 12, 1, 'D87A68'); c.r(a + 9, b - 25, 3, 3, O); c.r(a + 1, b - 19, 3, 2, O) # tencere
    part(c, 'Fridge'); a = 198; c.r(a, b - 56, 38, 68, O); c.r(a + 1, b - 55, 36, 65, 'DCE4DC'); c.r(a + 1, b - 55, 36, 1, 'FFFFFF'); c.r(a + 34, b - 54, 3, 64, 'A8B4B0'); c.r(a + 1, b - 32, 36, 2, '8A9896'); c.r(a + 4, b - 44, 2, 9, '8A9896'); c.r(a + 4, b - 27, 2, 14, '8A9896') # buzdolabı
    c.r(a + 12, b - 50, 9, 11, 'F6F0DC'); c.r(a + 14, b - 46, 5, 4, 'D8883A'); c.r(a + 15, b - 51, 2, 2, 'BE3A40'); c.r(a + 24, b - 26, 7, 8, 'F6F0DC'); c.r(a + 25, b - 23, 4, 3, '6E9470'); c.p(a + 27, b - 27, '3B72C4')
    # ortada masa, üstünde kaset; dört sandalye
    m, y = 140, 116; part(c, 'ChairsBack'); ell2(c, m, y + 30, 46, 8)
    for d in (-20, 20): chair4(c, m + d, y + 9, False)
    part(c, 'Table'); c.r(m - 40, y, 80, 22, O); board(c, m - 39, y + 1, 78, 20, 'a', 8); c.r(m - 39, y + 1, 78, 1, WD['hi']); c.r(m - 40, y + 21, 80, 7, O); c.r(m - 39, y + 22, 78, 4, WD['b']); [c.r(m + s, y + 27, 5, 10, O) or c.r(m + s + 1, y + 27, 3, 9, WD['b']) for s in (-38, 33)]
    c.r(m - 11, y + 1, 22, 20, 'E8D8A8'); c.r(m - 11, y + 1, 1, 20, 'C8A050'); c.r(m + 10, y + 1, 1, 20, 'C8A050') # masa örtüsü
    tape(c, m, y + 15, 'y'); part(c, 'Table')
    for s in (-28, 24): c.r(m + s - 6, y + 7, 13, 7, O); c.r(m + s - 5, y + 8, 11, 5, 'E8E8F0'); c.r(m + s - 3, y + 9, 7, 2, 'C49058' if s < 0 else 'C8C8D8') # kâse
    part(c, 'ChairsFront')
    for d in (-20, 20): chair4(c, m + d, y + 54, False)
    rope(c, [(34, 80), (30, 92), (44, 100), (36, 112), (28, 104), (40, 98), (62, 118), (54, 138), (76, 150), (92, 138), (98, 126), (106, 134), (118, 131), (133, 128)], 'y')
    who(c, 206, 146); finish2(c, (.76, .70, .84), [(m, y + 8, 110, 74, (.52, .38, .06), 1, None), (108, 60, 60, 60, (.10, .14, .34), 1, None), (35, 84, 50, 40, (.12, .14, .40), 1, None)]); save_(c, R, 'mutfak_sari')

def banyo():
    W, H = 220, 196; m = 110; bot = lambda x: 190 if abs(x - m + .5) < 17 else 178 - max(0, 11 - min(x - 10, W - 11 - x))
    c, R = make(W, H, wtile('8CB4CC', 'A8CADC', '6C94B0', '3E6CA8'), tiles('BCD0DC', '7E9CB4', '5E7C98', 10), 14, 76, bot)
    b = 76; part(c, 'Tub'); x = 22; under2(c, x, b + 24, 78) # küvet
    c.r(x, b - 4, 80, 28, O); c.r(x + 1, b - 3, 78, 9, 'F2F6FA'); c.r(x + 3, b - 1, 74, 7, O); GLOW.update(()); c.r(x + 4, b, 72, 6, '4080C8'); c.r(x + 4, b, 72, 1, '2C5C9C'); c.r(x + 1, b + 7, 78, 14, 'DCE6EE'); c.r(x + 1, b + 7, 78, 1, 'FFFFFF'); c.r(x + 1, b + 18, 78, 3, 'A8BCCC'); [c.r(a, b + 21, 5, 4, 'C2A05C') for a in (x + 6, x + 68)]
    [c.r(x + 8 + i * 9, b - 2 + (i * 5) % 3, 6, 3, 'F8FCFF') for i in (0, 1, 2, 6, 7)]; c.r(x + 60, b - 14, 3, 11, 'B8C4CC'); c.r(x + 54, b - 14, 8, 3, 'D8E0E4')
    art(c, x + 14, b + 2, "..###... .#yyy#.. .#yky### .#yyyoo# #yyyy##. #yyyyy#. .#####..", {'#': O, 'y': 'F0CC48', 'k': '2A2430', 'o': 'E07A30'}) # plastik ördek
    part(c, 'Tape'); glow(c, lambda c: small(c, x + 34, b - 7, 'b', 10)); part(c, 'Back') # kaset suda yüzüyor
    c.r(x - 2, 18, 84, 2, O); c.r(x - 2, 18, 84, 1, 'C2C8D0') # perde
    for i in range(14): h = 50 - abs(i - 6) // 3; c.r(x + 62 + i, 20, 1, h, ('E8F0F4', 'BCD0DC', '9AB4C8')[i % 3]); c.p(x + 62 + i, 20 + h, O)
    x = 122; bx(c, x - 1, 22, 28, 30, ('F2F6FA', 'BCCCD8', '8AA0B4')); c.r(x + 2, 25, 22, 24, '4A6E94'); [c.p(x + 4 + i + s, 46 - i * 2 - j, 'A8D0E8') for i in range(9) for j in (0, 1) for s in (0, 1, 6)] # ayna
    part(c, 'Sink'); c.r(x - 2, b - 16, 30, 9, O); c.r(x - 1, b - 15, 28, 7, 'F2F6FA'); c.r(x + 4, b - 14, 18, 3, 'A8BCCC'); c.r(x + 12, b - 20, 2, 6, 'B8C4CC'); c.r(x + 9, b - 20, 5, 2, 'D8E0E4'); c.r(x + 7, b - 8, 12, 17, O); c.r(x + 8, b - 8, 10, 16, 'DCE6EE'); c.r(x + 16, b - 8, 2, 16, 'A8BCCC') # lavabo
    for i, k in enumerate(('BE3A40', '3B72C4', 'E8B432')): c.r(x + 22 + i * 1, b - 21 - i, 1, 6, k) # üç diş fırçası: dörtte biri yok
    c.r(x + 21, b - 18, 5, 4, 'E8DCC4')
    part(c, 'Toilet'); x = 166; ell2(c, x + 15, b + 13, 15, 4); c.r(x + 2, b - 23, 26, 17, O); c.r(x + 3, b - 22, 24, 15, 'E8EEF4'); c.r(x + 24, b - 22, 3, 15, 'A8BCCC'); c.r(x + 1, b - 26, 28, 5, O); c.r(x + 2, b - 25, 26, 3, 'FFFFFF'); c.r(x + 5, b - 18, 5, 2, '8A9AAA') # klozet: depo
    for j in range(-9, 10): # üstten görünen oturak, altında gövde
        for i in range(-12, 13):
            r = (i / 12) ** 2 + (j / 9) ** 2
            if r <= 1: c.p(x + 15 + i, b + 2 + j, O if r > .84 else 'F6FAFC' if r > .42 else '9AB0C4' if r > .32 else '5A8CC0')
    for j in range(9): q = j // 3; c.r(x + 6 + q, b + 8 + j, 18 - 2 * q, 1, O); c.r(x + 7 + q, b + 8 + j, 16 - 2 * q, 1, 'DCE6EE' if j < 8 else O); c.r(x + 20 - q, b + 8 + j, 3, 1, 'A8BCCC') if j < 8 else None
    for i in range(-11, 12): # oturağın ön kenarı gövdenin üstünde
        e = round(9 * (1 - (i / 12) ** 2) ** .5); c.p(x + 15 + i, b + 2 + e, O); c.p(x + 15 + i, b + 1 + e, 'F6FAFC')
    part(c, 'Back'); rug2(c, m, 128, 58, 26, ('2C4A7C', '5A84BC', '3E629C', 'BCD8F0')) # banyo paspası
    part(c, 'Basket'); x = 178; ell2(c, x + 10, 146, 13, 4); c.r(x, 126, 22, 21, O); [c.r(x + 1, 127 + j, 20, 1, 'C8A878' if j % 4 < 2 else 'A88454') for j in range(19)]; c.r(x + 2, 121, 18, 7, O); c.r(x + 3, 122, 9, 5, 'F2F6FA'); c.r(x + 11, 122, 8, 5, '6E9CC8') # çamaşır sepeti
    rope(c, [(108, 188), (112, 176), (100, 166), (88, 170), (92, 160), (102, 162), (96, 146), (74, 140), (66, 124), (80, 116), (72, 108), (62, 104), (60, 92), (61, 81)], 'b')
    who(c, 146, 122); finish2(c, (.76, .76, .90), [(62, 80, 100, 66, (.06, .20, .40), .9, None), (110, 188, 50, 36, (.30, .24, .44), 1, None), (136, 36, 40, 34, (.24, .28, .34), 1, None)]); save_(c, R, 'banyo_mavi')

def yatak_odasi():
    W, H = 268, 204; m = 134; bot = lambda x: 198 if abs(x - m + .5) < 17 else 186 - max(0, 11 - min(x - 10, W - 11 - x))
    c, R = make(W, H, paper('8E4A50', '84424A', 'A25E60', ('C8A890', 'A8866E', '6E5044')), planks(['74504A', '6C4844', '7C564E'], '462E34'), 14, 78, bot)
    b = 78; rug2(c, m, 104, 128, 52, ('4A1E2C', 'A8763C', '6E2C38', 'D8AE6A')); part(c, 'Bed'); under2(c, m - 38, 134, 78)
    wood(c, m - 41, b - 36, 82, 44, 'b', 4); [bx(c, m - 37 + i * 25, b - 31, 24, 20, (WD['hi'], WD['a'], WD['c'])) for i in range(3)]; [c.r(m + s, b - 41, 6, 6, O) or c.r(m + s + 1, b - 40, 4, 5, WD['a']) for s in (-42, 36)] # başlık
    c.r(m - 38, b - 8, 76, 64, O); c.r(m - 37, b - 7, 74, 18, 'DCD6C8'); c.r(m - 37, b + 11, 74, 5, 'D8A8A0'); c.r(m - 37, b + 11, 74, 1, 'F0CCC0'); c.r(m - 37, b + 16, 74, 34, 'A83E46'); c.r(m - 37, b + 50, 74, 5, '6E242E'); c.r(m - 37, b + 16, 74, 1, '7E2A34')
    for i in range(6): # yorgan kapitone
        for j in range(3): a, e = m - 31 + i * 12, b + 22 + j * 10; c.r(a, e, 2, 2, 'D8AE6A'); [c.p(a + s * k, e + k, '92343E') for k in range(2, 6) for s in (-1, 1)]
    for a in (m - 33, m + 4): c.r(a, b - 5, 29, 13, O); c.r(a + 1, b - 4, 27, 11, 'F8F2E6'); c.r(a + 1, b + 4, 27, 3, 'CFC2B0'); c.r(a + 4, b - 1, 12, 1, 'E0D6C6') # yastıklar
    tape(c, m, b + 32, 'r')
    part(c, 'Nightstands')
    for x, on in ((m - 66, 1), (m + 46, 1)): # iki komodin, lambalar
        under2(c, x, b + 10, 20); wood(c, x, b - 12, 21, 23, 'b'); [bx(c, x + 2, b - 6 + j * 8, 17, 7, (WD['a'], WD['b'], WD['d'])) or c.r(x + 9, b - 3 + j * 8, 3, 1, 'E0C880') for j in (0, 1)]
        c.r(x + 9, b - 19, 3, 8, 'C2A05C'); glow(c, lambda c: [c.r(x + 5 - j // 3, b - 30 + j, 11 + 2 * (j // 3), 1, 'FFE0A0' if j < 9 else 'F0B870') for j in range(12)])
    part(c, 'Wardrobe'); x = 20; under2(c, x, b + 10, 42); wood(c, x, b - 54, 44, 66, 'b', 7); c.r(x - 1, b - 56, 46, 5, O); c.r(x, b - 55, 44, 3, WD['a']); [bx(c, x + 3 + i * 19, b - 48, 19, 48, (WD['hi'], WD['a'], WD['c'])) for i in (0, 1)]; c.r(x + 19, b - 26, 1, 5, 'E0C880'); c.r(x + 24, b - 26, 1, 5, 'E0C880'); wood(c, x + 3, b + 1, 38, 9, 'a') # gardırop
    c.r(x + 36, b - 44, 5, 20, 'A83E46'); c.r(x + 36, b - 44, 1, 20, 'D87A68') # kapağa sıkışmış elbise
    part(c, 'Vanity'); x = 206; under2(c, x, b + 10, 40); wood(c, x, b - 13, 42, 7, 'a'); [wood(c, x + i, b - 7, 13, 18, 'b') for i in (0, 29)]; [c.r(x + 5 + i, b - 1, 3, 1, 'E0C880') for i in (0, 29)] # tuvalet masası
    for j in range(32): q = max(0, 8 - j) // 2 + max(0, j - 26) // 2; c.r(x + 9 + q, b - 46 + j, 24 - 2 * q, 1, O); c.r(x + 10 + q, b - 46 + j, 22 - 2 * q, 1, 'C8A050'); None
    for j in range(2, 30): q = max(0, 8 - j) // 2 + max(0, j - 26) // 2; c.r(x + 12 + q, b - 46 + j, 18 - 2 * q, 1, '7A8AA8' if j < 18 else '6A789A')
    [c.p(x + 15 + i, b - 22 - i * 2 - j, 'C8D8E8') for i in range(8) for j in (0, 1)]; c.r(x + 4, b - 20, 4, 8, O); c.r(x + 5, b - 19, 2, 6, 'D87AA0'); c.r(x + 34, b - 18, 5, 6, O); c.r(x + 35, b - 17, 3, 4, '8CB0A0')
    part(c, 'Stool'); ell2(c, x + 21, b + 27, 10, 3); c.r(x + 11, b + 14, 20, 8, O); c.r(x + 12, b + 15, 18, 6, 'B04A50'); c.r(x + 12, b + 15, 18, 1, 'D87A78'); [c.r(x + 13 + i, b + 21, 3, 7, O) or c.r(x + 14 + i, b + 21, 1, 6, WD['a']) for i in (0, 13)]
    part(c, 'Back'); frame_(c, m - 14, 18, 28, 20, gap=True)
    rope(c, [(132, 196), (128, 184), (142, 174), (158, 180), (152, 168), (140, 172), (120, 162), (98, 168), (84, 152), (92, 138), (84, 122), (94, 112), (106, 118), (116, 108), (128, 106)], 'r')
    who(c, 200, 150); finish2(c, (.72, .66, .86), [(m, b + 34, 84, 50, (.40, .10, .12), 1, lambda x, y: y > b + 10), (m - 56, b - 18, 60, 54, (.56, .34, .12), 1, None), (m + 57, b - 18, 60, 54, (.56, .34, .12), 1, None), (m, 196, 50, 36, (.28, .22, .44), 1, None)]); save_(c, R, 'anne_baba_kirmizi')

def camasirlik():
    W, H = 220, 196; c, R = make(W, H, paper('7E9C7C', '769472', '96B090', ('D0D4B8', 'ACB498', '707C64')), tiles('A8B49C', '8A9A84', '66765F', 12), 14, 76)
    b = 76; door_f(c, 20, b, None, True); x = 62; part(c, 'Washers'); under2(c, x, b + 14, 72)
    for i in (0, 1): # iki çamaşır makinesi; soldakinin içinde kaset dönüyor
        a = x + i * 37; c.r(a, b - 26, 36, 41, O); c.r(a + 1, b - 25, 34, 6, 'F6F8F0'); c.r(a + 1, b - 19, 34, 32, 'DCE2D8'); c.r(a + 32, b - 19, 3, 32, 'A8B4A6'); c.r(a + 1, b - 13, 34, 1, 'A8B4A6'); c.r(a + 4, b - 17, 9, 3, 'A8B4A6'); c.r(a + 22, b - 17, 3, 3, '4C5E54'); c.r(a + 27, b - 17, 3, 3, 'BE3A40' if i else '3CB464')
        for u in range(-10, 11):
            for v in range(-10, 11):
                r = (u * u + v * v) ** .5
                if r <= 10.3: c.p(a + 17 + u, b + v, O if r > 9.4 else 'C2C8D0' if r > 7.6 else O if r > 6.8 else ('1C5236' if (u + v) % 5 else '3CB464') if not i else '2A3A44')
        if i: [c.p(a + 13 + k, b + 3 - k - j, '6E8894') for k in range(5) for j in (0, 1)]
        else: GLOW.update((a + 17 + u, b + v) for u in range(-7, 8) for v in range(-7, 8) if u * u + v * v < 46); part(c, 'Tape'); glow(c, lambda c: small(c, a + 12, b - 5, 'g', 10)); part(c, 'Washers')
    c.r(x + 6, b - 38, 9, 13, O); c.r(x + 7, b - 37, 7, 11, 'E8B432'); c.r(x + 8, b - 34, 5, 4, 'F6F0DC'); c.r(x + 9, b - 40, 3, 3, 'BE3A40'); c.r(x + 44, b - 32, 22, 7, O); c.r(x + 45, b - 31, 20, 2, 'F2F6FA'); c.r(x + 45, b - 29, 20, 2, '8CB0C8'); c.r(x + 45, b - 27, 20, 1, 'D8A8A0') # deterjan, katlı havlu
    part(c, 'Back'); wood(c, x - 1, 28, 76, 6, 'a'); [c.r(x + i, 16 + h, 7, 12 - h, O) or c.r(x + i + 1, 17 + h, 5, 11 - h, k) for i, h, k in ((4, 0, '5A8AB0'), (13, 3, 'E6DCC6'), (22, 1, 'BE5A46'), (40, 2, '7AA05E'), (49, 0, 'E6DCC6'), (62, 3, '8A6AA0'))] # raf
    x = 146; c.r(x - 2, 22, 64, 1, 'E6DCC6') # ip ve asılı çamaşır
    for a, w, h, k, l in ((x + 1, 14, 20, 'C8785A', 'E8A080'), (x + 18, 9, 24, '4C5E80', '7088B0'), (x + 30, 16, 17, 'E6DCC6', 'FFFFFF'), (x + 49, 9, 9, 'E8B432', 'FFE088')):
        c.r(a, 23, w, h, O); c.r(a + 1, 23, w - 2, h - 1, k); c.r(a + 1, 23, 2, h - 1, l); c.r(a + 2, 20, 1, 4, 'D8B078'); c.r(a + w - 3, 20, 1, 4, 'D8B078')
    part(c, 'Ironing'); under2(c, x + 2, b + 12, 48); c.r(x, b - 8, 54, 7, O); c.r(x + 1, b - 7, 52, 4, 'C8D0E0'); c.r(x + 1, b - 7, 52, 1, 'F0F4FF'); [c.p(x + 10 + i, b - 2 + i // 2 * 1, O) or c.r(x + 10 + i, b - 2 + i // 2, 2, 1, '8A8FA4') for i in range(28)]; [c.r(x + 38 - i, b - 2 + i // 2, 2, 1, '8A8FA4') for i in range(28)] # ütü masası
    art(c, x + 30, b - 7, "....######....|...#gggggg#...|..#gg####gg#..|..#g#....#gg#.|.#gggggggggg#.|#ggllgggggggg#|#wwwwwwwwwwww#|##############".replace('|', ' '), {'#': O, 'g': '3B9E56', 'l': '8AE0A0', 'w': 'C2C8D0'}) # ütü
    part(c, 'Basket'); x = 34; ell2(c, x + 14, 158, 19, 5); c.r(x, 138, 30, 21, O); [c.r(x + 1, 139 + j, 28, 1, 'C8A878' if j % 4 < 2 else 'A88454') for j in range(19)]
    for i, k in enumerate(('C8785A', '7088B0', 'E6DCC6', '7AA05E')): c.r(x + 1 + i * 7, 131 + (i % 2) * 2, 8, 8, O); c.r(x + 2 + i * 7, 132 + (i % 2) * 2, 6, 6, k)
    part(c, 'Plant'); plant2(c, 176, 156); part(c, 'Back'); rug2(c, 116, 112, 60, 26, ('2C4A34', '8AA06A', '4C6E4E', 'D8D0A0'))
    rope(c, [(34, 78), (40, 90), (28, 100), (40, 112), (56, 104), (48, 96), (40, 104), (62, 122), (84, 118), (96, 106), (86, 96), (82, 90), (80, 83)], 'g')
    who(c, 128, 138); finish2(c, (.70, .72, .88), [(79, 80, 96, 66, (.08, .48, .22), 1, None), (35, 84, 50, 40, (.14, .16, .42), 1, None), (176, 40, 60, 50, (.20, .20, .24), 1, None)]); save_(c, R, 'camasirlik_yesil')

def salon():
    W, H = 340, 214; m = 170; t = lambda x: 14 if abs(x - m) < 76 else 26; f = lambda x: 82 if abs(x - m) < 76 else 94
    c, R = make(W, H, paper('4E7470', '466A68', '64908A', ('B8A890', '94846E', '5E5048')), planks(['7A5E56', '725850', '80645A'], '4C3A40'), t, f)
    # orta kapı koridora açılır (çift kanat, açık)
    b = 82; bx(c, m - 30, b - 60, 60, 61, ('CCC0A6', 'A0957F', '6E6458')); c.r(m - 26, b - 56, 52, 56, O); c.r(m - 25, b - 55, 50, 55, '3A2E58'); [c.r(m - 25, b - 24 + j, 50, 1, '54427A') for j in range(0, 24, 3)]; [c.r(m + s, b - 55, 5, 55, WD['a']) or c.r(m + s + 4 * (s > 0), b - 55, 1, 55, O) for s in (-25, 20)]
    win3(c, m - 54, 28, False, ('7A4A6A', '9A6688', '5A3450')); win3(c, m + 54, 28, False, ('7A4A6A', '9A6688', '5A3450')); SK = [X(h) for h in '7EB4D8 8CBEDC 9AC8E0 A8D0E4 B4D8E8 C4E0EA D4E8EC E0F0F0 6E9470 F4F8F8'.split()]; rnd = random.Random(4)
    for k in [k for k, v in c.d.items() if 28 <= k[1] <= 66 and min(abs(k[0] - m + 54), abs(k[0] - m - 54)) < 14 and tuple(v) in SK]: c.p(*k, 'F4F6FF' if rnd.random() < .045 else '6E4A9A' if abs((k[0] + k[1]) % 34 - 17) < 5 else '30306E'); GLOW.add(k)
    b = 94; rug2(c, m, 112, 150, 62, ('2A3A44', 'B08A50', '3E5A62', 'E0C080'))
    part(c, 'Arcade'); x = 22; under2(c, x, b + 12, 40); PURP = ('6E5AB0', '4A3A84', '2E2458') # arcade dolabı
    c.r(x, b - 62, 40, 76, O); c.r(x + 1, b - 61, 38, 74, PURP[1]); c.r(x + 1, b - 61, 3, 74, PURP[0]); c.r(x + 36, b - 61, 3, 74, PURP[2]); glow(c, lambda c: (c.r(x + 5, b - 58, 30, 9, 'F2B84C'), c.r(x + 5, b - 58, 30, 1, 'FFE8A8'), [c.r(x + 8 + i * 5, b - 55, 3, 4, '7A2A4C') for i in range(5)]))
    c.r(x + 5, b - 46, 30, 24, O); part(c, 'ArcadeScreen'); glow(c, lambda c: (c.r(x + 7, b - 44, 26, 20, '18204A'), [c.r(x + 9 + i * 6, b - 42 + (i % 2) * 4, 3, 3, CK[k][1]) for i, k in enumerate('rbyg')], c.r(x + 18, b - 29, 4, 3, 'F4F6FF'), c.r(x + 19, b - 34, 1, 3, 'FFF2A8')))
    part(c, 'Arcade'); c.r(x - 1, b - 20, 42, 11, O); c.r(x, b - 19, 40, 8, '3A3E4A'); c.r(x, b - 19, 40, 1, '7A8096'); c.r(x + 8, b - 24, 2, 7, 'C2C8D0'); c.r(x + 6, b - 27, 6, 5, O); c.r(x + 7, b - 26, 4, 3, 'D8424E'); [c.r(x + 18 + i * 6, b - 16, 4, 3, CK[k][1]) for i, k in enumerate('byg')]; c.r(x + 12, b - 4, 16, 12, O); c.r(x + 13, b - 3, 14, 10, '2A2E3A'); c.r(x + 18, b, 4, 5, 'C2A05C')
    part(c, 'Buffet'); x = 268; under2(c, x, b + 10, 50); wood(c, x, b - 20, 52, 32, 'b', 5); wood(c, x - 1, b - 24, 54, 6, 'a'); [bx(c, x + 3 + i * 24, b - 15, 23, 22, (WD['hi'], WD['a'], WD['c'])) or c.r(x + (24 if i == 0 else 29), b - 5, 1, 4, 'E0C880') for i in (0, 1)] # büfe
    c.r(x + 5, b - 43, 20, 20, O); c.r(x + 6, b - 42, 18, 18, WD['b']); c.r(x + 6, b - 42, 18, 1, WD['hi']); [c.p(x + 15 + u, b - 34 + v, 'F0E4C8') for u in range(-6, 7) for v in range(-6, 7) if u * u + v * v < 38]; c.r(x + 15, b - 38, 1, 5, O); c.r(x + 15, b - 34, 4, 1, O) # masa saati
    c.r(x + 34, b - 34, 11, 11, O); c.r(x + 35, b - 33, 9, 9, 'C8785A'); c.r(x + 35, b - 33, 2, 9, 'E8A080'); [c.r(x + 34 + i * 3, b - 44 + abs(i - 1) * 3, 2, 11 - abs(i - 1) * 3, '6E9A5E') for i in range(4)]
    part(c, 'Back'); frame_(c, x + 11, 32, 30, 17, gap=True); lampw(c, 80, 40)
    # koltuk arkadan (yüzü yukarı), yanda berjer, ortada sehpa
    part(c, 'CoffeeTable'); y = 126; ell2(c, m, y + 20, 34, 6); c.r(m - 28, y, 56, 16, O); board(c, m - 27, y + 1, 54, 12, 'a', 9); c.r(m - 27, y + 1, 54, 1, WD['hi']); c.r(m - 28, y + 13, 56, 6, O); c.r(m - 27, y + 14, 54, 3, WD['c']); [c.r(m + s, y + 18, 4, 5, O) for s in (-26, 22)]
    c.r(m - 18, y + 4, 14, 6, 'E6DCC6'); c.r(m - 18, y + 4, 14, 1, 'FFFFFF'); c.r(m - 11, y + 4, 1, 6, 'B8AC94'); c.r(m + 6, y + 3, 8, 6, O); c.r(m + 7, y + 4, 6, 4, 'BE5A46'); c.r(m + 14, y + 5, 2, 2, 'BE5A46')
    SF = ('B07A8E', '8A566E', '5C3850'); y = 164; part(c, 'Sofa'); ell2(c, m, y + 18, 58, 6)
    c.r(m - 50, y - 6, 100, 25, O); c.r(m - 49, y - 5, 98, 22, SF[1]); c.r(m - 49, y - 5, 98, 3, SF[0]); c.r(m - 49, y + 13, 98, 4, SF[2]); [c.r(m + s, y - 2, 1, 15, SF[2]) for s in (-17, 16)]
    for s in (-56, 46): c.r(m + s, y - 10, 11, 29, O); c.r(m + s + 1, y - 9, 9, 26, SF[1]); c.r(m + s + 1, y - 9, 9, 3, SF[0]); c.r(m + s + 1, y + 13, 9, 4, SF[2])
    c.r(m + 14, y - 9, 26, 14, O); c.r(m + 15, y - 8, 24, 12, 'D8AE6A'); [c.r(m + 15, y - 8 + j, 24, 1, 'A8483E') for j in (3, 7)]; [c.r(m + 15 + i * 3, y + 4, 1, 2, 'D8AE6A') for i in range(8)] # battaniye
    part(c, 'Armchair'); x = 246; y = 146; ell2(c, x + 16, y + 6, 22, 5); G = ('8EB09A', '5E8472', '3E5C52') # berjer, yandan (sola bakar)
    c.r(x + 20, y - 34, 13, 38, O); c.r(x + 21, y - 33, 11, 36, G[1]); c.r(x + 21, y - 33, 11, 2, G[0]); c.r(x + 21, y - 31, 3, 24, G[0]); c.r(x, y - 16, 24, 20, O); c.r(x + 1, y - 15, 22, 7, G[0]); c.r(x + 1, y - 8, 22, 11, G[1]); c.r(x + 1, y, 22, 3, G[2]); c.r(x + 2, y - 20, 20, 6, O); c.r(x + 3, y - 19, 18, 4, G[1]); c.r(x + 3, y - 19, 18, 1, G[0]); [c.r(x + i, y + 3, 4, 4, O) for i in (2, 27)]
    part(c, 'FloorLamp'); x = 40; y = 188; ell2(c, x + 3, y, 9, 3); c.r(x - 3, y - 2, 13, 4, O); c.r(x - 2, y - 1, 11, 2, '4A4E5A'); c.r(x + 2, y - 46, 3, 45, O); c.r(x + 3, y - 46, 1, 44, 'C2A05C'); glow(c, lambda c: [c.r(x - 4 - j // 3, y - 60 + j, 15 + 2 * (j // 3), 1, 'FFE0A0' if j < 11 else 'F0B870') for j in range(14)]) # ayaklı lamba
    who(c, 112, 118); finish2(c, (.70, .68, .90), [(43, 134, 96, 70, (.58, .36, .10), 1, None), (80, 48, 60, 50, (.40, .26, .08), .9, None), (42, 60, 54, 60, (.26, .20, .60), 1, None), (m, 86, 60, 44, (.24, .18, .46), 1, None), (300, 70, 54, 54, (.30, .22, .20), .8, None)]); save_(c, R, 'salon')
ALL = dict(koridor=koridor, mutfak=mutfak, banyo=banyo, yatak=yatak_odasi, camasir=camasirlik, salon=salon)
DENETIM = 'docs/mockups/5d/ev'
if __name__ == '__main__': # "katman" ile: Unity için katmanlı .aseprite; denetim resmi verilen klasöre
    import os; os.makedirs('docs/mockups/5d/ev', exist_ok=True); av = sys.argv[1:]
    if av[:1] == ['katman']: LAYERED = True; DENETIM = av[1]; av = av[2:]
    for n in (av or ALL): ALL[n]()
