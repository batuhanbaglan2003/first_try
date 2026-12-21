
-- draw.py'nin yazdığı kareleri renklendirip önizleme gif ve png yapar
local out=app.params.out
local pc=app.pixelColor
local V={["#"]={20,22,31},W={242,242,242},L={201,204,217},G={138,143,168}}
local TINT={asker={228,59,68},nisanci={59,125,221}}
local BG=pc.rgba(16,17,28,255)
local function draw(img,s,x,y,t)
  for i=1,#s do local c=V[s:sub(i,i)] if c then
    local r,g,b=c[1],c[2],c[3] if t then r,g,b=r*t[1]//255,g*t[2]//255,b*t[3]//255 end
    img:drawPixel(x+(i-1)%24,y+(i-1)//24,pc.rgba(r,g,b,255)) end end end
local sp=Sprite(28*10+4,28*4+4) local im=Image(sp.width,sp.height) im:clear(BG)
for r,row in ipairs(STILL) do for c,s in ipairs(row) do draw(im,s,4+(c-1)*28,4+(r-1)*28,r<3 and TINT.asker or TINT.nisanci) end end
sp:newCel(sp.layers[1],1,im,Point(0,0)) sp:resize(sp.width*6,sp.height*6) sp:saveCopyAs(out.."/kareler.png") sp:close()
