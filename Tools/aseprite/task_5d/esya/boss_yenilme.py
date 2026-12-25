# Dört renk boss'unun yenilme kareleri (taslak): her biri kendi oyununa göre biter. 6 kare, 80x64, yer y=60
# python -B Tools/aseprite/task_5d/esya/boss_yenilme.py <boss png klasörü> <geçici klasör> <oda png klasörü> → docs/mockups/5d/boss_yenilme/taslak.png
import math, os, random, sys
P = sys.argv[1]; sys.argv[1:] = sys.argv[2:]
sys.path[:0] = ['Tools/aseprite', 'Tools/aseprite/task_5d', 'Tools/aseprite/task_5d/esya']
from donus import load
from menuler import C, X, mix, HUE
from maskot import save
from boss_bar import yazi
W, H, YER = 80, 64, 60; O, WH, LT, MD, DK = (22, 22, 34), (242, 242, 242), (200, 202, 220), (138, 142, 172), (80, 84, 116)
def kare(ad, n, w=48):
    a = load(f'{P}/{ad}.png', 1); s = len(a[0]) // w; bx, by = n % s * w, n // s * w; return {(x, y): tuple(a[by + y][bx + x][:3]) for y in range(w) for x in range(w) if tuple(a[by + y][bx + x][:3]) != (0, 0, 0)}
def alt(d): return max(y for _, y in d)
def kutu(d): xs, ys = [x for x, _ in d], [y for _, y in d]; return min(xs), min(ys), max(xs), max(ys)
def otur(d, cx=40, yer=YER): x0, y0, x1, y1 = kutu(d); dx, dy = round(cx - (x0 + x1) / 2), yer - y1; return {(x + dx, y + dy): v for (x, y), v in d.items()}
def kay(d, dx, dy): return {(x + dx, y + dy): v for (x, y), v in d.items()}
def iki(d): # Scale2x: döndürmeden önce büyütünce kenarlar temiz kalır
    o = {}; x0, y0, x1, y1 = kutu(d)
    for y in range(y0 - 1, y1 + 2):
        for x in range(x0 - 1, x1 + 2):
            e, a, b, c, q = (d.get(k) for k in ((x, y), (x, y - 1), (x + 1, y), (x - 1, y), (x, y + 1)))
            for i, v in enumerate((a if c == a and c != q and a != b else e, b if a == b and a != c and b != q else e, c if q == c and q != b and c != a else e, b if b == q and b != a and q != c else e)):
                if v: o[x * 2 + i % 2, y * 2 + i // 2] = v
    return o
def don(d, der): # derece, saat yönü
    if der % 360 == 0: return d
    b = iki(iki(d)); x0, y0, x1, y1 = kutu(d); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; t = math.radians(der); c, s = math.cos(t), math.sin(t); r = 40; o = {}
    for y in range(-r, r):
        for x in range(-r, r):
            u, v = x * c + y * s + cx, -x * s + y * c + cy; k = b.get((round(u * 4 + 1.5), round(v * 4 + 1.5)))
            if k: o[x, y] = k
    return o
def ez(d, ky, kx): # yere doğru basılma
    x0, y0, x1, y1 = kutu(d); w, h = round((x1 - x0 + 1) * kx), max(3, round((y1 - y0 + 1) * ky)); o = {}
    for y in range(h):
        for x in range(w):
            k = d.get((x0 + int((x + .5) / kx), y0 + int((y + .5) / h * (y1 - y0 + 1))))
            if k: o[x, y] = k
    return cevre(o)
def cevre(d): # dış çizgi tam kalsın
    o = dict(d)
    for (x, y), v in d.items():
        if v != O and any((x + a, y + b) not in d for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): o[x, y] = O
    return o
def ana(d): # kopuk tek pikselleri at, en büyük parça kalsın
    kal, en = set(d), set()
    while kal:
        y = [kal.pop()]; g = set(y)
        while y:
            x, z = y.pop()
            for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if q in kal: kal.remove(q); g.add(q); y.append(q)
        if len(g) > len(en): en = g
    return {q: d[q] for q in en}
def toz(o, cx, n, yay, r, tohum): # yerden kalkan toz topakları
    rnd = random.Random(tohum)
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * yay / max(1, n - 1) * 2; y = YER - rnd.randrange(0, 3); q = r * rnd.uniform(.6, 1)
        for b in range(-4, 3):
            for a in range(-5, 6):
                if math.hypot(a, b) <= q: o[round(x + a), round(y + b)] = LT if a + b < 0 else MD
def yaz(satir, m): return {(x, y): m[c] for y, r in enumerate(satir) for x, c in enumerate(r) if c in m}
M = {'#': O, 'w': WH, 'l': LT, 'm': MD, 'd': DK}
def ust(*ds):
    o = {}
    for d in ds: o.update(d)
    return o
def dev():
    s0, s1 = kare('BossBrawler', 12), kare('BossBrawler', 13); yildiz = {q: v for q, v in s0.items() if q[1] < 6}; g = ana(s0)
    kemer = yaz(['  ######  ', '###wwww###', '#ddw##wdd#', '#ddw##wdd#', '###wwww###', '  ######  '], M)
    a = otur(s0); diz = {(x, y + (6 if y < 38 else 0)): v for (x, y), v in sorted(g.items(), key=lambda q: q[0][1], reverse=True) if y < 38 or y >= 44}
    b = ust(otur({q: v for q, v in diz.items()}), {}); toz(b, 40, 4, 22, 2.5, 1)
    sir = dict(g); [sir.__setitem__(q, DK) for q in sir if 20 <= q[0] <= 28 and 34 <= q[1] <= 41]
    c, d = otur(don(g, -28), 38), otur(don(g, -62), 36); yat = otur(ez(don(sir, -90), .62, 1), 35); e = dict(yat); toz(e, 38, 7, 34, 4.5, 2); f = ust(yat, kay(kemer, 62, YER - 5)); return [a, b, c, d, e, f]
def vezir():
    g = kare('BossQueen', 0); asa = {q: v for q, v in g.items() if q[0] >= 36 and not (q[1] > 37 and q[0] < 38) and q[1] < 44}; gov = {q: v for q, v in g.items() if q not in asa}; tac = {q: v for q, v in gov.items() if q[1] <= 11}; bas = {q: v for q, v in gov.items() if q not in tac}
    def cat(d, n): # taş gövdeye yürüyen çatlak
        o = dict(d); yol = [(19, 44), (20, 42), (19, 40), (21, 38), (20, 36), (22, 34), (21, 32), (23, 30), (22, 28), (24, 26), (23, 24), (24, 22)]
        for i, (x, y) in enumerate(yol[:n]):
            for w in ((x, y), (x, y - 1)):
                if w in o: o[w] = O
            if (x + 1, y) in o: o[x + 1, y] = WH
        for i, (x, y) in enumerate(((23, 34), (25, 35), (27, 36), (18, 39), (16, 38), (14, 39))):
            if n > 6 + i and (x, y) in o: o[x, y] = O
        return o
    yatik = lambda d, a: don(d, a)
    a = otur(cat(gov, 5) | asa, 42); b = ust(otur(cat(bas, 12), 38), kay(don(tac, 14), 37, 22), otur(don(asa, 40), 62)); ta = otur(don(tac, 20), 66); as_ = otur(don(asa, 90), 62)
    c = ust(as_, otur(don(cat(bas, 12), 24), 38), kay(don(tac, 60), 56, 28)); d = ust(as_, otur(don(cat(bas, 12), 58), 40), kay(don(tac, 100), 64, 46)); y = otur(ez(ana(don(cat(bas, 12), 90)), .8, 1), 34)
    e = ust(y, otur(don(tac, 160), 68)); toz(e, 34, 7, 30, 4.5, 3); f = ust(y, otur(tac, 67)); return [a, b, c, d, e, f]
def yarisci():
    lastik = yaz([' ##### ', '#dmdmd#', '#mdddm#', '#dd#dd#', '#mdddm#', '#dmdmd#', ' ##### '], M); g = kare('BossRacer', 6); s = kare('BossRacer', 16)
    def cizgi(n): return {(x, y): (WH if (x // 4 + y // 4) % 2 else O) for y in range(44, 56) for x in range(40 - n, 40 + n)}
    def duman(o, l):
        for x, y, r in l:
            for b in range(-6, 7):
                for a in range(-6, 7):
                    if math.hypot(a, b) <= r: o[x + a, y + b] = O if math.hypot(a, b) > r - .8 else LT if a + b < -1 else MD
        return o
    eks = lambda d: {q: v for q, v in d.items() if not (q[0] >= 36 and q[1] >= 26)} # sağ ön tekeri kopmuş
    uyku = dict(s); goz = [q for q in s if 14 <= q[0] <= 32 and 26 <= q[1] <= 33 and s[q] == WH]
    for q in goz: uyku[q] = O
    for x in list(range(16, 21)) + list(range(25, 30)): uyku[x, 30] = WH
    k = lambda d, dx, dy: kay(d, 16 + dx, 10 + dy)
    a = k(g, 0, -6); b = ust(k(eks(g), 0, -4), kay(lastik, 60, 38)); c = duman(ust(k(don(eks(g), 40), 24, 20), kay(lastik, 68, 46)), [(20, 16, 4)])
    d = duman(ust(cizgi(28), k(don(eks(g), 200), 24, 22), kay(lastik, 71, 52)), [(26, 14, 4), (17, 8, 5)]); e = duman(ust(cizgi(38), k(eks(s), 0, 2), kay(ez(lastik, .6, 1), 70, 55)), [(52, 10, 4), (60, 5, 3)]); f = ust(cizgi(38), k(eks(uyku), 0, 2), kay(ez(lastik, .6, 1), 70, 55)); return [a, b, c, d, e, f]
def mantar():
    g = kare('BossShroom', 0); L = kare('BossShroom', 4); yavru = yaz(['    #####    ', '  ##lwwll##  ', ' #lwwwllwwl# ', '#llwwlllwwlm#', '#mllllwlllmm#', ' ########### ', '   #lwwwl#   ', '   #w#w#l#   ', '   #lwwlm#   ', '    #####    '], M); sapka = {q: v for q, v in L.items() if q[1] <= 28}
    goz = [(3, 5), (5, 5)]
    a = otur(g); b = otur(ez(L, .8, 1.06)); c = otur(ez(L, .48, 1.22)); e = otur(ez(sapka, .62, 1.42)); d = dict(e); toz(d, 40, 9, 37, 4, 5); u = min(y for x, y in e if 38 <= x <= 42)
    sap = {(40, u - 1): LT, (40, u - 2): LT, (39, u - 2): O, (41, u - 2): O, (39, u - 1): O, (41, u - 1): O, (39, u - 3): O, (40, u - 3): WH, (41, u - 3): O, (40, u - 4): O}; f = ust(e, kay(yavru, 34, u - 9)); return [a, b, c, d, ust(e, sap), f]
def piyon(): # 4 kare: değneği düşer, devrilir, başı yuvarlanır
    g = ana(kare('BossPawn', 0, 24)); asa = {q: v for q, v in g.items() if q[0] >= 15}; gov = {q: v for q, v in g.items() if q[0] < 15}; bas = {q: v for q, v in gov.items() if q[1] <= 8}; kalan = {q: v for q, v in gov.items() if q[1] > 8}
    ya = lambda d, a: ez(ana(don(cevre(d), a)), .85, 1); y = otur(don(asa, 90), 64)
    return [ust(otur(cevre(gov), 38), otur(don(asa, 40), 53)), ust(y, otur(don(cevre(gov), 45), 40)), ust(y, otur(ya(gov, 90), 38)), ust(y, otur(ya(kalan, 90), 34), otur(don(cevre(bas), 130), 46))]
def dok(): # oyunun dosyası: Assets/Resources/BossFall.png, 6 sütun x 5 satır (dev, vezir, yarışçı, mantar, piyon), 80x64
    from menu_kaset import png
    a = {}
    for r, f in enumerate((dev, vezir, yarisci, mantar, piyon)):
        for i, d in enumerate(f()):
            for (x, y), v in d.items():
                if 0 <= x < W and 0 <= y < H: a[i * W + x, r * H + y] = (*map(int, v), 255)
    png('Assets/Resources/BossFall.png', W * 6, H * 5, a)
if __name__ == '__main__':
    dok()
    os.makedirs('docs/mockups/5d/boss_yenilme', exist_ok=True); c = C(W * 6 + 8, (H + 12) * 5, '2E3448')
    for r, (ad, f, k) in enumerate((('DEV', dev, 'r'), ('VEZİR', vezir, 'b'), ('YARIŞÇI', yarisci, 'y'), ('MANTAR', mantar, 'g'), ('PİYON', piyon, 'b'))):
        y0 = r * (H + 12); c.r(0, y0, W * 6 + 8, H + 11, mix('2E3448', HUE[k], .12)); c.r(0, y0 + 10 + YER - 2, W * 6 + 8, H - YER + 5, mix('1E2434', HUE[k], .12)); yazi(c, ad, 3, y0, 'FFFFFF', 0)
        for i, d in enumerate(f()):
            for (x, y), v in d.items():
                if 0 <= x < W + 4 and -8 <= y < H: c.p(i * W + 2 + x, y0 + 10 + y, tuple(min(255, int(a * b / 255 * .85 + a * .12)) for a, b in zip(v, X(HUE[k]))))
    save([[tuple(map(int, p)) for p in q] for q in c.a], 'docs/mockups/5d/boss_yenilme/taslak.png', 3)
