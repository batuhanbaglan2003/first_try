# Dört yeni silahın oyun dosyaları (taslaklar: yeni_silah.py). Beyaz-gri çizilir, rengi oyunda silahtan gelir.
# python Tools/aseprite/task_5d/esya/yeni_silah_oyun.py <geçici klasör> <oda png klasörü>
#   WeaponsNew: 0-3 eldeki silahlar (kırmızı, mavi, sarı, yeşil), 4-9 Dolan Top'un dolan penceresi, 10-17 ikişer ateş karesi
#   WeaponIconsNew: kart simgeleri · BulletCharge: 6 boy x 2 kare · BulletDisc, BulletOrb: 4 kare
#   BulletSticky: 0-1 uçuş, 2 yapışmış, 3 lamba sönük, 4 lamba yanık (lamba kendi renginde)
import math, sys
import yeni_silah as Y
from yeni_silah import X, SILAH, top, disk, kure, bomba
from parcala import ase
from maskot import save
K = (22, 18, 28); SEC = dict(r=1, b=0, y=0, g=1)
TON = [K, X('4C5074'), X('8A8EA8'), X('C8CCDA'), X('F2F2F4')]
def yer(d, w, h, x=0, y=0): return {(a + x, b + y): v for (a, b), v in d.items() if 0 <= a + x < w and 0 <= b + y < h}
def orta(d, w, h): return yer(d, w, h, w // 2, h // 2) # ortası (0, 0) olan çizim
def ac(d): return {q: v if v == K else TON[min(4, TON.index(tuple(v)) + 1)] for q, v in d.items()} # bir ton açık
def pencere(n): # Dolan Top: beş piksellik pencerenin n'i dolu
    d = dict(SILAH['r'][1])
    for i in range(5): d[4 + i, 3] = (TON[4] if i < 3 else TON[3]) if i < n else K
    return d
def silahlar():
    taban = [SILAH[k][SEC[k]] for k in 'rbyg']; F = [yer(d, 16, 8) for d in taban] + [yer(pencere(n), 16, 8) for n in range(6)]
    for d in [pencere(0)] + taban[1:]: F += [yer(ac(d), 16, 8), yer(d, 16, 8, -1)]
    return F
def simge():
    r = {q: v for q, v in top(4).items()}
    for y in range(-8, 8): # topun çevresinde dolan halka
        for x in range(-8, 8):
            m = math.hypot(x + .5, y + .5); a = math.degrees(math.atan2(y + .5, x + .5)) % 360
            if 5.6 <= m < 7.2 and not 270 < a < 350: r[x, y] = TON[4] if a > 180 else TON[3]
    for x, y in [(x + a, y + b) for x, y in r for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + a, y + b) not in r]: r[x, y] = K
    g = {**bomba(0), **{(x, y): TON[4] for x in (-1, 0, 1) for y in (-6, -5)}}
    for x, y in [(x + a, y + b) for x, y in g for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + a, y + b) not in g]: g[x, y] = K
    s = kure(.1); [s.__setitem__((x + a, y + b), K) for x, y in list(s) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + a, y + b) not in s]
    return [orta(r, 16, 16), orta(disk(0), 16, 16), orta(s, 16, 16), yer(g, 16, 16, 8, 9)]
def lamba(on):
    d = {(x, y): K for x in range(-2, 3) for y in range(-7, -3)}
    for x in (-1, 0, 1):
        for y in (-6, -5): d[x, y] = X('FF4A4A' if on else '6A1E28')
    if on: d[-1, -6] = (255, 255, 255)
    return d
def dosyalar(): # ad: (en, boy, katman, kareler)
    return {'WeaponsNew': (16, 8, 'Gun', silahlar()), 'WeaponIconsNew': (16, 16, 'Body', simge()),
            'BulletCharge': (26, 26, 'Body', [orta(top(r, t), 26, 26) for r in (2, 3, 4, 5, 6.2, 7.6) for t in (.05, .17)]),
            'BulletDisc': (16, 16, 'Body', [orta(disk(i * math.radians(30) / 14), 16, 16) for i in range(4)]),
            'BulletOrb': (20, 20, 'Body', [orta(kure(i / 15 + .01), 20, 20) for i in range(4)]),
            'BulletSticky': (18, 18, 'Body', [orta(bomba(0, 0), 18, 18)] * 2 + [orta(bomba(0), 18, 18), orta(lamba(0), 18, 18), orta(lamba(1), 18, 18)])}
if __name__ == '__main__':
    D = dosyalar(); c = Y.C(330, 175, '2A2833'); y = 3
    for ad, (w, h, kat, F) in D.items():
        ase(ad, w, h, [(kat, F)], .08); x = 3
        for f in F:
            c.d(f, x, y, 1); x += w + 2
        y += h + 3
    for i in range(4): c.d(D['WeaponsNew'][3][i], 4 + i * 52, y + 3, 3, Y.tone(Y.HUE['rbyg'[i]]))
    save([[tuple(map(int, v)) for v in r] for r in c.a], sys.argv[1] + '/oyun.png', 5)
