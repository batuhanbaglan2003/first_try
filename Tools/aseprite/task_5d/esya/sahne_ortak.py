# Ara sahne taslaklarının ortak işleri: Unity'deki .aseprite karelerini okur, kareleri GIF yapar
import glob, os, subprocess, sys
from ortak import ASE, png
TMP = sys.argv[1]
def big(px, path, k): png(path, [[p for p in r for _ in range(k)] for r in px for _ in range(k)])
def sheet(name, w): # aseprite karelerini saydamıyla okur: [{(x, y): renk}]
    p = f'{TMP}/{name}.lua'; open(p, 'w').write(f'''local s=app.open("Assets/Art/Aseprite/{name}.aseprite") for f=1,#s.frames do local im=Image(s.spec) im:drawSprite(s,f) local t={{}}
for it in im:pixels() do local v=it() if s.colorMode==ColorMode.INDEXED then local c=Color{{index=v}} v=(v==s.transparentColor) and 0 or app.pixelColor.rgba(c.red,c.green,c.blue,c.alpha) end if app.pixelColor.rgbaA(v)>0 then t[#t+1]=it.x..","..it.y..","..app.pixelColor.rgbaR(v)..","..app.pixelColor.rgbaG(v)..","..app.pixelColor.rgbaB(v) end end print("F"..table.concat(t,";")) end''')
    r = subprocess.run([ASE, '-b', '--script', p], capture_output=True, text=True); out = []
    for l in r.stdout.splitlines():
        if l.startswith('F'): out.append({(int(a), int(b)): (int(x), int(y), int(z)) for a, b, x, y, z in (q.split(',') for q in l[1:].split(';') if q)})
    return out
def gif(FR, path, ks=2, dur=.1):
    for f in glob.glob(TMP + '/s_*.png'): os.remove(f)
    for i, px in enumerate(FR): big(px, f'{TMP}/s_{i:03d}.png', 1)
    lua = f'local s=app.open("{TMP}/s_000.png") for _,f in ipairs(s.frames) do f.duration={dur} end s:resize(s.width*{ks},s.height*{ks}) app.command.ChangePixelFormat{{format="indexed",dithering="none"}} s:saveCopyAs("{path}") print(#s.frames)'
    open(TMP + '/g.lua', 'w').write(lua); r = subprocess.run([ASE, '-b', '--script', TMP + '/g.lua'], capture_output=True, text=True); print(r.stdout, r.stderr, os.path.getsize(path) // 1024, 'KB')
