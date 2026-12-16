# Menü panelleri (GDD 0.39+): koyu konsol CRT monitör kasası, taramalı ekran zemini ve taramalı OSD düğmeler.
# Beyaz/gri/füme; oyunun dört rengi yok. Kasa ve düğmeler 9 dilimli (kenarlar sabit, orta uzar), ekran zemini döşenir.
# Kullanım: python ui_gen.py [önizleme.png]
import sys
from common import write_aseprite, png, PAL

PAL.update({
    'p': (0x5A, 0x60, 0x76),  # kasa parlak kenar
    'q': (0x3A, 0x3F, 0x52),  # kasa koyu füme gövde
    'r': (0x2A, 0x2E, 0x3D),  # kasa gölge / oluk
    's': (0x1B, 0x1E, 0x2A),  # derin ekran çevresi / gölge
    't': (0x0E, 0x10, 0x18),  # koyu ekran zemini
    'u': (0x14, 0x17, 0x22),  # ekran tarama çizgisi
    'v': (0x78, 0x7F, 0x96),  # metalik düğme parıltısı
})

# Kasa: ekran kenara 6 (altta 12) piksel uzak. 9 dilim kenarları (sol, alt, sağ, üst) = (30, 13, 30, 7). Orta saydam.
BW, BH = 80, 40
FT, FB = 6, 12
BL, BB, BR, BT = 30, 13, 30, 7


def bezel():
    px = {}
    sx0, sy0, sx1, sy1 = 6, FT, BW - 7, BH - FB - 1
    for y in range(BH):
        for x in range(BW):
            if sx0 <= x <= sx1 and sy0 <= y <= sy1:
                continue  # ekran: saydam
            c = 'q'
            if x == 0 or y == 0 or x == BW - 1 or y == BH - 1: c = 'O'
            elif y == 1 or x == 1: c = 'p'
            elif y == 2 and 2 <= x <= BW - 3: c = 'p' if x % 2 == 0 else 'q'
            elif y == BH - 2 or x == BW - 2: c = 's'
            elif y == BH - 3 or x == BW - 3: c = 'r'
            if sx0 - 2 <= x <= sx1 + 2 and sy0 - 2 <= y <= sy1 + 2:
                if x == sx0 - 2 or y == sy0 - 2: c = 'r'
                elif x == sx1 + 2 or y == sy1 + 2: c = 'p'
            if sx0 - 1 <= x <= sx1 + 1 and sy0 - 1 <= y <= sy1 + 1:
                c = 's'
            px[(x, y)] = c
    for (x, y) in ((0, 0), (BW - 1, 0), (0, BH - 1), (BW - 1, BH - 1)):
        del px[(x, y)]
    for (x, y) in ((1, 1), (BW - 2, 1), (1, BH - 2), (BW - 2, BH - 2)):
        px[(x, y)] = 'O'
    for (x, y) in ((sx0, sy0), (sx1, sy0), (sx0, sy1), (sx1, sy1)):
        px[(x, y)] = 's'
    # ekranla alt kontrol bandı arasında ince oluk
    for x in range(3, BW - 3):
        px[(x, BH - 10)] = 's'
        px[(x, BH - 9)] = 'p' if x in (3, BW - 4) else 'r'
    # alt sol: 3 kabartmalı fiziksel düğme
    by = BH - 7
    for i in range(3):
        bx = 5 + i * 7
        for x in range(bx, bx + 5):
            px[(x, by - 1)] = 's'
            px[(x, by)] = 'v'
            px[(x, by + 1)] = 'p'
            px[(x, by + 2)] = 'O'
        px[(bx, by)] = 'L'
    # alt sağ: hoparlör ızgarası + parlayan beyaz güç ışığı
    for i in range(5):
        gx = BW - 28 + i * 3
        px[(gx, by)] = 'O'; px[(gx, by + 1)] = 's'; px[(gx, by + 2)] = 'O'
        px[(gx + 1, by + 1)] = 'p'
    for x in range(BW - 11, BW - 5):
        px[(x, by - 1)] = 's'; px[(x, by + 2)] = 'p'
    for x in range(BW - 10, BW - 6):
        px[(x, by)] = 'W'; px[(x, by + 1)] = 'L'
    px[(BW - 10, by)] = 'W'; px[(BW - 7, by + 1)] = 'v'
    return px


SS = 32


def screen():
    """32x32 döşeme: koyu ekran, iki satırda bir tarama çizgisi."""
    return {(x, y): ('u' if y % 2 == 1 else 't') for y in range(SS) for x in range(SS)}


# Düğme: 16x12, kenarlar 3
UW, UH = 16, 12


def button(state):
    """normal: taramalı koyu kutu + metalik üst kenar; on: parlak beyaz şerit; down: basılı açık gri."""
    px = {}
    for y in range(UH):
        for x in range(UW):
            edge = x == 0 or y == 0 or x == UW - 1 or y == UH - 1
            if state == 'normal':
                if edge: c = 'v' if (y == 0 or x == 0) else 'r'
                elif y == 1: c = 'q'
                elif y == UH - 2: c = 's'
                else: c = 'u' if y % 2 == 1 else 'r'
            elif state == 'on':
                if edge: c = 'W' if (y == 0 or x == 0) else 'L'
                elif y == UH - 2: c = 'L'
                else: c = 'W'
            else:
                if edge: c = 'r' if (y == 0 or x == 0) else 'v'
                elif y == 1: c = 'S'
                else: c = 'L'
            px[(x, y)] = c
    for (x, y) in ((0, 0), (UW - 1, 0), (0, UH - 1), (UW - 1, UH - 1)):
        del px[(x, y)]
    return px


def main():
    write_aseprite("UiBezel", BW, BH, ["Body"], [{"Body": bezel()}], [("idle", 0, 0, 100)])
    write_aseprite("UiScreen", SS, SS, ["Body"], [{"Body": screen()}], [("idle", 0, 0, 100)])
    write_aseprite("UiButton", UW, UH, ["Body"], [{"Body": button(s)} for s in ("normal", "on", "down")],
                   [("normal", 0, 0, 100), ("on", 1, 1, 100), ("down", 2, 2, 100)])
    pngs = [a for a in sys.argv[1:] if a.endswith('.png')]
    if pngs:
        W, H, sc = 240, 150, 3
        img = [[(0x0B, 0x0B, 0x12)] * W for _ in range(H)]
        ox, oy, pw, ph = 20, 14, 200, 120
        scr = screen()
        for y in range(ph):
            for x in range(pw): img[oy + y][ox + x] = PAL[scr[(x % SS, y % SS)]]
        bz = bezel()
        fw, fh = pw + 12, ph + 18
        def src(i, n, a, b, s):
            return i if i < a else s - (n - i) if i >= n - b else a + (i - a) % (s - a - b)
        for y in range(fh):
            for x in range(fw):
                c = bz.get((src(x, fw, BL, BR, BW), src(y, fh, BT, BB, BH)))
                if c: img[oy - 6 + y][ox - 6 + x] = PAL[c]
        for i, st in enumerate(("on", "normal", "down")):
            b = button(st); bw, bh = 120, 16
            for y in range(bh):
                for x in range(bw):
                    c = b.get((src(x, bw, 3, 3, UW), src(y, bh, 3, 3, UH)))
                    if c: img[oy + 24 + i * 24 + y][ox + 40 + x] = PAL[c]
        rows = []
        for y in range(H * sc):
            r = []
            for x in range(W * sc): r.extend(img[y // sc][x // sc])
            rows.append(r)
        png(pngs[0], W * sc, H * sc, rows)


if __name__ == "__main__":
    main()
