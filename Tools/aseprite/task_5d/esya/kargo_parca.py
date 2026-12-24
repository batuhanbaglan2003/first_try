# Kargo sahnesinin parçaları: kurye, paket, araç (ev_onu_kargo.py ve ev_onu_oyun.py kullanır)
import math
from ev_onu import *
import ev_onu as E
# ---- kurye: 16x30
CP = {'#': '161018', 'c': '3E7C84', 'C': '2A5862', 'h': '4A3028', 's': 'E8B48C', 'S': 'C08A6C', 'K': '1E1420', 'm': 'A8604C', 't': '4A8C92', 'T': '34666E', 'w': 'F0E8DC', 'p': '4C4A66', 'P': '383650', 'k': '6A4A38', 'b': 'C8925A', 'B': '9A683C', 'l': 'E8DCC4', 'q': 'E0B47C'}
HD = dict(f='....########.... ...#cccccccc#... ..#cccwwwwccc#.. ..#cccccccccc#.. .##CCCCCCCCCC##. .#CCCCCCCCCCCC#. ..#hssssssssh#.. ..#hsKssssKsh#.. ..#ssKssssKss#.. ..#ssssssssSs#.. ...#sssmmssS#... ....########....'.split(),
    b='....########.... ...#cccccccc#... ..#cccccccccc#.. ..#cccccccccc#.. ..#cccccccccC#.. ..#CCCCCCCCCC#.. ..#hhhhhhhhhh#.. ..#hhhhhhhhhh#.. ..#shhhhhhhhs#.. ..#shhhhhhhhs#.. ...#hhhhhhhh#... ....########....'.split(),
    s='....#######..... ...#cccccccc#... ..#cccccccccw#.. ..#cccccccccc#.. ..#CCCCCCCCCCC## ..#hhhCCCCCCCCC# ..#hhhsssssss##. ..#hhhssssKss#.. ..#hhsssssKss#.. ..#hhssssssss#.. ...#hssssssm#... ....########....'.split())
TO = dict(f='...#ttwttwtt#... ..#tttwttwttT#.. .#tttttttttttT#. .#t#tttttttT#T#. .#t#ttlltttT#T# .#t#tttttttT#T#. .#t#tttttttT#T#. .#s#tttttttT#s#. ..##TTTTTTTTT##.'.split(),
    b='...#tttttttt#... ..#ttttttttttT#. .#tttttttttttT#. .#t#tttttttT#T#. .#t#twwwwwtT#T#. .#t#tttttttT#T#. .#t#tttttttT#T#. .#s#tttttttT#s#. ..##TTTTTTTTT##.'.split(),
    s='.....#ttttt#.... ....#tttttttT#.. ....#tttttttT#.. ....#ttTtttTT#.. ....#ttTtttTT#.. ....#ttTtttTT#.. ....#ttTtttTT#.. ....#ttsstTTT#.. ....#TTTTTTTT#..'.split())
LF = '...#pppppPPP#... ...#ppp##PPP#... ...#ppp##PPP#... ...#ppp##PPP#... ...#ppp##PPP#... ...#pPP##PPP#... ..#kkk#..#kkk#.. ..#####..#####..'.split()
LS = [['....#ppppPPP#...', '...#ppp##PPP#...', '..#ppp#..#PPP#..', '.#ppp#....#PPP#.', '.#pp#......#PPP#', '#kkk#......#kkk#', '#kkk#......#kkkk', '.###........####'], ['....#pppPPP#....', '....#pppPPP#....', '....#ppp#PP#....', '....#ppp#PP#....', '....#ppp#kk#....', '....#ppp###.....', '....#kkkk#......', '....#####.......']]
def courier(d, step=-1, box_=False):
    L = LS[step % 2] if d == 's' and step >= 0 else LS[1] if d == 's' else [r[:] for r in LF]
    g = {}
    def put(R, y, dx=0):
        for j, r in enumerate(R):
            for i, ch in enumerate(r):
                if ch != '.': g[i + dx, y + j] = X(CP[ch])
    if d != 's' and step >= 0 and step % 2 == 0: # bir ayak kalkık
        a = step // 2 % 2
        lo = [(r[:8] + '.' * 8) if a else ('.' * 8 + r[8:]) for r in LF]; up = [('.' * 8 + r[8:]) if a else (r[:8] + '.' * 8) for r in LF]
        put(up[2:], 21); put(lo, 21)
    else: put(L, 21)
    b = 1 if step >= 0 and step % 2 else 0
    put(TO[d], 12 - b + 1); put(HD[d], 1 - b + 1)
    if box_:
        B_ = '################ #qqqqqllllqqqqq# #bbbbbllllbbbbb# #bbbbbbllbbbbbb# #bbbbbbllbbbbbb# #bbbbbbllbbbbbB# #bbbbbbllbbbbBB# #BBBBBBllBBBBBB# ################'.split()
        if d == 's': put([r[:12] + '#' for r in B_], 15, 8); g[9, 20] = X(CP['s']); g[10, 20] = X(CP['s'])
        elif d == 'b': 
            for y in range(16, 22): g[-1, y] = X(CP['#']); g[0, y] = X(CP['b']); g[15, y] = X(CP['B']); g[16, y] = X(CP['#'])
        else: put(B_, 15)
    return g
def pack(): # yerdeki paket 18x14: bantlı, gönderen yeri silik
    g = {}
    R = ['.################.', '#qqqqqqqllqqqqqqq#', '#qqqqqqqllqqqqqqq#', '#qqqqqqqllqqqqqqq#', '##################', '#bbbbbbbllbbbbbbB#', '#bwwwwwbllbbbbbbB#', '#bwSSwwbllbbbbbbB#', '#bwwSSwbllbbbbbbB#', '#bwwwwwbllbbbbbBB#', '#bbbbbbbllbbbbBBB#', '#BBBBBBBllBBBBBBB#', '##################']
    for j, r in enumerate(R):
        for i, ch in enumerate(r):
            if ch != '.': g[i, j] = X(CP[ch])
    return g
def van(t=0, drv=True): # 104x52, sola bakar
    E.tv2.W, E.tv2.H = 130, 80; c = C(); y = 50; o = O
    def P(x, y_, w, h, k): c.r(x, y_, w, h, k)
    P(33, 1, 70, 41, o); P(35, 0, 66, 1, o); P(34, 2, 68, 39, 'E4DCD8'); P(34, 2, 68, 2, 'FFF8EE'); P(100, 2, 2, 39, 'A89CAC'); P(34, 27, 68, 6, '4A8C92'); P(34, 27, 68, 1, '78B4B4'); P(34, 33, 68, 8, 'C0B4BC'); P(34, 40, 68, 1, '8A7E94')
    for x in (56, 78): P(x, 4, 1, 36, 'BCB0B8'); P(x + 1, 4, 1, 36, 'F6EEE8')
    # kasadaki amblem: bantlı paket
    P(60, 9, 15, 13, o); P(61, 10, 13, 11, 'C8925A'); P(61, 10, 13, 3, 'E0B47C'); P(66, 10, 3, 11, 'E8DCC4')
    # kabin
    for j in range(40):
        a = 4 if j > 19 else 21 - (j - 1) * 14 // 18 if j < 19 else 6
        a = max(2, a) if j > 19 else a
        P(a, 2 + j, 34 - a, 1, o); P(a + 1, 2 + j, 33 - a, 1, 'E4DCD8' if j else o)
    P(3, 22, 31, 1, 'FFF8EE'); P(3, 33, 31, 8, 'C0B4BC'); P(3, 29, 31, 4, '4A8C92'); P(3, 29, 31, 1, '78B4B4')
    for j in range(15): # cam, akşam göğü yansır
        a = 21 - j * 14 // 18; P(a, 5 + j, 30 - a, 1, o)
        if 0 < j < 14: P(a + 2, 5 + j, 27 - a, 1, ['5E5482', '7A5C84', '9A6680', 'BC7672', 'D88C66'][min(4, j // 3)])
    for j in range(9): c.p(24 - j // 2, 8 + j, 'F2D0B0')
    if drv: P(19, 13, 6, 7, '2A2438'); P(20, 11, 4, 4, '3E7C84') # sürücü
    P(31, 4, 2, 37, 'A89CAC'); P(24, 24, 5, 2, o); P(24, 24, 4, 1, '8A7E94'); P(1, 28, 4, 6, o); P(1, 29, 3, 4, 'FFF2C0'); P(0, 36, 34, 5, o); P(1, 37, 33, 3, '6A6078'); P(100, 28, 4, 6, o); P(101, 29, 2, 4, 'D0504A'); P(98, 37, 7, 5, o); P(98, 38, 6, 2, '6A6078')
    P(9, 40, 94, 4, '1E1826')
    for m in (20, 84):
        for j in range(-11, 12):
            for i in range(-11, 12):
                q = math.hypot(i, j)
                if q <= 11.3 and j < 2 and j > -12: c.p(m + i, 41 + j, '2A2230')
        for j in range(-9, 10):
            for i in range(-9, 10):
                q = math.hypot(i, j)
                if q <= 9.3: c.p(m + i, 42 + j, '17131E' if q > 8 else '332E3E' if q > 5.4 else '8A8698' if q > 4.4 else 'BCB4C4')
        for s in range(4): a = s * math.pi / 2 + t * .6; c.p(round(m + 3 * math.cos(a)), round(42 + 3 * math.sin(a)), '5C5670')
        c.r(m - 1, 41, 2, 2, '3A3448')
    E.tv2.W, E.tv2.H = W, H; return dict(c.d)
VAN = [van(i) for i in range(5)]; EMPTY = van(0, False)
