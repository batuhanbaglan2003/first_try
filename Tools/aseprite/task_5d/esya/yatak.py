# Çocuğun yatağı: iskelet, yatak, yastık, yorgan, ayıcık ayrı parçalar. Proje klasöründen: python Tools/aseprite/task_5d/esya/yatak.py
import math
from kose import *
BW, ML = 40, 46 # yatak genişliği, döşek boyu
SH = dict(hi='F4EEDF', a='E4DBC8', b='CFC4AE', c='B1A590', d='8C8272')
def frame_head(c, cx, y): # başlık: iki babalı, ortası üç aynalı; y: üst
    x = cx - BW // 2 - 2; w = BW + 4
    c.r(x + 2, y + 2, w - 4, 24, O); board(c, x + 3, y + 3, w - 6, 22, 'b', 4); c.r(x + 3, y + 3, w - 6, 2, WD['a']); c.r(x + 3, y + 3, w - 6, 1, WD['hi']); c.r(x + 3, y + 5, w - 6, 1, WD['d'])
    n = 3; pw = 11; g = 1; X0 = cx - (n * pw + (n - 1) * g) // 2 
    for i in range(n):
        a = X0 + i * (pw + g); c.r(a, y + 7, pw, 10, WD['d']); c.r(a + pw, y + 7, 1, 10, WD['a']) if i < 2 else None; board(c, a + 1, y + 8, pw - 1, 9, 'c', 11 + i); c.r(a + 1, y + 16, pw - 1, 1, WD['a'])
    for a in (x, x + w - 5): # babalar, tepesi yuvarlak
        c.r(a, y + 1, 5, 28, O); c.r(a + 1, y, 3, 1, O); c.r(a + 1, y + 1, 3, 27, WD['b']); c.r(a + 1, y + 1, 1, 27, WD['a']); c.r(a + 3, y + 2, 1, 26, WD['c']); c.r(a + 1, y + 1, 2, 1, WD['hi']); c.r(a + 1, y + 4, 3, 1, WD['d'])
def frame_foot(c, cx, y): # ayak ucu; y: üst. yüksekliği 15 + ayak 3
    x = cx - BW // 2 - 2; w = BW + 4
    c.r(x + 3, y + 1, w - 6, 14, O); board(c, x + 4, y + 2, w - 8, 12, 'b', 8); c.r(x + 4, y + 2, w - 8, 2, WD['a']); c.r(x + 4, y + 2, w - 8, 1, WD['hi']); c.r(x + 4, y + 4, w - 8, 1, WD['d'])
    for i in range(3): a = cx - 17 + i * 12 - (0); a = cx - 17 + i * 12 if i != 1 else cx - 5; c.r(a, y + 6, 10, 6, WD['d']); c.r(a + 1, y + 7, 9, 5, WD['c']); c.r(a + 1, y + 11, 9, 1, WD['a'])
    c.r(x + 4, y + 13, w - 8, 1, WD['d'])
    for a in (x, x + w - 5): c.r(a, y, 5, 18, O); c.r(a + 1, y - 1, 3, 1, O); c.r(a + 1, y, 3, 17, WD['b']); c.r(a + 1, y, 1, 17, WD['a']); c.r(a + 3, y + 1, 1, 16, WD['c']); c.r(a + 1, y, 2, 1, WD['hi']); c.r(a + 1, y + 3, 3, 1, WD['d'])
def mattress(c, cx, y): # çarşaflı döşek
    x = cx - BW // 2
    c.r(x - 1, y, BW + 2, ML, O); c.r(x, y, BW, ML, SH['a']); c.r(x, y, 1, ML, SH['hi']); c.r(x + BW - 2, y, 1, ML, SH['b']); c.r(x + BW - 1, y, 1, ML, SH['c']); c.r(x, y, BW, 2, SH['c']); c.r(x, y + 2, BW, 1, SH['b'])
def pillow(c, cx, y): # 26x13, ortası çökük, köşeleri kulaklı
    x = cx - 13; ins = [3, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 3]
    for j, k in enumerate(ins):
        c.r(x + k - 1, y + j, 28 - 2 * k, 1, O); c.r(x + k, y + j, 26 - 2 * k, 1, 'E9E4DA')
    c.r(x + 3, y - 1, 20, 1, O); c.r(x + 3, y + 13, 20, 1, O)
    c.r(x + 3, y, 20, 1, 'FBF8F0'); c.r(x + 1, y + 1, 22, 1, 'FBF8F0'); c.r(x + 1, y + 2, 1, 8, 'FBF8F0'); c.r(x + 2, y + 11, 23, 1, 'B9B2A6'); c.r(x + 3, y + 12, 20, 1, 'A39C92'); c.r(x + 24, y + 3, 1, 8, 'C9C2B6')
    for j, (a, b) in enumerate(((9, 8), (7, 12), (6, 14), (7, 12), (9, 8))): c.r(x + a, y + 4 + j, b, 1, 'D6D0C4') # başın bıraktığı çukur
    c.r(x + 7, y + 4, 4, 1, 'C2BBAF'); c.r(x + 6, y + 5, 2, 1, 'C2BBAF'); c.r(x + 11, y + 9, 7, 1, 'F6F2E8')
    for a, b in ((3, 3), (4, 4), (22, 3), (21, 4), (3, 10), (4, 9), (22, 10), (21, 9)): c.p(x + a, y + b, 'C2BBAF') # köşe kırışıkları
QU = dict(
 A=dict(n='3E5674', m='4C688A', l='6A88A8', d='2C3E58', k='D8C9A6', r='8E4A44', u='A8B4C0'), # lacivert ekose
 B=dict(n='8A4632', m='A65A3E', l='C67E58', d='632E24', k='E2C48E', r='4E3A44', u='D8B898'), # kiremit, geniş şerit
 C=dict(n='2E3450', m='3A4264', l='58628C', d='20243A', k='D9C27C', r='8C96BC', u='8890B0')) # gece mavisi, yıldız ve gezegen
def quilt(c, cx, y, kind): # y: döşek üstü. sol yanda düz, sağ köşesi açılmış yorgan
    P = QU[kind]; x = cx - BW // 2; bot = y + ML + 3
    top = lambda i: y + 17 + (0 if i < 22 else (i - 22) * 3 // 4) + (1 if 6 < i < 15 else 0)
    warp = lambda i, j: int(round(math.sin(j / 6.5 + i / 11) * 1.1))
    for i in range(-1, BW + 1):
        t = top(max(0, i)); c.p(x + i, t - 1, O)
        for j in range(t, bot):
            v = j - (y + 17); a = i + warp(i, j); q = P['m']
            if kind == 'A':
                if a % 10 in (0, 1, 2) : q = P['n']
                if v % 10 in (0, 1, 2): q = P['n'] if q == P['m'] else P['d']
                if a % 10 == 6 : q = P['r']
                if v % 10 == 6: q = P['r'] if a % 10 != 6 else P['k']
            elif kind == 'B':
                s_ = (v + round(math.sin(i / 7) * 1.2)) % 16
                q = P['m'] if s_ < 8 else P['k'] if s_ in (8, 15) else P['n']
            c.p(x + i, j, q)
    if kind == 'C':
        st = lambda a, b: (c.p(a, b, P['k']), c.p(a - 1, b, P['k']), c.p(a + 1, b, P['k']), c.p(a, b - 1, P['k']), c.p(a, b + 1, P['k']))
        for a, b in ((6, 24), (31, 34), (11, 43), (34, 45)): st(x + a, y + b)
        for a, b in ((14, 23), (24, 29), (4, 34), (19, 39), (27, 44), (36, 39), (9, 30)): c.p(x + a, y + b, P['r'])
        for j, (a, w) in enumerate(((2, 4), (1, 6), (0, 8), (0, 8), (1, 6), (2, 4))): c.r(x + 14 + a, y + 30 + j, w, 1, 'B07A58' if j not in (2,) else 'D8A478')
        c.r(x + 12, y + 33, 12, 1, P['k']); c.r(x + 14, y + 32, 8, 1, 'D8A478')
    for i in range(-1, BW + 1): # hacim: sol ışık, sağ ve yanlardan sarkan kısım koyu
        for j in range(top(max(0, i)), bot):
            k = 1.0
            if i < 1: k = .80
            elif i == 1: k = 1.22
            elif i > BW - 3: k = .66
            elif i > BW - 7: k = .84
            if j > bot - 4: k *= .78
            c.mul(x + i, j, k)
    def fold(pts, dk=.74, lt=1.22): # kıvrım: koyu çizgi, yanında ışık
        for (a, b), (d, e) in zip(pts, pts[1:]):
            n = max(abs(d - a), abs(e - b), 1)
            for i in range(n): X_, Y_ = round(a + (d - a) * i / n), round(b + (e - b) * i / n); c.mul(x + X_, y + Y_, dk); c.mul(x + X_ + 1, y + Y_, dk + .1); c.mul(x + X_ - 1, y + Y_, lt)
    fold([(27, 24), (24, 29), (23, 36)]); fold([(33, 30), (31, 36), (32, 42)]); fold([(8, 20), (10, 27), (9, 33)]); fold([(15, 48), (16, 42), (14, 37)]); fold([(5, 48), (6, 43)]); fold([(35, 48), (34, 44)]); fold([(25, 48), (26, 43)])
    for i in range(0, BW): # devrilmiş üst kenar: astarı görünür
        t = top(i); h = 4 if i < 22 else 4 + (i - 22) // 5
        for j in range(h): c.p(x + i, t + j, P['u'] if j < h - 1 else P['d'])
        c.p(x + i, t, tuple(min(255, v * 1.18) for v in X(P['u'])))
        if i > BW - 3: [c.mul(x + i, t + j, .75) for j in range(h)]
    for i in range(BW - 3, BW + 1): c.p(x + i, top(BW - 1) + 9, O) if i > BW else None
    c.r(x - 2, y + 17, 1, ML - 14, O); c.r(x + BW + 1, top(BW - 1), 1, bot - top(BW - 1), O)
def bear(c, x, y): # oturan ayıcık 13x14; tek düğme gözü, yamalı
    P = {'#': O, 'a': 'A87C50', 'b': '86603C', 'c': 'C89C6C', 'w': 'E0C49A', 'k': '1E1412', 'r': '7E3A36'}
    T = ".##.....##... #ab#####ab#.. #bcaaaaabb#.. .#caaaaab#... #caakaakab#.. #aawwwwaab#.. #aawkkwabb#.. .#bwwwwb##... ##rrrrrr###.. #ab#aawa#ab#. #ab#awwa#ab#. .##baaaab##.. #waab##baaw#. #wab#..#baw#. .###....###.."
    for j, row in enumerate(T.split()):
        for i, ch in enumerate(row):
            if ch != '.': c.p(x + i, y + j, P[ch])
def bed(c, cx, y, kind, toy=True): # y: başlık üstü
    m = y + 19; frame_head(c, cx, y); mattress(c, cx, m)
    for i in range(24): 
        for j in range(3): c.mul(cx - 11 + i, m + 15 + j, .88) if i % 2 == 0 or j == 0 else None
    pillow(c, cx, m + 3); quilt(c, cx, m, kind)
    if toy: bear(c, cx + 7, m + 9)
    frame_foot(c, cx, m + ML)
    return m + ML + 18
if __name__ == '__main__':
    tv2.W, tv2.H = 140, 130; kg, kp = kid(); D = 'docs/mockups/5d/yatak/'; P = 76
    px = bgd(P * 3, 112, 44)
    for n, k in enumerate('ABC'):
        c = C(); cx = 28; e = bed(c, cx, 18, k)
        for j in range(46, e - 1):
            for i in range(min(4, (j - 44) // 2)): px[j][n * P + cx + 22 + i] = tuple(v * .74 for v in px[j][n * P + cx + 22 + i])
        for i in range(-21, 26): px[e - 1][n * P + cx + i] = X('5E3C28')
        put(px, c.d, n * P); sprite(px, kg.g, kp, n * P + 56, 72)
    big(px, D + 'yatak_1.png', 5)
    px = bgd(150, 72, 0); c = C(); tv2.W = 160 # parçalar
    frame_head(c, 26, 3); frame_foot(c, 26, 40); pillow(c, 72, 6); bear(c, 66, 30); q = C(); quilt(q, 120, -12, 'A'); c.d.update({k: v for k, v in q.d.items() if k[1] >= 0}); put(px, c.d); big(px, D + 'yatak_2_parcalar.png', 7)
