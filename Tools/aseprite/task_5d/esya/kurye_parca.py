# Gizemli kurye, eski araç ve kutunun oyun parçaları (sokak_oyun.py çağırır); çizimleri kurye.py taslağından
import math, os, re
from ev_onu import X, O, big
src = open(os.path.dirname(os.path.abspath(__file__)) + '/kurye.py', encoding='utf-8').read()
def load(): # taslağın yalnız çizim tanımları
    import random, kargo_parca as K, sokak as S, ev_onu as E, tv2
    ns = dict(K=K, _cur=K.courier, _van=K.van, random=random, math=math, X=X, O=O, lum=S.lum, range=range); a = src.index('# ---- eski, yazısız'); exec(src[a:src.index('KID, WALK =')], ns); return ns
def export(ase, CHK):
    D = load(); van, courier, pack = D['van'], D['courier'], D['pack']
    def ground(parts, w, h, rx, ry): # [(sözlük, dx, dy)]: ayak ortada, altta yumuşak gölge
        d = {(w // 2 + i, h - 1 - ry + j): (22, 24, 38, 105) for j in range(-ry, ry + 1) for i in range(-rx, rx + 1) if (i / (rx + .5)) ** 2 + (j / (ry + .4)) ** 2 <= 1}
        for g, dx, dy in parts:
            for (x, y), v in g.items(): d[w // 2 + dx + x, h - 1 - ry + dy + y] = v
        return d
    man = lambda g, *front: ground([(g, -8, -30)] + list(front), 64, 48, 7, 2)
    side = lambda g: man(g, (pack(), 4, -20)) # sağa bakar, kutu kollarının ucunda
    back = lambda g: ground([(pack(), -11, -27), (g, -8, -30)], 64, 48, 7, 2)
    C = [side(courier('s', 0)), side(courier('s', 1)), side(courier('s'))] + [back(courier('b', i)) for i in range(4)] + [man(courier('b', i)) for i in range(4)] + [man(courier('b'))] + [man(courier('f', i)) for i in range(4)] + [man(courier('s', 0)), man(courier('s', 1))]
    ase('EvKurye', 64, 48, [('Body', C)], .1); print('kurye', len(C))
    ase('EvArac', 112, 64, [('Body', [ground([(van(i), -52, -50)], 112, 64, 54, 4) for i in range(5)])], .1)
    ase('EvPaket', 30, 26, [('Box', [ground([(pack(g, m), -11, -15 - abs(m) + 1)], 30, 26, 11, 2) for g, m in ((0, 0), (1, 1), (1, -1), (.6, 0))])], .1)
    case = {}
    for j, r in enumerate(('##########', '#aaaaaaaa#', '#awwwwwwb#', '#awrsygwb#', '#awrsygwb#', '#awwwwwwb#', '#abbbbbbb#', '##########')):
        for i, ch in enumerate(r): case[i, j] = X({'#': '14101C', 'a': '6A6A80', 'b': '44445A', 'w': 'E9E0C8', 'r': 'D8505A', 's': '4A80D8', 'y': 'E0B040', 'g': '48A868'}[ch])
    ase('EvKaset', 10, 8, [('Case', [case])])
    ok = {(i, 5 + j): X('F8F4E8') for i in range(2, 8) for j in range(-5, 6) if abs(j) <= (7 - i) * .8}
    for (x, y) in list(ok):
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)): ok.setdefault((x + u, y + v), X('17131E'))
    ase('EvOk', 11, 11, [('Arrow', [ok])])
    px = [[X('4C5560')] * 560 for _ in range(130)]
    for i, g in enumerate(C):
        for (x, y), v in g.items():
            if i % 9 * 60 + x < 560: px[i // 9 * 50 + y][i % 9 * 60 + x] = v[:3]
    big(px, CHK + '/kurye_kare.png', 2)
