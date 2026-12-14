# Taslak üreticilerinin ortak parçaları: palet, piksel parçaları, kontur, Aseprite Lua betiği ve önizleme PNG'si.
# Kullanım: python <üretici>.py  (çıktılar Assets/Art/Aseprite/ altına; Aseprite yolu ASEPRITE ortam değişkeninden ya da aşağıdan)
import os, subprocess, struct, zlib

ASEPRITE = os.environ.get("ASEPRITE", r"C:\Users\HP\Desktop\Aseprite-v1.3.18.2-Windows\Aseprite-v1.3.18.2-Windows\aseprite.exe")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ART = os.path.join(ROOT, "Assets", "Art", "Aseprite")

PAL = {  # karakter -> renk ('.' boş)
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
TINTS = [(255, 255, 255), (0xE4, 0x3B, 0x44), (0x3B, 0x7D, 0xDD), (0xF4, 0xC4, 0x30), (0x3F, 0xBF, 0x5F)]


def part(rows, top=0, left=0):
    """Satır listesi -> {(x,y): ch}; '.' boş."""
    px = {}
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != '.':
                px[(left + i, top + j)] = c
    return px


def shift(px, dx=0, dy=0):
    return {(x + dx, y + dy): c for (x, y), c in px.items()}


def outlined(px):
    """Parçanın çevresine 1 piksel koyu kontur (içteki boşluklar da konturlanır)."""
    out = dict(px)
    for (x, y) in px:
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + ox, y + oy)
            if q not in px:
                out[q] = 'O'
    return out


def compose(w, h, *parts):
    img = {}
    for p in parts:
        img.update(outlined(p))
    return {k: v for k, v in img.items() if 0 <= k[0] < w and 0 <= k[1] < h}


def ellipse(cx, cy, rx, ry):
    """Dolu elips: solda açık gölge, altta gölge (ışık sol üstten)."""
    px = {}
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1.0:
                c = 'W'
                if dy > 0.55 and d > 0.55: c = 'S'
                elif dx < -0.55 and d > 0.5: c = 'L'
                px[(x, y)] = c
    return px


def lua_img(px):
    return "{" + ",".join("{%d,%d,%d,%d,%d}" % (x, y, *PAL[c]) for (x, y), c in sorted(px.items())) + "}"


def write_aseprite(name, w, h, layers, frames, tags):
    """frames: her kare için {katman adı: piksel sözlüğü}. tags: (ad, ilk, son, ms). Lua betiği yazar ve Aseprite'ı çalıştırır."""
    out = os.path.join(ART, name + ".aseprite")
    L = ["local spr = Sprite(%d, %d, ColorMode.RGB)" % (w, h), "local pal = Palette(%d)" % len(GAME_PAL)]
    for i, (_, rgb) in enumerate(GAME_PAL):
        L.append("pal:setColor(%d, Color{r=%d,g=%d,b=%d,a=255})" % (i, rgb >> 16, (rgb >> 8) & 255, rgb & 255))
    L.append("spr:setPalette(pal)")
    L.append("local layers = {}")
    for i, ln in enumerate(layers):
        if i == 0: L.append("layers[1] = spr.layers[1]; layers[1].name = '%s'" % ln)
        else: L.append("layers[%d] = spr:newLayer(); layers[%d].name = '%s'" % (i + 1, i + 1, ln))
    L.append("for i = 2, %d do spr:newEmptyFrame() end" % len(frames))
    L.append("local function put(layer, fr, px) local img = Image(%d, %d, ColorMode.RGB)" % (w, h))
    L.append("  for _, p in ipairs(px) do img:drawPixel(p[1], p[2], app.pixelColor.rgba(p[3], p[4], p[5], 255)) end")
    L.append("  spr:newCel(layer, fr, img, Point(0, 0)) end")
    for fi, fr in enumerate(frames):
        for li, ln in enumerate(layers):
            if fr.get(ln):
                L.append("put(layers[%d], %d, %s)" % (li + 1, fi + 1, lua_img(fr[ln])))
    for tname, a, b, ms in tags:
        L.append("do local t = spr:newTag(%d, %d); t.name = '%s' end" % (a + 1, b + 1, tname))
        L.append("for f = %d, %d do spr.frames[f].duration = %f end" % (a + 1, b + 1, ms / 1000))
    L.append("spr:saveAs([[%s]])" % out)
    lua = os.path.join(os.environ.get("TEMP", "."), "gen_%s.lua" % name)
    open(lua, 'w', encoding='utf-8').write("\n".join(L) + "\n")
    subprocess.run([ASEPRITE, "-b", "--script", lua], check=True)
    return out


def png(path, w, h, rgb_rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rgb_rows)
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def preview(path, sheets, scale=5, gap=3):
    """sheets: [(w, h, [piksel sözlüğü, ...])]. Her sheet bir satır grubu, her renk tonu bir satır."""
    bg = (0x1C, 0x20, 0x33)
    cw = max(len(f) * (w + gap) + gap for w, h, f in sheets)
    ch = sum((h + gap) * len(TINTS) + gap * 2 for w, h, f in sheets)
    canvas = [[bg for _ in range(cw)] for _ in range(ch)]
    oy = gap
    for w, h, frames in sheets:
        for tint in TINTS:
            for i, px in enumerate(frames):
                ox = gap + i * (w + gap)
                for (x, y), c in px.items():
                    col = PAL[c]
                    if c not in 'OE': col = tuple(v * t // 255 for v, t in zip(col, tint))
                    canvas[oy + y][ox + x] = col
            oy += h + gap
        oy += gap * 2
    rows = []
    for row in canvas:
        line = []
        for p in row: line += list(p) * scale
        for _ in range(scale): rows.append(line)
    png(path, cw * scale, ch * scale, rows)
