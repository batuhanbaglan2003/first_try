# Görev K: Bekçi (Warden) asıl çizimleri ve kontrol sayfası.
# Seçilen taslaklar (docs/tasks/K-bekci-cizim.md, Tools/aseprite/task_k_mockup.py):
#   - GuardianRunner   (36x36, Body):       Seçenek A — Zırhlı Hücumcu (27 kare)
#   - GuardianShooter  (36x36, Body + Gun): Demir Batarya tareti + ayaklı (12 kare)
#   - GuardianExploder (36x36, Body):       Seçenek A — Basınçlı Kazan (30 kare)
#   - GuardianSummoner (36x36, Body):       Seçenek A — Yayın Kulesi (33 kare)
#   - GuardianShielder (48x48, Body):       Seçenek A — Kale Duvarı (36 kare)
#   - GuardianPrism    (48x48, Body):       Seçenek B — Prizma Kulesi (39 kare)
#
# Kullanım:
#   python Tools/aseprite/task_k_guardians.py              # .aseprite dosyaları + bekci_kareler.png
#   python Tools/aseprite/task_k_guardians.py --sheet-only # sadece docs/mockups/K/bekci_kareler.png
#   python Tools/aseprite/task_k_guardians.py --check      # sadece doğrulama (dosya yazmaz)
#   python Tools/aseprite/task_k_guardians.py --only GuardianRunner GuardianShooter
#
# Not: Yalnızca GUARDIANS listesindeki dosyaları yazar; GuardianDasher veya başka hiçbir dosyaya dokunmaz.

import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, outlined, png, shift, write_aseprite
import enemies2_gen as e2

OUT_MOCKUP_DIR = os.path.join(ROOT, "docs", "mockups", "K")
OUT_SHEET_PNG = os.path.join(OUT_MOCKUP_DIR, "bekci_kareler.png")

# Kesin 4 renkli Bekçi paleti (yarı saydam piksel yok)
PAL4 = {
    "O": (0x14, 0x16, 0x1F),  # #14161F koyu kontur
    "E": (0x14, 0x16, 0x1F),  # #14161F koyu gövde paneli
    "S": (0x8A, 0x8F, 0xA8),  # #8A8FA8 koyu gri (gölge)
    "L": (0xC9, 0xCC, 0xD9),  # #C9CCD9 açık gri (ara ton)
    "W": (0xF2, 0xF2, 0xF2),  # #F2F2F2 beyaz (ışık / parlama)
}

rect = e2.rect
disc = e2.disc
poly = e2.poly
put = e2.put
volume = e2.volume


# ============================================================================
# Ortak çizim ve gölgeleme yardımcıları
# ============================================================================
def ellipse_fill(px, cx, cy, rx, ry, c="W"):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px[(x, y)] = c


def diamond_core(px, cx, cy, rx=4, ry=4, gaze=0, empty=False, bright=False):
    """Delici ailesinin ortak imzası: koyu panel içinde elmas göz çekirdeği.
    gaze: +1 sağa (side), 0 öne (down). empty=True: hit karesi için koyu/boş çekirdek.
    bright=True: saldırı/şarj için tam beyaz parlayan çekirdek."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            d = abs(x - cx) / float(rx) + abs(y - cy) / float(ry)
            if d <= 1.0:
                if empty:
                    # Koyu/boş elmas: ince koyu gri çerçeve, içi tamamen koyu
                    px[(x, y)] = "S" if d > 0.72 else "E"
                else:
                    px[(x, y)] = "W"
    if empty or bright:
        return
    pr = 1 if min(rx, ry) >= 4 else 0
    rect(px, cx - pr, cy - pr, cx + pr, cy + pr, "E")
    if gaze > 0:
        px[(cx + (pr if pr >= 1 else 1), cy)] = "W"
    else:
        px[(cx, cy - (1 if pr >= 1 else 0))] = "W"


def shade_directional(img):
    """Tek yönlü hacim (ışık sol üstten): alt ve sağ kenarlarda W->L, L->S geçişi.
    Koyu panel (E) içindeki parlak elmas çekirdeğini ve vizör parlamasını bozmaz."""
    out = volume(img)
    body = lambda q: q in img and img[q] != "O"
    for (x, y), c in img.items():
        if c == "L":
            # Açık gri zırhın alt-sağ kenarında koyu gri gölge
            if not body((x, y + 1)) and body((x, y - 1)):
                out[(x, y)] = "S"
            elif not body((x + 1, y)) and not body((x, y + 1)):
                out[(x, y)] = "S"
    return out


def finalize(w, h, px, clamp=True):
    """Tek gövdeye 1px #14161F koyu kontur ve sol-üst ışıklı hacim uygular."""
    out = shade_directional(outlined(px))
    if clamp:
        out = {(x, y): c for (x, y), c in out.items() if 0 <= x < w and 0 <= y < h}
    return out


def finalize_parts(w, h, *parts):
    """Parçalanma (ölüm) kareleri için birden çok parçayı ayrı ayrı konturlayıp birleştirir."""
    merged = {}
    for p in parts:
        if not p:
            continue
        sp = shade_directional(outlined(p))
        for (x, y), c in sp.items():
            if 0 <= x < w and 0 <= y < h:
                # İç piksel her zaman başka bir parçanın konturunun üstüne çıkar
                if (x, y) not in merged or merged[(x, y)] == "O":
                    merged[(x, y)] = c
    return merged


def clamp_px(px, w, h):
    return {(x, y): c for (x, y), c in px.items() if 0 <= x < w and 0 <= y < h}


# ============================================================================
# 1. GuardianRunner (36x36, Body) — Seçenek A: Zırhlı Hücumcu
#    Etiketler: walk(4) hit(1) death(6) walk_down(4) walk_up(4)
#               hit_down(1) hit_up(1) lunge(2) lunge_down(2) lunge_up(2)
# ============================================================================
def _runner_side(step=0, hit=False, lunge=None):
    px = {}
    bob = 1 if step in (1, 3) else 0
    lean = 1 if step in (0, 2) else 0
    dx = -1 if hit else 0
    dy = 0
    ax = [0, 1, 1, 0][step]

    if lunge == 0:
        bob = 2
        lean = -2
        ax = -3
    elif lunge == 1:
        bob = -1
        lean = 1
        ax = 2

    ox = lean + dx
    oy = bob + dy

    # Kalın zırhlı bacaklar (step'e göre adım döngüsü)
    if lunge == 0:
        bx, bl, fx, fl = 8, 0, 20, 0
    elif lunge == 1:
        bx, bl, fx, fl = 6, 2, 15, 1
    else:
        bx, bl, fx, fl = [
            (9, 0, 20, 1),
            (12, 0, 18, 0),
            (20, 1, 9, 0),
            (18, 0, 12, 0),
        ][step]

    # Arka bacak (koyu gri)
    rect(px, bx + dx, 25 + oy, bx + 4 + dx, 32 - bl + dy, "S")
    rect(px, bx + 1 + dx, 26 + oy, bx + 3 + dx, 28 + oy, "L")
    rect(px, bx - 1 + dx, 31 - bl + dy, bx + 5 + dx, 33 - bl + dy, "S")

    # Ön bacak (açık gri + beyaz dizlik)
    rect(px, fx + dx, 25 + oy, fx + 4 + dx, 32 - fl + dy, "L")
    rect(px, fx + dx, 27 + oy, fx + 5 + dx, 29 + oy, "W")
    rect(px, fx + dx, 32 - fl + dy, fx + 6 + dx, 33 - fl + dy, "S")

    # Kalın koyu gövde paneli + sol/alt zırh + elmas göz çekirdeği
    rect(px, 10 + ox, 15 + oy, 24 + ox, 25 + oy, "E")
    rect(px, 9 + ox, 15 + oy, 11 + ox, 25 + oy, "L")
    rect(px, 10 + ox, 24 + oy, 24 + ox, 25 + oy, "S")
    diamond_core(px, 18 + ox, 20 + oy, 4, 4, gaze=1, empty=hit, bright=(lunge == 1))

    # Gövdeye bağlı ağır omuz plakası
    poly(px, [(6 + ox, 13 + oy), (13 + ox, 13 + oy), (13 + ox, 21 + oy), (7 + ox, 20 + oy)], "W")
    rect(px, 7 + ox, 19 + oy, 12 + ox, 20 + oy, "S")

    # Öne uzanan zırhlı kol bıçağı
    bx0 = 23 + ox + ax
    tip_x = min(34, bx0 + 10)
    rect(px, min(23 + ox, bx0), 19 + oy, min(31, bx0 + 5), 22 + oy, "L")
    poly(px, [(min(31, bx0 + 4), 18 + oy), (tip_x, 20 + oy), (min(31, bx0 + 4), 23 + oy)], "W")
    rect(px, min(31, bx0 + 4), 22 + oy, min(33, tip_x - 2), 22 + oy, "S")

    if lunge == 1:
        # Saldırı anı bıçağa bitişik parlak kesme yayı (kopuk piksel yok)
        poly(px, [(27 + ox, 16 + oy), (34, 19 + oy), (34, 21 + oy), (27 + ox, 24 + oy)], "W")
        rect(px, 28 + ox, 19 + oy, 33, 21 + oy, "W")

    # Kapüşonlu/kubbeli Runner miğferi + vizör yarığı
    ellipse_fill(px, 18.0 + ox, 10.0 + oy, 7.5, 5.5, "W")
    poly(px, [(12 + ox, 5 + oy), (19 + ox, 2 + oy), (21 + ox, 5 + oy)], "L")
    rect(px, 11 + ox, 10 + oy, 25 + ox, 11 + oy, "S")
    rect(px, 15 + ox, 11 + oy, 25 + ox, 14 + oy, "E")
    if not hit:
        vx0 = 20 + ox if lunge == 1 else 19 + ox
        rect(px, vx0, 12 + oy, min(33, 24 + ox), 13 + oy, "W")
    else:
        rect(px, 20 + ox, 12 + oy, 23 + ox, 13 + oy, "S")

    return finalize(36, 36, px)


def _runner_down(step=0, hit=False, lunge=None):
    px = {}
    bob = 1 if step in (1, 3) else 0
    dy = -1 if hit else 0
    if lunge == 0:
        bob = -1
    elif lunge == 1:
        bob = 2
    oy = bob + dy

    # Önden bacaklar (simetrik adım)
    ll, rl = [(2, 0), (0, 0), (0, 2), (0, 0)][step]
    if lunge == 0:
        ll, rl = 0, 0
    elif lunge == 1:
        ll, rl = 1, 0
    rect(px, 10, 25 + oy, 15, 32 - ll + dy, "L")
    rect(px, 9, 31 - ll + dy, 15, 33 - ll + dy, "S")
    rect(px, 21, 25 + oy, 26, 32 - rl + dy, "L")
    rect(px, 21, 31 - rl + dy, 27, 33 - rl + dy, "S")

    # Koyu göğüs paneli + elmas göz çekirdeği
    rect(px, 10, 15 + oy, 26, 25 + oy, "E")
    rect(px, 10, 15 + oy, 12, 25 + oy, "L")
    rect(px, 24, 15 + oy, 26, 25 + oy, "L")
    rect(px, 10, 24 + oy, 26, 25 + oy, "S")
    diamond_core(px, 18, 20 + oy, 4, 4, gaze=0, empty=hit, bright=(lunge == 1))

    # İki yanda simetrik ağır omuz plakaları
    poly(px, [(5, 14 + oy), (11, 13 + oy), (11, 22 + oy), (6, 21 + oy)], "W")
    rect(px, 6, 20 + oy, 10, 21 + oy, "S")
    poly(px, [(25, 13 + oy), (31, 14 + oy), (30, 21 + oy), (25, 22 + oy)], "W")
    rect(px, 26, 20 + oy, 30, 21 + oy, "S")

    # Sol önkol kalkanı + sağ ön kol bıçağı
    rect(px, 6, 21 + oy, 10, 26 + oy, "L")
    rect(px, 6, 25 + oy, 10, 26 + oy, "S")
    if lunge == 0:
        # Bıçak yukarı/geri çekilmiş
        rect(px, 26, 17 + oy, 31, 22 + oy, "L")
        poly(px, [(27, 14 + oy), (31, 12 + oy), (32, 18 + oy), (27, 18 + oy)], "W")
    elif lunge == 1:
        # Bıçak öne/aşağıya sert saplama + bitişik beyaz darbe yayı
        rect(px, 25, 21 + oy, 30, 27 + oy, "L")
        poly(px, [(24, 26 + oy), (31, 26 + oy), (28, min(34, 33 + oy))], "W")
        poly(px, [(12, 29 + oy), (24, 29 + oy), (27, min(34, 32 + oy)), (9, min(34, 32 + oy))], "W")
    else:
        rect(px, 26, 21 + oy, 30, 26 + oy, "L")
        poly(px, [(26, 25 + oy), (31, 25 + oy), (29, 30 + oy)], "W")

    # Kubbe miğfer + önden vizör yarığı
    ellipse_fill(px, 18.0, 10.0 + oy, 8.0, 5.5, "W")
    poly(px, [(15, 5 + oy), (18, 2 + oy), (21, 5 + oy)], "L")
    rect(px, 10, 10 + oy, 26, 11 + oy, "S")
    rect(px, 11, 11 + oy, 25, 14 + oy, "E")
    if not hit:
        rect(px, 13, 12 + oy, 16, 13 + oy, "W")
        rect(px, 20, 12 + oy, 23, 13 + oy, "W")
    else:
        rect(px, 14, 12 + oy, 16, 13 + oy, "S")
        rect(px, 20, 12 + oy, 22, 13 + oy, "S")

    return finalize(36, 36, px)


def _runner_up(step=0, hit=False, lunge=None):
    px = {}
    bob = 1 if step in (1, 3) else 0
    dy = 1 if hit else 0
    if lunge == 0:
        bob = 2
    elif lunge == 1:
        bob = -1
    oy = bob + dy

    # Arkadan bacaklar
    ll, rl = [(2, 0), (0, 0), (0, 2), (0, 0)][step]
    if lunge is not None:
        ll, rl = (0, 0) if lunge == 0 else (2, 1)
    rect(px, 10, 25 + oy, 15, min(34, 32 - ll + dy), "S")
    rect(px, 9, min(34, 31 - ll + dy), 15, min(34, 33 - ll + dy), "S")
    rect(px, 21, 25 + oy, 26, min(34, 32 - rl + dy), "L")
    rect(px, 21, min(34, 31 - rl + dy), 27, min(34, 33 - rl + dy), "S")

    # Arkadan zırhlı sırt plakası + omurga çekirdek yarığı
    rect(px, 10, 15 + oy, 26, 25 + oy, "L")
    rect(px, 12, 16 + oy, 24, 24 + oy, "W")
    rect(px, 10, 23 + oy, 26, 25 + oy, "S")
    rect(px, 15, 17 + oy, 21, 23 + oy, "E")
    if not hit:
        rect(px, 17, 18 + oy, 19, 22 + oy, "W" if lunge == 1 else "L")
    else:
        rect(px, 17, 19 + oy, 19, 21 + oy, "S")

    # İki yanda ağır omuz zırhları + sol/sağ kollar
    poly(px, [(5, 14 + oy), (11, 13 + oy), (11, 22 + oy), (6, 21 + oy)], "W")
    rect(px, 6, 20 + oy, 10, 21 + oy, "S")
    poly(px, [(25, 13 + oy), (31, 14 + oy), (30, 21 + oy), (25, 22 + oy)], "W")
    rect(px, 26, 20 + oy, 30, 21 + oy, "S")
    rect(px, 6, 21 + oy, 10, 26 + oy, "L")
    rect(px, 26, 21 + oy, 30, 26 + oy, "L")

    if lunge == 1:
        # Yukarıya bıçak hamlesi + bitişik beyaz darbe yayı
        poly(px, [(25, max(2, 6 + oy)), (31, max(3, 12 + oy)), (26, 15 + oy)], "W")
        poly(px, [(12, max(1, 3 + oy)), (24, max(1, 3 + oy)), (27, max(2, 6 + oy)), (9, max(2, 6 + oy))], "W")

    # Arkadan kubbe miğfer (vizör yok, zırh dikişi ve sırt sorgucu)
    ellipse_fill(px, 18.0, 10.0 + oy, 8.0, 5.5, "W")
    rect(px, 11, 10 + oy, 25, 14 + oy, "L")
    rect(px, 11, 13 + oy, 25, 14 + oy, "S")
    poly(px, [(15, 5 + oy), (18, max(2, 2 + oy)), (21, 5 + oy)], "L")
    rect(px, 17, 6 + oy, 19, 13 + oy, "S")

    return finalize(36, 36, px)


def _runner_death6():
    """GuardianRunner 6 karelik özgün ölüm: kubbe miğfer, kol bıçağı, omuz ve göğüs zırhı parçalanır."""
    # Kare 0: Sert darbe, miğfer geri yatar, göğüs paneli ortadan çatlar, çekirdek söner
    p0 = {}
    rect(p0, 9, 25, 13, 33, "S")
    rect(p0, 20, 25, 24, 33, "L")
    rect(p0, 9, 15, 24, 25, "E")
    rect(p0, 9, 15, 11, 25, "L")
    rect(p0, 16, 15, 18, 25, "W")  # dikey çatlak
    poly(p0, [(5, 14), (12, 14), (12, 21), (6, 20)], "W")
    rect(p0, 23, 20, 28, 23, "L")
    poly(p0, [(27, 19), (33, 21), (27, 24)], "W")
    ellipse_fill(p0, 16.5, 9.0, 7.5, 5.2, "W")
    rect(p0, 14, 10, 23, 13, "E")
    f0 = finalize(36, 36, p0)

    # Kare 1: Miğfer sol üste fırlar, omuz sola, kol bıçağı sağa kopar, göğüs ikiye ayrılır
    helm1 = {}
    ellipse_fill(helm1, 12.0, 7.5, 6.5, 4.5, "W")
    rect(helm1, 10, 9, 17, 11, "E")
    sh1 = {}
    poly(sh1, [(3, 14), (9, 13), (9, 20), (4, 19)], "W")
    chest_l = {}
    rect(chest_l, 10, 16, 15, 25, "E")
    rect(chest_l, 10, 16, 12, 25, "L")
    chest_r = {}
    rect(chest_r, 19, 16, 24, 25, "E")
    rect(chest_r, 22, 16, 24, 25, "L")
    blade1 = {}
    rect(blade1, 26, 18, 29, 21, "L")
    poly(blade1, [(28, 17), (34, 19), (28, 22)], "W")
    legs1 = {}
    rect(legs1, 9, 27, 13, 33, "S")
    rect(legs1, 21, 27, 25, 33, "L")
    f1 = finalize_parts(36, 36, legs1, chest_l, chest_r, sh1, helm1, blade1)

    # Kare 2: Parçalar yere doğru savrulur (miğfer sola, bıçak sağa, göğüs çöker)
    helm2 = {}
    ellipse_fill(helm2, 8.5, 16.0, 5.5, 4.0, "W")
    rect(helm2, 6, 17, 12, 19, "E")
    chest2 = {}
    rect(chest2, 13, 23, 21, 29, "E")
    rect(chest2, 13, 23, 15, 29, "L")
    rect(chest2, 19, 23, 21, 29, "S")
    blade2 = {}
    poly(blade2, [(25, 20), (33, 24), (26, 26)], "W")
    rect(blade2, 24, 22, 27, 25, "L")
    leg2_l = {}
    rect(leg2_l, 7, 29, 12, 33, "S")
    leg2_r = {}
    rect(leg2_r, 22, 29, 27, 33, "L")
    f2 = finalize_parts(36, 36, leg2_l, leg2_r, chest2, helm2, blade2)

    # Kare 3: Yerde dağılmış tanınabilir enkaz (kubbe kabuğu + kırık bıçak + zırh plakaları)
    helm3 = {}
    poly(helm3, [(4, 30), (6, 25), (12, 25), (14, 30)], "L")
    rect(helm3, 6, 28, 12, 30, "E")
    mid3 = {}
    rect(mid3, 16, 28, 21, 32, "S")
    rect(mid3, 17, 28, 20, 29, "L")
    blade3 = {}
    poly(blade3, [(25, 27), (33, 29), (25, 31)], "W")
    rect(blade3, 25, 30, 29, 31, "S")
    f3 = finalize_parts(36, 36, helm3, mid3, blade3)

    # Kare 4: Sönen küçük miğfer, zırh ve bıçak kırıntıları
    p4a = {(6, 29): "L", (7, 29): "L", (8, 30): "S", (7, 30): "S"}
    p4b = {(17, 30): "S", (18, 30): "L", (18, 31): "S"}
    p4c = {(27, 29): "W", (28, 29): "L", (29, 30): "S", (28, 30): "S"}
    f4 = finalize_parts(36, 36, p4a, p4b, p4c)

    # Kare 5: Neredeyse boş (birkaç piksel)
    f5 = {
        (7, 30): "S", (8, 30): "O",
        (18, 31): "S",
        (28, 30): "L", (29, 30): "O",
    }
    return [f0, f1, f2, f3, f4, f5]


def build_guardian_runner():
    walk_s = [_runner_side(i) for i in range(4)]
    hit_s = [_runner_side(0, hit=True)]
    death_s = _runner_death6()
    walk_d = [_runner_down(i) for i in range(4)]
    walk_u = [_runner_up(i) for i in range(4)]
    hit_d = [_runner_down(0, hit=True)]
    hit_u = [_runner_up(0, hit=True)]
    lunge_s = [_runner_side(0, lunge=0), _runner_side(1, lunge=1)]
    lunge_d = [_runner_down(0, lunge=0), _runner_down(1, lunge=1)]
    lunge_u = [_runner_up(0, lunge=0), _runner_up(1, lunge=1)]

    frames = [{"Body": f} for f in (
        walk_s + hit_s + death_s + walk_d + walk_u + hit_d + hit_u + lunge_s + lunge_d + lunge_u
    )]
    tags = [
        ("walk", 0, 3, 120),
        ("hit", 4, 4, 120),
        ("death", 5, 10, 110),
        ("walk_down", 11, 14, 120),
        ("walk_up", 15, 18, 120),
        ("hit_down", 19, 19, 120),
        ("hit_up", 20, 20, 120),
        ("lunge", 21, 22, 110),
        ("lunge_down", 23, 24, 110),
        ("lunge_up", 25, 26, 110),
    ]
    return ("GuardianRunner", 36, 36, ["Body"], frames, tags)


# ============================================================================
# 2. GuardianShooter (36x36, Body + Gun) — Demir Batarya tareti + ayaklı
#    (Seçenek C'nin alçak eğimli zırhlı tareti ve kalın kuşatma topu +
#     Seçenek B'nin iki sağlam zırhlı ayağı)
#    Etiketler: idle(2) fire(1) hit(1) death(6) warn(2)
#    ÖNEMLİ: Gun katmanı tuvalin ortası (18,18) etrafında döner; namlunun dip
#            kısmı (18,18) civarına oturur ve sağa uzanır. Her karede hem Body
#            hem Gun katmanında en az 1 dolu piksel bulunur.
# ============================================================================
def _shooter_body(kind):
    px = {}
    dx = 0
    dy = 0
    hit = (kind == "hit")
    fire = (kind == "fire")
    warn0 = (kind == "warn0")
    warn1 = (kind == "warn1")

    if kind == "idle1":
        dy = 1
    elif warn0:
        dy = 1
    elif warn1:
        dx = -1
        dy = 1
    elif fire:
        dx = -1
    elif hit:
        dx = -1

    # İki sağlam zırhlı ayak (Seçenek B tabanı; yere basar, fire/hit'te 1px geri kayar)
    leg_dx = -1 if (fire or hit) else 0
    # Sol (arka) zırhlı ayak
    rect(px, 6 + leg_dx, 25 + dy, 11 + leg_dx, 32, "S")
    rect(px, 4 + leg_dx, 31, 12 + leg_dx, 33, "S")
    rect(px, 7 + leg_dx, 26 + dy, 10 + leg_dx, 28 + dy, "L")
    # Sağ (ön) zırhlı ayak
    rect(px, 18 + leg_dx, 25 + dy, 23 + leg_dx, 32, "L")
    rect(px, 17 + leg_dx, 31, 25 + leg_dx, 33, "S")
    rect(px, 18 + leg_dx, 26 + dy, 22 + leg_dx, 28 + dy, "W")

    # Alt zırh köprüsü / döner taret boynu
    rect(px, 7 + dx, 23 + dy, 23 + dx, 26 + dy, "S")
    rect(px, 8 + dx, 23 + dy, 22 + dx, 24 + dy, "L")

    # Alçak, öne basık zırhlı taret gövdesi (Seçenek C — Demir Batarya)
    poly(px, [
        (4 + dx, 16 + dy), (8 + dx, 9 + dy), (21 + dx, 10 + dy),
        (25 + dx, 14 + dy), (24 + dx, 23 + dy), (5 + dx, 23 + dy),
    ], "E")
    # Arka eğimli kalın zırh plakası
    poly(px, [
        (3 + dx, 16 + dy), (8 + dx, 9 + dy), (10 + dx, 10 + dy),
        (6 + dx, 23 + dy), (4 + dx, 23 + dy),
    ], "W")
    rect(px, 4 + dx, 19 + dy, 6 + dx, 23 + dy, "L")

    # Üst zırh çatısı + geri yatık sensör sorgucu
    poly(px, [
        (8 + dx, 9 + dy), (21 + dx, 10 + dy),
        (23 + dx, 12 + dy), (8 + dx, 12 + dy),
    ], "W")
    poly(px, [
        (7 + dx, 10 + dy), (9 + dx, 5 + dy),
        (14 + dx, 6 + dy), (16 + dx, 10 + dy),
    ], "L")
    rect(px, 9 + dx, 5 + dy, 12 + dx, 7 + dy, "S" if hit else "W")
    if warn1 or fire:
        rect(px, 9 + dx, 5 + dy, 14 + dx, 8 + dy, "W")

    # Ön taret zırh kenarı (top dönüp uzaklaştığında da taret tam görünür)
    poly(px, [
        (22 + dx, 12 + dy), (25 + dx, 14 + dy),
        (24 + dx, 23 + dy), (22 + dx, 23 + dy),
    ], "L")
    rect(px, 22 + dx, 20 + dy, 24 + dx, 23 + dy, "S")

    # Taret merkezinde (18,18) namlu yatağı yuvası
    rect(px, 17 + dx, 15 + dy, 21 + dx, 20 + dy, "S")
    rect(px, 18 + dx, 16 + dy, 20 + dx, 19 + dy, "E")

    # Koyu taret yüzü çerçevesi + Bekçi elmas çekirdeği
    rect(px, 6 + dx, 13 + dy, 16 + dx, 21 + dy, "E")
    diamond_core(
        px, 11 + dx, 17 + dy, 4, 4,
        gaze=1, empty=hit, bright=(warn1 or fire),
    )

    return finalize(36, 36, px)


def _shooter_gun(kind):
    """Kalın kuşatma topu (Seçenek C): dip kısmı tuvalin ortasına (18,18) oturur ve sağa uzanır."""
    px = {}
    dx = 0
    dy = 0
    hit = (kind == "hit")
    fire = (kind == "fire")
    warn0 = (kind == "warn0")
    warn1 = (kind == "warn1")

    if kind == "idle1":
        dy = 1
    elif warn0:
        dy = 1
    elif warn1:
        dx = -1
        dy = 1
    elif fire:
        dx = -2
    elif hit:
        dx = -1

    # Namlu dip bloğu / kundak — (18,18) etrafına oturur, taret içine gömülür
    rect(px, 17 + dx, 15 + dy, 23 + dx, 20 + dy, "L")
    rect(px, 18 + dx, 14 + dy, 23 + dx, 21 + dy, "L")
    rect(px, 18 + dx, 15 + dy, 22 + dx, 20 + dy, "S")
    rect(px, 18 + dx, 14 + dy, 22 + dx, 15 + dy, "W")

    # Kalın kuşatma topu namlusu (sağa uzanır)
    rect(px, 22 + dx, 15 + dy, 30 + dx, 20 + dy, "W")
    rect(px, 22 + dx, 17 + dy, 30 + dx, 18 + dy, "L")
    rect(px, 22 + dx, 19 + dy, 30 + dx, 20 + dy, "S")

    # Yan soğutma / enerji yarığı
    rect(px, 24 + dx, 17 + dy, 28 + dx, 18 + dy, "E")
    if hit:
        rect(px, 25 + dx, 17 + dy, 27 + dx, 17 + dy, "S")
    elif warn0:
        rect(px, 24 + dx, 17 + dy, 28 + dx, 18 + dy, "W")
    elif warn1 or fire:
        rect(px, 24 + dx, 16 + dy, 29 + dx, 19 + dy, "W")
    else:
        rect(px, 25 + dx, 17 + dy, 27 + dx, 17 + dy, "W")

    # Geniş namlu freni / ağız bileziği
    rect(px, 29 + dx, 14 + dy, 33 + dx, 21 + dy, "L")
    rect(px, 29 + dx, 14 + dy, 32 + dx, 15 + dy, "W")
    rect(px, 29 + dx, 20 + dy, 33 + dx, 21 + dy, "S")

    if hit:
        rect(px, 32 + dx, 16 + dy, 33 + dx, 19 + dy, "E")
    elif warn0:
        rect(px, 32 + dx, 16 + dy, 34 + dx, 19 + dy, "W")
    elif warn1:
        rect(px, 31 + dx, 15 + dy, 34 + dx, 20 + dy, "W")
        poly(px, [
            (32 + dx, 14 + dy), (34, 17 + dy),
            (34, 18 + dy), (32 + dx, 21 + dy),
        ], "W")
    elif fire:
        rect(px, 30 + dx, 15 + dy, 33, 20 + dy, "W")
        # Namlu ağzına bitişik parlak patlama konisi
        poly(px, [
            (30 + dx, 12 + dy), (34, 17 + dy),
            (34, 18 + dy), (30 + dx, 23 + dy),
        ], "W")
    else:
        rect(px, 32 + dx, 16 + dy, 33 + dx, 19 + dy, "E")
        px[(32 + dx, 17 + dy)] = "W"

    return finalize(36, 36, px)


def _shooter_death6():
    """GuardianShooter 6 karelik özgün ölüm: Demir Batarya tareti, kalın kuşatma topu ve
    iki zırhlı ayak kendi parçalarına ayrılır. Her karede hem Body hem Gun dolu döner."""
    out = []

    # Kare 0: Taret gövdesi ortadan çatlar, elmas çekirdek söner; kuşatma topu 1px aşağı çöker
    b0 = {}
    rect(b0, 5, 25, 10, 32, "S")
    rect(b0, 3, 31, 11, 33, "S")
    rect(b0, 19, 25, 24, 32, "L")
    rect(b0, 18, 31, 26, 33, "S")
    rect(b0, 7, 23, 23, 26, "S")
    poly(b0, [(4, 16), (8, 9), (21, 10), (25, 14), (24, 23), (5, 23)], "E")
    poly(b0, [(3, 16), (8, 9), (10, 10), (6, 23), (4, 23)], "W")
    poly(b0, [(8, 9), (21, 10), (23, 12), (8, 12)], "W")
    poly(b0, [(6, 9), (8, 4), (13, 5), (15, 9)], "L")
    rect(b0, 12, 9, 14, 23, "W")  # dikey zırh çatlağı
    g0 = {}
    rect(g0, 17, 16, 23, 21, "L")
    rect(g0, 18, 15, 23, 22, "S")
    rect(g0, 22, 16, 30, 21, "W")
    rect(g0, 22, 20, 30, 21, "S")
    rect(g0, 24, 18, 28, 19, "E")
    rect(g0, 29, 15, 33, 22, "L")
    rect(g0, 32, 17, 33, 20, "E")
    out.append((finalize(36, 36, b0), finalize(36, 36, g0)))

    # Kare 1: Taret çatısı + sorguç yukarı fırlar, taret ikiye ayrılır, ayaklar dışa açılır;
    # kuşatma topunun namlusu ile namlu freni kopup düşmeye başlar
    roof1 = {}
    poly(roof1, [(6, 10), (9, 6), (20, 7), (22, 10)], "W")
    poly(roof1, [(6, 7), (8, 3), (13, 4), (14, 7)], "L")
    hull1_l = {}
    poly(hull1_l, [(3, 16), (7, 12), (12, 12), (11, 23), (4, 23)], "E")
    poly(hull1_l, [(3, 16), (7, 12), (9, 13), (6, 23), (4, 23)], "W")
    hull1_r = {}
    rect(hull1_r, 16, 13, 24, 23, "E")
    rect(hull1_r, 21, 14, 24, 23, "L")
    leg1_l = {}
    rect(leg1_l, 4, 26, 9, 32, "S")
    rect(leg1_l, 2, 31, 10, 33, "S")
    leg1_r = {}
    rect(leg1_r, 20, 26, 25, 32, "L")
    rect(leg1_r, 19, 31, 27, 33, "S")
    barrel1 = {}
    rect(barrel1, 18, 17, 28, 22, "W")
    rect(barrel1, 18, 20, 28, 22, "S")
    rect(barrel1, 21, 19, 25, 20, "E")
    muzzle1 = {}
    rect(muzzle1, 30, 19, 34, 25, "L")
    rect(muzzle1, 30, 19, 33, 20, "W")
    rect(muzzle1, 33, 21, 34, 23, "E")
    out.append((
        finalize_parts(36, 36, leg1_l, leg1_r, hull1_l, hull1_r, roof1),
        finalize_parts(36, 36, barrel1, muzzle1),
    ))

    # Kare 2: Taret çatısı sola devrilir, gövde çöker, ayaklar yan yatar; top ve ağız bileziği sağ alta düşer
    roof2 = {}
    poly(roof2, [(2, 20), (5, 16), (14, 17), (15, 21)], "W")
    poly(roof2, [(4, 17), (6, 14), (10, 15), (11, 17)], "L")
    hull2 = {}
    rect(hull2, 11, 23, 21, 30, "E")
    rect(hull2, 11, 28, 21, 30, "S")
    leg2_l = {}
    rect(leg2_l, 3, 29, 10, 33, "S")
    rect(leg2_l, 4, 29, 8, 30, "L")
    leg2_r = {}
    rect(leg2_r, 19, 29, 25, 33, "L")
    rect(leg2_r, 19, 31, 25, 33, "S")
    barrel2 = {}
    poly(barrel2, [(21, 22), (30, 25), (29, 29), (20, 26)], "W")
    rect(barrel2, 23, 25, 27, 26, "E")
    muzzle2 = {}
    rect(muzzle2, 29, 28, 34, 33, "L")
    rect(muzzle2, 30, 31, 34, 33, "S")
    out.append((
        finalize_parts(36, 36, leg2_l, leg2_r, hull2, roof2),
        finalize_parts(36, 36, barrel2, muzzle2),
    ))

    # Kare 3: Yerde dağılmış tanınabilir enkaz (taret çatısı, ayak zırhı, kalın top borusu + ağız halkası)
    b3a = {}
    poly(b3a, [(3, 30), (5, 26), (13, 27), (14, 31)], "L")
    rect(b3a, 5, 26, 10, 28, "W")
    b3b = {}
    rect(b3b, 15, 28, 22, 32, "S")
    rect(b3b, 16, 28, 20, 29, "L")
    g3a = {}
    rect(g3a, 23, 26, 31, 29, "W")
    rect(g3a, 23, 28, 31, 29, "S")
    rect(g3a, 25, 27, 28, 27, "E")
    g3b = {}
    rect(g3b, 29, 30, 34, 33, "L")
    rect(g3b, 30, 32, 34, 33, "S")
    out.append((
        finalize_parts(36, 36, b3a, b3b),
        finalize_parts(36, 36, g3a, g3b),
    ))

    # Kare 4: Küçülen taret, ayak ve top parçaları
    b4a = {(5, 29): "L", (6, 29): "L", (7, 29): "W", (6, 30): "S", (7, 30): "S"}
    b4b = {(16, 30): "S", (17, 30): "L", (18, 31): "S"}
    g4a = {(25, 28): "W", (26, 28): "L", (27, 28): "L", (26, 29): "S"}
    g4b = {(30, 31): "L", (31, 31): "S", (32, 31): "S"}
    out.append((
        finalize_parts(36, 36, b4a, b4b),
        finalize_parts(36, 36, g4a, g4b),
    ))

    # Kare 5: Neredeyse boş — ama HEM Body HEM Gun dolu (Unity boş cel hatası yok!)
    b5 = {(6, 30): "S", (7, 30): "O", (17, 31): "S", (18, 31): "O"}
    g5 = {(26, 29): "L", (27, 29): "O", (31, 31): "S"}
    out.append((b5, g5))

    return out


def build_guardian_shooter():
    death_pairs = _shooter_death6()
    frames = [
        {"Body": _shooter_body("idle0"), "Gun": _shooter_gun("idle0")},
        {"Body": _shooter_body("idle1"), "Gun": _shooter_gun("idle1")},
        {"Body": _shooter_body("fire"),  "Gun": _shooter_gun("fire")},
        {"Body": _shooter_body("hit"),   "Gun": _shooter_gun("hit")},
    ]
    for bf, gf in death_pairs:
        frames.append({"Body": bf, "Gun": gf})
    frames.append({"Body": _shooter_body("warn0"), "Gun": _shooter_gun("warn0")})
    frames.append({"Body": _shooter_body("warn1"), "Gun": _shooter_gun("warn1")})

    tags = [
        ("idle", 0, 1, 400),
        ("fire", 2, 2, 100),
        ("hit", 3, 3, 120),
        ("death", 4, 9, 110),
        ("warn", 10, 11, 130),
    ]
    return ("GuardianShooter", 36, 36, ["Body", "Gun"], frames, tags)


# ============================================================================
# 3. GuardianExploder (36x36, Body) — Seçenek A: Basınçlı Kazan
#    Etiketler: walk(4) swell(3) hit(1) death(6)
#               walk_down(4) swell_down(3) walk_up(4) swell_up(3)
#               hit_down(1) hit_up(1)
# ============================================================================
def _exploder_frame(view="side", step=0, swell=0, hit=False):
    px = {}
    bob = (1 if step in (1, 3) else 0) if swell == 0 else 0
    dx = -1 if (hit and view == "side") else 0
    dy = (-1 if (hit and view == "down") else (1 if (hit and view == "up") else 0))
    oy = bob + dy

    # Şişme katsayısı (swell: 0, 1, 2, 3)
    s = swell
    # Sağlam kısa ayaklar (şişerken dışa açılır)
    ll, rl = [(1, 0), (0, 0), (0, 1), (0, 0)][step] if s == 0 else (0, 0)
    l_leg_x = max(5, 9 - s) + dx
    r_leg_x = min(26, 22 + s) + dx
    rect(px, l_leg_x, 28 + oy, l_leg_x + 4, min(34, 33 - ll + dy), "S")
    rect(px, l_leg_x - 1, min(34, 32 - ll + dy), l_leg_x + 5, min(34, 33 - ll + dy), "S")
    rect(px, r_leg_x, 28 + oy, r_leg_x + 4, min(34, 33 - rl + dy), "L")
    rect(px, r_leg_x - 1, min(34, 32 - rl + dy), r_leg_x + 5, min(34, 33 - rl + dy), "S")

    # Sekizgen koyu basınç kazanı (swell ile genişler; kontur 0..35 içinde kalır)
    x_in_l = max(4, 7 - s) + dx
    x_in_r = min(31, 29 + s) + dx
    x_mid_l = max(8, 12 - s) + dx
    x_mid_r = min(28, 24 + s) + dx
    y_top = max(7, 9 - (1 if s >= 2 else 0)) + oy
    y_bot = min(31, 30 + (1 if s >= 3 else 0)) + oy
    y_m1 = y_top + 5
    y_m2 = y_bot - 5

    poly(px, [
        (x_mid_l, y_top), (x_mid_r, y_top),
        (x_in_r, y_m1), (x_in_r, y_m2),
        (x_mid_r, y_bot), (x_mid_l, y_bot),
        (x_in_l, y_m2), (x_in_l, y_m1),
    ], "E")

    # Simetrik yan muhafaza plakaları + üst/alt basınç kemeri
    lx0 = max(2, x_in_l - 2)
    rx1 = min(33, x_in_r + 2)
    poly(px, [(lx0, y_m1), (x_in_l + 3, y_top), (x_in_l + 4, y_m1 - 1),
              (x_in_l + 3, y_m2 + 1), (x_in_l + 3, y_bot), (lx0, y_m2)], "W")
    poly(px, [(lx0, (y_top + y_bot) // 2 + 1), (x_in_l + 3, (y_top + y_bot) // 2 + 1),
              (x_in_l + 3, y_bot), (lx0, y_m2)], "L")

    poly(px, [(x_in_r - 3, y_top), (rx1, y_m1), (rx1, y_m2),
              (x_in_r - 3, y_bot), (x_in_r - 4, y_m2 + 1), (x_in_r - 3, y_m1 - 1)], "W")
    poly(px, [(x_in_r - 3, (y_top + y_bot) // 2 + 1), (rx1, (y_top + y_bot) // 2 + 1),
              (rx1, y_m2), (x_in_r - 3, y_bot)], "S")

    rect(px, x_in_l + 3, y_top, x_in_r - 3, y_top + 2, "L")
    rect(px, x_in_l + 3, y_bot - 2, x_in_r - 3, y_bot, "S")

    cx = (19 if view == "side" else 18) + dx
    cy = (y_top + y_bot) // 2

    if view == "up":
        # Arkadan bakış: basınç kazanı arka kapağı + perçinli valf (göz yok)
        rect(px, x_in_l + 4, y_top + 3, x_in_r - 4, y_bot - 3, "L")
        rect(px, x_in_l + 6, y_top + 4, x_in_r - 6, y_bot - 4, "S")
        rect(px, 16 + dx, y_top + 3, 20 + dx, y_bot - 3, "E")
        if hit:
            rect(px, 17 + dx, cy - 2, 19 + dx, cy + 2, "E")
        elif s >= 1:
            # Şişerken arka basınç valfi parlak beyaz çatlar
            r_v = 2 + s
            rect(px, 18 + dx - r_v, cy - 1, 18 + dx + r_v, cy + 1, "W")
            rect(px, 17 + dx, cy - r_v, 19 + dx, cy + r_v, "W")
        else:
            rect(px, 17 + dx, cy - 2, 19 + dx, cy + 2, "L")
            px[(18 + dx, cy)] = "W"
    else:
        # Büyük parlayan elmas çekirdek (swell'de büyür ve basınç çatlakları verir)
        if s >= 2:
            # Kazan içi beyaz basınç çatlakları
            rect(px, x_in_l + 4, cy, x_in_r - 4, cy, "W" if s == 3 else "L")
            rect(px, cx, y_top + 3, cx, y_bot - 3, "W" if s == 3 else "L")
        diamond_core(
            px, cx, cy,
            rx=min(7, 5 + (1 if s >= 2 else 0) + (1 if s >= 3 else 0)),
            ry=min(7, 5 + (1 if s >= 2 else 0) + (1 if s >= 3 else 0)),
            gaze=(1 if view == "side" else 0),
            empty=hit,
            bright=(s >= 2),
        )

    # Gövdeye doğrudan bağlı kalın ateşleme bacası + alev tepesi (y >= 1, kontur 0..35 içi)
    rect(px, 14 + dx, y_top - 2, 22 + dx, y_top, "L")
    rect(px, 16 + dx, max(3, y_top - 5), 20 + dx, y_top - 2, "S")
    fdx = [-1, 0, 1, 0][step] if s == 0 else ([-1, 1, 0][s - 1])
    flame_top = max(1, y_top - 7 - (1 if s >= 2 else 0))
    flame_w = 4 + (1 if s >= 2 else 0) + (1 if s >= 3 else 0)
    flame_col = "S" if hit else "W"
    poly(px, [
        (18 + dx + fdx, flame_top),
        (18 + dx + flame_w, max(2, y_top - 4)),
        (18 + dx, max(3, y_top - 2)),
        (18 + dx - flame_w, max(2, y_top - 4)),
    ], flame_col)

    return finalize(36, 36, px)


def _exploder_death6():
    """GuardianExploder 6 karelik özgün ölüm: basınç kazanı patlar, yan zırh kemerleri ve baca fırlar."""
    # Kare 0: Aşırı basınç çatlağı, baca kapağı yukarı kalkar, kazan ortadan yarılır
    p0 = {}
    rect(p0, 8, 28, 12, 33, "S")
    rect(p0, 23, 28, 27, 33, "L")
    poly(p0, [(11, 8), (25, 8), (31, 14), (31, 25), (25, 30), (11, 30), (5, 25), (5, 14)], "E")
    poly(p0, [(3, 14), (9, 8), (10, 13), (9, 26), (9, 30), (3, 25)], "W")
    poly(p0, [(27, 8), (33, 14), (33, 25), (27, 30), (26, 26), (27, 13)], "W")
    rect(p0, 9, 18, 27, 20, "W")
    rect(p0, 17, 10, 19, 28, "W")
    rect(p0, 14, 5, 22, 8, "L")
    rect(p0, 16, 2, 20, 5, "W")
    f0 = finalize(36, 36, p0)

    # Kare 1: Yan zırh kemerleri sola/sağa fırlar, baca tepeye uçar, merkezde patlama halkası
    band_l1 = {}
    poly(band_l1, [(2, 13), (7, 9), (8, 28), (2, 24)], "W")
    band_r1 = {}
    poly(band_r1, [(29, 9), (34, 13), (34, 24), (28, 28)], "W")
    chim1 = {}
    rect(chim1, 15, 2, 21, 5, "L")
    rect(chim1, 16, 1, 20, 2, "W")
    ring1 = {}
    disc(ring1, 18.0, 19.0, 7.0, "W")
    disc(ring1, 18.0, 19.0, 3.5, "E")
    bot1 = {}
    rect(bot1, 12, 29, 24, 32, "S")
    f1 = finalize_parts(36, 36, bot1, ring1, band_l1, band_r1, chim1)

    # Kare 2: Kemerler ve üst/alt kapaklar dışa savrulur, merkez boşalır
    b_l2 = {}
    poly(b_l2, [(1, 14), (5, 11), (6, 24), (1, 22)], "L")
    b_r2 = {}
    poly(b_r2, [(31, 11), (34, 14), (34, 22), (30, 24)], "W")
    top2 = {}
    rect(top2, 13, 4, 23, 7, "L")
    chim2 = {}
    rect(chim2, 23, 2, 27, 5, "S")
    bot2_l = {}
    rect(bot2_l, 7, 29, 13, 33, "S")
    bot2_r = {}
    rect(bot2_r, 23, 29, 29, 33, "L")
    f2 = finalize_parts(36, 36, b_l2, b_r2, top2, chim2, bot2_l, bot2_r)

    # Kare 3: Daha küçük eğimli kazan plakaları ve baca kapağı kenarlarda
    s3_1 = {}
    rect(s3_1, 2, 16, 5, 21, "S")
    s3_2 = {}
    rect(s3_2, 30, 15, 33, 20, "L")
    s3_3 = {}
    rect(s3_3, 14, 5, 20, 7, "L")
    s3_4 = {}
    rect(s3_4, 9, 30, 14, 32, "S")
    s3_5 = {}
    rect(s3_5, 22, 30, 27, 32, "S")
    f3 = finalize_parts(36, 36, s3_1, s3_2, s3_3, s3_4, s3_5)

    # Kare 4: Sönen küçük metal kıymıklar
    k4a = {(3, 18): "S", (4, 18): "L", (4, 19): "S"}
    k4b = {(31, 17): "L", (32, 17): "S", (31, 18): "S"}
    k4c = {(11, 31): "S", (12, 31): "L"}
    k4d = {(24, 31): "S", (25, 31): "S"}
    f4 = finalize_parts(36, 36, k4a, k4b, k4c, k4d)

    # Kare 5: Neredeyse boş (birkaç piksel)
    f5 = {
        (4, 19): "S",
        (31, 18): "S",
        (12, 31): "L", (13, 31): "O",
        (24, 31): "S",
    }
    return [f0, f1, f2, f3, f4, f5]


def build_guardian_exploder():
    w_s = [_exploder_frame("side", step=i) for i in range(4)]
    sw_s = [_exploder_frame("side", swell=i + 1) for i in range(3)]
    h_s = [_exploder_frame("side", step=0, hit=True)]
    d_s = _exploder_death6()

    w_d = [_exploder_frame("down", step=i) for i in range(4)]
    sw_d = [_exploder_frame("down", swell=i + 1) for i in range(3)]
    w_u = [_exploder_frame("up", step=i) for i in range(4)]
    sw_u = [_exploder_frame("up", swell=i + 1) for i in range(3)]
    h_d = [_exploder_frame("down", step=0, hit=True)]
    h_u = [_exploder_frame("up", step=0, hit=True)]

    frames = [{"Body": f} for f in (
        w_s + sw_s + h_s + d_s + w_d + sw_d + w_u + sw_u + h_d + h_u
    )]
    tags = [
        ("walk", 0, 3, 110),
        ("swell", 4, 6, 100),
        ("hit", 7, 7, 120),
        ("death", 8, 13, 110),
        ("walk_down", 14, 17, 110),
        ("swell_down", 18, 20, 100),
        ("walk_up", 21, 24, 110),
        ("swell_up", 25, 27, 100),
        ("hit_down", 28, 28, 120),
        ("hit_up", 29, 29, 120),
    ]
    return ("GuardianExploder", 36, 36, ["Body"], frames, tags)


# ============================================================================
# 4. GuardianSummoner (36x36, Body) — Seçenek A: Yayın Kulesi
#    Etiketler: idle(2) call(2) idle_down(2) call_down(2) idle_up(2) call_up(2)
#               hit(1) death(6) hit_down(1) death_down(6) hit_up(1) death_up(6)
# ============================================================================
def _summoner_frame(view="side", step=0, calling=None, hit=False):
    px = {}
    bob = (1 if step == 1 else 0) if (calling is None and not hit) else 0
    dx = -1 if (hit and view == "side") else 0
    dy = (-1 if (hit and view == "down") else (1 if (hit and view == "up") else 0))
    oy = bob + dy

    pod_out = 1 if calling is not None else 0
    call_peak = (calling == 1)

    # Sağlam ayaklar ve taban kaidesi
    foot_bot = min(34, 33 + dy)
    rect(px, 8 + dx, 28 + oy, 12 + dx, foot_bot, "S")
    rect(px, 23 + dx, 28 + oy, 27 + dx, foot_bot, "S")
    rect(px, 7 + dx, 27 + oy, 28 + dx, 29 + oy, "L")
    rect(px, 7 + dx, 29 + oy, 28 + dx, 29 + oy, "S")

    # Zırhlı CRT ekran kasası
    rect(px, 6 + dx, 10 + oy, 29 + dx, 28 + oy, "W")
    rect(px, 6 + dx, 10 + oy, 8 + dx, 27 + oy, "L")
    rect(px, 6 + dx, 26 + oy, 29 + dx, 28 + oy, "S")

    # İki yana doğrudan cıvatalı zırhlı yavru yuvaları (kopuk değil!)
    lp_x0 = max(1, 2 + dx - pod_out)
    rp_x1 = min(34, 33 + dx + pod_out)
    lp_col = "W" if (calling is not None) else ("S" if view == "side" else "L")
    rp_col = "W"
    rect(px, lp_x0, 15 + oy, 6 + dx, 23 + oy, lp_col)
    rect(px, lp_x0, 22 + oy, 6 + dx, 23 + oy, "S")
    rect(px, lp_x0 + 1, 17 + oy, 5 + dx, 21 + oy, "E")

    rect(px, 29 + dx, 15 + oy, rp_x1, 23 + oy, rp_col)
    rect(px, 29 + dx, 22 + oy, rp_x1, 23 + oy, "S")
    rect(px, 30 + dx, 17 + oy, rp_x1 - 1, 21 + oy, "E")

    # Yavru yuvası içi çekirdek/açılma durumu
    if hit:
        rect(px, lp_x0 + 1, 18 + oy, 4 + dx, 20 + oy, "S")
        rect(px, 31 + dx, 18 + oy, rp_x1 - 1, 20 + oy, "S")
    elif calling is not None:
        # Çağırma karesinde yuvalar genişleyip parlak beyaz enerjiyle açılır
        rect(px, lp_x0 + 1, 16 + oy, 5 + dx, 22 + oy, "W" if call_peak else "L")
        rect(px, lp_x0 + 1, 18 + oy, 4 + dx, 20 + oy, "W")
        rect(px, 30 + dx, 16 + oy, rp_x1 - 1, 22 + oy, "W" if call_peak else "L")
        rect(px, 31 + dx, 18 + oy, rp_x1 - 1, 20 + oy, "W")
    else:
        pc = "W" if step == 0 else "L"
        rect(px, lp_x0 + 1, 18 + oy, 4 + dx, 20 + oy, pc)
        rect(px, 31 + dx, 18 + oy, rp_x1 - 1, 20 + oy, pc)

    # Gövdeye bağlı kalın simetrik V-anten kulesi
    rect(px, 13 + dx, 8 + oy, 22 + dx, 10 + oy, "L")
    poly(px, [(14 + dx, 9 + oy), (16 + dx, 9 + oy), (10 + dx, 3 + oy), (8 + dx, 4 + oy)], "W")
    poly(px, [(19 + dx, 9 + oy), (21 + dx, 9 + oy), (27 + dx, 4 + oy), (25 + dx, 3 + oy)], "W")

    tip_col = "S" if hit else ("W" if (calling is not None or step == 0) else "L")
    rect(px, 8 + dx, max(1, 2 + oy), 10 + dx, 4 + oy, tip_col)
    rect(px, 25 + dx, max(1, 2 + oy), 27 + dx, 4 + oy, tip_col)

    if calling == 0:
        # Anten uçları genişleyen yayın ampulü olur
        rect(px, 7 + dx, 1 + oy, 11 + dx, 4 + oy, "W")
        rect(px, 24 + dx, 1 + oy, 28 + dx, 4 + oy, "W")
    elif calling == 1:
        # Zirve yayın: iki anten ucunu birbirine bağlayan parlak beyaz sinyal yayı (kopuk piksel yok)
        rect(px, 7 + dx, 1 + oy, 11 + dx, 4 + oy, "W")
        rect(px, 24 + dx, 1 + oy, 28 + dx, 4 + oy, "W")
        rect(px, 10 + dx, 2 + oy, 25 + dx, 3 + oy, "W")
        rect(px, 14 + dx, 1 + oy, 21 + dx, 2 + oy, "W")

    # Ekran yüzü (side / down) veya arka soğutma kapağı (up)
    if view == "up":
        rect(px, 8 + dx, 12 + oy, 27 + dx, 25 + oy, "L")
        rect(px, 10 + dx, 13 + oy, 25 + dx, 24 + oy, "S")
        # Soğutma ızgaraları
        for vy in (14, 18, 22):
            rect(px, 10 + dx, vy + oy, 14 + dx, vy + 1 + oy, "E")
            rect(px, 21 + dx, vy + oy, 25 + dx, vy + 1 + oy, "E")
        # Merkez güç kanalı
        rect(px, 16 + dx, 13 + oy, 19 + dx, 24 + oy, "E")
        if hit:
            rect(px, 17 + dx, 15 + oy, 18 + dx, 22 + oy, "E")
        elif calling is not None:
            rect(px, 16 + dx, 14 + oy, 19 + dx, 23 + oy, "W")
            if call_peak:
                rect(px, 14 + dx, 17 + oy, 21 + dx, 20 + oy, "W")
        else:
            rect(px, 17 + dx, 15 + oy, 18 + dx, 22 + oy, "W" if step == 0 else "L")
    else:
        scr_x0 = (10 if view == "side" else 9) + dx
        scr_x1 = (27 if view == "side" else 26) + dx
        rect(px, scr_x0, 12 + oy, scr_x1, 25 + oy, "E")
        if calling is not None:
            # CRT ekranında yatay yayın tarama çizgileri
            rect(px, scr_x0, 18 + oy, scr_x1, 19 + oy, "W" if call_peak else "L")
            if call_peak:
                rect(px, scr_x0 + 1, 14 + oy, scr_x1 - 1, 14 + oy, "L")
                rect(px, scr_x0 + 1, 23 + oy, scr_x1 - 1, 23 + oy, "L")
        cx = (19 if view == "side" else 18) + dx
        diamond_core(
            px, cx, 18 + oy,
            rx=5, ry=4,
            gaze=(1 if view == "side" else 0),
            empty=hit,
            bright=(calling is not None),
        )

    return finalize(36, 36, px)


def _summoner_death6(view="side"):
    """GuardianSummoner 6 karelik özgün ölüm: V-anten kopar, yan yavru kapsülleri fırlar, CRT kasa yarılır."""
    # Kare 0: Ekran/arka kapak çatlar, anten tabanı kırılır, kapsüller 1px dışa açılır
    p0 = {}
    rect(p0, 8, 28, 12, 33, "S")
    rect(p0, 23, 28, 27, 33, "S")
    rect(p0, 7, 27, 28, 29, "L")
    rect(p0, 6, 10, 29, 28, "W")
    rect(p0, 6, 26, 29, 28, "S")
    if view == "up":
        rect(p0, 8, 12, 27, 25, "S")
        rect(p0, 16, 12, 19, 25, "E")
    else:
        rect(p0, 9, 12, 26, 25, "E")
    rect(p0, 17, 10, 18, 27, "W")  # dikey kasa çatlağı
    rect(p0, 9, 18, 26, 19, "W")   # yatay ekran çatlağı
    rect(p0, 1, 15, 6, 23, "L")
    rect(p0, 29, 15, 34, 23, "W")
    rect(p0, 13, 8, 22, 10, "L")
    poly(p0, [(14, 9), (16, 9), (10, 3), (8, 4)], "W")
    poly(p0, [(19, 9), (21, 9), (27, 4), (25, 3)], "W")
    f0 = finalize(36, 36, p0)

    # Kare 1: V-anten kolları yukarı fırlar, yan kapsüller kopar, CRT kasa ikiye ayrılır
    ant_l1 = {}
    poly(ant_l1, [(11, 7), (13, 7), (7, 2), (5, 3)], "W")
    ant_r1 = {}
    poly(ant_r1, [(22, 7), (24, 7), (30, 3), (28, 2)], "W")
    pod_l1 = {}
    rect(pod_l1, 1, 16, 5, 24, "L")
    rect(pod_l1, 2, 18, 4, 22, "E")
    pod_r1 = {}
    rect(pod_r1, 30, 16, 34, 24, "W")
    rect(pod_r1, 31, 18, 33, 22, "E")
    crt_l1 = {}
    rect(crt_l1, 7, 11, 16, 26, "W")
    rect(crt_l1, 9, 13, 15, 24, "S" if view == "up" else "E")
    crt_r1 = {}
    rect(crt_r1, 19, 11, 28, 26, "W")
    rect(crt_r1, 20, 13, 26, 24, "S" if view == "up" else "E")
    base1 = {}
    rect(base1, 8, 28, 27, 30, "L")
    rect(base1, 9, 30, 13, 33, "S")
    rect(base1, 22, 30, 26, 33, "S")
    f1 = finalize_parts(36, 36, base1, crt_l1, crt_r1, pod_l1, pod_r1, ant_l1, ant_r1)

    # Kare 2: Anten çubukları yana savrulur, kapsüller yere düşer, CRT yarım kasaları çöker
    ant_l2 = {}
    rect(ant_l2, 4, 9, 11, 11, "W")
    ant_r2 = {}
    rect(ant_r2, 24, 8, 31, 10, "L")
    pod_l2 = {}
    rect(pod_l2, 2, 24, 6, 30, "L")
    rect(pod_l2, 3, 26, 5, 28, "E")
    pod_r2 = {}
    rect(pod_r2, 29, 24, 33, 30, "W")
    rect(pod_r2, 30, 26, 32, 28, "E")
    crt2 = {}
    rect(crt2, 10, 21, 25, 31, "W")
    rect(crt2, 12, 23, 23, 29, "S" if view == "up" else "E")
    rect(crt2, 10, 29, 25, 31, "S")
    f2 = finalize_parts(36, 36, crt2, pod_l2, pod_r2, ant_l2, ant_r2)

    # Kare 3: Yerde kırık CRT çerçevesi, iki kapsül kabuğu ve yamuk anten parçası
    p3_l = {}
    rect(p3_l, 3, 27, 8, 31, "L")
    rect(p3_l, 4, 29, 7, 30, "E")
    p3_m = {}
    rect(p3_m, 12, 27, 23, 32, "L")
    rect(p3_m, 14, 28, 21, 30, "E")
    p3_r = {}
    rect(p3_r, 27, 27, 32, 31, "W")
    rect(p3_r, 28, 29, 31, 30, "S")
    p3_a = {}
    rect(p3_a, 14, 23, 21, 25, "W")
    f3 = finalize_parts(36, 36, p3_l, p3_m, p3_r, p3_a)

    # Kare 4: Sönen küçük CRT ve kapsül kırıntıları
    k4a = {(5, 29): "L", (6, 29): "S", (6, 30): "S"}
    k4b = {(16, 30): "W", (17, 30): "L", (18, 31): "S"}
    k4c = {(28, 29): "L", (29, 29): "W", (29, 30): "S"}
    f4 = finalize_parts(36, 36, k4a, k4b, k4c)

    # Kare 5: Neredeyse boş (birkaç piksel)
    f5 = {
        (6, 30): "S",
        (17, 31): "L", (18, 31): "O",
        (29, 30): "S", (30, 30): "O",
    }
    return [f0, f1, f2, f3, f4, f5]


def build_guardian_summoner():
    i_s = [_summoner_frame("side", step=0), _summoner_frame("side", step=1)]
    c_s = [_summoner_frame("side", calling=0), _summoner_frame("side", calling=1)]
    i_d = [_summoner_frame("down", step=0), _summoner_frame("down", step=1)]
    c_d = [_summoner_frame("down", calling=0), _summoner_frame("down", calling=1)]
    i_u = [_summoner_frame("up", step=0), _summoner_frame("up", step=1)]
    c_u = [_summoner_frame("up", calling=0), _summoner_frame("up", calling=1)]

    h_s = [_summoner_frame("side", step=0, hit=True)]
    d_s = _summoner_death6("side")
    h_d = [_summoner_frame("down", step=0, hit=True)]
    d_d = _summoner_death6("down")
    h_u = [_summoner_frame("up", step=0, hit=True)]
    d_u = _summoner_death6("up")

    frames = [{"Body": f} for f in (
        i_s + c_s + i_d + c_d + i_u + c_u + h_s + d_s + h_d + d_d + h_u + d_u
    )]
    tags = [
        ("idle", 0, 1, 300),
        ("call", 2, 3, 300),
        ("idle_down", 4, 5, 300),
        ("call_down", 6, 7, 300),
        ("idle_up", 8, 9, 300),
        ("call_up", 10, 11, 300),
        ("hit", 12, 12, 120),
        ("death", 13, 18, 110),
        ("hit_down", 19, 19, 120),
        ("death_down", 20, 25, 110),
        ("hit_up", 26, 26, 120),
        ("death_up", 27, 32, 110),
    ]
    return ("GuardianSummoner", 36, 36, ["Body"], frames, tags)


# ============================================================================
# 5. GuardianShielder (48x48, Body) — Seçenek A: Kale Duvarı
#    Etiketler: walk(4) walk_down(4) walk_up(4)
#               hit(1) death(6) hit_down(1) death_down(6) hit_up(1) death_up(6)
#               block(1) block_down(1) block_up(1)
# ============================================================================
def _shielder_side(step=0, hit=False, blocking=False):
    px = {}
    bob = (1 if step in (1, 3) else 0) if not blocking else 1
    sway = 0 if hit else (1 if blocking else [0, 1, 1, 0][step])
    dx = -1 if hit else 0
    ox = sway + dx
    oy = bob

    # Ağır zırhlı şövalye bacakları (adım döngüsü)
    if blocking:
        bx, bl, fx, fl = 9, 0, 19, 0
    else:
        bx, bl, fx, fl = [
            (9, 0, 18, 1),
            (11, 0, 17, 0),
            (18, 1, 9, 0),
            (17, 0, 11, 0),
        ][step]

    # Arka bacak
    rect(px, bx + dx, 33 + oy, bx + 5 + dx, 43 - bl, "S")
    rect(px, bx - 1 + dx, 42 - bl, bx + 6 + dx, 44 - bl, "S")
    # Ön bacak
    rect(px, fx + dx, 33 + oy, fx + 5 + dx, 43 - fl, "L")
    rect(px, fx + dx, 36 + oy, fx + 5 + dx, 38 + oy, "W")
    rect(px, fx + dx, 42 - fl, fx + 6 + dx, 44 - fl, "S")

    # Koyu şövalye gövde paneli + omuz zırhı + elmas çekirdek
    rect(px, 8 + ox, 16 + oy, 23 + ox, 35 + oy, "E")
    rect(px, 6 + ox, 15 + oy, 11 + ox, 34 + oy, "L")
    poly(px, [(5 + ox, 14 + oy), (13 + ox, 13 + oy), (14 + ox, 21 + oy), (6 + ox, 21 + oy)], "W")
    rect(px, 6 + ox, 19 + oy, 13 + ox, 21 + oy, "S")
    rect(px, 8 + ox, 32 + oy, 23 + ox, 35 + oy, "S")
    diamond_core(px, 15 + ox, 24 + oy, 4, 5, gaze=1, empty=hit, bright=blocking)

    # Gövdeye bitişik ağır şövalye miğferi + arkaya bağlı sorguç
    rect(px, 9 + ox, 6 + oy, 23 + ox, 16 + oy, "W")
    rect(px, 11 + ox, 4 + oy, 21 + ox, 6 + oy, "L")
    poly(px, [(5 + ox, 7 + oy), (11 + ox, 4 + oy), (12 + ox, 9 + oy), (6 + ox, 11 + oy)], "L")
    rect(px, 14 + ox, 9 + oy, 23 + ox, 13 + oy, "E")
    if hit:
        rect(px, 17 + ox, 10 + oy, 22 + ox, 12 + oy, "S")
    else:
        rect(px, 17 + ox, 10 + oy, 22 + ox, 12 + oy, "W")

    # Kalkanı gövdeye yapışık tutan zırhlı kol (gövdeyle birlikte salınır)
    sx0 = 23 + ox
    sx1 = sx0 + 15  # 37..39
    sy0 = 11 + oy
    sy1 = 42 + oy
    rect(px, 19 + ox, 21 + oy, sx0 + 1, 27 + oy, "L")
    rect(px, 19 + ox, 21 + oy, sx0, 22 + oy, "W")
    rect(px, 19 + ox, 26 + oy, sx0 + 1, 27 + oy, "S")

    # Gövdenin önüne hafifçe binen dev perçinli duvar-kalkan (arada boşluk yok)
    rect(px, sx0, sy0, sx1, sy1, "W")
    rect(px, sx0 + 2, sy0 + 2, sx1 - 2, sy1 - 2, "W" if blocking else "L")
    rect(px, sx0, sy1 - 2, sx1, sy1, "S")
    rect(px, sx0 + 5, sy0 + 4, sx0 + 10, sy1 - 4, "E")
    poly(px, [
        (sx0 + 7, 22 + oy), (sx0 + 11, 26 + oy),
        (sx0 + 7, 30 + oy), (sx0 + 3, 26 + oy),
    ], "S" if hit else "W")
    # 2x2 sağlam perçinler
    for rx, ry in ((sx0 + 2, sy0 + 3), (sx1 - 4, sy0 + 3), (sx0 + 2, sy1 - 5), (sx1 - 4, sy1 - 5)):
        rect(px, rx, ry, rx + 1, ry + 1, "E")

    # Kalkanın iç kenarını kavrayan eldiven-tutamak (kolun kalkanı tuttuğu net okunur)
    rect(px, sx0 - 2, 22 + oy, sx0 + 1, 26 + oy, "L")
    rect(px, sx0 - 2, 22 + oy, sx0 + 1, 23 + oy, "W")
    rect(px, sx0 - 2, 25 + oy, sx0 + 1, 26 + oy, "S")

    if blocking:
        # Kalkan ön yüzüne bitişik parlak darbe kalkanı yayı (kopuk piksel yok)
        poly(px, [(sx1, 14 + oy), (min(46, sx1 + 4), 26 + oy), (sx1, 38 + oy)], "W")
        rect(px, sx0 + 6, sy0 + 5, sx0 + 9, sy1 - 5, "W")

    return finalize(48, 48, px)


def _shielder_down(step=0, hit=False, blocking=False):
    px = {}
    bob = (1 if step in (1, 3) else 0) if not blocking else 1
    dy = -1 if hit else 0
    oy = bob + dy

    # Önden ağır zırhlı bacaklar (kalkan altından görünür)
    ll, rl = [(2, 0), (0, 0), (0, 2), (0, 0)][step] if not blocking else (0, 0)
    rect(px, 12, 37 + oy, 18, 44 - ll + dy, "L")
    rect(px, 11, 43 - ll + dy, 18, 45 - ll + dy, "S")
    rect(px, 29, 37 + oy, 35, 44 - rl + dy, "L")
    rect(px, 29, 43 - rl + dy, 36, 45 - rl + dy, "S")

    # Üst gövde + iki yanda ağır omuz plakaları
    rect(px, 11, 14 + oy, 36, 21 + oy, "L")
    poly(px, [(5, 15 + oy), (14, 13 + oy), (14, 21 + oy), (6, 21 + oy)], "W")
    poly(px, [(33, 13 + oy), (42, 15 + oy), (41, 21 + oy), (33, 21 + oy)], "W")

    # Ağır şövalye miğferi + ön vizör
    rect(px, 16, 6 + oy, 31, 17 + oy, "W")
    rect(px, 20, 3 + oy, 27, 6 + oy, "L")
    rect(px, 18, 9 + oy, 29, 13 + oy, "E")
    if hit:
        rect(px, 20, 10 + oy, 27, 12 + oy, "S")
    else:
        rect(px, 20, 10 + oy, 23, 12 + oy, "W")
        rect(px, 25, 10 + oy, 28, 12 + oy, "W")

    # Önde iki kat genişliğinde dev perçinli duvar-kalkan
    sy0 = 17 + oy
    sy1 = 40 + oy
    rect(px, 7, sy0, 40, sy1, "W")
    rect(px, 9, sy0 + 2, 38, sy1 - 2, "W" if blocking else "L")
    rect(px, 7, sy1 - 2, 40, sy1, "S")
    rect(px, 17, sy0 + 2, 30, sy1 - 2, "E")
    diamond_core(px, 24, (sy0 + sy1) // 2, 5, 5, gaze=0, empty=hit, bright=blocking)

    # 2x2 sağlam kalkan perçinleri
    for rx, ry in ((9, sy0 + 3), (37, sy0 + 3), (9, sy1 - 5), (37, sy1 - 5)):
        rect(px, rx, ry, rx + 1, ry + 1, "E")

    if blocking:
        # Kalkan alt/ön kenarına bitişik parlak darbe yayı
        poly(px, [(11, sy1), (36, sy1), (24, min(46, sy1 + 4))], "W")
        rect(px, 11, sy0 + 1, 36, sy0 + 3, "W")

    return finalize(48, 48, px)


def _shielder_up(step=0, hit=False, blocking=False):
    px = {}
    bob = (1 if step in (1, 3) else 0) if not blocking else 1
    dy = 1 if hit else 0
    oy = bob + dy

    # Arkadan ağır zırhlı bacaklar
    ll, rl = [(2, 0), (0, 0), (0, 2), (0, 0)][step] if not blocking else (0, 0)
    rect(px, 12, 35 + oy, 18, min(46, 44 - ll + dy), "S")
    rect(px, 11, min(46, 43 - ll + dy), 18, min(46, 45 - ll + dy), "S")
    rect(px, 29, 35 + oy, 35, min(46, 44 - rl + dy), "L")
    rect(px, 29, min(46, 43 - rl + dy), 36, min(46, 45 - rl + dy), "S")

    # Arkada/önde duran dev duvar-kalkanın iki yandan taşan perçinli kanatları
    rect(px, 5, 17 + oy, 42, 39 + oy, "W" if blocking else "L")
    rect(px, 5, 37 + oy, 42, 39 + oy, "S")
    for rx, ry in ((7, 19 + oy), (39, 19 + oy), (7, 35 + oy), (39, 35 + oy)):
        rect(px, rx, ry, rx + 1, ry + 1, "E")
    if blocking:
        # Yukarı/öne doğru parlayan kalkan darbe kenarı
        rect(px, 5, 14 + oy, 42, 17 + oy, "W")

    # Şövalyenin zırhlı sırt plakası + omurga yarığı
    rect(px, 11, 16 + oy, 36, 36 + oy, "W")
    rect(px, 13, 18 + oy, 34, 34 + oy, "L")
    rect(px, 11, 33 + oy, 36, 36 + oy, "S")
    rect(px, 21, 18 + oy, 26, 33 + oy, "E")
    if hit:
        rect(px, 23, 20 + oy, 24, 31 + oy, "E")
    else:
        rect(px, 23, 20 + oy, 24, 31 + oy, "W" if blocking else "L")

    # İki yanda ağır omuz zırhları
    poly(px, [(7, 15 + oy), (15, 13 + oy), (15, 22 + oy), (8, 22 + oy)], "W")
    poly(px, [(32, 13 + oy), (40, 15 + oy), (39, 22 + oy), (32, 22 + oy)], "W")

    # Arkadan ağır şövalye miğferi (vizör yok, dikey sorguç dikişi)
    rect(px, 16, 6 + oy, 31, 16 + oy, "W")
    rect(px, 16, 12 + oy, 31, 16 + oy, "L")
    rect(px, 21, 3 + oy, 26, 15 + oy, "L")
    rect(px, 22, 5 + oy, 25, 14 + oy, "S")

    return finalize(48, 48, px)


def _shielder_death6(view="side"):
    """GuardianShielder 6 karelik özgün ölüm: dev perçinli duvar-kalkan ikiye yarılır, miğfer ve zırh çöker."""
    # Kare 0: Kalkan ortadan parlak beyaz çatlar, miğfer geri yatar, çekirdek söner
    p0 = {}
    if view == "side":
        rect(p0, 9, 33, 14, 44, "S")
        rect(p0, 18, 33, 23, 44, "L")
        rect(p0, 8, 16, 23, 35, "E")
        rect(p0, 6, 15, 11, 34, "L")
        rect(p0, 9, 6, 23, 16, "W")
        rect(p0, 19, 21, 24, 27, "L")
        rect(p0, 23, 11, 38, 42, "W")
        rect(p0, 25, 13, 36, 40, "L")
        rect(p0, 28, 15, 33, 38, "E")
        rect(p0, 23, 25, 38, 27, "W")  # yatay kalkan çatlağı
        rect(p0, 21, 22, 24, 26, "L")
    else:
        rect(p0, 12, 36, 18, 45, "S")
        rect(p0, 29, 36, 35, 45, "L")
        rect(p0, 16, 6, 31, 17, "W")
        rect(p0, 7, 17, 40, 40, "W")
        rect(p0, 9, 19, 38, 38, "L")
        rect(p0, 22, 17, 25, 40, "W")  # dikey dev kalkan çatlağı
        rect(p0, 7, 27, 40, 29, "W")
    f0 = finalize(48, 48, p0)

    # Kare 1: Dev kalkan iki kalın perçinli bloğa ayrılır, miğfer yukarı fırlar, gövde çöker
    helm1 = {}
    rect(helm1, 14, 3, 27, 12, "W")
    rect(helm1, 18, 6, 26, 9, "E")
    torso1 = {}
    rect(torso1, 10, 18, 24, 34, "E")
    rect(torso1, 7, 17, 13, 33, "L")
    sh_top1 = {}
    rect(sh_top1, 28, 8, 43, 22, "W")
    rect(sh_top1, 30, 10, 41, 20, "L")
    rect(sh_top1, 30, 11, 31, 12, "E")
    rect(sh_top1, 39, 11, 40, 12, "E")
    sh_bot1 = {}
    rect(sh_bot1, 29, 27, 44, 42, "W")
    rect(sh_bot1, 31, 29, 42, 40, "S")
    rect(sh_bot1, 31, 38, 32, 39, "E")
    rect(sh_bot1, 40, 38, 41, 39, "E")
    legs1 = {}
    rect(legs1, 9, 37, 15, 44, "S")
    rect(legs1, 19, 37, 25, 44, "L")
    f1 = finalize_parts(48, 48, legs1, torso1, helm1, sh_top1, sh_bot1)

    # Kare 2: Kalkan parçaları sağa/alta devrilir, miğfer sola yuvarlanır, gövde yere iner
    helm2 = {}
    rect(helm2, 5, 22, 16, 30, "W")
    rect(helm2, 7, 25, 14, 28, "E")
    torso2 = {}
    rect(torso2, 14, 31, 27, 41, "E")
    rect(torso2, 14, 31, 17, 41, "L")
    rect(torso2, 14, 39, 27, 41, "S")
    sh_a2 = {}
    poly(sh_a2, [(29, 20), (44, 23), (42, 33), (27, 30)], "W")
    rect(sh_a2, 31, 24, 39, 29, "L")
    sh_b2 = {}
    rect(sh_b2, 29, 35, 45, 43, "L")
    rect(sh_b2, 31, 37, 43, 41, "S")
    f2 = finalize_parts(48, 48, torso2, helm2, sh_a2, sh_b2)

    # Kare 3: Yerde devrilmiş perçinli kalkan plakası, ezilmiş miğfer ve zırh enkazı
    p3_h = {}
    rect(p3_h, 5, 36, 14, 42, "L")
    rect(p3_h, 7, 39, 12, 41, "E")
    p3_m = {}
    rect(p3_m, 17, 38, 26, 43, "S")
    rect(p3_m, 18, 38, 24, 40, "E")
    p3_s = {}
    rect(p3_s, 29, 35, 44, 43, "W")
    rect(p3_s, 31, 37, 42, 41, "L")
    rect(p3_s, 32, 38, 33, 39, "E")
    rect(p3_s, 40, 38, 41, 39, "E")
    f3 = finalize_parts(48, 48, p3_h, p3_m, p3_s)

    # Kare 4: Sönen küçük zırh ve kalkan parçaları
    k4a = {(8, 40): "L", (9, 40): "S", (9, 41): "S"}
    k4b = {(20, 41): "S", (21, 41): "L", (22, 41): "S"}
    k4c = {(34, 39): "W", (35, 39): "L", (36, 40): "S", (35, 40): "L"}
    f4 = finalize_parts(48, 48, k4a, k4b, k4c)

    # Kare 5: Neredeyse boş (birkaç piksel)
    f5 = {
        (9, 41): "S",
        (21, 41): "S", (22, 41): "O",
        (35, 40): "L", (36, 40): "O",
        (40, 41): "S",
    }
    return [f0, f1, f2, f3, f4, f5]


def build_guardian_shielder():
    w_s = [_shielder_side(i) for i in range(4)]
    w_d = [_shielder_down(i) for i in range(4)]
    w_u = [_shielder_up(i) for i in range(4)]

    h_s = [_shielder_side(0, hit=True)]
    d_s = _shielder_death6("side")
    h_d = [_shielder_down(0, hit=True)]
    d_d = _shielder_death6("down")
    h_u = [_shielder_up(0, hit=True)]
    d_u = _shielder_death6("up")

    b_s = [_shielder_side(0, blocking=True)]
    b_d = [_shielder_down(0, blocking=True)]
    b_u = [_shielder_up(0, blocking=True)]

    frames = [{"Body": f} for f in (
        w_s + w_d + w_u + h_s + d_s + h_d + d_d + h_u + d_u + b_s + b_d + b_u
    )]
    tags = [
        ("walk", 0, 3, 150),
        ("walk_down", 4, 7, 150),
        ("walk_up", 8, 11, 150),
        ("hit", 12, 12, 120),
        ("death", 13, 18, 110),
        ("hit_down", 19, 19, 120),
        ("death_down", 20, 25, 110),
        ("hit_up", 26, 26, 120),
        ("death_up", 27, 32, 110),
        ("block", 33, 33, 120),
        ("block_down", 34, 34, 120),
        ("block_up", 35, 35, 120),
    ]
    return ("GuardianShielder", 48, 48, ["Body"], frames, tags)


# ============================================================================
# 6. GuardianPrism (48x48, Body) — Seçenek B: Prizma Kulesi
#    Etiketler: spin(4) spin_down(4) spin_up(4)
#               hit(1) death(6) hit_down(1) death_down(6) hit_up(1) death_up(6)
#               warn(2) warn_down(2) warn_up(2)
# ============================================================================
def _prism_frame(view="side", step=0, warn=None, hit=False):
    px = {}
    bob = (1 if step in (1, 3) else 0) if (warn is None and not hit) else 0
    dx = -1 if (hit and view == "side") else 0
    dy = (-1 if (hit and view == "down") else (1 if (hit and view == "up") else 0))
    oy = bob + dy

    cx = 24 + dx
    cy = 24 + oy

    # Dönüşle daralıp genişleyen çok yüzlü baklava kristal
    if warn == 1:
        hw = 15
    elif warn == 0:
        hw = 14
    else:
        hw = [14, 12, 15, 13][step]

    # Geniş koyu baklava kristal çekirdeği
    poly(px, [
        (cx, cy - 19), (cx + hw, cy - 6), (cx + hw, cy + 6),
        (cx, cy + 19), (cx - hw, cy + 6), (cx - hw, cy - 6),
    ], "E")

    # Dönüşte kristal yüzeyi boyunca kayan kırılan ışık çizgisi
    if not hit:
        shx = [-4, -1, 2, 5][step] if warn is None else 0
        ray_col = "W" if warn is not None else "L"
        for i in range(-11, 12):
            rx = cx + shx + i // 3
            ry = cy + i
            if (rx, ry) in px and px[(rx, ry)] == "E":
                px[(rx, ry)] = ray_col
        if warn == 1:
            # Işın öncesi tam çapraz prizma parlaması
            rect(px, cx - hw + 3, cy - 1, cx + hw - 3, cy + 1, "W")
            rect(px, cx - 1, cy - 15, cx + 1, cy + 15, "W")

    # Üst ve alt simetrik kalın zırh kemerleri (dönüşte ton geçişi)
    top_col = "W" if (warn is not None or step in (0, 2)) else "L"
    bot_col = "W" if warn == 1 else ("L" if step in (0, 2) else "S")
    poly(px, [
        (cx - hw, cy - 6), (cx, cy - 20), (cx + hw, cy - 6),
        (cx + hw - 5, cy - 6), (cx, cy - 14), (cx - hw + 5, cy - 6),
    ], top_col)
    poly(px, [
        (cx - hw, cy + 6), (cx, cy + 20), (cx + hw, cy + 6),
        (cx + hw - 5, cy + 6), (cx, cy + 14), (cx - hw + 5, cy + 6),
    ], bot_col)

    # Yöne göre dengeleyici zırhlar ve odaklama prizma ucu
    if view == "side":
        # Sol dengeleyici zırh
        lx0 = max(2, cx - hw - 5)
        poly(px, [(lx0, cy - 4), (cx - hw + 2, cy - 7), (cx - hw + 2, cy + 7), (lx0, cy + 4)], "L")
        rect(px, lx0, cy + 2, cx - hw + 2, cy + 4, "S")
        # Sağa uzanan odaklama prizma ucu
        tip_x = min(46, cx + hw + (8 if warn == 1 else 7))
        poly(px, [(cx + hw - 3, cy - 7), (tip_x, cy), (cx + hw - 3, cy + 7)], "W")
        if hit:
            rect(px, cx + hw - 2, cy - 1, min(44, tip_x - 3), cy + 1, "S")
        elif warn == 1:
            # Zirve şarj: odak ucuna bitişik parlak beyaz ışın konisi
            poly(px, [(cx + hw - 2, cy - 9), (46, cy), (cx + hw - 2, cy + 9)], "W")
        elif warn == 0:
            rect(px, cx + hw - 2, cy - 2, min(45, tip_x - 1), cy + 2, "W")
        else:
            rect(px, cx + hw - 2, cy - 1, min(44, tip_x - 3), cy + 1, "E")
            rect(px, cx + hw - 1, cy, min(45, tip_x - 2), cy, "W")
    else:
        # Önden ve arkadan simetrik iki yan dengeleyici kanat
        lx0 = max(2, cx - hw - 4)
        rx1 = min(45, cx + hw + 4)
        poly(px, [(lx0, cy - 4), (cx - hw + 2, cy - 7), (cx - hw + 2, cy + 7), (lx0, cy + 4)], "L")
        rect(px, lx0, cy + 2, cx - hw + 2, cy + 4, "S")
        poly(px, [(rx1, cy - 4), (cx + hw - 2, cy - 7), (cx + hw - 2, cy + 7), (rx1, cy + 4)], "W")
        rect(px, cx + hw - 2, cy + 2, rx1, cy + 4, "S")

        if view == "down":
            # Öne/aşağıya bakan odaklama prizma ucu
            tip_y = min(46, cy + 22)
            poly(px, [(cx - 7, cy + 13), (cx + 7, cy + 13), (cx, tip_y)], "W")
            if warn == 1:
                poly(px, [(cx - 10, cy + 13), (cx + 10, cy + 13), (cx, 46)], "W")
            elif not hit:
                rect(px, cx - 1, cy + 14, cx + 1, min(45, tip_y - 2), "E")
                rect(px, cx, cy + 15, cx, min(45, tip_y - 1), "W")
        else:
            # Yukarı/arkaya bakan odaklama prizma ucu
            tip_y = max(1, cy - 22)
            poly(px, [(cx - 7, cy - 13), (cx + 7, cy - 13), (cx, tip_y)], "W")
            if warn == 1:
                poly(px, [(cx - 10, cy - 13), (cx + 10, cy - 13), (cx, 1)], "W")
            elif not hit:
                rect(px, cx - 1, max(2, tip_y + 2), cx + 1, cy - 14, "E")
                rect(px, cx, max(2, tip_y + 1), cx, cy - 15, "W")

    # Merkez çekirdek: side/down için elmas göz, up için zırhlı sırt prizma kaburgası
    if view == "up":
        poly(px, [(cx, cy - 11), (cx + 9, cy), (cx, cy + 11), (cx - 9, cy)], "L")
        poly(px, [(cx, cy - 8), (cx + 6, cy), (cx, cy + 8), (cx - 6, cy)], "S")
        rect(px, cx - 2, cy - 8, cx + 2, cy + 8, "E")
        if hit:
            rect(px, cx - 1, cy - 6, cx + 1, cy + 6, "E")
        elif warn is not None:
            rect(px, cx - 2, cy - 9, cx + 2, cy + 9, "W")
            if warn == 1:
                poly(px, [(cx, cy - 8), (cx + 6, cy), (cx, cy + 8), (cx - 6, cy)], "W")
        else:
            rect(px, cx - 1, cy - 6, cx + 1, cy + 6, "W" if step in (0, 2) else "L")
    else:
        diamond_core(
            px, cx, cy,
            rx=6, ry=6,
            gaze=(1 if view == "side" else 0),
            empty=hit,
            bright=(warn is not None),
        )

    return finalize(48, 48, px)


def _prism_death6(view="side"):
    """GuardianPrism 6 karelik özgün ölüm: kristal yüzler çapraz yarılır, zırh kemerleri ve prizma kıymıkları dağılır."""
    # Kare 0: Kristalde parlak X-çatlağı, kemerler 1px açılır, çekirdek söner
    p0 = {}
    poly(p0, [(24, 5), (38, 18), (38, 30), (24, 43), (10, 30), (10, 18)], "E")
    poly(p0, [(10, 18), (24, 3), (38, 18), (33, 18), (24, 9), (15, 18)], "W")
    poly(p0, [(10, 30), (24, 45), (38, 30), (33, 30), (24, 39), (15, 30)], "L")
    if view == "side":
        poly(p0, [(5, 20), (12, 17), (12, 31), (5, 28)], "L")
        poly(p0, [(35, 17), (45, 24), (35, 31)], "W")
    else:
        poly(p0, [(6, 20), (12, 17), (12, 31), (6, 28)], "L")
        poly(p0, [(42, 20), (36, 17), (36, 31), (42, 28)], "W")
    for d in range(-11, 12):
        rect(p0, 24 + d, 24 + d, 25 + d, 24 + d, "W")
        rect(p0, 24 + d, 24 - d, 25 + d, 24 - d, "W")
    f0 = finalize(48, 48, p0)

    # Kare 1: Üst ve alt zırh kemerleri ayrılır, merkez kristal 4 keskin üçgene parçalanır, odak ucu kopar
    arch_t1 = {}
    poly(arch_t1, [(11, 14), (24, 2), (37, 14), (32, 14), (24, 7), (16, 14)], "W")
    arch_b1 = {}
    poly(arch_b1, [(11, 34), (24, 46), (37, 34), (32, 34), (24, 41), (16, 34)], "L")
    sh_tl = {}
    poly(sh_tl, [(11, 17), (22, 14), (21, 22), (12, 23)], "E")
    rect(sh_tl, 13, 18, 19, 20, "W")
    sh_tr = {}
    poly(sh_tr, [(26, 14), (37, 17), (36, 23), (27, 22)], "E")
    rect(sh_tr, 29, 18, 34, 20, "L")
    sh_bl = {}
    poly(sh_bl, [(12, 26), (21, 27), (22, 34), (11, 31)], "E")
    rect(sh_bl, 14, 28, 19, 30, "L")
    sh_br = {}
    poly(sh_br, [(27, 27), (36, 26), (37, 31), (26, 34)], "E")
    rect(sh_br, 29, 28, 34, 30, "W")
    tip1 = {}
    poly(tip1, [(39, 19), (46, 24), (39, 29)], "W")
    stab1 = {}
    poly(stab1, [(2, 21), (8, 19), (8, 29), (2, 27)], "L")
    f1 = finalize_parts(48, 48, arch_t1, arch_b1, sh_tl, sh_tr, sh_bl, sh_br, tip1, stab1)

    # Kare 2: Kemerler ve kristal kıymıkları dört yöne savrulur, merkez açılır
    c2_t = {}
    poly(c2_t, [(16, 7), (24, 2), (32, 7), (24, 9)], "W")
    c2_b = {}
    poly(c2_b, [(16, 41), (24, 46), (32, 41), (24, 39)], "L")
    c2_tl = {}
    poly(c2_tl, [(6, 12), (14, 10), (12, 18)], "W")
    c2_tr = {}
    poly(c2_tr, [(34, 10), (42, 12), (36, 18)], "L")
    c2_bl = {}
    poly(c2_bl, [(6, 34), (14, 30), (13, 38)], "L")
    c2_br = {}
    poly(c2_br, [(34, 30), (42, 34), (35, 38)], "W")
    f2 = finalize_parts(48, 48, c2_t, c2_b, c2_tl, c2_tr, c2_bl, c2_br)

    # Kare 3: Kenarlarda keskin prizma kıymıkları
    s3_1 = {}
    poly(s3_1, [(4, 11), (10, 9), (8, 15)], "L")
    s3_2 = {}
    poly(s3_2, [(38, 9), (44, 11), (40, 15)], "W")
    s3_3 = {}
    poly(s3_3, [(5, 36), (11, 34), (9, 40)], "S")
    s3_4 = {}
    poly(s3_4, [(37, 34), (43, 36), (39, 40)], "L")
    s3_5 = {}
    rect(s3_5, 21, 41, 27, 44, "S")
    f3 = finalize_parts(48, 48, s3_1, s3_2, s3_3, s3_4, s3_5)

    # Kare 4: Sönen küçük kristal kıymıkları
    k4a = {(6, 12): "L", (7, 12): "W", (7, 13): "S"}
    k4b = {(40, 12): "W", (41, 12): "L", (40, 13): "S"}
    k4c = {(8, 37): "S", (9, 37): "L"}
    k4d = {(39, 37): "L", (40, 37): "S"}
    f4 = finalize_parts(48, 48, k4a, k4b, k4c, k4d)

    # Kare 5: Neredeyse boş (birkaç kristal tozu pikseli)
    f5 = {
        (7, 13): "L",
        (40, 13): "W", (41, 13): "O",
        (9, 37): "S",
        (39, 37): "S", (40, 37): "O",
    }
    return [f0, f1, f2, f3, f4, f5]


def build_guardian_prism():
    s_s = [_prism_frame("side", step=i) for i in range(4)]
    s_d = [_prism_frame("down", step=i) for i in range(4)]
    s_u = [_prism_frame("up", step=i) for i in range(4)]

    h_s = [_prism_frame("side", step=0, hit=True)]
    d_s = _prism_death6("side")
    h_d = [_prism_frame("down", step=0, hit=True)]
    d_d = _prism_death6("down")
    h_u = [_prism_frame("up", step=0, hit=True)]
    d_u = _prism_death6("up")

    w_s = [_prism_frame("side", step=0, warn=0), _prism_frame("side", step=2, warn=1)]
    w_d = [_prism_frame("down", step=0, warn=0), _prism_frame("down", step=2, warn=1)]
    w_u = [_prism_frame("up", step=0, warn=0), _prism_frame("up", step=2, warn=1)]

    frames = [{"Body": f} for f in (
        s_s + s_d + s_u + h_s + d_s + h_d + d_d + h_u + d_u + w_s + w_d + w_u
    )]
    tags = [
        ("spin", 0, 3, 150),
        ("spin_down", 4, 7, 150),
        ("spin_up", 8, 11, 150),
        ("hit", 12, 12, 120),
        ("death", 13, 18, 110),
        ("hit_down", 19, 19, 120),
        ("death_down", 20, 25, 110),
        ("hit_up", 26, 26, 120),
        ("death_up", 27, 32, 110),
        ("warn", 33, 34, 130),
        ("warn_down", 35, 36, 130),
        ("warn_up", 37, 38, 130),
    ]
    return ("GuardianPrism", 48, 48, ["Body"], frames, tags)


# ============================================================================
# Kayıt tablosu (6 Bekçi)
# ============================================================================
GUARDIANS = [
    ("GuardianRunner",   build_guardian_runner),
    ("GuardianShooter",  build_guardian_shooter),
    ("GuardianExploder", build_guardian_exploder),
    ("GuardianSummoner", build_guardian_summoner),
    ("GuardianShielder", build_guardian_shielder),
    ("GuardianPrism",    build_guardian_prism),
]


# ============================================================================
# Doğrulama: sınırlar, 4 renk, boş cel yok, canlı karelerde kopuk parça yok
# ============================================================================
def _is_connected(px):
    if not px:
        return False
    visited = set()
    start = next(iter(px))
    q = collections.deque([start])
    visited.add(start)
    while q:
        x, y = q.popleft()
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (x + ox, y + oy)
            if nb in px and nb not in visited:
                visited.add(nb)
                q.append(nb)
    return len(visited) == len(px)


def validate_guardian(spec):
    name, w, h, layers, frames, tags = spec
    if not frames:
        raise ValueError(f"{name}: kare yok")

    # Etiket kapsamı ve sıra kontrolü
    expected_idx = 0
    death_indices = set()
    for tname, a, b, ms in tags:
        if a != expected_idx or b < a:
            raise ValueError(f"{name}: etiket aralığı hatalı ({tname}: {a}..{b}, beklenen başlangıç {expected_idx})")
        if tname.startswith("death"):
            for i in range(a, b + 1):
                death_indices.add(i)
        expected_idx = b + 1
    if expected_idx != len(frames):
        raise ValueError(f"{name}: etiketler {expected_idx} kare kapsıyor, toplam {len(frames)} kare var")

    # Her kare ve her katman kontrolü
    for fi, fr in enumerate(frames):
        for ln in layers:
            cel = fr.get(ln)
            if not cel:
                raise ValueError(f"{name} kare {fi} katman '{ln}': BOŞ CEL (Unity içe aktarıcısını bozar!)")
            for (x, y), c in cel.items():
                if not (0 <= x < w and 0 <= y < h):
                    raise ValueError(f"{name} kare {fi} katman '{ln}': sınır dışı ({x},{y})")
                if c not in PAL4:
                    raise ValueError(f"{name} kare {fi} katman '{ln}': izin verilmeyen renk '{c}'")
            if fi not in death_indices:
                if not _is_connected(cel):
                    raise ValueError(f"{name} kare {fi} katman '{ln}': canlı karede kopuk parça var!")
                # Dış kontur kontrolü: her iç pikselin 4 komşusu dolu olmalı (sınır içi)
                for (x, y), c in cel.items():
                    if c == "O":
                        continue
                    for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + ox, y + oy
                        if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in cel:
                            raise ValueError(
                                f"{name} kare {fi} katman '{ln}': ({x},{y}) yanında koyu kontur eksik!"
                            )


# ============================================================================
# Kontrol sayfası: docs/mockups/K/bekci_kareler.png (4x büyütme, koyu zemin)
# ============================================================================
FONT = {
    "A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"], "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"], "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"], "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"], "J": ["001", "001", "001", "101", "010"],
    "K": ["101", "101", "110", "101", "101"], "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"], "N": ["110", "101", "101", "101", "101"],
    "O": ["010", "101", "101", "101", "010"], "P": ["110", "101", "110", "100", "100"],
    "Q": ["010", "101", "101", "111", "001"], "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"], "V": ["101", "101", "101", "101", "010"],
    "W": ["101", "101", "111", "111", "101"], "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"], "Z": ["111", "001", "010", "100", "111"],
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["110", "001", "010", "100", "111"], "3": ["110", "001", "010", "001", "110"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "110", "001", "110"],
    "6": ["011", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "110"],
    "-": ["000", "000", "111", "000", "000"], "_": ["000", "000", "000", "000", "111"],
    ":": ["000", "010", "000", "010", "000"], "(": ["010", "100", "100", "100", "010"],
    ")": ["010", "001", "001", "001", "010"], "+": ["000", "010", "111", "010", "000"],
    " ": ["000", "000", "000", "000", "000"],
}
TR_MAP = str.maketrans("ÇĞİÖŞÜçğıöşü", "CGIOSUCGIOSU")

SHEET_BG = (0x1C, 0x20, 0x33)     # Arena zemin rengi (koyu kontur net okunur)
CELL_BG = (0x23, 0x28, 0x3E)
CELL_BORDER = (0x36, 0x3D, 0x5C)
TXT_MAIN = (0xF2, 0xF2, 0xF2)
TXT_DIM = (0xC9, 0xCC, 0xD9)


def _fill_rect(buf, W, H, x0, y0, x1, y1, col):
    y0c, y1c = max(0, y0), min(H, y1)
    x0c, x1c = max(0, x0), min(W, x1)
    if x0c >= x1c or y0c >= y1c:
        return
    span = bytes(col) * (x1c - x0c)
    s0, s1 = x0c * 3, x1c * 3
    for y in range(y0c, y1c):
        buf[y][s0:s1] = span


def _draw_box(buf, W, H, x0, y0, x1, y1, col):
    _fill_rect(buf, W, H, x0, y0, x1, y0 + 1, col)
    _fill_rect(buf, W, H, x0, y1 - 1, x1, y1, col)
    _fill_rect(buf, W, H, x0, y0, x0 + 1, y1, col)
    _fill_rect(buf, W, H, x1 - 1, y0, x1, y1, col)


def _draw_text(buf, W, H, x, y, text, col=TXT_MAIN, scale=2):
    s = text.translate(TR_MAP).upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    _fill_rect(buf, W, H, cx + gx * scale, y + gy * scale,
                               cx + (gx + 1) * scale, y + (gy + 1) * scale, col)
        cx += 4 * scale


def _blit_frame(buf, W, H, ox, oy, layers, fr, scale):
    for ln in layers:
        cel = fr.get(ln)
        if not cel:
            continue
        for (x, y), c in cel.items():
            _fill_rect(buf, W, H, ox + x * scale, oy + y * scale,
                       ox + (x + 1) * scale, oy + (y + 1) * scale, PAL4[c])


def build_control_sheet(specs, out_path=OUT_SHEET_PNG, scale=4, max_cols=10):
    """Tüm Bekçi karelerini etiket sırasıyla 4x büyütülmüş koyu zeminli kontrol sayfasına çizer."""
    margin = 24
    gap_x = 12
    gap_y = 14
    label_h = 18
    sec_hdr_h = 34
    sec_gap = 26

    # Her Bekçi için satır düzenini hesapla
    layout = []
    max_w = 640
    total_h = margin + 32  # üst başlık
    for name, w, h, layers, frames, tags in specs:
        cell_w = w * scale + 8
        cell_h = h * scale + 8 + label_h
        # Her karenin etiket adını hazırla
        frame_labels = []
        for tname, a, b, _ in tags:
            cnt = b - a + 1
            for k in range(cnt):
                frame_labels.append(f"{tname} {k}" if cnt > 1 else tname)

        n_rows = (len(frames) + max_cols - 1) // max_cols
        cols_used = min(max_cols, len(frames))
        row_w = margin * 2 + cols_used * cell_w + max(0, cols_used - 1) * gap_x
        if row_w > max_w:
            max_w = row_w
        sec_h = sec_hdr_h + n_rows * cell_h + max(0, n_rows - 1) * gap_y
        layout.append((name, w, h, layers, frames, tags, frame_labels, cell_w, cell_h, n_rows, total_h))
        total_h += sec_h + sec_gap

    W = max_w
    H = total_h + margin
    row_bg = bytearray(bytes(SHEET_BG) * W)
    buf = [bytearray(row_bg) for _ in range(H)]

    _draw_text(buf, W, H, margin, margin, "GOREV K: BEKCI KARELERI (4X, ETIKET SIRASIYLA)", TXT_MAIN, scale=3)

    for name, w, h, layers, frames, tags, frame_labels, cell_w, cell_h, n_rows, sy in layout:
        layer_txt = "+".join(layers)
        _draw_text(buf, W, H, margin, sy, f"{name} ({w}X{h}, {layer_txt}, {len(frames)} KARE)", TXT_MAIN, scale=2)
        grid_y = sy + sec_hdr_h
        for fi, fr in enumerate(frames):
            r, c = divmod(fi, max_cols)
            cx = margin + c * (cell_w + gap_x)
            cy = grid_y + r * (cell_h + gap_y)
            _fill_rect(buf, W, H, cx, cy, cx + cell_w, cy + cell_h, CELL_BG)
            _draw_box(buf, W, H, cx, cy, cx + cell_w, cy + cell_h, CELL_BORDER)
            _draw_text(buf, W, H, cx + 4, cy + 4, frame_labels[fi], TXT_DIM, scale=2)
            _blit_frame(buf, W, H, cx + 4, cy + label_h + 4, layers, fr, scale)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    png(out_path, W, H, buf)
    return out_path, W, H


# ============================================================================
# CLI giriş noktası
# ============================================================================
def main():
    args = sys.argv[1:]
    sheet_only = "--sheet-only" in args
    check_only = "--check" in args

    selected_names = None
    if "--only" in args:
        idx = args.index("--only")
        selected_names = []
        for a in args[idx + 1:]:
            if a.startswith("--"):
                break
            selected_names.append(a)

    specs = []
    for name, builder in GUARDIANS:
        if selected_names is not None and name not in selected_names:
            continue
        spec = builder()
        validate_guardian(spec)
        specs.append(spec)

    if not specs:
        raise SystemExit("Hata: seçilen Bekçi bulunamadı.")

    for name, w, h, layers, frames, tags in specs:
        t_summary = ", ".join(f"{t[0]}({t[2] - t[1] + 1})" for t in tags)
        print(f"OK validate {name:18s} {w}x{h} layers={layers} frames={len(frames):2d} | {t_summary}")

    if check_only:
        return

    if not sheet_only:
        for name, w, h, layers, frames, tags in specs:
            out = write_aseprite(name, w, h, layers, frames, tags)
            print(f"Wrote {out}")

    sheet_path, sw, sh = build_control_sheet(specs)
    print(f"Wrote {sheet_path} ({sw}x{sh})")


if __name__ == "__main__":
    main()
