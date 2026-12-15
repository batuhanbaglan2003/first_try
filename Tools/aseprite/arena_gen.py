# Arena duvar ve zemini (GDD 0.40+, "CRT Çip"): bozuk konsol + CRT ekran estetiği.
# Gri tonlu çizilir; oyunda dalga rengiyle boyanır.
# - WallBlock 24x24: 45° pahlı kartuş/çip bloğu, kenar pin ışıkları, içte ince CRT tarama çizgileri. 9 dilim kenarları 8.
# - WallFace 24x6: bloğun ön yüzü (3/4 bakış), soğutma ızgaralı ve altta parlak neon hat. Yatayda 9 dilim (kenar 4).
# - WallFrame 48x48: çevre duvarı (bir karo kalınlığında halka, ortası saydam). İç kenarda çip çerçevesi, üstte ızgaralı ön yüz. 9 dilim kenarları 16.
# - FloorA / FloorB 16x16: sakin koyu zemin, köşelerde sönük artı ve B'de mikro-nokta. İkisi 32 px'lik dama yapar.
# Kullanım: python arena_gen.py [önizleme.png]
import sys, math
from common import write_aseprite, png, PAL

GRAYS = {  # karakter -> gri seviye (oyunda dalga rengi ile çarpılır)
    '1': 255, '2': 210, '3': 160, '4': 115, '5': 82, '6': 60, '7': 42, '8': 28, '9': 18,
}
for k, v in GRAYS.items(): PAL[k] = (v, v, v)
PAL.update({'f': (0x13, 0x15, 0x22), 'g': (0x16, 0x19, 0x28), 'x': (0x26, 0x2B, 0x42)})


def wall_block():
    S = 24; px = {}
    for y in range(S):
        for x in range(S):
            dx = min(x, S - 1 - x); dy = min(y, S - 1 - y)
            if dx + dy < 2: continue                  # 45° pahlı köşe
            m = min(dx, dy)
            if m == 0 or dx + dy == 2: c = '1'        # parlak dış neon hat
            elif m == 1 or dx + dy == 3: c = '3'      # yumuşak renk hattı
            elif m == 2: c = '8'                      # koyu oluk
            elif m == 3: c = '4'                      # iç neon hat
            elif m == 4: c = '7'                      # iç çerçeve gölgesi
            else:
                c = '9' if y % 2 == 0 else '8'        # ince CRT tarama çizgileri
            px[(x, y)] = c
    # Kenarlarda küçük parlak çip pin çentikleri
    for p in (7, 16):
        px[(p, 2)] = '2'; px[(p, 21)] = '2'
        px[(2, p)] = '2'; px[(21, p)] = '2'
    return px


def wall_face():
    W, H = 24, 6; px = {}
    for y in range(H):
        for x in range(W):
            if (x in (0, W - 1)) and y == H - 1: continue
            if y == H - 1: c = '3'
            elif y in (2, 3) and x % 3 == 1 and 2 <= x <= W - 3: c = '9'  # soğutma ızgarası
            else: c = '5' if y < 2 else '6'
            px[(x, y)] = c
    return px


FRAME_LINES = [(0, 1.4, '1'), (1.4, 2.5, '3'), (2.5, 3.6, '8'), (3.6, 4.7, '4'), (4.7, 5.8, '7')]
FACE_H = 6


def line_char(d, lines):
    for lo, hi, ch in lines:
        if lo <= d < hi: return ch
    return None


def wall_frame():
    """48x48, kenarlar 16. Halkanın ortaya bakan kenarı çip çerçeveli; üst kenarın altında soğutma ızgaralı ön yüz."""
    S, B = 48, 16; px = {}
    ix0, iy0, ix1, iy1 = B, B, S - B, S - B
    lx0, ly0, lx1, ly1 = ix0, iy0 - FACE_H, ix1, iy1
    for y in range(S):
        for x in range(S):
            if ix0 <= x < ix1 and iy0 <= y < iy1: continue
            if ix0 <= x < ix1 and ly0 <= y < iy0:      # üst ön yüz (soğutma ızgaralı)
                k = iy0 - y
                if k == 1: px[(x, y)] = '3'
                elif k in (3, 4) and x % 3 == 1: px[(x, y)] = '9'
                else: px[(x, y)] = '5' if k >= FACE_H - 1 else '6'
                continue
            cx, cy = x + 0.5, y + 0.5
            ddx = max(lx0 - cx, cx - lx1, 0); ddy = max(ly0 - cy, cy - ly1, 0)
            d = math.hypot(ddx, ddy)
            c = line_char(d, FRAME_LINES)
            if c is None:
                c = '9' if y % 2 == 0 else '8'
            px[(x, y)] = c
    return px


def floor(tone):
    base = 'f' if tone == 0 else 'g'
    px = {(x, y): base for y in range(16) for x in range(16)}
    for (x, y) in ((0, 0), (1, 0), (15, 0), (0, 1), (0, 15)):
        px[(x, y)] = 'x'
    if tone == 1:
        px[(8, 8)] = 'x'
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
        img = [[(0x0B, 0x0B, 0x12)] * Wd for _ in range(Hd)]
        ox = gap
        for px, w, h in parts:
            for (x, y), c in px.items():
                g = PAL[c]
                tint = (0.23, 0.49, 0.87) if c in GRAYS else (1, 1, 1)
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
