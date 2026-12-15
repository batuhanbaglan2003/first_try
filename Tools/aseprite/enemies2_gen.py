# Düşmanların ikinci taslakları (GDD 0.31): bozuk konsol teması, böcek yok.
# Normal düşmanlar 24x24, güçlüler 32x32, kalabalık gelenler küçük. Sağa bakar (oyunda aynalanır), beyaz çizilir.
# Kullanım: python enemies2_gen.py önizleme.png            (sadece önizleme, oyundaki dosyalara dokunmaz)
#           python enemies2_gen.py --write Runner Shooter    (adı verilenlerin .aseprite dosyasını yazar)
import math, sys
from common import compose, write_aseprite, preview, ellipse, shift

# ---------- yardımcılar ----------
def rect(px, x0, y0, x1, y1, c='W'):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[(x, y)] = c

def disc(px, cx, cy, r, c='W'):
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r:
                px[(x, y)] = c

def poly(px, pts, c='W'):
    """Dolu çokgen (çift-tek kuralı)."""
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        yc = y + 0.5
        xs = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            if (y0 <= yc < y1) or (y1 <= yc < y0):
                xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(int(math.ceil(a - 0.5)), int(math.floor(b - 0.5)) + 1):
                px[(x, y)] = c

def put(px, pts, c):
    for p in pts: px[p] = c

def shade_left(px, col=1):
    """Gövdenin sol kenarındaki beyazları açık gölge yapar (ışık sol üstten)."""
    rows = {}
    for (x, y), c in px.items():
        if c == 'W': rows.setdefault(y, []).append(x)
    for y, xs in rows.items():
        for x in sorted(xs)[:col]: px[(x, y)] = 'L'

# ---------- ayrıntı turu (0.35) ----------
LOOK = 0   # göz takibi: +1 aşağı (oyuncu altta), -1 yukarı; simetrik düşmanların gözleri buna göre kayar

def looking(dy, fn):
    """fn()'i gözler dy kadar kaymış olarak çizer."""
    global LOOK
    old, LOOK = LOOK, dy
    try: return fn()
    finally: LOOK = old

def volume(img):
    """Hacim: gövdenin alt kenarındaki beyazlar açık gölge, alttan ikinci sıra yer yer ara ton; üst kenar parlak kalır."""
    out = dict(img)
    body = lambda q: q in img and img[q] != 'O'
    for (x, y), c in img.items():
        if c != 'W': continue
        if not body((x, y + 1)): out[(x, y)] = 'L'                       # alt kenar
        elif not body((x, y + 2)) and (x + y) % 2 == 0: out[(x, y)] = 'L'  # yumuşak geçiş (dither)
        elif not body((x + 1, y)) and body((x, y - 1)): out[(x, y)] = 'L'  # sağ kenar
    return out

def walk4(f0, f1, split):
    """2 karelik yürüyüşü 4 kareye çıkarır: araya üst gövdesi 1 piksel çökmüş (adım basma) kareler girer."""
    def squash(f):
        out = {k: v for k, v in f.items() if k[1] >= split}
        for (x, y), c in f.items():
            if y < split: out[(x, y + 1)] = c
        return out
    return [f0, squash(f0), f1, squash(f1)]

def dirs3(side, down, up):
    return side + down + up

# ---------- Koşucu: bozuk piyon (yürüme 4) ----------
def runner(step):
    px = {}
    bob = 1 if step in (1, 3) else 0
    lean = 1 if step in (1, 3) else 0
    # bacaklar: 2 piksel kalın, koşu döngüsü (arka bacak gölgeli)
    legs = [((8, 0), (14, 1)), ((10, 0), (12, 0)), ((14, 1), (8, 0)), ((12, 0), (10, 0))][step]
    for n, (lx, lift) in enumerate(legs):
        c = 'S' if n == 1 else 'W'
        rect(px, lx, 19 + bob, lx + 1, 22 - lift, c)
        rect(px, lx, 22 - lift, lx + 2, 22 - lift, 'S')
    # gövde: göğüs zırhı ve kemer
    x0 = 8 + lean
    rect(px, x0, 13 + bob, x0 + 8, 19 + bob)
    rect(px, x0, 18 + bob, x0 + 8, 18 + bob, 'S')
    rect(px, x0 + 4, 14 + bob, x0 + 4, 17 + bob, 'L')
    rect(px, x0 - 1, 14 + bob, x0 - 1, 16 + bob, 'S')            # arka kol
    rect(px, x0 + 8, 14 + bob, x0 + 10, 15 + bob)                 # öne uzanan kol
    put(px, [(x0 + 11, 14 + bob), (x0 + 11, 15 + bob)], 'L')     # yumruk
    shade_left(px)
    # miğfer: kubbe, yanaklıklar, tepede sırt
    hx, hy = 12 + lean, 6 + bob
    for y in range(hy - 4, hy + 2):
        for x in range(hx - 6, hx + 7):
            if ((x + 0.5 - hx) / 6.3) ** 2 + ((y + 0.5 - hy - 1) / 5.0) ** 2 <= 1: px[(x, y)] = 'W'
    rect(px, hx - 6, hy + 1, hx - 5, hy + 6, 'W'); rect(px, hx + 5, hy + 1, hx + 6, hy + 6, 'W')
    rect(px, hx - 6, hy + 1, hx + 6, hy + 1, 'S')                 # alın siperi
    rect(px, hx - 4, hy + 2, hx + 4, hy + 6, 'E')                 # karanlık yüz
    put(px, [(hx, hy + 4), (hx + 1, hy + 4), (hx + 3, hy + 4), (hx + 4, hy + 4)], 'W')  # yarık gözler
    put(px, [(hx - 3, hy + 3), (hx - 2, hy + 6), (hx + 2, hy + 6)], 'S')  # parazit
    rect(px, hx - 1, hy - 5, hx, hy - 3, 'L')                     # sırt
    put(px, [(hx - 5, hy - 1), (hx - 4, hy - 2)], 'L')
    # bozukluk: yanaklıktan kopmuş iki piksel
    put(px, [(hx + 8, hy + 3), (hx + 8, hy + 4)], 'L')
    return compose(24, 24, px)

# ---------- Nişancı: bozuk taret (bekleme 2, ateş 1); namlu ayrı katman, oyunda oyuncuya döner ----------
def shooter(kind):
    px = {}
    bob = 1 if kind == 'idle1' else 0
    fire = kind == 'fire'
    # kısa robot bacakları
    for lx in (8, 14):
        rect(px, lx, 18, lx + 1, 21, 'S')
        rect(px, lx - 1, 22, lx + 2, 22, 'S')
    # kubbe gövde
    for y in range(8, 19):
        for x in range(4, 21):
            if ((x + 0.5 - 12) / 7.5) ** 2 + ((y + 0.5 - 14) / 5.8) ** 2 <= 1: px[(x, y)] = 'W'
    rect(px, 5, 17, 19, 18, 'S')                                # alt plaka
    shade_left(px, 2)
    # tek göz vizörü (altta), ateşte açılır
    rect(px, 8, 14, 16, 15, 'E')
    put(px, [(11, 14), (12, 14)] if not fire else [(10, 14), (11, 14), (12, 14), (13, 14), (14, 14)], 'W')
    # namlunun oturduğu yuva (ortada)
    disc(px, 12, 12, 2.6, 'S')
    put(px, [(11, 11)], 'L')
    # anten
    put(px, [(7, 9), (6, 8)], 'S')
    put(px, [(5, 7)], 'W' if bob == 0 else 'L')
    # bozukluk: kubbede eksik piksel bloğu
    for p in [(16, 10), (17, 10), (17, 11)]: px.pop(p, None)
    return compose(24, 24, px)

def shooter_gun():
    """Namlu: kanvasın ortasından (12,12) sağa uzanır; oyunda bu noktanın etrafında döner."""
    px = {}
    rect(px, 12, 11, 21, 13, 'W')
    rect(px, 12, 13, 21, 13, 'S')
    rect(px, 17, 11, 17, 13, 'S')                                # namlu bileziği
    rect(px, 21, 11, 22, 13, 'L')                                # ağız
    put(px, [(22, 12)], 'E')
    return compose(24, 24, px)

# ---------- Patlayan: fitilli şişkin balon (yürüme 2, şişme 3) — beğenilen fikir, büyütüldü ----------
def exploder(kind):
    swell = {'walk0': 0, 'walk1': 0, 'swell0': 0.8, 'swell1': 1.6, 'swell2': 2.4}[kind]
    bob = 1 if kind == 'walk1' else 0
    cy = 13.0 + bob
    body = ellipse(12.0, cy, 7.0 + swell, 6.5 + swell)
    ey = int(cy) - 2 + LOOK
    if kind in ('swell1', 'swell2'):
        put(body, [(12, ey + 1), (13, ey), (16, ey), (17, ey + 1)], 'E')          # sıkılmış gözler
        rect(body, 13, ey + 4, 16, ey + 4, 'E')                                   # dişler
        put(body, [(14, ey + 4)], 'W')
    else:
        rect(body, 13, ey, 13, ey + 2, 'E'); rect(body, 16, ey, 16, ey + 2, 'E')
        put(body, [(14, ey + 4), (15, ey + 4)], 'E')
    put(body, [(8, int(cy) - 4), (9, int(cy) - 5)], 'W')                         # parıltı
    top = int(cy - 6.5 - swell)
    fuse = {(13, top - 1): 'S', (14, top - 2): 'S', (14, top - 3): 'S'}
    spark = {(15, top - 4): 'W', (14, top - 5): 'W', (16, top - 5): 'W'}
    if kind == 'swell2': spark.update({(13, top - 4): 'W', (15, top - 6): 'W', (17, top - 4): 'W'})
    parts = [body, fuse, spark]
    if kind.startswith('walk'):
        feet = {}
        for fx in ((8, 15) if kind == 'walk0' else (9, 14)):
            rect(feet, fx, int(cy + 6.5), fx + 1, int(cy + 7.5), 'S')
        parts[0] = {**feet, **body}
    return compose(24, 24, *parts)

# ---------- Atılan: bozuk uzay gemisi, yukarıdan (bekleme 2, atılma 1); oyunda gittiği yöne döner ----------
def dasher(kind):
    px = {}
    dash = kind == 'dash'
    jit = 1 if kind == 'idle1' else 0
    # kanatlar: arkaya süpürülmüş, simetrik; uçlarında silah
    poly(px, [(6, 11), (14, 11), (9, 2), (6, 2)], 'W')
    poly(px, [(6, 13), (14, 13), (9, 22), (6, 22)], 'S')
    rect(px, 6, 2, 11, 3, 'L'); rect(px, 6, 21, 11, 22, 'S')
    rect(px, 7, 4, 9, 4, 'S'); rect(px, 7, 20, 9, 20, 'E')        # kanat panelleri
    # gövde
    poly(px, [(3, 9), (15, 9), (23, 12), (15, 15), (3, 15)], 'W')
    rect(px, 3, 13, 16, 14, 'S')
    rect(px, 3, 10, 14, 10, 'L')
    rect(px, 4, 12, 12, 12, 'L')                                  # sırt çizgisi
    # kokpit
    poly(px, [(13, 10), (17, 10), (20, 12), (17, 14), (13, 14)], 'E')
    put(px, [(15, 11), (16, 11)], 'L')
    # motorlar
    rect(px, 1, 9, 3, 10, 'S'); rect(px, 1, 14, 3, 15, 'S')
    if dash:
        flames = {}
        rect(flames, 0, 9, 0, 10, 'W'); rect(flames, 0, 14, 0, 15, 'W')
        return compose(24, 24, px, flames)
    put(px, [(0, 9 + jit), (0, 15 - jit)], 'L')
    # bozukluk: gövdede kaymış şerit
    for x in range(5, 10): px[(x + 1, 11)] = 'S'
    return compose(24, 24, px)

# ---------- Mayıncı: tekerlekli bomba robotu (yürüme 2) ----------
def miner(step):
    px = {}
    bob = step
    # tekerlekler, jantlar dönüşte kayar
    for wx in (7, 17):
        disc(px, wx, 19.5, 3.2, 'S')
        spokes = [(wx, 18), (wx, 21), (wx - 1, 19), (wx + 2, 20)] if step == 0 else [(wx - 1, 18), (wx + 1, 21), (wx - 1, 20), (wx + 1, 19)]
        put(px, spokes, 'L')
        put(px, [(wx, 19)], 'E')
    # gövde
    rect(px, 6, 8 + bob, 20, 16 + bob)
    put(px, [(6, 8 + bob), (20, 8 + bob)], 'L')
    rect(px, 6, 16 + bob, 20, 16 + bob, 'S')
    shade_left(px)
    # ön ekran yüz (sağda), çatık gözler
    rect(px, 13, 10 + bob, 19, 14 + bob, 'E')
    put(px, [(14, 11 + bob), (15, 12 + bob), (18, 11 + bob), (17, 12 + bob)], 'W')
    # arka bomba haznesi ve düşen bomba
    rect(px, 5, 11 + bob, 6, 15 + bob, 'S')
    by = 15 + step * 3
    bomb = {}
    disc(bomb, 3, by, 2.4, 'E')
    put(bomb, [(2, by - 1)], 'S')
    put(bomb, [(3, by - 3), (4, by - 4)], 'S')
    put(bomb, [(5, by - 5)], 'W')
    # anten
    put(px, [(10, 7 + bob), (10, 6 + bob), (10, 5 + bob)], 'S')
    put(px, [(10, 4 + bob), (11, 4 + bob)], 'W')
    # bozukluk: gövdede kaymış şerit
    for x in range(7, 12): px[(x, 12 + bob)] = 'S'
    return compose(24, 24, px, bomb)

# ---------- Bölünen: çift görüntü (yürüme 2) ----------
def splitter_body(bob):
    px = {}
    for y in range(6 + bob, 19 + bob):
        for x in range(5, 20):
            if ((x + 0.5 - 12.5) / 7.0) ** 4 + ((y + 0.5 - 12.5 - bob) / 6.5) ** 4 <= 1: px[(x, y)] = 'W'
    return px

def splitter(step):
    bob = step
    body = splitter_body(bob)
    # arkada kaymış kopyası: aynı siluet, gölge tonunda, sola ve yukarı kaymış
    ghost = {(x - 3, y - 1): 'S' for (x, y) in body}
    px = dict(body)
    shade_left(px)
    for y in range(6 + bob, 19 + bob):
        if (y + step) % 3 != 0: px[(12 + (y // 2) % 2, y)] = 'E'   # ortadan geçen çatlak
    rect(px, 5, 17 + bob, 19, 18 + bob, 'S')
    # her yarıda bir göz, ortada sırıtan ağız
    e = bob + LOOK
    rect(px, 9, 10 + e, 10, 11 + e, 'E'); rect(px, 15, 10 + e, 16, 11 + e, 'E')
    put(px, [(9, 14 + e), (10, 15 + e), (11, 15 + e), (14, 15 + e), (15, 15 + e), (16, 14 + e)], 'E')
    feet = {}
    for fx in ((8, 15) if step == 0 else (9, 14)):
        rect(feet, fx, 19 + bob, fx + 1, 21, 'S')
    return compose(24, 24, ghost, {**feet, **px})

# ---------- Bukalemun: palet hatası (yürüme 2) ----------
def chameleon(step):
    px = {}
    bob = step
    # uzun oval gövde, yatay şeritler (renk değişirken kayar)
    for y in range(4 + bob, 20):
        for x in range(5, 20):
            if ((x + 0.5 - 12) / 6.5) ** 2 + ((y + 0.5 - 12 - bob * 0.5) / 8.0) ** 2 <= 1:
                band = (y + step * 2) // 2 % 3
                px[(x, y)] = 'WLS'[band]
    shade_left(px)
    # yüz: koyu maske şeridi ve parlak gözler
    rect(px, 9, 8 + bob + LOOK, 17, 10 + bob + LOOK, 'E')
    put(px, [(12, 9 + bob + LOOK), (13, 9 + bob + LOOK), (15, 9 + bob + LOOK), (16, 9 + bob + LOOK)], 'W')
    # kısa kollar
    rect(px, 4, 13 + bob, 4, 15 + bob, 'S'); rect(px, 19, 12 + bob, 20, 13 + bob, 'W')
    # bacaklar
    for lx in ((8, 14) if step == 0 else (9, 13)):
        rect(px, lx, 19, lx + 1, 22, 'S')
    # bozukluk: gövdenin sağ kenarından kopmuş şerit parçası
    put(px, [(21, 16 + bob), (22, 16 + bob)], 'L')
    return compose(24, 24, px)

# ---------- Yörüngeci: UFO (uçma 2) ----------
def orbiter(step):
    px = {}
    bob = step
    # kubbe ve içinde göz
    for y in range(5 + bob, 12 + bob):
        for x in range(7, 18):
            if ((x + 0.5 - 12.5) / 5.0) ** 2 + ((y + 0.5 - 11 - bob) / 5.5) ** 2 <= 1: px[(x, y)] = 'E'
    rect(px, 11, 8 + bob, 14, 9 + bob, 'W')
    put(px, [(13, 8 + bob)], 'E')
    put(px, [(9, 7 + bob), (10, 6 + bob)], 'S')                   # kubbe parıltısı
    # disk
    for y in range(11 + bob, 17 + bob):
        for x in range(1, 24):
            if ((x + 0.5 - 12.5) / 11.0) ** 2 + ((y + 0.5 - 13.5 - bob) / 3.0) ** 2 <= 1: px[(x, y)] = 'W'
    rect(px, 3, 14 + bob, 21, 15 + bob, 'S')
    rect(px, 2, 13 + bob, 2, 13 + bob, 'L')
    # kenardaki ışıklar sırayla yanar
    for i, x in enumerate(range(4, 22, 3)):
        px[(x, 14 + bob)] = 'W' if (i + step) % 2 == 0 else 'E'
    return compose(24, 24, px)

def orbiter_gun():
    """UFO'nun önündeki kısa top: ortadan (12,12) sağa."""
    px = {}
    rect(px, 12, 11, 18, 13, 'W')
    rect(px, 12, 13, 18, 13, 'S')
    rect(px, 18, 11, 19, 13, 'L')
    put(px, [(19, 12)], 'E')
    return compose(24, 24, px)

# ---------- Çağıran: tüplü TV (bekleme 2, çağırma 2) ----------
def summoner(kind):
    px = {}
    bob = 1 if kind == 'idle1' else 0
    # kasa
    rect(px, 3, 7 + bob, 20, 19 + bob)
    rect(px, 3, 19 + bob, 20, 19 + bob, 'S')
    rect(px, 3, 7 + bob, 3, 19 + bob, 'L')
    # ekran
    rect(px, 5, 9 + bob, 15, 17 + bob, 'E')
    if kind.startswith('idle'):
        e = bob + LOOK
        put(px, [(8, 12 + e), (9, 13 + e), (13, 12 + e), (12, 13 + e)], 'W')  # çatık gözler
        rect(px, 9, 15 + e, 12, 15 + e, 'S')
    elif kind == 'call0':
        for y in range(9 + bob, 18 + bob):                         # karlanma
            for x in range(5, 16):
                if (x * 7 + y * 13) % 5 == 0: px[(x, y)] = 'S'
                elif (x * 3 + y * 11) % 7 == 0: px[(x, y)] = 'W'
    else:                                                          # ekranda piyon miğferi belirir
        rect(px, 8, 11 + bob, 12, 13 + bob, 'W'); rect(px, 7, 13 + bob, 13, 13 + bob, 'S')
        rect(px, 8, 14 + bob, 12, 16 + bob, 'S')
        put(px, [(10, 15 + bob), (12, 15 + bob)], 'W')
    # düğmeler
    put(px, [(18, 10 + bob), (18, 13 + bob)], 'S'); rect(px, 17, 16 + bob, 19, 16 + bob, 'S')
    # tavşan kulağı anten
    put(px, [(9, 6 + bob), (8, 5 + bob), (7, 4 + bob), (6, 3 + bob), (14, 6 + bob), (15, 5 + bob), (16, 4 + bob), (17, 3 + bob)], 'S')
    # ayaklar
    rect(px, 5, 20, 6, 21, 'S'); rect(px, 17, 20, 18, 21, 'S')
    return compose(24, 24, px)

# ---------- Işınlanan: kasma hayaleti (süzülme 2, kaybolma 3) ----------
def blinker_base(step):
    px = {}
    bob = step
    # arkada eski karelerinin izi
    trail = {}
    for (dx, c) in ((-4, 'S'),):
        for y in range(5 + bob, 18):
            for x in range(6, 18):
                if ((x + 0.5 - 12) / 5.5) ** 2 + ((y + 0.5 - 10 - bob) / 6.5) ** 2 <= 1 and (x + y) % 2 == 0:
                    trail[(x + dx, y)] = c
    # baş ve gövde: aşağı doğru incelir, alt kısım dağınık
    for y in range(4 + bob, 20):
        for x in range(5, 19):
            dx, dy = (x + 0.5 - 12) / 6.0, (y + 0.5 - 10 - bob) / 7.0
            if dx * dx + dy * dy <= 1 or (y > 10 + bob and abs(x + 0.5 - 12) < 6.0 - (y - 10 - bob) * 0.45):
                if y > 16 and (x * 5 + y * 3 + step) % 3 == 0: continue   # dağılan etek
                px[(x, y)] = 'W'
    shade_left(px)
    # oyuk gözler ve ağız
    e = bob + LOOK
    rect(px, 12, 8 + e, 13, 10 + e, 'E'); rect(px, 15, 8 + e, 16, 10 + e, 'E')
    rect(px, 13, 13 + e, 15, 14 + e, 'E')
    return trail, px

def blinker(kind):
    if kind.startswith('float'):
        trail, px = blinker_base(int(kind[-1]))
        return compose(24, 24, trail, px)
    k = int(kind[-1]) + 1                                          # kaybolma: piksel piksel dağılır
    trail, px = blinker_base(0)
    px = {(x, y): c for (x, y), c in px.items() if ((x * 37 + y * 91 + x * y * 7) % 13) >= k * 4 - (20 - y) // 4}
    return compose(24, 24, px)


# ---------- Kare listeleri (0.35): 3 yön (yan, ön, arka), yürüyüşler 4 kare, gövdelere hacim ----------
def eyes3(fn_list):
    """Simetrik düşman: yan, gözler aşağı (ön), gözler yukarı (arka)."""
    return fn_list() + looking(1, fn_list) + looking(-1, fn_list)

def V(frames): return [volume(f) for f in frames]

def tags3(parts, ms):
    """parts: [(ad, adet)] bir yönün kareleri; üç yön için etiketler."""
    out, i = [], 0
    for suffix in ("", "_down", "_up"):
        for name, n in parts:
            out.append((name + suffix, i, i + n - 1, ms)); i += n
    return out

GROUP2 = [
    ("Splitter", V(eyes3(lambda: walk4(splitter(0), splitter(1), 19))), tags3([("walk", 4)], 125)),
    ("Chameleon", V(eyes3(lambda: walk4(chameleon(0), chameleon(1), 19))), tags3([("walk", 4)], 100)),
    ("Orbiter", V([orbiter(i) for i in range(2)]), [("fly", 0, 1, 250)]),
    ("Summoner", V(eyes3(lambda: [summoner(k) for k in ('idle0', 'idle1', 'call0', 'call1')])), tags3([("idle", 2), ("call", 2)], 300)),
    ("Blinker", V(eyes3(lambda: [blinker(k) for k in ('float0', 'float1', 'fade0', 'fade1', 'fade2')])), tags3([("float", 2), ("fade", 3)], 200)),
]

# ================= Önden (aşağı) ve arkadan (yukarı) görünüşler (0.34) =================
def mirror_x(px, w):
    """Sol yarıyı sağa aynalar (simetrik ön/arka çizim)."""
    out = dict(px)
    for (x, y), c in px.items():
        if x < w // 2: out[(w - 1 - x, y)] = c
    return out

def helmet_dome(px, cx, hy, rx=6.3, ry=5.0):
    for y in range(hy - 4, hy + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - hy - 1) / ry) ** 2 <= 1: px[(x, y)] = 'W'

def runner_fb(view, step):
    """Piyon önden (down) ya da arkadan (up), koşu 4 kare."""
    px = {}
    bob = 1 if step in (1, 3) else 0
    lifts = [(1, 0), (0, 0), (0, 1), (0, 0)][step]
    for (lx, lift) in zip((9, 13), lifts):
        rect(px, lx, 19 + bob, lx + 1, 22 - lift, 'W')
        rect(px, lx, 22 - lift, lx + 1, 22 - lift, 'S')
    # gövde ve kollar (kollar adımla ters sallanır)
    rect(px, 8, 13 + bob, 15, 18 + bob)
    rect(px, 8, 18 + bob, 15, 18 + bob, 'S')
    sw = 1 if step == 0 else -1 if step == 2 else 0
    rect(px, 6, 14 + bob + sw, 7, 17 + bob + sw, 'W'); rect(px, 16, 14 + bob - sw, 17, 17 + bob - sw, 'W')
    put(px, [(6, 17 + bob + sw), (17, 17 + bob - sw)], 'S')
    if view == 'down':
        rect(px, 11, 14 + bob, 12, 17 + bob, 'L')                 # göğüs çizgisi
        put(px, [(11, 18 + bob), (12, 18 + bob)], 'L')            # toka
    else:
        rect(px, 9, 14 + bob, 14, 17 + bob, 'L')                  # sırt çantası
        rect(px, 9, 17 + bob, 14, 17 + bob, 'S'); put(px, [(10, 15 + bob), (13, 15 + bob)], 'S')
    shade_left(px)
    hy = 6 + bob
    helmet_dome(px, 11.5, hy)
    rect(px, 5, hy + 1, 6, hy + 6, 'W'); rect(px, 17, hy + 1, 18, hy + 6, 'W')  # yanaklıklar
    rect(px, 5, hy + 1, 18, hy + 1, 'S')
    if view == 'down':
        rect(px, 7, hy + 2, 16, hy + 6, 'E')
        put(px, [(9, hy + 4), (10, hy + 4), (13, hy + 4), (14, hy + 4)], 'W')
        put(px, [(8, hy + 3), (12, hy + 6), (15, hy + 5)], 'S')
    else:
        rect(px, 7, hy + 2, 16, hy + 5, 'W')
        rect(px, 7, hy + 5, 16, hy + 5, 'S')                      # ense koruması
        put(px, [(8, hy + 3), (15, hy + 3)], 'L')
    rect(px, 11, hy - 4, 12, hy - 2, 'L')                         # sırt
    put(px, [(6, hy - 1), (7, hy - 2)], 'L')
    put(px, [(20, hy + 3), (20, hy + 4)], 'L')                    # bozukluk: kopuk piksel
    return compose(24, 24, px)

def minion_fb(view, step):
    px = {}
    for y in range(0, 4):
        for x in range(2, 10):
            if ((x + 0.5 - 6) / 3.8) ** 2 + ((y + 0.5 - 4) / 3.6) ** 2 <= 1: px[(x, y)] = 'W'
    rect(px, 2, 3, 9, 3, 'S')
    if view == 'down':
        rect(px, 3, 4, 8, 5, 'E'); put(px, [(4, 4), (7, 4)], 'W')
    else:
        rect(px, 3, 4, 8, 5, 'W'); rect(px, 3, 5, 8, 5, 'S')
    rect(px, 3, 6, 8, 8)
    put(px, [(2, 6 + step), (9, 7 - step)], 'W')                  # kollar
    for lx, lift in zip((4, 7), ((1, 0) if step == 0 else (0, 1))):
        rect(px, lx, 9, lx, 10 - lift, 'S')
    return compose(12, 12, px)

def shielder_fb(view, step):
    """Şövalye önden ya da arkadan, 32x32, yürüme 2."""
    px = {}
    bob = step
    cape = {}
    if view == 'up':
        rect(cape, 10, 13 + bob, 21, 25, 'S')                     # pelerin sırtı örter
        for x in (13, 18): rect(cape, x, 18 + bob, x, 24, 'L')   # pelerin kıvrımları
        rect(cape, 10, 25, 21, 25, 'E')
    else:
        rect(cape, 9, 14 + bob, 22, 23 + bob, 'S')                # omuzların arkasından görünen pelerin
    for n, lx in enumerate((12, 17)):
        lift = (n == step)
        rect(px, lx, 23 + bob, lx + 2, 29 - lift, 'W')
        rect(px, lx, 29 - lift, lx + 2, 29 - lift, 'S')
    if view == 'down':
        rect(px, 11, 13 + bob, 20, 23 + bob)
        rect(px, 15, 15 + bob, 16, 20 + bob, 'L'); rect(px, 13, 17 + bob, 18, 17 + bob, 'L')  # haç
        rect(px, 11, 22 + bob, 20, 22 + bob, 'S')
    shade_left(px)
    for cx in (10.5, 21.5):
        disc(px, cx, 14.5 + bob, 3.0, 'W')
    put(px, [(9, 13 + bob), (20, 13 + bob)], 'L')
    # miğfer
    rect(px, 11, 3 + bob, 20, 12 + bob)
    rect(px, 11, 3 + bob, 11, 12 + bob, 'L')
    put(px, [(11, 3 + bob), (20, 3 + bob)], 'L')
    if view == 'down':
        rect(px, 12, 7 + bob, 19, 8 + bob, 'E')
        put(px, [(13, 7 + bob), (14, 7 + bob), (17, 7 + bob), (18, 7 + bob)], 'W')
        for y in (10, 11): put(px, [(14, y + bob), (17, y + bob)], 'S')
        rect(px, 25, 10 + bob, 25, 24 + bob, 'L'); rect(px, 23, 21 + bob, 27, 21 + bob, 'S')  # yandaki kılıç
    else:
        rect(px, 15, 4 + bob, 16, 12 + bob, 'L')                  # arka dikiş
        rect(px, 11, 11 + bob, 20, 11 + bob, 'S')
        put(px, [(23, 4 + bob), (24, 3 + bob), (22, 5 + bob)], 'L'); rect(px, 22, 4 + bob, 22, 6 + bob, 'S')  # omuzdan kılıç kabzası
    # sorguç: ortadan arkaya
    put(px, [(15, 2 + bob), (16, 2 + bob), (15, 1 + bob), (16, 0 + bob)], 'L')
    put(px, [(8, 4 + bob), (8, 5 + bob)], 'L')                    # bozukluk
    return compose(32, 32, cape, px)

def miner_fb(view, step):
    """Bomba robotu önden ya da arkadan, yürüme 2."""
    px = {}
    bob = step
    for wx in (4, 17):                                            # önden tekerlekler dar görünür
        rect(px, wx, 15, wx + 2, 21, 'S')
        for y in range(15 + step, 22, 2): px[(wx + 1, y)] = 'E'
    rect(px, 6, 8 + bob, 17, 16 + bob)
    put(px, [(6, 8 + bob), (17, 8 + bob)], 'L')
    rect(px, 6, 16 + bob, 17, 16 + bob, 'S')
    shade_left(px)
    parts = [px]
    if view == 'down':
        rect(px, 8, 10 + bob, 15, 14 + bob, 'E')
        put(px, [(9, 11 + bob), (10, 12 + bob), (14, 11 + bob), (13, 12 + bob)], 'W')
    else:
        rect(px, 9, 11 + bob, 14, 15 + bob, 'S')                  # bomba kapağı
        put(px, [(8, 9 + bob), (15, 9 + bob), (8, 15 + bob), (15, 15 + bob)], 'S')  # vidalar
        bomb = {}
        by = 17 + step * 2
        disc(bomb, 11.5, by, 2.3, 'E'); put(bomb, [(11, by - 1)], 'S'); put(bomb, [(12, by - 3)], 'W')
        parts.append(bomb)
    put(px, [(11, 7 + bob), (11, 6 + bob), (11, 5 + bob)], 'S')
    put(px, [(11, 4 + bob), (12, 4 + bob)], 'W')
    for x in range(7, 11): px[(x, 12 + bob)] = 'S' if view == 'up' else px.get((x, 12 + bob), 'W')
    return compose(24, 24, *parts)

def warden_fb(view, step):
    """Verici önden ya da arkadan, 32x32, yürüme 2."""
    px = {}
    bob = step
    for lx in (6, 21):
        rect(px, lx, 24, lx + 4, 29, 'S')
        for y in range(24 + step, 30, 2): px[(lx + 2, y)] = 'E'
    rect(px, 8, 14 + bob, 23, 25 + bob)
    rect(px, 8, 14 + bob, 8, 25 + bob, 'L')
    rect(px, 8, 24 + bob, 23, 25 + bob, 'S')
    if view == 'down':
        rect(px, 12, 16 + bob, 19, 21 + bob, 'E')
        put(px, [(13, 18 + bob), (14, 18 + bob), (17, 18 + bob), (18, 18 + bob)], 'W')
        put(px, [(14, 20 + bob), (15, 20 + bob), (16, 20 + bob), (17, 20 + bob)], 'S')
    else:
        for y in (17, 19, 21): rect(px, 11, y + bob, 20, y + bob, 'S')  # havalandırma
    rect(px, 15, 10 + bob, 16, 13 + bob, 'S')
    for y in range(4 + bob, 11 + bob):
        for x in range(7, 26):
            outer = ((x + 0.5 - 16) / 8.5) ** 2 + ((y + 0.5 - 6 - bob) / 4.5) ** 2 <= 1
            inner = ((x + 0.5 - 16) / 7.5) ** 2 + ((y + 0.5 - 4.5 - bob) / 4.0) ** 2 <= 1
            if outer and not inner and y >= 5 + bob: px[(x, y)] = 'S' if y >= 9 + bob else 'W'
    rect(px, 16, 3 + bob, 16, 8 + bob, 'S')
    put(px, [(15, 2 + bob), (16, 2 + bob), (17, 2 + bob), (16, 1 + bob)], 'W')
    waves = {}
    r = 4 if step == 0 else 6
    for dy in range(-2, 3):
        dx = r - (1 if abs(dy) == 2 else 0)
        for sx in (-1, 1):
            y = 1 + bob + dy
            if y >= 0: waves[(16 + sx * dx, y)] = 'L'
    return compose(32, 32, px, waves)

# ---------- Kalkanlı: bozuk şövalye, 32x32 (yürüme 2; kalkanı kod çizer) ----------
def shielder(step):
    px = {}
    bob = step
    # bacaklar: zırhlı, adım
    for n, lx in enumerate((12, 18)):
        lift = (n == step)
        rect(px, lx, 23 + bob, lx + 2, 29 - lift, 'S' if n == 0 else 'W')
        rect(px, lx - (1 if n == 0 else 0), 29 - lift, lx + 3, 29 - lift, 'S')
    # gövde: göğüs zırhı, haç, kemer
    rect(px, 11, 13 + bob, 21, 23 + bob)
    rect(px, 15, 15 + bob, 16, 20 + bob, 'L'); rect(px, 13, 17 + bob, 18, 17 + bob, 'L')
    rect(px, 11, 22 + bob, 21, 22 + bob, 'S')
    shade_left(px)
    # omuzluklar
    disc(px, 10.5, 14.5 + bob, 3.0, 'W'); disc(px, 22.5, 14.5 + bob, 3.0, 'W')
    put(px, [(9, 13 + bob), (21, 13 + bob)], 'L')
    # arkada kılıç
    rect(px, 7, 9 + bob, 7, 23 + bob, 'L'); rect(px, 5, 20 + bob, 9, 20 + bob, 'S'); rect(px, 7, 21 + bob, 7, 24 + bob, 'S')
    # büyük miğfer, vizör yarığı, öne eğik
    rect(px, 12, 3 + bob, 22, 12 + bob)
    put(px, [(12, 3 + bob), (22, 3 + bob)], 'L')
    rect(px, 12, 3 + bob, 12, 12 + bob, 'L')
    rect(px, 14, 7 + bob, 22, 8 + bob, 'E')
    put(px, [(19, 7 + bob), (20, 7 + bob)], 'W')                    # vizörde parlayan göz
    for y in (10, 11): put(px, [(19, y + bob), (21, y + bob)], 'S')  # nefes delikleri
    # sorguç (arkaya kıvrık)
    put(px, [(14, 2 + bob), (13, 1 + bob), (12, 1 + bob), (11, 2 + bob), (10, 3 + bob), (10, 4 + bob), (13, 2 + bob), (12, 2 + bob)], 'L')
    # bozukluk: sorgucun kopmuş parçası
    put(px, [(8, 4 + bob), (8, 5 + bob)], 'L')
    return compose(32, 32, px)

# ---------- Prizma: bozuk kristal, 32x32 (dönme 4) ----------
def prism(step):
    px = {}
    ridge = [16, 20, 16, 12][step]                                 # dönen ön yüz çizgisi
    w = 10
    for y in range(2, 30):
        t = 1 - abs(y - 15.5) / 13.5                               # baklava genişliği
        half = w * t
        for x in range(int(16 - half), int(16 + half) + 1):
            if x < ridge: px[(x, y)] = 'L' if x > ridge - 3 else 'W'
            else: px[(x, y)] = 'W' if x < ridge + 2 else 'S'
    for y in range(3, 29): px[(ridge, y)] = 'L'
    rect(px, 6, 15, 26, 15, 'S')                                   # orta kuşak
    # göz
    for y in range(12, 19):
        for x in range(11, 22):
            if ((x + 0.5 - 16.5) / 5.0) ** 2 + ((y + 0.5 - 15.5) / 3.0) ** 2 <= 1: px[(x, y)] = 'E'
    rect(px, 15 + (step == 1) - (step == 3), 14 + LOOK, 17 + (step == 1) - (step == 3), 16 + LOOK, 'W')
    # etrafında dönen kırık parçalar
    shards = {}
    for k in range(2):
        a = math.radians(step * 90 + k * 180 + 30)
        cx, cy = 16 + math.cos(a) * 13, 16 + math.sin(a) * 6
        poly(shards, [(cx - 1.5, cy + 1.5), (cx + 1.5, cy + 1.5), (cx, cy - 2)], 'W' if k == 0 else 'L')
    # bozukluk: kenardan kopuk piksel bloğu
    for p in [(22, 8), (23, 9), (22, 9)]: px.pop(p, None)
    return compose(32, 32, px, shards)

# ---------- Renk Kalkancısı: çanak antenli verici, 32x32 (yürüme 2) ----------
def warden(step):
    px = {}
    bob = step
    # paletli ayaklar
    for lx in (8, 18):
        rect(px, lx, 26, lx + 6, 29, 'S')
        for x in range(lx + (step % 2), lx + 7, 2): px[(x, 29)] = 'E'
    # gövde
    rect(px, 7, 14 + bob, 24, 25 + bob)
    rect(px, 7, 14 + bob, 7, 25 + bob, 'L')
    rect(px, 7, 24 + bob, 24, 25 + bob, 'S')
    rect(px, 9, 21 + bob, 14, 21 + bob, 'S'); rect(px, 9, 23 + bob, 12, 23 + bob, 'S')  # panel çizgileri
    # ekran yüz
    rect(px, 15, 16 + bob, 22, 21 + bob, 'E')
    put(px, [(17, 18 + bob), (18, 18 + bob), (20, 18 + bob), (21, 18 + bob)], 'W')
    put(px, [(18, 20 + bob), (19, 20 + bob), (20, 20 + bob)], 'S')
    # direk ve çanak: yukarı bakan kase, ortasında besleme kolu
    rect(px, 15, 10 + bob, 16, 13 + bob, 'S')
    for y in range(4 + bob, 11 + bob):
        for x in range(7, 26):
            outer = ((x + 0.5 - 16) / 8.5) ** 2 + ((y + 0.5 - 6 - bob) / 4.5) ** 2 <= 1
            inner = ((x + 0.5 - 16) / 7.5) ** 2 + ((y + 0.5 - 4.5 - bob) / 4.0) ** 2 <= 1
            if outer and not inner and y >= 5 + bob: px[(x, y)] = 'S' if y >= 9 + bob else 'W'
    rect(px, 16, 3 + bob, 16, 8 + bob, 'S')                      # besleme kolu
    put(px, [(15, 2 + bob), (16, 2 + bob), (17, 2 + bob), (16, 1 + bob)], 'W')  # yayıcı uç
    # yayılan dalgalar: ucun iki yanında ( ) yayları, karelerde büyür
    waves = {}
    r = 4 if step == 0 else 6
    for dy in range(-2, 3):
        dx = r - (1 if abs(dy) == 2 else 0)
        for sx in (-1, 1):
            y = 1 + bob + dy
            if y >= 0: waves[(16 + sx * dx, y)] = 'L'
    return compose(32, 32, px, waves)

# ---------- Küçük koşucu (minyon): küçük piyon, 12x12 (yürüme 2) ----------
def minion(step):
    px = {}
    for y in range(0, 4):                                          # dar, yüksek miğfer
        for x in range(2, 10):
            if ((x + 0.5 - 6) / 3.8) ** 2 + ((y + 0.5 - 4) / 3.6) ** 2 <= 1: px[(x, y)] = 'W'
    rect(px, 2, 3, 9, 3, 'S')
    rect(px, 3, 4, 8, 5, 'E')
    put(px, [(6, 4), (8, 4)], 'W')
    rect(px, 4, 6, 8, 8)
    rect(px, 8, 6, 10, 6, 'W')                                     # öne uzanan kol
    put(px, [(4, 6), (4, 7)], 'L')
    for lx in ((4, 7) if step == 0 else (5, 6)):
        rect(px, lx, 9, lx, 10, 'S')
    return compose(12, 12, px)

# ---------- Sürü: parazit kareleri, 10x10 (uçma 2) ----------
def swarm(step):
    px = {}
    rect(px, 2, 2, 7, 7)
    for p in [(2, 2), (7, 7)] if step == 0 else [(7, 2), (2, 7)]: px.pop(p, None)
    for y in range(2, 8):
        for x in range(2, 8):
            if (x, y) in px and (x * 3 + y * 5 + step * 2) % 4 == 0: px[(x, y)] = 'S'
    put(px, [(5, 4)], 'E')
    put(px, [(9, 1)] if step == 0 else [(0, 8)], 'L')                 # kopuk piksel
    return compose(10, 10, px)

GROUP3 = [
    ("Shielder", V(walk4(shielder(0), shielder(1), 23) + walk4(shielder_fb("down", 0), shielder_fb("down", 1), 23) + walk4(shielder_fb("up", 0), shielder_fb("up", 1), 23)), tags3([("walk", 4)], 150), 32),
    ("Prism", V(eyes3(lambda: [prism(i) for i in range(4)])), tags3([("spin", 4)], 150), 32),
    ("ColorWarden", V(walk4(warden(0), warden(1), 24) + walk4(warden_fb("down", 0), warden_fb("down", 1), 24) + walk4(warden_fb("up", 0), warden_fb("up", 1), 24)), tags3([("walk", 4)], 150), 32),
    ("Minion", V(walk4(minion(0), minion(1), 9) + walk4(minion_fb("down", 0), minion_fb("down", 1), 9) + walk4(minion_fb("up", 0), minion_fb("up", 1), 9)), tags3([("walk", 4)], 60), 12),
    ("Swarm", [swarm(i) for i in range(2)], [("fly", 0, 1, 80)], 10),
]

GROUP1 = [
    ("Runner", V([runner(i) for i in range(4)] + [runner_fb(v, i) for v in ("down", "up") for i in range(4)]), tags3([("walk", 4)], 120)),
    ("Shooter", V([shooter(k) for k in ('idle0', 'idle1', 'fire')]), [("idle", 0, 1, 400), ("fire", 2, 2, 100)]),
    ("Exploder", V(eyes3(lambda: walk4(exploder('walk0'), exploder('walk1'), 19) + [exploder(k) for k in ('swell0', 'swell1', 'swell2')])), tags3([("walk", 4), ("swell", 3)], 100)),
    ("Dasher", V([dasher(k) for k in ('idle0', 'idle1', 'dash')]), [("idle", 0, 1, 400), ("dash", 2, 2, 100)]),
    ("Miner", V(walk4(miner(0), miner(1), 18) + walk4(miner_fb("down", 0), miner_fb("down", 1), 18) + walk4(miner_fb("up", 0), miner_fb("up", 1), 18)), tags3([("walk", 4)], 125)),
]

def player_ref():
    """Ölçek için oyuncunun yan bekleme karesi (16x24 -> 24 kanvasın ortası)."""
    try:
        import player_gen
        body, scarf = player_gen.F[4]
        return shift({**body, **(scarf or {})}, 4, 0)
    except Exception:
        return {}

def main():
    args = sys.argv[1:]
    if '--write' in args:
        names = [a for a in args if a != '--write' and not a.endswith('.png')]
        guns = {"Shooter": shooter_gun(), "Orbiter": orbiter_gun()}
        for name, frames, tags in GROUP1 + GROUP2:
            if name in names:
                if name in guns:
                    write_aseprite(name, 24, 24, ["Body", "Gun"], [{"Body": f, "Gun": guns[name]} for f in frames], tags)
                else:
                    write_aseprite(name, 24, 24, ["Body"], [{"Body": f} for f in frames], tags)
        for name, frames, tags, size in GROUP3:
            if name in names:
                write_aseprite(name, size, size, ["Body"], [{"Body": f} for f in frames], tags)
    pngs = [a for a in args if a.endswith('.png')]
    if pngs:
        if '--g6' in args:
            ref = player_ref()
            sheets = []
            for name, fr, _ in GROUP1 + GROUP2:
                sheets.append((24, 24, [ref] + fr))
            for name, fr, _, sz in GROUP3:
                sheets.append((sz, sz, fr))
            preview(pngs[0], sheets, scale=3)
        elif '--g5' in args:
            pick = lambda n, G: next(fr for g in G for fr in [g[1]] if g[0] == n)
            ref = player_ref()
            row24 = [ref] + pick("Runner", GROUP1) + pick("Miner", GROUP1)
            row32 = [shift(ref, 4, 8)] + [f for g in GROUP3 if g[0] in ("Shielder", "ColorWarden") for f in g[1]]
            row12 = [f for g in GROUP3 if g[0] == "Minion" for f in g[1]]
            preview(pngs[0], [(24, 24, row24), (32, 32, row32), (12, 12, row12)], scale=4)
        elif '--g4' in args:
            def rot(px, deg):
                out = {}
                a = math.radians(deg)
                for (x, y), c in px.items():
                    dx, dy = x + 0.5 - 12, y + 0.5 - 12
                    out[(int(math.floor(12 + dx * math.cos(a) - dy * math.sin(a))), int(math.floor(12 + dx * math.sin(a) + dy * math.cos(a))))] = c
                return out
            row = []
            for deg in (0, -45, -135, 135, 45):
                row.append({**shooter('idle0'), **rot(shooter_gun(), deg)})
            for deg in (0, -60, 160, 60):
                row.append({**orbiter(0), **rot(orbiter_gun(), deg)})
            for deg in (0, -45, -90, 180, 135):
                row.append(rot(dasher('idle0' if deg else 'dash'), deg))
            preview(pngs[0], [(24, 24, row)], scale=5)
        elif '--g3' in args:
            big = [shift(player_ref(), 4, 8)] + [f for _, fr, _, sz in GROUP3 if sz == 32 for f in fr]
            preview(pngs[0], [(32, 32, big)] + [(sz, sz, fr) for _, fr, _, sz in GROUP3 if sz < 32], scale=5)
        else:
            group = GROUP2 if '--g2' in args else GROUP1
            frames = [player_ref()] + [f for _, fr, _ in group for f in fr]
            preview(pngs[0], [(24, 24, frames)], scale=5)
    print("ok")

if __name__ == "__main__":
    main()
