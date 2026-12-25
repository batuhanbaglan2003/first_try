# Yarışçı ve Mantar parçaları -> Assets/Resources
#  BossBits.png'ye 3. kare: lastik (24x24)   (önce boss_parca.py çalışır)
#  BossShroomParts.png: 4 kare 48x48: şapka, şapkasız gövde x2 (BossShroom.aseprite'tan kesilir), oyuk
#  BossIsland.png: 96x96 yosunlu taş ada    BossAcid.png: 4 kare 64x64 döşenen asit
# Kullanım: python boss_parca2.py <aseprite.exe>
import math, random, struct, subprocess, sys, tempfile, os, zlib
R = 'Assets/Resources/'
def png(path, w, h, px):
    raw = b''.join(b'\0' + b''.join(bytes(px.get((x, y), (0, 0, 0, 0))) for x in range(w)) for y in range(h))
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b''))
def load(path):  # süzgeçsiz (filtre 0) RGBA okur: yalnız kendi yazdığımız dosyalar
    b = open(path, 'rb').read(); w, h = struct.unpack('>II', b[16:24]); i = 8; d = b''
    while i < len(b):
        n = struct.unpack('>I', b[i:i+4])[0]
        if b[i+4:i+8] == b'IDAT': d += b[i+8:i+8+n]
        i += 12 + n
    d = zlib.decompress(d); s = w * 4 + 1
    return w, h, {(x, y): tuple(d[y*s+1+x*4:y*s+5+x*4]) for y in range(h) for x in range(w) if d[y*s+4+x*4]}
g = lambda v: (v, v, v, 255)
INK = g(24)

# --- lastik
w, h, px = load(R + 'BossBits.png')
px = {k: v for k, v in px.items() if k[0] < 48}
for y in range(24):
    for x in range(24):
        dx, dy = x - 11.5, y - 11.5; r = math.hypot(dx, dy); a = math.degrees(math.atan2(dy, dx))
        if r > 11.3 or r < 3.2: continue
        lit = (-dx - dy) / 16
        if r > 10.2: v = 24 if int((a + 180) / 18) % 2 else 70      # diş
        elif r > 6.6: v = 88 + 40 * lit                             # lastik
        elif r > 5.6: v = 24
        else: v = 200 + 45 * lit                                    # jant
        px[48 + x, y] = g(max(0, min(255, int(v))))
png(R + 'BossBits.png', 72, 24, px)

# --- Mantar
lua = '''local s=app.open("Assets/Art/Aseprite/BossShroom.aseprite") for f=1,2 do local im=Image(s.spec) im:drawSprite(s,f)
for it in im:pixels() do local v=it() if s.colorMode==ColorMode.INDEXED then local c=Color{index=v} v=(v==s.transparentColor) and 0 or app.pixelColor.rgba(c.red,c.green,c.blue,c.alpha) end
if app.pixelColor.rgbaA(v)>0 then print(f..","..it.x..","..it.y..","..app.pixelColor.rgbaR(v)..","..app.pixelColor.rgbaG(v)..","..app.pixelColor.rgbaB(v)) end end end'''
f = os.path.join(tempfile.mkdtemp(), 'a.lua'); open(f, 'w').write(lua)
fr = [{}, {}]
for l in subprocess.run([sys.argv[1], '-b', '-script', f], capture_output=True, text=True).stdout.split():
    n, x, y, *c = map(int, l.split(',')); fr[n - 1][x, y] = (*c, 255)
out = {}
def rows(d, y): return [x for x in range(48) if (x, y) in d]
for n, d in enumerate(fr):
    top = min(y for _, y in d)
    # şapkanın bittiği satır: tepeden sonra genişliğin birden daraldığı yer
    y = top + 12
    while len(rows(d, y)) > 30 and y < 40: y += 1
    neck = y
    print('kare', n, 'tepe', top, 'boyun', neck)
    if n == 0:
        for (x, yy), c in d.items():
            if yy < neck: out[x, yy - top + (48 - (neck - top)) // 2] = c
    for (x, yy), c in d.items():
        if yy >= neck: out[48 * (n + 1) + x, yy] = c
    # kel tepe: gövdenin boynundan yukarı yuvarlak
    xs = [x for x in range(12, 36) if (x, neck + 1) in d]
    L, Rr = 12, 35
    H = 8
    for k in range(H + 1):
        yy = neck - k
        half = (Rr - L + 1) / 2 * math.sqrt(max(0, 1 - (k / (H + 0.6)) ** 2)); mid = (L + Rr + 1) / 2
        a, b = round(mid - half), round(mid + half) - 1
        for x in range(a, b + 1):
            edge = x in (a, b) or k == H
            out[48 * (n + 1) + x, yy] = (20, 22, 31, 255) if edge else (242, 242, 242, 255) if x < mid - 3 and k > 2 else (201, 204, 217, 255) if x < mid + 5 else (139, 143, 168, 255)
# --- oyuk (yandan basık çukur, kenarında toprak)
rnd = random.Random(4)
rim = [rnd.uniform(-1.2, 1.2) for _ in range(24)]
for y in range(48):
    for x in range(48):
        dx, dy = x - 23.5, (y - 23.5) * 1.7
        a = math.atan2(dy, dx); r = math.hypot(dx, dy) + rim[int((a + math.pi) / (2 * math.pi) * 24) % 24]
        if r > 22: continue
        if r > 20.8: c = (20, 22, 31, 255)
        elif r > 16: c = g(190 if dy < 0 else 120) if (x * 7 + y * 13) % 5 else g(90)
        elif r > 14.5: c = g(45)
        else: c = (12, 14, 16, 255)
        out[144 + x, y] = c
png(R + 'BossShroomParts.png', 192, 48, out)

# --- ada: yosunlu taş levha
rnd = random.Random(11); px = {}
wob = [rnd.uniform(-2.5, 1.5) for _ in range(28)]
seeds = [(rnd.uniform(4, 92), rnd.uniform(4, 92), rnd.randint(-10, 10)) for _ in range(22)]
moss = [(rnd.uniform(10, 86), rnd.uniform(10, 86), rnd.uniform(4, 10)) for _ in range(9)]
for y in range(96):
    for x in range(96):
        dx, dy = x - 47.5, y - 47.5; a = (math.atan2(dy, dx) + math.pi) / (2 * math.pi) * 28
        i = int(a) % 28; t = a - int(a); r = math.hypot(dx, dy) - (wob[i] * (1 - t) + wob[(i + 1) % 28] * t)
        if r > 45: continue
        if r > 43.5: px[x, y] = (22, 28, 24, 255); continue
        ds = sorted((math.hypot(x - sx, y - sy), sh) for sx, sy, sh in seeds)
        v = 104 + ds[0][1]
        if ds[1][0] - ds[0][0] < 1.6: v = 62          # taş aralığı
        elif r > 40: v += 26 if dx + dy < 0 else -22  # pah
        c = [v, v + 4, v - 4]
        if any(math.hypot(x - mx, y - my) < mr + rnd.uniform(-1.5, 1) for mx, my, mr in moss): c = [int(v * .62), int(v * .95), int(v * .5)]
        px[x, y] = (*[max(0, min(255, int(q))) for q in c], 255)
png(R + 'BossIsland.png', 96, 96, px)

# --- asit: 4 kare, kenarları birleşen. Sakin dursun (üstünde mermi okunacak): az ve soluk kabarcık
rnd = random.Random(7); px = {}; W = 64
bub = [(rnd.randrange(W), rnd.randrange(W), rnd.randrange(4), rnd.choice((1, 2, 3))) for _ in range(6)]
for f in range(4):
    for y in range(W):
        for x in range(W):
            p = 2 * math.pi / W
            n = math.sin(p * (x + 2 * y) + f * math.pi / 2) + math.sin(p * (3 * x - y) - f * math.pi / 2) + math.sin(p * 2 * y + f * math.pi)
            v = 122 if n > 1.5 else 106 if n > 0 else 94
            px[f * W + x, y] = g(v)
    for bx, by, ph, br in bub:
        k = (f + ph) % 4
        if k == 3: continue
        rr = br * (k + 1) / 3
        for y in range(-4, 5):
            for x in range(-4, 5):
                q = math.hypot(x, y)
                if q <= rr + .3: px[f * W + (bx + x) % W, (by + y) % W] = g(165 if q > rr - .8 else 120)
png(R + 'BossAcid.png', W * 4, W, px)
