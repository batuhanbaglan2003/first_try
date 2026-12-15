# Arena duvar ve zemini (GDD 0.40, "A1": atari + CRT). Gri tonlu çizilir; oyunda dalga rengiyle boyanır.
# - WallBlock 24x24: iç blok. Dışta parlak hat, bir içte renk hattı, içeride ince ikinci hat, koyu dolgu, yuvarlak köşe.
#   9 dilim kenarları 8: her boyutta keskin.
# - WallFace 24x6: bloğun ön yüzü (3/4 bakış), yukarıdan aşağı koyulaşır, altta ince hat. Yatayda 9 dilim (kenar 4).
# - WallFrame 48x48: çevre duvarı (bir karo kalınlığında halka, ortası saydam). İç kenarda üç hat; üst kenarda ön yüz.
#   9 dilim kenarları 16 (bir karo).
# - FloorA / FloorB 16x16: sakin koyu zemin, karo köşelerinde sönük artı. İkisi 32 px'lik dama yapar.
# Kullanım: python arena_gen.py [önizleme.png]
import sys, math
from common import write_aseprite, png, PAL

GRAYS = {  # karakter -> gri seviye (oyunda renk ile çarpılır)
    '1': 255, '2': 200, '3': 150, '4': 110, '5': 80, '6': 60, '7': 44, '8': 30,
}
for k, v in GRAYS.items(): PAL[k] = (v, v, v)
PAL.update({'f': (0x13, 0x15, 0x21), 'g': (0x16, 0x18, 0x26), 'x': (0x2A, 0x2F, 0x46)})


def rounded_dist(x, y, w, h, r):
    """(x,y) pikselinin dikdörtgen kenarına uzaklığı; köşelerde r yarıçaplı yuvarlak."""
    cx, cy = x + 0.5, y + 0.5
    dx = min(cx, w - cx); dy = min(cy, h - cy)
    if dx < r and dy < r:
        return r - math.hypot(r - dx, r - dy)
    return min(dx, dy)


def line_char(d, lines):
    for lo, hi, ch in lines:
        if lo <= d < hi: return ch
    return None


BLOCK_LINES = [(0, 1.5, '1'), (1.5, 2.7, '3'), (4.4, 5.4, '4')]


def wall_block():
    S = 24; px = {}
    for y in range(S):
        for x in range(S):
            d = rounded_dist(x, y, S, S, 4)
            if d < 0: continue
            px[(x, y)] = line_char(d, BLOCK_LINES) or '8'
    return px


def wall_face():
    W, H = 24, 6; px = {}
    for y in range(H):
        for x in range(W):
            if (x in (0, W - 1)) and y == H - 1: continue          # alt köşeler yumuşak
            c = '3' if y == H - 1 else ('5' if y < 2 else '6')
            if x in (0, W - 1): c = '5'
            px[(x, y)] = c
    return px


FRAME_LINES = [(0, 1.5, '1'), (1.5, 2.7, '3'), (4.4, 5.4, '4'), (7.4, 8.4, '5')]
FACE_H = 6


def wall_frame():
    """48x48, kenarlar 16. Halkanın ortaya bakan kenarı çizgili; üst kenarın altında ortaya bakan ön yüz (FACE_H)."""
    S, B = 48, 16; px = {}
    ix0, iy0, ix1, iy1 = B, B, S - B, S - B          # iç boşluk (saydam)
    lx0, ly0, lx1, ly1 = ix0, iy0 - FACE_H, ix1, iy1  # çizgilerin dayandığı kutu: üstte ön yüz kadar yukarıda
    for y in range(S):
        for x in range(S):
            if ix0 <= x < ix1 and iy0 <= y < iy1: continue
            if ix0 <= x < ix1 and ly0 <= y < iy0:      # ön yüz
                k = iy0 - y
                px[(x, y)] = '3' if k == 1 else ('5' if k >= FACE_H - 1 else '6')
                continue
            cx, cy = x + 0.5, y + 0.5
            ddx = max(lx0 - cx, cx - lx1, 0); ddy = max(ly0 - cy, cy - ly1, 0)
            d = math.hypot(ddx, ddy)
            px[(x, y)] = line_char(d, FRAME_LINES) or '8'
    return px


def floor(tone):
    base = 'f' if tone == 0 else 'g'
    px = {(x, y): base for y in range(16) for x in range(16)}
    for (x, y) in ((0, 0), (1, 0), (15, 0), (0, 1), (0, 15)):
        px[(x, y)] = 'x'
    return px


def main():
    write_aseprite("WallBlock", 24, 24, ["Body"], [{"Body": wall_block()}], [("idle", 0, 0, 100)])
    write_aseprite("WallFace", 24, 6, ["Body"], [{"Body": wall_face()}], [("idle", 0, 0, 100)])
    write_aseprite("WallFrame", 48, 48, ["Body"], [{"Body": wall_frame()}], [("idle", 0, 0, 100)])
    write_aseprite("FloorA", 16, 16, ["Body"], [{"Body": floor(0)}], [("idle", 0, 0, 100)])
    write_aseprite("FloorB", 16, 16, ["Body"], [{"Body": floor(1)}], [("idle", 0, 0, 100)])
    pngs = [a for a in sys.argv[1:] if a.endswith('.png')]
    if pngs:
        parts = [(wall_block(), 24, 24), (wall_face(), 24, 6), (wall_frame(), 48, 48), (floor(0), 16, 16), (floor(1), 16, 16)]
        sc, gap = 6, 4
        Wd = sum(w for _, w, _ in parts) + gap * (len(parts) + 1); Hd = 48 + 2 * gap
        img = [[(0x30, 0x10, 0x30)] * Wd for _ in range(Hd)]
        ox = gap
        for px, w, h in parts:
            for (x, y), c in px.items():
                g = PAL[c]
                tint = (0.36, 0.62, 1.0) if c in GRAYS else (1, 1, 1)
                img[gap + y][ox + x] = tuple(int(g[i] * tint[i]) for i in range(3))
            ox += w + gap
        rows = []
        for y in range(Hd * sc):
            r = []
            for x in range(Wd * sc): r.extend(img[y // sc][x // sc])
            rows.append(r)
        png(pngs[0], Wd * sc, Hd * sc, rows)


if __name__ == "__main__":
    main()
