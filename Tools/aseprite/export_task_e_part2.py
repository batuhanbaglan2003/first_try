# Görev E - Bölüm 2 (4 Kalkan) ve Bölüm 3 (ComboFont) toplu Aseprite export betiği.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import shield_gen
import shields_e_gen
import combo_font_gen
from common import write_aseprite


def main():
    # 1. Shield.aseprite (Seçenek C)
    write_aseprite("Shield", shield_gen.S, shield_gen.S, ["Body"],
                   [{"Body": f} for f in shield_gen.FRAMES], shield_gen.TAGS)
    print(f"ok Shield: {shield_gen.S}x{shield_gen.S}, {len(shield_gen.FRAMES)} frames")

    # 2. ShielderShield (B), ColorWardenAura (A), EnemyShieldBubble (B)
    for name, fn in shields_e_gen.SHIELDS:
        w, h, frames, tags = fn()
        write_aseprite(name, w, h, ["Body"], frames, tags)
        print(f"ok {name}: {w}x{h}, {len(frames)} frames")

    # 3. ComboFont.aseprite (Seçenek C)
    c_frames, c_tags = combo_font_gen.build_combo_font()
    write_aseprite("ComboFont", combo_font_gen.W, combo_font_gen.H, ["Body"], c_frames, c_tags)
    print(f"ok ComboFont: {combo_font_gen.W}x{combo_font_gen.H}, {len(c_frames)} frames")


if __name__ == "__main__":
    main()
