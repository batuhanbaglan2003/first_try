# Gerçek evin koridoru: öbür boyuttakiyle aynı plan; kapılar sıradan ahşap ve kapalı, kablo ve mühür yok, akşam ışığı.
# python Tools/aseprite/task_5d/esya/ev_gercek.py <denetim klasörü> → EvGercek.aseprite, HomeKaset (konsoldaki kaset)
import ev_odalar; ev_odalar.LAYERED = True
import gece
from ev_yeni import *
from ev_katman import split, close_
gece.CK['w'] = CK['w'] = ('5A3A28', '96653E', 'BE8A5A')
def wood(c, x, b): # sıradan iç kapı
    d, m, l = CK['w']; rr(c, x, b - 58, 34, 59, ('DCD0B8', 'B0A48C', '7A6E60', ''), 1); c.r(x + 5, b - 53, 24, 53, O); board(c, x + 6, b - 52, 22, 52, 'b', x); c.r(x + 6, b - 52, 22, 1, l); c.r(x + 6, b - 52, 1, 52, l); c.r(x + 27, b - 52, 1, 52, d)
    for y, h in ((b - 47, 18), (b - 26, 21)): c.r(x + 10, y, 14, h, d); board(c, x + 11, y + 1, 12, h - 2, 'c', y); c.r(x + 11, y + h - 1, 13, 1, l); c.r(x + 23, y + 1, 1, h - 1, l)
    c.r(x + 24, b - 21, 3, 4, O); c.r(x + 24, b - 21, 2, 3, 'F0D898')
def front(c, b): # dış kapı içeriden: bahçedeki kapının arkası, yarım daire camında akşam göğü
    x = 329; rr(c, x - 6, b - 61, 44, 62, ('F0E4CC', 'C8BAA0', '8E8274', ''), 1); c.r(x - 1, b - 55, 34, 55, O); c.r(x, b - 54, 32, 54, '7A453E'); c.r(x, b - 54, 32, 1, 'A8685A'); c.r(x, b - 54, 1, 54, 'A8685A'); c.r(x + 31, b - 54, 1, 54, '4A282C')
    for a, y in ((4, b - 32), (18, b - 32), (4, b - 16), (18, b - 16)): c.r(x + a, y, 10, 12, '4A282C'); c.r(x + a + 1, y + 1, 9, 11, '8A5248'); c.r(x + a + 1, y + 1, 9, 1, '5A3234')
    for j in range(14):
        n = round(math.sqrt(196 - (14 - j) ** 2) * .86); y = b - 50 + j; c.r(x + 15 - n, y, 2 * n + 2, 1, O); glow(c, lambda c: c.r(x + 16 - n, y, 2 * n, 1, ('7A5C84', '9A6680', 'BC7672', 'D88C66', 'F0B878')[min(4, j // 3)]))
    c.r(x + 15, b - 50, 2, 14, '7A453E'); c.r(x + 3, b - 36, 26, 1, O); c.r(x + 4, b - 20, 3, 5, O); c.r(x + 4, b - 20, 2, 4, 'E8C060')
def koridor_():
    W, H = 660, 262; Z = ((130, 168), (270, 104), (420, 76), (530, 104), (999, 168)); fl = lambda x: next(f for a, f in Z if x < a); top = lambda x: fl(x) - 63
    bot = lambda x: 234 - max(0, 11 - min(x - 10, W - 11 - x))
    c, R = make(W, H, paper('8A6E62', '80655C', '9C8072', ('B4A48E', '968876', '665A50')), planks(['84624E', '7A5A48', '8C6A54'], '4C3530', far=720), top, fl, bot)
    rug2(c, 345, 150, 250, 46, ('4C2A34', '8A6A3C', '7E4844', 'D0AE6C'))
    wood(c, 40, 168); photo_(c, 88, 118, 'dk'); odoor(c, 140, 104); glow(c, lambda c: [c.r(152 + j // 6, 89 + j, 8 + j // 4, 1, 'E8A46C') for j in range(15)]); photo_(c, 184, 54, 'dms'); wood(c, 226, 104)
    on(c, 'FrontDoor', lambda: front(c, 76)); mirror_(c, 384, 18); under2(c, 380, 84, 28); on(c, 'Shoes', lambda: shoes_(c, 380, 84))
    c.r(323, 81, 44, 15, O); c.r(324, 82, 42, 13, '7A6250'); [c.r(324, 82 + j, 42, 1, '8C7460') for j in range(0, 13, 2)]; c.r(328, 84, 34, 1, 'C8A45C'); c.r(328, 92, 34, 1, 'C8A45C')
    x = 430; under2(c, x, 114, 40); part(c, 'PhoneTable'); [c.r(a, 94, 4, 20, O) or c.r(a + 1, 94, 2, 19, WD['b']) for a in (x + 1, x + 35)]; rr(c, x, 90, 40, 6, WOD, 1); rr(c, x + 2, 95, 36, 9, WOD, 1); c.r(x + 17, 98, 6, 2, 'F0D898'); vase(c, x + 27, 91); part(c, 'Back'); photo_(c, x + 6, 50, 'dm')
    wood(c, 482, 104); scene_(c, 543, 120); wood(c, 586, 168); [lampw(c, a, b) for a, b in ((474, 56), (220, 56), (80, 122), (578, 122))]
    return c, R
if __name__ == '__main__':
    c, R = koridor_(); close_(c); out_ = []
    for a in c.L: out_ += split(c, a)
    ase('EvGercek', R.w, R.h, [(a, [e]) for a, e in out_]); print(' '.join(a for a, _ in out_)); t = {}
    for _, e in out_: t.update(e)
    big([[t.get((x, y), (14, 11, 22)) for x in range(R.w)] for y in range(R.h)], sys.argv[1] + '/gercek.png', 2)
