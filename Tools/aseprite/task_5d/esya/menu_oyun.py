# 6. paketin çizimleri → Unity: MenuSandik, MenuRaf (arayüz, 480x270), TvSonuc, TvArcade (TV ekranı, 160x130), EvSalonZincir.
# python Tools/aseprite/task_5d/esya/menu_oyun.py <geçici klasör> <oda png klasörü>
import random
import menuler as M
from menuler import C, KS, HUE, CREAM, O, X, mix, paper, esya, screen, scan, tone, ORB, G, MARK
from parcala import ase
from zincir import zincirler, dusmus
full = lambda c: {(x, y): tuple(map(int, v)) for y, r in enumerate(c.a) for x, v in enumerate(r)}
class L: # boş tuvale çizer: yalnız çizilen pikseller
    def __new__(cls, w, h, f):
        a, b = C(w, h, '000000'), C(w, h, 'FFFFFF'); f(a); f(b); return {(x, y): tuple(map(int, a.a[y][x])) for y in range(h) for x in range(w) if a.a[y][x] == b.a[y][x]}
# ---- sandık: sayılar WeaponTreeUI ile aynı
def felt(c, x, y, w, h, k, seed):
    c.r(x, y, w, h, mix(k, '000000', .45)); c.r(x + 2, y + 3, w - 2, h - 3, k); rnd = random.Random(seed); [c.p(x + 2 + rnd.randrange(w - 2), y + 3 + rnd.randrange(h - 3), mix(k, 'FFFFFF', .06)) for _ in range(w * h // 13)]
def sandik():
    c = C(480, 270, '1C1A26'); c.grain(0, 0, 480, 270, '3A2C30', 1); [c.r(0, y, 480, 1, '2A2026') for y in range(34, 270, 45)]; c.sh(0, 0, 480, 270, .25)
    c.sh(12, 12, 310, 256, .5); c.r(6, 6, 312, 256, O); c.grain(7, 7, 310, 254, '3E6A98', 2); c.r(7, 7, 310, 1, '7CA8D0'); c.r(7, 259, 310, 2, '28486C'); c.r(17, 17, 290, 234, O); c.r(18, 18, 288, 232, '5A3C2A')
    for x, y in ((6, 6), (303, 6), (6, 247), (303, 247)): c.box(x, y, 15, 15, 'C89A48'); [c.p(x + a, y + b, '6E4C1C') for a in (3, 11) for b in (3, 11)]
    c.box(150, 252, 24, 13, 'C89A48'); c.r(160, 256, 4, 5, O)
    for col, k in enumerate(KS):
        for r in range(4):
            x, y = 22 + col * 71, 21 + r * 47; f = mix(HUE[k], '18141E', .74); felt(c, x, y, 67, 44, f, col * 9 + r)
            if r == 3: c.d(M.GUN[(12, 2, 9, 7)[col]], x + 34 - 24, y + 10, 3, lambda v: mix(f, '000000', .3)) # 7. paketin silahları gelene kadar boş yuva
    felt(c, 22, 209, 280, 38, mix('A8A4B4', '18141E', .72), 77)
    paper(c, 330, 14, 140, 214); c.r(392, 9, 16, 12, 'D8D0B8'); c.sh(392, 9, 16, 12, .1); c.r(338, 22, 124, 54, '6E6052'); c.r(339, 23, 122, 52, '1A1E30')
    [c.r(339 + a * 16, 23 + b * 16, 16, min(16, 52 - b * 16), '1E2236') for a in range(8) for b in range(4) if (a + b) % 2 and 339 + a * 16 < 461]; c.r(461, 22, 1, 54, '6E6052'); [c.p(x, y, 'EFE3C6') for x in range(462, 468) for y in range(22, 76)]
    c.r(338, 135, 124, 1, 'BFAE88'); c.box(330, 238, 140, 20, '241E2A'); return c
# ---- raf: sayılar UpgradeStandUI ile aynı
def raf():
    c = C(480, 270, '2A1C1C'); c.grain(0, 0, 480, 270, '6E4630', 5); c.r(10, 0, 460, 270, O); c.grain(12, 0, 456, 270, '3A2622', 6); [c.sh(12, y, 456, 1, .5 * (1 - y / 26)) for y in range(26)]
    rnd = random.Random(8); x = 18
    while x < 456:
        w, h = rnd.randrange(7, 14), rnd.randrange(22, 33)
        if x + w > 462: break
        k = rnd.choice(('7E3A3C', '3C5A7A', '8A6A34', '476A4C', '6A4C6A', 'A89878', '4A4450')); c.box(x, 36 - h, w, h, k); c.r(x + 2, 36 - h + 5, w - 4, 2, mix(k, 'FFE8B0', .5)); c.r(x + 2, 29, w - 4, 1, mix(k, 'FFE8B0', .3)); x += w if rnd.random() < .93 else w + 16
    for y in (36, 122, 206): c.r(10, y, 460, 9, O); c.grain(10, y + 1, 460, 7, '9A6640', y); c.r(10, y + 1, 460, 1, 'C89464'); [c.sh(12, y + 9 + q, 456, 1, .4 * (1 - q / 12)) for q in range(12)]
    [c.sh(60 + n * 90 - 27, 119, 54, 4, .4) for n in range(5)]
    for n in range(5): paper(c, 20 + n * 90, 134, 80, 62, 'D8CAA8'); c.r(28 + n * 90, 166, 64, 1, 'BFAE88')
    c.box(18, 220, 290, 40, '241A1C'); c.box(318, 220, 144, 40, '241A1C'); return c
isik = {}
for e in range(3):
    for q in range(75):
        for x in range(18 + 26 - q * 26 // 75 - e * 3, 18 + 26 - q * 26 // 75 - e * 3 + 32 + q * 52 // 75 + e * 6): isik[x, 47 + q] = (255, 216, 144, isik.get((x, 47 + q), (0, 0, 0, 0))[3] + 10)
class NoSh(C): sh = lambda *a, **k: None
def esyalar(n):
    out = []
    for bg in ('000000', 'FFFFFF'): c = NoSh(480, 270, bg); esya(c, n, 60 + n * 90, 122); out.append(c.a)
    return {(x, y): tuple(map(int, out[0][y][x])) for y in range(270) for x in range(480) if out[0][y][x] == out[1][y][x]}
# ---- TV
KOSE = {(x if a else 159 - x, y if b else 129 - y) for a in (0, 1) for b in (0, 1) for x in range(7) for y in range(7) if (7 - x) ** 2 + (7 - y) ** 2 > 49}
def tv(f=None): c = screen(160, 130); f and f(c); scan(c); return {q: v for q, v in full(c).items() if q not in KOSE}
yazi = lambda m, y, k=CREAM: L(160, 130, lambda c: c.t(m, 80, y, k, 1))
def tup(c, n):
    k, x, y, w, h = KS[n], 10 + n * 37, 28, 30, 72; c.r(x, y, w, h, O); c.r(x + 1, y + 1, w - 2, h - 2, mix(HUE[k], '20202C', .35)); c.r(x + 1, y + 1, w - 2, 1, mix(HUE[k], 'FFFFFF', .4)); c.r(x + 3, y + 10, w - 6, h - 14, '0E1222'); c.r(x + 6, y + 3, w - 12, 5, 'EDE4D0')
def hucre(k): return L(160, 130, lambda c: (c.r(78, 63, 5, 5, mix(HUE[k], '000000', .35)), c.r(79, 63, 3, 4, HUE[k]), c.p(79, 64, 'FFFFFF')))
def kar(s): r = random.Random(s); return L(160, 130, lambda c: None) or {(78 + a, 63 + b): X(r.choice(('E8E8F0', '8A8A98', '3A3A48', '0E1222'))) for a in range(5) for b in range(5)}
def makine(kapali, kare):
    d = dict(M.DOLAP); w = max(x for x, _ in d) + 1
    if kare: # ekrandakiler bir piksel kayar
        from tekrar import game
        d = game()[1]
    f = (lambda v: mix(v, '1A2038', .55)) if kapali else (lambda v: v); return {(58 + x, 30 + y): tuple(map(int, f(v[:3]))) for (x, y), v in d.items()}
def zinc(): return L(160, 130, lambda c: (M.zincir(c, 54, 44, 108, 94, 3), M.zincir(c, 108, 44, 54, 94, 3), M.kilit(c, 81, 66)))
if __name__ == '__main__':
    B2 = {q: v for q, v in full(raf()).items()}
    ase('MenuSandik', 480, 270, [('Back', [full(sandik())])])
    ase('MenuRaf', 480, 270, [('Back', [B2]), ('Light', [isik])] + [(f'Item{n}', [esyalar(n)]) for n in range(5)])
    ase('TvSonuc', 160, 130, [(a, d + [{}] * (10 - len(d))) for a, d in (
        ('Back', [tv(lambda c: [tup(c, n) for n in range(4)])]), *[('Cell' + k.upper(), [hucre(k)]) for k in KS], ('Noise', [kar(1), kar(2)]), ('Spark', [{q: (255, 255, 255) for i in range(-2, 3) for q in ((80 + i, 65), (80, 65 + i))}]),
        ('Kacis', [yazi('KAÇTIN', 11)]), ('Kopma', [yazi('SİNYAL KOPTU', 11)]), ('Bitti', [yazi('BOSS YENİLDİ', 11)]), ('Escaped', [yazi('ESCAPED', 11)]), ('Lost', [yazi('SIGNAL LOST', 11)]), ('Won', [yazi('BOSS DOWN', 11)]),
        ('Digits', [yazi(str(i), 62) for i in range(10)]))])
    ase('TvArcade', 160, 130, [('Locked', [makine(1, 0)]), ('Chain', [zinc()])])
    SA = M.SAL; sonuk = {(x, y): tuple(int(v * .5 + 12) for v in SA[y][x]) for y in range(33, 45) for x in range(25, 59)} | {(x, y): (56, 62, 78) if (x - y) % 17 in (0, 1) and x > 36 else (16, 20, 30) for y in range(48, 71) for x in range(28, 56)}
    def lay(f): D, S = f(); return {**{q: (8, 8, 18, 115) for q in S}, **D}
    ase('EvSalonZincir', 340, 214, [('Dark', [sonuk]), ('Chain', [lay(zincirler)]), ('Fallen', [lay(dusmus)])])
    M.save(sandik().a, M.sys.argv[1] + '/k_sandik.png', 2); M.save(raf().a, M.sys.argv[1] + '/k_raf.png', 2)
