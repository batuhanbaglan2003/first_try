# Evin gece kopyası: aynı oda parçaları (HomeRoom), üstüne yalnız değişen parçalar → HomeNight.aseprite
# python Tools/aseprite/task_5d/esya/gece.py
import math
from parcala import *
import masa, sandik
CK = dict(r=('5E1C2C', 'D8424E', 'FF8A8A'), b=('1E3470', '4080E8', '90C4FF'), y=('6A4C1C', 'E8B432', 'FFE88A'), g=('1C5236', '3CB464', '92F0A8'))
def path(pts): # 45 derece kırılan yol
    P = []
    for (a, b), (d, e) in zip(pts, pts[1:]):
        n = max(abs(d - a), abs(e - b), 1); P += [(round(a + (d - a) * i / n), round(b + (e - b) * i / n)) for i in range(n)]
    return P + [pts[-1]]
def street(q0, ws=None): # ws: pencerelerin ortası; pencereden görünen sıradan sokak: karşı evler, sokak lambası, çit
    ys = [y for _, y in q0]; y0, y1 = min(ys), max(ys); out = {}
    for i, m in enumerate(ws or [w[0] for w in WS]):
        cam = [q for q in q0 if abs(q[0] - m) <= 14]; a = C(); left = i == 0
        for x, y in cam: out[x, y] = X(('16243A', '1B2C46', '213553', '294060')[max(0, min(3, int((y - y0) / (y1 - y0) * 4)))])
        def home(x, w, h, k, k2, win):
            b = y1 + 1; a.r(x, b - h, w, h, k); a.r(x, b - h, w, 1, k2)
            for r in range(5): a.r(x - 1 + r, b - h - 1 - r, w + 2 - 2 * r, 1, k2) if w + 2 - 2 * r > 0 else None
            for u, v in win: a.r(x + u, b - v, 2, 3, 'F0C878')
        if left:
            home(m - 14, 13, 13, '2B3A4C', '1C2836', ((3, 9),)); home(m + 2, 13, 9, '24323F', '182430', ())
        else:
            home(m - 14, 11, 9, '24323F', '182430', ()); home(m + 1, 14, 14, '2B3A4C', '1C2836', ((4, 10), (9, 10)))
        l = m + 7 if left else m - 8
        a.r(l, y1 - 17, 1, 18, '10161E'); a.r(l - 2, y1 - 18, 4, 1, '10161E'); a.r(l - 2, y1 - 17, 2, 1, 'FFE2A0')
        [a.r(m - 14 + t, y1 - 2, 1, 3, '46566A') for t in range(0, 28, 2)]; a.r(m - 14, y1 - 1, 28, 1, '3A4A5C')
        for q, v in a.d.items():
            if q in q0: out[q] = X(v) if isinstance(v, str) else v
    return out
def shaft(): # camdan içeri düşen ışık: pencerenin biçimi, uzadıkça açılır ve söner
    out = {}
    for m, _ in WS:
        s = 1 if m < cx else -1
        for y in range(88, 150):
            t = (y - 88) / 62; mid = m + s * t * 16; half = 11 + t * 8
            for x in range(int(mid - half), int(mid + half) + 1):
                u = (x - mid) / half; edge = min(1, (1 - abs(u)) * 4); bar = .35 if abs(u) < .10 or abs(t - .42) < .035 else 1
                out[x, y] = max(out.get((x, y), 0), (1 - t) ** 1.1 * edge * bar)
    return out
def neutral(d, rug=True): # odanın kabuğu: mor gölgeler nötre döner, halı TV'nin mavi ışığında kırmızı kalır
    out = {}
    for (x, y), v in d.items():
        r, g_, b_ = v[:3]
        if rug and 100 <= x < 232 and 88 <= y < 156 and r > g_ * 1.35 and r > b_: g_, b_ = min(g_, r * .46), min(b_, r * .36)
        elif not rug and b_ > g_ * 1.12 and r > g_ and r < b_: m = r * .3 + g_ * .59 + b_ * .11; r, g_, b_ = m * .92, m, m * 1.14 # mor boya: mavimsi gri
        elif b_ > g_ and r > g_ and r < b_ * 1.5: g_ = max(g_, (r + b_) / 2 * .88)
        out[x, y] = (r, g_, b_)
    return out
def night():
    tv2.W, tv2.H = W0, H0; D, _ = build_layers(); N = {}
    N['NightBack'] = neutral(D['Back'])
    N['NightSky'] = street(set(D['SkyDay']))
    N['NightBeam'] = {q: (*X('A4C4E8'), round(40 * a)) for q, a in shaft().items() if q in D['Back'] and a > .03}
    bk = list('rbyg'); xs = sorted({q[0] for q in D['BulbGlow']}); gr = []
    for x in xs:
        if gr and x - gr[-1][-1] <= 1: gr[-1].append(x)
        else: gr.append([x])
    col = {x: bk[i % 4] for i, g in enumerate(gr) for x in g}; N['NightBulbs'] = {q: X(CK[col[q[0]]][2]) for q in D['BulbGlow']}
    N['LampOff'] = {q: tuple(sum(v) / 3 * k for k in (.50, .52, .62)) for q, v in D['LampGlow'].items()}
    # kitaplık: dört gelişim kitabı parlar; fotoğrafta çocuklardan biri yok
    L0 = SX - kitaplik.SW // 2 + 5; A0, B1, D0 = [r + 13 for r in kitaplik.rows(42)]; BKS = ((L0 + 13, A0), (L0 + 34, A0), (L0 + 19, B1), (L0 + 22, D0))
    a = C(); shelf_(a); b = C(); b.d = dict(a.d); kitaplik.upgrades(b, SX, 42)
    N['ShelfBooks'] = {q: v for q, v in b.d.items() if any(X0 - 1 <= q[0] <= X0 + 4 and B0 - 13 <= q[1] < B0 for X0, B0 in BKS)} # hale ışıktan gelir
    g = C(); px, pb = SX - kitaplik.SW // 2 + 5, kitaplik.rows(42)[1] + 13
    c1 = C(); kitaplik.photo(c1, px, pb); g.r(px + 4, pb - 7, 3, 4, '7E9CA4'); g.r(px + 4, pb - 3, 3, 2, '5C7A58'); N['PhotoMissing'] = g.d
    # masa: defterin yerinde kaydetme disketi
    e = C(); desk3(e, DX_, 116); y = 116 - F4 - T4; x = DX_ - W4 // 2; cup(e, x + 2, y + 9); base_ = dict(e.d); masa.disk(e, DX_ - 8, y + 12)
    old = C(); desk3(old, DX_, 116); cup(old, x + 2, y + 9); note(old, DX_ - 2, y + 2)
    N['DeskClear'] = {q: base_[q] for q, v in old.d.items() if base_.get(q) != v and q in base_}
    N['Disk'] = {q: v for q, v in e.d.items() if base_.get(q) != v}
    # sandık: oyuncakların yerinde gerçek silahlar, dipten soğuk ışık
    k = C(); cx_, cy_ = x1 - 39, 202 - 17 - 28
    for j in range(21): k.r(cx_ + 4, cy_ + 4 + j, 23, 1, ('1C2A50', '263C70', '365698', '4C78BC', '6C9CD8', '94C0EE', 'BCDCFA')[min(6, j * 7 // 21)])
    wp = sandik.weapons() # iki silah, yatay ve aralıklı; kendi renginde, konturu lacivert (siyah kontur leke gibi okunuyordu)
    for w, n, y_ in (('shotgun', 'r', cy_ + 5), ('auto', 'b', cy_ + 15)):
        im = wp[w]; on = {(i, j) for j in range(len(im)) for i in range(len(im[0])) if im[j][i][3] > 128}; lo = [sum(X(h)) / 3 for h in CK[n]]
        for i, j in on:
            for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (i + u, j + v) not in on and cx_ + 4 <= cx_ + 7 + i + u < cx_ + 27: k.p(cx_ + 7 + i + u, y_ + j + v, '16204A')
        for i, j in on:
            m = sum(im[j][i][:3]) / 3; k.p(cx_ + 7 + i, y_ + j, CK[n][0] if m < 90 else CK[n][1] if m < 190 else CK[n][2])
    N['ChestWeapons'] = k.d
    # dört kablo: konsolun arkasından demet hâlinde çıkar, sehpanın sağından iner, halının yanından gevşekçe kapıya gider
    PT = dict(
        r=[(212, 88), (226, 92), (236, 102), (235, 120), (238, 140), (231, 156), (212, 166), (190, 172), (171, 184), (160, 204), (157, 228)],
        b=[(212, 90), (224, 96), (240, 108), (239, 126), (242, 144), (236, 162), (214, 172), (194, 178), (177, 190), (165, 206), (162, 228)],
        y=[(212, 92), (222, 99), (233, 110), (243, 126), (236, 142), (239, 160), (226, 172), (204, 181), (185, 188), (174, 204), (168, 228)],
        g=[(212, 94), (220, 102), (232, 116), (232, 134), (245, 150), (247, 166), (232, 178), (208, 186), (192, 196), (184, 210), (174, 228)])
    P_ = {n: spline(p) for n, p in PT.items()}; seen = set() # her renk ayrı katman: kaset alınınca kablosu gider
    for n in 'rbgy':
        c = C()
        for a_, b_ in P_[n]: # üstten geçerken alttakini kısa bir gölgeyle keser
            for u, v in ((-1, 0), (1, 0), (0, -1)): c.p(a_ + u, b_ + v, '2A1C30') if (a_ + u, b_ + v) in seen else None
            c.p(a_, b_ + 1, '1E1428')
        for j, (a_, b_) in enumerate(P_[n]): c.p(a_, b_, CK[n][1] if j % 11 > 1 else CK[n][2])
        N['Cable' + n.upper()] = c.d; seen |= set(c.d)
    global FLOW; FLOW = {n: [{q: X(CK[n][2]) for j, q in enumerate(P_[n]) if (j - f * 3) % 48 < 3} for f in range(16)] for n in 'rbgy'} # TV'den odalara akan sinyal
    return D, N
if __name__ == '__main__':
    kg, kp = kid(); D, N = night(); print({k: len(v) for k, v in N.items()}); ase('HomeNight', W0, H0, [(k, [v]) for k, v in N.items()]); ase('HomeCables', W0, H0, [('Flow' + n.upper(), f) for n, f in FLOW.items()], .06)
    P = {}
    for d in [N['NightBack'], N['NightSky'], N['NightBeam'], N['NightBulbs'], *[N['Cable' + n] for n in 'RBGY'], D['Shelf'], N['PhotoMissing'], N['ShelfBooks'], D['Tv'], D['ScreenOn'], D['Desk'], N['DeskClear'], N['Disk'], D['Bag'], D['Chair'], D['Bed'], D['Nightstand'], N['LampOff'], D['Castle'], D['Truck'], D['Chest'], N['ChestWeapons'], D['Cushion'], D['PadFloor']]:
        for q, v in d.items(): a = v[3] / 255 if len(v) > 3 else 1; o = P.get(q, (0, 0, 0)); P[q] = tuple(o[t] * (1 - a) + v[t] * a for t in range(3))
    big([[P.get((x, y), (14, 11, 22)) for x in range(W0)] for y in range(H0)], 'docs/mockups/5d/oda/gece_parca_denetim.png', 4)
