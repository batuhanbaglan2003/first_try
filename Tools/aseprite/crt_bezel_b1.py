"""Oyundaki TV kasası dokusu (0.69, kullanıcı seçimi B1): task_m_tv_b2.py'nin B1 çizimi, oyun karesi ve örnek arayüz olmadan.
Ekran ağzı saydam bırakılır (oyunda ağzın içini CrtEffect kendi hesaplar). Çıktı: Assets/Resources/CrtBezelB1.png (640x360 RGBA).
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(__file__))
import task_m_tv_b2 as b2  # noqa: E402

KEY = (255, 0, 255)


def png_rgba(path, w, h, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    W, H, SCW, SCH = b2.W, b2.H, b2.SCW, b2.SCH
    scr = [[KEY] * SCW for _ in range(SCH)]
    # Ağız şekli oyundakiyle aynı hesaptan (bombeli kesim)
    flat = [[(0, 0, 0)] * 64 for _ in range(36)]
    curved = b2.curved(flat, 64, 36, SCW, SCH, b2.fit_scale())
    mask = b2.build_screen_mask(curved)
    scr = [[KEY if mask[y][x] else None for x in range(SCW)] for y in range(SCH)]
    b2.draw_sample_hud = lambda img: None  # arayüz oyunda kendi yerinde
    img = b2.render_variant(scr, mask, b2.PAL_B1, False)
    rows = []
    for row in img:
        line = []
        for (r, g, b) in row:
            screen = r > g + 30 and b > g + 30  # anahtar renk (gölge ve cam parıltısıyla karışmış hâli dahil)
            line += [0, 0, 0, 0] if screen else [r, g, b, 255]
        rows.append(line)
    out = os.path.join(b2.ROOT, "Assets", "Resources", "CrtBezelB1.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    png_rgba(out, W, H, rows)
    print("OK", out, W, H)


if __name__ == "__main__":
    main()
