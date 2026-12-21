# Görev L: 11 Silah Mermisi (büyük ve ayırt edilir) + kontrol sayfası.
#
# Kullanım:
#   python Tools/aseprite/task_l_bullets.py              # 11 .aseprite + docs/mockups/L/mermiler.png
#   python Tools/aseprite/task_l_bullets.py --sheet-only # sadece docs/mockups/L/mermiler.png
#   python Tools/aseprite/task_l_bullets.py --check      # sadece doğrulama (dosya yazmaz)
#   python Tools/aseprite/task_l_bullets.py --only BulletSingle BulletRocket
#
# Not: Yalnızca BULLETS listesindeki 11 dosyayı yazar; Hit*, BeamLaser veya başka hiçbir dosyaya dokunmaz.

import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, outlined, part, png, write_aseprite

OUT_MOCKUP_DIR = os.path.join(ROOT, "docs", "mockups", "L")
OUT_SHEET_PNG = os.path.join(OUT_MOCKUP_DIR, "mermiler.png")

# Kesin 4 renkli palet (yarı saydam piksel yok)
PAL4 = {
    "O": (0x14, 0x16, 0x1F),  # #14161F koyu kontur
    "E": (0x14, 0x16, 0x1F),  # #14161F koyu detay / lens
    "S": (0x8A, 0x8F, 0xA8),  # #8A8FA8 koyu gri (gölge)
    "L": (0xC9, 0xCC, 0xD9),  # #C9CCD9 açık gri (ara ton)
    "W": (0xF2, 0xF2, 0xF2),  # #F2F2F2 beyaz (parlak çekirdek)
}

# Kontrol sayfası için 4 silah rengi (docs/tasks/L-mermiler.md)
WEAPON_COLORS = {
    "KIRMIZI": (0xFF, 0x4D, 0x5E),  # #FF4D5E
    "MAVI":    (0x4D, 0xA6, 0xFF),  # #4DA6FF
    "SARI":    (0xFF, 0xD8, 0x4D),  # #FFD84D
    "YESIL":   (0x5C, 0xE0, 0x7A),  # #5CE07A
}


def _grid_outlined(rows, w, h):
    """Satır ızgarasını (tam w x h) doğrular ve 1 piksel koyu kontur (#14161F) ekler."""
    if len(rows) != h:
        raise ValueError(f"Satır sayısı {len(rows)}, beklenen {h}")
    for y, r in enumerate(rows):
        if len(r) != w:
            raise ValueError(f"Satır {y} uzunluğu {len(r)}, beklenen {w}")
    return outlined(part(rows))


def _rot90_cw(px, size):
    """Kare (size x size) piksel sözlüğünü saat yönünde 90° döndürür."""
    return {(size - 1 - y, x): c for (x, y), c in px.items()}


# ============================================================================
# 11 Mermi Tanımı (sağa bakar, katman: Body, beyaz/açık gri + 1px #14161F kontur)
# ============================================================================
def build_bullet_single():
    # 10x6, fly(2), 80ms: kısa, sivri uçlu mermi
    f0 = _grid_outlined([
        "..........",
        "..LLWWW...",
        ".SLWWWWWW.",
        ".SLWWWWWW.",
        "..SSLLL...",
        "..........",
    ], 10, 6)
    f1 = _grid_outlined([
        "..........",
        "..LLLWW...",
        ".WWLWWWWW.",
        ".WWLWWWWW.",
        "..SSSLL...",
        "..........",
    ], 10, 6)
    return ("BulletSingle", 10, 6, ["Body"], [{"Body": f0}, {"Body": f1}], [("fly", 0, 1, 80)], "KIRMIZI")


def build_bullet_triple():
    # 10x6, fly(2), 80ms: üçgen başlı, arkası çentikli ok ucu (Tek Atış'tan farklı)
    f0 = _grid_outlined([
        "..........",
        ".LLLWW....",
        "..SWWWWWW.",
        "..SWWWWWW.",
        ".SSSLL....",
        "..........",
    ], 10, 6)
    f1 = _grid_outlined([
        "..........",
        ".LLWWW....",
        "..LWWWWWW.",
        "..LWWWWWW.",
        ".SSLLL....",
        "..........",
    ], 10, 6)
    return ("BulletTriple", 10, 6, ["Body"], [{"Body": f0}, {"Body": f1}], [("fly", 0, 1, 80)], "MAVI")


def build_bullet_auto():
    # 9x4, fly(2), 60ms: ince uzun, arkası titreşen izli
    f0 = _grid_outlined([
        ".........",
        ".SSLLWWW.",
        "...SLLWW.",
        ".........",
    ], 9, 4)
    f1 = _grid_outlined([
        ".........",
        "..SLLWWW.",
        ".SSLLWWW.",
        ".........",
    ], 9, 4)
    return ("BulletAuto", 9, 4, ["Body"], [{"Body": f0}, {"Body": f1}], [("fly", 0, 1, 60)], "SARI")


def build_bullet_sniper():
    # 22x5, fly(2), 70ms: çok uzun, iğne gibi, sabot çıkıntılı ve uzun izli
    f0 = _grid_outlined([
        "......................",
        "...........SLLWW......",
        ".SSLLLLWWWWWWWWWWWWWW.",
        "...........SSLLW......",
        "......................",
    ], 22, 5)
    f1 = _grid_outlined([
        "......................",
        "............SLLWW.....",
        ".SLLWWLLWWWWWWWWWWWWW.",
        "............SSLLW.....",
        "......................",
    ], 22, 5)
    return ("BulletSniper", 22, 5, ["Body"], [{"Body": f0}, {"Body": f1}], [("fly", 0, 1, 70)], "SARI")


def build_bullet_shotgun():
    # 7x7, fly(2), 80ms: köşeli saçma parçası (yuvarlak top değil)
    f0 = _grid_outlined([
        ".......",
        "..LL...",
        ".LWWWW.",
        ".SWWL..",
        "..SS...",
        "...S...",
        ".......",
    ], 7, 7)
    f1 = _grid_outlined([
        ".......",
        "...L...",
        "..LWW..",
        ".LWWWW.",
        ".SSWLL.",
        "..SS...",
        ".......",
    ], 7, 7)
    return ("BulletShotgun", 7, 7, ["Body"], [{"Body": f0}, {"Body": f1}], [("fly", 0, 1, 80)], "YESIL")


def build_bullet_ice():
    # 12x7, fly(2), 90ms: keskin yüzeyli buz kristali / sivri buz parçası
    f0 = _grid_outlined([
        "............",
        "....LW......",
        "..LWWLWWW...",
        ".SLWWWWWWWW.",
        "..SSLLSLW...",
        "....SL......",
        "............",
    ], 12, 7)
    f1 = _grid_outlined([
        "............",
        "....WL......",
        "..LWWWWLW...",
        ".SLLWWWWWWW.",
        "..SSLWSLW...",
        "....LS......",
        "............",
    ], 12, 7)
    return ("BulletIce", 12, 7, ["Body"], [{"Body": f0}, {"Body": f1}], [("fly", 0, 1, 90)], "MAVI")


def build_bullet_flame():
    # 12x12, fly(4), 70ms: büyüyüp sönen, kıvrımlı alev dili
    f0 = _grid_outlined([
        "............",
        "............",
        "............",
        ".....SL.....",
        "...SLLWW....",
        "..SLWWWWWW..",
        "..SLWWWWWW..",
        "...SSLLWW...",
        ".....SS.....",
        "............",
        "............",
        "............",
    ], 12, 12)
    f1 = _grid_outlined([
        "............",
        "............",
        "....SL......",
        "...LLWWL....",
        "..SLWWWWWW..",
        ".SLWWWWWWWW.",
        ".SLWWWWWWWW.",
        "..SSLLWWWW..",
        "...SSLLW....",
        "....SS......",
        "............",
        "............",
    ], 12, 12)
    f2 = _grid_outlined([
        "............",
        "...SL.......",
        "..LLWL..L...",
        "...LWWWWW...",
        ".SLWWWWWWW..",
        "..LWWWWWWWW.",
        ".SLWWWWWWWW.",
        "..SLWWWWWW..",
        "...SSLLLL...",
        "..SSLS..S...",
        "...SS.......",
        "............",
    ], 12, 12)
    f3 = _grid_outlined([
        "............",
        "............",
        "............",
        "....SS......",
        "..SLLWL.....",
        ".SSLLWWWW...",
        "..SSLLWWW...",
        "...SSLLW....",
        ".....SS.....",
        "............",
        "............",
        "............",
    ], 12, 12)
    frames = [{"Body": f0}, {"Body": f1}, {"Body": f2}, {"Body": f3}]
    return ("BulletFlame", 12, 12, ["Body"], frames, [("fly", 0, 3, 70)], "KIRMIZI")


def build_bullet_boomerang():
    # 14x14, spin(4), 60ms: gerçek L/V kollu bumerang, 4 karede tam 90° döner
    base_rows = [
        "..............",
        "..............",
        "..LLWWWWWW....",
        ".SLWWWWWWWW...",
        "..SSLLLWWWW...",
        ".......SSWWW..",
        "........SLWW..",
        "........SLWW..",
        "........SLWW..",
        ".........LWW..",
        ".........SWW..",
        "..........SW..",
        "..........S...",
        "..............",
    ]
    if len(base_rows) != 14 or any(len(r) != 14 for r in base_rows):
        raise ValueError("BulletBoomerang temel ızgara 14x14 değil")
    base = part(base_rows)
    frames = []
    cur = base
    for _ in range(4):
        frames.append({"Body": outlined(cur)})
        cur = _rot90_cw(cur, 14)
    return ("BulletBoomerang", 14, 14, ["Body"], frames, [("spin", 0, 3, 60)], "SARI")


def build_bullet_bomb():
    # 10x10, fly(2), 90ms: fitilli bomba, fitil kıvılcımı yanıp söner
    f0 = _grid_outlined([
        "..........",
        ".......S..",
        "....SLLS..",
        "..LLLL....",
        ".LWWLLL...",
        ".LWLLLS...",
        ".LLLLSS...",
        ".LLSSSS...",
        "..SSSS....",
        "..........",
    ], 10, 10)
    f1 = _grid_outlined([
        "..........",
        "......WWW.",
        "....SLWWW.",
        "..LLLL.W..",
        ".LWWLLL...",
        ".LWLLLS...",
        ".LLLLSS...",
        ".LLSSSS...",
        "..SSSS....",
        "..........",
    ], 10, 10)
    return ("BulletBomb", 10, 10, ["Body"], [{"Body": f0}, {"Body": f1}], [("fly", 0, 1, 90)], "YESIL")


def build_bullet_rocket():
    # 16x8, fly(2), 70ms: kanatçıklı roket gövdesi + 2 karede değişen egzoz alevi
    f0 = _grid_outlined([
        "................",
        ".....SSL........",
        "....SSLLLLLSWW..",
        ".SLWWSWWWWWSWWW.",
        ".SLWWSLLLLLSWWW.",
        "....SSLLLLLSLL..",
        ".....SSS........",
        "................",
    ], 16, 8)
    f1 = _grid_outlined([
        "................",
        ".....SSL........",
        "...SLSLLLLLSWW..",
        "..LWWSWWWWWSWWW.",
        "..LWWSLLLLLSWWW.",
        "...SLSLLLLLSLL..",
        ".....SSS........",
        "................",
    ], 16, 8)
    return ("BulletRocket", 16, 8, ["Body"], [{"Body": f0}, {"Body": f1}], [("fly", 0, 1, 70)], "KIRMIZI")


def build_bullet_mines():
    # 12x12, idle(2), 260ms: yerde duran 4 çıkıntılı mayın, ortada yanıp sönen ışık
    f0 = _grid_outlined([
        "............",
        ".....LL.....",
        "...LLLLLL...",
        "..LLSSSSLL..",
        "..LSEEEESL..",
        ".LLSEESESLL.",
        ".LLSEEEESLL.",
        "..LSEEEESL..",
        "..LSSSSSSL..",
        "...SSSSSS...",
        ".....SS.....",
        "............",
    ], 12, 12)
    f1 = _grid_outlined([
        "............",
        ".....WW.....",
        "...LLWWLL...",
        "..LLSLLSLL..",
        "..LSLWWLSL..",
        ".WLLWWWWLLW.",
        ".WLLWWWWLLW.",
        "..LSLWWLSL..",
        "..LSSLLSSL..",
        "...SSWWSS...",
        ".....WW.....",
        "............",
    ], 12, 12)
    return ("BulletMines", 12, 12, ["Body"], [{"Body": f0}, {"Body": f1}], [("idle", 0, 1, 260)], "MAVI")


# ============================================================================
# Kayıt tablosu (yalnızca Görev L'deki 11 mermi)
# ============================================================================
BULLETS = [
    ("BulletSingle",    build_bullet_single),
    ("BulletTriple",    build_bullet_triple),
    ("BulletAuto",      build_bullet_auto),
    ("BulletSniper",    build_bullet_sniper),
    ("BulletShotgun",   build_bullet_shotgun),
    ("BulletIce",       build_bullet_ice),
    ("BulletFlame",     build_bullet_flame),
    ("BulletBoomerang", build_bullet_boomerang),
    ("BulletBomb",      build_bullet_bomb),
    ("BulletRocket",    build_bullet_rocket),
    ("BulletMines",     build_bullet_mines),
]


# ============================================================================
# Doğrulama: sınırlar, 4 renk, boş cel yok, kopuk piksel yok, tam 1px kontur
# ============================================================================
def _is_connected(px):
    if not px:
        return False
    visited = set()
    start = next(iter(px))
    q = collections.deque([start])
    visited.add(start)
    while q:
        x, y = q.popleft()
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (x + ox, y + oy)
            if nb in px and nb not in visited:
                visited.add(nb)
                q.append(nb)
    return len(visited) == len(px)


def validate_bullet(spec):
    name, w, h, layers, frames, tags, color_key = spec
    if layers != ["Body"]:
        raise ValueError(f"{name}: katman ['Body'] olmalı, gelen {layers}")
    if color_key not in WEAPON_COLORS:
        raise ValueError(f"{name}: bilinmeyen önizleme rengi '{color_key}'")
    if not frames:
        raise ValueError(f"{name}: kare yok")

    expected_idx = 0
    for tname, a, b, _ms in tags:
        if a != expected_idx or b < a:
            raise ValueError(f"{name}: etiket aralığı hatalı ({tname}: {a}..{b})")
        expected_idx = b + 1
    if expected_idx != len(frames):
        raise ValueError(f"{name}: etiketler {expected_idx} kare kapsıyor, toplam {len(frames)} kare var")

    for fi, fr in enumerate(frames):
        cel = fr.get("Body")
        if not cel:
            raise ValueError(f"{name} kare {fi}: BOŞ CEL")
        for (x, y), c in cel.items():
            if not (0 <= x < w and 0 <= y < h):
                raise ValueError(f"{name} kare {fi}: sınır dışı piksel ({x},{y}) [tuval {w}x{h}]")
            if c not in PAL4:
                raise ValueError(f"{name} kare {fi}: izin verilmeyen renk '{c}'")
        if not _is_connected(cel):
            raise ValueError(f"{name} kare {fi}: kopuk piksel grubu var")
        for (x, y), c in cel.items():
            if c == "O":
                continue
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + ox, y + oy
                if not (0 <= nx < w and 0 <= ny < h) or (nx, ny) not in cel:
                    raise ValueError(f"{name} kare {fi}: ({x},{y}) yanında koyu kontur eksik")


# ============================================================================
# Kontrol sayfası: docs/mockups/L/mermiler.png (koyu zeminde 6x, 1x ve renkli)
# ============================================================================
FONT = {
    "A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"], "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"], "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"], "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"], "J": ["001", "001", "001", "101", "010"],
    "K": ["101", "101", "110", "101", "101"], "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"], "N": ["110", "101", "101", "101", "101"],
    "O": ["010", "101", "101", "101", "010"], "P": ["110", "101", "110", "100", "100"],
    "Q": ["010", "101", "101", "111", "001"], "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"], "V": ["101", "101", "101", "101", "010"],
    "W": ["101", "101", "111", "111", "101"], "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"], "Z": ["111", "001", "010", "100", "111"],
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["110", "001", "010", "100", "111"], "3": ["110", "001", "010", "001", "110"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "110", "001", "110"],
    "6": ["011", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "110"],
    "-": ["000", "000", "111", "000", "000"], "_": ["000", "000", "000", "000", "111"],
    ":": ["000", "010", "000", "010", "000"], "(": ["010", "100", "100", "100", "010"],
    ")": ["010", "001", "001", "001", "010"], ",": ["000", "000", "000", "010", "100"],
    " ": ["000", "000", "000", "000", "000"],
}
TR_MAP = str.maketrans("ÇĞİÖŞÜçğıöşü", "CGIOSUCGIOSU")

SHEET_BG = (0x1C, 0x20, 0x33)     # Koyu arena zemini
CELL_BG = (0x23, 0x28, 0x3E)
CELL_BORDER = (0x36, 0x3D, 0x5C)
TXT_MAIN = (0xF2, 0xF2, 0xF2)
TXT_DIM = (0xC9, 0xCC, 0xD9)


def _fill_rect(buf, W, H, x0, y0, x1, y1, col):
    y0c, y1c = max(0, y0), min(H, y1)
    x0c, x1c = max(0, x0), min(W, x1)
    if x0c >= x1c or y0c >= y1c:
        return
    span = bytes(col) * (x1c - x0c)
    s0, s1 = x0c * 3, x1c * 3
    for y in range(y0c, y1c):
        buf[y][s0:s1] = span


def _draw_box(buf, W, H, x0, y0, x1, y1, col):
    _fill_rect(buf, W, H, x0, y0, x1, y0 + 1, col)
    _fill_rect(buf, W, H, x0, y1 - 1, x1, y1, col)
    _fill_rect(buf, W, H, x0, y0, x0 + 1, y1, col)
    _fill_rect(buf, W, H, x1 - 1, y0, x1, y1, col)


def _draw_text(buf, W, H, x, y, text, col=TXT_MAIN, scale=2):
    s = text.translate(TR_MAP).upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    _fill_rect(buf, W, H, cx + gx * scale, y + gy * scale,
                               cx + (gx + 1) * scale, y + (gy + 1) * scale, col)
        cx += 4 * scale


def _blit_cel(buf, W, H, ox, oy, cel, scale, tint=None):
    for (x, y), c in cel.items():
        col = PAL4[c]
        if tint is not None and c not in ("O", "E"):
            col = tuple(v * t // 255 for v, t in zip(col, tint))
        _fill_rect(buf, W, H, ox + x * scale, oy + y * scale,
                   ox + (x + 1) * scale, oy + (y + 1) * scale, col)


def build_control_sheet(specs, out_path=OUT_SHEET_PNG, scale=6):
    """Her mermi için koyu zeminde: 6x ham kareler, 1x gerçek boyut ve 6x silah rengiyle boyalı hâli."""
    margin = 20
    row_gap = 14
    col_gap = 16
    frame_gap = 10
    pad = 10
    hdr_h = 34
    sub_h = 18

    label_col_w = 220

    # Her satırın genişlik ve yüksekliğini hesapla
    layout = []
    max_w = 900
    cur_y = margin + hdr_h + 12

    for spec in specs:
        name, w, h, _layers, frames, tags, color_key = spec
        n = len(frames)
        tname = tags[0][0]

        box6_w = pad * 2 + n * (w * scale) + max(0, n - 1) * frame_gap
        box6_h = sub_h + pad * 2 + h * scale

        box1_w = max(84, pad * 2 + n * w + max(0, n - 1) * 6)
        box1_h = box6_h

        boxc_w = box6_w
        boxc_h = box6_h

        row_w = margin * 2 + label_col_w + box6_w + col_gap + box1_w + col_gap + boxc_w
        if row_w > max_w:
            max_w = row_w

        layout.append((spec, cur_y, box6_w, box1_w, boxc_w, box6_h, tname))
        cur_y += box6_h + row_gap

    W = max_w
    H = cur_y - row_gap + margin
    row_bg = bytearray(bytes(SHEET_BG) * W)
    buf = [bytearray(row_bg) for _ in range(H)]

    _draw_text(buf, W, H, margin, margin, "GOREV L: MERMILER (6X HAM, 1X, 6X SILAH RENGI)", TXT_MAIN, scale=3)

    for spec, ry, box6_w, box1_w, boxc_w, row_h, tname in layout:
        name, w, h, _layers, frames, _tags, color_key = spec
        tint = WEAPON_COLORS[color_key]
        n = len(frames)

        # Sol bilgi sütunu
        _draw_text(buf, W, H, margin, ry + 8, name, TXT_MAIN, scale=2)
        _draw_text(buf, W, H, margin, ry + 26, f"{w}X{h} {tname}({n})", TXT_DIM, scale=2)
        _draw_text(buf, W, H, margin, ry + 44, color_key, tint, scale=2)

        # 1) 6x ham (beyaz/gri) kutusu
        x_raw = margin + label_col_w
        _fill_rect(buf, W, H, x_raw, ry, x_raw + box6_w, ry + row_h, CELL_BG)
        _draw_box(buf, W, H, x_raw, ry, x_raw + box6_w, ry + row_h, CELL_BORDER)
        _draw_text(buf, W, H, x_raw + 6, ry + 5, "6X", TXT_DIM, scale=2)
        for fi, fr in enumerate(frames):
            fx = x_raw + pad + fi * (w * scale + frame_gap)
            fy = ry + sub_h + pad
            _blit_cel(buf, W, H, fx, fy, fr["Body"], scale, tint=None)

        # 2) 1x gerçek boyut kutusu (hem beyaz hem renkli 1x üst üste/yan yana)
        x_1x = x_raw + box6_w + col_gap
        _fill_rect(buf, W, H, x_1x, ry, x_1x + box1_w, ry + row_h, CELL_BG)
        _draw_box(buf, W, H, x_1x, ry, x_1x + box1_w, ry + row_h, CELL_BORDER)
        _draw_text(buf, W, H, x_1x + 6, ry + 5, "1X", TXT_DIM, scale=2)
        mid_y_top = ry + sub_h + pad + max(0, (h * scale - (h * 2 + 8)) // 2)
        for fi, fr in enumerate(frames):
            fx = x_1x + pad + fi * (w + 6)
            _blit_cel(buf, W, H, fx, mid_y_top, fr["Body"], 1, tint=None)
            _blit_cel(buf, W, H, fx, mid_y_top + h + 8, fr["Body"], 1, tint=tint)

        # 3) 6x silah rengiyle boyanmış kutu
        x_col = x_1x + box1_w + col_gap
        _fill_rect(buf, W, H, x_col, ry, x_col + boxc_w, ry + row_h, CELL_BG)
        _draw_box(buf, W, H, x_col, ry, x_col + boxc_w, ry + row_h, CELL_BORDER)
        _draw_text(buf, W, H, x_col + 6, ry + 5, f"6X {color_key}", tint, scale=2)
        for fi, fr in enumerate(frames):
            fx = x_col + pad + fi * (w * scale + frame_gap)
            fy = ry + sub_h + pad
            _blit_cel(buf, W, H, fx, fy, fr["Body"], scale, tint=tint)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    png(out_path, W, H, buf)
    return out_path, W, H


# ============================================================================
# CLI giriş noktası
# ============================================================================
def main():
    args = sys.argv[1:]
    sheet_only = "--sheet-only" in args
    check_only = "--check" in args

    selected = None
    if "--only" in args:
        idx = args.index("--only")
        selected = []
        for a in args[idx + 1:]:
            if a.startswith("--"):
                break
            selected.append(a)

    specs = []
    for name, builder in BULLETS:
        if selected is not None and name not in selected:
            continue
        spec = builder()
        validate_bullet(spec)
        specs.append(spec)

    if not specs:
        raise SystemExit("Hata: seçilen mermi bulunamadı.")

    for name, w, h, layers, frames, tags, color_key in specs:
        t_summary = ", ".join(f"{t[0]}({t[2] - t[1] + 1})" for t in tags)
        print(f"OK validate {name:16s} {w:2d}x{h:<2d} layers={layers} frames={len(frames)} | {t_summary} [{color_key}]")

    if check_only:
        return

    if not sheet_only:
        for name, w, h, layers, frames, tags, _color_key in specs:
            out = write_aseprite(name, w, h, layers, frames, tags)
            print(f"Wrote {out}")

    sheet_path, sw, sh = build_control_sheet(specs)
    print(f"Wrote {sheet_path} ({sw}x{sh})")


if __name__ == "__main__":
    main()
