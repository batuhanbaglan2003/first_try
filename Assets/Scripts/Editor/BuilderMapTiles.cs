using UnityEngine;

// Harita parçalarının Aseprite çizimlerini (Görev E, bölüm 4) Arena bileşenlerine bağlar.
public static partial class PrototypeBuilder
{
    static void BindMapTiles(GameObject arena)
    {
        if (arena == null) return;

        if (arena.TryGetComponent(out ArenaPieces pieces))
        {
            SetSprites(pieces, "gateOpen", TagFrames("NeonGate", "Body", 16f, "open"));
            SetSprites(pieces, "gateWarn", TagFrames("NeonGate", "Body", 16f, "warn"));
            SetSprites(pieces, "gateClosed", TagFrames("NeonGate", "Body", 16f, "closed"));
            SetSprites(pieces, "barrierIdle", TagFrames("ColorBarrier", "Body", 16f, "idle"));
            SetSprites(pieces, "laneFlow", TagFrames("SpeedLane", "Body", 16f, "flow"));
            SetSprites(pieces, "sliderIdle", TagFrames("SlidingBlock", "Body", 16f, "idle"));
            SetSprites(pieces, "sliderWarn", TagFrames("SlidingBlock", "Body", 16f, "warn"));
            SetSprites(pieces, "shockOff", TagFrames("ElectricFloor", "Body", 16f, "off"));
            SetSprites(pieces, "shockWarn", TagFrames("ElectricFloor", "Body", 16f, "warn"));
            SetSprites(pieces, "shockOn", TagFrames("ElectricFloor", "Body", 16f, "on"));
        }

        if (arena.TryGetComponent(out ArenaLayout layout))
        {
            SetSprites(layout, "pitEdge", TagFrames("PitEdge", "Body", 16f, "edge"));
            SetSprites(layout, "pitCornerOut", TagFrames("PitEdge", "Body", 16f, "corner_out"));
            SetSprites(layout, "pitCornerIn", TagFrames("PitEdge", "Body", 16f, "corner_in"));
        }
    }
}
