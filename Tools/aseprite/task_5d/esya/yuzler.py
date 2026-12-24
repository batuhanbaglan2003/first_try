# Konuşma kutusundaki yüzler: altı ifade, her birinde üç ağız → HomePilotYuz, HomeCocukYuz (30x28, 18 kare)
# Sıra TalkLine.Mood ile aynı: sakin, korkmuş, üzgün, kızgın, gülümser, gözünü kaçırır. Kök dizinden: python .../yuzler.py [oyun]
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
OYUN = 'oyun' in sys.argv; sys.argv = sys.argv[:1]
import cocuk_yuz as C
from pilot import front, P, OX, OY
from parcala import ase, big, X
W, D = X('F2EEE4'), P['k']
def pilot(mood, m):
    r = {(x, y): X('2C3352') for x in range(30) for y in range(28)}
    for (i, j), ch in front(mouth=m).items():
        for u in range(4):
            a, b = (j - OY) * 2 - 5 + u // 2, (i - OX) * 2 - 7 + u % 2
            if 0 <= a < 28 and 0 <= b < 30: r[b, a] = P[ch]
    if not mood: return r
    def cell(x, y, c):
        for u in range(4): r[x + u % 2, y + u // 2] = c
    for x in (7, 9, 19, 21):
        for y in (11, 13, 15): cell(x, y, P['s'])
    def eyes(brow, white, pupil): # sol göz için (dış 0, iç 1); sağı aynalı. Satır: 0 kaşın üstü
        for q, c in ((white, W), (pupil, D), (brow, D)):
            for i, j in q: cell(7 + 2 * i, 9 + 2 * j, c); cell(21 - 2 * i, 9 + 2 * j, c)
    sq = [(0, 2), (1, 2), (0, 3), (1, 3)]
    if mood == 1: eyes([(0, 0), (1, 0)], sq, [(1, 2)])
    if mood == 2: eyes([(0, 1), (1, 0)], [], [(1, 2), (1, 3)])
    if mood == 3: eyes([(0, 0), (1, 1)], [], [(1, 2), (1, 3)])
    if mood == 4: eyes([(0, 0), (1, 0)], [], [(0, 2), (1, 2)])
    if mood == 5:
        eyes([(0, 1), (1, 1)], sq[:2], [])
        for x in (7, 19): cell(x, 13, D)
    if not m:
        for x, y in {1: ((13, 21), (15, 21)), 2: ((11, 23), (13, 21), (15, 21), (17, 23)), 3: ((11, 21), (13, 21), (15, 21), (17, 21)), 4: ((11, 19), (13, 21), (15, 21), (17, 19)), 5: ((15, 21), (17, 21))}[mood]: cell(x, y, D)
    return r
def kid(mood, m):
    r = C.face(m)
    if not mood: return r
    ink, skin, white = r[9, 20], r[13, 18], X('FFFFFF')
    for x in (9, 10, 21, 22):
        for y in range(19, 23): r[x, y] = skin
    def dots(q, c=ink):
        for x, y in q: r[x, y] = c; r[31 - x, y] = c
    if mood == 1:
        dots([(x, y) for x in (8, 9, 10) for y in range(18, 23)]); dots([(9, 19)], white)
        for y, w in ((14, 0), (15, 1), (16, 1)): # ter
            for x in range(25 - w, 26): r[x, y] = X('8CC4E8')
    if mood == 2: dots([(9, 20), (10, 20), (9, 21), (10, 21), (7, 19), (8, 18), (9, 18), (10, 17)])
    if mood == 3: dots([(9, 20), (10, 20), (9, 21), (10, 21), (9, 22), (10, 22), (7, 17), (8, 17), (9, 18), (10, 18), (11, 19)])
    if mood == 4: dots([(8, 21), (9, 20), (10, 20), (11, 21)])
    if mood == 5:
        for x in (7, 8, 19, 20):
            for y in range(19, 23): r[x, y] = ink
    if not m:
        r[14, 21] = r[15, 21] = skin; c = X('3A3F66')
        for x, y in {1: ((13, 22), (14, 21), (15, 22), (16, 21)), 2: ((13, 23), (14, 22), (15, 22), (16, 23)), 3: ((13, 22), (14, 22), (15, 22), (16, 22)), 4: ((13, 21), (14, 22), (15, 22), (16, 21)), 5: ((12, 22), (13, 22))}[mood]: r[x, y] = c
    return r
if __name__ == '__main__':
    for name, f in (('HomePilotYuz', pilot), ('HomeCocukYuz', kid)):
        F = [f(q, m) for q in range(6) for m in range(3)]
        big([[c for q in range(6) for c in [F[q * 3 + m][x, y] for x in range(30)] + [(20, 20, 30)] * 2] for m in (0, 2) for y in range(28)], f'docs/mockups/5d/maskot/{name}.png', 6)
        if OYUN: ase(name, 30, 28, [('Face', F)], .1)
