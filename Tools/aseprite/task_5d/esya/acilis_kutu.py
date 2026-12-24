# Açılışta TV sehpasının solu: HomeAcilis (oda tuvali) → NoBox: kutu daha gelmedi, Closed: paket kapalı duruyor. Açık kutu odanın kendi çizimidir.
# python Tools/aseprite/task_5d/esya/acilis_kutu.py
import tv2, parcala
from parcala import build_layers, tvset2, item, ase, W0, H0, cx, BA
tv2.W, tv2.H = W0, H0; back = build_layers()[0]['Back']; tv2.W, tv2.H = W0, H0
full = item(lambda c: tvset2(c, False))[0]; keep = parcala.parcel
def patch(f):
    parcala.parcel = f; tv2.W, tv2.H = W0, H0; e = item(lambda c: tvset2(c, False))[0]; parcala.parcel = keep
    return {q: e.get(q, back.get(q)) for q in full if q[0] < cx - 24 and tuple(full[q]) != tuple(e.get(q, ())) and (q in e or q in back)} | {q: v for q, v in e.items() if q[0] < cx - 24 and tuple(full.get(q, ())) != tuple(v)}
BC = {'#': '1C1612', 'q': 'C49C6C', 'e': 'D0AA7A', 'b': 'A67E50', 'B': '84623C', 'l': 'E6D9B4', 'w': 'E8E2D2', 't': '9A9488'} # kuryenin kutusu (kurye.py), sehpaya sığan boyda
OLD = '..##############..|.#qqqqqqllqqqqqq#.|#qqqqqqqllqqqqqqq#|#eeeeeeelleeeeeed#|#bbbbbbbllbbbbbbB#|#bwwwwwbllbbblllB#|#bwttwwbllblllbbB#|#bwwwwbblllllbbbB#|#bbblllllbbbbbbBB#|#llllbbbllbbbbbBB#|#BBBBBBBllBBBBBB#.|.###############..'.replace('d', 'B').split('|')
def closed(c, x, b): [c.p(x + i, b - 12 + j, BC[ch]) for j, r in enumerate(OLD) for i, ch in enumerate(r) if ch != '.']
ase('HomeAcilis', W0, H0, [('NoBox', [patch(lambda *a: None)]), ('Closed', [patch(lambda c, x, b: closed(c, x + 1, b))])])
ase('EvKucak', 18, 12, [('Held', [{(i, j): tuple(int(BC[ch][k:k + 2], 16) for k in (0, 2, 4)) for j, r in enumerate(OLD) for i, ch in enumerate(r) if ch != '.'}])]) # çocuğun kucağındaki kutu
