# Çalışma masası, üçüncü tur: küçük ve sade çocuk masası (54 geniş), üst rafsız.
from masa2 import *
W4, T4, F4 = 54, 13, 23
def desk3(c, cx, b): # b: ayak altı
    x = cx - W4 // 2; f = b - F4; y = f - T4; pw = 15
    c.r(x - 2, y - 1, W4 + 4, T4 + 4, O); board(c, x - 1, y, W4 + 2, 7, 'a', 60); board(c, x - 1, y + 7, W4 + 2, T4 - 7, 'a', 61); c.r(x - 1, y, W4 + 2, 1, WD['b']); c.r(x - 1, y + 6, W4 + 2, 1, WD['b'])
    c.r(x - 1, f - 1, W4 + 2, 1, 'C99A66'); c.r(x - 1, f, W4 + 2, 1, WD['b']); c.r(x - 1, f + 1, W4 + 2, 1, WD['d'])
    g, gw = x + pw + 1, W4 - 2 * pw - 2; c.r(g, f + 3, gw, F4 - 7, '24150F'); c.r(g, f + 3, gw, 3, WD['b']); c.r(g, f + 3, gw, 1, WD['c']); c.r(g, f + 6, gw, 1, O)
    for s in (x, x + W4 - pw):
        c.r(s - 1, f + 2, pw + 2, F4 - 3, O); board(c, s, f + 3, pw, F4 - 5, 'b', 63); c.r(s, f + 3, pw, 1, WD['d']); c.r(s, f + 4, 1, F4 - 6, WD['a']); c.r(s + pw - 1, f + 4, 1, F4 - 6, WD['c'])
        for t, h in ((f + 5, 6), (f + 11, 7)): c.r(s + 1, t, pw - 2, h, WD['e']); board(c, s + 2, t + 1, pw - 4, h - 2, 'b', 64); c.r(s + 2, t + 1, pw - 4, 1, WD['a']); c.r(s + pw // 2 - 2, t + 3, 5, 1, 'E0BE78')
        for a in (s, s + pw - 4): c.r(a, b - 2, 4, 3, O); c.r(a + 1, b - 2, 2, 2, WD['c'])
def note(c, cx, y): # açık defter, 20x9
    x = cx - 10; c.r(x - 1, y, 22, 10, O); c.r(x, y + 1, 20, 8, 'F2ECDC'); c.r(x, y + 8, 20, 1, 'BDB299'); c.r(cx - 1, y + 1, 1, 8, 'CFC4AC'); c.r(cx, y + 1, 1, 8, 'A89C84')
    c.r(x + 2, y + 6, 6, 1, '7A9A5E'); c.r(x + 2, y + 4, 4, 2, 'C4835E'); c.r(x + 2, y + 3, 4, 1, '8E4A44'); c.p(x + 7, y + 5, 'D8883A'); c.p(x + 7, y + 2, 'E0B040')
    for j, q in enumerate((6, 5, 6)): c.r(cx + 2, y + 2 + j * 2, q, 1, '8C94A8')
def chair4(c, cx, b, scarf=True): # 16x24, kemerli
    x = cx - 8; c.r(x + 2, b - 12, 12, 6, O); c.r(x + 3, b - 11, 10, 3, '6A3A3C'); c.r(x + 3, b - 11, 10, 1, '9A5E5A'); c.r(x + 3, b - 8, 10, 1, WD['a'])
    for a in (x, x + 13): c.r(a, b - 21, 3, 21, O); c.r(a + 1, b - 20, 1, 19, WD['a'])
    for a in (x + 5, x + 9): c.r(a - 1, b - 20, 4, 9, O); c.r(a, b - 20, 2, 8, WD['b']); c.r(a, b - 20, 1, 8, WD['a'])
    for i in range(16): q = 0 if 4 <= i <= 11 else 1 if 1 <= i <= 14 else 2; c.r(x + i, b - 25 + q, 1, 6, O); (c.r(x + i, b - 24 + q, 1, 4, WD['a']), c.p(x + i, b - 24 + q, 'C99A66'), c.p(x + i, b - 21 + q, WD['c'])) if 0 < i < 15 else None
    c.r(x + 3, b - 4, 10, 2, O); c.r(x + 3, b - 4, 10, 1, WD['b'])
    if scarf:
        s = x + 9; c.r(s - 1, b - 26, 6, 4, O); c.r(s, b - 25, 4, 3, 'B4483E'); c.r(s, b - 25, 4, 1, 'D87A68')
        for a, h in ((s, 11), (s + 2, 8)): c.r(a - 1, b - 23, 4, h, O); c.r(a, b - 23, 2, h - 1, 'B4483E'); c.r(a, b - 23, 1, h - 1, 'CE6456'); c.r(a, b - 23 + h - 3, 2, 1, 'E8D0B0')
def full3(c, cx, b):
    desk3(c, cx, b); y = b - F4 - T4; x = cx - W4 // 2; cup(c, x + 2, y + 9); note(c, cx - 2, y + 2); lamp(c, x + W4 - 17, y + 10, False)
