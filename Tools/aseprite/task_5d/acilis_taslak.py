# 5d açılış sahneleri: ev önü, gerçek ev, konsoldaki kopya ev. python acilis_taslak.py <hub png klasörü> <çıktı klasörü>
from ev_taslak import *
def kid(): # gerçek dünyadaki çocuk: ten rengi, kahverengi saç, animasyondaki beyaz-kırmızı kazak
    im = load('Player'); o = []
    for y, r in enumerate(im):
        q = []
        for x, c in enumerate(r):
            l = sum(c[:3]) / 3
            if c[3] < 128: q.append(c); continue
            if y < 9 and 60 < l < 190: n = '6A4430' if l < 110 else '8A5C40'
            elif y < 16 and l >= 190: n = 'E8C0A4' if l > 215 else 'C29074'
            elif y >= 21 and l > 40: n = '2E3E6A'
            elif y == 18 and l > 40: n = 'E43B44'
            elif y >= 16 and l > 60 and l < 190: n = 'C9CCD9'
            else: q.append(c); continue
            q.append(X(n) + (255,))
        o.append(q)
    return o
def parcel(s, x, y):
    s.shade(x + 1, y + 12, 24, 6); s.box(x, y, 24, 16, 'B88850', 'DCAE74', '7E5A34'); s.r(x + 10, y + 1, 4, 14, 'E8D4A0'); s.r(x + 2, y + 9, 7, 5, 'F2EEF4')
    for i, c in enumerate('rbyg'): s.r(x + 15 + i * 2, y + 10, 2, 4, NEON[c])
def key(s, x, y): # etkileşim tuşu
    s.box(x, y, 11, 12, 'F2F2F2', 'FFFFFF', 'A8A0B0'); s.r(x + 4, y + 3, 1, 6, '14161F')
    for j in (3, 5, 8): s.r(x + 4, y + j, 4 if j != 5 else 3, 1, '14161F')
def cdoor(s, x, y, c): # renkli oda kapısı
    d = dict(r=('A8343E', 'E05A60', '6A1E28', '7E2630'), b=('2E56B0', '5A88E8', '1C3470', '22408A'), y=('C09A30', 'F0D060', '7A5E18', '94761E'), g=('2E9A58', '5AD488', '1A5E34', '227844'))[c]
    door(s, x, y, c); s.box(x, y, 26, 37, d[0], d[1], d[2])
    for a, h in ((4, 11), (18, 14)): s.box(x + 4, y + a, 18, h, d[3], d[2], d[1])
    s.r(x + 21, y + 16, 2, 3, 'F2EEDC'); s.light(x + 13, y + 20, 26, 'FFFFFF', .5)
def exitdoor(s, x, y, fake): # evin dış kapısı = son boss kapısı
    s.box(x - 4, y - 5, 40, 45, '2A2632', '4A4656', '14121A'); s.box(x, y, 32, 40, '4E4A5C', '7A7690', '2A2834'); s.box(x + 3, y + 3, 26, 34, '423E50', '2A2834', '5E5A70'); s.r(x + 27, y + 19, 2, 6, 'E8C860')
    if not fake: s.r(x + 15, y + 9, 2, 2, '14121A'); s.r(x + 8, y + 26, 16, 3, 'B0A8B8'); return
    for (a, b), c in zip(((15, 7), (6, 16), (24 - 0, 16), (15, 25)), 'rbyg'): # dört parça yuvası, ilki dolu
        a -= 0
        for j in range(-4, 5):
            for i in range(-4, 5):
                t = abs(i) + abs(j)
                if t <= 4: s.px(x + a + i + 1, y + b + j + 2, '0E0B13' if t < 4 else '8A86A0')
                if t <= (2 if c == 'r' else 0): s.glow.append((x + a + i + 1, y + b + j + 2, c, 1. if c == 'r' else .8))
    s.light(x + 16, y + 46, 46, 'E8E0FF', .8, 1.3)
def ev(fake):
    s = S(); s.amb = .46 if fake else .8
    if not fake: s.tint = (1.08, .98, .88)
    wa = ('3A4066', '464E7C') if fake else ('8A9CB8', '9CAEC8'); wh = ('46424E', '545060') if fake else ('C8B48C', 'D8C6A0'); fl = '6E4A38' if fake else '9A6A46'
    s.room(170, 16, 204, 184, *wh, fl, wh=46); s.room(12, 16, 148, 184, *wa, fl, wh=46)
    for j in range(24): s.r(158, 128 + j, 14, 1, fl if 1 < j < 22 else '1B1622')
    # çocuğun odası
    window(s, 24, 24, 34, 26); shelf(s, 62, 24, 30, 48); tv(s, 98, 38, True if fake else False)
    if not fake:
        for i, c in enumerate(('F0B070', 'F8D090')): s.r(24 + i * 18, 24, 16, 26, c)
        s.light(42, 70, 110, 'FFC880', .7)
    s.rug(82, 100, 66, 44, '7A3440', 'B07048', 'C88A58'); poster(s, 28, 0, '0', '0', 0, 0) if 0 else None
    bed(s, 18, 58, 38, 60); desk(s, 18, 146, 54); chair(s, 36, 170)
    if fake: s.light(126, 88, 96, '9CC4FF', 1.2, 1.15); s.spr('HubArcade', 130, 156); s.light(140, 176, 36, 'E070E0', .8); s.L[0] = (28, 152, 58, X('FFC070'), .9, 1.)
    else: s.box(128, 170, 22, 18, '7A5A40', 'A07A54', '4C3828'); s.r(131, 166, 6, 6, 'C94444'); s.r(140, 165, 8, 7, 'E0B040')
    # salon
    xs = dict(r=178, b=216, y=302, g=340)
    if fake:
        for i, c in enumerate('rbyg'):
            Y = 126 + i * 4; X1 = xs[c] + 12
            s.cable([(154, 80 + i * 3), (155 - i * 2 + 1, 80 + i * 3), (155 - i * 2 + 1, Y + 4), (X1, Y + 4), (X1, 62)], c)
    for c, x in xs.items(): cdoor(s, x, 24, c) if fake else door(s, x, 24)
    exitdoor(s, 256, 21, fake)
    s.r(252, 63, 40, 7, '6A3A40'); s.r(254, 64, 36, 5, '8A5058') # paspas
    frame(s, 180 + 28 - 0, 0) if 0 else None
    s.rug(222, 148, 104, 42, '5A3A4A' if fake else '7A4A3A', '9A7A58', '8A6A5A' if fake else 'C89860')
    s.box(228, 150, 50, 12, '5A6E8A', '7E94B4', '3C4A60'); s.box(224, 159, 58, 17, '6A80A0', '8EA6C8', '465670'); s.r(252, 161, 1, 13, '465670')
    s.box(292, 160, 28, 18, '6B4630', '8E6242', '4A2F22'); s.r(297, 164, 5, 5, 'C85838'); s.r(307, 166, 6, 4, 'F2EEF4')
    s.box(176, 160, 24, 22, '6B4630', '8E6242', '4A2F22'); s.box(180, 154, 15, 9, 'A83840', 'D85A58', '6A2028'); plant(s, 354, 78); s.box(346, 152, 24, 34, '5A3B2A', '7D553A', '3A251C')
    frame(s, 350, 156, 16, 13, 2 if fake else 0); frame(s, 350, 171, 16, 11, 2 if fake else 0)
    if fake:
        s.light(270, 130, 120, 'C0B0E0', .45); R = random.Random(5)
        for _ in range(16): # bozuk pikseller: ev kopya
            x, y = R.choice(((R.choice((206, 246, 294, 332, 368)), R.randrange(20, 56)), (R.randrange(20, 150), R.randrange(170, 196)), (R.randrange(300, 370), R.randrange(100, 146)))); s.r(x // 4 * 4, y // 4 * 4, 4, 4, R.choice(('E055C8', '2C3E74', '14141C')))
        s.spr('Player', 262, 84); s.spr('NpcGuide', 288, 86)
    else: s.light(272, 100, 150, 'FFD8A0', .5); s.spr(kid(), 262, 84); parcel(s, 258, 104 - 6); s.L.append((270, 100, 40, X('FFE8C0'), .3, 1.))
    s.out('acilis_3_kopya_ev' if fake else 'acilis_2_gercek_ev')
def on():
    s = S(); s.amb = .86; s.tint = (1.06, .98, .98)
    for y in range(100): # akşamüstü gökyüzü
        for x in range(W):
            t = (y + ((x + y) % 2) * 3) // 10; s.px(x, y, ('5A6CA8', '7A7EB4', 'A48CB4', 'D09CA0', 'F0B48C', 'F8CC94')[min(5, t)])
    for x, w, h in ((0, 46, 34), (40, 30, 24), (300, 50, 38), (344, 40, 28)): s.r(x, 62 - h, w, h + 40, '4E4A6A'); [s.r(x + 6 + i * 10, 68 - h + j * 9, 4, 5, 'F0C878' if (i * 3 + j + x) % 4 == 0 else '3A3854') for i in range((w - 8) // 10) for j in range(4)]
    s.r(0, 98, W, 62, '6E8A52')
    R = random.Random(2)
    for _ in range(260): x, y = R.randrange(W), R.randrange(100, 158); s.r(x, y, 1, 2, R.choice(('88A464', '587044')))
    # ev
    s.r(84, 36, 216, 84, '14101A'); s.r(86, 40, 212, 78, 'E0CBA0')
    for y in range(40, 118):
        for x in range(86, 298):
            if hsh_(x // 3, y // 3) > .93: s.px(x, y, 'CDB588')
    s.r(86, 108, 212, 10, 'A08870'); s.r(86, 107, 212, 1, '7A6654')
    for j in range(30): # kiremit çatı
        a = 74 + (29 - j) // 2; s.r(a, 10 + j, 384 - 2 * a - 74 + 74, 1, '14101A'); s.r(a + 1, 10 + j, 384 - 2 * a - 2, 1, ('B0503C', 'C4604A', '8E3C30')[j % 5 // 2] if j % 5 else '6E2C26')
        if j % 5 != 0: [s.px(x, 10 + j, '8E3C30') for x in range(a + 2 + (j // 5 % 2) * 4, 384 - a - 2, 8)]
    s.r(250, 0, 14, 16, '14101A'); s.r(251, 0, 12, 15, '9A6A54'); s.r(130, 0, 1, 12, '3A3844'); [s.r(124, 1 + i * 3, 13, 1, '3A3844') for i in range(3)] # baca, anten
    for x in (104, 238): # pencereler
        s.box(x - 3, 58, 46, 32, 'F2EAD8', 'FFFFFF', 'A89878'); s.r(x, 61, 40, 26, 'F8D088'); s.r(x, 61, 9, 26, 'E8E0D0'); s.r(x + 31, 61, 9, 26, 'E8E0D0'); s.r(x + 19, 61, 2, 26, 'F2EAD8'); s.r(x, 73, 40, 1, 'F2EAD8'); s.box(x - 5, 89, 50, 5, 'A08870', 'C0A888', '6E5A48')
        for i in range(4): s.r(x + 1 + i * 10, 84, 7, 5, '3E7A48'); s.r(x + 3 + i * 10, 82, 3, 3, ('E43B44', 'F5C430')[i % 2])
        s.light(x + 20, 104, 40, 'FFC070', .5)
    s.box(172, 56, 40, 62, '2A2632', '4A4656', '14121A'); s.box(176, 60, 32, 58, '4E4A5C', '7A7690', '2A2834'); s.box(180, 64, 24, 50, '423E50', '2A2834', '5E5A70'); s.r(201, 88, 2, 6, 'E8C860'); s.r(191, 72, 2, 2, '14121A'); s.box(216, 66, 11, 8, '2C5AB0', '5A88E8'); s.r(219, 69, 5, 2, 'F2F2F2')
    s.box(168, 50, 48, 6, 'A08870', 'C0A888', '6E5A48'); s.r(191, 46, 3, 4, 'FFF0B0'); s.light(192, 74, 60, 'FFE0A0', .6)
    s.box(166, 116, 52, 7, 'C0B4A0', 'DCD0BC', '8A7E6C'); s.box(160, 122, 64, 8, 'B0A490', 'CCC0AC', '7A6E5C')
    s.r(174, 130, 36, 30, 'B8A88C'); [s.r(174 + (j % 2) * 9 + i * 18 - (0 if i or not j % 2 else 0), 130 + j * 7, 1, 6, '94866C') for j in range(4) for i in range(2)]; [s.r(174, 136 + j * 7, 36, 1, '94866C') for j in range(4)]
    for a, b in ((0, 170), (214, 170)): # bahçe duvarı
        s.r(a, 146, b, 14, '14101A'); s.r(a, 147, b, 3, 'D8C8A8'); s.r(a, 150, b, 10, 'B09C7C'); [s.r(a + i * 16 + (j % 2) * 8, 150 + j * 5, 1, 5, '8A7860') for i in range(b // 16 + 1) for j in range(2)]
    s.r(0, 160, W, 14, 'A8A4AC'); s.r(0, 160, W, 1, 'C8C4CC'); [s.r(i * 24, 160, 1, 14, '86828C') for i in range(17)]; s.r(0, 173, W, 3, '6A6674'); s.r(0, 176, W, 40, '4A4854'); [s.r(i * 48 + 8, 196, 26, 3, 'D8D4C8') for i in range(8)]
    # ağaç, lamba, top, bisiklet yerine posta kutusu
    s.r(40, 92, 9, 52, '14101A'); s.r(41, 92, 7, 52, '7A5438')
    for a, b, r in ((44, 66, 24), (28, 78, 16), (62, 80, 16), (44, 86, 18)):
        for y in range(-r, r + 1):
            for x in range(-r, r + 1):
                d = math.hypot(x, y)
                if d < r: s.px(a + x, b + y, '2E5A3A' if d > r - 1.5 else '6AA05A' if x + y < -r * .5 and (x + y) % 3 else '4A7E48')
    s.r(326, 60, 3, 100, '3A3844'); s.box(319, 54, 17, 7, '3A3844', '6A6678'); s.r(322, 60, 11, 3, 'FFF0B0'); s.light(327, 90, 70, 'FFE0A0', .55)
    # kargo aracı ve kurye
    s.shade(292, 204, 86, 8); s.box(300, 156, 78, 46, 'E8E4EC', 'FFFFFF', 'A8A4B4'); s.box(284, 172, 20, 30, 'E8E4EC', 'FFFFFF', 'A8A4B4'); s.r(286, 175, 11, 11, '6A90B8'); s.r(301, 180, 76, 5, 'F08030'); s.box(326, 164, 18, 13, 'B88850', 'DCAE74', '7E5A34'); s.r(333, 165, 4, 11, 'E8D4A0')
    for x in (292, 354): s.box(x, 194, 15, 15, '24222C', '4A4656'); s.r(x + 5, 199, 5, 5, 'B0A8B8')
    s.r(283, 190, 3, 5, 'FFF0B0')
    s.shade(250, 184, 14, 4); s.box(251, 162, 11, 10, 'E8C0A4'); s.r(250, 160, 13, 4, 'F08030'); s.r(248, 163, 4, 1, 'C05A18'); s.box(250, 171, 13, 10, 'F08030', 'F8A860', 'A84E18'); s.r(252, 181, 4, 5, '2E3E6A'); s.r(258, 181, 4, 5, '2E3E6A'); s.r(253, 166, 1, 2, '14101A'); s.r(257, 166, 1, 2, '14101A')
    parcel(s, 196, 112); key(s, 202, 97); s.spr(kid(), 178, 104)
    s.out('acilis_1_ev_onu')
def hsh_(x, y): n = (x * 73856093 ^ y * 19349663) & 0xffffff; return (n * 1103515245 >> 8 & 0xffff) / 65535
on(); ev(False); ev(True)
