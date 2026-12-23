-- boss_rooms.py'nin PNG'lerinden iki katmanlı (Floor, Wall) .aseprite dosyaları yapar. src=, dir=
for _,n in ipairs{"Dev","Vezir","Yarisci","Mantar","Cekirdek"} do
  local sp=Sprite(608,384,ColorMode.RGB) sp.layers[1].name="Floor" sp:newLayer().name="Wall"
  for _,l in ipairs(sp.layers) do if l:cel(1) then sp:deleteCel(l,1) end
    sp:newCel(l,1,Image{fromFile=app.params.src.."/BossRoom"..n.."_"..l.name..".png"},Point(0,0)) end
  sp:saveAs(app.params.dir.."/BossRoom"..n..".aseprite") print(n) sp:close()
end
