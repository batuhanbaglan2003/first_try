# Görev E (doğrudan bölümler) toplu Aseprite export betiği:
# - Bölüm 1: BossShroom.aseprite (sol kol + sol kenar kesik düzeltmesi)
# - Bölüm 4: 6 harita karosu (ColorBarrier, NeonGate, SpeedLane, SlidingBlock, ElectricFloor, PitEdge)
# - Bölüm 5: 7 boss saldırı efekti (FxShockwave, FxPunchCone, FxChessLine, FxElectricTrail, FxAcidPool, FxSporeBall, FxVineWall)
# - Bölüm 6: Weapons.aseprite (13 silah + 13 sıkma/tepme animasyonu)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bosses_new_gen
import map_tiles_gen
import boss_fx_gen
import weapons_gen
from common import write_aseprite

def main():
    # 1. BossShroom
    for name, w, h, fn, _, tags in bosses_new_gen.BOSS_SPECS:
        if name == "BossShroom":
            frames = fn()
            write_aseprite(name, w, h, ["Body"], [{"Body": f} for f in frames], tags)
            print(f"ok {name}: {w}x{h}, {len(frames)} frames")

    # 4. Harita karoları (6 dosya)
    for name, fn in map_tiles_gen.TILES:
        frames, tags = fn()
        write_aseprite(name, map_tiles_gen.W, map_tiles_gen.H, ["Body"], frames, tags)
        print(f"ok {name}: 16x16, {len(frames)} frames")

    # 5. Boss saldırı efektleri (7 dosya)
    for name, fn in boss_fx_gen.FX_LIST:
        w, h, frames, tags = fn()
        write_aseprite(name, w, h, ["Body"], frames, tags)
        print(f"ok {name}: {w}x{h}, {len(frames)} frames")

    # 6. Weapons.aseprite (sadece Weapons, WeaponIcons'a dokunma)
    w_frames, w_tags = weapons_gen.build_weapons()
    write_aseprite("Weapons", weapons_gen.W, weapons_gen.H, ["Gun"], [{"Gun": f} for f in w_frames], w_tags)
    print(f"ok Weapons: {weapons_gen.W}x{weapons_gen.H}, {len(w_frames)} frames, {len(w_tags)} tags")

if __name__ == "__main__":
    main()
