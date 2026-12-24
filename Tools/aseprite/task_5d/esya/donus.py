# Boss yenilince eve dönüş: kaset camlı dolaba, parça dış kapıya. Zemin oyunun kendi görüntüsü (3 kat büyük PNG).
# python Tools/aseprite/task_5d/esya/donus.py <oda.png> <koridor.png> → docs/mockups/5d/ev2/donus_*.png
# python Tools/aseprite/task_5d/esya/donus.py oyun → Assets/Art/Aseprite/HomeDonus, HomeParca
import math, sys, zlib, struct
from ev_esya import *
import ev_esya, tv2, yuru
from kaset import cabinet as cab0, KC
WP = {**cocuk_ev.WHITE, **cocuk_ev.WCOL['B']}
def load(path, k=3): # RGBA 8 bit PNG, k'da bir piksel
    b = open(path, 'rb').read(); w, h = struct.unpack('>II', b[16:24]); n = 4 if b[25] == 6 else 3; i, z = 8, b''
    while i < len(b):
        L = struct.unpack('>I', b[i:i + 4])[0]
        if b[i + 4:i + 8] == b'IDAT': z += b[i + 8:i + 8 + L]
        i += 12 + L
    z = zlib.decompress(z); st = w * n; prev = bytearray(st); out = []
    for y in range(h):
        f = z[y * (st + 1)]; r = bytearray(z[y * (st + 1) + 1:(y + 1) * (st + 1)])
        for q in range(st):
            a = r[q - n] if q >= n else 0; u = prev[q]; e = prev[q - n] if q >= n else 0
            if f == 1: r[q] = (r[q] + a) & 255
            elif f == 2: r[q] = (r[q] + u) & 255
            elif f == 3: r[q] = (r[q] + (a + u) // 2) & 255
            elif f == 4: p = a + u - e; pa, pb, pc = abs(p - a), abs(p - u), abs(p - e); r[q] = (r[q] + (a if pa <= pb and pa <= pc else u if pb <= pc else e)) & 255
        prev = r
        if y % k == min(1, k - 1): out.append([tuple(r[x * n:x * n + 3]) for x in range(min(1, k - 1), w, k)])
    return out
def cv(): tv2.W, tv2.H = 700, 300; GLOW.clear(); return C()
def tint(c, bg): # çizimi odanın ışığına uydurur: aynı yerin oyundaki ortalama rengi / çizimin rengi
    q = [p for p in c.d if p not in GLOW]; return [sum(bg[y][x][t] for x, y in q) / max(1, sum(c.d[p][t] for p in q)) for t in range(3)]
def lay(px, c, f=(1, 1, 1)):
    for (x, y), v in c.d.items():
        if 0 <= y < len(px) and 0 <= x < len(px[0]): px[y][x] = tuple(v) if (x, y) in GLOW else tuple(min(255, a * b) for a, b in zip(v, f))
def halo(px, x, y, r, col, a):
    k = X(col)
    for j in range(int(y - r), int(y + r) + 1):
        for i in range(int(x - r), int(x + r) + 1):
            d = math.hypot(i - x, j - y) / r
            if d < 1 and 0 <= j < len(px) and 0 <= i < len(px[0]): s = a * round((1 - d) * 5) / 5; px[j][i] = tuple(min(255, u + v * s) for u, v in zip(px[j][i], k))
def child(px, x, b, f): [px[b - 24 + j].__setitem__(x + i, X(WP[ch])) for (i, j), ch in yuru.FR[f].items()]
def loose(c, x, y, k): # elde / havada duran parça, 13x13, kontürlü. x,y: ortası
    s, t = Q[k]; e = C(); e.d = {}; quarter(e, x - s * 6, y - t * 6, k, True)
    for (i, j) in list(e.d):
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + u, j + v) not in e.d: c.p(i + u, j + v, O)
    c.d.update(e.d); GLOW.update(e.d)
def cab(c, have, op=0, lit=''): # camlı dolap; op 1 aralık, 2 açık (sol kapak)
    cx, y = 166, 12; cab0(c, cx, y, have)
    for i, k in enumerate('rbyg'):
        if k in lit: glow(c, lambda c: c.r(cx - 23 + i * 14, y + 17, 4, 2, CK[k][2]))
    if op:
        e = C(); e.d = {}; cab0(e, cx, y, have); 
        for i, k in enumerate('rb'): # cam yok: içi net görünür
            a = cx - 28 + i * 14; c.r(a + 1, y + 4, 12, 14, '3A2620'); c.r(a + 1, y + 4, 12, 2, '26181A'); c.r(a + 1, y + 16, 12, 1, WD['a'])
            if k in have: small(c, a + 2, y + 7, k, 9)
            else: c.r(a + 2, y + 7, 10, 9, '2E1E1C')
        w = 12 if op == 1 else 6; a = cx - 29 - (0 if op == 1 else 3) # kapak öne doğru açılır: dar ve bir piksel uzun
        c.r(a, y + 2, w, 20, O); c.r(a + 1, y + 3, w - 2, 18, WD['a']); c.r(a + 1, y + 3, w - 2, 1, WD['hi']); c.r(a + 2, y + 5, w - 4, 14, '5A6A78'); [c.p(a + 2 + j % max(1, w - 4), y + 17 - j, 'A8BCC8') for j in range(3, 9)]; c.r(a + w - 2, y + 10, 1, 4, 'E0C880')
def crop(px, x, y, w, h): return [r[x:x + w] for r in px[y:y + h]]
def row(frames, gap=3): return [sum(([(18, 14, 26)] * gap + f[j] for f in frames), []) + [(18, 14, 26)] * gap for j in range(len(frames[0]))]
def stack(*rs):
    w = max(len(r[0]) for r in rs); g = [[(18, 14, 26)] * w for _ in range(3)]; out = list(g)
    for r in rs: out += [l + [(18, 14, 26)] * (w - len(l)) for l in r] + g
    return out
def main(room, hall, D='docs/mockups/5d/ev2/'):
    K = 'b'; m, l = CK[K][1:]
    A, B = load(room), load(hall); cp = lambda p: [r[:] for r in p]
    for y in range(137, 162): # çekimdeki çocuk silinir: halının aynı satırı
        for x in range(158, 175): A[y][x] = A[y][176 + x % 6]
    c = cv(); cab(c, ''); fa = tint(c, A)
    def oda(have, op, lit, cas, piece, f=11, own=False):
        px = cp(A); c = cv(); cab(c, have, op, lit); lay(px, c, fa)
        if not own: # konsoldaki kendi kaseti yerine görevinki
            
            for y in range(63, 71):
                for x in range(198, 211): px[y][x] = px[y][197]
            c = cv(); c.r(198, 71, 13, 4, '1A1820'); c.r(199, 74, 11, 1, '8E8C98'); lay(px, c)
        if cas:
            x, y, tr = cas; [halo(px, u, v, 4, l, .28) for u, v in tr]; halo(px, x + 5, y + 5, 13, m, .55); c = cv(); glow(c, lambda c: small(c, x, y, K, 9)); lay(px, c)
        if lit: halo(px, 157, 26, 16, m, .22 if op else .1)
        child(px, 157, 162, f)
        if piece: x, y = piece; halo(px, x, y, 15, m, .6); c = cv(); loose(c, x, y, K); lay(px, c)
        return crop(px, 104, 6, 124, 160)
    F1 = oda('r', 0, '', (199, 58, [(204, 70)]), None); F2 = oda('r', 1, '', (180, 34, [(203, 58), (199, 50), (193, 45)]), None)
    F3 = oda('rb', 2, 'b', None, None); F4 = oda('rb', 0, 'b', None, (184, 141), 7, True)
    big(row([F1, F2, F3, F4]), D + 'donus_1_kaset.png', 3)
    X0, B0 = 317, 76; c = cv(); exitdoor(c, X0, B0, 'rbyg'); fb = tint(c, B)
    def kapi(on_, seam, piece, cx=338, cb=118, f=11, fl=0, sock=False):
        px = cp(B); c = cv(); exitdoor(c, X0, B0, on_, seam); lay(px, c, fb); 
        for k in on_: s, t = Q[k]; halo(px, X0 + 28 + s * 5, B0 - 30 + t * 5, 11, CK[k][1], .22)
        if sock: halo(px, X0 + 33, B0 - 35, 10, m, .5)
        if fl: halo(px, X0 + 33, B0 - 35, fl, l, .5)
        if fl: # parçanın oturduğu yerden dışa doğru kıvılcımlar
            c = cv(); glow(c, lambda c: [c.p(round(X0 + 33 + math.cos(a * .785 + .3) * r), round(B0 - 35 + math.sin(a * .785 + .3) * r), 'FFF8E6' if r < 14 else l) for a in range(8) for r in (13, 14, 17)]); lay(px, c)
        child(px, cx, cb, f)
        if piece:
            x, y, tr = piece; [halo(px, u, v, 4, l, .3) for u, v in tr]; halo(px, x, y, 15, m, .6); c = cv(); loose(c, x, y, K); lay(px, c)
        return crop(px, 283, 6, 124, 122)
    G1 = kapi('r', None, (366, 95, [])); G2 = kapi('r', None, (356, 62, [(362, 90), (363, 82), (361, 73)]), sock=True); G3 = kapi('rb', l, None, fl=22); G4 = kapi('rb', None, None)
    big(row([G1, G2, G3, G4]), D + 'donus_2_parca.png', 3)
    # kapının dolması: 0-4 parça
    S = []
    for on_ in ('', 'r', 'rb', 'rby', 'rbyg'):
        px = cp(B); c = cv(); exitdoor(c, X0, B0, on_, 'FFF4D0' if len(on_) == 4 else None); lay(px, c, fb)
        for k in on_: s, t = Q[k]; halo(px, X0 + 28 + s * 5, B0 - 30 + t * 5, 11, CK[k][1], .14)
        if len(on_) == 4: halo(px, X0 + 28, B0 - 30, 36, 'FFF0C0', .16)
        S.append(crop(px, 305, 8, 80, 84))
    big(row(S), D + 'donus_3_kapi.png', 4)
# --- oyun dosyaları
def leaf(c, x, y, w, right): # dolabın açılan kapağı, öne dönük dar hâli
    c.r(x, y, w, 20, O); c.r(x + 1, y + 1, w - 2, 18, WD['a']); c.r(x + 1, y + 1, w - 2, 1, WD['hi']); c.r(x + 2, y + 3, w - 4, 14, '5A6A78'); [c.p(x + 2 + j % max(1, w - 4), y + 15 - j, 'A8BCC8') for j in range(3, 9)]; c.r(x + 1 if right else x + w - 2, y + 8, 1, 4, 'E0C880')
def assets(): # HomeDonus: dolap ve konsol (oda tuvali); HomeParca: süzülen kaset ve parça
    from parcala import build_layers, tvset2, item, console, W0, H0
    import parcala
    tv2.W, tv2.H = W0, H0; cx, y = 166, 12; back = build_layers()[0]['Back']; tv2.W, tv2.H = W0, H0
    it = lambda f: item(f)[0]; empty = it(lambda c: cab0(c, cx, y, '')); diff = lambda a: {q: v for q, v in a.items() if tuple(empty.get(q, ())) != tuple(v)}
    L = [('Cas' + k.upper(), [diff(it(lambda c: cab0(c, cx, y, k)))] * 2) for k in 'rbyg']
    def inside(c, s_):
        cab0(c, cx, y, '')
        for i in (0, 1): a = cx - 28 + s_ * 28 + i * 14; c.r(a + 1, y + 4, 12, 14, '3A2620'); c.r(a + 1, y + 4, 12, 2, '26181A'); c.r(a + 1, y + 16, 12, 1, WD['a']); c.r(a + 2, y + 7, 10, 9, '2E1E1C')
    for s_, n in ((0, 'L'), (1, 'R')):
        L.append(('In' + n, [diff(it(lambda c: inside(c, s_)))] * 2))
        L.append(('Leaf' + n, [it(lambda c: leaf(c, cx + 29 - w + o if s_ else cx - 29 - o, y + 2, w, s_)) for w, o in ((12, 0), (6, 3))]))
    full = it(lambda c: tvset2(c, False)); keep = parcala.console_k
    def bare(c, x, y_, k): console(c, x, y_, False); c.r(x + 5, y_ - 9, 12, 3, '1A1820'); c.r(x + 6, y_ - 6, 10, 1, '736D62')
    parcala.console_k = bare; e = it(lambda c: tvset2(c, False)); parcala.console_k = keep
    L.append(('ConEmpty', [{q: e.get(q, back.get(q)) for q in full if tuple(full[q]) != tuple(e.get(q, ())) and (q in e or q in back)}] * 2))
    ase('HomeDonus', W0, H0, L, .1)
    M = []
    for k in 'rbyg':
        tv2.W, tv2.H = 32, 32; c = C(); loose(c, 16, 16, k); M.append(('Piece' + k.upper(), [c.d])); c = C(); small(c, 11, 11, k, 10); M.append(('Tape' + k.upper(), [c.d]))
    g = {(i, j): (255, 255, 255, 255 * .5 * round((1 - r) * 6) / 6) for i in range(32) for j in range(32) for r in (math.hypot(i - 15.5, j - 15.5) / 16,) if r < 1}
    ase('HomeParca', 32, 32, M + [('Halo', [{q: v for q, v in g.items() if v[3] > 0}])])
if __name__ == '__main__':
    if sys.argv[1] == 'oyun': assets()
    else: main(sys.argv[1], sys.argv[2])
