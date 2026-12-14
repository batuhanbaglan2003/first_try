# 13 silahın taslağı (GDD 14.5, aşama 1): 16x8 tuval, namlu sağa bakar, kabza solda (x 4-5).
# Beyaz ve gri çizilir, rengi oyunda silahtan gelir. Kare sırası WeaponData sırasıyla aynı.
import sys
from common import part, compose, write_aseprite, preview

W, H = 16, 8
GUNS = [
    ("single", [  # Tek Atış: kısa tabanca, kayar namlu üstünde tırtıl
        "................",
        "................",
        "....WWWWWWWWW...",
        "....WSLSLLLLW...",
        "....WWEWSSSS....",
        "....WW..........",
        "....SS..........",
        "................"]),
    ("triple", [  # Üçlü Atış: üç namlu, gövdede iki vida
        "................",
        "....WWWWWWWWWW..",
        "....WEW.........",
        "....WWWLWWWWWWW.",
        "....WEW.........",
        "....WWWWWWWWWW..",
        "....SS..........",
        "................"]),
    ("sniper", [  # Sniper: camlı dürbün, uzun ince namlu, namlu ağzı freni, dipçik
        "................",
        ".....LWWWE......",
        "......SS........",
        ".WWWWWWWWWWWSWW.",
        ".WWWLLLWSSS.....",
        ".WW..WW.........",
        ".....SS.........",
        "................"]),
    ("auto", [  # Taramalı: delikli soğutma namlusu, şarjör
        "................",
        "................",
        "...WWWWWWWWWW...",
        "...WEWEWEWWWWWW.",
        "...WWWWWWWWW....",
        "....WW.WW.......",
        "....SS.SS.......",
        "................"]),
    ("bomb", [  # Bomba Atar: kalın kısa namlu, delikli tambur
        "................",
        ".......WWWWWW...",
        "....WWWWLLLLWW..",
        "....WWWWLEELWW..",
        "....WWWWWWWWWW..",
        "....WW.SSSS.....",
        "....SS..........",
        "................"]),
    ("shotgun", [  # Pompalı: uzun çift namlu, altta oluklu pompa
        "................",
        "................",
        "..WWWWWWWWWWWWW.",
        "..WWWLLLLLLLLLL.",
        "..WWWWWSESES....",
        "..WW............",
        "..SS............",
        "................"]),
    ("ice", [  # Buz Tüfeği: ucunda kristal, namluda buz şeridi
        "................",
        "............W...",
        "....WWWWWLWWLW..",
        "....WLLLLLLWWLW.",
        "....WWWWWLWWLW..",
        "....WW......W...",
        "....SS..........",
        "................"]),
    ("lightning", [  # Şimşek: halkalı bobin
        "................",
        "......W.W.W.....",
        "....WWWWWWWWW...",
        "....WEWEWEWEWWW.",
        "....WWWWWWWWW...",
        "....WW.W.W.W....",
        "....SS..........",
        "................"]),
    ("mines", [  # Mayın Bırakıcı: penceresinden mayın görünen kutu
        "................",
        "....WWWWWWWWW...",
        "....WLLLLLLLW...",
        "....WL.WW..LW...",
        "....WL.WW..LW...",
        "....WWWWWWWWW...",
        "....SS.....SS...",
        "................"]),
    ("flame", [  # Alev Püskürtücü: genişleyen ağız, altta vanalı tüp
        "................",
        "..............W.",
        "....WWWWWWWWWWW.",
        "....WLLLLLLLLWW.",
        "....WWWWWWWWWWW.",
        "....WLELW.....W.",
        "....WSSSW.......",
        "................"]),
    ("laser", [  # Lazer: çatal uçlu yayıcı, ortada mercek
        "................",
        ".........WWWWW..",
        "....WWWWWW......",
        "....WLLLLWWWLLW.",
        "....WWWWWW......",
        "....WW...WWWWW..",
        "....SS..........",
        "................"]),
    ("boomerang", [  # Bumerang: elde tutulan kavisli bumerang, ortada şerit
        "................",
        "....WWWW........",
        ".....WLLWW......",
        ".......WELW.....",
        ".......WELW.....",
        ".....WLLWW......",
        "....WWSS........",
        "................"]),
    ("rocket", [  # Güdümlü Roket: omuzda uzun tüp, arkası açık, önden roketin sivri ucu çıkar, üstte nişangâh
        "................",
        ".W....WE........",
        ".WWWWWWWWWWWW...",
        ".WLLLLLLLLLLWWW.",
        ".WWWWWWWWWWWW...",
        ".W....WW........",
        "......SS........",
        "................"]),
]

def main():
    frames = [compose(W, H, part(rows)) for _, rows in GUNS]
    tags = [(name, i, i, 100) for i, (name, _) in enumerate(GUNS)]
    write_aseprite("Weapons", W, H, ["Gun"], [{"Gun": f} for f in frames], tags)
    if len(sys.argv) > 1: preview(sys.argv[1], [(W, H, frames)], scale=8)
    print("ok", len(frames), "weapons")

if __name__ == "__main__":
    main()
