# 13 silahın taslağı (GDD 14.5, aşama 1): 16x8 tuval, namlu sağa bakar, kabza solda (x 4-5).
# Beyaz ve gri çizilir, rengi oyunda silahtan gelir. Kare sırası WeaponData sırasıyla aynı.
import sys
from common import part, compose, write_aseprite, preview

W, H = 16, 8
GUNS = [
    ("single", [  # Tek Atış: kısa tabanca
        "................",
        "................",
        "....WWWWWWWWW...",
        "....WLLLLLLLW...",
        "....WWSSSSSS....",
        "....WW..........",
        "....SS..........",
        "................"]),
    ("triple", [  # Üçlü Atış: üç namlu
        "................",
        "....WWWWWWWWWW..",
        "....WWW.........",
        "....WWWWWWWWWWW.",
        "....WWW.........",
        "....WWWWWWWWWW..",
        "....SS..........",
        "................"]),
    ("sniper", [  # Sniper: dürbün, uzun ince namlu, dipçik
        "................",
        ".....LWWWL......",
        "......SS........",
        ".WWWWWWWWWWWWWW.",
        ".WWWLLLWSSS.....",
        ".WW..WW.........",
        ".....SS.........",
        "................"]),
    ("auto", [  # Taramalı: delikli namlu, şarjör
        "................",
        "................",
        "...WWWWWWWWWW...",
        "...WLWLWLWWWWWW.",
        "...WWWWWWWWW....",
        "....WW.WW.......",
        "....SS.SS.......",
        "................"]),
    ("bomb", [  # Bomba Atar: kalın kısa namlu, tambur
        "................",
        ".......WWWWWW...",
        "....WWWWLLLLWW..",
        "....WWWWLLLLWW..",
        "....WWWWWWWWWW..",
        "....WW.SSSS.....",
        "....SS..........",
        "................"]),
    ("shotgun", [  # Pompalı: uzun çift namlu, altta pompa
        "................",
        "................",
        "..WWWWWWWWWWWWW.",
        "..WWWLLLLLLLLLL.",
        "..WWWWWSSSSS....",
        "..WW............",
        "..SS............",
        "................"]),
    ("ice", [  # Buz Tüfeği: ucunda kristal
        "................",
        "............W...",
        "....WWWWWWWWLW..",
        "....WLLLLLLWWLW.",
        "....WWWWWWWWLW..",
        "....WW......W...",
        "....SS..........",
        "................"]),
    ("lightning", [  # Şimşek: halkalı bobin
        "................",
        "......W.W.W.....",
        "....WWWWWWWWW...",
        "....WLWLWLWLWWW.",
        "....WWWWWWWWW...",
        "....WW.W.W.W....",
        "....SS..........",
        "................"]),
    ("mines", [  # Mayın Bırakıcı: içinde mayın görünen kutu
        "................",
        "....WWWWWWWWW...",
        "....WLLLLLLLW...",
        "....WL.....LW...",
        "....WL.....LW...",
        "....WWWWWWWWW...",
        "....SS.....SS...",
        "................"]),
    ("flame", [  # Alev Püskürtücü: genişleyen ağız, altta tüp
        "................",
        "..............W.",
        "....WWWWWWWWWWW.",
        "....WLLLLLLLLWW.",
        "....WWWWWWWWWWW.",
        "....WLLLW.....W.",
        "....WSSSW.......",
        "................"]),
    ("laser", [  # Lazer: çatal uçlu yayıcı
        "................",
        ".........WWWWW..",
        "....WWWWWW......",
        "....WLLLLWWWWWW.",
        "....WWWWWW......",
        "....WW...WWWWW..",
        "....SS..........",
        "................"]),
    ("boomerang", [  # Bumerang: elde tutulan kavisli bumerang
        "................",
        "....WWWW........",
        ".....WLLWW......",
        ".......WLLW.....",
        ".......WLLW.....",
        ".....WLLWW......",
        "....WWSS........",
        "................"]),
    ("rocket", [  # Güdümlü Roket: tüp ve ucu görünen roket
        "................",
        "....WWWWWWWWW...",
        "....WLLLLLLLW...",
        "....WLLLLLLLWWW.",
        "....WWWWWWWWW...",
        "......WW........",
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
