# Hikâye NPC'leri (GDD 1.1):
# - NpcGuide.aseprite     16x24  Body  idle (2 kare): Kaset maskotu (sarı kaset kafa, yarım yırtık 4 renkli etiket yüz, küçük gri gövde)
# - NpcPrevKid.aseprite   16x24  Body  idle (2 kare): Önce düşen çocuk (dağınık saç, kapüşon, hafif glitch etek)
# - NpcPortraits.aseprite 24x24  Body  guide (0), prev_kid (1): Diyalog kutusu CRT yüz portreleri
# Kullanım: python npcs_gen.py [önizleme.png]
import sys
from common import part, compose, write_aseprite, preview, PAL

# GDD 14.2 oyun paletinden kaset maskotu renkleri (IntroPanel1 sarı kaset tonlarıyla birebir)
PAL.update({
    'R': (0xE4, 0x3B, 0x44),  # kırmızı şerit
    'B': (0x3B, 0x7D, 0xDD),  # mavi şerit
    'Y': (0xF4, 0xC4, 0x30),  # sarı kaset (YEL)
    'y': (0xB8, 0x88, 0x1C),  # sarı kaset gölge / oluk (YELD)
    'G': (0x3F, 0xBF, 0x5F),  # yeşil şerit
})


def npc_guide(step):
    """Kaset maskotu (16x24, idle 2 kare): yatay sarı oyun kaseti kafa, 2x2 gözler (kare 2'de göz kırpar), küçük gri gövde."""
    dy = step
    # Kafa: yatay sarı kaset (12x8), üst parlak, yan oluklar, yarım yırtık 4 renkli etiket
    # Gözler etiketin yırtık olmayan kısmında (x=4..5 ve x=9..10, arada 3 px):
    #   kare 0: her göz 2x2 beyaz + içinde 1 px koyu bebek (E)
    #   kare 1: göz kırpma (1 px koyu çizgi EE)
    if step == 0:
        r2 = "..YYBWWBBBWWyy.."
        r3 = "..YyYWEYYYWEYy.."
    else:
        r2 = "..YYBBBBBBBByy.."
        r3 = "..YyYEEYYYEEYy.."
    head = part([
        "..WWWWWWWWWWWy..",
        "..YyRRRRRRRRyy..",
        r2,
        r3,
        "..YYGGGWYYYYyy..",
        "..YyGGYYYYYYyy..",
        "..YYYYYYYYYYyy..",
        "..yyyyyyyyyyyy..",
    ], top=4 + dy, left=0)
    # Küçük, sade kaset plastiği gri gövde + kısa kollar (sevimli iri kafa / küçük gövde oranı)
    torso = part([
        "....LLLLLL....",
        "..LSLLLLLLSL..",
        "..SSLLSSLLSS..",
        "....SSSSSS....",
    ], top=14 + dy, left=1)
    legs = part([
        ".....LL..LL.....",
        ".....SS..SS.....",
    ], top=19, left=0)
    return compose(16, 24, legs, torso, head)


def npc_prev_kid(step):
    """Önce düşen çocuk (16x24, idle 2 kare — Player oranlarında, uzun dağınık saç, kapüşon, hafif glitch)."""
    dy = step
    head = part([
        "....HHHHHHHH....",
        "...HHhhHHHHHH...",
        "..HHHHHHHHHHHH..",
        "..HHHWWWWWHHHH..",
        "..HHWWWWWWWHHH..",
        "..HHWEWWWWEHHH..",
        "..HHWWWWWWWHHH..",
        "..SHWWWWWWWWHS..",
        "...SLWWWWWWLS...",
        "....LLWWWWLL....",
    ], top=3 + dy, left=0)
    torso = part([
        "....HHHHHHHH....",
        "...HHLLLLLLHH...",
        "...HLWWWWWWLH...",
        "...HLWLLLLWLH...",
        "....HSSSSSSH....",
        ".....h.hh.h.....",
    ], top=14 + dy, left=0)
    legs = part([
        ".....LL..LL.....",
        ".....SS..SS.....",
        ".....HH..HH.....",
    ], top=20, left=0)
    glitch = {(2, 16 + dy): 'L'} if step == 0 else {(13, 17 + dy): 'S'}
    return compose(16, 24, legs, torso, head, glitch)


def portrait_frame(inner):
    px = {}
    for y in range(24):
        for x in range(24):
            if x in (0, 23) or y in (0, 23): px[(x, y)] = 'O'
            elif x in (1, 22) or y in (1, 22): px[(x, y)] = 'S'
            elif x in (2, 21) or y in (2, 21): px[(x, y)] = 'H'
            else: px[(x, y)] = 'E'
    for (x, y) in ((0, 0), (23, 0), (0, 23), (23, 23)): del px[(x, y)]
    px.update(inner)
    px[(3, 3)] = 'h'; px[(4, 3)] = 'h'; px[(3, 4)] = 'h'
    return px


def port_guide():
    """Kaset maskotu portresi (24x24, aynı CRT çerçevede): büyük kaset kafa, net 2x2 gözler, altta gri omuzlar."""
    p = part([
        ".OOOOOOOOOOOOOO.",
        "OWWWWWWWWWWWWWyO",
        "OYyOOOOOOOOOOyyO",
        "OYYORRRRRRRROyyO",
        "OYyOBWWBBBWWyyyO",
        "OYYOBWEBBBWEYyyO",
        "OYyOYYYYYYWYYyyO",
        "OYYOGGGGGWYYYyyO",
        "OYyOGGGWYYYYYyyO",
        "OYYOOOOYYYYYYyyO",
        "OyyyyyyyyyyyyyyO",
        ".OOOOOOOOOOOOOO.",
        "..OLLLLLLLLLLO..",
        ".OSLLLLLLLLLLSO.",
        ".OSLLSSSSSSLLSO.",
        ".OSSSSSSSSSSSSO.",
    ], top=5, left=4)
    return portrait_frame(p)


def port_prev_kid():
    p = part([
        "....HHHHHHHHHH....",
        "...HHhhHHHHHHHH...",
        "..HHHHHHHHHHHHHH..",
        "..HHHHWWWWWHHHHH..",
        "..HHHWWWWWWWHHHH..",
        "..HHHWWEWWWEWHHH..",
        "..HHHWWEWWWEWHHH..",
        "..HHHWWWWWWWWHHH..",
        "..SHHWWWLLWWWHHS..",
        "...SLWWWWWWWWLS...",
        "....HHHHHHHHHH....",
        "...HHLLLLLLLLHH...",
        "..HHLWWWWWWWWLHH..",
    ], top=7, left=3)
    return portrait_frame(p)


def main():
    g_fr = [npc_guide(0), npc_guide(1)]
    k_fr = [npc_prev_kid(0), npc_prev_kid(1)]
    p_fr = [port_guide(), port_prev_kid()]

    write_aseprite("NpcGuide", 16, 24, ["Body"], [{"Body": f} for f in g_fr], [("idle", 0, 1, 420)])
    write_aseprite("NpcPrevKid", 16, 24, ["Body"], [{"Body": f} for f in k_fr], [("idle", 0, 1, 420)])
    write_aseprite("NpcPortraits", 24, 24, ["Body"], [{"Body": f} for f in p_fr], [("guide", 0, 0, 100), ("prev_kid", 1, 1, 100)])

    if len(sys.argv) > 1:
        preview(sys.argv[1], [(16, 24, g_fr + k_fr), (24, 24, p_fr)], scale=5)
    print("ok npcs")


if __name__ == "__main__":
    main()
