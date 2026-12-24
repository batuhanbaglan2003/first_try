using System;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Builder'ın boss kısmı (GDD 11.1, 11.2): 26x14 tile arena, köşelere yakın 4 sütun, sabit kamera,
// Çekirdek, boss can barı ve bitiş ekranı. Arena'nın kurduğu prefab'ları (oyuncu, mermi, Koşucu, patlama) kullanır.
public static partial class PrototypeBuilder
{
    const int BossW = 36, BossH = 22;

    [MenuItem("Dört Tüp/Boss'u kur", priority = 22)]
    public static void BuildBoss()
    {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;

        // Önce yeni sahne açılır: sahne değişimi daha önce yüklenen prefab referanslarını boşaltır
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

        var playerPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabDir + "/Player.prefab");
        var runnerPrefab = AssetDatabase.LoadAssetAtPath<Enemy>(PrefabDir + "/Runner.prefab");
        // Vezir'in piyonu (boss yenileme): BossPawn çizimi (bekleme 2, yürüme 2, ateş 1)
        var pawnPrefab = (QueenPawn)BuildEnemyPrefab<QueenPawn>("Pawn", "Triangle",
            EnsureEnemyData<EnemyData>("Pawn", d => Stats(d, 250, 1f, 3, 0)), art: ("BossPawn", 2, 0.4f, 0), radius: R24);
        var swarmPrefab = AssetDatabase.LoadAssetAtPath<Enemy>(PrefabDir + "/Swarm.prefab");
        GenerateBossArt();
        var enemyBullet = AssetDatabase.LoadAssetAtPath<Bullet>(PrefabDir + "/EnemyBullet.prefab");
        var explosion = AssetDatabase.LoadAssetAtPath<SpriteRenderer>(PrefabDir + "/ExplosionFx.prefab");
        var particles = AssetDatabase.LoadAssetAtPath<ParticleSystem>(PrefabDir + "/ExplosionParticles.prefab");
        if (playerPrefab == null || runnerPrefab == null || enemyBullet == null || explosion == null || particles == null)
        {
            Debug.LogError("[PrototypeBuilder] Önce Arena'yı kur: boss sahnesi Arena'nın prefab'larını kullanır.");
            return;
        }

        // 36x22 iç alan (GDD 11.1): ekrandan biraz büyük, kamera oyuncuyu takip eder
        TileSet tiles = EnsureTiles();
        var camGo = CreatePixelCamera(ArenaViewW, ArenaViewH);
        CreateGlobalLight(0.35f);

        // İç engel yok (GDD 11.1): boss'un hareketini bozuyordu
        var pillars = new RectInt[0];
        var bossWalls = CreateTileRoom(tiles, BossW, BossH, pillars);
        var neon = bossWalls.transform.parent.gameObject.AddComponent<WallNeon>();
        SetRefs(neon, ("walls", bossWalls), ("edgeSprite", LoadSprite("Square")), ("edgeMaterial", UnlitMaterial));
        var nso = new SerializedObject(neon);
        nso.FindProperty("outer").rectIntValue = new RectInt(-BossW / 2, -BossH / 2, BossW, BossH);
        var bp = nso.FindProperty("blocks");
        bp.arraySize = pillars.Length;
        for (int i = 0; i < pillars.Length; i++) bp.GetArrayElementAtIndex(i).rectIntValue = pillars[i];
        nso.ApplyModifiedPropertiesWithoutUndo();

        BindBossRooms();

        // Ortak efektler (mayın, uyarı çizgileri, patlama)
        var arenaFx = new GameObject("ArenaFx").AddComponent<ArenaFx>();
        BindShieldArt(arenaFx); // 0.67: kalkan çizimleri
        SetRefs(arenaFx, ("explosionPrefab", explosion), ("particlesPrefab", particles),
            ("squareSprite", LoadSprite("Square")), ("ringSprite", LoadSprite("ThinRing")), ("shardSprite", ShardSprite()), ("circleSprite", LoadSprite("Circle")),
            ("auraSprite", LoadSprite("AuraRing")), ("mineSprite", GameSprite("Mine")));
        SetRefs(new GameObject("EnemyBullets").AddComponent<EnemyBulletPool>(), ("bulletPrefab", enemyBullet));

        // Oyuncu altta, boss'a bakar
        var player = (GameObject)PrefabUtility.InstantiatePrefab(playerPrefab);
        player.transform.position = new Vector3(0f, -7f, 0f);

        var rig = new GameObject("CameraRig");
        rig.transform.position = new Vector3(0, 0, -10);
        camGo.transform.SetParent(rig.transform, false);
        camGo.transform.localPosition = Vector3.zero;
        SetRefs(rig.AddComponent<CameraFollow>(), ("target", player.transform), ("cam", camGo.GetComponent<Camera>()));
        var fso = new SerializedObject(rig.GetComponent<CameraFollow>());
        fso.FindProperty("boundsHalfSize").vector2Value = new Vector2(BossW / 2f + 1f, BossH / 2f + 1f);
        fso.FindProperty("viewHalfSize").vector2Value = ArenaViewHalf;
        fso.ApplyModifiedPropertiesWithoutUndo();

        // Beş boss da sahnede kapalı durur, BossArena kapıda seçileni açar (GDD 11.4)
        var perches = new Vector2[]
        {
            new Vector2(-8.5f, 5f), new Vector2(8.5f, 5f), new Vector2(-8.5f, -5f), new Vector2(8.5f, -5f),
            new Vector2(0f, 6.5f), new Vector2(0f, -6.5f),
        };
        var colorData = EnsureEnemyData<EnemyData>("ColorBoss", d => { Stats(d, 0, 1.5f, 3, 0); d.maxHealth = 9000f; }); // tek aşama 9000 can
        var bosses = new FinalBoss[]
        {
            CreateColorBoss<BossBrawler>("Koc", "BossRam", 0, colorData, perches),
            CreateColorBoss<BossQueen>("Gozcu", "BossWatcher", 1, colorData, perches),
            CreateColorBoss<BossRacer>("Kovan", "BossHive", 2, colorData, perches),
            CreateColorBoss<BossShroom>("Spor", "BossSpore", 3, colorData, perches),
            CreateFinalBoss(),
        };
        foreach (var b in bosses) b.gameObject.SetActive(false);

        // Arayüz: oyuncu HUD'u (orb sayaçları yok), boss can barı, duraklatma, bitiş parlaması
        var canvas = CreateCanvas();
        var hud = CreateLayer(canvas, "HUD").gameObject.AddComponent<ArenaHud>();
        SetRefs(hud, ("player", player.GetComponent<PlayerHealth>()), ("weapons", player.GetComponent<WeaponController>()),
            ("orbSprite", GameSprite("IconOrb")),  ("dashDisc", GameSprite("DashDisc")), ("dashIcon", UpgradeIconSprites()?[3] ?? GameSprite("IconDash")), ("dashRing", GameSprite("DashRing")),
            ("cardSprite", LoadSprite("Card")), ("arrowSprite", LoadSprite("Arrow")));
        SetSprites(hud, "orbIcons", OrbIconSprites());
        SetHealthHudSprites(hud);
        var hso = new SerializedObject(hud);
        hso.FindProperty("viewHalfSize").vector2Value = ArenaViewHalf;
        hso.ApplyModifiedPropertiesWithoutUndo();
        CreateLayer(canvas, "BossBar").gameObject.AddComponent<BossHud>();
        var talk = CreateLayer(canvas, "GuideTalk").gameObject.AddComponent<GuideTalk>();
        SetTalkFaces(talk);
        CreateLayer(canvas, "Pause").gameObject.AddComponent<PauseMenu>();
        var end = CreateLayer(canvas, "End").gameObject.AddComponent<EndScreen>();

        var arena = new GameObject("BossArena").AddComponent<BossArena>();
        SetRefs(arena, ("player", player.GetComponent<PlayerHealth>()), ("runnerPrefab", runnerPrefab), ("pawnPrefab", pawnPrefab), ("dronePrefab", swarmPrefab),
            ("hud", hud), ("endScreen", end), ("talk", talk));
        var aso = new SerializedObject(arena);
        var bossList = aso.FindProperty("bosses");
        bossList.arraySize = bosses.Length;
        for (int i = 0; i < bosses.Length; i++) bossList.GetArrayElementAtIndex(i).objectReferenceValue = bosses[i];
        aso.FindProperty("arenaHalfSize").vector2Value = new Vector2(BossW / 2f, BossH / 2f);
        aso.ApplyModifiedPropertiesWithoutUndo();

        CreateAudioManager();

        EnsureFolder(SceneDir);
        string scenePath = SceneDir + "/Boss.unity";
        BindBossFx(); // 0.67: boss saldırı efektleri (E paketi)
        EditorSceneManager.SaveScene(scene, scenePath);
        AddSceneToBuild(scenePath);
        AssetDatabase.SaveAssets();

        Debug.Log("[PrototypeBuilder] Boss kuruldu: " + scenePath);
    }

    // Renk boss'u (GDD 11.4): 48x48 kendi çizimi, Çekirdek'in sınıfı tek renkli modda
    static T CreateColorBoss<T>(string name, string sprite, int color, EnemyData data, Vector2[] perches) where T : FinalBoss
    {
        var go = new GameObject(name);
        go.layer = LayerMask.NameToLayer("Enemy");
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = GameSprite(sprite);
        sr.sortingOrder = 5;
        sr.sharedMaterial = UnlitMaterial;

        var rb = go.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Dynamic;
        rb.gravityScale = 0f;
        rb.mass = 1000f;
        rb.constraints = RigidbodyConstraints2D.FreezeRotation;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        rb.collisionDetectionMode = CollisionDetectionMode2D.Continuous;
        go.AddComponent<CircleCollider2D>().radius = 1.35f;

        var glow = AddPointLight(go, Color.white, 7.5f, 1.2f, 0.4f);
        var boss = go.AddComponent<T>();
        SetRefs(boss, ("data", data), ("glow", glow));
        // Aseprite çizimi varsa o (Koç: bekleme 2, hücum, sersemleme; diğerleri bekleme 2 ve saldırı)
        // Yeni boss'un kendi etiketli çizimi (BossBrawler.aseprite vb.) varsa o, yoksa eski çizim
        if (!AddBossClips(go, typeof(T).Name)) AddBossArt(go, "Boss" + name, 2, 1, color == 0 ? 1 : 0);
        var so = new SerializedObject(boss);
        so.FindProperty("soloColor").intValue = color;
        var pp = so.FindProperty("perches");
        pp.arraySize = perches.Length;
        for (int i = 0; i < perches.Length; i++) pp.GetArrayElementAtIndex(i).vector2Value = perches[i];
        so.ApplyModifiedPropertiesWithoutUndo();
        return boss;
    }

    // Renk boss'larının 48x48 gri tonlu çizimleri (oyunda boss'un rengine boyanır)
    static void GenerateBossArt()
    {
        const float C = 24f;
        void Shape(Px p, Func<float, float, bool> inside, float v)
        {
            for (int y = 0; y < p.H; y++)
                for (int x = 0; x < p.W; x++)
                    if (inside(x + 0.5f - C, y + 0.5f - C)) p.Set(x, y, v);
        }
        bool Hex(float dx, float dy, float r) => Mathf.Abs(dx) <= r * 0.866f && Mathf.Abs(dy) + Mathf.Abs(dx) * 0.577f <= r;

        // Koç: zırhlı sekizgen gövde, köşelerde dört diken, ortada parlak göz yarığı
        var p = new Px(48, 48);
        for (int k = 0; k < 4; k++)
        {
            float a = (45f + k * 90f) * Mathf.Deg2Rad;
            Vector2 d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            for (float t = 0f; t < 1f; t += 0.02f)
                p.Disc(C + d.x * (14f + 9f * t), C + d.y * (14f + 9f * t), 4.5f * (1f - t) + 0.6f, 0.6f);
        }
        Shape(p, (x, y) => Mathf.Abs(x) <= 16f && Mathf.Abs(y) <= 16f && Mathf.Abs(x) + Mathf.Abs(y) <= 24f, 0.8f);
        Shape(p, (x, y) => Mathf.Abs(x) <= 12f && Mathf.Abs(y) <= 12f && Mathf.Abs(x) + Mathf.Abs(y) <= 18f, 0.62f);
        Shape(p, (x, y) => Mathf.Abs(x) <= 9f && Mathf.Abs(y) <= 1.5f, 1f);
        p.Outline(0.3f);
        p.Save("BossRam");

        // Gözcü: dış halka, badem göz, koyu iris, parlak bebek
        p = new Px(48, 48);
        p.Ring(C, C, 23f, 3f, 0.7f);
        for (int k = 0; k < 4; k++)
        {
            float a = k * 90f * Mathf.Deg2Rad;
            p.Disc(C + Mathf.Cos(a) * 21.5f, C + Mathf.Sin(a) * 21.5f, 2.5f, 0.9f);
        }
        Shape(p, (x, y) => (x / 18f) * (x / 18f) + (y / 10.5f) * (y / 10.5f) <= 1f, 0.9f);
        p.Disc(C, C, 8f, 0.45f);
        p.Disc(C, C, 4f, 1f);
        p.Outline(0.3f);
        p.Save("BossWatcher");

        // Kovan: altıgen gövde, içinde yedi petek gözü
        p = new Px(48, 48);
        Shape(p, (x, y) => Hex(x, y, 23f), 0.75f);
        for (int k = -1; k < 6; k++)
        {
            float cx = 0f, cy = 0f;
            if (k >= 0)
            {
                float a = (30f + k * 60f) * Mathf.Deg2Rad;
                cx = Mathf.Cos(a) * 11f;
                cy = Mathf.Sin(a) * 11f;
            }
            Shape(p, (x, y) => Hex(x - cx, y - cy, 5f), 0.4f);
            p.Set(Mathf.FloorToInt(C + cx), Mathf.FloorToInt(C + cy), 1f);
        }
        p.Outline(0.3f);
        p.Save("BossHive");

        // Spor: tümsekli yumru, koyu benekler ve parlak tepecikler
        p = new Px(48, 48);
        p.Disc(C, C, 16f, 0.7f);
        for (int k = 0; k < 6; k++)
        {
            float a = (k * 60f + 15f) * Mathf.Deg2Rad;
            p.Disc(C + Mathf.Cos(a) * 15f, C + Mathf.Sin(a) * 15f, 7f + (k % 2), 0.7f);
        }
        float[,] spots = { { -6, 5, 3.5f }, { 7, 8, 2.5f }, { 4, -7, 3f }, { -9, -6, 2f }, { 13, -2, 2f }, { -2, -1, 2.5f } };
        for (int i = 0; i < spots.GetLength(0); i++) p.Disc(C + spots[i, 0], C + spots[i, 1], spots[i, 2], 0.42f);
        p.Disc(C - 3f, C + 11f, 1.6f, 1f);
        p.Disc(C + 10f, C + 4f, 1.4f, 1f);
        p.Outline(0.3f);
        p.Save("BossSpore");
    }

    // Çekirdek: 48x48 (3 tile) daire, içinde dönen baklava, etrafında dönen halka, renkli ışık.
    // Kütlesi büyük: oyuncu itemez, duvar ve sütunlar onu durdurur.
    static FinalBoss CreateFinalBoss()
    {
        var data = EnsureEnemyData<EnemyData>("FinalBoss", d => { Stats(d, 0, 1.5f, 3, 0); d.maxHealth = 6000f; }); // aşama başına 6000 can (normal düşman ölçeği uygulanmaz), temas 36 can

        var go = new GameObject("Cekirdek");
        go.layer = LayerMask.NameToLayer("Enemy");
        go.transform.localScale = new Vector3(3f, 3f, 1f);

        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = LoadSprite("Circle");
        sr.sortingOrder = 5;
        sr.sharedMaterial = UnlitMaterial;

        var rb = go.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Dynamic;
        rb.gravityScale = 0f;
        rb.mass = 1000f;
        rb.constraints = RigidbodyConstraints2D.FreezeRotation;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        rb.collisionDetectionMode = CollisionDetectionMode2D.Continuous;

        var col = go.AddComponent<CircleCollider2D>();
        col.radius = 0.45f;

        var core = new GameObject("Core");
        core.transform.SetParent(go.transform, false);
        core.transform.localScale = Vector3.one * 0.45f;
        var csr = core.AddComponent<SpriteRenderer>();
        csr.sprite = LoadSprite("Diamond");
        csr.color = new Color(1f, 1f, 1f, 0.85f);
        csr.sortingOrder = 6;
        csr.sharedMaterial = UnlitMaterial;

        var ring = new GameObject("Ring");
        ring.transform.SetParent(go.transform, false);
        ring.transform.localScale = Vector3.one * 1.35f;
        var rsr = ring.AddComponent<SpriteRenderer>();
        rsr.sprite = LoadSprite("ThinRing");
        rsr.sortingOrder = 4;
        rsr.sharedMaterial = UnlitMaterial;

        var glow = AddPointLight(go, Color.white, 2.5f, 1.2f, 0.4f); // ölçek 3: gerçek yarıçap 7,5 birim

        var boss = go.AddComponent<FinalBoss>();
        SetRefs(boss, ("data", data), ("ring", rsr), ("core", core.transform), ("glow", glow));
        // Aseprite çizimi (0.76: taçlı, boynuzlu virüs): içteki baklava ve çevredeki halka gizlenir
        if (AddBossArt(go, "BossCekirdek", 2, 2, 3, 48f)) csr.enabled = rsr.enabled = false;
        return boss;
    }
}
