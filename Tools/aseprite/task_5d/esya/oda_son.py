# Çocuğun odası, son hâl: girintili oda + ampuller + kesik alt köşeler + TV'de oyunun kendisi. python Tools/aseprite/task_5d/esya/oda_son.py [gunduz|aksam]
import sys
from odalar import *
def game(c, cx, ba, on): # camın içine oyundan bir an: lacivert arena, beyaz çocuk, dört renk düşman
    if not on: return
    x, y, w, h = cx - 16, ba - 33, 32, 25
    for j in range(h):
        for i in range(w):
            if (i in (0, w - 1) and j in (0, 1, h - 2, h - 1)) or (i in (1, w - 2) and j in (0, h - 1)): continue
            k = X('1C2038' if (i // 4 + j // 4) % 2 else '20253F'); d = ((i - 15) ** 2 + (j - 14) ** 2) ** .5
            c.p(x + i, y + j, tuple(v * (1.55 if d < 6 else 1.25 if d < 10 else 1) for v in k))
    for i in range(2, w - 2): c.p(x + i, y + 1, 'E0524A' if i < 16 else '4A8CF0'); c.p(x + i, y + h - 2, 'E8C040' if i < 16 else '48C878')
    for j in range(2, h - 2): c.p(x + 1, y + j, 'E0524A' if j < 12 else 'E8C040'); c.p(x + w - 2, y + j, '4A8CF0' if j < 12 else '48C878')
    a, b = x + 14, y + 11; c.r(a, b, 4, 3, 'F4F6FF'); c.r(a, b, 4, 1, 'A8B0D0'); c.r(a, b + 3, 4, 1, 'D84A40'); c.r(a, b + 4, 4, 2, 'F4F6FF'); c.p(a + 1, b + 2, '20253F'); c.p(a + 3, b + 2, '20253F'); c.p(a + 1, b + 6, 'C8CEE8'); c.p(a + 2, b + 6, 'C8CEE8') # çocuk
    for e, f, k, l in ((5, 5, 'E0524A', 'FF9A8C'), (24, 6, '4A8CF0', 'A0CCFF'), (6, 17, 'E8C040', 'FFE890'), (24, 17, '48C878', 'A0F0B8')): c.r(x + e, y + f, 4, 3, k); c.r(x + e, y + f, 4, 1, l); c.p(x + e + 1, y + f + 1, '14162A'); c.p(x + e + 3, y + f + 1, '14162A'); c.r(x + e, y + f + 3, 4, 1, k)
    for e, f in ((20, 12), (22, 10), (11, 10), (20, 15)): c.r(x + e, y + f, 2, 1, 'FFF6C8') # mermiler
    c.r(x + 4, y + 3, 6, 1, 'F4F6FF'); c.r(x + 10, y + 3, 2, 1, '5A6080')
    for i in range(6): c.mix(x + 3 + i, y + 8 - i, 'FFFFFF', .22); c.mix(x + 4 + i, y + 8 - i, 'FFFFFF', .22) # cam yansıması
def room(kg, kp, ev):
    w = 332; cx = w // 2; x0, x1 = 10, w - 10; al = 95; cut = 46
    c_ = lambda x: abs(x - cx + .5) < al
    R = Room(w, 234, x0, x1, lambda x: 10 if c_(x) else 24, lambda x: 86 if c_(x) else 100, lambda x: 222 if abs(x - cx + .5) < 19 else 212 if cut <= x - x0 < x1 - x0 - cut else 203)
    def wall(x, j, up_):
        if up_ == 1: return X('241E2C')
        if up_ <= 6: return X('C4B8A0' if up_ == 6 else 'A0957F')
        if up_ <= 20: return X('6A6474' if (x - cx) % 12 == 0 else 'A89E90' if (x - cx) % 12 == 1 else '938A80')
        if up_ <= 23: return X('CCC0A6' if up_ == 22 else '4A4656' if up_ == 21 else '8E8478')
        if j in (0, 1): return X('8A8478')
        k = (x - cx) % 16; return X('4F7078' if k < 8 else '466570') if k not in (0, 8) else X('5E8288')
    c = start(R); frame(c, R, ('17101C', '3E2C38', '5E4450', '9A7468')); fill_room(c, R, wall, planks(['7A5E56', '725850', '80645A'], '4C3A40'))
    ws = [(cx - 72, 26), (cx + 72, 26)]; [win3(c, m, y, ev) for m, y in ws]
    bulbs = []; garland(c, x0 + 2, cx - al - 1, 27, 5, bulbs); garland(c, cx + al + 1, x1 - 2, 27, 5, bulbs)
    for i in range(62): tint(c, cx - 30 + i, 34, .35); tint(c, cx - 30 + i, 35, .2)
    cabinet(c, cx, 12, '')
    sx, dx = x0 + 34, x1 - 32
    rug2(c, cx, 116, 118, 58, ('5E2E3C', '34506A', '94504A', 'D2AE78'))
    under2(c, sx - 25, 110, 50); kitaplik.body(c, sx, 42); kitaplik.fill(c, sx, 42)
    ba = tvset(c, cx, 100, ev, 96); game(c, cx, ba, ev)
    for j in range(ba + 1, 128): c.p(cx + 37 + round(2 * math.sin((j - ba) / 8)), j, '241C28') # kol kablosu konsoldan iner
    pad(c, cx + 31, 126); c.r(cx + 36, 124, 1, 2, '241C28')
    poster2(c, dx - 21, 39); under2(c, dx - 27, 116, 54); full3(c, dx, 116); lamp(c, dx + 10, 90, ev); ell2(c, dx + 1, 124, 11, 3); chair4(c, dx, 124)
    bed(c, x0 + 3, 168); stand_n(c, x0 + 4, 199)
    stack(c, x0 + 62, 202)
    chest(c, x1 - 38, 199); bag(c, x1 - 62, 152); ball(c, x1 - 58, 200)
    S.floor_toys(c, cx + 24, 198); mags(c, cx - 50, 166)
    cushion(c, cx - 18, 142, ('3E5A66', '5A7C88', '7C9CA6')); cushion(c, cx + 16, 142, ('4A6248', '6E8C62', '92AE80'))
    K = child_sit(c, cx - 18, 142, kg, kp)
    finish(c, R, K, ev, [(x0 + 14, 168, 78, 62, 1.0), (dx + 8, 92, 56, 44, .95)], ws, ba, cx, (.76, .71, .86), bulbs if ev else ()); return c, R
if __name__ == '__main__':
    kg, kp = kid()
    for m in sys.argv[1:] or ('gunduz', 'aksam'): c, R = room(kg, kp, m == 'aksam'); big(shot(c, R), f'docs/mockups/5d/oda/oda_son_{m}.png', 4)
