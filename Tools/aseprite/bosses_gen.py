# 5 boss'un taslağı (GDD 14.5, aşama 4): 48x48, önden ve simetrik, beyaz ve gri çizilir (renk oyunda).
# Kare sırası: bekleme 2, saldırı, özel (BossSprite bu sırayı okur).
# Kullanım: python bosses_gen.py [Koc Gozcu ...] [önizleme.png]  (ad verilmezse hepsi; düzeltilmiş dosyanın üstüne yazmamak için ad ver)
import math, sys
from common import compose, write_aseprite, preview

S = 48

# ---------- çizim yardımcıları (piksel sözlüğüne yazar) ----------
def disc(px, cx, cy, r, c='W', shade=True):
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = (dx * dx + dy * dy) / (r * r)
            if d <= 1:
                cc = c
                if shade and c == 'W':
                    if dy / r > 0.55 and d > 0.5: cc = 'S'
                    elif dx / r < -0.55 and d > 0.5: cc = 'L'
                px[(x, y)] = cc

def oval(px, cx, cy, rx, ry, c='W', shade=True):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1:
                cc = c
                if shade and c == 'W':
                    if dy > 0.6 and d > 0.5: cc = 'S'
                    elif dx < -0.6 and d > 0.5: cc = 'L'
                px[(x, y)] = cc

def rect(px, x0, y0, x1, y1, c='W'):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[(x, y)] = c

def ring(px, cx, cy, r0, r1, c='W', skip=None):
    """Halka; skip(açı derece) True dönen açılar boş kalır."""
    for y in range(int(cy - r1) - 1, int(cy + r1) + 2):
        for x in range(int(cx - r1) - 1, int(cx + r1) + 2):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            if r0 <= d <= r1:
                a = math.degrees(math.atan2(dy, dx)) % 360
                if skip and skip(a): continue
                px[(x, y)] = c

def hexagon(px, cx, cy, r, c='W'):
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = abs(x + 0.5 - cx), abs(y + 0.5 - cy)
            if dx <= r * 0.866 and dy + dx * 0.577 <= r:
                px[(x, y)] = c

def mirror(px):
    """Sol yarıyı sağa kopyalar (simetrik gövde)."""
    out = dict(px)
    for (x, y), c in px.items():
        if x < S // 2: out[(S - 1 - x, y)] = c
    return out

def glitch(px, k):
    """Aşama değişimi: yatay şeritler sağa sola kayar, k arttıkça daha çok."""
    out = {}
    for (x, y), c in px.items():
        band = y // 4
        off = ((band * 7 + k * 3) % 5 - 2) * k if band % 2 == (k % 2) else 0
        out[(x + off, y)] = c
    return out

# ---------- Koç: kalın gövdeli, iri kıvrık boynuzlu, alnı zırhlı koç ----------
def ram(kind):
    px = {}
    low = 3 if kind == 'charge' else 0           # hücumda başını eğer
    bob = 1 if kind == 'idle1' else 0
    oval(px, 24, 31 + bob, 15, 11)                # gövde
    for lx in (13, 19):                           # bacaklar (sol yarı, aynalanır)
        spread = -1 if kind == 'charge' and lx == 13 else 0
        rect(px, lx + spread, 39, lx + 3 + spread, 44, 'W'); rect(px, lx + spread, 44, lx + 3 + spread, 44, 'S')
    hy = 19 + low + bob
    oval(px, 24, hy, 9, 8)                        # baş
    # Kıvrık boynuz: alt-iç kısmı açık halka ve içe dönen uç
    ring(px, 11, hy - 3, 3.5, 7.5, 'L', skip=lambda a: 20 < a < 80)
    ring(px, 11, hy - 3, 6, 7.5, 'W', skip=lambda a: 20 < a < 80)
    disc(px, 12, hy - 1, 1.6, 'S', False)
    # Alın zırhı ve perçinler
    rect(px, 19, hy - 7, 23, hy - 3, 'L')
    px[(20, hy - 5)] = 'S'; px[(22, hy - 5)] = 'S'
    if kind == 'stun':
        for (x, y) in [(18, hy + 1), (20, hy + 1), (19, hy + 2), (18, hy + 3), (20, hy + 3)]: px[(x, y)] = 'E'  # çarpı göz
        for (x, y) in [(14, hy - 12), (13, hy - 13), (15, hy - 13), (14, hy - 14), (8, hy - 9), (7, hy - 10), (9, hy - 10)]: px[(x, y)] = 'W'  # yıldızlar
    else:
        rect(px, 19, hy + 1, 21, hy + 2, 'E')     # göz
        if kind == 'charge':
            px[(19, hy)] = 'S'; px[(20, hy)] = 'S'; px[(21, hy + 1)] = 'W'  # öfkeli kaş
        else:
            rect(px, 18, hy - 1, 21, hy - 1, 'S')
    px[(22, hy + 5)] = 'S'; px[(23, hy + 6)] = 'S'  # burun
    return compose(S, S, mirror(px))

# ---------- Gözcü: uçan dev tek göz, etrafında dönen üç parça ----------
def watcher(kind):
    px = {}
    aim = kind == 'aim'
    bob = 1 if kind == 'idle1' else 0
    cy = 24 + bob
    ry = 8 if aim else 11
    oval(px, 24, cy, 15, ry + 1, 'L', False)      # göz kapağı
    oval(px, 24, cy, 14, ry, 'W', False)          # akı
    disc(px, 24, cy, 7 if aim else 6, 'S', False) # iris
    disc(px, 24, cy, 2 if aim else 3, 'E', False) # bebek
    px[(21, cy - 3)] = 'W'; px[(22, cy - 3)] = 'W'; px[(21, cy - 2)] = 'W'  # parıltı
    for x in range(10, 39, 4): px[(x, int(cy - ry - 2))] = 'S'  # kirpikler
    base = {'idle0': 90, 'idle1': 110, 'aim': 0}[kind]
    rad = 17 if aim else 20
    for k in range(3):
        a = math.radians(base + k * 120)
        cx, cyy = 24 + math.cos(a) * rad, cy + math.sin(a) * rad
        for dx in range(-3, 4):          # baklava parça, altı gölgeli
            for dy in range(-3, 4):
                if abs(dx) + abs(dy) <= 3:
                    px[(int(cx) + dx, int(cyy) + dy)] = 'S' if dy >= 2 else 'L' if dx <= -2 else 'W'
    return compose(S, S, px)

# ---------- Kovan: altıgen petek gövde, kapaklarından dron çıkar ----------
def hive(kind):
    px = {}
    bob = 1 if kind == 'idle1' else 0
    hexagon(px, 24, 24 + bob, 21, 'W')
    hexagon(px, 24, 24 + bob, 18, 'L')
    cells = [(0, 0)] + [(math.cos(math.radians(30 + k * 60)) * 10.5, math.sin(math.radians(30 + k * 60)) * 10.5) for k in range(6)]
    for i, (dx, dy) in enumerate(cells):
        cx, cy = 24 + dx, 24 + bob + dy
        hexagon(px, cx, cy, 5, 'W')
        if i == 0:   # ortadaki gözde yüz
            px[(22, int(cy) - 1)] = 'E'; px[(25, int(cy) - 1)] = 'E'; px[(23, int(cy) + 1)] = 'S'; px[(24, int(cy) + 1)] = 'S'
        elif kind == 'open':
            hexagon(px, cx, cy, 3, 'E')                     # açık kapak: karanlık delik
            px[(int(cx) - 1, int(cy) - 4)] = 'W'; px[(int(cx), int(cy) - 5)] = 'W'  # kalkık kapak
        else:
            lit = (i % 2 == 0) == (kind == 'idle0')
            hexagon(px, cx, cy, 2.5, 'S')
            if lit: px[(int(cx), int(cy))] = 'W'
    return compose(S, S, px)

# ---------- Spor: benekli şapkalı dev mantar, küçük ayaklar ----------
def spore(kind):
    px = {}
    puff = kind == 'spray'
    bob = 1 if kind == 'idle1' else 0
    capy = 20 - (2 if puff else 0) + bob
    rx = 22 if puff else 21
    oval(px, 24, capy, rx, 13 if puff else 12)
    for x in range(24 - rx, 24 + rx + 1):          # şapkanın alt yarısı kesik, alt kenar gölgeli
        for y in range(capy + 3, capy + 14):
            px.pop((x, y), None)
    rect(px, 17, capy + 5, 30, 40, 'W'); rect(px, 17, capy + 5, 18, 40, 'L'); rect(px, 17, 40, 30, 40, 'S')  # sap
    for fx in (16, 27): rect(px, fx, 41, fx + 4, 43, 'W'); rect(px, fx, 43, fx + 4, 43, 'S')   # ayaklar
    rect(px, 24 - rx + 2, capy + 3, 24 + rx - 2, capy + 4, 'S')
    for (sx, sy, r) in [(14, capy - 5, 3.2), (27, capy - 8, 2.6), (33, capy - 2, 2.4), (21, capy - 1, 2), (9, capy, 1.6), (39, capy - 6, 1.5)]:
        disc(px, sx, sy, r, 'L' if puff else 'S', False)
    # yüz
    rect(px, 20, 31, 21, 32, 'E'); rect(px, 26, 31, 27, 32, 'E')
    if puff:
        rect(px, 22, 35, 25, 36, 'E')              # açık ağız
        for (x, y) in [(10, 3), (16, 1), (24, 2), (31, 1), (37, 4), (6, 7), (42, 8), (20, 5), (28, 5)]:
            px[(x, y)] = 'L'                      # sporlar
    else:
        rect(px, 23, 35, 24, 35, 'S')
    return compose(S, S, px)

# ---------- Çekirdek: kare işlemci çipi, kenarlarda bacaklar, ortada yüz ----------
def core(kind):
    px = {}
    attack = kind.startswith('attack')
    rect(px, 10, 10, 37, 37, 'W')
    rect(px, 10, 10, 37, 11, 'L'); rect(px, 10, 10, 11, 37, 'L'); rect(px, 10, 36, 37, 37, 'S')
    rect(px, 14, 14, 33, 33, 'L'); rect(px, 15, 15, 32, 32, 'W')   # iç kalıp
    px[(13, 13)] = 'E'                                              # köşe işareti
    for i, p in enumerate(range(13, 36, 4)):                        # bacaklar
        lit = attack and (i % 2 == (kind == 'attack1'))
        c = 'W' if lit else 'S'
        rect(px, p, 5, p + 1, 9, c); rect(px, p, 38, p + 1, 42, c)
        rect(px, 5, p, 9, p + 1, c); rect(px, 38, p, 42, p + 1, c)
    if kind == 'idle1':
        rect(px, 18, 22, 21, 22, 'E'); rect(px, 26, 22, 29, 22, 'E')   # göz kırpma
    else:
        rect(px, 18, 20, 21, 23, 'E'); rect(px, 26, 20, 29, 23, 'E')
        px[(19, 21)] = 'W'; px[(27, 21)] = 'W'
        if attack:
            rect(px, 17, 18, 20, 18, 'S'); rect(px, 27, 18, 30, 18, 'S')
            px[(21, 19)] = 'S'; px[(26, 19)] = 'S'                     # çatık kaş
    if attack:
        rect(px, 20, 27, 27, 29, 'E'); rect(px, 21, 27, 26, 27, 'W')    # açık ağız, dişler
    else:
        rect(px, 21, 28, 26, 28, 'S')
    if kind.startswith('glitch'):
        return compose(S, S, glitch(px, int(kind[-1]) + 1))
    return compose(S, S, px)

BOSSES = [
    ("Koc", [ram(k) for k in ('idle0', 'idle1', 'charge', 'stun')], [("idle", 0, 1, 400), ("charge", 2, 2, 100), ("stun", 3, 3, 100)]),
    ("Gozcu", [watcher(k) for k in ('idle0', 'idle1', 'aim')], [("idle", 0, 1, 400), ("aim", 2, 2, 100)]),
    ("Kovan", [hive(k) for k in ('idle0', 'idle1', 'open')], [("idle", 0, 1, 400), ("open", 2, 2, 100)]),
    ("Spor", [spore(k) for k in ('idle0', 'idle1', 'spray')], [("idle", 0, 1, 400), ("spray", 2, 2, 100)]),
    ("Cekirdek", [core(k) for k in ('idle0', 'idle1', 'attack0', 'attack1', 'glitch0', 'glitch1', 'glitch2')],
     [("idle", 0, 1, 400), ("attack", 2, 3, 150), ("phase", 4, 6, 150)]),
]

def main():
    names = [a for a in sys.argv[1:] if not a.endswith('.png')]
    for name, frames, tags in BOSSES:
        if names and name not in names: continue
        write_aseprite("Boss" + name, S, S, ["Body"], [{"Body": f} for f in frames], tags)
    pngs = [a for a in sys.argv[1:] if a.endswith('.png')]
    if pngs:
        preview(pngs[0], [(S, S, [f for _, fr, _ in BOSSES for f in fr])], scale=3)
    print("ok")

if __name__ == "__main__":
    main()
