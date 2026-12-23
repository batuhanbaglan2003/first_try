# Çocuğun ev hali taslakları (A pijama, B kapşonlu, C büyük tişört). python cocuk_ev.py <çıktı klasörü>
# Kafa oyundaki çocuğun kafasıyla aynı (task_s/player_b.py HA), gövde ayakları 16x24 karede aynı yerde.
import re, struct, sys, zlib
OUT = sys.argv[1]
src = open('Tools/aseprite/task_s/player_b.py', encoding='utf-8').read()
HA = {k: v.strip('\n').split('\n') for k, v in zip('fsb', re.search(r'HA = dict\(f="""(.*?)""", s="""(.*?)""", b="""(.*?)"""\)', src, re.S).groups())}
X = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
R = lambda t: t.split()
BASE = {'#': '1C1420', 'W': 'F4CDA6', 'L': 'D9A27E', 'D': '6E4229', 'H': '9A6238', 'K': '4A2A20', 'P': 'E58A7C', 's': 'F4CDA6', 'k': 'D9A27E', 'w': 'F3EEE2', 'G': 'BDB4AC', 'q': 'C98F54', 'Q': '9C6838', 'y': 'EBCB92'}
WHITE = {'#': '14161F', 'W': 'F2F2F5', 'L': 'C6C9DA', 'D': '4A5070', 'H': '6B7194', 'K': '343853', 'P': 'E8A0A8', 's': 'F2F2F5', 'k': 'C6C9DA', 'w': 'F2F2F5', 'G': '9297B4', 'q': 'C6C9DA', 'Q': '9297B4', 'y': 'F2F2F5'}
COL = {'A': dict(a='8FB4D8', b='6388B4', c='EEF3F6', d='8FB4D8', e='6388B4', f='A5533F', g='74352D'),
       'B': dict(a='E39A45', b='B86C30', c='F6E3BE', d='4C5876', e='353E5A'),
       'C': dict(a='EFE6D2', b='C4B49C', t='4A4458', v='8CD0C8', d='5C8A80', e='3F655F')}
WCOL = {'A': dict(a='F2F2F5', b='C6C9DA', c='9297B4', d='F2F2F5', e='C6C9DA', f='6B7194', g='4A5070'),
        'B': dict(a='F2F2F5', b='C6C9DA', c='9297B4', d='4A5070', e='343853'),
        'C': dict(a='F2F2F5', b='C6C9DA', t='4A5070', v='C6C9DA', d='6B7194', e='4A5070')}
BODY = {
 'A': dict(f=R("...#bacaacab#... ..#abacaacaba#.. ..#abacaacaba#.. ..#abbcbbcbba#.. ..#s#acaaca#s#.. ...##bcbbcb##... ....#ae##ae#.... ....#ac##ac#.... ...#ffg##ffg#... ...####..####..."),
           s=R("....#acaaca#.... ....#acaaca#.... ....#acabca#.... ....#acabcb#.... ....#bcsscb#.... ....#acaacb#.... .....#acae#..... .....#aca#...... .....#fffg#..... .....######.....")),
 'B': dict(f=R("...#baccccab#... ..#abacaacaba#.. ..#abacaacaba#.. ..#abaaaaaaba#.. ..#s#bbbbbb#s#.. ...##dddddd##... ....#de##de#.... ....#sk##sk#.... ...#wwG##wwG#... ...####..####..."),
           s=R("...##aaaaca#.... ..#abaaaaca#.... ..#bb#aabaa#.... ...###aabaa#.... ....#bassbb#.... ....#dddde#..... .....#dde#...... .....#sk#....... .....#wwwG#..... .....######....."),
           b=R("...#abbbbbba#... ..#aabaaaabaa#.. ..#aabbaabbaa#.. ..#abaabbaaba#.. ..#s#bbbbbb#s#.. ...##dddddd##... ....#de##de#.... ....#sk##sk#.... ...#wwG##wwG#... ...####..####...")),
 'C': dict(f=R("...#baaaaaab#... ..#abaaaaaaba#.. ..#b#atttta#b#.. ..#s#atvvta#s#.. ..#s#atttta#s#.. ...##baaaab##... ....#de##de#.... ....#de##de#.... ...#wwG##wwG#... ...####..####..."),
           s=R("....#aaaaaa#.... ....#abbaaa#.... ....#abbatt#.... ....#assatv#.... ....#askatt#.... ....#baaaab#.... .....#dde#...... .....#dde#...... .....#wwwG#..... .....######.....")),
}
BODY['A']['b'] = BODY['A']['f']
BODY['C']['b'] = [r.replace('tttt', 'aaaa').replace('tvvt', 'aaaa') for r in BODY['C']['f']]
def fig(*parts):
    g = [['.'] * 16 for _ in range(24)]
    for rows, y, *x in parts:
        x = x[0] if x else 0
        for j, r in enumerate(rows):
            assert len(r) + x <= 16 and (x or len(r) == 16), (len(r), r)
            for i, c in enumerate(r):
                if c != '.' and 0 <= y + j < 24: g[y + j][x + i] = c
    return g
pose = lambda o, v: fig((BODY[o][v], 14), (HA[v], 1))
# hareketler: seçenekten bağımsız kalsın diye B gövdesiyle denendi
B = BODY['B']
LEG = [R("....#de##de#.... ....#sk##wwG#... ...#wwG#.####... ...####........."), R("....#de##de#.... ...#wwG##sk#.... ...####.#wwG#... .........####...")]
SL = [R("....#dd##de#.... ...#sk#..#sk#... ..#wwG#...#wwG#. ..####.....####."), R(".....#ddde#..... .....#sksk#..... ....#wG##wwG#... ....###..####...")]
BOX = R("############ #yqqqwwqqqQ# #qqqqwwqqqQ# #qqqqwwqqqQ# #qqqqqqqqqQ# #qQQQQQQQQQ# ############")
ACT = [
 fig((B['f'][:6], 14), (LEG[0], 20), (HA['f'], 2)), fig((B['f'][:6], 14), (LEG[1], 20), (HA['f'], 2)),
 fig((B['s'][:6], 15), (SL[0], 20), (HA['s'], 2)), fig((B['s'][:6], 14), (SL[1], 20), (HA['s'], 1)),
 fig((B['f'], 14), (HA['f'], 1), (BOX, 14, 2), (["#ss#"], 18, 1), (["#ss#"], 18, 11)),
 fig((B['s'], 14), (HA['s'], 1), (R("######### #yqwwqqQ# #qqwwqqQ# #qqqqqqQ# #qQQQQQQ# #########"), 14, 7), (R("#### bass ####"), 17, 5)),
 fig((B['s'], 14), (HA['s'], 1), (R("####### baaass# #######"), 15, 8)),
 fig((B['b'][:5], 17), (R("..##dddddddd##.. .#wwddeeeeddww#. .##############."), 21), (HA['b'], 4)),
]
def png(path, px):
    raw = b''.join(b'\0' + bytes(int(v) for p in r for v in p) for r in px); ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', len(px[0]), len(px), 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 9)) + ch(b'IEND', b''))
GL = dict(A=".#. #.# ### #.# #.#", B="##. #.# ##. #.# ##.", C=".## #.. #.. #.. .##")
def floor(px, x, y, w, h, c):
    for j in range(h):
        for i in range(w):
            q = j // 8; k = .78 if j % 8 == 0 or (i + q * 37) % 46 == 0 else 1 + ((q * 7 + (i + q * 37) // 46 * 3) % 5 - 2) * .04
            px[y + j][x + i] = tuple(min(255, v * k) for v in X(c))
def put(px, g, x, y, pal, shade=True):
    if shade:
        for j in range(3):
            for i in range(12 - 2 * abs(j - 1)): yy, xx = y + 22 + j, x + 2 + abs(j - 1) + i; px[yy][xx] = tuple(v * .6 for v in px[yy][xx])
    for j, r in enumerate(g):
        for i, c in enumerate(r):
            if c != '.': px[y + j][x + i] = X(pal[c])
def save(px, n, k): png(f'{OUT}/{n}.png', [[p for p in r for _ in range(k)] for r in px for _ in range(k)]); print(n)
def sheet(w, h): return [[X('15131C')] * w for _ in range(h)]
if __name__ != "__main__": sheets = False
else: sheets = True
px = sheet(190, 72)
for i, o in enumerate('ABC'):
    x = 4 + i * 62
    floor(px, x, 4, 58, 31, 'A8693F'); floor(px, x, 37, 58, 31, '2E2F4A')
    for j, r in enumerate(GL[o].split()):
        for m, c in enumerate(r):
            if c == '#': px[6 + j][x + 2 + m] = X('FFF2D8')
    for n, v in enumerate('fsb'):
        put(px, pose(o, v), x + 4 + n * 18, 7, {**BASE, **COL[o]}); put(px, pose(o, v), x + 4 + n * 18, 40, {**WHITE, **WCOL[o]})
if sheets: save(px, 'cocuk_secenekler', 7)
px = sheet(8 * 21 + 6, 39); floor(px, 3, 4, 8 * 21, 31, 'A8693F')
for i, g in enumerate(ACT): put(px, g, 6 + i * 21, 7, {**BASE, **COL['B']})
if sheets: save(px, 'cocuk_hareketler', 7)
