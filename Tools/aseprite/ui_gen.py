# Menü panelleri (GDD 0.39): eski CRT monitör kasası, taramalı ekran zemini ve ekran üstü (OSD) düğmeler.
# Beyaz/gri; oyunun dört rengi yok. Kasa ve düğmeler 9 dilimli (kenarlar sabit, orta uzar), ekran zemini döşenir.
# Kullanım: python ui_gen.py [önizleme.png]
import sys
from common import write_aseprite, png, PAL

PAL.update({
    'a': (0xBE, 0xC0, 0xC8),  # kasa parlak kenar
    'b': (0x9A, 0x9C, 0xA6),  # kasa plastiği
    'c': (0x72, 0x74, 0x80),  # kasa gölge kenar
    'd': (0x50, 0x52, 0x5C),  # ekran çevresi
    'k': (0x10, 0x12, 0x1A),  # ekran
    'm': (0x16, 0x19, 0x24),  # ekran tarama çizgisi
    'n': (0x26, 0x29, 0x36),  # düğme zemini
})

# Kasa: ekran kenara 6 (altta 12) piksel uzak. 9 dilim kenarları (sol, alt, sağ, üst) = (30, 13, 30, 7):
# ekranın yuvarlak köşe pikselleri köşe dilimlerinde kalsın diye bir fazla. Orta saydam.
BW, BH = 80, 40
FT, FB = 6, 12
BL, BB, BR, BT = 30, 13, 30, 7


def bezel():
    px = {}
    sx0, sy0, sx1, sy1 = 6, FT, BW - 7, BH - FB - 1  # ekran çevresi (d) çizgisi bu kutunun bir dışında
    for y in range(BH):
        for x in range(BW):
            if sx0 <= x <= sx1 and sy0 <= y <= sy1:
                continue  # ekran: saydam
            c = 'b'
            if x == 0 or y == 0 or x == BW - 1 or y == BH - 1: c = 'O'
            elif y == 1 or x == 1: c = 'a'
            elif y == BH - 2 or x == BW - 2: c = 'c'
            if sx0 - 1 <= x <= sx1 + 1 and sy0 - 1 <= y <= sy1 + 1: c = 'd'
            px[(x, y)] = c
    for (x, y) in ((0, 0), (BW - 1, 0), (0, BH - 1), (BW - 1, BH - 1)):
        del px[(x, y)]  # yuvarlak dış köşe
    for (x, y) in ((1, 1), (BW - 2, 1), (1, BH - 2), (BW - 2, BH - 2)):
        px[(x, y)] = 'O'
    for (x, y) in ((sx0, sy0), (sx1, sy0), (sx0, sy1), (sx1, sy1)):
        px[(x, y)] = 'd'  # ekranın köşeleri de yuvarlak
    # alt bant: solda üç küçük düğme, sağda hoparlör delikleri ve beyaz güç ışığı
    by = BH - 8
    for i in range(3):
        for x in range(5 + i * 7, 9 + i * 7):
            px[(x, by)] = 'c'; px[(x, by + 1)] = 'c'; px[(x, by + 2)] = 'd'
    for i in range(4):
        px[(BW - 26 + i * 3, by + 1)] = 'd'; px[(BW - 26 + i * 3, by + 2)] = 'd'
    for x in range(BW - 10, BW - 7):
        px[(x, by)] = 'W'; px[(x, by + 1)] = 'L'
    return px


SS = 32


def screen():
    """32x32 döşeme: koyu ekran, iki satırda bir tarama çizgisi (küçük döşeme büyük panelde çok fazla parça yapar)."""
    return {(x, y): ('m' if y % 2 == 1 else 'k') for y in range(SS) for x in range(SS)}


# Düğme: 16x12, kenarlar 3
UW, UH = 16, 12


def button(state):
    """normal: koyu zemin ince gri çerçeve; on: beyaz şerit (fare üstünde); down: basılı açık gri."""
    fill, rim, top = {'normal': ('n', 'S', 'h'), 'on': ('W', 'L', 'W'), 'down': ('L', 'S', 'L')}[state]
    px = {}
    for y in range(UH):
        for x in range(UW):
            edge = x == 0 or y == 0 or x == UW - 1 or y == UH - 1
            c = rim if edge else fill
            if not edge and y == 1 and state == 'normal': c = top
            if state == 'on' and not edge and y == UH - 2: c = 'L'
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
    if pngs:  # önizleme: kasa 200x120'ye 9 dilimli uzatılmış, içinde döşeli ekran ve üç düğme
        W, H, sc = 240, 150, 3
        img = [[(0x0B, 0x0B, 0x12)] * W for _ in range(H)]
        ox, oy, pw, ph = 20, 14, 200, 120
        scr = screen()
        for y in range(ph):
            for x in range(pw): img[oy + y][ox + x] = PAL[scr[(x % SS, y % SS)]]
        bz = bezel()
        fw, fh = pw + 12, ph + 18
        def src(i, n, a, b, s):  # 9 dilim eşlemesi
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
