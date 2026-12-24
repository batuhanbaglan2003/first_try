# 5. paketin etkileşimleri → Unity (HomeEk, Ev*Ek.aseprite). Taslağın (etkilesim2.py) odadan farklı pikselleri kare olur;
# ilk karesi boş olan katman yalnız çalışırken görünür. Sıraları ve hızları BuilderToys.cs'te.
# python Tools/aseprite/task_5d/esya/etkilesim2_oyun.py <oda png klasörü>
import math, os, subprocess, sys
import etkilesim2 as T
from ev_oyun import write, NONE
from sahne_ortak import ASE
SRC = sys.argv[1]; X = T.X
for n in ('steam', 'dust', 'note'): setattr(T, n, lambda *a, **k: None) # oyunda parçacık olarak çıkar
def diff(c, base): return {(x, y): v for y, r in enumerate(c.a) for x, v in enumerate(r) if v != base.a[y][x]}, set()
def layer(name, lay): # .aseprite katmanının pikselleri
    p = f'{SRC}/kat.lua'; open(p, 'w').write(f'''local s=app.open("Assets/Art/Aseprite/{name}.aseprite") for _,l in ipairs(s.layers) do l.isVisible=l.name=="{lay}" end local im=Image(s.spec) im:drawSprite(s,1) local t={{}}
for it in im:pixels() do local v=it() if app.pixelColor.rgbaA(v)>0 then t[#t+1]=it.x..","..it.y..","..app.pixelColor.rgbaR(v)..","..app.pixelColor.rgbaG(v)..","..app.pixelColor.rgbaB(v) end end print("F"..table.concat(t,";"))''')
    l = next(l for l in subprocess.run([ASE, '-b', '--script', p], capture_output=True, text=True).stdout.splitlines() if l.startswith('F'))
    return {(a, b): (r, g, k) for a, b, r, g, k in (map(int, q.split(',')) for q in l[1:].split(';') if q)}
def paper(k, cx, cy): # ipucu resmi büyüyerek açılır
    a = T.draw(k)
    def f(w, h): d = {(cx - w // 2 + i, cy - h // 2 + j): a[int((j + .5) * 48 / h)][int((i + .5) * 64 / w)] for j in range(h) for i in range(w)}; return d, set(d)
    return [NONE] * 3 + [f(18, 14), f(42, 32), f(64, 48)]
hold = lambda a, b: [NONE, a, b, b, b, b]
H = T.H
# ---- çocuğun odası
shade = {(x, y): H.a[y][x] for y in range(164, 178) for x in range(10, 30) if H.a[y][x][0] > 200 and H.a[y][x][1] > 130}
off = {q: (sum(v) / 3 * .62, sum(v) / 3 * .58, sum(v) / 3 * .56) for q, v in shade.items()}; mid = {q: tuple((a + b) / 2 for a, b in zip(v, off[q])) for q, v in shade.items()}
def ball(x, h, t):
    d, _ = diff(T.ball(H.cp(), x, h, t), H); f = lambda v: tuple(int(min(255, e * .7)) for e in v); return {q: (14, 11, 22, 80) if v == f(H.a[q[1]][q[0]]) else v for q, v in d.items()}, set()
way = [(112 + 52 * (i / 15) ** .8, 13 * abs(math.sin(i / 15 * math.pi * 2)) * (1 - i / 22)) for i in range(16)]; way += [(164 - 52 * (i / 16) ** .8, 5 * abs(math.sin(i / 16 * math.pi * 2)) * (1 - i / 16)) for i in range(1, 17)]
blank = H.cp(); [blank.p(x, y, T.B.a[y][x]) for y in range(164, 202) for x in range(224, 272)]
write('HomeEk', 332, 240, dict(Lamp=[NONE, (mid, set()), (off, set())], LampN=[(shade, set(shade)), (mid, set(mid)), NONE], Drawer=[NONE] + [diff(T.drawer(n), H) for n in (5, 9, 14)], Bear=[NONE] + [diff(c, H) for c in T.bearset()[1:5]],
    Ball=[ball(round(x), round(h), (x - 112) * .17) for x, h in way], Blocks=[(layer('HomeRoom', 'Castle'), set())] + [diff(T.castle_(n), blank) for n in (1, 2)]), SRC)
# ---- koridor, salon
write('EvKoridorEk', 660, 262, dict(Mirror=[NONE] + [diff(T.mir(k), T.K) for k in (1, 2, 3)], Shoe=[NONE] + [diff(T.shoes(*q), T.K) for q in ((376, 66), (371, 72), (369, 84), (362, 88))]), SRC)
flip = lambda f: ({(586 - x, y): v for (x, y), v in f[0].items()}, set())
write('EvSalonEk', 340, 214, dict(Buffet=[NONE] + [flip(diff(T.buf(n), T.V)) for n in (1, 2)]), SRC)
# ---- renk odaları
write('EvMutfakEk', 268, 204, dict(Pot=[NONE] + [diff(T.pot(*q), T.M) for q in ((1, 0), (3, 1), (2, -1))], Cal=hold(*[diff(T.cal(n), T.M) for n in (1, 2)]), HintY=paper('y', 198, 40)), SRC)
write('EvBanyoEk', 220, 196, dict(Towel=hold(*[diff(T.towel(n), T.N) for n in (1, 2)]), HintB=paper('b', 174, 42), Roll=[NONE] + [diff(T.roll(n), T.N) for n in (1, 2, 3, 4)]), SRC)
lift = lambda a, h, s: ({(x + s, y - h): v for (x, y), v in a.items()}, set()); wt = layer('EvYatak', 'Weights')
write('EvYatakEk', 268, 204, dict(Music=[NONE] + [diff(T.music(n), T.Q) for n in (0, 1, 2)], Drw=hold(*[diff(T.drw(n), T.Q) for n in (1, 2)]), HintR=paper('r', 190, 40), Dumbbell=[lift(wt, 0, 0), lift(wt, 1, 1), lift(wt, 2, -1), lift(wt, 4, 0), lift(wt, 0, 0)]), SRC)
def foam(n): d, _ = diff(T.bucket(n), T.Z); bub = (X('E8F8FF'), X('A8D8F0')); return {q: (X('FFFFFF') if v in bub else v) for q, v in d.items() if v not in bub or q[1] >= 75}, set()
write('EvCamasirEk', 220, 196, dict(Det=hold(*[diff(T.det(n), T.Z) for n in (1, 2)]), HintG=paper('g', 90, 40), Foam=[NONE, foam(0), foam(1)]), SRC)
