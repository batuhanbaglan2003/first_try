# Ev çocuğunun yürüyüşü (yeniden): yan 6 kare, ön 4, arka 4 → HomeWalk.aseprite, HomeWalkWhite.aseprite (18x24, ayak altta)
# python Tools/aseprite/task_5d/esya/yuru.py
from parcala import *
W_ = 18; HA_ = cocuk_ev.HA; B_ = cocuk_ev.BODY['B']
def rows(t): return t.split()
def comp(*parts): # (satırlar, y, x) üst üste; '.' boş
    g = {}
    for rs, y, x in parts:
        for j, r in enumerate(rs):
            for i, ch in enumerate(r):
                if ch != '.' and 0 <= y + j < 24: g[x + i, y + j] = ch
    return g
TORSO = rows("..##aaaaca#. ..#abaaaca#. ..#bbaaaaa#. ...#aaaaab#. ...#bbbbbb#.") # yandan gövde, kolsuz; x 1'den
ARM = dict( # yakın kol: gövdenin üstünde yalnız koyu kenarıyla ayrılır, el dışarı çıkınca kontur alır. (satırlar, x, y)
    f=(rows("bab.... bbab... .bbass# ..bbss# ....##."), 6, 1), f1=(rows("bab. bab. .bab .bss ...."), 6, 1), m=(rows("bab bab bab #ss"), 6, 1),
    b=(rows("....ab ..#aab .#aab. #ssb.. ####.."), 1, 1), b1=(rows("...aab ..bab. .#bab. .#ss.. ..##.."), 3, 1))
FAR = dict(b=(rows("k# #."), 12, 3), f=(rows("#bb #kb .##"), 2, 2)) # uzak kol: yalnız gövdeden taşan ucu görünür
# bacaklar: 19. satırdan (şort altı) 23'e; yakın bacak açık, uzak bacak koyu tonda
N, F_ = dict(d='d', s='s', w='w', G='G'), dict(d='e', s='k', w='G', G='G')
def leg(kind, near):
    t = dict(
        fore=("..#dd#.. ...#dd#. ....#ss# ....#wwG# ....#####", 4), # öne uzanmış, topuk basıyor
        flat=("..#dd#.. ..#dd#.. ..#ss#.. ..#wwG#. ..#####.", 3),     # tam altında
        pass_=("..#dd#.. ..#ddd#. ..#sG#.. ..#wG#.. ...##...", 3),    # dizi kırık, ayağı havada
        back=("..#dd#. .#dd#.. #ss#... #wG#... .##....", 2),          # arkada, topuğu kalkmış
        lift=("..#dd#. .#dd#.. #wss#.. #wG#... .##....", 1))[kind]      # arkadan kalkıyor
    m = N if near else F_; return [''.join(m.get(ch, ch) for ch in r) for r in rows(t[0])], t[1]
def side(near, far, arm, d):
    a, ax, ay = ARM[arm]; l1, x1_ = leg(far, False); l2, x2_ = leg(near, True); p = [(FAR[arm][0], 14 + d + FAR[arm][2], FAR[arm][1])] if arm in FAR else []
    return comp(*p, (l1, 19, x1_), (l2, 19, x2_), (TORSO, 14 + d, 1), (a, 14 + d + ay, ax), (HA_['s'], 1 + d, 1))
SIDE = [side('fore', 'back', 'b', 1), side('flat', 'lift', 'b1', 1), side('flat', 'pass_', 'm', 0), side('back', 'fore', 'f', 1), side('lift', 'flat', 'f1', 1), side('pass_', 'flat', 'm', 0)]
def swing(b, k): # ön/arka: bir el öne (yukarı), öbürü geriye (aşağı)
    if k == 1: return b
    b = [list(r) for r in b]; up, dn = (2, 13) if k == 0 else (13, 2)
    s = 1 if up == 2 else -1; b[3][up:up + 3] if 0 else None
    for q in (up, up + s, up + 2 * s): b[4][q] = '.' if q == up else '#'
    b[3][up + s] = 's'; b[4][up + s] = '#'; b[4][up + 2 * s] = '#'
    return [''.join(r) for r in b]
def front(v, k):
    d = 0 if k == 1 else 1; b = swing(B_[v], k)
    p = [(b, 14, 1)] if k == 1 else [(b[:6], 14, 1), (cocuk_ev.LEG[k // 2], 20, 1)]
    return comp(*p, (HA_[v], 1 + d, 1))
FR = SIDE + [front('f', k) for k in (0, 1, 2, 1)] + [front('b', k) for k in (0, 1, 2, 1)]
if __name__ == '__main__':
    kg, kp = kid(); wp_ = {**cocuk_ev.WHITE, **cocuk_ev.WCOL['B']}
    for n, p in (('HomeWalk', kp), ('HomeWalkWhite', wp_)): ase(n, W_, 24, [('Body', [{q: X(p[ch]) for q, ch in f.items()} for f in FR])], .1)
    px = [[X('8A5048')] * (14 * 20 + 4) for _ in range(54)]
    for r, p in enumerate((kp, wp_)):
        for i, f in enumerate(FR):
            for (x, y), ch in f.items(): px[2 + r * 26 + y][2 + i * 20 + x] = X(p[ch])
    big(px, sys.argv[1] if len(sys.argv) > 1 else 'docs/mockups/5d/yuruyus.png', 6)
