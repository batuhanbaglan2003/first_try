# Açılışta çocuğun televizyona çekilmesi (HomePull): oyunun ortak ezgisi (mi re sol do) gitgide hızlanır ve yükselir,
# ekran bir çizgiye kapanırken aşağı süzülüp susar. Süreler HomePull'daki karelere uyar: sürüklenme 1.8 sn, uçuş 1.65 sn, kapanış.
# Çalıştır: PYTHONUTF8=1 python Tools/ses/cekilme.py   Çıktı: Assets/Audio/Sfx/pullIn.wav
import math, os
from sentez import *
FLY, END = 1.8, 3.45
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'Audio', 'Sfx', 'pullIn.wav')
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
EZGI = (4, 2, 7, 0, 4, 7, 12, 7) # mi re sol do + çıkan arpej, do majörün yarım sesleri

def yap():
    P, t, i = [], 0.0, 0
    while t < END - .03:
        k = t / END; step = .15 * (.034 / .15) ** k           # sekizlikten vızıltıya
        up = int(k * 9) * 2                                   # iki yarım ses iki yarım ses tırmanır
        m = 60 + up + EZGI[i % 8]; v = .30 + .16 * k
        P.append(tone(nota(m), nota(m) * (1 + .02 * k), step * 1.25, sq(.25), v, curve=1.6, start=t))
        if t > FLY: P.append(tone(nota(m + 7), nota(m + 7), step * 1.2, sq(.5), .14, curve=1.6, start=t)) # uçarken ikinci ses
        if i % 4 == 0: P.append(tone(nota(48 + up), nota(48 + up), step * 3.6, tri, .5, curve=1.4, start=t)) # bas, 130 Hz'in altına inmez
        t += step; i += 1
    P.append(tone(1900, 330, .42, sq(.25), .30, curve=2.2, start=END))  # ekran çizgiye toplanır
    P.append(tone(950, 165, .42, tri, .35, curve=2.2, start=END))
    s = mix(*P)
    r = noise(END + .1, 500, 3600, 1.0, att=1.6, curve=.01, hold=3)      # emilen hava: alçaktan başlar, sona doğru büyür
    n = len(r)
    for j in range(min(n, len(s))): s[j] += r[j] * .34 * (j / n) ** 1.8 * (1 + .35 * math.sin(2 * math.pi * (2.5 + 5 * j / n) * j / SR))
    return level(low(s, 5600), .13)

if __name__ == '__main__':
    s = yap(); save(s, OUT); w = SR // 4
    print(f'{len(s)/SR:.2f} sn, tepe {max(map(abs, s)):.2f}, son {abs(s[-1]):.4f}, yükseklik:', ' '.join(f'{math.sqrt(sum(v*v for v in s[a:a+w])/w):.3f}' for a in range(0, len(s) - w, w)))
