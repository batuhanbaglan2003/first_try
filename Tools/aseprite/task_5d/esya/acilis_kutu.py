# Açılışta TV sehpasının solu: HomeAcilis (oda tuvali) → NoBox: kutu daha gelmedi, Closed: paket kapalı duruyor. Açık kutu odanın kendi çizimidir.
# python Tools/aseprite/task_5d/esya/acilis_kutu.py
import tv2, parcala
from parcala import build_layers, tvset2, item, ase, W0, H0, cx, BA
import kargo_parca as K
tv2.W, tv2.H = W0, H0; back = build_layers()[0]['Back']; tv2.W, tv2.H = W0, H0
full = item(lambda c: tvset2(c, False))[0]; keep = parcala.parcel
def patch(f):
    parcala.parcel = f; tv2.W, tv2.H = W0, H0; e = item(lambda c: tvset2(c, False))[0]; parcala.parcel = keep
    return {q: e.get(q, back.get(q)) for q in full if q[0] < cx - 24 and tuple(full[q]) != tuple(e.get(q, ())) and (q in e or q in back)} | {q: v for q, v in e.items() if q[0] < cx - 24 and tuple(full.get(q, ())) != tuple(v)}
def closed(c, x, b): [c.p(x + i, b - 13 + j, v) for (i, j), v in K.pack().items()]
ase('HomeAcilis', W0, H0, [('NoBox', [patch(lambda *a: None)]), ('Closed', [patch(lambda c, x, b: closed(c, x + 1, b))])])
