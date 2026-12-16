# Yerden düşen can/kalkan paketleri (Pickups.aseprite, 14x14) ve oyuncu ölüm animasyonu (PlayerDeath.aseprite, 16x24).
# Kullanım: python pickups_gen.py [önizleme.png]
import sys
from common import part, shift, compose, write_aseprite, preview, PAL
import player_gen

PAL.update({
    'R': (0xE4, 0x3B, 0x44),  # kırmızı artı
    'r': (0xA8, 0x24, 0x2C),  # koyu kırmızı gölge
    'C': (0x8A, 0xD8, 0xFF),  # buz mavisi kalkan parıltı
    'B': (0x3B, 0x7D, 0xDD),  # mavi kalkan gövde
    'b': (0x24, 0x4F, 0x96),  # koyu mavi gölge
})


def health_pack():
    """14x14: Beyaz arcade ilk yardım kutusu, ortada parlak kırmızı artı, üstte tutamak."""
    rows = [
        "..............",
        "....LLLLLL....",
        "..WWWWWWWWWW..",
        ".WWWWWRRWWWWW.",
        ".WLLWWRRWWWWW.",
        ".WLLRRRRRRWWW.",
        ".WLLRRRRRRWWL.",
        ".WLLWWRrWWLWL.",
        ".WLLWWRrWWLLL.",
        ".WLLLLLLLLLLS.",
        "..SSSSSSSSSS..",
        "..............",
        "..............",
        "..............",
    ]
    return compose(14, 14, part(rows, top=1))


def shield_pack():
    """14x14: Parlayan buz mavisi enerji kalkan hücresi."""
    rows = [
        "..............",
        ".....WWWW.....",
        "...WWCCCCWW...",
        "..WCWWCCBBCW..",
        "..WCWCCBBBCW..",
        "..WCCCCBBBCW..",
        "..WCCCBBBBCW..",
        "...WCBBBBbW...",
        "...WBBBBbbW...",
        "....WBBbbW....",
        ".....WbbW.....",
        "......bb......",
        "..............",
        "..............",
    ]
    return compose(14, 14, part(rows, top=1))


def player_death():
    """16x24, 6 kare (Body + Scarf): vuruş tepkisi -> CRT kayması -> piksel piksel dağılma."""
    frames = []
    # Frame 0: Recoil / hit (eyes shut, leaning back, scarf flies up)
    head0 = part([
        "....HHHHHHHH....",
        "...HHhhHHHHHH...",
        "...HHHHHHHHHH...",
        "...HWHHWWHHWH...",
        "...WWWWWWWWWW...",
        "...WEWEEWWEWW...",
        "...WpWWWWWWpW...",
        "...LWWWWWWWWL...",
        "....LLWWWWLL....",
    ], top=4)
    torso0 = part([
        ".....WWWWWW.....",
        "....LWWWWWWL....",
        "...WLWWWWWWLW...",
        "....LWWWWWWL....",
        ".....SSSSSS.....",
    ], top=14)
    legs0 = part(["....WW....WW....", "....SS....SS...."], top=20)
    sc0 = part(["....WWWWWWWW....", "..WWLLLLLLLLWW..", ".W............W."], top=12)
    frames.append((compose(16, 24, legs0, torso0, head0), compose(16, 24, sc0)))

    # Frame 1: Dropping down + horizontal CRT glitch slice
    head1 = shift(head0, 1, 2)
    torso1 = shift(torso0, -1, 2)
    legs1 = part(["...WW......WW...", "...SS......SS..."], top=21)
    sc1 = part(["...WWWWWWWWWW...", ".WWLLLLLLLLLLWW."], top=15)
    frames.append((compose(16, 24, legs1, torso1, head1), compose(16, 24, sc1)))

    # Frame 2: Collapsing & tearing into horizontal pixel bands
    b2, s2 = frames[1]
    nb2 = {}
    for (x, y), c in b2.items():
        if c == 'O': continue
        if y % 3 == 0: continue
        dx = 2 if (y // 2) % 2 == 0 else -2
        if 0 <= x + dx < 16 and y + 2 < 24:
            nb2[(x + dx, y + 2)] = c
    ns2 = {(x, min(23, y + 2)): c for (x, y), c in s2.items() if c != 'O' and (x + y) % 2 == 0}
    frames.append((compose(16, 24, nb2), compose(16, 24, ns2)))

    # Frame 3: Dissolving into rising pixel sparks
    nb3 = {}
    for (x, y), c in b2.items():
        if c == 'O': continue
        if (x * 7 + y * 13) % 5 == 0:
            ny = max(1, y - 1)
            nb3[(x, ny)] = 'W' if (x + y) % 2 == 0 else 'L'
    ns3 = {(x, min(22, y + 4)): c for (x, y), c in s2.items() if c != 'O' and (x * 3 + y) % 3 == 0}
    frames.append((compose(16, 24, nb3), compose(16, 24, ns3)))

    # Frame 4: Sparse glitch dust floating up
    nb4 = {p: 'L' for p in [(4, 8), (11, 7), (7, 12), (12, 14), (5, 16), (9, 18)]}
    ns4 = {p: 'W' for p in [(6, 20), (8, 21), (10, 20)]}
    frames.append((compose(16, 24, nb4), compose(16, 24, ns4)))

    # Frame 5: Final fading 3 sparks
    nb5 = {(5, 6): 'S', (10, 10): 'S', (7, 15): 'L'}
    frames.append((compose(16, 24, nb5), {}))
    return frames


def main():
    pks = [health_pack(), shield_pack()]
    write_aseprite("Pickups", 14, 14, ["Body"], [{"Body": f} for f in pks],
                   [("health", 0, 0, 100), ("shield", 1, 1, 100)])

    d_fr = player_death()
    write_aseprite("PlayerDeath", 16, 24, ["Body", "Scarf"],
                   [{"Body": b, "Scarf": s} for b, s in d_fr],
                   [("death", 0, len(d_fr) - 1, 90)])

    if len(sys.argv) > 1:
        preview(sys.argv[1], [(14, 14, pks), (16, 24, [{**b, **s} for b, s in d_fr])], scale=5)
    print("ok pickups + player_death")


if __name__ == "__main__":
    main()
