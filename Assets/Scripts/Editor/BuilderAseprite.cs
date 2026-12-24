using System.Linq;
using UnityEditor;
using UnityEditor.U2D.Aseprite;
using UnityEngine;

// Aseprite'ta çizilen sprite'lar (GDD 14.4). Bir çizimin .aseprite dosyası varsa kurucu onu kullanır,
// koddan üretmez. Dosyalara dokunmaz, sadece içe aktarma ayarlarını yapar.
public static partial class PrototypeBuilder
{
    const string AsepriteDir = "Assets/Art/Aseprite";

    /// <summary>
    /// Dosyayı oyunun ayarlarıyla içe aktarır (16 PPU, keskin piksel, her katman ayrı sprite, kanvasa göre pivot)
    /// ve "Katman_Frame_n" sprite'larını kare sırasıyla döndürür. Dosya yoksa null.
    /// </summary>
    static Sprite[] AsepriteLayer(string file, string layer, int frames, Vector2 pivot, float ppu = 16f, bool gaps = false) // gaps: boş kare olabilir
    {
        string path = $"{AsepriteDir}/{file}.aseprite";
        if (AssetImporter.GetAtPath(path) is not AsepriteImporter imp) return null;

        bool dirty = false;
        void Set<T>(T current, T wanted, System.Action<T> apply)
        {
            if (Equals(current, wanted)) return;
            apply(wanted);
            dirty = true;
        }
        Set(imp.importMode, FileImportModes.AnimatedSprite, v => imp.importMode = v);
        Set(imp.layerImportMode, LayerImportModes.IndividualLayers, v => imp.layerImportMode = v);
        Set(imp.pivotSpace, PivotSpaces.Canvas, v => imp.pivotSpace = v);
        Set(imp.pivotAlignment, SpriteAlignment.Custom, v => imp.pivotAlignment = v);
        Set(imp.customPivotPosition, pivot, v => imp.customPivotPosition = v);
        Set(imp.spritePixelsPerUnit, ppu, v => imp.spritePixelsPerUnit = v);
        Set(imp.filterMode, FilterMode.Point, v => imp.filterMode = v);
        Set(imp.mipmapEnabled, false, v => imp.mipmapEnabled = v);
        Set(imp.generateModelPrefab, false, v => imp.generateModelPrefab = v);
        Set(imp.generateAnimationClips, false, v => imp.generateAnimationClips = v);
        var platform = imp.GetImporterPlatformSettings(BuildTarget.NoTarget);
        if (platform.textureCompression != TextureImporterCompression.Uncompressed)
        {
            platform.name = "DefaultTexturePlatform";
            platform.textureCompression = TextureImporterCompression.Uncompressed;
            imp.SetImporterPlatformSettings(platform);
            dirty = true;
        }
        if (dirty)
        {
            EditorUtility.SetDirty(imp); // bu olmadan katman ve pivot değişikliği diske yazılmıyor
            imp.SaveAndReimport();
        }

        var sprites = new System.Collections.Generic.Dictionary<string, Sprite>();
        foreach (var s in AssetDatabase.LoadAllAssetsAtPath(path).OfType<Sprite>())
            if (s != null && !sprites.ContainsKey(s.name)) sprites[s.name] = s; // aynı adlı sprite varsa ilki kazanır (bağlı cel eseri)
        var result = new Sprite[frames];
        for (int i = 0; i < frames; i++)
            sprites.TryGetValue(frames == 1 ? layer : $"{layer}_Frame_{i}", out result[i]);
        return (gaps ? result.Any(s => s != null) : result[0] != null) ? result : null;
    }

    // Başka yerde kurulan çizimin kareleri; dosyanın içe aktarma ayarına (pivot, ölçek) dokunmaz
    static Sprite[] ExistingFrames(string file, string layer, int first, int count)
    {
        var all = AssetDatabase.LoadAllAssetsAtPath($"{AsepriteDir}/{file}.aseprite").OfType<Sprite>().ToArray();
        return Enumerable.Range(first, count).Select(i => all.FirstOrDefault(s => s.name == $"{layer}_Frame_{i}")
            ?? throw new System.Exception($"{file}.aseprite karesi yok: {layer} {i}")).ToArray();
    }

    // Arayüz çizimleri (GDD 0.36, hud_gen.py). Dosya yoksa null: kurucu eski koddan çizilmiş ikonu kullanır.
    static Sprite HudSprite(string file, int frame, int frames)
    {
        var s = AsepriteLayer(file, "Body", frames, new Vector2(0.5f, 0.5f));
        return s != null && frame < s.Length ? s[frame] : null;
    }

    // Can arayüzü (0.38): küçük TV, bar dolgusu, zemini, karlanma ve kalkan zırhı
    static void SetHealthHudSprites(ArenaHud hud)
    {
        Vector2 c = new Vector2(0.5f, 0.5f);
        SetSprites(hud, "tvSprites", AsepriteLayer("HudTV", "Body", 5, c) ?? new Sprite[0]);
        SetSprites(hud, "barNoise", AsepriteLayer("HudBarNoise", "Body", 2, c) ?? new Sprite[0]);
        SetSprites(hud, "armorSprites", AsepriteLayer("HudArmor", "Body", 4, c) ?? new Sprite[0]);
        SetSprites(hud, "comboFont", AsepriteLayer("ComboFont", "Body", 13, c) ?? new Sprite[0]); // 0.67: kombo yazısı
        SetRefs(hud, ("barFill", HudSprite("HudBarFill", 0, 1)), ("barBack", HudSprite("HudBarBack", 0, 1)));
    }

    // Menü kaplaması (0.39, ui_gen.py): monitör kasası, ekran zemini, düğmenin üç hali. Dosya yoksa düz renkli eski görünüm.
    static void SetUiSkin(UiSkin skin)
    {
        var b = AsepriteLayer("UiButton", "Body", 3, new Vector2(0.5f, 0.5f));
        SetRefs(skin, ("bezel", HudSprite("UiBezel", 0, 1)), ("screen", HudSprite("UiScreen", 0, 1)),
            ("button", b?[0]), ("buttonOn", b?[1]), ("buttonDown", b?[2]));
    }

    // Arena duvar ve zemini (0.40, arena_gen.py): çizimli duvar parçaları ve 32 px'lik damalı zemin. Dosya yoksa eski görünüm.
    static void SetArenaArt(ArenaLayout layout, UnityEngine.Tilemaps.Tilemap floor, int w, int h)
    {
        SetRefs(layout, ("blockSprite", HudSprite("WallBlock", 0, 1)), ("faceSprite", HudSprite("WallFace", 0, 1)),
            ("frameSprite", HudSprite("WallFrame", 0, 1)));
        var a = HudSprite("FloorA", 0, 1);
        var b = HudSprite("FloorB", 0, 1);
        if (a == null || b == null) return;
        UnityEngine.Tilemaps.Tile Make(string name, Sprite s)
        {
            string path = $"{TileDir}/{name}.asset";
            var t = AssetDatabase.LoadAssetAtPath<UnityEngine.Tilemaps.Tile>(path);
            if (t == null) { t = ScriptableObject.CreateInstance<UnityEngine.Tilemaps.Tile>(); AssetDatabase.CreateAsset(t, path); }
            t.sprite = s;
            t.colliderType = UnityEngine.Tilemaps.Tile.ColliderType.None;
            EditorUtility.SetDirty(t);
            return t;
        }
        var ta = Make("ArenaFloorA", a);
        var tb = Make("ArenaFloorB", b);
        for (int y = -h / 2; y < h / 2; y++)
            for (int x = -w / 2; x < w / 2; x++)
                floor.SetTile(new Vector3Int(x, y, 0), (((x >> 1) + (y >> 1)) & 1) == 0 ? ta : tb);
    }

    static Sprite[] OrbIconSprites() => AsepriteLayer("OrbIcons", "Body", 4, new Vector2(0.5f, 0.5f)) ?? new Sprite[0];

    static Sprite[] UpgradeIconSprites() => AsepriteLayer("UpgradeIcons", "Body", 5, new Vector2(0.5f, 0.5f));

    // Weapons.aseprite ateş etiketleri, silah sırasıyla (Tools/aseprite/weapons_gen.py GUNS)
    static readonly (string tag, int ms)[] FireTags =
    {
        ("fire_single", 55), ("fire_triple", 60), ("fire_sniper", 65), ("fire_auto", 45), ("fire_bomb", 75), ("pump_shotgun", 75),
        ("fire_ice", 65), ("fire_lightning", 60), ("fire_mines", 70), ("fire_flame", 60), ("fire_laser", 60), ("fire_boomerang", 65), ("fire_rocket", 75),
    };

    // Silahların eldeki çizimleri (Weapons.aseprite) ve kart ikonları (WeaponIcons.aseprite), kare sırası silah sırası.
    static void AssignHeldSprites(WeaponData[] weapons)
    {
        const int Old = 13;
        var sprites = AsepriteLayer("Weapons", "Gun", Old, new Vector2(0.5f, 0.5f));
        var icons = AsepriteLayer("WeaponIcons", "Body", Old, new Vector2(0.5f, 0.5f));
        // Dördüncü sıra ayrı dosyada (yeni_silah_oyun.py): 0-3 silahlar, 4-9 Dolan Top'un penceresi, 10-17 ikişer ateş karesi
        var fresh = AsepriteLayer("WeaponsNew", "Gun", 18, new Vector2(0.5f, 0.5f));
        var freshIcons = AsepriteLayer("WeaponIconsNew", "Body", 4, new Vector2(0.5f, 0.5f));
        for (int i = Old; i < weapons.Length; i++)
        {
            var w = weapons[i];
            int k = i - Old;
            w.heldSprite = fresh[k];
            w.icon = freshIcons[k];
            w.fireFrames = new[] { fresh[10 + k * 2], fresh[11 + k * 2] };
            w.chargeFrames = w.chargeTime > 0f ? fresh[4..10] : new Sprite[0];
            EditorUtility.SetDirty(w);
        }
        for (int i = 0; i < Old; i++)
        {
            var sprite = sprites != null ? sprites[i] : null;
            var icon = icons != null ? icons[i] : null;
            bool dirty = false;
            if (weapons[i].heldSprite != sprite) { weapons[i].heldSprite = sprite; dirty = true; }
            if (icon != null && weapons[i].icon != icon) { weapons[i].icon = icon; dirty = true; }
            // 0.67: ateş kareleri (E paketi). Etiket adı silahın sırasına göre, kare süresi çizim betiğindeki gibi.
            if (i < FireTags.Length)
            {
                var fire = TagFrames("Weapons", "Gun", 16f, FireTags[i].tag);
                if (fire.Length > 0 && (weapons[i].fireFrames == null || weapons[i].fireFrames.Length != fire.Length || weapons[i].fireFrames[0] != fire[0]))
                {
                    weapons[i].fireFrames = fire;
                    weapons[i].fireFrameTime = FireTags[i].ms / 1000f;
                    dirty = true;
                }
            }
            if (dirty) EditorUtility.SetDirty(weapons[i]);
        }
    }

    // Düşmanın döngü ve eylem etiket adları (Bekçi dosyası normalle aynı adları taşır).
    static (string loop, string action) EnemyAnimTags(string file) => file switch
    {
        "Swarm" or "Orbiter" => ("fly", null),
        "Prism" => ("spin", null),
        "Blinker" => ("float", "fade"),
        "Exploder" => ("walk", "swell"),
        "Summoner" => ("idle", "call"),
        "Shooter" => ("idle", "fire"),
        "Dasher" => ("idle", "dash"),
        _ => ("walk", null), // Runner, Minion, Splitter, Shielder, Chameleon, ColorWarden, Miner
    };

    // Bekçi döngü+eylem kareleri (yönlü). Bekçi dosyasında kareler normalden farklı sırada olduğu için etiketlerle okunur:
    // [döngü][eylem] / [döngü_down][eylem_down] / [döngü_up][eylem_up].
    static Sprite[] GuardianLoopFrames(string file, int actionCount, int dirs, float ppu)
    {
        var (loop, action) = EnemyAnimTags(file);
        var result = new System.Collections.Generic.List<Sprite>();
        string[] sufs = dirs >= 3 ? new[] { "", "_down", "_up" } : new[] { "" };
        foreach (var suf in sufs)
        {
            result.AddRange(TagFrames("Guardian" + file, "Body", ppu, loop + suf));
            if (actionCount > 0 && action != null)
                result.AddRange(TagFrames("Guardian" + file, "Body", ppu, action + suf));
        }
        return result.Count > 0 ? result.ToArray() : null;
    }

    // Düşman çizimi (GDD 14.5): dosya varsa sprite'ı ve EnemySprite oynatıcısını ekler. Yoksa yer tutucu şekil kalır.
    // ppu: küçük boyla kurulan düşmanın çizimi o boyda çizilir (Sürü 8x8, boy 0,5 → 8 PPU), pikseller dünyayla aynı kalır.
    static void AddEnemyArt(GameObject go, string file, int loopCount, float loopTime, int actionCount, float ppu = 16f,
        bool gun = false, bool rotate = false, int directions = 1)
    {
        var frames = AsepriteLayer(file, "Body", (loopCount + actionCount) * directions, new Vector2(0.5f, 0.5f), ppu);
        if (frames == null) return;
        // Ayrı namlu katmanı (0.33): gövdenin ortasından dönen çocuk sprite
        SpriteRenderer gsr = null;
        Sprite normalGunSprite = null;
        if (gun && AsepriteLayer(file, "Gun", loopCount + actionCount, new Vector2(0.5f, 0.5f), ppu) is { } gunFrames)
        {
            var g = new GameObject("Gun");
            g.transform.SetParent(go.transform, false);
            gsr = g.AddComponent<SpriteRenderer>();
            normalGunSprite = gunFrames[0];
            gsr.sprite = normalGunSprite;
            var bodySr = go.GetComponent<SpriteRenderer>();
            gsr.sortingOrder = bodySr.sortingOrder + 1;
            gsr.sharedMaterial = bodySr.sharedMaterial;
            SetRefs(go.AddComponent<EnemyGun>(), ("gun", gsr));
        }
        go.GetComponent<SpriteRenderer>().sprite = frames[0];
        var player = go.AddComponent<EnemySprite>();
        SetSprites(player, "frames", frames);
        int dirs = frames.Length >= (loopCount + actionCount) * 3 && frames[frames.Length - 1] != null ? directions : 1;
        // Özgün 36x36 Bekçi çizimi varsa (Guardian<Ad>.aseprite), 2x ölçekte tam 16 PPU olması için ppu*2 ile yüklenir.
        // Bekçi dosyası kareleri normalden farklı sırada tuttuğu için etiketlerle okunur (yön dahil).
        var gFrames = GuardianLoopFrames(file, actionCount, dirs, ppu * 2f);
        if (gFrames != null) SetSprites(player, "guardianFrames", gFrames);
        if (gsr != null)
        {
            var gGun = AsepriteLayer("Guardian" + file, "Gun", loopCount + actionCount, new Vector2(0.5f, 0.5f), ppu * 2f);
            if (gGun != null && gGun.Length > 0)
                SetRefs(player, ("gunRenderer", gsr), ("normalGun", normalGunSprite), ("guardianGun", gGun[0]));
        }
        var so = new SerializedObject(player);
        so.FindProperty("loopCount").intValue = loopCount;
        so.FindProperty("loopTime").floatValue = loopTime;
        so.FindProperty("actionCount").intValue = actionCount;
        so.FindProperty("rotateToFacing").boolValue = rotate;
        so.FindProperty("directions").intValue = dirs;
        so.ApplyModifiedPropertiesWithoutUndo();
        AddEnemyMoves(player, file, ppu, dirs);
    }

    // Etiketli kareler (16 Aralık): dosyanın bütün karelerini yükler, istenen etiketlerin karelerini sırayla birleştirir.
    // Olmayan etiket atlanır. Hiçbiri yoksa boş dizi.
    static Sprite[] TagFrames(string file, string layer, float ppu, params string[] tagNames)
    {
        var tags = AsepriteTags.Read($"{AsepriteDir}/{file}.aseprite");
        if (tags.Count == 0) return new Sprite[0];
        int total = 0;
        foreach (var t in tags.Values) total = Mathf.Max(total, t.to + 1);
        var all = AsepriteLayer(file, layer, total, new Vector2(0.5f, 0.5f), ppu);
        if (all == null) return new Sprite[0];
        var list = new System.Collections.Generic.List<Sprite>();
        foreach (var name in tagNames)
            if (tags.TryGetValue(name, out var r))
                for (int i = r.from; i <= r.to && i < all.Length; i++) list.Add(all[i]);
        return list.ToArray();
    }

    static Sprite ShardSprite()
    {
        var f = AsepriteLayer("GuardianShard", "Body", 2, new Vector2(0.5f, 0.5f), 16f);
        return f != null ? f[0] : null;
    }

    static int TagLength(string file, string tag) =>
        AsepriteTags.Read($"{AsepriteDir}/{file}.aseprite").TryGetValue(tag, out var r) ? r.to - r.from + 1 : 0;

    // Yeni hareketler: vurulma (yön başına ilk kare), hazırlık, ölüm; Bekçi dosyasının vurulma, hazırlık, ölümü ve özel hareketi
    static void AddEnemyMoves(EnemySprite player, string file, float ppu, int directions)
    {
        var hit = new System.Collections.Generic.List<Sprite>();
        foreach (var t in directions >= 3 ? new[] { "hit", "hit_down", "hit_up" } : new[] { "hit" })
        {
            var f = TagFrames(file, "Body", ppu, t);
            if (f.Length > 0) hit.Add(f[0]);
        }
        int warnCount = TagLength(file, "warn");
        var warn = TagFrames(file, "Body", ppu, directions >= 3 ? new[] { "warn", "warn_down", "warn_up" } : new[] { "warn" });
        var death = TagFrames(file, "Body", ppu, "death");

        // Bekçi (0.68, I paketi): yönlü vurulma ve hazırlık; ölüm yan görünümle kalır
        var gHit = new System.Collections.Generic.List<Sprite>();
        foreach (var t in directions >= 3 ? new[] { "hit", "hit_down", "hit_up" } : new[] { "hit" })
        {
            var f = TagFrames("Guardian" + file, "Body", ppu * 2f, t);
            if (f.Length > 0) gHit.Add(f[0]);
        }
        int gWarnCount = TagLength("Guardian" + file, "warn");
        var gWarn = TagFrames("Guardian" + file, "Body", ppu * 2f, directions >= 3 ? new[] { "warn", "warn_down", "warn_up" } : new[] { "warn" });
        var gDeath = TagFrames("Guardian" + file, "Body", ppu * 2f, "death");

        SetSprites(player, "hitFrames", hit.ToArray());
        SetSprites(player, "warnFrames", warn);
        SetSprites(player, "deathFrames", death);
        SetSprites(player, "guardianHitFrames", gHit.ToArray());
        SetSprites(player, "guardianDeathFrames", gDeath);
        SetSprites(player, "guardianWarnFrames", gWarn);
        var so = new SerializedObject(player);
        so.FindProperty("warnCount").intValue = warn.Length > 0 ? warnCount : 0;
        so.FindProperty("guardianWarnCount").intValue = gWarn.Length > 0 ? gWarnCount : 0;
        so.ApplyModifiedPropertiesWithoutUndo();
        // Özel hareket: dosyada bulunan ilk özel etiket (Bekçi dosyası da aynı etiketi taşır)
        foreach (var sp in new[] { "lunge", "block", "shift", "cast", "drop" })
        {
            int n = TagLength(file, sp);
            if (n == 0) continue;
            var sf = TagFrames(file, "Body", ppu, directions >= 3 ? new[] { sp, sp + "_down", sp + "_up" } : new[] { sp });
            SetSprites(player, "specialFrames", sf);
            int gn = TagLength("Guardian" + file, sp);
            if (gn > 0)
            {
                var gsf = TagFrames("Guardian" + file, "Body", ppu * 2f, directions >= 3 ? new[] { sp, sp + "_down", sp + "_up" } : new[] { sp });
                SetSprites(player, "guardianSpecialFrames", gsf);
            }
            so.Update();
            so.FindProperty("specialCount").intValue = n;
            if (gn > 0) so.FindProperty("guardianSpecialCount").intValue = gn;
            so.ApplyModifiedPropertiesWithoutUndo();
            break;
        }
    }

    // Etiketli boss çizimi (yeni boss'lar, 16 Aralık): bütün kareler ve etiket aralıkları BossSprite'a. Dosya yoksa false.
    static bool AddBossClips(GameObject go, string file, float ppu = 16f)
    {
        var tags = AsepriteTags.Read($"{AsepriteDir}/{file}.aseprite");
        if (tags.Count == 0) return false;
        int total = 0;
        foreach (var t in tags.Values) total = Mathf.Max(total, t.to + 1);
        var frames = AsepriteLayer(file, "Body", total, new Vector2(0.5f, 0.5f), ppu);
        if (frames == null) return false;
        go.GetComponent<SpriteRenderer>().sprite = frames[0];
        var player = go.AddComponent<BossSprite>();
        SetSprites(player, "frames", frames);
        var so = new SerializedObject(player);
        var names = so.FindProperty("clipNames");
        var starts = so.FindProperty("clipStarts");
        var lengths = so.FindProperty("clipLengths");
        names.arraySize = starts.arraySize = lengths.arraySize = tags.Count;
        int i = 0;
        foreach (var kv in tags)
        {
            names.GetArrayElementAtIndex(i).stringValue = kv.Key;
            starts.GetArrayElementAtIndex(i).intValue = kv.Value.from;
            lengths.GetArrayElementAtIndex(i).intValue = kv.Value.to - kv.Value.from + 1;
            i++;
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        return true;
    }

    // Boss çizimi (GDD 14.5, aşama 4): dosya varsa sprite'ı ve BossSprite oynatıcısını ekler, döner.
    // Kare sırası bekleme, saldırı, özel. ppu: Çekirdek 3 kat boyla kurulur, çizimi 48 PPU'yla dünya pikseline denk gelir.
    static bool AddBossArt(GameObject go, string file, int idle, int attack, int special, float ppu = 16f)
    {
        var frames = AsepriteLayer(file, "Body", idle + attack + special, new Vector2(0.5f, 0.5f), ppu);
        if (frames == null) return false;
        go.GetComponent<SpriteRenderer>().sprite = frames[0];
        var player = go.AddComponent<BossSprite>();
        SetSprites(player, "frames", frames);
        var so = new SerializedObject(player);
        so.FindProperty("idleCount").intValue = idle;
        so.FindProperty("attackCount").intValue = attack;
        so.FindProperty("specialCount").intValue = special;
        so.ApplyModifiedPropertiesWithoutUndo();
        return true;
    }
}
