# Öbür boyutun evi, ikinci tur taslaklar: ayrıntılı eşyalar (ev_esya.py), kademeli koridor, her odada kaseti alma etkileşimi.
# python Tools/aseprite/task_5d/esya/ev_yeni.py [koridor mutfak banyo yatak camasir salon etkilesim] → docs/mockups/5d/ev2/
from ev_esya import *
OUT2 = 'docs/mockups/5d/ev2'
def out(c, R, n, k=4):
    if isinstance(c, LC): return c, R
    big([[c.d.get((x, y), (14, 11, 22)) for x in range(R.w)] for y in range(R.h)], f'{OUT2}/{n}.png', k); print(n)
def bot_(W, H, m, d=16): return lambda x: H - d + 12 if abs(x - m + .5) < 17 else H - d - max(0, 11 - min(x - 10, W - 11 - x))
FLOOR = planks(['7A5E56', '725850', '80645A'], '4C3A40')
rope0 = rope
def rope(c, pts, k): # katmanlıda her rengin kablosu ayrı katman
    rope0(c, pts, k)
    if isinstance(c, LC): c.L['Cable' + k.upper()] = dict(c.d); c.G['Cable' + k.upper()] = set(c.d); c.d.clear(); GLOW.clear(); part(c, 'Back')
def kapi(c, *a): # renkli kapı; oyunda kendi dosyasından gelir (EvKapi)
    if not isinstance(c, LC): pdoor(c, *a)
def counter(c, x, b, w, n): # tezgâh ve n kapaklı alt dolap, 25 yüksek
    c.r(x, b - 23, w, 23, O); c.r(x + 1, b - 19, w - 2, 15, '8FA08A'); c.r(x + 2, b - 3, w - 4, 2, '3E4A3E'); q = (w - 2) // n
    for i in range(n): a = x + 1 + i * q; rr(c, a, b - 18, q, 15, ('C4D4BC', '93A48C', '64745F', ''), 1); rr(c, a + 3, b - 15, q - 6, 9, ('64745F', '86977F', 'B8C8B0', ''), 1, '52624E'); c.r(a + (q - 4 if i % 2 == 0 else 2), b - 13, 1, 4, 'F0D898')
    rr(c, x - 1, b - 25, w + 2, 7, ('FFF8E8', 'E0D4B8', 'A89878', ''), 1); c.r(x + 1, b - 21, w - 2, 1, 'C8BA98')
def night_win(c, x, y, cur): # pencere, dışarıda yıldızlı boşluk
    win3(c, x, y, False, cur); SK = [tuple(X(h)) for h in '7EB4D8 8CBEDC 9AC8E0 A8D0E4 B4D8E8 C4E0EA D4E8EC E0F0F0 6E9470 F4F8F8'.split()]; rnd = random.Random(x)
    for k in [k for k, v in c.d.items() if abs(k[0] - x) < 14 and y <= k[1] <= y + 38 and tuple(v) in SK]: c.p(*k, 'F4F6FF' if rnd.random() < .045 else '6E4A9A' if abs((k[0] + k[1]) % 34 - 17) < 5 else '30306E'); GLOW.add(k)
def upcab(c, x, y): # üst dolap 30x24
    rr(c, x, y, 30, 24, WOD, 1); [(rr(c, x + 2 + i * 13, y + 3, 13, 18, WOD, 1), rr(c, x + 5 + i * 13, y + 6, 7, 12, (WD['c'], WD['b'], WD['hi'], ''), 1, WD['d']), c.r(x + (13 if i == 0 else 16), y + 13, 1, 4, 'F0D898')) for i in (0, 1)]; c.r(x - 1, y - 2, 32, 4, O); c.r(x, y - 1, 30, 2, WD['a'])

def lens(c, x, y): # mikroskoptan görünen yaprak hücreleri
    for v in range(-17, 18):
        for u in range(-17, 18):
            r = (u * u + v * v) ** .5
            if r > 17.4: continue
            i = u + 40 + (4 if (v + 40) // 7 % 2 else 0); e = (v + 40) % 7 == 0 or i % 9 == 0; c.p(x + u, y + v, O if r > 16.3 else '98A4B4' if r > 14.6 else '3E7A4C' if e else '6CB46C' if (i % 9 in (3, 4) and (v + 40) % 7 in (3, 4)) else 'BCE8A8')

def koridor():
    W, H = 660, 262; Z = ((130, 168), (270, 104), (420, 76), (530, 104), (999, 168)); fl = lambda x: next(f for a, f in Z if x < a); top = lambda x: fl(x) - 63
    bot = lambda x: 246 if abs(x - 345 + .5) < 34 else 234 - max(0, 11 - min(x - 10, W - 11 - x))
    fr = planks(['7A5E56', '725850', '80645A'], '4C3A40', far=720)
    c, R = make(W, H, paper('6A5E78', '625670', '7C6E8A', ('A89A9C', '8A7E86', '5E5464')), fr, top, fl, bot)
    rug2(c, 345, 150, 250, 46, ('3A2A4C', '8A6A3C', '5A3E62', 'C8A45C'))
    kapi(c, 40, 168, 'g', 0); photo_(c, 88, 118, 'dk'); odoor(c, 140, 104); photo_(c, 180, 54, 'dmks', gap=2); kapi(c, 226, 104, 'b', .45)
    on(c, 'Coats', lambda: coats(c, 276, 24)); on(c, 'ExitDoor', lambda: exitdoor(c, 317, 76)); mirror_(c, 384, 18); under2(c, 380, 84, 28); on(c, 'Shoes', lambda: shoes_(c, 380, 84))
    c.r(323, 81, 44, 15, O); c.r(324, 82, 42, 13, '7A6250'); [c.r(324, 82 + j, 42, 1, '8C7460') for j in range(0, 13, 2)]; c.r(328, 84, 34, 1, 'C8A45C'); c.r(328, 92, 34, 1, 'C8A45C') # paspas
    x = 430; under2(c, x, 114, 40); part(c, 'PhoneTable'); [c.r(a, 94, 4, 20, O) or c.r(a + 1, 94, 2, 19, WD['b']) for a in (x + 1, x + 35)]; rr(c, x, 90, 40, 6, WOD, 1); rr(c, x + 2, 95, 36, 9, WOD, 1); c.r(x + 17, 98, 6, 2, 'F0D898'); on(c, 'Phone', lambda: phone(c, x + 1, 91)); vase(c, x + 27, 91); part(c, 'Back'); photo_(c, x + 6, 50, 'dm')
    kapi(c, 482, 104, 'r', .8); scene_(c, 543, 120); kapi(c, 586, 168, 'y', 1)
    lampw(c, 276, 66) if False else None; lampw(c, 474, 56); lampw(c, 220, 56); lampw(c, 80, 122); lampw(c, 578, 122)
    on(c, 'PlantL', lambda: plant2(c, 108, 182)); on(c, 'PlantR', lambda: plant2(c, 534, 182))
    rope(c, [(154, 106), (158, 116), (176, 122), (190, 116), (186, 109), (178, 114), (194, 126), (220, 122), (238, 116), (243, 106)], 'b')
    rope(c, [(162, 106), (166, 122), (186, 134), (226, 138), (272, 130), (316, 134), (350, 126), (390, 132), (430, 138), (468, 130), (492, 120), (499, 106)], 'r')
    rope(c, [(150, 106), (146, 124), (150, 146), (142, 172), (134, 190), (112, 200), (94, 204), (88, 194), (98, 188), (100, 200), (74, 192), (60, 180), (57, 170)], 'g')
    rope(c, [(158, 106), (160, 130), (170, 154), (182, 182), (212, 204), (270, 208), (330, 203), (396, 210), (460, 204), (510, 210), (550, 204), (584, 192), (600, 182), (603, 170)], 'y')
    who(c, 372, 130)
    finish2(c, (.68, .66, .92), [(157, 112, 80, 56, (.12, .26, .50), 1, None), (243, 90, 40, 44, (.08, .20, .46), 1, None), (499, 90, 44, 50, (.46, .08, .12), 1, None), (57, 158, 60, 50, (.06, .20, .12), .8, None), (603, 154, 66, 60, (.48, .34, .06), 1, None), (345, 80, 80, 50, (.30, .34, .54), 1, None),
        (474, 62, 60, 50, (.48, .32, .10), .8, None), (220, 62, 60, 50, (.48, .32, .10), .8, None), (80, 128, 60, 54, (.48, .32, .10), .9, None), (578, 128, 60, 54, (.48, .32, .10), .9, None), (345, 244, 80, 44, (.36, .22, .40), 1, None)]); return out(c, R, 'koridor', 3)

def mutfak(op=False):
    W, H = 268, 204; m = 134; c, R = make(W, H, paper('C8A858', 'BE9C4E', 'DCC078', ('E0D4B4', 'C4B48E', '8E7C5C')), tiles('C8B48C', 'A8845A', '8A6A48', 12), 14, 78, bot_(W, H, m)); b = 92
    under2(c, 14, b, 34); on(c, 'Fridge', lambda: fridge(c, 18, b, False)); alt(c, 'FridgeOn', lambda: fridge(c, 18, b, True)); under2(c, 50, b, 100); part(c, 'Counter'); counter(c, 50, b, 98, 4); part(c, 'Back'); night_win(c, 99, 16, ('A8623E', 'D08A4C', '7E4630'))
    part(c, 'Counter'); rr(c, 84, b - 25, 30, 6, (CHR[2], '6A7684', CHR[1], ''), 1); c.r(98, b - 33, 3, 9, O); c.r(99, b - 33, 1, 8, 'F4F8FC'); c.r(94, b - 34, 7, 3, O); c.r(94, b - 33, 6, 1, 'F4F8FC'); dishrack(c, 118, b - 23); jar(c, 53, b - 23, RED); jar(c, 63, b - 23, BLU, 8); jar(c, 73, b - 23, YEL, 7); part(c, 'Back')
    upcab(c, 50, 20); upcab(c, 119, 20); under2(c, 150, b, 34); part(c, 'Counter'); stove(c, 150, b); on(c, 'Kettle', lambda: cayd(c, 151, b - 27)); pot(c, 165, b - 26) if False else pot(c, 164, b - 26)
    part(c, 'Back'); under2(c, 184, b, 62); part(c, 'Counter'); counter(c, 184, b, 62, 3); on(c, 'Toaster', lambda: toaster(c, 190, b - 23)); alt(c, 'ToasterOn', lambda: toaster(c, 190, b - 23, True)); fcup(c, 214, b - 23, RED); fcup(c, 226, b - 23, BLU); part(c, 'Back'); wclock(c, 162, 22); calend(c, 192, 24); photo_(c, 216, 22, 'mn')
    track(c, 24, 134)
    M, y = 178, 122; ell2(c, M, y + 28, 46, 8); on(c, 'ChairsBack', lambda: [chair4(c, M + d, y + 8, False) for d in (-20, 20)]); part(c, 'Table')
    c.r(M - 40, y, 80, 22, O); board(c, M - 39, y + 1, 78, 20, 'a', 8); [c.r(M + s, y + 25, 5, 10, O) or c.r(M + s + 1, y + 25, 3, 9, WD['b']) for s in (-38, 33)]; c.r(M - 40, y + 21, 80, 6, O); c.r(M - 39, y + 22, 78, 4, WD['b'])
    for i in range(72): # kareli örtü, dişli kenar
        for j in range(24):
            if j > 20 and abs(i % 8 - 3.5) > 4.5 - (j - 20) * 1.2: continue
            c.p(M - 36 + i, y + 1 + j, ('F8F0DC', 'F0D078', 'E0AE3E')[(i // 4 % 2) + (j // 4 % 2)] if j < 20 else ('E8DCC0' if j < 23 else 'BCAA88'))
    plate(c, M - 33, y + 14, 0); plate(c, M + 19, y + 14, 1); teaglass(c, M - 19, y + 11); teaglass(c, M + 11, y + 19)
    part(c, 'Hide'); dome(c, M - 11, y + 17, op); tape(c, M, y + 15, 'y') if op else None
    part(c, 'ChairsFront'); [chair4(c, M + d, y + 54, False) for d in (-20, 20)]; part(c, 'Back')
    rope(c, [(132, 198), (130, 186), (118, 178), (104, 172), (98, 180), (108, 186), (114, 174), (106, 158), (108, 140), (122, 134), (136, 130), (150, 141), (166, 138)], 'y')
    who(c, 128, 124); finish2(c, (.80, .74, .86), [(M, y + 8, 100, 70, (.46, .34, .06), 1, None), (99, 56, 56, 56, (.10, .14, .34), 1, None), (m, 196, 50, 36, (.28, .22, .44), 1, None)]); return c, R

def banyo(op=False):
    W, H = 220, 196; m = 110; c, R = make(W, H, wtile('8CB4CC', 'A8CADC', '6C94B0', '3E6CA8'), tiles('BCD0DC', '7E9CB4', '5E7C98', 10), 14, 76, bot_(W, H, m, 18)); b = 76
    on(c, 'Curtain', lambda: curtain_(c, 16, 20, 86, 56)); alt(c, 'CurtainOn', lambda: curtain_(c, 16, 20, 86, 56, n=72)); under2(c, 22, 102, 70); on(c, 'Tub', lambda: tub_(c, 18, 104)); on(c, 'Duck', lambda: duck(c, 50, 81))
    c.r(88, 58, 4, 12, O) if False else None; under2(c, 119, 92, 14); on(c, 'Basin', lambda: basin(c, 110, 92)); on(c, 'Hide', lambda: cabinet(c, 111, 24, op))
    under2(c, 154, 96, 18); on(c, 'Toilet', lambda: toilet(c, 151, 97)); paper_(c, 180, 64); towels(c, 181, 26)
    rug2(c, m, 130, 58, 26, ('2C4A7C', '5A84BC', '3E629C', 'BCD8F0')); ell2(c, 193, 146, 15, 4); on(c, 'Hamper', lambda: hamper(c, 182, 148)); ell2(c, 38, 150, 18, 4); on(c, 'Chess', lambda: chessst(c, 22, 152)); alt(c, 'ChessOn', lambda: chessst(c, 22, 152, 1))
    rope(c, [(108, 188), (112, 176), (100, 166), (86, 168), (88, 158), (98, 160), (92, 144), (74, 134), (78, 118), (98, 112), (108, 104), (106, 90), (107, 70), (106, 54), (113, 46)] + ([(120, 44)] if op else []), 'b')
    who(c, 146, 124); finish2(c, (.78, .78, .90), [(125, 44, 80, 64, (.05, .20, .42), .9, None), (54, 84, 70, 40, (.04, .12, .26), .8, None), (110, 188, 50, 36, (.30, .24, .44), 1, None)]); return c, R

def yatak_(op=False):
    W, H = 268, 204; m = 134; c, R = make(W, H, paper('8E4A50', '84424A', 'A25E60', ('C8A890', 'A8866E', '6E5044')), planks(['74504A', '6C4844', '7C564E'], '462E34'), 14, 78, bot_(W, H, m, 18)); b = 92
    rug2(c, m, 108, 132, 50, ('4A1E2C', 'A8763C', '6E2C38', 'D8AE6A')); under2(c, 18, b, 40); on(c, 'Wardrobe', lambda: wardrobe(c, 16, b)); under2(c, 68, b, 18); on(c, 'Stands', lambda: nstand(c, 67, b, 0)); under2(c, 181, b, 18); on(c, 'Stands', lambda: nstand(c, 179, b, 1)); under2(c, 209, b, 40); on(c, 'Vanity', lambda: vanity(c, 208, b))
    under2(c, m - 38, 138, 78); on(c, 'Hide', lambda: bed2(c, m, 138, 1 if op else 0)); ell2(c, 230, 108, 12, 3); on(c, 'Stool', lambda: stool_(c, 219, 108)); photo_(c, m - 17, 24, 'dmks', gap=2); ell2(c, 36, 132, 18, 4); on(c, 'Weights', lambda: sports(c, 20, 132))
    rope(c, [(132, 196), (128, 184), (142, 176), (160, 180), (156, 168), (144, 172), (150, 180), (176, 172), (194, 158), (186, 142), (180, 130), (166, 126), (160, 118)] + ([(157, 116)] if op else [(154, 115)]), 'r')
    who(c, 214, 154); finish2(c, (.76, .70, .88), [(150, 118, 70, 46, (.30, .08, .12), 1, None), (77, 56, 60, 54, (.50, .32, .12), 1, None), (196, 56, 60, 54, (.50, .32, .12), 1, None), (m, 196, 50, 36, (.28, .22, .44), 1, None)]); return c, R

def camasir_(op=False):
    W, H = 220, 196; m = 110; c, R = make(W, H, paper('7E9C7C', '769472', '96B090', ('D0D4B8', 'ACB498', '707C64')), tiles('A8B49C', '8A9A84', '66765F', 12), 14, 76, bot_(W, H, m, 18)); b = 92
    under2(c, 22, b, 72); on(c, 'WasherL', lambda: washer(c, 20, b, 0)); on(c, 'Hide', lambda: washer(c, 57, b, 1 if op else 0)); rr(c, 18, 40, 76, 6, WOD, 1); [c.r(a, 45, 3, 5, O) or c.r(a + 1, 45, 1, 4, WD['a']) for a in (24, 85)]
    specimen(c, 21, 41, 0); specimen(c, 34, 41, 1); on(c, 'Micro', lambda: microsc(c, 47, 41)); alt(c, 'MicroView', lambda: glow(c, lambda c: lens(c, 54, 62))); bottle(c, 62, 41, BLU); bottle(c, 71, 41, RED, 11); boxd(c, 80, 41, GRN); bottle(c, 26, b - 39, YEL, 12) if False else None
    on(c, 'Line', lambda: line_(c, 104, 20, 96)); ell2(c, 113, b, 11, 3); on(c, 'Bucket', lambda: bucket(c, 104, b)); under2(c, 152, 100, 44); on(c, 'Ironing', lambda: ironb(c, 150, 100))
    rug2(c, m, 126, 60, 26, ('2C4A34', '8AA06A', '4C6E4E', 'D8D0A0')); ell2(c, 38, 150, 20, 5); on(c, 'Basket', lambda: basket_(c, 20, 152)); on(c, 'Plant', lambda: plant2(c, 180, 156))
    rope(c, [(108, 188), (112, 176), (124, 168), (134, 172), (130, 162), (120, 166), (100, 160), (88, 146), (74, 136), (66, 122), (76, 110), (82, 100), (77, 90)] + ([(75, 83)] if op else [(77, 87)]), 'g')
    who(c, 134, 124); finish2(c, (.76, .78, .88), [(74, 78, 80, 62, (.08, .42, .20), 1, None), (m, 188, 50, 36, (.28, .22, .44), 1, None), (150, 40, 80, 50, (.16, .16, .20), 1, None)]); return c, R

def salon_():
    W, H = 340, 214; m = 170; t = lambda x: 14 if abs(x - m) < 76 else 26; f = lambda x: 82 if abs(x - m) < 76 else 94
    c, R = make(W, H, paper('4E7470', '466A68', '64908A', ('B8A890', '94846E', '5E5048')), FLOOR, t, f); b = 82
    bx(c, m - 30, b - 60, 60, 61, ('CCC0A6', 'A0957F', '6E6458')); c.r(m - 26, b - 56, 52, 56, O); c.r(m - 25, b - 55, 50, 55, '3A2E58'); [c.r(m - 25, b - 20 + j, 50, 1, ('6A5088', '5A4478')[j % 5 == 0]) for j in range(20)]
    c.r(m - 25, b - 26, 50, 2, '8A7CA0'); [(c.r(m + s, b - 55, 6, 55, WD['a']), c.r(m + s + (5 if s < 0 else 0), b - 55, 1, 55, O), c.r(m + s + (0 if s < 0 else 1), b - 55, 1, 55, WD['hi']), c.r(m + s + 3, b - 28, 1, 4, 'F0D898')) for s in (-25, 19)]
    [night_win(c, m + s, 28, ('7A4A6A', '9A6688', '5A3450')) for s in (-54, 54)]; b = 94; rug2(c, m, 112, 150, 62, ('2A3A44', 'B08A50', '3E5A62', 'E0C080'))
    x = 22; under2(c, x, b + 14, 40); part(c, 'Arcade'); PU = ('8E7AD0', '54429A', '332860', '') # arcade
    rr(c, x, b - 64, 40, 78, PU, 2); c.r(x + 36, b - 60, 3, 72, '332860'); rr(c, x + 3, b - 61, 34, 12, ('FFE8A8', 'F2B84C', 'B87830', ''), 1); glow(c, lambda c: (c.r(x + 5, b - 59, 30, 8, 'F8C860'), [sp(c, x + 7 + i * 7, b - 52, '..k.. .kkk. kkkkk .kkk. ..k..', dict(k=q)) for i, q in enumerate(('C83A4C', '3A62B8', 'A8641C', '2E8A4C'))]))
    c.r(x + 4, b - 47, 32, 27, O); c.r(x + 5, b - 46, 30, 25, '2A2E3A'); part(c, 'ArcadeScreen'); glow(c, lambda c: (c.r(x + 7, b - 44, 26, 20, '18204A'), c.r(x + 7, b - 44, 26, 1, '34407A'), [sp(c, x + 9 + i * 6, b - 37 + (i % 2) * 3, '.a. aaa a.a', dict(a=CK[k][1])) for i, k in enumerate('rbyg')], sp(c, x + 18, b - 25, '.w. www', dict(w='F4F6FF')), c.r(x + 19, b - 30, 1, 2, 'FFF2A8'), c.p(x + 28, b - 41, 'FFFFFF'), c.p(x + 10, b - 29, 'FFFFFF')))
    part(c, 'Arcade'); rr(c, x - 2, b - 22, 44, 12, ('8A90A6', '3E424E', '22242C', ''), 1); c.r(x + 8, b - 26, 2, 8, 'C2C8D0'); sp(c, x + 6, b - 23, '.##. #hr# #rr# .##.', dict(h='FFA0A0', r='D8424E')); [(c.r(x + 18 + i * 6, b - 18, 4, 4, O), c.r(x + 18 + i * 6, b - 18, 4, 3, CK[k][1]), c.r(x + 18 + i * 6, b - 18, 3, 1, CK[k][2])) for i, k in enumerate('byg')]
    rr(c, x + 11, b - 6, 18, 15, ('5A5E6E', '2E323E', '1A1C24', ''), 1); [(c.r(x + 14 + i * 7, b - 3, 4, 6, O), c.r(x + 15 + i * 7, b - 2, 2, 4, 'E0AE3E')) for i in (0, 1)]; [c.p(x + 4 + i, b - 8 + i * 2 + s, '8E7AD0') for i in range(6) for s in (0, 1)]
    part(c, 'Back'); x = 266; under2(c, x, b + 10, 52); part(c, 'Buffet'); [c.r(x + a, b + 9, 4, 3, O) for a in (2, 48)]; wood(c, x, b - 20, 54, 30, 'b', 5); rr(c, x - 2, b - 24, 58, 6, WOD, 1); [(rr(c, x + 3 + i * 24, b - 16, 24, 23, WOD, 1), rr(c, x + 6 + i * 24, b - 13, 18, 17, (WD['c'], WD['b'], WD['hi'], ''), 2, WD['d']), c.r(x + (24 if i == 0 else 29), b - 7, 1, 5, 'F0D898')) for i in (0, 1)]
    c.r(x + 3, b - 24, 50, 3, 'F2E8DC'); [c.p(x + 3 + i, b - 21, 'F2E8DC') for i in range(0, 50, 2)]; on(c, 'Clock', lambda: shelfclock(c, x + 8, b - 23)); vase(c, x + 34, b - 23); part(c, 'Back'); photo_(c, x + 6, 29, 'ndmks', gap=3); lampw(c, 80, 40)
    y = 126; ell2(c, m, y + 20, 34, 6); part(c, 'CoffeeTable'); [c.r(m + s, y + 15, 4, 8, O) or c.r(m + s + 1, y + 15, 2, 7, WD['b']) for s in (-26, 22)]; rr(c, m - 28, y, 56, 18, WOD, 2); board(c, m - 26, y + 2, 52, 11, 'a', 9); c.r(m - 27, y + 13, 54, 1, WD['d']); c.r(m - 14, y + 2, 28, 10, 'F2E8DC'); [c.p(m - 14 + i, y + 12, 'F2E8DC') for i in range(0, 28, 2)]
    teaglass(c, m - 24, y + 11); teaglass(c, m + 16, y + 11); sp(c, m - 9, y + 11, 'wwwwwwwwowwwwwwww waaawwwwowrrrrwww wwwwwwwwowrrrrwbb waaaaawwowwwwwwww waaawwwwowbbbbbww wwwwwwwwowwwwwwww', dict(w='FFFFFF', o='B8AC94', a='8C90A0', r='BE4A44', b='5A88B8'))
    SF = ('C890A4', '9A6078', '6A4058', ''); y = 164; part(c, 'Back'); ell2(c, m, y + 18, 58, 6); part(c, 'Sofa'); rr(c, m - 50, y - 6, 100, 25, SF, 2); [c.r(m + s, y - 3, 1, 17, '5C3850') for s in (-17, 16)]; [c.p(m - 34 + i * 33 + s, y + 5, '5C3850') for i in range(3) for s in (-8, 8)]
    on(c, 'Pillow', lambda: pillow(c, m - 44, y - 1, BLU)); pillow(c, m - 26, y, YEL); [rr(c, m + s, y - 11, 13, 31, SF, 3) for s in (-58, 45)]; [c.r(m + s, y + 19, 5, 2, O) for s in (-54, 49)]
    for j in range(17): c.r(m + 14, y - 9 + j, 26, 1, ('D8AE6A', 'BE4A44', 'D8AE6A', 'F2E8DC')[j // 2 % 4]) # battaniye
    c.r(m + 13, y - 10, 28, 1, O); c.r(m + 13, y - 9, 1, 17, O); c.r(m + 40, y - 9, 1, 17, O); [c.r(m + 14 + i * 2, y + 8, 1, 3, 'D8AE6A') for i in range(13)]
    part(c, 'Back'); x = 246; y = 150; ell2(c, x + 16, y + 3, 22, 5); part(c, 'Armchair'); G = ('A8CCB4', '6A9080', '456458', ''); rr(c, x + 20, y - 38, 14, 40, G, 4); rr(c, x - 1, y - 18, 27, 20, G, 3); rr(c, x + 1, y - 24, 23, 8, G, 2); c.r(x + 4, y - 14, 18, 1, '456458'); [c.r(x + a, y + 1, 4, 3, O) for a in (2, 27)]; pillow(c, x + 7, y - 21, RED) if False else None
    part(c, 'Back'); ell2(c, 43, 184, 9, 3); on(c, 'FloorLamp', lambda: flamp(c, 34, 186)); alt(c, 'FloorLampOff', lambda: flamp(c, 34, 186, False)); who(c, 112, 118)
    finish2(c, (.74, .72, .92), [(43, 148, 90, 66, (.52, .34, .10), 1, None), (80, 48, 60, 50, (.36, .23, .07), .9, None), (42, 60, 54, 60, (.26, .20, .56), 1, None), (m, 86, 60, 44, (.24, .18, .46), 1, None), (300, 70, 54, 54, (.24, .18, .16), 1, None)]); return out(c, R, 'salon')

def crop(c, x, y, w, h): return [[c.d.get((x + i, y + j), (14, 11, 22)) for i in range(w)] for j in range(h)]
def etkilesim(): # önce / sonra çiftleri tek sayfada
    A = [(banyo, 96, 14, 72, 84), (camasir_, 42, 40, 72, 84), (mutfak, 142, 98, 72, 84), (yatak_, 112, 56, 72, 84)]; G = [[(38, 32, 48)] * 316 for _ in range(188)]
    def put(im, x, y):
        for j, r in enumerate(im):
            for i, v in enumerate(r): G[y + j][x + i] = v
    for n, (f, *q) in enumerate(A):
        for s in (0, 1): c, R = f(bool(s)); put(crop(c, *q), 4 + n * 78, 6 + s * 92)
    big(G, f'{OUT2}/etkilesim.png', 4)
    tv2.W, tv2.H = 262, 72; c = C(); c.r(0, 0, 262, 72, '625670'); c.r(0, 64, 262, 8, '725850'); GLOW.clear()
    for i, (q, s) in enumerate(((0, 0), (.35, 0), (.75, 0), (1, 0), (1, 1), (1, 2))): pdoor(c, 6 + i * 43, 64, 'b', q, s)
    big([[c.d[x, y] for x in range(262)] for y in range(72)], f'{OUT2}/kapi.png', 5); print('etkilesim')
if __name__ == '__main__':
    import os; os.makedirs(OUT2, exist_ok=True); F = dict(koridor=koridor, salon=salon_, etkilesim=etkilesim, mutfak=lambda: out(*mutfak(), 'mutfak'), banyo=lambda: out(*banyo(), 'banyo'), yatak=lambda: out(*yatak_(), 'yatak_odasi'), camasir=lambda: out(*camasir_(), 'camasirlik'))
    for n in (sys.argv[1:] or F): F[n]()
