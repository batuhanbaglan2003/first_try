# TV'deki arcade makinesinin yanına, oyun bitince gelen ikinci makine: camında Çekirdek'in yüzü, dört renkte dört kare.
# python -B Tools/aseprite/task_5d/esya/tv_cekirdek.py [önizleme.png] → Assets/Art/Aseprite/HomeTvCore.aseprite
import sys
from tv_arcade import ase, X, big, O, X0, Y0, makine
RENK = ('FF5060', '4E8CFF', 'FFC838', '4EE08C')
def cekirdek(k):
    d = {}; m = X(k); koyu = tuple(v * .28 for v in m)
    def r(x, y, w, h, c): d.update({(X0 + x + i, Y0 + y + j): X(c) if isinstance(c, str) else c for i in range(w) for j in range(h)})
    r(2, 0, 20, 6, O); r(3, 1, 18, 4, '8A8FAE'); r(3, 1, 18, 1, 'C8CCDC'); r(3, 4, 18, 1, '4A4F70')
    for i, c in enumerate(RENK): r(5 + i * 4, 2, 2, 2, c if c == k else '32364E')
    r(2, 6, 20, 10, O); r(3, 6, 2, 9, '4A4F70'); r(19, 6, 2, 9, '32364E'); r(5, 6, 14, 9, koyu); r(5, 6, 14, 1, tuple(v * .45 for v in m))
    for x, y in ((7, 8), (8, 9), (16, 8), (15, 9), (7, 9), (16, 9)): r(x, y, 1, 1, m) # kaşları çatık gözler
    for x, y in ((7, 11), (8, 12), (9, 13), (10, 12), (11, 13), (12, 13), (13, 12), (14, 13), (15, 12), (16, 11)): r(x, y, 1, 1, m) # dişli sırıtış
    r(0, 15, 24, 5, O); r(1, 16, 22, 3, '3C4260'); r(1, 16, 22, 1, '6A7298'); r(4, 15, 1, 2, 'F4F4FF')
    for x in (11, 14, 17): r(x, 17, 2, 1, m)
    r(2, 20, 20, 6, O); r(3, 20, 18, 5, '4A4F70'); r(3, 20, 1, 5, '8A8FAE'); r(8, 21, 8, 4, '1C2038'); r(10, 22, 1, 2, m); r(13, 22, 1, 2, m); return d
if __name__ == '__main__':
    K = [cekirdek(k) for k in RENK]; ase('HomeTvCore', 160, 130, [('Core', K)], .5)
    if len(sys.argv) > 1: big([[([makine()] + K)[x // 30].get((65 + x % 30, 86 + y), X('20264A')) for x in range(150)] for y in range(34)], sys.argv[1], 8)
