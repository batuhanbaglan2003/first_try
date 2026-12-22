# Seçilen A efektlerini Aseprite dosyalarına yazar. python fx_full.py <dump klasörü> <çıktı.lua>
from fx_b import *
F = {'FxShockwave': [shockA(i) for i in range(5)], 'FxPunchCone': [coneA(i) for i in range(3)], 'FxAcidPool': [poolA(i) for i in range(5)],
     'FxVineWall': [warn(0, 'A'), warn(1, 'A'), vineA(0), vineA(1)], 'FxSporeBall': [spore(i, 'A') for i in range(5)]}
def enc(q): return '"' + ''.join('......' if c == '.' else PAL[c].lower() for r in q for c in r) + '"'
open(OUT, 'w').write('local F={' + ','.join(f'{n}={{w={len(v[0][0])},h={len(v[0])},' + ','.join(map(enc, v)) + '}' for n, v in F.items()) + '''}
local pc=app.pixelColor
for name,fr in pairs(F) do
  local sp=app.open(app.params.dir.."/"..name..".aseprite") local w,h=fr.w,fr.h
  assert(#fr==#sp.frames,name) assert(#sp.layers==1 and sp.layers[1].name=="Body",name)
  sp.width=w sp.height=h
  local ly=sp.layers[1]
  for i,s in ipairs(fr) do
    local im=Image(w,h) for k=0,w*h-1 do local c=s:sub(k*6+1,k*6+6) if c~="......" then im:drawPixel(k%w,k//w,pc.rgba(tonumber(c:sub(1,2),16),tonumber(c:sub(3,4),16),tonumber(c:sub(5,6),16),255)) end end
    local old=ly:cel(i) if old then sp:deleteCel(old) end sp:newCel(ly,i,im,Point(0,0)) end
  sp:saveAs(sp.filename) print(name.." "..sp.width.."x"..sp.height.." "..#sp.frames.." etiket "..#sp.tags) sp:close()
end
''')
