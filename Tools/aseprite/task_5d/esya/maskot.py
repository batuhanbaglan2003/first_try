# Çakma oyun kahramanı (maskot) taslakları. python Tools/aseprite/task_5d/esya/maskot.py → docs/mockups/5d/maskot/
import os, sys, zlib, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from donus import load, child
X = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
OUT = 'docs/mockups/5d/maskot/'
W, H, OX, OY = 40, 42, 9, 11 # tuval; çizimin sol üstü
def grid(half, last=True): # sol yarı → ayna
    g = {}
    for y, r in enumerate(half):
        for x, ch in enumerate(r):
            if ch != '.': g[OX + x, OY + y] = ch; g[OX + 21 - x, OY + y] = ch
    return g
def put(g, x, y, rows, flip=False):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r[::-1] if flip else r):
            if ch == '_': g.pop((OX + x + i, OY + y + j), None)
            elif ch != '.': g[OX + x + i, OY + y + j] = ch
def shift(g, dy, f=lambda x, y: True): return {(x, y + dy) if f(x - OX, y - OY) else (x, y): c for (x, y), c in g.items()}

# 1. platform kahramanı: pilot başlığı, gözlük, göbek, dev eldiven, soluk pelerin
P1 = dict(zip('#hHdgGsSnktTucCwWbBoOpPmM', map(X, '17121F 7A5238 9C6E48 553524 8FB4B0 C2A05A D9A57E B47C5C C67F64 2A1C22 4F7F7A 6B9C92 35595A 8E4350 63303F DDD2B8 AFA284 5A3A2A C9A24E 6A4632 47301F 5C5A6E 45435A 8A6A58 E9DFC6'.split())))
H1 = ['.......####', '.....##HHHH', '....#HHHhhh', '...#HhGGGhh', '...#hGMggGh', '...#hGgggGG', '...#hdGGGdd', '...#hdsssss',
      '...#hdskkss', '...#hdsskss', '...#hdssksn', '...#hdSssnn', '....#dSmSSn', '....##SmmkS', '...#cc#Smmm', '..#cc##t###', '.#cc#tTTTTT',
      '.#c#ttTTTTt', '.#C#tu#tttt', '#cC#tu#tTTT', '#C###utTTTt', '#wMww#ttttt', '#MwwwW#tttt', '#wwwWW#uttt', '##wWW#bbbbB', '#CC##uuuuuu', '#CC#pppPp##', '#C##ooO##..', '.#.#ooO#...', '..#oooOO#..', '..#######..']
def hero1(pose=0):
    g = grid(H1); put(g, 8, 17, ['.MM.M.', '.M.M..', '.MM.M.']) # göğüste yanlış basılmış harf
    put(g, 3, 5, ['....G.'])
    if pose: # zıplama: yumruk yukarıda, öbür kol belde, bir diz çekik
        for y in range(16, 26):
            for x in range(17, 22): g.pop((OX + x, OY + y), None)
        put(g, 16, 15, ['#', '#', 't#', 't#', 't#', 't#', 't#', 'u#', 'b#', 'u#', 'p#'])
        put(g, 17, 3, ['..####..', '.#wMMw#.', '#wMwwwW#', '#wwwwwW#', '#wWwWWW#', '.#WWWW#.', '..#tu#..', '..#tu#..', '..#tu#..', '..#tu#..', '.#ttu#..', '.#tu#...', '#tuu#...', 'tuu#....'])
        pass
        put(g, -3, 15, ['...##', '.##cc', '#cccC', '#ccCC', '#cC##', '.##..'])
        for y in range(24, 31): put(g, -1, y, ['____'])
        put(g, 3, 25, ['.#ppp', '.#ooO', '.#oOO', '.####'])
        for y in range(22, 31): put(g, 19, y, ['____'])
        put(g, 18, 25, ['#', '#', '#', '#'])
        for y in range(19, 25): put(g, -3, y, ['...'])
    return g, P1
# 2. kılıçlı: soluk hardal kukuleta, tahta kılıç, tencere kapağı kalkan
P2 = dict(zip('#hHdasSkrRlLmbBoOwWvgG', map(X, '17121F A07A3C C09A54 6F5226 6A5648 DDAE8A B07E62 2A1C22 7E3B40 9E5250 8C8474 AFA690 645E56 5A3A2A B8924A 6A4632 47301F C49A66 9A7044 E2C08C 8A94A0 B8C2C8'.split())))
H2 = ['........###', '......##HHH', '.....#HHHhh', '....#HHhhhh', '....#Hhhhdd', '...#HhhdddS', '...#Hhd#aaa', '...#Hhd#aaS', '...#hhd#kkk', '...#hhd#sks',
      '...#hdd#sks', '....#dd#sss', '....##dd#SS', '...#rrrrrrr', '..#hH#rRRRr', '.#hhd##rrrr', '.#hd#lLLLLl', '.#hd#lLLLll', '.#hd#lLLlll', '.#hd##lllll', '.#ss#bbbbbB', '.#sS#mlllll',
      '..###mlllmm', '...#mllmmmm', '....#oo####', '....#ooO#..', '...#oooO#..', '...######..']
SW = ['.##.', '#vw#', '#vw#', '#vw#', '#vw#', '#wW#', '#vw#', '#vw#', '#vw#', '#wW#', '#vw#', '#vw#', '#vw#', '#wW#', '.##.']
def hero2(pose=0):
    g = grid(H2); put(g, 7, 12, ['.kk#SSkkk.'.replace('k', '.').replace('S', 'S')]); put(g, 9, 11, ['.SS.'])
    lid = ['...####...', '..#GGGg#..', '.#GggggW#.'.replace('W', 'm'), '#GggoOggm#', '#GggOOggm#', '#ggggggmm#', '.#ggggmm#.', '..#mmmm#..', '...####...']
    put(g, 15, 16, lid)
    put(g, 5, 14, ['.'])
    if pose: # kılıç göğe
        for y in range(14, 23):
            for x in range(0, 4): g.pop((OX + x, OY + y), None)
        put(g, 4, 15, ['#', '#', '#', '#', '#', '#', '#', '#'])
        put(g, -1, 6, ['#ss#.', '#sS#.', '.#hh#', '.#hd#', '.#hhd', '..#hd', '..#hh', '...#h', '...#d', '....#']); put(g, -1, 4, ['#bb#', '#bb#']); put(g, -2, 3, ['######']); put(g, -1, -11, SW)
    else: # kılıç yerde, el kabzada
        put(g, -4, 11, ['.####.', '.#bB#.', '.#bB#.', '.#bB#.', '.#bB#.', '#oooo#', '.####.'] + ['.#vw#.', '.#vw#.', '.#wW#.', '.#vw#.', '.#vw#.', '.#wW#.', '.#vw#.', '.#vw#.', '.#wW#.', '..##..'])
        put(g, -4, 12, ['#sss#.', '#ssS#.', '.###..']); put(g, 0, 13, ['#', 'h#', 'hh#', 'dhh', '#dh', '.#d', '..#', '...'])
        for y in range(19, 23): put(g, 0, y, ['__'] if y > 20 else ['_'])
        for y in range(17, 23): put(g, 0, y, ['____#'])
    return g, P2
# 3. dövüşçü: saç bandı, sargılı kocaman yumruklar, yarım basılmış numara
P3 = dict(zip('#aAyYsSkeNtvVupPwWbB', map(X, '17121F 6A4E34 8E6C44 C9B06A 9C8344 CE9A72 A8724E 21161C E8E0D0 B9815C D8CDB4 6E7048 8C8E60 4C4E36 5E5870 7A748C DDD2B8 A89A7E 4A3A44 8A3F42'.split())))
H3 = ['....#.##.##', '...#A#AA#AA', '...#AAaAaAa', '...#aaaaaaa', '...#yyyyyyy', '...#YYYYYYY', '...#ssssSss', '...#skkkkss', '..##sskessS', '..#SsskesWe', '..##ssssSSN', '...#ssssSSS', '...#Ssskkkk',
      '....#SSssss', '..###SSSSSS', '.#sss#vSSSS', '#sssS#vVsss', '#ssS#vVVVVV', '.#S##vVVVVv', '..##uvvvvvv', '...#uuvvvvv', '...#BBBBBBB', '...#pPPpppp', '..#pPPppp##', '..#pPppp#..', '..#ppppp#..', '..#WwwW#...', '.#sssSS#...', '.#######...']
FI = ['..#####.', '.#wwwww#', '#ewewew#', '#wwwwwW#', '#wWwWwW#', '#WwWWWW#', '.######.']
def hero3(pose=0):
    g = grid(H3); put(g, 12, 12, ['s']); put(g, 9, 17, ['.ee.', 'e..e', 'e...', 'e...'])
    put(g, 19, 4, ['####..', 'yyyy##', '##YYYy', '..##Y#', '....#.'])
    if pose: # yumruk ileri, gövde yaylanır
        g = shift(g, 1, lambda x, y: y < 21)
        for y in range(15, 22):
            for x in range(0, 4): g.pop((OX + x, OY + y), None)
        put(g, 4, 16, ['#', '#', '#', '#', '#']); put(g, -7, 14, [r.replace('.', '.') for r in ['..######....', '.#wwwwww####', '#ewewwwWssss', '#wwwwwwWsssS', '#ewewwWWSSSS', '#wwwwWW#####', '.######.....']]); put(g, 14, 14, FI)
    else: put(g, 0, 15, FI); put(g, 14, 13, FI)
    return g, P3
HER = [hero1, hero2, hero3]
def blit(px, gp, x, base, k=1, err=False, dy=0): # base: ayağın altı
    g, P = gp; bot = max(y for _, y in g)
    def dot(i, j, c, a=1):
        for v in range(k):
            for u in range(k):
                X_, Y_ = x + i * k + u, base + (j - bot - 1 + dy) * k + v
                if 0 <= Y_ < len(px) and 0 <= X_ < len(px[0]): px[Y_][X_] = tuple(int(p + (q - p) * a) for p, q in zip(px[Y_][X_], c))
    if err: # baskı kayması: solda kırmızı, sağda camgöbeği ince iz
        for (i, j) in g:
            if (i - 1, j) not in g: dot(i - 1, j, X('C0485A'), .6)
            if (i + 1, j) not in g: dot(i + 1, j, X('4FA6B0'), .6)
    for (i, j), ch in g.items(): dot(i, j, P[ch])
def shade(px, cx, y, w, k=1, a=.35):
    for j in range(-2 * k, 2 * k):
        for i in range(-w * k, w * k):
            if (i / (w * k)) ** 2 + (j / (2 * k)) ** 2 < 1: px[y + j][cx + i] = tuple(int(p * (1 - a)) for p in px[y + j][cx + i])
def save(px, path, k):
    r = b''.join((b'\0' + b''.join(bytes(p) * k for p in l)) * k for l in px); w, h = len(px[0]) * k, len(px) * k
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(r, 9)) + ch(b'IEND', b''))
if __name__ == '__main__':
    # yakın: her biri duruş + kendine has hareketi
    px = [[X('6E5A60') if y < 124 else X('5E4A50') for x in range(480)] for y in range(140)]
    for n, f in enumerate(HER):
        for x in (160 * n,): 
            for y in range(140): px[y][x] = X('2A2028')
        for p in (0, 1):
            cx = 160 * n + 42 + 78 * p; shade(px, cx, 131, 11, 2); blit(px, f(p), cx - 40, 131, 2, True, -5 if n == 0 and p else 0)
    save(px, OUT + 'maskot_yakin.png', 4)
    # odada, çocuğun yanında, gerçek boy
    bg = load('docs/mockups/5d/oda/oda_son2_aksam.png', 4); px = [r[60:200] for r in bg[96:204]]
    px = [[tuple(p) for p in r] for r in px]
    for n, f in enumerate(HER):
        x = 34 + 33 * n; y = 98; shade(px, x, y, 9); blit(px, f(0), x - 20, y, 1, True)
    shade(px, 11, 98, 7); child(px, 3, 98, 0)
    save(px, OUT + 'maskot_odada.png', 8)
