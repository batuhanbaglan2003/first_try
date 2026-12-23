# Odanın yerleşimi, ikinci tur: küçük oda, dolap TV'nin üstünde, minderler TV'ye yakın. python .../yerlesim2.py <etiket.json>
import yerlesim as Y
from yerlesim import *
from masa3 import *
IW, FD = 324, 112 # oda iç genişliği, zemin derinliği
Y.W3, Y.H3 = W3, H3 = IW + 16, 8 + 78 + FD + 8; Y.CX = CX = W3 // 2; Y.DOOR = (CX - 17, 34)
WW, GX = 30, (CX - 52 - 8 - 52 - 8 - 30) // 2 # pencere genişliği
SX, DX = 8 + 32, W3 - 8 - 32 # kitaplık ve masa merkezleri
w1 = (SX + 27 + CX - 52) // 2; WINS = (w1, W3 - w1) # pencereler: komşularının tam ortasında, TV'ye göre simetrik
TVB = FL + 14
def win2(c):
    for m in WINS: a = m - 15; c.r(a - 1, M + 17, 32, 36, O); c.r(a, M + 18, 30, 34, 'D8CDB4'); c.r(a + 3, M + 21, 24, 28, 'A8C4D4'); c.r(a + 14, M + 21, 2, 28, 'D8CDB4'); c.r(a + 3, M + 34, 24, 2, 'D8CDB4')
RUG = (CX - 50, FL + 26, 100, 60)
def rug2(c): x, y, w, h = RUG; c.r(x - 1, y - 1, w + 2, h + 2, O); c.r(x, y, w, h, '8C4A4A'); c.r(x + 4, y + 4, w - 8, h - 8, '9E5A56')
def cush2(c):
    for a, k in ((CX - 27, '4F6E78'), (CX + 7, 'B98A48')): box(c, a, FL + 48, 20, 10, 4, k)
BED, NS, CH = (12, FL + 78, 62, 32, 12), (12, FL + 104, 18, 10, 13), (W3 - 12 - 30, FL + 104, 30, 38, 18)
if __name__ == '__main__':
    D = 'docs/mockups/5d/yerlesim/'; kg, kp = kid(); LB = []
    def child(c, g, x, b):
        for j in range(24):
            for i in range(16):
                if g[j][i] != '.': c.p(x + i, b - 24 + j, kp[g[j][i]])
    c = C(); room(c); win2(c); rug2(c); box(c, CX - 31, M + 25, 62, 1, 21, '7A5238')
    box(c, SX - 26, FL + 10, 52, 8, 68, '9A6A48'); box(c, CX - 52, TVB, 104, 9, 16, '8A6A54'); box(c, CX - 24, TVB - 17, 48, 7, 36, '565B6D'); box(c, DX - 27, FL + 16, 54, 13, 23, '9A6A48')
    box(c, *BED, '4C5684'); box(c, *NS, '9A6A48'); box(c, *CH, '5A7690'); cush2(c)
    y0 = H3 - 12; hub = (CX, FL + 94); L_, R_ = 94, W3 - 62
    for pts in ([(CX, y0), hub, (CX, TVB + 22)], [hub, (L_, FL + 94), (L_, FL + 22), (SX + 4, FL + 22)], [hub, (R_, FL + 94), (R_, FL + 28), (DX, FL + 28)], [(L_, FL + 66), (78, FL + 66)], [(R_, FL + 76), (W3 - 46, FL + 76)]):
        n = 0
        for (a, b), (d, e) in zip(pts, pts[1:]):
            q = max(abs(d - a), abs(e - b), 1)
            for i in range(q):
                n += 1
                if n % 6 < 3: X_, Y_ = a + (d - a) * i // q, b + (e - b) * i // q; c.p(X_, Y_, 'F4E8B0'); c.p(X_ + 1, Y_, 'F4E8B0')
    arrow(c, BED[0] + 65, BED[1] - 26, 'd'); arrow(c, CH[0] - 4, CH[1] - 40, 'a'); child(c, kg.g, CX - 8, H3 - 12)
    dump_ = lambda n: big([[c.d.get((x, y), (0, 0, 0)) for x in range(W3)] for y in range(H3)], D + n, 4)
    LB = [('KİTAPLIK', SX, FL - 30), ('PENCERE', WINS[0], M + 12), ('PENCERE', WINS[1], M + 12), ('KASET DOLABI', CX, M + 14), ('TV', CX, TVB - 36), ('TV KÖŞESİ', CX, TVB - 8), ('MASA', DX, FL + 4), ('YATAK', 43, BED[1] - 28), ('KOMODİN', 34, NS[1] - 17), ('SANDIK', CH[0] + 15, CH[1] - 36), ('MİNDER', CX, FL + 55), ('HALI', CX, FL + 78), ('KAPI', CX, H3 - 5)]
    dump_('oda2_kutular.png')
    c = C(); room(c); win2(c); rug2(c); shadow(c, SX + 26, FL - 4, 4, 14, .7); kitaplik.body(c, SX, FL + 10 - 68); kitaplik.fill(c, SX, FL + 10 - 68)
    for i in range(62): c.mul(CX - 30 + i, M + 25, .78); c.mul(CX - 30 + i, M + 26, .86)
    cabinet(c, CX, M + 2, ''); t = stand(c, CX, TVB, 104); ba = t + 5; shadow(c, CX - 25, ba, 52); tv(c, CX, ba, 48, 36, False, 0); tower(c, CX - 50, ba, (5, 2, 0, 1), (0, 1, 0, 1)); case(c, CX - 39, ba); console_k(c, CX + 28, ba - 1, 'o')
    shadow(c, DX + 28, FL + 2, 4, 14, .7); full3(c, DX, FL + 16); chair4(c, DX, FL + 23)
    box(c, *BED, '4C5684'); box(c, *NS, '9A6A48'); box(c, *CH, '5A7690'); cush2(c); child(c, cocuk_ev.ACT[-1], CX - 25, FL + 48)
    dump_('oda2_hazir_esyalar.png'); json.dump([[a, x * 4, y * 4] for a, x, y in LB], open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False)
