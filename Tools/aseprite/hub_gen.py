# Çocuk odası (Hub) bütün eşyaları (GDD 12, 0.46) — tek üretici betik.
# Kurallar: 3/4 bakış, şeffaf arka plan, ana katman "Body" (ekran/ışıklar ayrı katmanda),
#           ışık ortadaki TV'den soğuk mavi-beyaz (eşyanın TV'ye bakan kenarında),
#           4 oyun rengi SADECE kitaplık monitörü çubuklarında (ve TV güç LED'i).
# Kullanım:
#   python Tools/aseprite/hub_gen.py --preview <klasor>  (sadece 4x eşya + oda yerleşim PNG'leri)
#   python Tools/aseprite/hub_gen.py                     (Assets/Art/Aseprite/Hub*.aseprite üretir)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PAL, part, write_aseprite, png

# Ortak oda paleti (HubBed ile birebir aynı ahşap ve ışık tonları)
HUB_PAL = {
    'o': (0x14, 0x13, 0x1D),  # koyu kontur
    'v': (0x0B, 0x0B, 0x12),  # derin karanlık boşluk / neon kapı içi
    'w': (0x2D, 0x1D, 0x1E),  # koyu ceviz gölge
    'W': (0x4E, 0x32, 0x2B),  # orta ceviz
    'l': (0x76, 0x54, 0x46),  # aydınlık ceviz
    'R': (0xA4, 0xBE, 0xDC),  # TV'den gelen soğuk mavi-beyaz kenar ışığı
    's': (0x7C, 0x82, 0x96),  # koyu gri / gölge / sönük lamba
    'S': (0xB8, 0xBE, 0xCE),  # orta gri / açık metal
    'H': (0xE2, 0xEA, 0xF6),  # parlak beyaz-gri (dantel, silah, ekran)
    'd': (0x3A, 0x24, 0x35),  # koyu erik-kahve (yorgan / atari gölge)
    'D': (0x5B, 0x3B, 0x4D),  # orta erik-kahve (yorgan / atari gövde)
    'b': (0x7E, 0x5A, 0x6E),  # açık erik-kahve (yorgan / atari ışık)
    'c': (0xC6, 0xA6, 0x7E),  # sıcak bej (peluş, defter, çıkartma)
    'A': (0xA6, 0x6C, 0x3A),  # masa lambası sıcak kehribar ahşap
    'L': (0xE6, 0xAE, 0x58),  # sıcak sarı-turuncu lamba şapkası / ışık havuzu
    'Y': (0xFA, 0xE2, 0x9C),  # lamba parlak ucu
    't': (0x26, 0x35, 0x42),  # koyu boyalı sandalye / kitap / raf koyu
    'T': (0x42, 0x58, 0x68),  # boyalı sandalye / kitap orta (masadan ayrı okunur!)
    'g': (0x26, 0x2A, 0x3D),  # TV kasası koyu / metal panel koyu
    'G': (0x3C, 0x42, 0x5E),  # TV kasası orta (IntroPanel2..5 ile aynı)
    'm': (0x66, 0x6D, 0x8E),  # TV kasası üst kenar / metal kelepçe
    'n': (0x32, 0x24, 0x54),  # açık kapı içi hafif mor neon derinlik
    # 4 oyun rengi — YALNIZCA kitaplık monitörü çubukları (ve TV güç LED'i)
    '1': (0xE4, 0x3B, 0x44),  # Kırmızı
    '2': (0x3B, 0x7D, 0xDD),  # Mavi
    '3': (0xF4, 0xC4, 0x30),  # Sarı
    '4': (0x3F, 0xBF, 0x5F),  # Yeşil
}
PAL.update(HUB_PAL)


# ============================================================================
# 0. HubBed (32x48, 1 kare, Body) — ONAYLANMIŞ REFERANS EŞYA
# ============================================================================
HUB_BED_GRID = [
    "................................",
    "........oooooooooooooooo........",
    ".....ooolllllllllllllllRoo......",
    "....oWWwWWWWWWWWWWWWllllRRo.....",
    "....oWwWwwWWWWWWWWWllllllRo.....",
    "....oWwwWWWWWWWWWWWllllllRo.....",
    "....oWwWwwWWWWWWWWWllllllRo.....",
    "....oWwwwwwwwwwwwwwWWWWllRo.....",
    "....oWssssssssSSSSSSSSSHsHRo....",
    "....osSssSSSSSSSSSSSSSHHHHRo....",
    "....osSsSSSSSSSSSSSSSSHHHHRo....",
    "....osSsSSsSSSSSSSSSSSHHHHRo....",
    "....osSsooSSSooSSSSSSSHHHHRo....",
    "....osSocwoSowcoSSSSSSHHHHRo....",
    "....osSocccccccwSSSSSSSSHHRo....",
    "....osSocwcccwcoSSSSSSSSHHRo....",
    "....osSocccHcccoSSSSSSSSHHRo....",
    "....odDDoccccwobbbbSSSSSHHRo....",
    "...oodDooccccwoobbbbSSSSHHRo....",
    "..odDDdoccccccwobbbbbSSSHHRo....",
    "..odDDddoocccoobbbbbbbbSHHRo....",
    "..odDDdDDDDDDDDDDbbbbbbbbHRo....",
    "..odDDdDDDDDDddddddbbbbbbbRo....",
    "..odDDdDDDDddddddddbbbbbbbRo....",
    "..odDDdDDdddddDDbbbbbbbbbbRo....",
    "..odDddDDdddDDDDDDbbbbbbbbRo....",
    "..oddddDDDDDDDDDDDDDbbbbbbRo....",
    "...ooodDDDDDDDDDDDDDDbbbbbRo....",
    "....oodDDDDDDDDDDDDDDbbbbbRo....",
    "....odDDDDDDDDddddddddbbbbRo....",
    "....odDDDDDddddddddddbbbbbRo....",
    "....odDDDddddddDDbbbbbbbbbRo....",
    "....odDDddddDDDDDDbbbbbbbbRo....",
    "....odDDDDDDDDDDDDDbbbbbbbRo....",
    "....odDDDDDDDDDDDDDDbbbbbbRo....",
    "....odDDDDDDDDDDDDDbbbbbbbRo....",
    "....odddDDDDDDDDbbbbbbbbbRRo....",
    "....odddddDDDDDDbbbbbbbbbRRo....",
    "....ooooooooooooooooooooooo.....",
    "....oWwwWWWWWWWWWWWWllllRRo.....",
    "....oWwWWWWWWWWWWWWWWllllRo.....",
    "....oWwwWWWWWWWWWWWWlllllRo.....",
    "....oWwwwWWWWWWWWWWWllllRRo.....",
    "....oWwwwwwwwwwwwwwwWllllRo.....",
    "....oWwooooooooooooooooolRo.....",
    "....oWwo...............olRo.....",
    "....ooo.................oo......",
    "................................",
]


# ============================================================================
# 1. HubDesk (40x32, 1 kare, Body) — ÇALIŞMA MASASI (Silah Standı)
#    Derin üst yüzey (14 px), alçak ön yüz: sağda tek çekmece bloğu, solda karanlık
#    bacak boşluğu + boyalı sandalye arkası. Üstte net masa lambası (taban, bükük kol,
#    koni şapka), sıcak ışık havuzunda açık defter, kısa tabanca (~8x5) & uzun tüfek (~14x4).
# ============================================================================
HUB_DESK_GRID = [
    #0123456789012345678901234567890123456789  (40 x 32)
    ".....oooo...............................",  # 00 masa lambası koni şapkası
    "....oLLYYo..............................",  # 01
    "...oLLYYYYo.............................",  # 02
    "..oWosLLYYo.............................",  # 03 bükük ince kol (s) + şapka altı
    "..oWsoooooWoooooooooooooooooooooooooo...",  # 04 masa arka kenarı
    ".oWssAWAAALLLAAAAWWWWWWWWWWWWWllllllRo..",  # 05 lambanın yuvarlak tabanı + sıcak ışık havuzu (A/L)
    ".oWoooAAALLLLAAAAWWWWWWoooooooooooolRo..",  # 06 sağ üstte UZUN TÜFEK (~14x4, hafif eğik, R parıltılı)
    ".oWAAAAALLccwccAAWWWWWooRRHHHHHHHooRRo..",  # 07 ışık havuzunda AÇIK DEFTER (c/H, orta çizgi w)
    ".oWAAAAALcHcwHccAAWWWoHSSSSSSSSSSsoRRo..",  # 08
    ".oWAAAAALccHwccHAAWWoHSSsooooossssoRRo..",  # 09 tüfek kabza/dipçik
    ".oWAAAAAALccwccAAWWWosSoWWWWWWWWWWllRo..",  # 10
    ".oWAAAAAAALAAAAAANWWWWWWWWWWWWWWllllRo..",  # 11
    ".oWWAWAAAAAWWWWWWoooooooWWWWWWWWllllRo..",  # 12 orta-altta KISA TABANCA (~8x5, çapraz)
    ".oWWWWWWWWWWWWWWooRRHHHoWWWWWWWWllllRo..",  # 13
    ".oWWWWWWWWWWWWWWoHSSSSSoWWWWWWWWllllRo..",  # 14
    ".oWWWWWWWWWWWWWWoHSSoooWWWWWWWWWllllRo..",  # 15
    ".oWWWWWWWWWWWWWWosSoWWWWWWWWWWWWllllRo..",  # 16
    ".oWWwwwwwwwwwwwwwWWwwwwwwwwwwwwwWWllRo..",  # 17 masa üst tablası ön kenar kalınlığı
    ".oWoooooooooooooooooooooooooooooooooRo..",  # 18 ön yüz: SOL karanlık bacak boşluğu | SAĞ tek çekmece bloğu
    ".oWwooooooooooooooooowWWWWWWWWWWllllRo..",  # 19
    ".oWwovvvvvvvvvvvvvvvooWWWWWWWWWWolllRo..",  # 20 sağda tek çekmece bloğu + kulp (S)
    ".oWwovvvvvooooooooovoWWWWwSSwWWWolllRo..",  # 21 bacak boşluğu önünde BOYALI SANDALYE ARKASI (T/t)
    ".oWwovvvvoTTllllTToooWWWWWWWWWWWolllRo..",  # 22 sandalye sırt üst kenarı (masadan farklı soğuk ton!)
    ".oWwovvvvoTTTTTTTToooWWWWWWWWWWWolllRo..",  # 23
    ".oWwovvvvoTttttTTToowWWWWWWWWWWWloolRo..",  # 24 çekmece bloğu altı
    ".oWwo....oToooooTTo..owwwwwwwwwwolllRo..",  # 25 sandalye sırtlık altı dikmeler + masa ayakları
    ".oWwo....oTo....oTo..oWwo.......olllRo..",  # 26
    ".oWwo....oToooooTTo..oWwo.......olllRo..",  # 27 sandalye oturma kenarı
    "..oo.....oTo....oTo...oo.........ooo....",  # 28 sandalye ayakları
    ".........oTo....oTo.....................",  # 29
    "..........oo.....oo.....................",  # 30
    "........................................",  # 31
]
# Satır 11'deki 'N' yazım hatasını 'W' yap
HUB_DESK_GRID[11] = ".oWAAAAAAALAAAAAAWWWWWWWWWWWWWWWllllRo.."


# ============================================================================
# 2. HubBookshelf (32x40, 1 kare, Body) — KİTAPLIK (Gelişim Standı)
#    Farklı boy & eğimde kitaplar, üstte küçük oyuncak, orta rafta 4 renk çubuklu monitör!
# ============================================================================
HUB_BOOKSHELF_GRID = [
    #01234567890123456789012345678901  (32 x 40)
    "................................",  # 00
    "..........oooo..................",  # 01 üstte küçük oyuncak (topaç / küçük robot silueti)
    "....oooooollllRooooooooooooo....",  # 02 kitaplık üst yüzeyi (3/4 derinlik)
    "...oWWwWWoTccToWWWWWWWWllllRo...",  # 03
    "...oWwwWWoTTTTowWWWWWWWllllRo...",  # 04
    "...oWwwwWWooooWWWWWWWWWllllRo...",  # 05
    "...oWwwwwwwwwwwwwwwwwwwWlllRo...",  # 06 üst kenar gölgesi
    "...oWooooooooooooooooooooooRo...",  # 07 ÜST RAF: farklı boy & eğimde kitaplar (oda tonları)
    "...oWwoovvvvvvvvccvvvvvvoolRo...",  # 08
    "...oWwovvTvvbbvvccvSvvtvoolRo...",  # 09
    "...oWwovTTvDbbvcSvvSvttvoolRo...",  # 10 sağa/sola hafif eğik kitaplar
    "...oWwovTTvDbbvcSvvSvvtvoolRo...",  # 11
    "...oWwovtTvDbbvcSvSSvvtvoolRo...",  # 12
    "...oWwovtTvDbDvcSvSSvvtvoolRo...",  # 13
    "...oWwwwwwwwwwwwwwwwwwwwlllRo...",  # 14 raf tahtası 1
    "...oWwoooooooooooooooooooolRo...",  # 15 ORTA RAF: 4 renk çubuklu KÜÇÜK MONİTÖR + eğik kitaplar
    "...oWwovvTvvgggggggggggvoolRo...",  # 16
    "...oWwovTTvgvvvvvvvvvvgvoolRo...",  # 17 monitör ekranı (Kırmızı, Mavi, Sarı, Yeşil çubuklar!)
    "...oWwovTTvgv111111vvvgvoolRo...",  # 18 Kırmızı çubuk
    "...oWwovtTvgv22222222vgvoolRo...",  # 19 Mavi çubuk
    "...oWwovtTvgv33333vvvvgvoolRo...",  # 20 Sarı çubuk
    "...oWwovtTvgv4444444vvgvoolRo...",  # 21 Yeşil çubuk
    "...oWwovtTvgvvvvvvvvvvgvoolRo...",  # 22
    "...oWwovtTvGmmmmmmmmmmGvoolRo...",  # 23 monitör alt kasası
    "...oWwwwwwwwwwwwwwwwwwwwlllRo...",  # 24 raf tahtası 2
    "...oWwoooooooooooooooooooolRo...",  # 25 ALT RAF: yatay istif defterler + kutu + küçük oyuncak
    "...oWwovvvvvvvvvvvvvvvvvoolRo...",  # 26
    "...oWwovvcccccvvvvDDDDvvoolRo...",  # 27
    "...oWwovvSSSSSvvvDbbbbDvoolRo...",  # 28
    "...oWwovvTTTTTvvvDddddDvoolRo...",  # 29
    "...oWwovvcccccwwwDddddDvoolRo...",  # 30
    "...oWwovvSSSSSvvvDDDDDDvoolRo...",  # 31
    "...oWwwwwwwwwwwwwwwwwwwwlllRo...",  # 32 alt taban kalınlığı (3/4 ön yüz)
    "...oWwwWWWWWWWWWWWWWWWWllllRo...",  # 33
    "...oWwwwWWWWWWWWWWWWWWWllllRo...",  # 34
    "...oWwwwwwwwwwwwwwwwwwwWlllRo...",  # 35
    "...oWwoooooooooooooooooolllRo...",  # 36 iki kısa ahşap ayak
    "...oWwo................olllRo...",  # 37
    "...ooo..................ooo.....",  # 38
    "................................",  # 39
]


# ============================================================================
# 3. HubArcade (24x40, 1 kare, Body + Screen) — EV TİPİ ATARİ DOLABI
#    Odanın sağında durur -> soğuk TV ışığı (R) SOL kenarında!
#    Yan panelde yarım yırtık küçük çıkartma, kol ve iki düğme, ekran ayrı katman "Screen".
# ============================================================================
HUB_ARCADE_BODY = [
    #012345678901234567890123  (24 x 40)
    "........................",  # 00
    "....oooooooooooooooo....",  # 01 üst başlık (marquee)
    "...oRbbbbbbbbbbbbbbDo...",  # 02 sol kenarda TV ışığı (R)
    "...oRbHHHHHHHHHHHHbDo...",  # 03 hafif parlak başlık şeridi
    "...oRbHSSSSSSSSSSSbDo...",  # 04
    "...oRbDDDDDDDDDDDDDDo...",  # 05
    "..oRbooooooooooooooDdo..",  # 06 ekran çerçevesi (ekran içi Screen katmanında boş!)
    "..oRbo............oDdo..",  # 07
    "..oRbo............oDdo..",  # 08
    "..oRbo............oDdo..",  # 09
    "..oRbo............oDdo..",  # 10
    "..oRbo............oDdo..",  # 11
    "..oRbo............oDdo..",  # 12
    "..oRbo............oDdo..",  # 13
    "..oRbo............oDdo..",  # 14
    "..oRbooooooooooooooDdo..",  # 15
    ".oRbbDDDDDDDDDDDDDDDddo.",  # 16 öne çıkan kontrol paneli (3/4 eğimli)
    ".oRbbDDHHDDDDDDDDDDDddo.",  # 17 solda oyun kolu (H/s) + sağda 2 düğme (H, S)
    ".oRbbDDssDDDDHHDSSDDddo.",  # 18
    ".oRbbDDooDDDDooDooDDddo.",  # 19
    ".oRbbdddddddddddddddddo.",  # 20 kontrol paneli ön dudağı
    "..oRbooooooooooooooDdo..",  # 21 alt dolap gövdesi
    "..oRbDDDDDDDDDDDDDDDdo..",  # 22
    "..oRbDDDDDDooooDDDDDdo..",  # 23 ortada jeton yuvası
    "..oRbDDDDDovvvvoDDDDdo..",  # 24
    "..oRbDDDDDovSSvoDDDDdo..",  # 25
    "..oRbDDDDDovvvvoDDDDdo..",  # 26
    "..oRbDDDDDDooooDDDDDdo..",  # 27
    "..oRbDDccHDDDDDDDDDDdo..",  # 28 sol-alt panelde YARIM YIRTIK ÇIKARTMA (c/H)!
    "..oRbDDcHcDDDDDDDDDDdo..",  # 29
    "..oRbDDccDDDDDDDDDDDdo..",  # 30
    "..oRbDDDDDDDDDDDDDDDdo..",  # 31
    "..oRbDDDDDDDDDDDDDDDdo..",  # 32
    "..oRbddddddddddddddddo..",  # 33 alt baza (3/4 kalınlık)
    "..oRbooooooooooooooDdo..",  # 34
    "..oRbo............oDdo..",  # 35 kısa ayaklar
    "..ooo..............ooo..",  # 36
    "........................",  # 37
    "........................",  # 38
    "........................",  # 39
]

HUB_ARCADE_SCREEN = [
    "........................",  # 00
    "........................",  # 01
    "........................",  # 02
    "........................",  # 03
    "........................",  # 04
    "........................",  # 05
    "........................",  # 06
    "......gggggggggggg......",  # 07 hafif parlayan koyu CRT ekran (nötr mavi-gri)
    "......gGGGGGGGGGGg......",  # 08
    "......gGmmGGGGGGGg......",  # 09
    "......gGmHHmGGSSGg......",  # 10 soyut retro piksel şekil (marka yok)
    "......gGmmGGGGGGGg......",  # 11
    "......gGGGGmmGGGGg......",  # 12
    "......gGGGGGGGGGGg......",  # 13
    "......gggggggggggg......",  # 14
    "........................",  # 15
] + ["." * 24 for _ in range(24)]


# ============================================================================
# 4. HubTV (40x40, 2 kare, Body + Screen) — MERKEZ PARÇA (Portal)
#    Ara sahnedeki (IntroPanel2..5) antenli tüplü TV'nin birebir aynısı,
#    alçak ahşap TV sehpası üstünde, üstünde dantel örtü + küçük biblo!
#    Ekran ayrı katman "Screen" (2 kare hafif hareketli karlanma).
# ============================================================================
HUB_TV_BODY = [
    #0123456789012345678901234567890123456789  (40 x 40)
    ".........H....................H.........",  # 00 iki tavşan-kulak anten ucu (H)
    "..........m..................m..........",  # 01
    "...........m................m...........",  # 02
    "............m..............m............",  # 03
    ".......ooo...m............m.............",  # 04 sol üstte KÜÇÜK BİBLO (minik kedi/heykelcik)
    "......oSHSo...m.oooooooo.m..............",  # 05
    "......oSSSo....ogGGGGGGgo...............",  # 06 anten kaidesi
    "....oooSSooooooooooooooooooooooooooo....",  # 07 TV üst kenarı + BEYAZ DANTEL ÖRTÜ (H/S)
    "...oGmHHHHHHHHHHHHHHHHHHHHHHHHHHHHmGo...",  # 08 dantel örtü üst kenarı
    "...oGHHSHHSHHSHHSHHSHHSHHSHHSHHSHHHGo...",  # 09 dantel oymalı uçları
    "...oGGoHooHooHooHooHooHooHooHooHooGGo...",  # 10
    "...oGGo..................ogggggggoGGo...",  # 11 ekran sol (Screen katmanı) | sağ kontrol paneli
    "...oGGo..................ogvvvvvgoGGo...",  # 12 hoparlör ızgarası
    "...oGGo..................ogggggggoGGo...",  # 13
    "...oGGo..................ogvvvvvgoGGo...",  # 14
    "...oGGo..................ogggggggoGGo...",  # 15
    "...oGGo..................ogvvvvvgoGGo...",  # 16
    "...oGGo..................ogggggggoGGo...",  # 17
    "...oGGo..................ogooSoogoGGo...",  # 18 döner kanal düğmesi
    "...oGGo..................ogommmogoGGo...",  # 19
    "...oGGo..................ogooooogoGGo...",  # 20
    "...oGGo..................ogggggggoGGo...",  # 21
    "...oGGo..................ogo111ogoGGo...",  # 22 kırmızı güç LED'i (1)
    "...oGGo..................ogggggggoGGo...",  # 23
    "...oGGoooooooooooooooooooooggggggoGGo...",  # 24 TV alt kasası
    "...oGggggggggggggggggggggggggggggggGo...",  # 25
    "..oooooooooooooooooooooooooooooooooooo..",  # 26 ALÇAK AHŞAP TV SEHPASI (3/4 üst yüzey + ön yüz)
    ".oWWllllllllllllllllllllllllllllllllRRo.",  # 27 sehpa üst tablası
    ".oWwwWWWWWWWWWWWWWWWWWWWWWWWWWWWWllllRo.",  # 28
    ".oWwoooooooooooooooooooooooooooooooolRo.",  # 29 alt raf (üst üste iki kaset/kutu)
    ".oWwovvvvvoooooovvvvvvvvvvoooooovvvvlRo.",  # 30
    ".oWwovvvvoSSssSovvvvvvvvvoTttttovvvvlRo.",  # 31
    ".oWwovvvvvoooooovvvvvvvvvvoooooovvvvlRo.",  # 32
    ".oWwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwlllRo.",  # 33 sehpa alt ön kalınlığı
    ".oWwoooooooooooooooooooooooooooooooolRo.",  # 34 iki kısa ahşap ayak
    ".oWwo..............................olRo.",  # 35
    ".oWwo..............................olRo.",  # 36
    "..ooo..............................ooo..",  # 37
    "........................................",  # 38
    "........................................",  # 39
]


def hub_tv_screen(step):
    """Karlı CRT ekranı (Screen katmanı, 2 kare hafif animasyonlu)."""
    px = {}
    for y in range(11, 24):
        for x in range(7, 25):
            v = (x * 17 + y * 31 + step * 13) % 9
            if v == 0: px[(x, y)] = 'H'
            elif v in (2, 3): px[(x, y)] = 'S'
            elif v == 5: px[(x, y)] = 's'
            else: px[(x, y)] = 'g'
    # Hafif tarama çizgisi (kare 0 üstte, kare 1 altta)
    sy = 14 if step == 0 else 19
    for x in range(7, 25):
        px[(x, sy)] = 'H' if (x + step) % 2 == 0 else 'S'
    return px


# ============================================================================
# 5. HubDoor (48x32, 5 kare: closed 1, opening 3, open 1; Body + Lights)
#    Ahşap oda kapısı, kapı kolu, alttan sızan ince ışık çizgisi;
#    açılınca içi koyu neon boşluk. Üstte 4 küçük sönük gri lamba ("Lights" katmanı).
# ============================================================================
def hub_door_body(stage):
    """stage: 0=closed, 1..3=opening (açılma kademesi), 4=open (tam açık koyu neon boşluk)."""
    px = {}
    # Dış ahşap kapı çerçevesi (x:6..41, y:6..29) — üst kenarda TV ışığı (R)
    for x in range(6, 42):
        px[(x, 6)] = 'o'
        px[(x, 7)] = 'R' if 8 <= x <= 39 else 'l'
        px[(x, 8)] = 'l'
        px[(x, 9)] = 'W'
    for y in range(7, 30):
        px[(6, y)] = 'o'; px[(7, y)] = 'w'; px[(8, y)] = 'W'; px[(9, y)] = 'o'
        px[(38, y)] = 'o'; px[(39, y)] = 'l'; px[(40, y)] = 'W'; px[(41, y)] = 'o'

    # Kapı boşluğu (x:10..37, y:10..27) — içi koyu neon boşluk!
    for y in range(10, 28):
        for x in range(10, 38):
            edge = (x in (10, 37)) or (y == 10)
            px[(x, y)] = 'n' if edge else ('v' if (x + y) % 5 != 0 else 'g')
    # Kapı içi derinlik neon parıltı çizgisi (sadece açılınca görünür)
    if stage >= 1:
        for y in range(12, 26):
            px[(23, y)] = 'n'; px[(24, y)] = 'n'
            if stage == 4 and y in (16, 17, 20, 21):
                px[(22, y)] = 'R'; px[(25, y)] = 'R'

    # Ahşap kapı kanadı (stage 0'da tam kapalı; 1..3 sola doğru daralarak açılır; 4'te tamamen kenarda)
    widths = [28, 20, 12, 5, 2]
    dw = widths[stage]
    dx0, dx1 = 10, 10 + dw - 1
    for y in range(10, 28):
        for x in range(dx0, dx1 + 1):
            if x == dx0 or x == dx1 or y == 10 or y == 27:
                px[(x, y)] = 'o'
            elif y == 11:
                px[(x, y)] = 'l'
            elif dw >= 10 and (dx0 + 3 <= x <= dx1 - 3) and (13 <= y <= 18 or 20 <= y <= 25):
                # Kapı ahşap gömme panelleri
                px[(x, y)] = 'w' if (x == dx0 + 3 or y in (13, 20)) else 'W'
            else:
                px[(x, y)] = 'W' if x < dx1 - 1 else 'l'
    # Kapı kolu (sağ kenara yakın)
    if dw >= 8:
        px[(dx1 - 3, 19)] = 'S'; px[(dx1 - 2, 19)] = 'H'; px[(dx1 - 3, 20)] = 's'

    # Alt eşik + kapalıyken alttan sızan ince ışık çizgisi!
    for x in range(6, 42):
        px[(x, 29)] = 'o'
    for x in range(10, 38):
        if stage == 0:
            px[(x, 28)] = 'R' if (12 <= x <= 35) else 'S'  # ince ışık çizgisi!
        else:
            px[(x, 28)] = 'n'
    return px


def hub_door_lights():
    """Kapının üstündeki 4 küçük lamba — Lights katmanı, sönük gri çizilir (kod yakar)."""
    px = {}
    for lx in (13, 20, 27, 34):
        for y in range(2, 6):
            for x in range(lx - 1, lx + 3):
                if x in (lx - 1, lx + 2) or y in (2, 5):
                    px[(x, y)] = 'o'
                else:
                    px[(x, y)] = 'S' if (y == 3 and x == lx) else 's'
    return px


# ============================================================================
# 6. HubTubeBack (24x56, 1 kare, Body) — TÜP YUVASI (4 kez kullanılır)
#    Ahşap duvar rafı (altta) + metal kelepçeler; ortada ~8 px dikey şerit koyu & boş!
# ============================================================================
def hub_tube_back():
    px = {}
    # Arka koyu metal montaj plakası (x:4..19, y:4..43)
    for y in range(4, 44):
        for x in range(4, 20):
            if x in (4, 19) or y in (4, 43):
                px[(x, y)] = 'o'
            elif 8 <= x <= 15:
                # Ortada tüpün oturacağı 8 px dikey karanlık boş yuva (tüpü kod çizer!)
                px[(x, y)] = 'v'
            else:
                px[(x, y)] = 'g' if (y % 4 == 0) else 'G'
    # Üst ve alt METAL KELEPÇELER (x:5..18, y:8..11 ve y:35..38 — ortadaki 8 px boş kalır!)
    for cy in (8, 35):
        for y in range(cy, cy + 4):
            for x in range(5, 19):
                if 8 <= x <= 15 and y in (cy + 1, cy + 2):
                    px[(x, y)] = 'v'  # tüpün geçeceği boşluk
                elif y == cy:
                    px[(x, y)] = 'S'
                elif y == cy + 3:
                    px[(x, y)] = 'o'
                else:
                    px[(x, y)] = 'm' if x in (5, 6, 17, 18) else 's'
        # Kelepçe vidaları
        px[(6, cy + 1)] = 'H'; px[(17, cy + 1)] = 'H'

    # Altta AHŞAP DUVAR RAFI (x:2..21, y:44..50 — alt kenarda TV ışığı R!)
    for y in range(44, 51):
        for x in range(2, 22):
            if x in (2, 21) or y in (44, 50):
                px[(x, y)] = 'o'
            elif y == 45:
                px[(x, y)] = 'l'
            elif y in (46, 47):
                px[(x, y)] = 'W'
            elif y == 48:
                px[(x, y)] = 'w'
            else:
                px[(x, y)] = 'R' if 4 <= x <= 19 else 'w'
    # İki küçük ahşap raf desteği (konsol ayağı)
    for sx in (5, 16):
        for y in range(51, 55):
            px[(sx, y)] = 'o'; px[(sx + 1, y)] = 'w'; px[(sx + 2, y)] = 'o'
        px[(sx + 1, 54)] = 'o'
    return px


# ============================================================================
# ÖNİZLEME ÜRETİCİLERİ (4x eşya vitrini + kaba GDD 12 oda yerleşimi)
# ============================================================================
def _assert_grid(grid, w, h, name):
    assert len(grid) == h, f"{name} yükseklik {len(grid)} != {h}"
    for i, r in enumerate(grid):
        assert len(r) == w, f"{name} satır {i} genişlik {len(r)} != {w}"


def _parquet_bg(sw, sh):
    tones = [(0x21, 0x17, 0x19), (0x27, 0x1C, 0x1D), (0x1E, 0x15, 0x18), (0x24, 0x19, 0x1B)]
    seam = (0x16, 0x10, 0x14)
    grid = [[tones[0] for _ in range(sw)] for _ in range(sh)]
    for x in range(sw):
        ci = x // 6
        bc = tones[ci % len(tones)]
        jy = (ci * 19 + 11) % 38
        for y in range(sh):
            if x % 6 == 0 or (y - jy) % 38 == 0:
                grid[y][x] = seam
            elif (x % 6 == 3) and ((y + ci * 5) % 9 < 3):
                grid[y][x] = tones[(ci + 1) % len(tones)]
            else:
                grid[y][x] = bc
    return grid


def _stamp_rgb(grid, px_map, ox, oy, shadow=True):
    sh, sw = len(grid), len(grid[0])
    sh_c = (0x0E, 0x0A, 0x11)
    if shadow:
        for (x, y) in px_map:
            for dy in (1, 2):
                yy, xx = oy + y + dy, ox + x - 1
                if 0 <= yy < sh and 0 <= xx < sw:
                    grid[yy][xx] = sh_c
    for (x, y), ch in px_map.items():
        if 0 <= oy + y < sh and 0 <= ox + x < sw:
            grid[oy + y][ox + x] = HUB_PAL[ch] if isinstance(ch, str) else ch


def _player_px():
    import player_gen as pg
    body = pg.compose(pg.part(pg.LEGS['stand'], 20), pg.part(pg.TORSO['front'], 14), pg.part(pg.HEAD['down'], 3))
    scarf = pg.outlined(pg.scarf_down(0))
    out = {k: pg.PAL[v] for k, v in body.items()}
    for k, v in scarf.items():
        if v == 'O': out[k] = pg.PAL['O']
        else:
            r, g, b = pg.PAL[v]
            out[k] = (r * 0xE4 // 255, g * 0x3B // 255, b * 0x44 // 255)
    return out


def _write_scaled(path, grid, scale):
    h, w = len(grid), len(grid[0])
    rows = []
    for y in range(h):
        line = bytearray()
        for x in range(w):
            line.extend(bytes(grid[y][x]) * scale)
        for _ in range(scale):
            rows.append(line)
    png(path, w * scale, h * scale, rows)


def render_previews(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    bed = part(HUB_BED_GRID, 0, 0)
    desk = part(HUB_DESK_GRID, 0, 0)
    shelf = part(HUB_BOOKSHELF_GRID, 0, 0)
    arc = dict(part(HUB_ARCADE_BODY, 0, 0)); arc.update(part(HUB_ARCADE_SCREEN, 0, 0))
    tv = dict(part(HUB_TV_BODY, 0, 0)); tv.update(hub_tv_screen(0))
    door_c = dict(hub_door_body(0)); door_c.update(hub_door_lights())
    door_o = dict(hub_door_body(4)); door_o.update(hub_door_lights())
    tube = hub_tube_back()
    plr = _player_px()

    # 1) 4x EŞYA VİTRİNİ (parke zeminde 2 satır: üstte yatak+oyuncu+masa+kitaplık+atari, altta TV+kapı kapalı+kapı açık+tüp yuvası)
    sw, sh = 240, 128
    g = _parquet_bg(sw, sh)
    # Üst sıra
    _stamp_rgb(g, bed, 8, 8)
    _stamp_rgb(g, plr, 48, 28)
    _stamp_rgb(g, desk, 72, 22)
    _stamp_rgb(g, shelf, 122, 14)
    _stamp_rgb(g, arc, 164, 14)
    _stamp_rgb(g, tube, 200, 4, shadow=False)
    # Alt sıra
    _stamp_rgb(g, tv, 14, 72)
    _stamp_rgb(g, door_c, 74, 78, shadow=False)
    _stamp_rgb(g, door_o, 134, 78, shadow=False)
    _stamp_rgb(g, plr, 200, 84)
    p1 = os.path.join(out_dir, "hub_props_showcase_4x.png")
    _write_scaled(p1, g, 4)

    # 2) KABA ODA YERLEŞİMİ (416x256, GDD 12 yerleşimi, 2x ölçek -> 832x512)
    rw, rh = 416, 256
    rg = _parquet_bg(rw, rh)
    # Üst koyu duvar şeridi (y=0..56)
    for y in range(56):
        for x in range(rw):
            rg[y][x] = (0x1B, 0x17, 0x22) if (x // 8) % 2 == 0 else (0x17, 0x13, 0x1E)
    for x in range(rw):
        rg[55][x] = HUB_PAL['W']; rg[56][x] = HUB_PAL['o']
    # Üst duvarda 4 tüp yuvası (soldan sağa kırmızı, mavi, sarı, yeşil yer tutucu çubuklarla)
    tube_colors = (HUB_PAL['1'], HUB_PAL['2'], HUB_PAL['3'], HUB_PAL['4'])
    for i, tx in enumerate((124, 168, 212, 256)):
        _stamp_rgb(rg, tube, tx, 2, shadow=False)
        for y in range(10, 44):
            for x in range(tx + 9, tx + 15):
                rg[y][x] = tube_colors[i] if (x in (tx + 11, tx + 12)) else tuple(c // 2 for c in tube_colors[i])
    # Eşyaları GDD 12 yerlerine oturt
    _stamp_rgb(rg, desk, 24, 72)
    _stamp_rgb(rg, shelf, 28, 152)
    _stamp_rgb(rg, arc, 360, 70)
    _stamp_rgb(rg, bed, 354, 150)
    _stamp_rgb(rg, tv, 188, 108)
    _stamp_rgb(rg, plr, 200, 156)
    _stamp_rgb(rg, door_c, 184, 224, shadow=False)
    p2 = os.path.join(out_dir, "hub_room_layout_2x.png")
    _write_scaled(p2, rg, 2)
    print("Rendered previews:", p1, p2)


def main():
    _assert_grid(HUB_BED_GRID, 32, 48, "HubBed")
    _assert_grid(HUB_DESK_GRID, 40, 32, "HubDesk")
    _assert_grid(HUB_BOOKSHELF_GRID, 32, 40, "HubBookshelf")
    _assert_grid(HUB_ARCADE_BODY, 24, 40, "HubArcade.Body")
    _assert_grid(HUB_ARCADE_SCREEN, 24, 40, "HubArcade.Screen")
    _assert_grid(HUB_TV_BODY, 40, 40, "HubTV.Body")

    if "--preview" in sys.argv:
        idx = sys.argv.index("--preview")
        out_dir = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else os.path.join(os.environ.get("TEMP", "."), "hub_previews")
        render_previews(out_dir)
        return

    write_aseprite("HubBed", 32, 48, ["Body"], [{"Body": part(HUB_BED_GRID, 0, 0)}], [("idle", 0, 0, 100)])
    write_aseprite("HubDesk", 40, 32, ["Body"], [{"Body": part(HUB_DESK_GRID, 0, 0)}], [("idle", 0, 0, 100)])
    write_aseprite("HubBookshelf", 32, 40, ["Body"], [{"Body": part(HUB_BOOKSHELF_GRID, 0, 0)}], [("idle", 0, 0, 100)])
    write_aseprite("HubArcade", 24, 40, ["Body", "Screen"],
                   [{"Body": part(HUB_ARCADE_BODY, 0, 0), "Screen": part(HUB_ARCADE_SCREEN, 0, 0)}],
                   [("idle", 0, 0, 100)])
    write_aseprite("HubTV", 40, 40, ["Body", "Screen"],
                   [{"Body": part(HUB_TV_BODY, 0, 0), "Screen": hub_tv_screen(0)},
                    {"Body": part(HUB_TV_BODY, 0, 0), "Screen": hub_tv_screen(1)}],
                   [("idle", 0, 1, 240)])
    door_lights = hub_door_lights()
    write_aseprite("HubDoor", 48, 32, ["Body", "Lights"],
                   [{"Body": hub_door_body(s), "Lights": door_lights} for s in range(5)],
                   [("closed", 0, 0, 100), ("opening", 1, 3, 140), ("open", 4, 4, 100)])
    write_aseprite("HubTubeBack", 24, 56, ["Body"], [{"Body": hub_tube_back()}], [("idle", 0, 0, 100)])
    print("ok all 7 Hub*.aseprite files")


if __name__ == "__main__":
    main()
