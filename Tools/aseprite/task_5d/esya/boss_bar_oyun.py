# Boss barlarının oyun dosyası (çizimler: boss_bar.py) → Assets/Resources/BossBars.png, BossHud okur.
# python -B Tools/aseprite/task_5d/esya/boss_bar_oyun.py <geçici klasör> <oda png klasörü>
# Satır: Dev, Vezir, Yarışçı, Mantar, Çekirdek'in dört rengi ve kendi yüzü. Sütun: boş, yeni giden can (beyaz), dolu, eşik.
# Eşik haritası: kırmızı kanal o pikselin dolu göründüğü en az can (0-100), yeşil kanal beyaz göründüğü en az değer; 255 hiç.
import sys, os
import boss_bar as B
from parcala import rgba_png
W, H, X0, Y0, N, BOS = 240, 52, 12, 6, 100, (255, 0, 255)
B.SKY = 'FF00FF'; yer = []; B.yazi = lambda c, m, x, y, k='', al=0, g=None: yer.append((m, x - X0, y - Y0, al))
BAR = [B.dev, B.vezir, B.yarisci, B.mantar] + [lambda c, x, y, f, s, a=a: B.cekirdek(c, x, y, a, f, s) for a in range(4)] + [B.kendi]
def ciz(bar, f, s): c = B.C(W, H, 'FF00FF'); bar(c, X0, Y0, f, s); return [tuple(map(int, p)) for r in c.a for p in r]
if __name__ == '__main__':
    D = {}
    for i, bar in enumerate(BAR):
        bos, dolu, bey = ciz(bar, 0, 0), ciz(bar, 1, 1), ciz(bar, 0, 1); yer and print(i, yer[-1]); tf, ts = [255] * (W * H), [255] * (W * H)
        for k in range(N, -1, -1):
            for t, son, kare in ((tf, dolu, ciz(bar, k / N, 0)), (ts, bey, ciz(bar, 0, k / N))):
                for q in range(W * H):
                    if son[q] != bos[q] and kare[q] == son[q]: t[q] = k
        for s, im in enumerate((bos, bey, dolu, [(a, b, 0) for a, b in zip(tf, ts)])):
            for q, v in enumerate(im):
                if v != BOS: D[s * W + q % W, i * H + q // W] = v
        dol = [q % W for q in range(W * H) if bos[q] != BOS or dolu[q] != BOS]; print('  en', min(dol), max(dol), 'eşikli', sum(v < 255 for v in tf))
    os.makedirs('Assets/Resources', exist_ok=True); rgba_png('Assets/Resources/BossBars.png', W * 4, H * len(BAR), D); rgba_png(sys.argv[1] + '/bossbars.png', W * 4, H * len(BAR), D)
