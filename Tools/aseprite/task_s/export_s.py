# python export_s.py <Runner.txt> <Shooter.txt> <çıktı.lua> : kareleri var olan .aseprite dosyalarının Body katmanına yazan betik
# Etiketler, süreler, kare sayısı ve diğer katmanlar (Gun) aynı kalır. Betik --script-param dir=<klasör> içindeki kopyaya yazar.
import sys
out = sys.argv[3]
from draw import w1, w2, fr, s_death
from runner_a import FR
s = lambda g: '"' + ''.join(''.join(r) for r in g) + '"'
SH = {2: fr, 4: s_death[0], 5: s_death[1], 6: s_death[2], 7: s_death[3], 8: w1, 9: w2}
L = 'local F={Runner={' + ','.join(f'[{i}]={s(g)}' for i, g in enumerate(FR)) + '},Shooter={' + ','.join(f'[{i}]={s(g)}' for i, g in SH.items()) + '}}\n'
L += '''local pc=app.pixelColor
local V={["#"]=pc.rgba(20,22,31,255),W=pc.rgba(242,242,242,255),L=pc.rgba(201,204,217,255),G=pc.rgba(138,143,168,255),D=pc.rgba(74,79,110,255)}
for name,fr in pairs(F) do
  local sp=app.open(app.params.dir.."/"..name..".aseprite") local n,t=#sp.frames,#sp.tags
  local body for _,l in ipairs(sp.layers) do if l.name=="Body" then body=l end end
  for i,s in pairs(fr) do local im=Image(24,24)
    for k=1,576 do local c=V[s:sub(k,k)] if c then im:drawPixel((k-1)%24,(k-1)//24,c) end end
    -- tam boy kare: Unity'deki sprite yerleri değişmesin
    local old=body:cel(i+1) if old then sp:deleteCel(old) end sp:newCel(body,i+1,im,Point(0,0)) end
  assert(n==#sp.frames and t==#sp.tags) sp:saveAs(sp.filename) sp:close() print(name.." "..n.." kare "..t.." etiket")
end
'''
open(out, 'w').write(L)
