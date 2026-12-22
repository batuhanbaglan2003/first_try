# Bekçi ve boss güncellemesi: ortak araçlar (yükle, gölgele, damga). fx_b araçlarını kullanır.
from fx_b import *
TN = {'14161f': '#', 'f2f2f2': 'W', 'c9ccd9': 'L', '8a8fa8': 'G', '4a4f6e': 'D'}
def load(n, layer='Body'):
    t = open(f'{DIR}/{n}.txt').read(); w, h = map(int, re.match(r'(\d+)x(\d+)', t).groups()); m, fr, cur = {}, {}, None
    for l in t.split('\n')[1:]:
        k = re.match(r'--- f(\d+) (\w+)', l)
        if k: cur = fr.setdefault((int(k[1]), k[2]), []) ; continue
        k = re.match(r'@(.)=(\w{6})', l)
        if k: m[k[1]] = TN.get(k[2].lower(), 'G'); continue
        if cur is not None and len(l) == w and len(cur) < h: cur.append([('.' if c == '.' else m[c]) for c in l])
    n_ = 1 + max(k[0] for k in fr)
    return [(fr.get((i, layer)) or []) + [['.'] * w for _ in range(h - len(fr.get((i, layer)) or []))] for i in range(n_)]
UP = {'D': 'G', 'G': 'L', 'L': 'W', 'W': 'W'}; DN = {'W': 'L', 'L': 'G', 'G': 'D', 'D': 'D'}
def polish(q, small=26): # sol üstten ışık: üst/sol kenar açılır, alt/sağ kenar koyulaşır
    h, w = len(q), len(q[0]); at = lambda x, y: q[y][x] if 0 <= x < w and 0 <= y < h else '.'
    seen, o = set(), [r[:] for r in q]
    for y0 in range(h):
        for x0 in range(w):
            if (x0, y0) in seen or at(x0, y0) in '.#': continue
            st, comp = [(x0, y0)], []; seen.add((x0, y0))
            while st:
                x, y = st.pop(); comp.append((x, y))
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    p = (x + a, y + b)
                    if p not in seen and at(*p) not in '.#': seen.add(p); st.append(p)
            if len(comp) < small: continue # gözler ve küçük ayrıntılar olduğu gibi
            for x, y in comp:
                c = at(x, y); e = lambda a, b: at(x + a, y + b) in '.#'
                lo, hi = e(0, 1) or e(1, 0), e(0, -1) or e(-1, 0)
                if lo and not hi: o[y][x] = DN[c]
                elif hi and not lo: o[y][x] = UP[c]
                elif not hi and (e(0, 2) or e(2, 0)) and (x + y) % 2 == 0 and c == 'W': o[y][x] = 'L'
    return outline(o)
def box(q): # dolu alan
    P_ = [(x, y) for y, r in enumerate(q) for x, c in enumerate(r) if c != '.']
    return (min(p[0] for p in P_), min(p[1] for p in P_), max(p[0] for p in P_), max(p[1] for p in P_)) if P_ else (0, 0, 0, 0)
NAMES = ['GuardianRunner', 'GuardianShooter', 'GuardianDasher', 'GuardianExploder', 'GuardianShielder', 'GuardianSummoner', 'GuardianPrism']
H = lambda s: [['%02x%02x%02x' % tuple(int(v) for v in c) for c in r] for r in s]
def strip(fr, n, c, pad=3):
    w, h = len(fr[0][0]), len(fr[0]); s = [[(24, 26, 40)] * (n * (w + pad) + pad) for _ in range(h + 2 * pad)]
    for i, q in enumerate(fr): put(s, hexs([''.join(r) for r in q], PAL), pad + i * (w + pad), pad, neon(c))
    return H(s)
