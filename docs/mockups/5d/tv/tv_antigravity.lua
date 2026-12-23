-- Old CRT Television sprite generator for Aseprite (48x48, 3/4 top-down cozy RPG style)
-- Usage:
--   "C:/Users/HP/Desktop/Aseprite-v1.3.18.2-Windows/Aseprite-v1.3.18.2-Windows/aseprite.exe" -b --script docs/mockups/5d/tv/tv_antigravity.lua
--
-- Outputs:
--   docs/mockups/5d/tv/tv_antigravity.aseprite
--   docs/mockups/5d/tv/tv_antigravity.png (frames 1 & 2 + ref_cocuk_1x.png, 8x nearest-neighbour on #A8693F)

local W, H = 48, 48

-- 10 colors total (<= 10), 3 tones per material, 1 px dark outline (#1C1420)
local PALETTE = {
  O = { 0x1C, 0x14, 0x20 }, -- 0: outline
  C = { 0xF2, 0xE8, 0xD5 }, -- 1: casing highlight (cream top / top-left)
  c = { 0xD8, 0xC5, 0xA8 }, -- 2: casing midtone (warm cream front)
  s = { 0xA8, 0x91, 0x76 }, -- 3: casing shadow (warm taupe bottom / right)
  B = { 0x4E, 0x58, 0x70 }, -- 4: bezel / metal highlight / static mid
  b = { 0x35, 0x3D, 0x52 }, -- 5: bezel / panel / feet midtone
  d = { 0x24, 0x28, 0x38 }, -- 6: dark glass / deep recess shadow
  g = { 0x93, 0xB8, 0xC8 }, -- 7: glass reflection / static cyan-blue
  W = { 0xE8, 0xF6, 0xFF }, -- 8: bright glare / static bluish-white
  R = { 0xD9, 0x5B, 0x5B }, -- 9: power button red accent
}

local PAL_ORDER = { "O", "C", "c", "s", "B", "b", "d", "g", "W", "R" }

-- Layer 1: "Body" (48x48, everything except the glass content)
-- Width = 40 px (x=4..43), standing on bottom edge (y=47), single chunky antenna (no insectoid look)
local BODY_ROWS = {
  "................................................", -- 00
  "................................................", -- 01
  "................................................", -- 02
  "................................................", -- 03
  "............................OOO.................", -- 04
  "...........................OWBO.................", -- 05
  "...........................OBbO.................", -- 06
  "..........................OBbOO.................", -- 07
  ".........................OBbO...................", -- 08
  "........................OBbO....................", -- 09
  ".....................OOOBbOO....................", -- 10
  "....................OBBbbbbO....................", -- 11
  "........OOOOOOOOOOOObbbbbbbBOOOOOOOOOOOO........", -- 12
  "......OOCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCOO......", -- 13
  ".....OCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCccO.....", -- 14
  "....OCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCcccO....", -- 15
  "....OCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCccO....", -- 16
  "....OcccccccccccccccccccccccccccccccccccccsO....", -- 17
  "....OccccccdddddddddddddddddddddddccccccccsO....", -- 18
  "....OccccddbbbbbbbbbbbbbbbbbbbbbbbddccccccsO....", -- 19
  "....OcccddbbdddddddddddddddddddbbbdddddddcsO....", -- 20
  "....Occcddb.....................bbdbbbbbbcsO....", -- 21
  "....Occcdd.......................bdbbCCbbcsO....", -- 22
  "....Occcdd.......................bdbbCcsbcsO....", -- 23
  "....Occcdd.......................bdbbcssbcsO....", -- 24
  "....Occcdd.......................bdbbbbbbcsO....", -- 25
  "....Occcdd.......................bdbbbbbbcsO....", -- 26
  "....Occcdd.......................bdbbCCbbcsO....", -- 27
  "....Occcdd.......................bdbbCsRRcsO....", -- 28
  "....Occcdd.......................bdbbssRRcsO....", -- 29
  "....Occcdd.......................bdbbbbbbcsO....", -- 30
  "....Occcdd.......................bdbbbbbbcsO....", -- 31
  "....Occcdd.......................bdbddddbcsO....", -- 32
  "....Occcdd.......................bdbddddbcsO....", -- 33
  "....Occcdd.......................bdbBBBBbcsO....", -- 34
  "....Occcdd.......................bdbddddbcsO....", -- 35
  "....Occcdd.......................bdbddddbcsO....", -- 36
  "....Occcdd.......................bdbbbbbbcsO....", -- 37
  "....OcccddB.....................BBdbbbbbbcsO....", -- 38
  "....OcccddBBBBBBBBBBBBBBBBBBBBBBBBddccccccsO....", -- 39
  "....OccccBBBBBBBBBBBBBBBBBBBBBBBBBBccccccssO....", -- 40
  "....OcsssssssssssssssssssssssssssssssssssssO....", -- 41
  ".....OssssssssssssssssssssssssssssssssssssO.....", -- 42
  "......OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO......", -- 43
  "........ObbddO....................ObbddO........", -- 44
  "........ObbddO....................ObbddO........", -- 45
  "........OddddO....................OddddO........", -- 46
  ".........OOOO......................OOOO.........", -- 47
}

-- Helper: screen mask matches the rounded glass opening in BODY_ROWS
-- Glass interior:
--   y=21: x=11..31 (21 px)
--   y=22..37: x=10..32 (23 px)
--   y=38: x=11..31 (21 px)
-- Wait: let's verify exact '.' positions in BODY_ROWS for y=21..38:
--   y=21: "....Occcddb" = 11 chars (x=0..10), then 21 dots (x=11..31), then "bbddbbbbccsO...." = 16 chars (x=32..47). Total = 48!
--   y=22..37: "....Occcdd" = 10 chars (x=0..9), then 23 dots (x=10..32), then "bdbb...csO...." = 15 chars (x=33..47). Total = 48!
--   y=38: "....OcccddB" = 11 chars (x=0..10), then 21 dots (x=11..31), then "BBdbbbbbbcsO...." = 16 chars (x=32..47). Total = 48!
local function inScreen(x, y)
  if y == 21 or y == 38 then
    return x >= 11 and x <= 31
  elseif y >= 22 and y <= 37 then
    return x >= 10 and x <= 32
  end
  return false
end

-- Frame 1 ("off"): dark glass with one simple chunky top-left reflection
local function buildScreenOff()
  local px = {}
  for y = 21, 38 do
    for x = 10, 32 do
      if inScreen(x, y) then
        local c = "d"
        -- Simple chunky curved reflection cluster near top-left (no stray pixels)
        if (y == 23 and x >= 13 and x <= 18) or
           (y == 24 and x >= 12 and x <= 16) or
           (y == 25 and x >= 12 and x <= 14) or
           (y == 26 and x >= 12 and x <= 13) then
          c = "g"
        end
        if (y == 23 and x >= 13 and x <= 16) or
           (y == 24 and x >= 12 and x <= 14) then
          c = "W"
        end
        px[y * W + x] = c
      end
    end
  end
  return px
end

-- Frames 2..4 ("on"): chunky bluish-white static on a 2x2 block grid (clusters >= 2x2 px)
-- Each pattern is 12 cols x 9 rows of 2x2 blocks covering x=10..33, y=21..38 (clipped to inScreen)
local STATIC_BLOCKS = {
  -- Frame 2
  {
    "gWWggBWWgBWW",
    "WWgBBWWWggBW",
    "BggWWgBBWWgg",
    "WWBBggWWgBWW",
    "ggWWBWWggWWB",
    "BWWggBWWBBgg",
    "WWggWWBggWWg",
    "gBWWBBWWgBWW",
    "WWgBggWWBBgg",
  },
  -- Frame 3
  {
    "BBggWWgBWWgg",
    "gWWBBggWWBWW",
    "WWgBWWggBBWW",
    "ggWWgBWWggBW",
    "BWWggWWBBWWg",
    "WWBBWWggWWgg",
    "ggBWWggWWBWW",
    "WWggBBWWgBgg",
    "gBWWggBWWgWW",
  },
  -- Frame 4
  {
    "WWBggWWBBggW",
    "ggWWgBWWggWW",
    "WWggWWBWWgBB",
    "gBWWBBggWWgg",
    "WWggBWWggWWB",
    "gWWBBggWWBWW",
    "BBWWgBWWggBW",
    "ggWWggBWWgWW",
    "WWBBWWggBBgg",
  },
}

local function buildScreenStatic(idx)
  local grid = STATIC_BLOCKS[idx]
  local px = {}
  for y = 21, 38 do
    local by = math.floor((y - 21) / 2) + 1
    local row = grid[by]
    for x = 10, 32 do
      if inScreen(x, y) then
        local bx = math.min(math.floor((x - 10) / 2) + 1, 11)
        local ch = row:sub(bx, bx)
        px[y * W + x] = ch
      end
    end
  end
  return px
end

local function rgba(ch)
  local rgb = PALETTE[ch]
  return app.pixelColor.rgba(rgb[1], rgb[2], rgb[3], 255)
end

local function drawRowsToImage(rows)
  local img = Image(W, H, ColorMode.RGB)
  for y = 0, H - 1 do
    local row = rows[y + 1]
    assert(#row == W, "Row " .. y .. " length is " .. #row .. ", expected " .. W)
    for x = 0, W - 1 do
      local ch = row:sub(x + 1, x + 1)
      if ch ~= "." then
        img:drawPixel(x, y, rgba(ch))
      end
    end
  end
  return img
end

local function drawMapToImage(pxMap)
  local img = Image(W, H, ColorMode.RGB)
  for k, ch in pairs(pxMap) do
    local y = math.floor(k / W)
    local x = k % W
    img:drawPixel(x, y, rgba(ch))
  end
  return img
end

-- Create 48x48 sprite with 10-color palette
local spr = Sprite(W, H, ColorMode.RGB)
local pal = Palette(#PAL_ORDER)
for i, ch in ipairs(PAL_ORDER) do
  local rgb = PALETTE[ch]
  pal:setColor(i - 1, Color{ r = rgb[1], g = rgb[2], b = rgb[3], a = 255 })
end
spr:setPalette(pal)

-- Layers: "Body" (bottom) and "Screen" (top)
local bodyLayer = spr.layers[1]
bodyLayer.name = "Body"
local screenLayer = spr:newLayer()
screenLayer.name = "Screen"

-- Create 4 frames total
for _ = 2, 4 do
  spr:newEmptyFrame()
end

local bodyImg = drawRowsToImage(BODY_ROWS)
local screenImgs = {
  drawMapToImage(buildScreenOff()),
  drawMapToImage(buildScreenStatic(1)),
  drawMapToImage(buildScreenStatic(2)),
  drawMapToImage(buildScreenStatic(3)),
}

for f = 1, 4 do
  spr:newCel(bodyLayer, f, bodyImg:clone(), Point(0, 0))
  spr:newCel(screenLayer, f, screenImgs[f], Point(0, 0))
  spr.frames[f].duration = (f == 1) and 0.25 or 0.12
end

-- Tags: "off" (frame 1), "on" (frames 2..4)
local tagOff = spr:newTag(1, 1)
tagOff.name = "off"
local tagOn = spr:newTag(2, 4)
tagOn.name = "on"

-- Resolve output paths relative to this script's directory
local scriptDir = app.fs.filePath(debug.getinfo(1, "S").source:sub(2))
local asePath = app.fs.joinPath(scriptDir, "tv_antigravity.aseprite")
local pngPath = app.fs.joinPath(scriptDir, "tv_antigravity.png")
local refPath = app.fs.joinPath(scriptDir, "ref_cocuk_1x.png")

spr:saveAs(asePath)

-- Build preview PNG: frames 1 and 2 side by side + character ref_cocuk_1x.png,
-- enlarged 8x with nearest neighbour on flat #A8693F background
local function compositeFrame(fIdx)
  local out = Image(W, H, ColorMode.RGB)
  for y = 0, H - 1 do
    for x = 0, W - 1 do
      local bp = bodyImg:getPixel(x, y)
      if app.pixelColor.rgbaA(bp) > 0 then
        out:drawPixel(x, y, bp)
      end
      local sp = screenImgs[fIdx]:getPixel(x, y)
      if app.pixelColor.rgbaA(sp) > 0 then
        out:drawPixel(x, y, sp)
      end
    end
  end
  return out
end

local f1Img = compositeFrame(1)
local f2Img = compositeFrame(2)
local charImg = Image{ fromFile = refPath }

local pad, gap = 8, 8
local prevW = pad + W + gap + W + gap + charImg.width + pad
local prevH = pad + H + pad
local bg = app.pixelColor.rgba(0xA8, 0x69, 0x3F, 255)

local prev1x = Image(prevW, prevH, ColorMode.RGB)
prev1x:clear(bg)

local function blit(dst, src, ox, oy)
  for y = 0, src.height - 1 do
    for x = 0, src.width - 1 do
      local p = src:getPixel(x, y)
      if app.pixelColor.rgbaA(p) > 0 then
        dst:drawPixel(ox + x, oy + y, p)
      end
    end
  end
end

local floorY = pad + H
blit(prev1x, f1Img, pad, floorY - H)
blit(prev1x, f2Img, pad + W + gap, floorY - H)
blit(prev1x, charImg, pad + W + gap + W + gap, floorY - charImg.height)

-- 8x nearest-neighbour upscale
local scale = 8
local prev8x = Image(prevW * scale, prevH * scale, ColorMode.RGB)
for y = 0, prevH - 1 do
  for x = 0, prevW - 1 do
    local p = prev1x:getPixel(x, y)
    for dy = 0, scale - 1 do
      for dx = 0, scale - 1 do
        prev8x:drawPixel(x * scale + dx, y * scale + dy, p)
      end
    end
  end
end

prev8x:saveAs(pngPath)
