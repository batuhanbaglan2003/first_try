# Öbür boyutun evi → Unity: her eşya ayrı katman (Assets/Art/Aseprite/Ev*.aseprite). Kurucu: BuilderHouse.cs
# python Tools/aseprite/task_5d/esya/ev_katman.py <denetim klasörü> [koridor salon mutfak banyo yatak camasir kapi]
# Kıpırdayan eşyaların kareleri ev_oyun.py'den gelir (Ev*Oyun). Ev*Kablo: kablonun geri çekilmesi (12 kare)
import ev_odalar; ev_odalar.LAYERED = True
from ev_yeni import *
from ev_oyun import MOVES
SPEC = dict(koridor=('EvKoridor', koridor), salon=('EvSalon', salon_), mutfak=('EvMutfak', mutfak), banyo=('EvBanyo', banyo), yatak=('EvYatak', yatak_), camasir=('EvCamasir', camasir_))
def close_(c): c.G.setdefault(c.cur, set()).update(GLOW); GLOW.clear()
NEUTRAL = False # öbür boyutta mor gölge yok; gerçek ev (ev_gercek.py) kendi renginde kalır
def split(c, a, name=None): # katman → ışıklı ve ışıksız parça
    t = C(); t.d = dict(c.L[a]); outline(t, set()); g = c.G.get(a, set()); dark = tuple(X('0E0B16')); n = name or a
    if a == 'Back': t.d = {q: v for q, v in t.d.items() if tuple(v) != dark}
    if a == 'Back' and NEUTRAL: t.d = {q: tuple(round(e) for e in v) if q not in g else t.d[q] for q, v in neutral(t.d, False).items()}
    return [(s, e) for s, e in ((n, {q: v for q, v in t.d.items() if q not in g}), (n + 'Glow', {q: v for q, v in t.d.items() if q in g})) if e]
def cable(P, k, skip): # kablonun P kadarı
    c = C(); seen = set()
    for a, b in P:
        for u, v in ((-1, 0), (1, 0), (0, -1)): c.p(a + u, b + v, '2A1C30') if (a + u, b + v) in seen else None
        c.p(a, b + 1, '1E1428'); seen.add((a, b + 1))
    for j, (a, b) in enumerate(P): c.p(a, b, CK[k][1] if j % 11 > 1 else CK[k][2])
    return {q: v for q, v in c.d.items() if q not in skip}
def room(n, chk):
    f, fn = SPEC[n]; c, R = fn(); close_(c); ropes = list(ROPES); out_ = []; W, H = R.w, R.h; cab = {k: P for k, P in ropes}
    flow = lambda k, P, skip: [{q: X(CK[k][2]) for j, q in enumerate(P) if (j - f_ * 3) % 48 < 3 and q not in skip} for f_ in range(16)]
    tops = set().union(*[set(c.L[a]) for a in ('Hide', 'Table') if a in c.L]) if 'Hide' in c.L else set()
    for a in c.L:
        if a.startswith('Cable') or a in MOVES.get(n, {}) or a.endswith(('On', 'Off')): continue # hareketli eşyalar ev_oyun.py'de
        out_ += split(c, a)
    if 'Hide' in c.L: # odadaki tek kablo: yerdeki parçası geri çekilir, eşyanın üstündeki ayrı katman
        k, P = ropes[0]; full = cable(P, k, set()); out_.append(('CableTopGlow', {q: v for q, v in full.items() if q in tops}))
        ase(f + 'Kablo', W, H, [('Pull', [cable(P[:max(2, len(P) * (12 - i) // 12)], k, tops) for i in range(12)])], .04); ase(f + 'Akis', W, H, [('Flow', flow(k, P, tops))], .06)
        o, _ = fn(True); close_(o); k, P = ROPES[0]; t2 = set().union(*[set(o.L[a]) for a in ('Hide', 'Table') if a in o.L]); out_ += split(o, 'Tape') + [('CableTopOpenGlow', {q: v for q, v in cable(P, k, set()).items() if q in t2})]
    elif ropes:
        out_ += [('Cable' + k.upper() + 'Glow', c.L['Cable' + k.upper()]) for k, _ in ropes]; ase(f + 'Akis', W, H, [('Flow' + k.upper(), flow(k, P, set())) for k, P in ropes], .06)
    ase(f, W, H, [(a, [e]) for a, e in out_]); print(n, ' '.join(a for a, _ in out_))
    hide = lambda a: a.endswith(('OpenGlow', 'Open', 'Off', 'OffGlow', 'On', 'OnGlow')) or a.startswith(('Tape', 'Sock', 'Seam', 'MicroView'))
    for s, sel in (('', lambda a: not hide(a)), ('_acik', lambda a: not a.startswith(('Hide', 'CableTop')) or 'Open' in a)):
        t = C(); gl = set()
        for a, e in out_:
            if sel(a): t.d.update(e); gl = (gl - set(e)) | (set(e) if a.endswith('Glow') else set())
        light(t, c.lit[0], c.lit[1], gl); big([[t.d.get((x, y), (14, 11, 22)) for x in range(W)] for y in range(H)], f'{chk}/{f}{s}.png', 2)
def doors(chk): # EvKapi: 0-52 doluluk, 53 aralık, 54 açık
    L = []
    for k in 'rbyg':
        A, B = [], []
        for i in range(55):
            c = C(); GLOW.clear(); pdoor(c, 0, 58, k, min(52, i) / 52, max(0, i - 52)); outline(c, set()); g = {q: v for q, v in c.d.items() if q in GLOW}
            if not g: g = {(6, 57): c.d[6, 57]}
            A.append({q: v for q, v in c.d.items() if q not in g}); B.append(g)
        L += [(k.upper(), A), (k.upper() + 'Glow', B)]
    ase('EvKapi', 34, 59, L, .05)
if __name__ == '__main__':
    chk, ns = sys.argv[1], sys.argv[2:]; NEUTRAL = True
    for n in ns: doors(chk) if n == 'kapi' else room(n, chk)
