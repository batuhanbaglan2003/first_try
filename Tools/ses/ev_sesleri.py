# Ev ve hikâye sesleri: eski konsol dokusunda ama yumuşak ve tok (25 Aralık 2026).
# Çalıştır: PYTHONUTF8=1 python Tools/ses/ev_sesleri.py
# Çıktı: Assets/Audio/Sfx/<alan>.wav (SoundLibrary alanları), Assets/Audio/Ev/<eşya>.wav (HomeToy; eşleme BuilderHouse.ToySounds) ve docs/mockups/ses/ev.html
# Kural: derin "bang/dong" vuruşu ve fısıltı yok; tahta ve düşme sesleri kısa kesilir.
import os
from sentez import *
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
H, Q = sq(.5), sq(.25)

def many(f, times, vols=None): return mix(*[[0.0] * int(t * SR) + [v * (vols[i] if vols else 1) for v in f(i)] for i, t in enumerate(times)])
def tok(f=190, v=1.0, d=.06): return mix(tone(f, f * .7, d, tri, .8 * v, curve=6), noise(.025, 400, 2600, .7 * v, curve=6))           # tahta tıkı
def hisir(d, lo=700, hi=3600, v=1.0, att=.03, hold=7, c=2.5, seed=1): return noise(d, lo, hi, v, att=att, hold=hold, curve=c, seed=seed)  # kumaş, yaprak, kâğıt
def damla(f): return tone(f, f * 1.5, .05, sin, .6, curve=3)

# SoundLibrary alanları: (sayfadaki adı, yükseklik, süzgeç, ses)
ALAN = {
 'step':       ('Adım', .07, 2200, lambda: mix(tone(150, 115, .045, tri, .7, curve=5), noise(.03, 300, 1800, .6, hold=4, curve=6))),
 'doorOpen':   ('Kapı açılır', .10, 3000, lambda: mix(tok(260), many(lambda i: tone(300 + 35 * i, 330 + 35 * i, .045, H, .16, curve=1), [.07 + .045 * i for i in range(6)]), hisir(.3, 300, 1600, .3))),
 'doorClose':  ('Kapı kapanır', .10, 2400, lambda: mix(tok(180, 1, .08), many(lambda i: tok(330, .5, .03), [.07]))),
 'tapeIn':     ('Kaset takılır', .12, 4500, lambda: mix(tok(320, .8, .04), many(lambda i: mix(tok(210, 1, .05), tone(900, 700, .02, Q, .25)), [.075]))),
 'tapeOut':    ('Kaset çıkar', .11, 4500, lambda: mix(tone(700, 500, .02, Q, .3), many(lambda i: tone(260, 520, .08, H, .3, curve=2), [.04]), hisir(.12, 600, 3000, .3))),
 'boxOpen':    ('Kutu açılır', .10, 3400, lambda: mix(hisir(.16, 400, 2800, .9, hold=10), many(lambda i: hisir(.14, 500, 3200, .8, hold=10, seed=5), [.17]), tok(230, .4))),
 'boxShake':   ('Kutu kıpırdar', .10, 2800, lambda: many(lambda i: mix(tok(200 + 40 * (i % 2), .8, .04), hisir(.05, 400, 2400, .4)), [0, .07, .14, .21])),
 'putDown':    ('Yere koyma', .10, 2200, lambda: mix(tok(170, 1, .07), hisir(.06, 300, 1500, .4, att=.004))),
 'cushion':    ('Mindere oturma', .08, 1800, lambda: hisir(.16, 250, 1500, 1, att=.02, hold=8, c=3)),
 'tvOn':       ('Televizyon açılır', .09, 6000, lambda: mix(tok(420, .7, .03), tone(300, 1500, .16, Q, .16, start=.04, curve=2), noise(.22, 900, 5000, .35, start=.05, hold=5, curve=3))),
 'tvStatic':   ('Cızırtı', .06, 5200, lambda: noise(.42, 700, 5000, 1, att=.02, hold=11, curve=.8)),
 'cable':      ('Kablo parlar', .08, 6000, lambda: many(lambda i: tone(500 + 130 * i, 640 + 130 * i, .04, Q, .3, curve=2), [.045 * i for i in range(8)])),
 'piecePlace': ('Parça yuvasına oturur', .13, 6000, lambda: mix(tok(240, .8), many(lambda i: tone([523, 784, 1047][i], [523, 784, 1047][i], .22 if i == 2 else .08, H, .35, curve=3), [.06, .13, .20]))),
 'knock':      ('Kapının arkası', .11, 1500, lambda: many(lambda i: tok(165, 1, .07), [0, .13])),
 'bodyFall':   ('Pilot düşer', .12, 2600, lambda: mix(tone(420, 170, .07, H, .3), many(lambda i: mix(tok(170, 1, .07), hisir(.10, 300, 1800, .5, att=.004)), [.05]))),
 'glassTap':   ('Cama dokunma', .08, 6000, lambda: mix(tone(1250, 1150, .05, sin, .7, curve=5), noise(.015, 1500, 6000, .4))),
 'vanIn':      ('Kargo aracı gelir', .06, 1500, lambda: mix(*[tone(170, 118, 2.5, H, .3, att=.5, curve=1.2)], noise(2.5, 200, 900, .5, att=.5, hold=16, curve=1.2))),
 'vanOut':     ('Kargo aracı gider', .06, 1700, lambda: mix(tone(118, 230, 1.5, H, .3, att=.08, curve=1.6), noise(1.5, 200, 1000, .5, att=.08, hold=14, curve=1.6))),
 'talkPilot':  ('Pilotun sesi', .075, 3200, lambda: tone(262, 247, .045, H, .5, curve=2)),
 'talkKid':    ('Çocuğun sesi', .065, 4200, lambda: tone(523, 540, .04, H, .5, curve=2)),
 'talkMother': ('Annenin sesi', .065, 3600, lambda: tone(392, 380, .05, tri, .7, curve=2)),
 'talkBrawler': ('Dev konuşur', .085, 2200, lambda: tone(131, 117, .06, H, .5, curve=2)),
 'talkQueen':  ('Vezir konuşur', .06, 3800, lambda: tone(330, 330, .055, tri, .7, curve=2)),
 'talkRacer':  ('Yarışçı konuşur', .07, 3200, lambda: tone(196, 262, .035, Q, .45, curve=2)),
 'talkShroom': ('Mantar konuşur', .065, 3600, lambda: tone(440, 370, .05, H, .45, curve=2)),
 'talkCore':   ('Çekirdek konuşur', .065, 4200, lambda: mix(tone(294, 294, .06, H, .35, curve=2), tone(441, 441, .06, sin, .4, curve=2))),
}
notalar = lambda dizi, d: many(lambda i: mix(tone(dizi[i][1], dizi[i][1], d, sin, .6, curve=4), tone(dizi[i][1] * 2, dizi[i][1] * 2, d * .5, sin, .2, curve=6)), [t for t, _ in dizi])
ESYA = {
 'telefon':  ('Telefon', .08, 5000, lambda: many(lambda i: tone(880 if i % 2 else 1047, 880 if i % 2 else 1047, .04, Q, .4, curve=1), [.04 * i for i in range(9)] + [.62 + .04 * i for i in range(9)])),
 'kumas':    ('Kumaş, ceketler', .06, 2600, lambda: mix(hisir(.22), many(lambda i: hisir(.2, seed=3 + i), [.24, .5], [.7, .4]))),
 'yaprak':   ('Yaprak', .06, 4200, lambda: many(lambda i: hisir(.09, 1200, 4200, seed=i + 1, hold=9), [0, .09, .19, .30], [1, .8, .6, .4])),
 'dugme':    ('Lamba', .08, 4000, lambda: mix(tok(520, .8, .025), many(lambda i: tok(400, .7, .025), [.05]))),
 'saat':     ('Guguklu saat', .08, 4200, lambda: mix(many(lambda i: tok(520 + 90 * (i % 2), .5, .02), [.1 * i for i in range(12)]), many(lambda i: tone([784, 622][i % 2], [770, 610][i % 2], .11, tri, .9, curve=2), [1.30, 1.42, 1.90, 2.02]))),
 'minder':   ('Yastık', .08, 1900, lambda: many(lambda i: hisir(.14, 250, 1600, 1, att=.01, c=4), [.1, .42], [.6, 1])),
 'kagit':    ('Kâğıt, kitap', .06, 5000, lambda: many(lambda i: hisir(.10, 1100, 4800, hold=4, seed=i + 2), [0, .17, .34], [1, .8, .6])),
 'dolap':    ('Dolap kapağı', .09, 2800, lambda: mix(tok(250, .8), hisir(.16, 300, 1500, .35), many(lambda i: tone(340 + 30 * i, 360 + 30 * i, .04, H, .10, curve=1), [.05, .09, .13, .17]))),
 'cekmece':  ('Çekmece', .09, 2600, lambda: mix(hisir(.18, 300, 1900, .9, hold=12, c=1), many(lambda i: tok(220, .9), [.17]))),
 'ekmek':    ('Kızartma makinesi', .09, 5000, lambda: mix(many(lambda i: tok(600, .25, .02), [.12 * i for i in range(8)]), many(lambda i: mix(tok(380, .8), tone(500, 1100, .09, H, .45, curve=2)), [.93]))),
 'caydanlik':('Çaydanlık', .05, 4000, lambda: mix(noise(2.9, 900, 3800, .5, att=1, hold=6, curve=.6), tone(620, 900, 2.9, tri, .28, att=1.6, curve=.5))),
 'su':       ('Musluk', .05, 3400, lambda: mix(noise(.6, 500, 3000, .8, att=.1, hold=5, curve=.7), many(lambda i: damla([700, 900, 640, 820][i]), [.05, .2, .33, .47], [.25] * 4))),
 'araba':    ('Yarış arabaları', .05, 2600, lambda: mix(*[tone(a, b, 1.2, H, .3, att=.05, curve=.1, start=t) for a, b, t in ((150, 330, 0), (330, 350, 1.15), (350, 330, 2.3), (330, 350, 3.45), (340, 150, 4.6))])),
 'perde':    ('Duş perdesi', .07, 4600, lambda: mix(hisir(.5, 900, 3800, .7, c=1.5), many(lambda i: tone(1300 + 60 * i, 1250 + 60 * i, .02, Q, .2), [.06 * i for i in range(8)]))),
 'ordek':    ('Ördek', .08, 4200, lambda: many(lambda i: mix(tone(620, 980, .07, H, .4, curve=1), tone(980, 560, .09, H, .4, start=.07, curve=2)), [.1, 1.6])),
 'tikirti':  ('Satranç, bloklar', .09, 3200, lambda: many(lambda i: tok([300, 240, 340, 270, 210][i], 1, .04), [0, .09, .16, .27, .36], [.7, 1, .8, .7, .5])),
 'sifon':    ('Sifon', .06, 2600, lambda: mix(tok(300, .4), noise(2.0, 300, 2400, 1, att=.25, hold=7, curve=2.2), many(lambda i: damla(420 + 70 * (i % 3)), [.9 + .13 * i for i in range(7)], [.25] * 7))),
 'top':      ('Top', .10, 2400, lambda: many(lambda i: tone(210, 300, .06, tri, 1, curve=4), [.1, .44, .71, .92, 1.08, 1.2], [1, .75, .55, .4, .28, .18])),
 'makine':   ('Çamaşır makinesi', .05, 1300, lambda: many(lambda i: mix(tone(130, 145, .2, H, .3, att=.05, curve=1), noise(.2, 250, 1100, .5, att=.05, hold=14, curve=1)), [0, .2])),
 'buhar':    ('Ütü', .05, 4200, lambda: noise(.5, 1000, 4000, 1, att=.08, hold=5, curve=2)),
 'motor':    ('Oyuncak kamyon', .06, 2600, lambda: mix(tone(190, 380, .5, H, .4, att=.03, curve=.5), tone(380, 200, .55, H, .4, start=.5, curve=1.2), many(lambda i: tok(260, .8), [1.05]))),
 'ayicik':   ('Ayıcık', .06, 3200, lambda: many(lambda i: mix(tone(430, 560, .06, tri, .7, curve=1), tone(560, 400, .08, tri, .7, start=.06, curve=2)), [.1, .5])),
 'cam':      ('Ayna', .05, 6000, lambda: many(lambda i: tone(1175 + 200 * i, 1175 + 200 * i, .12, sin, .5, curve=5), [0, .08])),
 'kapak':    ('Tencere', .06, 5000, lambda: many(lambda i: tone(980 + 170 * (i % 2), 900 + 170 * (i % 2), .035, Q, .35, curve=4), [0, .08, .16, .3])),
 'muzikkutusu': ('Müzik kutusu', .07, 7000, lambda: notalar([(0, 1318.5), (.45, 1174.7), (.9, 1568), (1.2, 1046.5), (2.1, 1318.5), (2.55, 1174.7), (3.0, 1568), (3.3, 2093)], .7)),
 'halter':   ('Halter', .09, 4200, lambda: mix(many(lambda i: tone(700, 660, .05, Q, .3, curve=4), [.1, .3, .5]), many(lambda i: mix(tok(190, 1, .06), tone(560, 520, .05, Q, .2)), [.75]))),
 'kopuk':    ('Köpük', .06, 5000, lambda: many(lambda i: damla([620, 830, 700, 980, 760, 1100][i]), [0, .09, .2, .28, .4, .5])),
 'posta':    ('Posta kutusu', .08, 4500, lambda: mix(tone(520, 470, .05, Q, .4), many(lambda i: tone(760, 700, .04, Q, .35), [.09]))),
 'bisiklet': ('Bisiklet zili', .06, 7000, lambda: many(lambda i: tone(1568 if i % 2 else 1760, 1568 if i % 2 else 1760, .07, sin, .6, curve=4), [.05 * i for i in range(5)] + [.45 + .05 * i for i in range(5)])),
 'zil':      ('Kapı zili', .07, 5500, lambda: many(lambda i: tone([784, 659][i], [784, 659][i], .16, H, .4, curve=3), [0, .2])),
 'kedi':     ('Kedi', .07, 3000, lambda: mix(tone(480, 760, .14, Q, .4, att=.03, curve=.3, start=.5), tone(760, 470, .26, Q, .4, start=.63, curve=1.2))),
}

if __name__ == '__main__':
    data = {}
    for klasor, tablo in (('Sfx', ALAN), ('Ev', ESYA)):
        d = os.path.join(KOK, 'Assets', 'Audio', klasor); os.makedirs(d, exist_ok=True)
        for k, (ad, rms, f, make) in tablo.items():
            s = level(low(make(), f), rms); s = [v * min(1, (len(s) - i) / 200) for i, v in enumerate(s)]
            data[k] = save(s, os.path.join(d, k + '.wav')); assert max(map(abs, s)) <= .86, k
            print(f'{k} {len(s)/SR:.2f}s {max(map(abs, s)):.2f}', end=' | ')
    grup = lambda b, t: f'<h2>{b}</h2><div>' + ''.join(f'<button data-k="{k}">{v[0]}</button>' for k, v in t.items()) + '</div>'
    sayfa = open(os.path.join(KOK, 'docs', 'mockups', 'ses', 'savas.html'), encoding='utf-8').read()
    bas, son = sayfa[:sayfa.index('<h1>')], sayfa[sayfa.index('};\ndocument'):]
    open(os.path.join(KOK, 'docs', 'mockups', 'ses', 'ev.html'), 'w', encoding='utf-8').write(bas.replace('Savaş sesleri', 'Ev sesleri') + '<h1>Ev sesleri</h1>'
        + grup('Hikâye ve oda', ALAN) + grup('Eşyalar', ESYA) + '<script>const D={' + ','.join(f'"{k}":"{v}"' for k, v in data.items()) + son)
