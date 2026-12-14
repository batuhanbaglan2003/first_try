# Oyuncu taslağı: parçaları birleştirip Aseprite Lua betiği, palet ve önizleme üretir.
import sys, zlib, struct

W, H = 16, 24
PAL = {  # karakter -> renk
    'O': (0x14, 0x16, 0x1F), 'E': (0x14, 0x16, 0x1F),
    'W': (0xF2, 0xF2, 0xF2), 'L': (0xC9, 0xCC, 0xD9), 'S': (0x8A, 0x8F, 0xA8),
    'H': (0x4A, 0x4F, 0x6E), 'h': (0x6B, 0x71, 0x94), 'p': (0xE8, 0xA0, 0xA8),
}
GAME_PAL = [  # GDD 14.2 + karakter tonları
    ("Arka plan", 0x0B0B12), ("Zemin", 0x1C2033), ("Zemin detay", 0x252A40),
    ("Duvar ust", 0x3A3F5C), ("Duvar on", 0x2A2E45), ("Beyaz", 0xF2F2F2),
    ("Kirmizi", 0xE43B44), ("Mavi", 0x3B7DDD), ("Sari", 0xF4C430), ("Yesil", 0x3FBF5F),
    ("Kontur", 0x14161F), ("Acik golge", 0xC9CCD9), ("Golge", 0x8A8FA8),
    ("Sac", 0x4A4F6E), ("Sac parlak", 0x6B7194), ("Yanak", 0xE8A0A8),
]

def part(rows, top):
    """Satır listesi -> {(x,y): ch}; '.' boş."""
    px = {}
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != '.':
                px[(i, top + j)] = c
    return px

def shift(px, dx=0, dy=0):
    return {(x + dx, y + dy): c for (x, y), c in px.items()}

def outlined(px):
    out = dict(px)
    for (x, y) in px:
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + ox, y + oy)
            if q not in px:
                out[q] = 'O'
    return out

def compose(*parts):
    img = {}
    for p in parts:
        img.update(outlined(p))
    return {k: v for k, v in img.items() if 0 <= k[0] < W and 0 <= k[1] < H}

# ---------- Kafa (satır 3-12) ----------
HEAD = {
 'down': ["....HHHHHHHH....",
          "...HHhhHHHHHH...",
          "...HhHHHHHHHH...",
          "...HHHHHHHHHH...",
          "...HWHHWWHHWH...",
          "...WWWWWWWWWW...",
          "...WWEWWWWEWW...",
          "...WpEWWWWEpW...",
          "...LWWWWWWWWL...",
          "....LLWWWWLL...."],
 'up':   ["....HHHHHHHH....",
          "...HHHHHHhhHH...",
          "...HHHHHHHHhH...",
          "...HHHHHHHHHH...",
          "...HHHHHHHHHH...",
          "...HHHHHHHHHH...",
          "...HHHHHHHHHH...",
          "...SHHHHHHHHS...",
          "...LSHHHHHHSL...",
          "....LLHHHHLL...."],
 'side': ["....HHHHHHH.....",
          "...HHhhHHHHHH...",
          "...HhHHHHHHHH...",
          "...HHHHHHHHHH...",
          "...HHHHHHHWHW...",
          "...HHHHWWWWWW...",
          "...HHHWWWWWEW...",
          "...HHHWWWWpEW...",
          "...SHHWWWWWWL...",
          "....SLWWWWWL...."],
}
# ---------- Gövde (satır 14-19) ----------
TORSO = {
 'front': ["......WWWW......",
           "....LWWWWWWL....",
           "....LWWWWWWL....",
           "....WLWWWWLW....",
           ".....LWWWWL.....",
           ".....SSSSSS....."],
 'side':  ["......WWWW......",
           ".....LWWWWWW....",
           ".....LWLWWWW....",
           ".....LWLWWWW....",
           ".....LWWWWWL....",
           "......SSSSS....."],
}
# ---------- Bacaklar (satır 20-22) ----------
LEGS = {
 'stand':  [".....WW..WW.....", ".....WW..WW.....", ".....SS..SS....."],
 'liftL':  [".....WW..WW.....", ".....SS..WW.....", ".........SS....."],
 'liftR':  [".....WW..WW.....", ".....WW..SS.....", ".....SS........."],
 'sstand': ["......WWWW......", "......WWWW......", "......SSSSS....."],
 'sspread':[".....WW.WW......", "....WW...WW.....", "....SS....SSS..."],
 'sdash':  ["....WW...WW.....", "...WW.....WW....", "...SS......SSS.."],
}
# ---------- Atkı (satır 14+) ----------
def scarf_down(sway=0, dash=False):
    band = ["....WWWWWWWW....", "....LLLLLLWW...."]
    if dash:
        return part(band[:1] + ["....LLLLLLWWWW..", "............WW.."], 14)
    tail = part(["..........WW....", "..........WL....", "..........WW....", "...........W...."], 16)
    tail = {(x + (sway if y >= 17 else 0), y): c for (x, y), c in tail.items()}
    p = part(band, 14); p.update(tail); return p

def scarf_up(sway=0, dash=False):
    band = part(["....WWWWWWWW....", "....LLLWWLLL...."], 14)
    if dash:
        tails = part(["......WW.WW.....", "......WL.LW.....", "......WW.WW.....", "......W...W....."], 16)
    else:
        tails = part(["......WL.LW.....", ".....WL...LW....", ".....W.....W...."], 16)
        tails = {(x + (sway if y >= 17 else 0), y): c for (x, y), c in tails.items()}
    band.update(tails); return band

SIDE_SCARF = {
 'idle0': ["......WWWWWW....", ".....LLLLLLL....", ".....WW.........", "....WL..........", "....W..........."],
 'idle1': ["......WWWWWW....", ".....LLLLLLL....", ".....WW.........", "....WL..........", "...W............"],
 'walkA': ["......WWWWWW....", "....WLLLLLLL....", "..WWL...........", "WWL............."],
 'walkB': ["......WWWWWW....", "...WWLLLLLLL....", ".WWL............", "W..............."],
 'walkC': ["......WWWWWW....", "....WLLLLLLL....", "..WWW...........", "..L............."],
 'dash':  ["WWWWWWWWWWWW....", "..LLLLLLLLLL...."],
}

def frame(dir_, legs, head_dy=0, head_dx=0, scarf=None):
    torso = TORSO['side' if dir_ == 'side' else 'front']
    body = compose(part(LEGS[legs], 20), part(torso, 14), shift(part(HEAD[dir_], 3), head_dx, head_dy))
    sc = compose(shift(scarf, 0, head_dy)) if scarf else {}
    return body, sc

F = []  # (body, scarf)
# bekleme
F += [frame('down', 'stand', 0, 0, scarf_down(0)), frame('down', 'stand', 1, 0, scarf_down(1))]
F += [frame('up', 'stand', 0, 0, scarf_up(0)), frame('up', 'stand', 1, 0, scarf_up(1))]
F += [frame('side', 'sstand', 0, 0, part(SIDE_SCARF['idle0'], 14)), frame('side', 'sstand', 1, 0, part(SIDE_SCARF['idle1'], 14))]
# yürüme
F += [frame('down', 'liftL', 0, 0, scarf_down(1)), frame('down', 'stand', 1, 0, scarf_down(0)),
      frame('down', 'liftR', 0, 0, scarf_down(-1)), frame('down', 'stand', 1, 0, scarf_down(0))]
F += [frame('up', 'liftL', 0, 0, scarf_up(1)), frame('up', 'stand', 1, 0, scarf_up(0)),
      frame('up', 'liftR', 0, 0, scarf_up(-1)), frame('up', 'stand', 1, 0, scarf_up(0))]
F += [frame('side', 'sspread', 0, 0, part(SIDE_SCARF['walkA'], 14)), frame('side', 'sstand', 1, 0, part(SIDE_SCARF['walkB'], 14)),
      frame('side', 'sspread', 0, 0, part(SIDE_SCARF['walkC'], 14)), frame('side', 'sstand', 1, 0, part(SIDE_SCARF['walkB'], 14))]
# atılma
F += [frame('down', 'stand', 1, 0, scarf_down(dash=True)), frame('up', 'stand', 1, 0, scarf_up(dash=True)),
      frame('side', 'sdash', 1, 1, part(SIDE_SCARF['dash'], 14))]
assert len(F) == 21

TAGS = [("idle_down", 0, 1, 400), ("idle_up", 2, 3, 400), ("idle_side", 4, 5, 400),
        ("walk_down", 6, 9, 120), ("walk_up", 10, 13, 120), ("walk_side", 14, 17, 120),
        ("dash_down", 18, 18, 100), ("dash_up", 19, 19, 100), ("dash_side", 20, 20, 100)]

def lua_img(px):
    return "{" + ",".join("{%d,%d,%d,%d,%d}" % (x, y, *PAL[c]) for (x, y), c in sorted(px.items())) + "}"

def write_lua(path, out_file):
    L = []
    L.append("local spr = Sprite(%d, %d, ColorMode.RGB)" % (W, H))
    L.append("local pal = Palette(%d)" % len(GAME_PAL))
    for i, (_, rgb) in enumerate(GAME_PAL):
        L.append("pal:setColor(%d, Color{r=%d,g=%d,b=%d,a=255})" % (i, rgb >> 16, (rgb >> 8) & 255, rgb & 255))
    L.append("spr:setPalette(pal)")
    L.append("local body = spr.layers[1]; body.name = 'Body'")
    L.append("local scarf = spr:newLayer(); scarf.name = 'Scarf'")
    L.append("for i = 2, %d do spr:newEmptyFrame() end" % len(F))
    L.append("local function put(layer, fr, px) local img = Image(%d, %d, ColorMode.RGB)" % (W, H))
    L.append("  for _, p in ipairs(px) do img:drawPixel(p[1], p[2], app.pixelColor.rgba(p[3], p[4], p[5], p[6] or 255)) end")
    L.append("  spr:newCel(layer, fr, img, Point(0, 0)) end")
    for i, (b, s) in enumerate(F):
        L.append("put(body, %d, %s)" % (i + 1, lua_img(b)))
        if s:
            L.append("put(scarf, %d, %s)" % (i + 1, lua_img(s)))
    for name, a, b, ms in TAGS:
        L.append("do local t = spr:newTag(%d, %d); t.name = '%s' end" % (a + 1, b + 1, name))
        L.append("for f = %d, %d do spr.frames[f].duration = %f end" % (a + 1, b + 1, ms / 1000))
    L.append("spr:saveAs([[%s]])" % out_file)
    open(path, 'w', encoding='utf-8').write("\n".join(L) + "\n")

def write_gpl(path):
    lines = ["GIMP Palette", "Name: Dort Tup", "Columns: 8", "#"]
    for name, rgb in GAME_PAL:
        lines.append("%3d %3d %3d\t%s" % (rgb >> 16, (rgb >> 8) & 255, rgb & 255, name))
    open(path, 'w', encoding='utf-8', newline='\n').write("\n".join(lines) + "\n")

def png(path, w, h, rgb_rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rgb_rows)
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def preview(path, scale=6):
    tints = [(255, 255, 255), (0xE4, 0x3B, 0x44), (0x3B, 0x7D, 0xDD)]
    cols, gap = len(F), 2
    cw, ch = (W + gap) * cols + gap, (H + gap) * len(tints) + gap
    bg = (0x1C, 0x20, 0x33)
    canvas = [[bg for _ in range(cw)] for _ in range(ch)]
    for r, tint in enumerate(tints):
        for i, (b, s) in enumerate(F):
            ox, oy = gap + i * (W + gap), gap + r * (H + gap)
            for (x, y), c in b.items(): canvas[oy + y][ox + x] = PAL[c]
            for (x, y), c in s.items():
                col = PAL[c]
                canvas[oy + y][ox + x] = tuple(v * t // 255 for v, t in zip(col, tint))
    rows = []
    for row in canvas:
        line = []
        for p in row: line += list(p) * scale
        for _ in range(scale): rows.append(line)
    png(path, cw * scale, ch * scale, rows)

if __name__ == "__main__":
    lua, out, gpl, prev = sys.argv[1:5]
    write_lua(lua, out); write_gpl(gpl); preview(prev)
    print("ok", len(F), "frames")
