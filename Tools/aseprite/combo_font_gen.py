# Görev E - Bölüm 3: ComboFont.aseprite (Seçenek C: CRT Neon Segment, kalın arcade, beyaz/gri).
# Tuval: 64x16 (tek karakterler 12x16 merkezli; KOMBO/COMBO ~54x14 merkezli).
# Katman: Body. Kareler (13): x (1), digits (10: 0..9), kombo_tr (1), combo_en (1).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PAL, write_aseprite, png

W, H = 64, 16

# 5x7 kalın arcade blok şablonları -> 2x ölçekle 10x14 + 1px dış parlak/koyu kenar (12x16)
GLYPHS_5x7 = {
    'X': [
        "##.##",
        "##.##",
        ".###.",
        "..#..",
        ".###.",
        "##.##",
        "##.##",
    ],
    '0': [
        ".###.",
        "##.##",
        "##.##",
        "##.##",
        "##.##",
        "##.##",
        ".###.",
    ],
    '1': [
        "..##.",
        ".###.",
        "..##.",
        "..##.",
        "..##.",
        "..##.",
        ".####",
    ],
    '2': [
        ".###.",
        "##.##",
        "...##",
        "..##.",
        ".##..",
        "##...",
        "#####",
    ],
    '3': [
        "####.",
        "...##",
        "...##",
        ".###.",
        "...##",
        "...##",
        "####.",
    ],
    '4': [
        "##.##",
        "##.##",
        "##.##",
        "#####",
        "...##",
        "...##",
        "...##",
    ],
    '5': [
        "#####",
        "##...",
        "####.",
        "...##",
        "...##",
        "##.##",
        ".###.",
    ],
    '6': [
        ".###.",
        "##...",
        "####.",
        "##.##",
        "##.##",
        "##.##",
        ".###.",
    ],
    '7': [
        "#####",
        "...##",
        "..##.",
        "..##.",
        ".##..",
        ".##..",
        ".##..",
    ],
    '8': [
        ".###.",
        "##.##",
        "##.##",
        ".###.",
        "##.##",
        "##.##",
        ".###.",
    ],
    '9': [
        ".###.",
        "##.##",
        "##.##",
        ".####",
        "...##",
        "...##",
        ".###.",
    ],
    'K': [
        "##.##",
        "##.##",
        "####.",
        "###..",
        "####.",
        "##.##",
        "##.##",
    ],
    'O': [
        ".###.",
        "##.##",
        "##.##",
        "##.##",
        "##.##",
        "##.##",
        ".###.",
    ],
    'M': [
        "#...#",
        "##.##",
        "#####",
        "#.#.#",
        "#...#",
        "#...#",
        "#...#",
    ],
    'B': [
        "####.",
        "##.##",
        "##.##",
        "####.",
        "##.##",
        "##.##",
        "####.",
    ],
    'C': [
        ".####",
        "##...",
        "##...",
        "##...",
        "##...",
        "##...",
        ".####",
    ],
}


def render_crt_neon(mask_pts, ox, oy):
    """Seçenek C (CRT Neon Segment): iç dolgu L/S degrade + üst/dış parlak W neon kenar + dış O kontur."""
    # Önce maskeyi tuvale yerleştir
    filled = set()
    for x, y in mask_pts:
        px_x, px_y = ox + x, oy + y
        if 1 <= px_x < W - 1 and 1 <= px_y < H - 1:
            filled.add((px_x, px_y))

    px = {}
    if not filled:
        return px
    min_y = min(y for _, y in filled)
    max_y = max(y for _, y in filled)
    span_y = max(1, max_y - min_y)

    # 1. İç dolgu: CRT segment hissi (üst parlak L, alt gölgeli S, kenar pikselleri parlak W)
    for (x, y) in filled:
        is_border = any((x + dx, y + dy) not in filled for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_border:
            px[(x, y)] = 'W'
        else:
            t = (y - min_y) / span_y
            px[(x, y)] = 'L' if t < 0.55 else 'S'

    # 2. Dış 1px koyu kontur (mermiler ve parlak zemin üstünde net okunurluk)
    out = dict(px)
    for (x, y) in filled:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in filled and 0 <= q[0] < W and 0 <= q[1] < H:
                out[q] = 'O'
    return out


def glyph_mask_2x(ch):
    """5x7 -> 10x14 kalın arcade maskesi."""
    rows = GLYPHS_5x7[ch]
    pts = set()
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            if val == '#':
                for dy in range(2):
                    for dx in range(2):
                        pts.add((c * 2 + dx, r * 2 + dy))
    return pts, 10, 14


def word_mask(word):
    """5 harfli kelime (KOMBO / COMBO): her harf 9x12 civarı, 2px aralıkla ~54x12."""
    pts = set()
    cur_x = 0
    for ch in word:
        rows = GLYPHS_5x7[ch]
        for r, row in enumerate(rows):
            for c, val in enumerate(row):
                if val == '#':
                    # 2x yatay, 2x dikey (son satır hariç 12px'e sığacak şekilde 1..12)
                    y0 = (r * 12) // 7
                    y1 = ((r + 1) * 12) // 7
                    for yy in range(y0, max(y0 + 1, y1)):
                        pts.add((cur_x + c * 2, yy))
                        pts.add((cur_x + c * 2 + 1, yy))
        cur_x += 11  # 10px harf + 1px boşluk (konturlar temiz ayrılır)
    total_w = cur_x - 1
    return pts, total_w, 12


def build_combo_font():
    frames = []
    # 0: x
    pts, gw, gh = glyph_mask_2x('X')
    frames.append({"Body": render_crt_neon(pts, (W - gw) // 2, (H - gh) // 2)})
    # 1..10: digits 0..9
    for d in "0123456789":
        pts, gw, gh = glyph_mask_2x(d)
        frames.append({"Body": render_crt_neon(pts, (W - gw) // 2, (H - gh) // 2)})
    # 11: kombo_tr
    pts, gw, gh = word_mask("KOMBO")
    frames.append({"Body": render_crt_neon(pts, (W - gw) // 2, (H - gh) // 2)})
    # 12: combo_en
    pts, gw, gh = word_mask("COMBO")
    frames.append({"Body": render_crt_neon(pts, (W - gw) // 2, (H - gh) // 2)})

    tags = [
        ("x", 0, 0, 100),
        ("digits", 1, 10, 100),
        ("kombo_tr", 11, 11, 100),
        ("combo_en", 12, 12, 100),
    ]
    return frames, tags


def render_preview(out_path):
    frames, _ = build_combo_font()
    scale = 3
    pad = 6
    # Üstte X + 0..9 tek satırda (kırpılmış 16x16), altta KOMBO ve COMBO (beyaz + 4 dalga rengi örneği)
    img_w = pad + 11 * (16 * scale + pad)
    img_h = pad + (16 * scale + pad) * 3
    bg = (0x0B, 0x0B, 0x12)
    canvas = [[bg for _ in range(img_w)] for _ in range(img_h)]
    tints = [(255, 255, 255), (0xE4, 0x3B, 0x44), (0x3B, 0x7D, 0xDD), (0xF4, 0xC4, 0x30), (0x3F, 0xBF, 0x5F)]

    def blit(px, ox, oy, x_off=0, tint=(255, 255, 255)):
        for (x, y), c in px.items():
            r, g, b = PAL[c]
            if c != 'O':
                r = r * tint[0] // 255
                g = g * tint[1] // 255
                b = b * tint[2] // 255
            col = (r, g, b)
            for sy in range(scale):
                for sx in range(scale):
                    ix = ox + (x - x_off) * scale + sx
                    iy = oy + y * scale + sy
                    if 0 <= ix < img_w and 0 <= iy < img_h:
                        canvas[iy][ix] = col

    # Satır 1: X ve 0..9 (beyaz)
    for i in range(11):
        ox = pad + i * (16 * scale + pad)
        blit(frames[i]["Body"], ox, pad, x_off=24, tint=(255, 255, 255))

    # Satır 2: KOMBO (sarı) ve COMBO (mavi)
    oy2 = pad + (16 * scale + pad)
    blit(frames[11]["Body"], pad, oy2, x_off=0, tint=tints[3])
    blit(frames[12]["Body"], pad + 64 * scale + 24, oy2, x_off=0, tint=tints[2])

    # Satır 3: Örnek "X24" (kırmızı) ve "KOMBO" (yeşil)
    oy3 = pad + 2 * (16 * scale + pad)
    blit(frames[0]["Body"], pad, oy3, x_off=24, tint=tints[1])
    blit(frames[3]["Body"], pad + 14 * scale, oy3, x_off=24, tint=tints[1])
    blit(frames[5]["Body"], pad + 28 * scale, oy3, x_off=24, tint=tints[1])
    blit(frames[11]["Body"], pad + 52 * scale, oy3, x_off=0, tint=tints[4])

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    png(out_path, img_w, img_h, [b"".join(bytes(p) for p in r) for r in canvas])
    print("preview saved:", out_path)


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--preview":
        render_preview(sys.argv[2])
        return
    frames, tags = build_combo_font()
    write_aseprite("ComboFont", W, H, ["Body"], frames, tags)
    print(f"ok ComboFont: {W}x{H}, {len(frames)} frames, tags={[(t[0], t[2]-t[1]+1) for t in tags]}")


if __name__ == "__main__":
    main()
