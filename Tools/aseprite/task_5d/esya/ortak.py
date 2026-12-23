# Eşya çizimi ortak araçları: harf ızgarası, oval kutu, kontur, .aseprite ve önizleme çıktısı
import os, struct, subprocess, sys, zlib
ASE = 'C:/Users/HP/Desktop/Aseprite-v1.3.18.2-Windows/Aseprite-v1.3.18.2-Windows/aseprite.exe'
X = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
class G:
    def __init__(s, w, h): s.w, s.h, s.g = w, h, [['.'] * w for _ in range(h)]
    def p(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.g[y][x] = c
    def r(s, x, y, w, h, c):
        for j in range(h):
            for i in range(w): s.p(x + i, y + j, c)
    def rr(s, x, y, w, h, c, ins=(2, 1), bot=None): # köşesi yuvarlak kutu; ins: üst satırların içerlek payı
        bot = ins if bot is None else bot
        for j in range(h):
            k = max(ins[j] if j < len(ins) else 0, bot[h - 1 - j] if h - 1 - j < len(bot) else 0)
            s.r(x + k, y + j, w - 2 * k, 1, c)
    def art(s, x, y, t):
        for j, row in enumerate(t.split()):
            for i, c in enumerate(row):
                if c != '.': s.p(x + i, y + j, c)
    def over(s, o):
        for y in range(s.h):
            for x in range(s.w):
                if o.g[y][x] != '.': s.g[y][x] = o.g[y][x]
        return s
    def outline(s, c='#'):
        a = [r[:] for r in s.g]
        for y in range(s.h):
            for x in range(s.w):
                if a[y][x] == '.' and any(0 <= y + d < s.h and 0 <= x + e < s.w and a[y + d][x + e] not in '.' for d, e in ((0, 1), (0, -1), (1, 0), (-1, 0))): s.g[y][x] = c
        return s
def png(path, px):
    raw = b''.join(b'\0' + bytes(int(v) for p in r for v in p) for r in px); ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', len(px[0]), len(px), 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 9)) + ch(b'IEND', b''))
def aseprite(path, w, h, layers, tags, pal): # layers: [(ad, [kare, ...])], tags: [(ad, ilk, son, süre)]
    n = len(layers[0][1]); enc = lambda g: '"' + ''.join(''.join(r) for r in g.g) + '"'
    lua = 'local P={' + ','.join(f'["{k}"]={{{",".join(map(str, X(v)))}}}' for k, v in pal.items()) + '}\n' + f'local W,H,N={w},{h},{n}\nlocal L={{' + ','.join('{"%s",{%s}}' % (a, ','.join(enc(g) for g in f)) for a, f in layers) + '}\nlocal T={' + ','.join('{"%s",%d,%d,%s}' % t for t in tags) + '''}
local s=Sprite(W,H) while #s.frames<N do s:newEmptyFrame() end
for i,l in ipairs(L) do local y=i==1 and s.layers[1] or s:newLayer() y.name=l[1]
 for f=1,N do local im=Image(W,H) for k=0,W*H-1 do local c=P[l[2][f]:sub(k+1,k+1)] if c then im:drawPixel(k%W,k//W,app.pixelColor.rgba(c[1],c[2],c[3],255)) end end
 local o=y:cel(f) if o then s:deleteCel(o) end s:newCel(y,f,im,Point(0,0)) end end
for _,t in ipairs(T) do local g=s:newTag(t[2],t[3]) g.name=t[1] for f=t[2],t[3] do s.frames[f].duration=t[4] end end
s:saveAs(app.params.out) s:close()'''
    p = os.path.splitext(path)[0] + '_tmp.lua'; open(p, 'w', encoding='utf-8').write(lua); r = subprocess.run([ASE, '-b', '--script-param', 'out=' + path, '--script', p], capture_output=True, text=True); os.remove(p); print(r.stdout, r.stderr, os.path.exists(path))
def preview(path, items, pal, k=8, bg='A8693F', w=None, h=None, floor=2): # items: [(ızgara, palet|None)] hepsi aynı zemine basar
    w = 4 + sum(g.w + 4 for g, _ in items); h = max(g.h for g, _ in items) + 6; px = [[X(bg)] * w for _ in range(h)]; x0 = 4
    for g, p in items:
        for y in range(g.h):
            for x in range(g.w):
                if g.g[y][x] != '.': px[h - floor - g.h + y][x0 + x] = X((p or pal)[g.g[y][x]])
        x0 += g.w + 4
    png(path, [[c for c in r for _ in range(k)] for r in px for _ in range(k)])
def kid(): # kapşonlu çocuk, ev taslağıyla aynı kare
    old = sys.argv; sys.argv = ['x', '.']; sys.path.insert(0, 'Tools/aseprite/task_5d'); import cocuk_ev as c; sys.argv = old
    g = G(16, 24); g.g = c.pose('B', 'f'); return g, {**c.BASE, **c.COL['B']}
