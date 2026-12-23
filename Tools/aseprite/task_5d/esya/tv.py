# Çocuğun televizyonu (Claude). Proje klasöründen: python Tools/aseprite/task_5d/esya/tv.py
import random
from ortak import *
PAL = {'#': '1C1420', 'a': '8CCBB4', 'b': '4F9A8A', 'c': '33695F', 'e': 'F3E2BC', 'f': 'C4A67C', '1': '2A3048', '2': '455474', '3': 'A9C6D6', 'g': '8A8FA8', 'h': 'D3D8E6', 'w': 'F0F7FF', 'v': '9CC2F2', 'u': '5E88D4', 'R': 'D9534A', 'B': '4A7FC8', 'Y': 'EDBE48', 'Z': '5DAA62'}
W = H = 48
def body():
    t = G(W, H) # anten: uzunlukları farklı, uçları düz iki kalın metal çubuk
    for i in range(11): t.r(26 + i, 11 - i, 3, 1, 'g')
    for i in range(11): t.r(26 + i, 11 - i, 1, 1, 'h')
    for i in range(7): t.r(19 - i, 10 - i, 3, 1, "g"); t.r(19 - i, 10 - i, 1, 1, "h")
    t.rr(17, 8, 14, 6, 'b', (4, 2, 1)); t.r(21, 8, 5, 1, 'a'); t.r(19, 9, 3, 2, 'a')
    t.rr(9, 42, 7, 5, 'f', (), (1,)); t.rr(32, 42, 7, 5, 'f', (), (1,)); t.r(9, 43, 2, 3, 'e'); t.r(32, 43, 2, 3, 'e')
    t.outline()
    g = G(W, H); ins = (5, 3, 2, 1, 1)
    g.rr(4, 12, 40, 32, '#', ins); g.rr(5, 13, 38, 30, 'b', (5, 3, 2, 1, 1), (4, 2, 1, 1))
    for j in range(4): # üst yüz: açık ton
        k = (5, 3, 2, 1)[j]; g.r(5 + k, 13 + j, 38 - 2 * k, 1, 'a')
    g.r(5, 17, 1, 20, 'a'); g.r(5, 17, 2, 6, 'a')
    for y in range(17, 43): # sağ ve alt gölge
        for x in range(5, 43):
            if g.g[y][x] == 'b' and (y > 40 or x > 41): g.p(x, y, 'c')
    # cam çerçevesi ve kumanda yüzü
    g.rr(7, 18, 25, 22, '#', (3, 1, 1))
    g.rr(33, 18, 9, 22, '#', (2, 1)); g.rr(34, 19, 7, 20, 'e', (1,)); g.r(40, 20, 1, 18, 'f'); g.r(35, 38, 5, 1, 'f')
    g.art(35, 20, ".###. #aab# #abc# #bcc# .###.") # kanal düğmesi
    g.r(35, 27, 2, 2, 'R'); g.r(38, 27, 2, 2, 'B'); g.r(35, 30, 2, 2, 'Y'); g.r(38, 30, 2, 2, 'Z') # dört kanal tuşu
    g.r(35, 34, 4, 1, 'f'); g.r(35, 36, 4, 1, 'f')
    return t.over(g)
def glass(on):
    g = G(W, H); g.rr(8, 19, 23, 20, '1', (3, 1, 1)); m = [r[:] for r in g.g]
    if on is None:
        g.rr(9, 20, 20, 17, '2', (3, 2, 1)); g.rr(12, 23, 19, 16, '1', (5, 3, 2, 1, 1)) # camın bombesi
        g.art(11, 21, "...3333 .33333. 3333... 333.... 33..... 33....."); g.r(27, 34, 2, 2, '2')
    else:
        r = random.Random(on); q = {}
        for y in range(19, 39, 2):
            for x in range(8, 32, 2): g.r(x, y, 2, 2, r.choices('wvu', (3, 4, 3))[0])
        b = 21 + on * 5; g.r(8, b, 24, 2, 'w'); g.r(8, b + 2, 24, 2, 'u') # kayan yatay bant
    for y in range(H):
        for x in range(W):
            if m[y][x] == '.': g.g[y][x] = '.'
    return g
if __name__ == '__main__':
    os.makedirs('docs/mockups/5d/tv', exist_ok=True); b = body(); scr = [glass(None)] + [glass(i) for i in range(3)]
    aseprite('docs/mockups/5d/tv/tv_claude.aseprite', W, H, [('Body', [b] * 4), ('Screen', scr)], [('off', 1, 1, '0.5'), ('on', 2, 4, '0.12')], PAL)
    f = lambda s: G(W, H).over(b).over(s); k, kp = kid()
    preview('docs/mockups/5d/tv/tv_claude.png', [(f(scr[0]), PAL), (f(scr[1]), PAL), (k, kp)], PAL)
