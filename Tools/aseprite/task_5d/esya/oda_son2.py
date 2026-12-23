# Çocuğun odası, ikinci son hâl: her eşyanın bir sebebi var. python Tools/aseprite/task_5d/esya/oda_son2.py [gunduz|aksam|akis|yakin]
import sys
from oda_son import *
KP = None
SIT = ("...##bbbbbbbb##... ..#aabbbbbbbbaa#.. .#aaaabbbbbbaaaa#. .#aaaaaaaaaaaaaa#. .#ab#aaaaaaaa#ba#. "
       "..#b#aaaaaaaa#b#.. .###abbbbbbbba###. #ddd##########ddd# #ddddeddddddedddd# .#wwddeeeeeeddww#. ..##############..").split()
def child(c, cx, b, kp, pose): # b: taban. sit: bağdaş kurmuş, arkadan; stand: ayakta, arkadan
    K = set(); head = cocuk_ev.HA['b']
    def put_(rows_, x, y):
        for j, r in enumerate(rows_):
            for i, ch in enumerate(r):
                if ch in kp and ch != '.': c.p(x + i, y + j, kp[ch]); K.add((x + i, y + j))
    if pose == 'sit': put_(SIT, cx - 9, b - 10); put_(head, cx - 8, b - 9 - len(head))
    else:
        g = cocuk_ev.fig((cocuk_ev.BODY['B']['b'], 14), (head, 1)); put_([''.join(r) for r in g], cx - 8, b - 23)
    return K
def cush3(c, cx, b, k): # ince oval minder 24x9, çocuğa göre
    d, m_, l = k; ell2(c, cx + 1, b, 13, 3)
    for j, q in enumerate((5, 2, 1, 0, 0, 0, 0, 1, 2, 5)):
        y = b - 9 + j; c.r(cx - 12 + q - 1, y, 26 - 2 * q, 1, O); c.r(cx - 12 + q, y, 24 - 2 * q, 1, l if j < 2 else m_ if j < 6 else d)
    c.r(cx - 7, b - 10, 14, 1, O); c.r(cx - 7, b + 1, 14, 1, O); c.r(cx - 7, b - 9, 14, 1, 'D8CCB0'); c.r(cx - 1, b - 6, 2, 2, d); c.p(cx - 3, b - 5, d); c.p(cx + 2, b - 5, d)
def frame2(c, R, cap): # köşeleri yuvarlanan duvar kalınlığı
    o, d, m, l = cap; T = 7; ins = {(x, y) for x in range(R.x0, R.x1) for y in range(R.top(x), R.bot(x))}; c.r(0, 0, R.w, R.h, '0E0B16')
    edge = [q for q in ins if any((q[0] + a, q[1] + b) not in ins for a in (-1, 0, 1) for b in (-1, 0, 1))]; dist = {}
    off = [(a, b, (a * a + b * b) ** .5) for a in range(-T, T + 1) for b in range(-T, T + 1) if a * a + b * b <= (T + .4) ** 2]
    for x, y in edge:
        for a, b, r in off:
            q = (x + a, y + b)
            if q not in ins and r < dist.get(q, 99): dist[q] = r
    for (x, y), r in dist.items(): c.p(x, y, o if r < 1.5 or r > T - .5 else l if r < 2.5 else d if r > T - 1.6 else m)
    low = {}
    for x, y in dist: low[x] = max(low.get(x, 0), y)
    for x, y in low.items(): [c.p(x, y + j, d if j < 3 else o) for j in range(4)]
def night2(c, x, b): # komodin yandan: çekmecesi odaya (sağa) açılır
    w = 20; under2(c, x, b, w); c.r(x - 1, b - 25, w + 2, 25, O); board(c, x, b - 24, w, 11, 'a', 3); c.r(x, b - 24, w, 1, WD['b']); c.r(x, b - 13, w, 1, 'C99A66'); board(c, x + 1, b - 12, w - 2, 10, 'c', 4)
    c.r(x + 3, b - 10, w - 6, 6, WD['d']); c.r(x + 4, b - 9, w - 7, 5, WD['c']); c.r(x + 4, b - 5, w - 7, 1, WD['b']); c.r(x, b - 3, w, 2, WD['d'])
    c.r(x + w, b - 13, 4, 8, O); c.r(x + w, b - 12, 3, 6, WD['a']); c.r(x + w, b - 12, 3, 1, WD['hi']); c.r(x + w + 3, b - 10, 2, 2, 'E0BE78') # aralık çekmecenin yan kenarı ve kulpu
    m = x + 7; c.r(m - 4, b - 21, 8, 3, O); c.r(m - 3, b - 21, 6, 2, 'C2A05C'); c.r(m - 2, b - 28, 4, 8, O); c.r(m - 1, b - 28, 2, 7, 'D8B050')
    for j in range(11): q = 3 + j // 2; c.r(m - q - 1, b - 39 + j, 2 * q + 2, 1, O); c.r(m - q, b - 39 + j, 2 * q, 1, 'FFE9A8' if j > 3 else 'F6CE82'); c.p(m - q, b - 39 + j, 'E0A860'); c.p(m + q - 1, b - 39 + j, 'D08E50')
    c.r(m - 3, b - 40, 6, 1, O); c.r(m - 9, b - 28, 18, 1, O)
    c.r(x + 13, b - 20, 6, 5, O); c.r(x + 14, b - 19, 4, 3, 'A65A4E'); c.r(x + 14, b - 19, 4, 1, 'D8CDB4') # başucu kitabı
def chest3(c, x, b): # açık sandık, yandan: kapağı sağ duvara yaslı, içi yukarıdan görünür
    w, d, h = 32, 28, 17; f = b - h; y = f - d; under2(c, x, b, w + 4)
    c.r(x + w - 1, y - 19, 7, d + h + 20, O); c.r(x + w, y - 18, 5, d + 16, PT['b']); c.r(x + w, y - 18, 1, d + 16, PT['hi']); c.r(x + w + 4, y - 18, 1, d + 16, PT['d']); c.r(x + w, y + d - 2, 5, h + 1, PT['c']) # dik duran kapak
    for e in (y - 13, y + d - 12): c.r(x + w, e, 5, 5, IR['a']); c.r(x + w, e, 5, 1, IR['hi']); c.p(x + w + 2, e + 2, 'F0D898')
    c.r(x - 1, y - 1, w + 1, d + 2, O); c.r(x, y, w - 1, d, PT['a']); c.r(x, y, w - 1, 1, PT['hi']); c.r(x, y, 1, d, PT['hi']); c.r(x + 3, y + 3, w - 7, d - 6, O); c.r(x + 4, y + 4, w - 9, d - 7, '2C1C18'); c.r(x + 4, y + 4, w - 9, 3, '1A100E')
    t = C(); T_ = t # içindekiler: top, kılıç, robot, kumaş; ağzın dışına taşmaz
    for a, e, ww, k, l in ((4, 18, 12, '5E4A6E', '8A7698'), (15, 19, 12, '4C6648', '7A9470')): t.r(x + a, y + e, ww, 9, k); t.r(x + a, y + e, ww, 1, l)
    art(t, x + 5, y + 19, "...####... .##hhaa##. .#hhaaaab# #wwwwwwvv# #wwwwwwvv# .#aaaaabb# .##aabbb#. ...####...".replace('.#hhaaaab#', '.#hhaaab#.').replace('.#aaaaabb#', '.#aaaabb#.').replace('.##aabbb#.', '.##abbb##.'), {'#': O, 'h': 'E89878', 'a': 'BE5A46', 'b': '8A3A30', 'w': 'F0E4CC', 'v': 'C8B898'})
    art(t, x + 15, y + 23, "....#..... ..######.. .#hmmmmd#. .#wkmwkd#. .#mmmmmd#. .#mkkkmd#. ..######.. .#hmmmmd#. #hmrmymmd# #hmmmmmmd#", {'#': O, 'h': 'D8E0E4', 'm': '98A4AA', 'd': '66727A', 'w': 'F6F0DC', 'k': '2A2E34', 'r': 'BE4A40', 'y': 'D8B050'})
    for (a, e), v in t.d.items():
        if x + 4 <= a < x + w - 5 and y + 4 <= e < y + d - 3: c.p(a, e, v)
    c.r(x - 1, f, w + 1, h + 1, O); c.r(x, f, w - 1, h - 1, PT['c']); c.r(x, f, w - 1, 1, PT['hi']); [c.r(x, f + j, w - 1, 1, PT['d']) for j in (5, 10)]; [c.r(x, f + j, w - 1, 1, PT['b']) for j in (1, 6, 11)]
    for a in (x, x + w - 5): c.r(a, f, 4, h - 1, IR['b']); c.r(a, f, 1, h - 1, IR['a']); [c.p(a + 2, f + j, 'F0D898') for j in (2, 8, 14)]
    c.r(x + 10, f + 4, 11, 7, O); c.r(x + 11, f + 5, 9, 4, 'C8AE78'); c.r(x + 12, f + 5, 7, 2, PT['d']); c.r(x + 11, f + 9, 9, 1, '8E7448') # ip kulp
    c.r(x - 3, y + 10, 4, 8, O); c.r(x - 2, y + 11, 2, 6, IR['a']); c.r(x - 2, y + 11, 2, 1, IR['hi'])
def block(c, x, b, k, w=8, h=8):
    u, v, l = {'r': ('A8483E', '7A302A', 'D87A68'), 'b': ('5470A0', '3A4E74', '8CA4CC'), 'y': ('C99B32', '94701E', 'F0CC68'), 'g': ('5E8656', '426442', '8FB07A'), 'w': ('C9A074', '94704A', 'E8C89C')}[k]
    c.r(x - 1, b - h, w + 2, h + 1, O); c.r(x, b - h + 1, w, h - 1, u); c.r(x, b - h + 1, w, 1, l); c.r(x, b - h + 1, 1, h - 1, l); c.r(x, b - 1, w, 1, v)
def castle(c, x, b): # küplerden kale, kamyon ona küp taşıyor
    ell2(c, x + 15, b, 22, 4)
    for i, k in enumerate('rybg'): block(c, x + (i if i < 2 else i) * 9 - 1, b, k) if i in (0, 3) else None
    block(c, x + 8, b - 8, 'w', 17, 5); block(c, x - 1, b - 8, 'b'); block(c, x + 26, b - 8, 'y')
    for a, k in ((x + 3, 'D87A68'), (x + 30, '8CA4CC')): # çatı külahları
        for j in range(6): c.r(a - 2 - j // 2, b - 22 + j, 5 + 2 * (j // 2), 1, O)
        for j in range(5): c.r(a - j // 2, b - 21 + j, 1 + 2 * (j // 2), 1, k); c.p(a + j // 2, b - 21 + j, 'A85A4C' if k == 'D87A68' else '6484AC')
    block(c, x + 12, b - 13, 'g', 9, 6); c.r(x + 16, b - 27, 1, 8, O); c.r(x + 17, b - 27, 5, 3, 'E4DAC2'); c.r(x + 17, b - 25, 5, 1, 'B4584A') # bayrak
    c.r(x + 9, b - 6, 15, 7, '1A1014'); c.r(x + 9, b, 15, 1, '4A3A34')
def truck(c, x, b):
    ell2(c, x + 11, b, 14, 3); block(c, x + 4, b - 10, 'y', 7, 6)
    c.r(x, b - 13, 15, 9, O); c.r(x + 1, b - 12, 13, 7, 'A8483E'); c.r(x + 1, b - 12, 13, 1, 'D87A68'); c.r(x + 1, b - 9, 13, 1, '7A302A'); c.r(x + 1, b - 6, 13, 1, '7A302A')
    c.r(x + 14, b - 13, 9, 9, O); c.r(x + 15, b - 12, 7, 7, 'D0A468'); c.r(x + 15, b - 12, 7, 1, 'EACB94'); c.r(x + 18, b - 10, 3, 2, '9AB8C0'); c.p(x + 21, b - 6, 'F6E8B0'); c.r(x, b - 5, 23, 2, O)
    for a in (x + 2, x + 14): art(c, a, b + 1, "..###.. .#kkk#. #kkkkk# #kkgkk# #kkkkk# .#kkk#. ..###..", {'#': O, 'k': '4A3A34', 'g': 'D0A468'})
def plate(c, x, b): ell2(c, x + 7, b, 8, 2); art(c, x, b, "...#######... .##wwwwwww##. #wwssssssssw# #wsaasssaasw# #wsabcaabbsw# #wwsbbacbsww# .##wwwwwww##. ...#######...", {'#': O, 'w': 'E8ECF0', 's': 'B8C0CC', 'a': 'D09A5C', 'b': 'A8703C', 'c': '5A3420'}) # kurabiye tabağı
def cable(c, pts): # yumuşak kablo
    P = []
    for (a, b), (d, e) in zip(pts, pts[1:]):
        n = max(abs(d - a), abs(e - b), 1); P += [(round(a + (d - a) * i / n), round(b + (e - b) * i / n)) for i in range(n)]
    for q in P: c.p(*q, '2A2230')
def room_v2(kp, ev, pose='sit', white=False, pad_on=False):
    w = 332; cx = w // 2; x0, x1 = 10, w - 10; al = 95
    c_ = lambda x: abs(x - cx + .5) < al
    e = lambda x: min(x - x0, x1 - 1 - x)
    R = Room(w, 232, x0, x1, lambda x: 10 if c_(x) else 24 + max(0, 5 - e(x)), lambda x: 86 if c_(x) else 100, lambda x: 220 if abs(x - cx + .5) < 19 else 209 - max(0, 14 - e(x)))
    def wall(x, j, up_):
        if up_ == 1: return X('241E2C')
        if up_ <= 6: return X('C4B8A0' if up_ == 6 else 'A0957F')
        if up_ <= 20: return X('6A6474' if (x - cx) % 12 == 0 else 'A89E90' if (x - cx) % 12 == 1 else '938A80')
        if up_ <= 23: return X('CCC0A6' if up_ == 22 else '4A4656' if up_ == 21 else '8E8478')
        if j in (0, 1): return X('8A8478')
        k = (x - cx) % 16; return X('4F7078' if k < 8 else '466570') if k not in (0, 8) else X('5E8288')
    c = start(R); frame2(c, R, ('17101C', '3E2C38', '5E4450', '9A7468')); fill_room(c, R, wall, planks(['7A5E56', '725850', '80645A'], '4C3A40'))
    ws = [(cx - 72, 26), (cx + 72, 26)]; [win3(c, m, y, ev) for m, y in ws]
    bulbs = []; garland(c, x0 + 4, cx - al - 1, 29, 4, bulbs); garland(c, cx + al + 1, x1 - 4, 29, 4, bulbs)
    for i in range(62): tint(c, cx - 30 + i, 34, .35); tint(c, cx - 30 + i, 35, .2)
    cabinet(c, cx, 12, ''); sx, dx = x0 + 34, x1 - 32
    rug2(c, cx, 90, 124, 64, ('5E2E3C', '34506A', '94504A', 'D2AE78')) # halının ucu sehpanın altında
    under2(c, sx - 25, 110, 50); kitaplik.body(c, sx, 42); kitaplik.fill(c, sx, 42)
    ba = tvset(c, cx, 100, ev, 96); game(c, cx, ba, ev)
    poster2(c, dx - 21, 40); under2(c, dx - 27, 116, 54); full3(c, dx, 116); lamp(c, dx + 10, 90, ev); bag(c, dx + 12, 122); ell2(c, dx - 1, 124, 11, 3); chair4(c, dx - 3, 124)
    bed(c, x0 + 3, 164); night2(c, x0 + 3, 196)
    chest3(c, x1 - 39, 196); castle(c, x1 - 92, 190); truck(c, x1 - 124, 196)
    kb = 136
    cush3(c, cx + 30, kb + 1, ('4A6248', '6E8C62', '92AE80'))
    if pose == 'sit': cush3(c, cx, kb + 1, ('3E5A66', '5A7C88', '7C9CA6'))
    if pad_on: cable(c, [(cx + 38, ba + 1), (cx + 38, 103), (cx + 34, 109), (cx + 22, 113), (cx + 10, 112), (cx, 117)]); pad(c, cx - 6, 121)
    else: cable(c, [(cx + 38, ba + 1), (cx + 38, 103), (cx + 34, 109), (cx + 22, 113), (cx + 12, 112), (cx + 3, 116), (cx, 122)])
    plate(c, cx - 30, kb); K = set()
    if pose == 'sit': K = child(c, cx, kb - 2, kp, 'sit')
    elif pose == 'stand': cush3(c, cx, kb + 1, ('3E5A66', '5A7C88', '7C9CA6')); K = child(c, cx, kb + 22, kp, 'stand')
    finish(c, R, K, ev, [(x0 + 10, 164, 78, 62, 1.0), (dx + 8, 92, 56, 44, .95)], ws, ba, cx, (.78, .73, .87), bulbs if ev else ()); return c, R, ba, cx
def crop(c, x, y, w, h, k): return [[c.d.get((x + i // k, y + j // k), (0, 0, 0)) for i in range(w * k)] for j in range(h * k)]
def flow(kp): # üç kare: kol yerde, kolu alıp oturdu, kamera ekrana yaklaştı ve kaset seçimi
    a, _, ba, cx = room_v2(kp, True, 'stand', pad_on=True); b, _, _, _ = room_v2(kp, True, 'sit')
    A = crop(a, cx - 100, 14, 200, 150, 3); B_ = crop(b, cx - 60, 52, 120, 90, 5); Z = crop(b, cx - 30, ba - 42, 60, 45, 10)
    t = C(); W_, H_ = 160, 125; tv2.W, tv2.H = W_, H_ # ekranın içi, oyunun ince pikselinde
    for j in range(H_):
        for i in range(W_): d = (((i - 80) / 80) ** 2 + ((j - 62) / 62) ** 2) ** .5; t.p(i, j, tuple(v * (1.35 - .55 * min(1, d)) for v in X('20264A')))
    for i in range(0, W_, 2): t.mix(i, 104, '8CA4FF', .25)
    xs = [5, 36, 67, 98, 129]
    for x, k in zip(xs, 'rboyg'):
        q = C(); large(q, x, 44 if k != 'o' else 36, k)
        for (u, v), col in q.d.items(): m = sum(col) / 3; t.p(u, v, col if k == 'o' else tuple(col[n] * .22 + X('20264A')[n] * .55 + m * .05 for n in range(3)))
        if k != 'o': t.r(x + 9, 54, 8, 7, 'A8B0D0'); t.r(x + 10, 50, 6, 4, 'A8B0D0'); t.r(x + 11, 51, 4, 3, '2A3050'); t.r(x + 12, 56, 2, 3, '2A3050') # kilit
    for (u, v) in [(65 + i, y) for i in range(30) for y in (33, 63)] + [(x, 33 + i) for i in range(31) for x in (65, 94)]: t.p(u, v, 'FFF6C8')
    for i in range(5): t.r(80 - i, 70 + i, 2 * i + 1, 1, 'FFF6C8')
    for j in range(0, H_, 2):
        for i in range(W_): t.mul(i, j, .86)
    ox, oy = (30 - 16) * 10, (42 - 33) * 10
    for j in range(250):
        for i in range(320):
            u, v = min(i, 319 - i), min(j, 249 - j)
            if (u < 14 and v < 14 and (14 - u) ** 2 + (14 - v) ** 2 > 196): Z[oy + j][ox + i] = (12, 12, 20); continue
            Z[oy + j][ox + i] = t.d[i // 2, j // 2]
    g = [(14, 11, 22)] * 16; return [r1 + g + r2 + g + r3 for r1, r2, r3 in zip(A, B_, Z)]
if __name__ == '__main__':
    kg, kp = kid(); D = 'docs/mockups/5d/oda/'
    for m in sys.argv[1:] or ('gunduz', 'aksam', 'akis'):
        if m == 'akis': png(D + 'akis_otur_kolu_al_yaklas.png', flow(kp))
        else: c, R, *_ = room_v2(kp, m == 'aksam'); big(shot(c, R), f'{D}oda_son2_{m}.png', 4)
