using UnityEditor;
using UnityEngine;

// Görev E - Bölüm 5: boss saldırı efekt çizimlerini (FxShockwave, FxPunchCone, FxChessLine,
// FxElectricTrail, FxAcidPool, FxSporeBall, FxVineWall) açık sahnedeki boss bileşenlerine bağlar.
public static partial class PrototypeBuilder
{
    // Boss odaları (0.77, task_s/boss_rooms.py): BossArena sırasıyla zemin ve duvar çizimleri
    static void BindBossRooms()
    {
        string[] names = { "Dev", "Vezir", "Yarisci", "Mantar", "Cekirdek" };
        var floors = new Sprite[names.Length];
        var walls = new Sprite[names.Length];
        var center = new Vector2(0.5f, 0.5f);
        for (int i = 0; i < names.Length; i++)
        {
            floors[i] = AsepriteLayer("BossRoom" + names[i], "Floor", 1, center)?[0];
            walls[i] = AsepriteLayer("BossRoom" + names[i], "Wall", 1, center)?[0];
        }
        foreach (var w in Object.FindObjectsByType<WallNeon>(FindObjectsInactive.Include))
        {
            SetSprites(w, "roomFloors", floors);
            SetSprites(w, "roomWalls", walls);
            EditorUtility.SetDirty(w);
        }
    }

    static void BindBossFx()
    {
        var shockwave = TagFrames("FxShockwave", "Body", 16f, "play");
        var punchCone = TagFrames("FxPunchCone", "Body", 16f, "play");
        foreach (var b in Object.FindObjectsByType<BossBrawler>(FindObjectsInactive.Include))
        {
            SetSprites(b, "shockwaveFrames", shockwave);
            SetSprites(b, "punchConeFrames", punchCone);
            EditorUtility.SetDirty(b);
        }

        var chessWarn = TagFrames("FxChessLine", "Body", 16f, "warn");
        var chessPlay = TagFrames("FxChessLine", "Body", 16f, "play");
        foreach (var b in Object.FindObjectsByType<BossQueen>(FindObjectsInactive.Include))
        {
            SetSprites(b, "chessLineWarnFrames", chessWarn);
            SetSprites(b, "chessLinePlayFrames", chessPlay);
            EditorUtility.SetDirty(b);
        }

        var electricTrail = TagFrames("FxElectricTrail", "Body", 16f, "play");
        foreach (var b in Object.FindObjectsByType<BossRacer>(FindObjectsInactive.Include))
        {
            SetSprites(b, "electricTrailFrames", electricTrail);
            EditorUtility.SetDirty(b);
        }

        var acidSpawn = TagFrames("FxAcidPool", "Body", 16f, "spawn");
        var acidIdle = TagFrames("FxAcidPool", "Body", 16f, "idle");
        var sporeIdle = TagFrames("FxSporeBall", "Body", 16f, "idle");
        var sporePop = TagFrames("FxSporeBall", "Body", 16f, "pop");
        var vineWarn = TagFrames("FxVineWall", "Body", 16f, "warn");
        var vineIdle = TagFrames("FxVineWall", "Body", 16f, "idle");
        foreach (var b in Object.FindObjectsByType<BossShroom>(FindObjectsInactive.Include))
        {
            SetSprites(b, "acidPoolSpawnFrames", acidSpawn);
            SetSprites(b, "acidPoolIdleFrames", acidIdle);
            SetSprites(b, "sporeBallIdleFrames", sporeIdle);
            SetSprites(b, "sporeBallPopFrames", sporePop);
            SetSprites(b, "vineWallWarnFrames", vineWarn);
            SetSprites(b, "vineWallIdleFrames", vineIdle);
            EditorUtility.SetDirty(b);
        }
    }
}
