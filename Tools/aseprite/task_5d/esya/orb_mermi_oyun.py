# Kesme taş orb'lar, menü ikonları ve düşman mermilerinin oyun dosyaları (taslaklar: orb_mermi.py). Renkler çizimin içinde.
# python Tools/aseprite/task_5d/esya/orb_mermi_oyun.py <geçici klasör> <oda png klasörü>
#   OrbGems: renk x 4 boy x 2 parıltı karesi · OrbIcons: 4 renk · EnemyShots: BulletArt sırasıyla mermi x 4 renk x 2 kare
import sys
from orb_mermi import *
from parcala import ase
def boya(d, k, n): f = renk(k); return {(x + n // 2, y + n // 2): f(v) for (x, y), v in d.items() if 0 <= x + n // 2 < n and 0 <= y + n // 2 < n}
def dosyalar():
    return {'OrbGems': (17, [boya(tas(k, b, f), k, 17) for k in KS for b in BOY for f in (0, 1)]),
            'OrbIcons': (9, [boya(tas(k, 7), k, 9) for k in KS]),
            'EnemyShots': (13, [boya(parca(r), k, 13) for m in MERMI for k in KS for r in m[4:6]])}
if __name__ == '__main__':
    D = dosyalar(); c = C(330, 150, '2A2833'); y = 3
    for ad, (n, F) in D.items():
        ase(ad, n, n, [('Body', F)], .1)
        for i, f in enumerate(F): c.d(f, 3 + i % 20 * (n if n > 13 else 15), y + i // 20 * (n + 1), 1)
        y += (len(F) + 19) // 20 * (n + 1) + 3
    save([[tuple(map(int, v)) for v in r] for r in c.a], sys.argv[1] + '/oyun.png', 5)
