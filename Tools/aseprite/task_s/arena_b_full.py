# Çekirdek ve arena parçalarının bütün karelerini .aseprite dosyalarına yazan Lua'yı üretir. python arena_b_full.py <dump klasörü> <boş.json> <çıktı.lua>
from arena_b import *
LUA = sys.argv[3]
F_ = {'BossCekirdek': [R(g) for g in cek_f], 'FloorA': [floor(0)], 'FloorB': [floor(1)],
      'WallBlock': [hexs(wblock(), WR)], 'WallFace': [hexs(wface(), WR)], 'WallFrame': [hexs(wframe(), WR)],
      'NeonGate': [R(gate(s, f)) for s, f in (('open', 0), ('warn', 0), ('warn', 1), ('closed', 0), ('closed', 1))],
      'ColorBarrier': [R(barrier(f)) for f in range(4)], 'SpeedLane': [R(lane(f)) for f in range(4)],
      'SlidingBlock': [R(slider(a, c)) for a, c in ('GL', 'WW', 'LW')],
      'ElectricFloor': [R(shock(s, f)) for s, f in (('off', 0), ('warn', 0), ('warn', 1), ('on', 0), ('on', 1), ('on', 2))],
      'PitEdge': [R(pit(k)) for k in ('edge', 'out', 'in')]}
enc = lambda g: '"' + ''.join('......' if c is None else '%02x%02x%02x' % c for r in g for c in r) + '"'
open(LUA, 'w').write('local F={' + ','.join(f'{n}={{' + ','.join(enc(g) for g in v) + '}' for n, v in F_.items()) + '''}
local pc=app.pixelColor
for name,fr in pairs(F) do
  local sp=app.open(app.params.dir.."/"..name..".aseprite") if name=="WallFace" then sp:crop(0,0,24,8) end local w,h=sp.width,sp.height
  assert(sp.colorMode==ColorMode.RGB,name) assert(#fr[1]==w*h*6,name.." boyut") assert(#fr==#sp.frames,name.." kare") assert(#sp.layers==1,name)
  local ly=sp.layers[1]
  for i,s in ipairs(fr) do local im=Image(w,h) for k=0,w*h-1 do local c=s:sub(k*6+1,k*6+6) if c~="......" then
      im:drawPixel(k%w,k//w,pc.rgba(tonumber(c:sub(1,2),16),tonumber(c:sub(3,4),16),tonumber(c:sub(5,6),16),255)) end end
    local old=ly:cel(i) if old then sp:deleteCel(old) end sp:newCel(ly,i,im,Point(0,0)) end
  sp:saveAs(sp.filename) print(name.." "..#sp.frames) sp:close()
end
''')
