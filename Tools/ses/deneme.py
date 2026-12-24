# Ses deneme paketi: beş ses, üçer tarz. Çalıştır: PYTHONUTF8=1 python Tools/ses/deneme.py
# Çıktı: docs/mockups/ses/*.wav ve tıklayıp dinlenen docs/mockups/ses/dinle.html
# Kural: derin "bang/dong" vuruşu, çan ve fısıltı yok.
import os
from sentez import *
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'mockups', 'ses')

S = {
 'ates': ('Ateş etme', 0.13, {
    'A': lambda: low(mix(tone(720, 300, .09, tri, .8), noise(.04, 900, 5000, .5)), 5000),
    'B': lambda: low(tone(980, 260, .10, sq(.25), .6, curve=3), 7000),
    'C': lambda: mix(noise(.09, 500, 3500, 1.2, curve=7), tone(330, 150, .08, sin, .7))}),
 'isabet': ('Düşmana isabet', 0.12, {
    'A': lambda: low(mix(tone(520, 380, .06, tri, .7), noise(.03, 1500, 6000, .4)), 6000),
    'B': lambda: low(mix(tone(440, 220, .05, sq(.5), .5), noise(.05, 800, 8000, .4, hold=6)), 7000),
    'C': lambda: mix(noise(.05, 900, 4500, 1.2, curve=8), tone(240, 170, .06, sin, .8))}),
 'olum': ('Düşman ölümü', 0.15, {
    'A': lambda: low(mix(tone(420, 840, .07, tri, .6, curve=2), tone(840, 500, .14, tri, .6, start=.06), noise(.14, 1200, 6000, .4, start=.05)), 6000),
    'B': lambda: low(mix(noise(.24, 300, 7000, .8, hold=14, curve=4), tone(600, 120, .20, sq(.5), .35)), 6500),
    'C': lambda: low(mix(noise(.20, 350, 2800, 1.6, curve=6), tone(300, 130, .13, sin, .7), noise(.10, 700, 2500, .4, start=.05, seed=4)), 2200)}),
 'orb': ('Orb toplama', 0.11, {
    'A': lambda: mix(tone(784, 784, .07, sin, .6, curve=3), tone(1175, 1175, .16, sin, .6, start=.05, curve=5)),
    'B': lambda: low(mix(tone(988, 988, .06, sq(.5), .4, curve=1), tone(1319, 1319, .16, sq(.5), .4, start=.06)), 6000),
    'C': lambda: mix(tone(520, 1040, .10, sin, .9, curve=3), noise(.03, 3000, 8000, .2))}),
 'hasar': ('Hasar alma', 0.16, {
    'A': lambda: low(mix(tone(400, 210, .20, tri, .9, curve=3), noise(.06, 500, 3000, .5)), 3500),
    'B': lambda: low(mix(tone(330, 160, .11, sq(.5), .5, curve=2), tone(260, 130, .14, sq(.5), .5, start=.10, curve=3)), 5000),
    'C': lambda: mix(noise(.12, 300, 2200, 1.3, curve=6), tone(260, 150, .16, sin, .8), tone(1500, 900, .08, tri, .12, start=.03))}),
}

def fight(c):
    """Aynı tarzın kısa bir çatışması: sesler art arda gelince yoruyor mu?"""
    ev = [(.2 + i * .22, 'ates') for i in range(22)] + [(.3 + i * .22, 'isabet') for i in range(22) if i % 4 != 3]
    ev += [(t, 'olum') for t in (1.0, 1.9, 2.8, 3.6, 4.7)] + [(t + d, 'orb') for t in (1.4, 2.3, 3.2, 4.0) for d in (0, .12, .24)] + [(2.5, 'hasar'), (4.3, 'hasar')]
    out = [0.0] * int(5.8 * SR)
    for t, k in ev:
        for i, v in enumerate(clips[k][c], int(t * SR)):
            if i < len(out): out[i] += v * .8
    p = max(map(abs, out))
    return [v * min(1, .9 / p) for v in out]

clips = {k: {c: level(f(), rms) for c, f in opts.items()} for k, (_, rms, opts) in S.items()}
data, info = {}, []
for k in S:
    for c in 'ABC':
        s = clips[k][c]; data[k + c] = save(s, os.path.join(OUT, k + '_' + c + '.wav'))
        z = sum(1 for i in range(1, len(s)) if (s[i] >= 0) != (s[i - 1] >= 0)) / 2 / (len(s) / SR)
        info.append(f'{k}_{c}: {len(s)/SR*1000:.0f} ms, tepe {max(map(abs,s)):.2f}, ortalama perde ~{z:.0f} Hz, son örnek {abs(s[-1]):.3f}')
for c in 'ABC': data['savas' + c] = save(fight(c), os.path.join(OUT, 'savas_' + c + '.wav'))
print('\n'.join(info))
T = {'A': 'Yumuşak', 'B': 'Eski konsol', 'C': 'Tok'}
rows = ''.join(f'<tr><th>{n}</th>' + ''.join(f'<td><button data-k="{k}{c}">{c}</button></td>' for c in 'ABC') + '</tr>'
               for k, n in [('savas', 'Kısa çatışma')] + [(k, v[0]) for k, v in S.items()])
html = f'''<!DOCTYPE html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Ses denemesi</title>
<style>body{{background:#171a21;color:#e6e6e6;font:17px system-ui;max-width:620px;margin:32px auto;padding:0 16px}}
table{{width:100%;border-collapse:collapse;table-layout:fixed}}th{{text-align:left;font-weight:500;padding:6px 8px 6px 0}}thead th{{text-align:center;color:#b8bcc6}}
td{{padding:6px}}button{{width:100%;min-height:52px;font:600 18px system-ui;color:#e6e6e6;background:#2a2f3a;border:2px solid #444b5a;border-radius:6px;cursor:pointer}}
button:hover{{background:#363d4b}}button.on{{background:#e6e6e6;color:#171a21}}button:focus-visible{{outline:3px solid #ffd27a}}
tbody tr:first-child td,tbody tr:first-child th{{padding-bottom:20px}}</style>
<h1>Ses denemesi</h1><p>Önce en üstteki kısa çatışmaları dinle, sonra tek tek bas.</p>
<table><thead><tr><th></th>{''.join(f'<th>{T[c]}</th>' for c in 'ABC')}</tr></thead><tbody>{rows}</tbody></table>
<script>const D={{{','.join(f'"{k}":"{v}"' for k, v in data.items())}}};let cur,btn;
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{{if(cur){{cur.pause();btn.classList.remove('on')}}
cur=new Audio('data:audio/wav;base64,'+D[b.dataset.k]);btn=b;b.classList.add('on');cur.onended=()=>b.classList.remove('on');cur.play()}});</script></html>'''
open(os.path.join(OUT, 'dinle.html'), 'w', encoding='utf-8').write(html)
