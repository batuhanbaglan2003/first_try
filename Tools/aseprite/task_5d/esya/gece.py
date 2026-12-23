# Evin gece kopyası: aynı oda parçaları (HomeRoom), üstüne yalnız değişen parçalar → HomeNight.aseprite
# python Tools/aseprite/task_5d/esya/gece.py
import random
from parcala import *
import masa, sandik
CK = dict(r=('5E1C2C', 'D8424E', 'FF8A8A'), b=('1E3470', '4080E8', '90C4FF'), y=('6A4C1C', 'E8B432', 'FFE88A'), g=('1C5236', '3CB464', '92F0A8'))
def path(pts): # 45 derece kırılan yol
    P = []
    for (a, b), (d, e) in zip(pts, pts[1:]):
        n = max(abs(d - a), abs(e - b), 1); P += [(round(a + (d - a) * i / n), round(b + (e - b) * i / n)) for i in range(n)]
    return P + [pts[-1]]
def night():
    tv2.W, tv2.H = W0, H0; D, _ = build_layers(); N = {}
    # gökyüzü yerine boşluk: mor-lacivert sis ve yıldızlar
    s = C(); rnd = random.Random(12); ys = [y for _, y in D['SkyDay']]; y0, y1 = min(ys), max(ys)
    for x, y in D['SkyDay']:
        t = (y - y0) / (y1 - y0); m = min(WS, key=lambda w: abs(x - w[0]))[0]; b = ((x - m) * .7 + (y - y0) - 18) / 7 # çapraz sis kuşağı
        k = '6E4A9A' if abs(b) < .45 else '4E3C86' if abs(b) < 1 else '30306E' if abs(b) < 1.7 else '20245A' if t < .6 else '262A64'; s.p(x, y, k)
        if rnd.random() < .045: s.p(x, y, rnd.choice(('F4F6FF', 'B8C8FF', 'FFD8F0')))
    N['NightSky'] = s.d
    N['NightBeam'] = {q: (*X('8CB4FF'), 58) for q in D['BeamDay']}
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
    # dört kablo: gerçek kablo gibi gevşek, dolanmış, birbirinin üstünden geçer; halının altından yamuk yumuk çıkar
    PT = dict(
        r=[(130, 154), (126, 163), (137, 171), (150, 168), (153, 177), (144, 181), (141, 174), (152, 171), (166, 183), (157, 197), (163, 211), (156, 228)],
        b=[(152, 154), (158, 162), (146, 173), (157, 186), (174, 188), (179, 200), (167, 207), (160, 215), (164, 228)],
        g=[(203, 154), (208, 164), (196, 173), (205, 184), (214, 177), (205, 169), (194, 181), (181, 192), (168, 196), (182, 211), (177, 228)],
        y=[(122, 100), (113, 111), (120, 122), (111, 137), (119, 150), (138, 160), (160, 165), (181, 172), (174, 185), (158, 191), (170, 205), (175, 215), (170, 228)])
    c = C(); P_ = {n: spline(p) for n, p in PT.items()}
    for n in 'rbgy':
        for a_, b_ in P_[n]: # üstten geçerken alttakini kısa bir gölgeyle keser
            for u, v in ((-1, 0), (1, 0), (0, -1)): c.p(a_ + u, b_ + v, '2A1C30') if (a_ + u, b_ + v) in c.d else None
            c.p(a_, b_ + 1, '1E1428')
        for j, (a_, b_) in enumerate(P_[n]): c.p(a_, b_, CK[n][1] if j % 11 > 1 else CK[n][2])
    N['Cables'] = c.d; hump = C()
    for n, H_ in (('r', [(146, 102), (138, 116), (127, 128), (137, 142), (130, 153)]), ('b', [(158, 102), (150, 118), (160, 140), (152, 153)]), ('g', [(186, 102), (207, 114), (196, 124), (210, 141), (203, 153)])):
        for a_, b_ in spline(H_): hump.d[a_, b_] = (*X('F0A8A0'), 34); hump.d[a_, b_ + 1] = (*X('20122A'), 52)
    N['RugHumps'] = hump.d
    global FLOW; FLOW = [{q: X(CK[n][2]) for n in 'rbgy' for j, q in enumerate(P_[n]) if (j - f * 3) % 48 < 3 and c.d.get(q) is not None} for f in range(16)] # TV'den odalara akan sinyal
    return D, N
if __name__ == '__main__':
    kg, kp = kid(); D, N = night(); print({k: len(v) for k, v in N.items()}); ase('HomeNight', W0, H0, [(k, [v]) for k, v in N.items()]); ase('HomeCables', W0, H0, [('Flow', FLOW)], .06)
    P = {}
    for d in [D['Back'], N['NightSky'], N['NightBeam'], N['NightBulbs'], N['RugHumps'], N['Cables'], FLOW[0], D['Shelf'], N['PhotoMissing'], N['ShelfBooks'], D['Tv'], D['ScreenOn'], D['Desk'], N['DeskClear'], N['Disk'], D['Bag'], D['Chair'], D['Bed'], D['Nightstand'], N['LampOff'], D['Castle'], D['Truck'], D['Chest'], N['ChestWeapons'], D['Cushion'], D['PadFloor']]:
        for q, v in d.items(): a = v[3] / 255 if len(v) > 3 else 1; o = P.get(q, (0, 0, 0)); P[q] = tuple(o[t] * (1 - a) + v[t] * a for t in range(3))
    big([[P.get((x, y), (14, 11, 22)) for x in range(W0)] for y in range(H0)], 'docs/mockups/5d/oda/gece_parca_denetim.png', 4)
