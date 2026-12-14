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

        // Köşelere yakın dört küçük sütun (2x2), siper olur
        var pillars = new[]
        {
            new RectInt(-13, 4, 2, 2), new RectInt(11, 4, 2, 2),
            new RectInt(-13, -6, 2, 2), new RectInt(11, -6, 2, 2),
        };
        var bossWalls = CreateTileRoom(tiles, BossW, BossH, pillars);
        var neon = bossWalls.transform.parent.gameObject.AddComponent<WallNeon>();
        SetRefs(neon, ("walls", bossWalls), ("edgeSprite", LoadSprite("Square")), ("edgeMaterial", UnlitMaterial));
        var nso = new SerializedObject(neon);
        nso.FindProperty("outer").rectIntValue = new RectInt(-BossW / 2, -BossH / 2, BossW, BossH);
        var bp = nso.FindProperty("blocks");
        bp.arraySize = pillars.Length;
        for (int i = 0; i < pillars.Length; i++) bp.GetArrayElementAtIndex(i).rectIntValue = pillars[i];
        nso.ApplyModifiedPropertiesWithoutUndo();

        // Ortak efektler (mayın, uyarı çizgileri, patlama)
        SetRefs(new GameObject("ArenaFx").AddComponent<ArenaFx>(), ("explosionPrefab", explosion), ("particlesPrefab", particles),
            ("squareSprite", LoadSprite("Square")), ("ringSprite", LoadSprite("ThinRing")), ("circleSprite", LoadSprite("Circle")),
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

        FinalBoss boss = CreateFinalBoss();

        // Arayüz: oyuncu HUD'u (orb sayaçları yok), boss can barı, duraklatma, bitiş ekranı
        var canvas = CreateCanvas();
        var hud = CreateLayer(canvas, "HUD").gameObject.AddComponent<ArenaHud>();
        SetRefs(hud, ("player", player.GetComponent<PlayerHealth>()), ("weapons", player.GetComponent<WeaponController>()),
            ("heartSprite", LoadSprite("Heart")), ("orbSprite", GameSprite("IconOrb")), ("shieldSprite", GameSprite("IconShield")), ("dashDisc", GameSprite("DashDisc")), ("dashIcon", GameSprite("IconDash")), ("dashRing", GameSprite("DashRing")),
            ("cardSprite", LoadSprite("Card")), ("arrowSprite", LoadSprite("Arrow")));
        var hso = new SerializedObject(hud);
        hso.FindProperty("viewHalfSize").vector2Value = ArenaViewHalf;
        hso.ApplyModifiedPropertiesWithoutUndo();
        CreateLayer(canvas, "BossBar").gameObject.AddComponent<BossHud>();
        CreateLayer(canvas, "Pause").gameObject.AddComponent<PauseMenu>();
        var end = CreateLayer(canvas, "End").gameObject.AddComponent<EndScreen>();
        SetRefs(end, ("player", player.GetComponent<PlayerController>()), ("weapons", player.GetComponent<WeaponController>()));

        var arena = new GameObject("BossArena").AddComponent<BossArena>();
        SetRefs(arena, ("boss", boss), ("player", player.GetComponent<PlayerHealth>()), ("runnerPrefab", runnerPrefab),
            ("hud", hud), ("endScreen", end));
        var aso = new SerializedObject(arena);
        aso.FindProperty("arenaHalfSize").vector2Value = new Vector2(BossW / 2f, BossH / 2f);
        aso.ApplyModifiedPropertiesWithoutUndo();

        CreateAudioManager();

        EnsureFolder(SceneDir);
        string scenePath = SceneDir + "/Boss.unity";
        EditorSceneManager.SaveScene(scene, scenePath);
        AddSceneToBuild(scenePath);
        AssetDatabase.SaveAssets();

        Debug.Log("[PrototypeBuilder] Boss kuruldu: " + scenePath);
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
        return boss;
    }
}
