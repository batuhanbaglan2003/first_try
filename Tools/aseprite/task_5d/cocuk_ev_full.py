# Kapşonlu ev çocuğu: bütün kareler. python cocuk_ev_full.py <önizleme klasörü> <çıktı.lua>
# Sonra: aseprite -b --script-param dir=<klasör> --script <çıktı.lua>  -> PlayerHome (renkli), PlayerHomeWhite (beyaz)
import sys
from cocuk_ev import *
LUA = sys.argv[2]; F, SD, BK = B['f'], B['s'], B['b']
RL = [SL[0], SL[1], R("....#de##dd#.... ...#kk#..#sk#... ..#GGG#...#wwG#. ..####.....####."), R(".....#ddde#..... ....#sk#kk#..... ....#wwG#GGG#... ....####.####...")]
hide = lambda b: [r.replace('#s#', '#b#') for r in b]          # taşırken yan eller görünmez
SDc = [r.replace('ass', 'aaa') for r in SD]
SBOX, SARM = R("######### #yqwwqqQ# #qqwwqqQ# #qqqqqqQ# #qQQQQQQ# #########"), R("#### bass ####")
BBOX = R("################ #yqqqqqqqqqqqqQ# #qqqqqqqqqqqqqQ# #qqqqqqqqqqqqqQ# #QQQQQQQQQQQQQQ# ################")
def fb(h, b, k, carry=None): # k: 0 sol adım, 1 dik, 2 sağ adım
    d = 0 if k == 1 else 1; b = hide(b) if carry else b
    legs = [(b, 14)] if k == 1 else [(b[:6], 14), (LEG[k // 2], 20)]
    p = [(BBOX, 14 + d, 0)] if carry == 'b' else []
    p += legs + [(HA[h], 1 + d)]
    if carry == 'f': p += [(BOX, 14 + d, 2), (["#ss#"], 18 + d, 1), (["#ss#"], 18 + d, 11)]
    return fig(*p)
def sd(i, carry=False):
    d = 1 - i % 2; b = SDc if carry else SD
    return fig((b[:6], 14 + d), (RL[i], 20), (HA['s'], 1 + d), *([(SBOX, 14 + d, 7), (SARM, 17 + d, 5)] if carry else []))
def stand(v, d, carry=False): # nefes: yalnız baş (ve paket) iner
    b = {'f': F, 'b': BK, 's': SD}[v]; p = []
    if carry: b = SDc if v == 's' else hide(b)
    if carry and v == 'b': p.append((BBOX, 14 + d, 0))
    p += [(b, 14), (HA[v], 1 + d)]
    if carry and v == 'f': p += [(BOX, 14 + d, 2), (["#ss#"], 18 + d, 1), (["#ss#"], 18 + d, 11)]
    if carry and v == 's': p += [(SBOX, 14 + d, 7), (SARM, 17 + d, 5)]
    return fig(*p)
SIT = R("..##dddddddd##.. .#wwddeeeeddww#. .##############.")
T = [(f'idle_{n}', [stand(v, 0), stand(v, 1)]) for n, v in (('down', 'f'), ('up', 'b'), ('side', 's'))]
T += [('walk_down', [fb('f', F, k) for k in (0, 1, 2, 1)]), ('walk_up', [fb('b', BK, k) for k in (0, 1, 2, 1)]), ('walk_side', [sd(i) for i in range(4)])]
T += [(f'carry_{n}', [stand(v, 0, True), stand(v, 1, True)]) for n, v in (('down', 'f'), ('up', 'b'), ('side', 's'))]
T += [('carrywalk_down', [fb('f', F, k, 'f') for k in (0, 1, 2, 1)]), ('carrywalk_up', [fb('b', BK, k, 'b') for k in (0, 1, 2, 1)]), ('carrywalk_side', [sd(i, True) for i in range(4)])]
T += [('use_down', [fig((hide(F), 14), (HA['f'], 2), (["##aa##aa##", ".#ss##ss#."], 17, 3))]),
      ('use_up', [fig((BK[:4] + [BK[4][:11] + '##...'] + BK[5:], 14), (["#ss#", "#aa#", "#aa#", "#ab#"], 11, 12), (HA['b'], 1))]),
      ('use_side', [fig((SDc, 14), (HA['s'], 1), (R("####### baaass# #######"), 15, 8))]),
      ('sit', [fig((BK[:5], 17), (SIT, 21), (HA['b'], 4)), fig((BK[:5], 17), (SIT, 21), (HA['b'], 5))])]
FR = [f for _, l in T for f in l]
rows_ = [T[0:3], T[3:6], T[6:9], T[9:12], T[12:]]
px = sheet(12 * 21 + 8, len(rows_) * 34 + 3)
for j, l in enumerate(rows_):
    fs = [f for _, q in l for f in q]; white = j == 9
    floor(px, 3, 3 + j * 34, 12 * 21 + 2, 31, 'A8693F')
    for i, g in enumerate(fs): put(px, g, 6 + i * 21, 6 + j * 34, {**BASE, **COL['B']})
    if j in (0, 4): # boş kalan yerde beyaz hâli
        for i, g in enumerate(fs[:12 - len(fs)]): put(px, g, 6 + (len(fs) + i) * 21, 6 + j * 34, {**WHITE, **WCOL['B']})
save(px, 'cocuk_tum_kareler', 5)
enc = lambda g, p: '"' + ''.join('......' if c == '.' else p[c] for r in g for c in r) + '"'
n, tags = 1, []
for t, l in T: tags.append(f'{{"{t}",{n},{n + len(l) - 1}}}'); n += len(l)
P2 = {'PlayerHome': {**BASE, **COL['B']}, 'PlayerHomeWhite': {**WHITE, **WCOL['B']}}
open(LUA, 'w').write('local T={' + ','.join(tags) + '}\nlocal F={' + ','.join(f'{k}={{' + ','.join(enc(g, p) for g in FR) + '}' for k, p in P2.items()) + '''}
local pc=app.pixelColor
for name,fr in pairs(F) do local sp=Sprite(16,24) sp.layers[1].name="Body"
  while #sp.frames<#fr do sp:newEmptyFrame() end
  for i,s in ipairs(fr) do local im=Image(16,24) for k=0,383 do local c=s:sub(k*6+1,k*6+6) if c~="......" then im:drawPixel(k%16,k//16,pc.rgba(tonumber(c:sub(1,2),16),tonumber(c:sub(3,4),16),tonumber(c:sub(5,6),16),255)) end end
    local o=sp.layers[1]:cel(i) if o then sp:deleteCel(o) end sp:newCel(sp.layers[1],i,im,Point(0,0)) sp.frames[i].duration=0.12 end
  for _,t in ipairs(T) do local g=sp:newTag(t[2],t[3]) g.name=t[1] if t[1]:find("^idle") or t[1]:find("^carry_") or t[1]=="sit" then for i=t[2],t[3] do sp.frames[i].duration=0.5 end end end
  sp:saveAs(app.params.dir.."/"..name..".aseprite") print(name.." "..#sp.frames.." "..#sp.tags) sp:close() end
''')
