# TV'deki kaset seçiminin altındaki küçük arcade makinesi: açık ve zincirli (160x130, HomeTvMenu ile aynı tuval).
# python Tools/aseprite/task_5d/esya/tv_arcade.py → Assets/Art/Aseprite/HomeTvArcade.aseprite
from parcala import ase, X, big
O = '10142C'; X0, Y0 = 68, 90
def makine():
    d = {}
    def r(x, y, w, h, c): d.update({(X0 + x + i, Y0 + y + j): X(c) for i in range(w) for j in range(h)})
    r(2, 0, 20, 6, O); r(3, 1, 18, 4, 'F0C040'); r(3, 1, 18, 1, 'FFE88C')
    for i, c in enumerate(('FF5060', '4E8CFF', 'E08030', '3CB46C')): r(5 + i * 4, 2, 2, 2, c)
    r(2, 6, 20, 10, O); r(3, 6, 2, 9, '5A4AA8'); r(19, 6, 2, 9, '46388C'); r(5, 6, 14, 9, '1A2350'); r(5, 6, 14, 1, '2C3A78')
    for x, y, c in ((7, 8, 'FF5060'), (10, 9, '4E8CFF'), (13, 8, 'FFC838'), (16, 9, '4EE08C'), (11, 12, 'F4F4FF')): r(x, y, 1 + (c == 'F4F4FF'), 1, c)
    r(0, 15, 24, 5, O); r(1, 16, 22, 3, '3C4260'); r(1, 16, 22, 1, '6A7298'); r(4, 15, 1, 2, 'F4F4FF')
    for x, c in ((11, '4E8CFF'), (14, 'FFC838'), (17, '4EE08C')): r(x, 17, 2, 1, c)
    r(2, 20, 20, 6, O); r(3, 20, 18, 5, '4A3C98'); r(3, 20, 1, 5, '6A5AC0'); r(8, 21, 8, 4, '1C2038'); r(10, 22, 1, 2, 'F0C040'); r(13, 22, 1, 2, 'F0C040'); return d
def kilitli():
    d = {q: tuple(v[n] * .3 + X('20264A')[n] * .6 for n in range(3)) for q, v in makine().items()}
    for i in range(24): # iki çapraz zincir, bakla bakla
        for y in (4 + i * 17 // 24, 21 - i * 17 // 24):
            d[X0 + i, Y0 + y] = X('C4CCE0' if i % 3 else '6C7494'); d[X0 + i, Y0 + y + 1] = X('7C86A8' if i % 3 else O)
    def r(x, y, w, h, c): d.update({(X0 + x + i, Y0 + y + j): X(c) for i in range(w) for j in range(h)})
    r(9, 6, 6, 5, O); r(10, 7, 4, 4, 'C4CCE0'); r(11, 8, 2, 3, O); r(7, 10, 10, 8, O); r(8, 11, 8, 6, 'E0A830'); r(8, 11, 8, 1, 'FFD870'); r(11, 13, 2, 3, O); return d
if __name__ == '__main__':
    a, b = makine(), kilitli(); ase('HomeTvArcade', 160, 130, [('Open', [a]), ('Locked', [b])])
    import sys
    if len(sys.argv) > 1: big([[(a if x < 36 else b).get((60 + x % 36, 86 + y), X('20264A')) for x in range(72)] for y in range(34)], sys.argv[1], 10)
