# 3. adım: çocuğun odası, tek başına. python oda_taslak.py <hub png klasörü> <çıktı klasörü>
import random
from ev_taslak import *
O = '1A121C'
def disc(s, cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1: s.px(x, y, c)
def art(s, x, y, t, pal):
    for j, r in enumerate(t.split()):
        for i, c in enumerate(r):
            if c != '.': s.px(x + i, y + j, pal[c])
def win(s, x, y, n):
    s.r(x - 1, y - 1, 38, 28, O); s.r(x, y, 36, 26, 'E9DCC0' if not n else 'B9B4C8'); s.r(x + 2, y + 2, 32, 21, '10142C')
    if n:
        rnd = random.Random(x)
        for j in range(0, 21, 3):
            for i in range(0, 32, 4): s.r(x + 2 + i, y + 2 + j, 4, 3, rnd.choice(['141A3C', '18224C', '1C2A5E', '141A3C', '2A3F86']))
        for _ in range(4): s.r(x + 2 + rnd.randrange(8) * 4, y + 2 + rnd.randrange(6) * 3, 2, 2, '8FA8F0')
    else: # akşamüstü gök, bulut, karşı çatılar, ağaç
        for j, c in enumerate(['7FA9C8', '9DB9C4', 'C8C4AE', 'EFC48C', 'F6AE6C', 'F09A5C', 'E98A54']): s.r(x + 2, y + 2 + j * 3, 32, 3, c)
        s.r(x + 6, y + 6, 9, 2, 'F4E4CC'); s.r(x + 9, y + 5, 4, 1, 'F4E4CC')
        for k in range(6): s.r(x + 20 - k, y + 14 + k, 2 + 2 * k, 1, '9A4E42')
        s.r(x + 16, y + 20, 11, 3, 'C98A60'); s.r(x + 20, y + 20, 2, 2, 'FFE9A0'); disc(s, x + 7, y + 20, 5, 4, '5F7A48'); s.r(x + 2, y + 21, 32, 2, '4C6640')
    s.r(x + 17, y + 2, 2, 21, 'E9DCC0' if not n else 'B9B4C8'); s.r(x + 2, y + 11, 32, 1, 'E9DCC0' if not n else 'B9B4C8')
    s.r(x - 2, y + 25, 40, 3, O); s.r(x - 1, y + 25, 38, 2, 'D6C4A0')
    s.r(x - 7, y - 4, 50, 2, '6A4630'); s.r(x - 8, y - 5, 2, 4, 'C99A58'); s.r(x + 42, y - 5, 2, 4, 'C99A58')
    for a, d in ((x - 6, 1), (x + 32, -1)): # perde: kıvrımlı, ortadan bağlı
        for j in range(30):
            w = 10 - (3 if 15 < j < 21 else 1 if 12 < j < 24 else 0)
            for i in range(w): s.px(a + (i if d > 0 else 9 - i), y - 2 + j, O if j == 29 else ('4F8078', '3E6A64', '64988E')[(i % 3)] if j != 18 else 'A07C3C')
def bed(s, x, y):
    s.shade(x + 2, y + 10, 46, 66); s.box(x, y, 44, 16, '8A5836', 'B47A4C', '5E3A24'); s.r(x + 4, y + 4, 36, 8, '74482C'); s.r(x + 5, y + 5, 34, 1, '9A6840')
    s.box(x + 1, y + 13, 42, 56, 'EDE4D2', 'FFF8E8', 'C2B49C'); s.box(x + 7, y + 15, 26, 13, 'F7F1E4', 'FFFFFF', 'CFC3B0'); s.r(x + 13, y + 20, 10, 1, 'D8CCB8'); s.r(x + 16, y + 22, 9, 1, 'D8CCB8')
    for i in range(42): # dağınık yorgan: kenarı dalgalı, bir köşesi açık
        t = 31 + (i > 24) * ((i - 24) // 2) + (1 if i % 9 < 4 else 0)
        for j in range(t, 68): s.px(x + 1 + i, y + j, '3F6E94' if (i // 7 + j // 7) % 2 else '4C80A8')
        s.px(x + 1 + i, y + t, O); s.px(x + 1 + i, y + t + 1, '8FBBD6'); s.px(x + 1 + i, y + t + 2, '6A9CC0')
    for j in range(40, 66): s.px(x + 13 + (j // 6) % 3, y + j, '34597A'); s.px(x + 30 - (j // 7) % 3, y + j, '34597A')
    s.r(x + 1, y + 31, 1, 38, O); s.r(x + 42, y + 31, 1, 38, O); s.box(x, y + 67, 44, 8, '8A5836', 'B47A4C', '5E3A24')
    art(s, x + 32, y + 22, ".##.##. #bb#bb# #bbbbb# #b#b#b# #bcccb# .#####. #bbbbb# #bcccb# .#####.", {'#': O, 'b': 'A8744A', 'c': 'E0BC88'}) # ayıcık
def night(s, x, y, n):
    s.shade(x + 2, y + 4, 18, 18); s.box(x, y, 18, 18, '8A5836', 'B47A4C', '5E3A24'); s.r(x + 1, y + 1, 16, 5, 'A86E44'); s.r(x + 1, y + 6, 16, 1, O); s.box(x + 3, y + 8, 12, 7, '74482C', '9A6840'); s.r(x + 8, y + 11, 2, 1, 'E3C06A')
    s.r(x + 6, y + 1, 5, 2, '4C2F20'); s.r(x + 8, y - 4, 1, 5, 'C9A15C'); art(s, x + 3, y - 12, "...#####... ..#wwwww#.. ..#wyyyw#.. .#wyyyyyw#. .#wyyyyyw#. #wyyyyyyyw# ###########", {'#': O, 'w': 'E8A850', 'y': 'FFE2A0'})
    s.r(x + 12, y - 1, 4, 5, O); s.r(x + 13, y, 2, 3, 'BFE0E8') # bardak
def books(s, x, y, w, h, n, seed):
    rnd = random.Random(seed); i = 0
    while i < w - 1:
        bw = rnd.choice([2, 2, 3, 3]); bh = h - rnd.choice([0, 0, 1, 2, 3]); bw = min(bw, w - i)
        if rnd.random() < .12: i += 2; continue
        c = rnd.choice(['A84C40', 'C98A44', '4F7A6A', '5470A0', '8C5A80', 'D8C49C', '6E8A50']); s.r(x + i, y + h - bh, bw, bh, c); s.r(x + i + bw - 1, y + h - bh, 1, bh, '2C1C20'); s.r(x + i, y + h - bh + 2, bw - 1, 1, 'F0E0B8'); i += bw
def shelf2(s, x, y, n):
    s.shade(x + 3, y + 8, 30, 46); s.box(x, y, 30, 52, '7A4A2E', 'A87048', '4C2C1E'); s.r(x + 1, y + 1, 28, 3, 'A87048')
    for k in range(3): s.r(x + 3, y + 6 + k * 14, 24, 11, '24161A'); s.r(x + 2, y + 17 + k * 14, 26, 2, '9A6440')
    books(s, x + 4, y + 7, 22, 10, n, 4); books(s, x + 4, y + 21, 13, 10, n, 9); books(s, x + 13, y + 35, 13, 10, n, 14)
    art(s, x + 18, y + 24, "..##... .#gg##. #gggww# .#####. .#.#.#.", {'#': O, 'g': '6E9A58', 'w': 'CDE0A0'}) # oyuncak dino
    disc(s, x + 8, y + 41, 4, 4, O); disc(s, x + 8, y + 41, 3, 3, '5C94B0'); s.r(x + 7, y + 39, 2, 2, '78A860'); s.r(x + 6, y + 42, 3, 1, '78A860') # küre
    s.box(x + 4, y - 6, 12, 7, 'B08A5C', 'D0AC78', '7C5C3C'); s.r(x + 9, y - 5, 2, 5, 'E8D8B0')
    if n:
        for k, c in enumerate('rbyg'): s.glow += [(x + 5 + k * 6 + i, y + 18 + (k % 3) * 14, c, 1.) for i in range(4)]
def poster2(s, x, y, w, h, bg, kind):
    s.r(x + 1, y + 1, w, h, '5A4A48'); s.r(x, y, w, h, O); s.r(x + 1, y + 1, w - 2, h - 2, bg)
    if kind == 0: # uzay
        disc(s, x + w // 2, y + 9, 5, 5, 'E3A050'); s.r(x + w // 2 - 8, y + 9, 17, 1, 'F4DCA0'); s.px(x + 4, y + 4, 'FFFFFF'); s.px(x + w - 5, y + 5, 'FFFFFF'); s.px(x + 5, y + 14, 'FFFFFF'); s.r(x + 4, y + h - 4, w - 8, 1, 'F0E4C8')
    else: art(s, x + 3, y + 3, "....r..... ...rrr.... ..rwwwr... ..rwbwr... ..rwwwr... .rrwwwrr.. .r.yyy.r.. ....y.....", {'r': 'B84C40', 'w': 'F0E8D8', 'b': '4C80A8', 'y': 'F0B850'})
    s.r(x + w // 2 - 2, y - 1, 4, 2, 'E8E0B8')
def tvset(s, x, y, n): # alçak sehpa: solda kasetler, ortada TV, sağda konsol. 92 geniş
    s.shade(x + 2, y + 40, 94, 18)
    s.box(x, y + 36, 92, 18, '6E4430', '9C6644', '44281C'); s.r(x + 1, y + 37, 90, 4, '9C6644'); s.r(x + 1, y + 41, 90, 1, O)
    # sehpanın gözleri
    s.r(x + 4, y + 43, 26, 9, '20141A'); s.r(x + 33, y + 43, 26, 9, '5A3626'); s.r(x + 34, y + 44, 24, 1, '80523A'); s.r(x + 45, y + 47, 3, 1, 'E3C06A'); s.r(x + 62, y + 43, 26, 9, '20141A')
    for k, c in enumerate(['A84C40', '5470A0', 'D8C49C', '6E8A50', '8C5A80', 'C98A44', '4F7A6A']): s.r(x + 5 + k * 3, y + 44 + (k == 4), 2, 8 - (k == 4), c); s.r(x + 5 + k * 3, y + 46, 2, 2, 'F0E8D0')
    art(s, x + 66, y + 45, ".#########. #wwwwwwwww# #ggggggggg# .#########.", {'#': O, 'w': 'D8CCB0', 'g': 'A89878'})
    # solda kaset kulesi: yatık kasetler ve bir tanesi dik
    for k, c in enumerate(['4F7A6A', 'C98A44', '8C5A80', 'A84C40', '5470A0']): o = (0, 1, 0, -1, 1)[k]; s.r(x + 4 + o, y + 13 + k * 5, 18, 6, O); s.r(x + 5 + o, y + 14 + k * 5, 16, 4, c); s.r(x + 8 + o, y + 15 + k * 5, 9, 2, 'F0E8D0')
    # TV
    X0 = x + 27
    for k in range(9): s.px(X0 + 15 - k, y - 1 - k, '9A94A0'); s.px(X0 + 21 + k, y - 1 - k, '9A94A0')
    s.r(X0 + 5, y - 11, 2, 2, 'E8E0D8'); s.r(X0 + 30, y - 11, 2, 2, 'E8E0D8'); s.r(X0 + 13, y - 2, 11, 3, O)
    s.box(X0, y, 40, 37, '74564A', 'A07C68', '4A342E'); s.r(X0 + 1, y + 1, 38, 2, 'A07C68'); s.r(X0 + 3, y + 4, 27, 28, O); s.r(X0 + 4, y + 5, 25, 26, '2C3038')
    if n:
        rnd = random.Random(3)
        for j in range(26):
            for i in range(25):
                if (i in (0, 24)) and (j in (0, 25)): continue
                v = rnd.choice(['5C86C8', '8FB4F0', 'C4DCFF', 'EAF4FF', '4468A8']); s.top.pop((X0 + 4 + i, y + 5 + j), None); s.p[y + 5 + j][X0 + 4 + i] = tuple(c * 1.6 for c in X(v))
    else:
        for k in range(9): s.r(X0 + 7 + k // 2, y + 8 + k, 4, 1, '4A525E')
        s.r(X0 + 20, y + 22, 6, 5, '383E48')
    s.r(X0 + 32, y + 5, 6, 26, '4A342E'); s.r(X0 + 33, y + 7, 4, 4, 'D8C8A8'); s.px(X0 + 35, y + 8, O); s.r(X0 + 33, y + 13, 4, 4, 'D8C8A8'); s.px(X0 + 34, y + 15, O)
    for k in range(4): s.r(X0 + 33, y + 20 + k * 2, 4, 1, '2A1C1A')
    s.r(X0 + 34, y + 29, 2, 1, 'E05048' if n else '7A4038'); s.r(X0 + 4, y + 36, 5, 2, O); s.r(X0 + 31, y + 36, 5, 2, O)
    # konsol: üstünde kaset yuvası
    s.box(x + 70, y + 29, 20, 9, 'CFC6B4', 'F0EADA', '968C7C'); s.r(x + 74, y + 31, 11, 2, O); s.r(x + 72, y + 35, 2, 1, 'E05048' if n else '7A4038'); s.r(x + 80, y + 35, 7, 1, '7C7468')
    if n: s.r(x + 75, y + 25, 9, 7, O); s.r(x + 76, y + 26, 7, 5, 'E8BC48'); s.r(x + 77, y + 27, 5, 2, 'FFF4D0')
def pad(s, x, y): art(s, x, y, ".###########. #wwwwwwwwwww# #w#wwgggwrwr# #####ggg##### ....#####....", {'#': O, 'w': 'CFC6B4', 'g': '968C7C', 'r': 'A84C40'})
def cushion(s, x, y, a, b, c): s.shade(x + 1, y + 5, 21, 11); art(s, x, y, ".##..............##. #hh##############hh# #haaaaaaaaaaaaaaaa# .#aaaaaaaaaaaaaab#. .#aaaaaaaaaaaaaab#. .#aaaaaaaccaaaaaab# .#aaaaaaaccaaaaaab# .#aaaaaaaaaaaaaab#. .#aaaaaaaaaaaaabb#. #aabbbbbbbbbbbbbbb# #bb##############bb# .##..............##.".replace('b# .', 'b# .'), {'#': O, 'h': c, 'a': a, 'b': b, 'c': b})
def desk2(s, x, y, n):
    s.shade(x + 3, y + 8, 60, 24); s.box(x, y, 60, 15, 'A06C46', 'C8905E', '6A4430'); s.box(x, y + 14, 60, 5, '7C5034', None, '5A3824')
    s.box(x + 2, y + 18, 6, 14, '6A4430'); s.box(x + 38, y + 18, 20, 14, '7C5034', 'A06C46', '5A3824'); s.r(x + 40, y + 24, 16, 1, O); s.r(x + 46, y + 21, 4, 1, 'E3C06A'); s.r(x + 46, y + 27, 4, 1, 'E3C06A')
    s.r(x + 6, y + 4, 13, 8, O); s.r(x + 7, y + 3, 12, 8, 'F4EEDC'); s.r(x + 9, y + 5, 4, 4, 'E3A050'); s.r(x + 14, y + 6, 3, 1, '5470A0'); s.r(x + 14, y + 8, 3, 1, '6E8A50') # resim
    for k, c in enumerate(['A84C40', '5470A0', 'C98A44']): s.r(x + 21 + k * 4, y + 9 - k % 2 * 2, 3, 1, c)
    s.r(x + 34, y - 1, 6, 8, O); s.r(x + 35, y + 1, 4, 5, '5C94B0'); s.r(x + 35, y - 4, 1, 5, 'C98A44'); s.r(x + 37, y - 5, 1, 6, 'A84C40'); s.r(x + 38, y - 3, 1, 4, '6E8A50')
    s.r(x + 48, y + 4, 7, 3, '3A3440'); s.r(x + 51, y - 7, 1, 11, '6E6878'); s.r(x + 45, y - 8, 7, 1, '6E6878'); art(s, x + 40, y - 9, "..####. .#bbb#. #bbbbb# #######", {'#': O, 'b': '4F8078'}); s.r(x + 42, y - 5, 4, 1, 'FFF0B8')
    if n: s.r(x + 22, y + 2, 10, 9, O); s.r(x + 23, y + 3, 8, 7, '8C94B8'); s.r(x + 25, y + 3, 4, 3, 'E8ECF8'); s.r(x + 25, y + 7, 4, 3, '4A5070') # disket
def chair2(s, x, y): s.shade(x + 2, y + 8, 19, 13); s.box(x + 1, y, 17, 9, 'B4584C', 'D47C68', '823A34'); s.box(x, y + 8, 19, 11, '7C5034', 'A06C46', '5A3824'); s.r(x + 3, y + 11, 13, 2, '5A3824'); s.r(x + 3, y + 15, 13, 2, '5A3824')
def chest(s, x, y, n):
    s.shade(x + 3, y + 10, 46, 22)
    if n: # kapağı açık, içinden ışık ve silah ucu
        s.box(x, y - 14, 46, 15, '4F7466', '78A08C', '345048'); s.r(x + 3, y - 11, 40, 9, '345048'); s.r(x, y + 1, 46, 10, O); s.r(x + 2, y + 2, 42, 9, 'FFD890'); s.r(x + 2, y + 2, 42, 2, 'C98A44')
        art(s, x + 5, y - 4, "################. #wwwwwwwwwwwwww## #ggggggggggggggw# #gg############## #gg#g#........... #gg##............ ####.............", {'#': O, 'w': 'F2F2F5', 'g': 'B4B9D2'})
        art(s, x + 25, y - 6, ".......#######... .#######wwwww#### .#wwwwwwwwwwwwww# ##gggggggggggggg# #gg##ggg#ggg##### #gg#.#g#.#g#..... ####.###.###.....", {'#': O, 'w': 'F2F2F5', 'g': 'B4B9D2'})
    else:
        s.box(x, y - 2, 46, 13, '6A9482', '94BCA6', '4F7466'); s.r(x + 1, y + 8, 44, 1, '4F7466')
        disc(s, x + 35, y - 6, 5, 5, O); disc(s, x + 35, y - 6, 4, 4, 'D88A48'); s.r(x + 31, y - 7, 9, 2, 'F0E0B8'); art(s, x + 6, y - 7, "#######. #bb#rr#. #bb#rr#. #######.", {'#': O, 'b': '5470A0', 'r': 'B4584C'})
    s.box(x, y + 10, 46, 21, '5C8674', '78A08C', '3E5E52'); s.r(x + 5, y + 14, 36, 13, '4F7466')
    art(s, x + 18, y + 16, "....w.... ...www... wwwwwwwww .wwwwwww. ..wwwww.. .www.www. .w.....w.", {'w': 'E8D49C'}); s.r(x + 20, y + 9, 6, 4, O); s.r(x + 21, y + 10, 4, 2, 'E3C06A')
def basket(s, x, y):
    s.shade(x + 2, y + 6, 26, 18); disc(s, x + 8, y + 3, 6, 6, O); disc(s, x + 8, y + 3, 5, 5, 'D8804C'); s.r(x + 3, y + 3, 11, 1, '7C4028'); s.r(x + 8, y - 2, 1, 11, '7C4028'); disc(s, x + 18, y + 4, 5, 5, O); disc(s, x + 18, y + 4, 4, 4, 'F0E8D8'); s.r(x + 17, y + 3, 3, 3, '4C5876')
    s.box(x, y + 7, 26, 17, 'B88C58', 'D8B47C', '80603C')
    for j in range(3):
        for i in range(6): s.r(x + 2 + i * 4 + (j % 2) * 2, y + 10 + j * 4, 2, 2, '94703F')
def toys(s):
    s.shade(106, 160, 19, 6); art(s, 104, 151, "...........####... ############bbb##. #rrrrrrrrr#bbbb#. #rrrrrrrrr#rrrr## #rrrrrrrrr#rrrrr# #dddddddddddddyy# ##www####www##### .#www#..#www#..... ..###....###......", {'#': O, 'r': 'B4584C', 'd': '823A34', 'b': 'BFE0E8', 'y': 'F0D890', 'w': 'D8C49C'}) # kamyon
    for x, y, c in ((122, 166, '5470A0'), (129, 168, 'E3A050'), (125, 160, '6E8A50')): s.shade(x + 1, y + 2, 7, 6); s.box(x, y, 7, 7, c); s.r(x + 1, y + 1, 5, 1, 'F0E4C8')
    art(s, 101, 128, ".####.. .#ww#.. .#ww##. .#wwww# ..####.", {'#': O, 'w': 'F0E8D8'}); art(s, 113, 134, ".####.. .#ww#.. .#ww##. .#wwww# ..####.", {'#': O, 'w': 'F0E8D8'}) # çoraplar
    s.r(279, 136, 17, 11, O); s.r(280, 137, 7, 9, 'F4EEDC'); s.r(288, 137, 7, 9, 'F4EEDC')
    for k in range(3): s.r(281, 139 + k * 2, 5, 1, 'A89C90'); s.r(289, 139 + k * 2, 4, 1, 'A89C90')
    for k, c in enumerate(['A84C40', '5470A0', '6E8A50']): s.r(300 + k * 3, 138 + k * 4, 5, 2, O); s.r(300 + k * 3, 138 + k * 4, 4, 1, c)
def rug2(s, x, y, w, h):
    s.shade(x + 1, y + 2, w, h)
    s.r(x, y, w, h, O); s.r(x + 1, y + 1, w - 2, h - 2, '8C3F42'); s.r(x + 4, y + 4, w - 8, h - 8, 'E3C48C'); s.r(x + 5, y + 5, w - 10, h - 10, '3E5E68'); s.r(x + 8, y + 8, w - 16, h - 16, 'A85048')
    for i in range(x + 14, x + w - 12, 14):
        for j in range(y + 14, y + h - 12, 12):
            for d in range(7): t = min(d, 6 - d); s.r(i - t, j - 3 + d, 1 + 2 * t, 1, 'E3C48C' if t < 3 else 'E3A050')
            s.r(i - 1, j, 3, 1, '8C3F42')
    for j in range(y + 1, y + h - 1, 3): s.r(x - 3, j, 3, 1, 'E3C48C'); s.r(x + w, j, 3, 1, 'E3C48C')
def room3(n):
    s = S(); x, y, w, h, wh = 40, 14, 304, 178, 50
    s.room(x, y, w, h, '7E9A90', '738E86', 'A8693F', 9, wh)
    # tavan çıtası, lambri
    s.r(x, y, w, 2, 'D6C4A0'); s.r(x, y + 34, w, 11, '9A7050'); s.r(x, y + 34, w, 1, 'D6A878')
    for i in range(0, w, 12): s.r(x + i, y + 35, 1, 10, '74503A')
    s.r(0, y + h + 1, W, H, '1B1622'); s.r(0, 206, W, 10, '6E4630'); s.shade(0, 206, W, 10, .45) # alt duvar kalınlığı ve koridor
    dx, dw = 214, 34
    for j in range(y + h, H):
        for i in range(dw): s.px(dx + i, j, tuple(v * (.75 if j % 9 == 0 else .95) for v in X('A8693F')))
    s.r(dx - 3, y + h - 4, 3, 18, O); s.r(dx + dw, y + h - 4, 3, 18, O); s.r(dx - 2, y + h - 3, 2, 16, 'D6C4A0'); s.r(dx + dw, y + h - 3, 2, 16, 'D6C4A0')
    win(s, 56, 20, n); win(s, 286, 20, n); poster2(s, 155, 18, 20, 24, '2E3A60', 0) ; poster2(s, 258, 19, 17, 18, 'D8CCA8', 1)
    bed(s, 46, 46); night(s, 94, 56, n); shelf2(s, 118, 20, n)
    tx, ty = 158, 26
    if n: # dört kablo: TV'nin arkasından, halının altından, kapıdan koridora
        for k, c in enumerate('rbyg'):
            a, b = 213 + k * 5, 224 + k * 5; s.cable([(b, 78), (b, 216)], c)
    rug2(s, 172, 94, 106, 72)
    if n:
        for k, c in enumerate('rbyg'): # halının altındaki kabarıklık
            b = 224 + k * 5
            for j in range(96, 164):
                for i, q in ((-1, 1.25), (0, 1.4), (1, 1.2), (2, .7)): s.p[j][b + i] = tuple(min(255, v * q) for v in s.p[j][b + i])
                if j % 13 < 4: s.p[j][b] = tuple((u + v * 1.3) / 1.6 for u, v in zip(s.p[j][b], X(NEON[c])))
    poster_y = None; tvset(s, tx, ty, n); desk2(s, 278, 60, n); chair2(s, 296, 88)
    cushion(s, 184, 108, '4F8078', '3A625C', '78A8A0'); cushion(s, 246, 112, 'E0A850', 'B07C38', 'F6D088'); pad(s, 212, 101)
    if not n:
        for j in range(82, 102): s.px(230 + (j // 5) % 2, j, '2A2024')
    chest(s, 48, 150, n); basket(s, 310, 160); toys(s)
    if n:
        s.amb = .42; s.tint = (.75, .85, 1.45)
        s.light(202, 52, 130, '9CC4FF', 1.1, 1.1); s.light(103, 50, 46, 'FFC070', .75); s.light(71, 152, 44, 'FFD890', .9)
        s.light(74, 60, 60, '5C7CD8', .35); s.light(304, 60, 60, '5C7CD8', .35)
        for k, c in enumerate('rbyg'): s.light(225 + k * 5, 190, 26, NEON[c], .35)
        rnd = random.Random(12)
        for _ in range(16): a, b = rnd.randrange(44, 336, 3), rnd.randrange(68, 186, 3); s.r(a, b, 3, 3, rnd.choice(['4C6CC8', '9A5CC8', '1A1830']))
        s.light(207, 134, 34, 'DCE8FF', .75); s.spr('KidWhite', 198, 122)
    else:
        s.amb = .74; s.tint = (1.05, .98, .92)
        for wx in (74, 304): s.light(wx, 90, 84, 'FFC880', .5, .8); s.light(wx, 34, 40, 'FFE0B0', .4)
        s.light(103, 50, 40, 'FFD890', .5); s.light(200, 130, 110, 'FFE0B8', .25)
        s.spr('KidCarryUp', 223, 166)
    s.out('oda_1_gercek' if not n else 'oda_2_gece')
if __name__ == '__main__': room3(False); room3(True)
