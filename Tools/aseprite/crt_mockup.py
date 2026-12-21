"""CRT ekran taslakları (0.69): TV'siz ve iki TV'li düzen. Girdi: Unity'den alınmış düz bir oyun karesi (PNG, RGB).
Kullanım: python crt_mockup.py <kare.png> <çıktı.png>
"""
import ast
import math
import os
import re
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(__file__))
from common import png  # noqa: E402

# Küçük piksel yazı tipi (task_l_bullets.py'deki FONT)
_src = open(os.path.join(os.path.dirname(__file__), "task_l_bullets.py"), encoding="utf-8").read()
FONT = ast.literal_eval(re.search(r"FONT = (\{.*?\n\})", _src, re.S).group(1))


def read_png(path):
    data = open(path, "rb").read()
    pos, idat, w, h, ct = 8, b"", 0, 0, 2
    while pos < len(data):
        ln, = struct.unpack(">I", data[pos:pos + 4]); t = data[pos + 4:pos + 8]; d = data[pos + 8:pos + 8 + ln]
        if t == b"IHDR": w, h, _, ct = struct.unpack(">IIBB", d[:10])
        if t == b"IDAT": idat += d
        pos += 12 + ln
    bpp = 3 if ct == 2 else 4
    raw = zlib.decompress(idat); stride = w * bpp
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(h):
        f = raw[i]; line = bytearray(raw[i + 1:i + 1 + stride]); i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0; b = prev[x]; c = prev[x - bpp] if x >= bpp else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append([tuple(line[x * bpp:x * bpp + 3]) for x in range(w)]); prev = line
    rows.reverse() if False else None
    return w, h, rows


INT = 0.3
amount = 1.6 * max(abs(INT * 100), 1); theta = math.radians(min(160, amount)); sigma = 2 * math.tan(theta / 2)


def distort(u, v, scale):
    u = (u - 0.5) / scale + 0.5; v = (v - 0.5) / scale + 0.5
    rx, ry = u - 0.5, v - 0.5; ru = math.hypot(rx, ry)
    k = math.tan(ru * theta) / (ru * sigma + 1e-5)
    return u + rx * (k - 1), v + ry * (k - 1)


def fit_scale():
    lo, hi = 1.0, 2.0
    for _ in range(30):
        m = (lo + hi) / 2
        if max(distort(1, 0.5, m)[0], distort(0.5, 1, m)[1]) > 1: lo = m
        else: hi = m
    return hi


def curved(src, sw, sh, w, h, scale, bright=1.15):
    """w x h ekran: bombeli görüntü; görüntü dışı None (maske)."""
    out = []
    for y in range(h):
        row = []
        for x in range(w):
            u, v = distort((x + 0.5) / w, (y + 0.5) / h, scale)
            if not (0 <= u < 1 and 0 <= v < 1): row.append(None); continue
            r, g, b = src[int(v * sh)][int(u * sw)]
            # renk: biraz daha parlak ve doygun; çok hafif tarama çizgisi
            l = (r + g + b) / 3
            r, g, b = [min(255, int((l + (c - l) * 1.2) * bright + 8)) for c in (r, g, b)]
            if y % 2: r, g, b = int(r * 0.93), int(g * 0.93), int(b * 0.93)
            row.append((r, g, b))
        out.append(row)
    return out


def canvas(w, h, c):
    return [[c] * w for _ in range(h)]


def blit(dst, img, ox, oy, fill=(0, 0, 0)):
    for y, row in enumerate(img):
        for x, c in enumerate(row):
            dst[oy + y][ox + x] = fill if c is None else c


def rect(dst, x0, y0, w, h, c):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if 0 <= y < len(dst) and 0 <= x < len(dst[0]): dst[y][x] = c


def rrect(dst, x0, y0, w, h, r, c):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            dx = max(x0 + r - x, 0, x - (x0 + w - 1 - r)); dy = max(y0 + r - y, 0, y - (y0 + h - 1 - r))
            if dx * dx + dy * dy <= r * r: dst[y][x] = c


def text(dst, s, x, y, c, k=2):
    for ch in s.upper():
        g = FONT.get(ch)
        if g:
            for gy, line in enumerate(g):
                for gx, bit in enumerate(line):
                    if bit == "1": rect(dst, x + gx * k, y + gy * k, k, k, c)
        x += (len(g[0]) + 1) * k if g else 3 * k


RED, BLUE, YEL, GRN = (255, 77, 94), (77, 166, 255), (255, 216, 77), (92, 224, 122)
PLASTIC, PLASTIC_HI, PLASTIC_LO = (38, 36, 44), (62, 60, 70), (22, 21, 26)
WHITE, GREY = (242, 242, 242), (138, 143, 168)


def heart_bar(dst, x, y, frac=0.7):
    rect(dst, x, y + 2, 4, 4, RED); rect(dst, x + 6, y + 2, 4, 4, RED); rect(dst, x + 1, y + 5, 8, 4, RED); rect(dst, x + 3, y + 9, 4, 2, RED)
    rect(dst, x + 16, y + 2, 120, 9, PLASTIC_LO); rect(dst, x + 17, y + 3, int(118 * frac), 7, WHITE)


def wallet(dst, x, y, gap=58):
    for i, (c, n) in enumerate(((RED, "124"), (BLUE, "117"), (YEL, "119"), (GRN, "116"))):
        rect(dst, x + i * gap, y, 8, 8, c); text(dst, n, x + i * gap + 12, y - 1, c, 2)


def cards(dst, x, y, vertical=False):
    for i in range(3):
        cx, cy = (x, y + i * 34) if vertical else (x + i * 30, y)
        sel = i == 0
        rect(dst, cx, cy, 26, 30, WHITE if sel else GREY); rect(dst, cx + 2, cy + 2, 22, 26, PLASTIC_LO)
        rect(dst, cx + 8, cy + 10, 10, 10, RED if sel else GREY)


def knob(dst, x, y, r=9):
    rrect(dst, x - r, y - r, 2 * r, 2 * r, r, PLASTIC_LO); rrect(dst, x - r + 2, y - r + 2, 2 * r - 4, 2 * r - 4, r - 2, PLASTIC_HI)
    rect(dst, x - 1, y - r + 3, 2, r - 2, WHITE)


def main(src_path, out_path):
    sw, sh, src = read_png(src_path)
    src.reverse()  # Unity ReadPixels alttan yukarı; PNG üstten aşağı. EncodeToPNG zaten düz verir, bu yüzden geri al:
    src.reverse()
    W, H = 640, 360
    panels = []

    # 1) TV'siz: bombe görüntüyü kenara kadar doldurur, siyah yalnızca yuvarlak köşelerde
    p1 = canvas(W, H, (0, 0, 0))
    blit(p1, curved(src, sw, sh, W, H, fit_scale()), 0, 0)
    panels.append(("1 TV'SIZ: KENARA KADAR, SIYAH YALNIZCA KOSELERDE", p1))

    # 2) TV'li, alt panel: ekran kasaya oturur, arayüz kasanın alt şeridinde (LED panel gibi)
    p2 = canvas(W, H, PLASTIC)
    rect(p2, 0, 0, W, 3, PLASTIC_HI)
    sx, sy, scw, sch = 22, 16, W - 44, H - 16 - 70
    rrect(p2, sx - 3, sy - 3, scw + 6, sch + 6, 18, PLASTIC_LO)
    scr = curved(src, sw, sh, scw, sch, fit_scale())
    for y, row in enumerate(scr):
        for x, c in enumerate(row):
            if c is not None: p2[sy + y][sx + x] = c
    rect(p2, 24, H - 50, W - 48, 34, PLASTIC_LO)
    heart_bar(p2, 34, H - 40)
    wallet(p2, 210, H - 38, 52)
    cards(p2, 520, H - 56)
    text(p2, "DORT TUP", W // 2 - 30, H - 12, GREY, 1)
    panels.append(("2 TV'LI: ARAYUZ KASANIN ALT PANELINDE", p2))

    # 3) TV'li, yan panel: eski TV gibi sağda kontrol paneli; arayüz orada dikey
    p3 = canvas(W, H, PLASTIC)
    rect(p3, 0, 0, W, 3, PLASTIC_HI)
    sx, sy, scw, sch = 18, 18, W - 18 - 120, H - 36
    rrect(p3, sx - 3, sy - 3, scw + 6, sch + 6, 18, PLASTIC_LO)
    scr = curved(src, sw, sh, scw, sch, fit_scale())
    for y, row in enumerate(scr):
        for x, c in enumerate(row):
            if c is not None: p3[sy + y][sx + x] = c
    px = W - 108
    rect(p3, px, 22, 96, H - 44, PLASTIC_LO)
    heart_bar(p3, px + 4, 30, 0.7)  # dar: bar kısa görünür
    rect(p3, px + 20, 32, 80, 9, PLASTIC_LO); rect(p3, px + 21, 33, 52, 7, WHITE)
    for i, (c, n) in enumerate(((RED, "124"), (BLUE, "117"), (YEL, "119"), (GRN, "116"))):
        rect(p3, px + 8, 60 + i * 18, 8, 8, c); text(p3, n, px + 22, 59 + i * 18, c, 2)
    cards(p3, px + 34, 140, vertical=True)
    knob(p3, px + 24, H - 52); knob(p3, px + 72, H - 52)
    panels.append(("3 TV'LI: SAGDA KONTROL PANELI, ARAYUZ DIKEY", p3))

    # Sayfa: üç panel alt alta, başlıklarıyla
    PAD, TITLE = 16, 22
    OW = W + PAD * 2; OH = PAD + len(panels) * (TITLE + H + PAD)
    page = canvas(OW, OH, (20, 22, 31))
    y = PAD
    for title, p in panels:
        text(page, title, PAD, y, WHITE, 2)
        blit(page, p, PAD, y + TITLE)
        y += TITLE + H + PAD
    png(out_path, OW, OH, [[v for c in row for v in c] for row in page])
    print("OK", out_path, OW, OH)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
