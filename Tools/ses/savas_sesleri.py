# Oyunun savaş ve menü sesleri, eski konsol tarzı (kullanıcı seçimi: B, 25 Aralık 2026).
# Çalıştır: PYTHONUTF8=1 python Tools/ses/savas_sesleri.py
# Çıktı: Assets/Audio/Sfx/*.wav ve hepsini tek tek dinleten docs/mockups/ses/savas.html
# Kural: derin "bang/dong" vuruşu, çan ve fısıltı yok; perde 110 Hz'in altına inmez.
import os
from sentez import *
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(KOK, 'Assets', 'Audio', 'Sfx')
Q, H = sq(.25), sq(.5)

def seq(notes, step, wav=H, last=.16, vol=.5):
    """Art arda notalar; sonuncusu uzar"""
    return mix(*[tone(f, f, last if i == len(notes) - 1 else step * 1.1, wav, vol, curve=4 if i == len(notes) - 1 else 1, start=i * step)
                 for i, f in enumerate(notes)])

# ad: (sayfadaki adı, yükseklik, süzgeç, ses)
SES = {
 # Silahlar: sık ateş edenler daha kısık
 'at_TekAtis':        ('Tek Atış', .11, 7000, lambda: tone(980, 260, .10, Q, .6, curve=3)),
 'at_UcluAtis':       ('Üçlü Atış', .11, 6500, lambda: mix(*[tone(f, f * .4, .08, Q, .4, curve=3, start=i * .018) for i, f in enumerate((820, 980, 1160))])),
 'at_Pompali':        ('Pompalı', .15, 5000, lambda: mix(noise(.17, 250, 6000, 1.0, hold=9, curve=5), tone(420, 130, .12, H, .4))),
 'at_AlevPuskurtucu': ('Alev Püskürtücü', .045, 3200, lambda: noise(.13, 300, 2600, 1.0, att=.02, hold=12, curve=2)),
 'at_DolanTop':       ('Dolan Top', .13, 5500, lambda: mix(tone(300, 760, .07, H, .5, curve=1), tone(760, 200, .15, H, .5, start=.06))),
 'at_BuzTufegi':      ('Buz Tüfeği', .09, 9000, lambda: mix(tone(1500, 1050, .06, Q, .4, curve=2), tone(2100, 1500, .09, Q, .3, start=.03))),
 'at_Lazer':          ('Lazer', .07, 4500, lambda: mix(tone(620, 600, .14, Q, .4, att=.02, curve=.5), tone(932, 915, .14, Q, .25, att=.02, curve=.5))),
 'at_SekenDisk':      ('Seken Disk', .11, 7000, lambda: mix(tone(700, 1250, .06, H, .4, curve=1), tone(1250, 800, .08, H, .35, start=.05))),
 'at_Sniper':         ('Sniper', .15, 7500, lambda: mix(tone(2200, 180, .20, Q, .6, curve=3), noise(.07, 800, 8000, .6, hold=5))),
 'at_Taramali':       ('Taramalı', .075, 6000, lambda: mix(tone(760, 340, .05, Q, .5), noise(.03, 900, 6000, .3, hold=6))),
 'at_Simsek':         ('Şimşek', .10, 8000, lambda: mix(*[tone(f, f * .7, .03, Q, .5, curve=1, start=i * .022) for i, f in enumerate((1700, 700, 1400, 560, 1000))])),
 'at_Bumerang':       ('Bumerang', .10, 5000, lambda: mix(*[tone(520 + 90 * i, 760 + 90 * i, .055, H, .4, curve=1.5, start=i * .06) for i in range(3)])),
 'at_ElektrikKuresi': ('Elektrik Küresi', .11, 6000, lambda: mix(tone(260, 620, .22, H, .4, curve=1.5), *[tone(1500, 1100, .025, Q, .3, start=.03 + i * .05) for i in range(4)])),
 'at_BombaAtar':      ('Bomba Atar', .13, 4500, lambda: mix(tone(240, 520, .10, H, .6, curve=2), noise(.04, 400, 4000, .4, hold=8))),
 'at_MayinBirakici':  ('Mayın Bırakıcı', .11, 5500, lambda: mix(tone(420, 300, .05, H, .5), tone(880, 880, .05, Q, .4, start=.08))),
 'at_GudumluRoket':   ('Güdümlü Roket', .12, 5000, lambda: mix(noise(.22, 400, 4500, .7, att=.02, hold=8, curve=3), tone(300, 900, .20, Q, .35, curve=2))),
 'at_YapiskanBomba':  ('Yapışkan Bomba', .12, 4500, lambda: mix(tone(620, 260, .07, H, .5), tone(300, 480, .06, H, .4, start=.07))),
 # Savaş
 'hit':         ('İsabet', .10, 7000, lambda: mix(tone(440, 220, .05, H, .5), noise(.05, 800, 8000, .4, hold=6))),
 'enemyDeath':  ('Düşman ölümü', .14, 6500, lambda: mix(noise(.24, 300, 7000, .8, hold=14, curve=4), tone(600, 120, .20, H, .35))),
 'explosion':   ('Patlama', .16, 4200, lambda: mix(noise(.34, 220, 4200, 1.0, hold=22, curve=4), tone(380, 120, .16, H, .25))),
 'dashWarning': ('Saldırı uyarısı', .16, 6000, lambda: seq((880, 1175), .07, Q, .08)),
 'dash':        ('Atılma', .10, 5000, lambda: mix(noise(.13, 500, 5000, .7, att=.015, hold=5, curve=3), tone(380, 900, .10, Q, .25, curve=1.5))),
 'playerHurt':  ('Hasar alma', .16, 5000, lambda: mix(tone(330, 160, .11, H, .5, curve=2), tone(260, 130, .14, H, .5, start=.10, curve=3))),
 'playerDeath': ('Ölüm', .15, 5000, lambda: seq((659, 523, 440, 330, 262), .10, H, .32)),
 'orbPickup':   ('Orb toplama', .10, 6000, lambda: mix(tone(988, 988, .06, H, .4, curve=1), tone(1319, 1319, .16, H, .4, start=.06))),
 'tapeRewind':  ('Kaset geri sarar', .09, 5200, lambda: mix(noise(1.9, 900, 5200, .35, att=.2, hold=7, curve=.4),
                    *[tone(420 * 1.022 ** i * (1.12 if i % 2 else 1), 460 * 1.022 ** i, .04, Q, .4, curve=1.2, start=i * .04) for i in range(46)])),
 # Kapı, kazanma, menü
 'exitOpen':    ('Çıkış açıldı', .11, 5500, lambda: seq((523, 784), .09, H, .18)),
 'exitEnter':   ('Kaçış', .12, 6000, lambda: seq((523, 659, 784, 1047), .06, Q, .20)),
 'portalEnter': ('Oyuna giriş', .11, 5000, lambda: mix(*[tone(300 * 1.19 ** i, 300 * 1.19 ** (i + 1), .06, Q, .4, curve=1, start=i * .045) for i in range(9)])),
 'tubeFlow':    ('Orb akışı', .08, 5000, lambda: mix(*[tone(f, f * 1.3, .04, H, .4, curve=2, start=i * .05) for i, f in enumerate((520, 620, 560))])),
 'tubeFull':    ('Dalga ya da kapı tamam', .13, 6000, lambda: seq((523, 659, 784, 659, 1047), .075, Q, .30)),
 'weaponUnlock':('Yeni silah, gelişim', .13, 6000, lambda: seq((392, 587, 784, 1175), .07, H, .26)),
 'uiClick':     ('Menü', .08, 5000, lambda: tone(660, 600, .035, H, .4, curve=2)),
}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    data = {}
    for k, (ad, rms, f, make) in SES.items():
        s = level(low(make(), f), rms)
        data[k] = save(s, os.path.join(OUT, k + '.wav'))
        assert abs(s[-1]) < .01 and max(map(abs, s)) <= .86, k
        print(f'{k}: {len(s)/SR*1000:.0f} ms, tepe {max(map(abs, s)):.2f}')
    def grup(baslik, keys): return f'<h2>{baslik}</h2><div>' + ''.join(f'<button data-k="{k}">{SES[k][0]}</button>' for k in keys) + '</div>'
    ks = list(SES); i, j = ks.index('hit'), ks.index('exitOpen')
    open(os.path.join(KOK, 'docs', 'mockups', 'ses', 'savas.html'), 'w', encoding='utf-8').write(f'''<!DOCTYPE html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Savaş sesleri</title>
<style>body{{background:#171a21;color:#e6e6e6;font:17px system-ui;max-width:680px;margin:32px auto;padding:0 16px}}h2{{font-size:18px;margin:28px 0 10px}}
div{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}}button{{min-height:52px;font:500 16px system-ui;color:#e6e6e6;background:#2a2f3a;border:2px solid #444b5a;border-radius:6px;cursor:pointer}}
button:hover{{background:#363d4b}}button.on{{background:#e6e6e6;color:#171a21}}button:focus-visible{{outline:3px solid #ffd27a}}</style>
<h1>Savaş sesleri</h1>{grup('Silahlar', ks[:i])}{grup('Savaş', ks[i:j])}{grup('Kapı, kazanma, menü', ks[j:])}
<script>const D={{{','.join(f'"{k}":"{v}"' for k, v in data.items())}}};
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{{const a=new Audio('data:audio/wav;base64,'+D[b.dataset.k]);b.classList.add('on');a.onended=()=>b.classList.remove('on');a.play()}});</script></html>''')
