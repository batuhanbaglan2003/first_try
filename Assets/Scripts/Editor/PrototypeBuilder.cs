using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

// Oyunun sahnelerini ve prefab'larını koddan kurar. Görsel kısım BuilderArt.cs, arayüz BuilderUi.cs.
// Menü: Dört Tüp > ...
// DİKKAT: Tekrar çalıştırınca ilgili sahne ve prefab'ların üzerine yazar.
public static partial class PrototypeBuilder
{
    // GDD 14.2 paleti
    static readonly Color Background = Hex("#0B0B12");
    static readonly Color Floor = Hex("#1C2033");
    static readonly Color WallTop = Hex("#3A3F5C");
    static readonly Color White = Hex("#F2F2F2");

    // GDD 17.3 katmanları (6. sıradan itibaren, ilk 6 Unity'nin)
    static readonly string[] Layers = { "Player", "Enemy", "PlayerBullet", "EnemyBullet", "Orb", "Wall", "Pit" };

    const string PlaceholderDir = "Assets/Art/Placeholder";
    const string PrefabDir = "Assets/Prefabs";
    const string SceneDir = "Assets/Scenes";
    const string InputAssetPath = "Assets/Settings/InputSystem_Actions.inputactions";

    // Arena: iç alan 36x20, çevresinde 1 tile duvar (GDD 9.1)
    const float ArenaW = 64f, ArenaH = 40f;
    // Arenada ekranda görünen alan: 480x270 piksel = 30 x 16,875 birim (GDD 9.1; 0.29'da 320x180'e yaklaşmıştı, 0.31'de geri döndü)
    const int ArenaViewW = 480, ArenaViewH = 270;
    static readonly Vector2 ArenaViewHalf = new Vector2(ArenaViewW / 32f, ArenaViewH / 32f);

    // Arena içindeki duvar blokları (tile, sol alt köşe + boyut). Orta alan boş: oyuncu orada başlar.

    // Hub: iç alan 16x10 (GDD 12)
    const float HubW = 26f, HubH = 16f; // GDD 12: oda ekrandan büyük, kamera oyuncuyu izler

    const string DataDir = "Assets/Data/Weapons";

    [MenuItem("Dört Tüp/Hepsini kur", priority = 0)]
    public static void BuildAll()
    {
        EnsurePixelFont();
        BuildArena();
        BuildHub();
        BuildBoss();
        // Kurulumdan sonra editörde oda açık kalsın (Play de odadan başlar, DevTools)
        UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/Scenes/Hub.unity");
    }

    [MenuItem("Dört Tüp/Arena'yı kur", priority = 20)]
    public static void BuildArena()
    {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;

        // Önce yeni sahne açılır. Sahne değişimi bellekteki prefab referanslarını
        // geçersiz bırakabildiği için prefab'lar bundan sonra kurulur.
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

        EnsureLayers();
        ConfigurePhysics();
        EnsurePlaceholderSprites();
        EnsureUiSprites();
        TileSet tiles = EnsureTiles();
        WeaponData[] weapons = EnsureWeapons();
        AssignHeldSprites(weapons); // Aseprite'taki silah çizimleri (GDD 14.5)
        UpgradeData upgrades = EnsureUpgrades(weapons);
        GenerateSprites(); // orb, mermi, efekt ve ikon çizimleri (silah verisine mermi sprite'ı da yazar)
        Bullet bulletPrefab = BuildBulletPrefab();
        GameObject playerPrefab = BuildPlayerPrefab(weapons[0], bulletPrefab, upgrades);
        Bullet enemyBulletPrefab = BuildEnemyBulletPrefab();

        // Düşmanlar (GDD 8). Aseprite çizimi varsa o (GDD 14.5), yoksa yer tutucu: Koşucu daire, Nişancı üçgen, Patlayan halka, Atılan baklava.
        var runnerData = EnsureEnemyData<EnemyData>("Runner", d => Stats(d, 20, 2.5f, 1, 1));
        var shooterData = EnsureEnemyData<ShooterData>("Shooter", d =>
        {
            Stats(d, 25, 1.5f, 0, 2);
            d.keepDistance = 7f; d.fireInterval = 2.2f; d.burstCount = 3; d.burstGap = 0.15f;
            d.warnTime = 0.3f; d.bulletSpeed = 8f; d.bulletDamage = 1; d.leadTime = 0.35f;
        });
        var exploderData = EnsureEnemyData<ExploderData>("Exploder", d => Stats(d, 15, 3f, 0, 1));
        var dasherData = EnsureEnemyData<DasherData>("Dasher", d =>
        {
            Stats(d, 30, 2f, 1, 2);
            d.approachDistance = 9f; d.waitTime = 0.8f; d.warnTime = 0.5f; d.dashTime = 0.55f; d.dashSpeed = 20f; // 11 birim
        });
        Enemy runnerPrefab = BuildEnemyPrefab<Runner>("Runner", "Circle", runnerData, art: ("Runner", 4, 0.12f, 0), radius: R24, dirs: 3);
        Enemy shooterPrefab = BuildEnemyPrefab<Shooter>("Shooter", "Triangle", shooterData, art: ("Shooter", 2, 0.4f, 1), radius: R24, gun: true);
        Enemy exploderPrefab = BuildEnemyPrefab<Exploder>("Exploder", "Ring", exploderData, art: ("Exploder", 4, 0.1f, 3), radius: R24, dirs: 3);
        Enemy dasherPrefab = BuildEnemyPrefab<Dasher>("Dasher", "Diamond", dasherData, art: ("Dasher", 2, 0.4f, 1), radius: R24, rotate: true);

        // Yeni düşmanlar (GDD 8). Şekiller yer tutucu; ekip çizecek.
        // Küçük koşucu Koşucu'nun çizimini taşır: orb'larla karışmasın (GDD 0.28)
        Enemy minionPrefab = BuildEnemyPrefab<Runner>("Minion", "Circle", EnsureEnemyData<EnemyData>("Minion", d => Stats(d, 8, 3.5f, 1, 0)), art: ("Minion", 4, 0.06f, 0), radius: 0.32f, dirs: 3);
        Enemy splitterPrefab = BuildEnemyPrefab<Splitter>("Splitter", "Square", EnsureEnemyData<EnemyData>("Splitter", d => Stats(d, 30, 2f, 1, 1)), art: ("Splitter", 4, 0.125f, 0), radius: R24, dirs: 3);
        Enemy swarmPrefab = BuildEnemyPrefab<Swarm>("Swarm", "Circle", EnsureEnemyData<EnemyData>("Swarm", d => { Stats(d, 5, 4f, 1, 1); d.orbChance = 0.34f; }), art: ("Swarm", 2, 0.08f, 0), radius: 0.28f);
        Enemy shielderPrefab = BuildEnemyPrefab<Shielder>("Shielder", "Square", EnsureEnemyData<EnemyData>("Shielder", d => Stats(d, 40, 1.5f, 1, 3)), art: ("Shielder", 4, 0.15f, 0), radius: R32, dirs: 3);
        Enemy summonerPrefab = BuildEnemyPrefab<Summoner>("Summoner", "Diamond", EnsureEnemyData<EnemyData>("Summoner", d => Stats(d, 35, 1f, 0, 3)), art: ("Summoner", 2, 0.4f, 2), radius: R24, dirs: 3);
        Enemy chameleonPrefab = BuildEnemyPrefab<Chameleon>("Chameleon", "Circle", EnsureEnemyData<EnemyData>("Chameleon", d => Stats(d, 30, 2f, 1, 2)), art: ("Chameleon", 4, 0.1f, 0), radius: R24, dirs: 3);
        Enemy orbiterPrefab = BuildEnemyPrefab<Orbiter>("Orbiter", "Triangle", EnsureEnemyData<EnemyData>("Orbiter", d => Stats(d, 25, 3f, 0, 2)), art: ("Orbiter", 2, 0.25f, 0), radius: R24, gun: true);
        Enemy prismPrefab = BuildEnemyPrefab<Prism>("Prism", "Diamond", EnsureEnemyData<EnemyData>("Prism", d => Stats(d, 60, 1.2f, 1, 4)), art: ("Prism", 4, 0.15f, 0), radius: R32, dirs: 3);
        Enemy wardenPrefab = BuildEnemyPrefab<ColorWarden>("ColorWarden", "Ring", EnsureEnemyData<EnemyData>("ColorWarden", d => Stats(d, 40, 1f, 0, 3)), art: ("ColorWarden", 4, 0.15f, 0), radius: R32, dirs: 3);
        Enemy minerPrefab = BuildEnemyPrefab<Miner>("Miner", "Square", EnsureEnemyData<EnemyData>("Miner", d => Stats(d, 30, 2f, 1, 2)), art: ("Miner", 4, 0.125f, 0), radius: R24, dirs: 3);
        Enemy blinkerPrefab = BuildEnemyPrefab<Blinker>("Blinker", "Triangle", EnsureEnemyData<EnemyData>("Blinker", d => Stats(d, 25, 1f, 1, 2)), art: ("Blinker", 2, 0.4f, 3), radius: R24, dirs: 3);

        // Patlama efekti (yer tutucu): kısa süre görünen yarı saydam daire
        var fxGo = new GameObject("ExplosionFx");
        var fxSr = fxGo.AddComponent<SpriteRenderer>();
        fxSr.sprite = GameSprite("Explosion_0"); // 32 PPU: 1 birim, kod yarıçapa göre büyütür
        fxSr.sortingOrder = 12;
        fxSr.sharedMaterial = UnlitMaterial;
        var fxAnim = fxGo.AddComponent<SpriteFlipbook>();
        SetSprites(fxAnim, "frames", GameSprites("Explosion", 5));
        var fxSo = new SerializedObject(fxAnim);
        fxSo.FindProperty("fps").floatValue = 30f; // 0,15 sn'de 5 kare
        fxSo.FindProperty("loop").boolValue = false;
        fxSo.ApplyModifiedPropertiesWithoutUndo();
        var fxPrefab = SavePrefab(fxGo, "ExplosionFx").GetComponent<SpriteRenderer>();
        var particles = BuildExplosionParticles();
        SetRefs(exploderPrefab.GetComponent<Exploder>(), ("explosionFxPrefab", fxPrefab), ("particlesPrefab", particles));
        PrefabUtility.SavePrefabAsset(exploderPrefab.gameObject);
        // Ortak efektler (düşman mayını, şimşek çizgisi, ışınlanma işareti, kalkan halkası)
        var pickups = AsepriteLayer("Pickups", "Body", 2, new Vector2(0.5f, 0.5f));
        var arenaFx = new GameObject("ArenaFx").AddComponent<ArenaFx>();
        BindShieldArt(arenaFx); // 0.67: kalkan çizimleri
        SetRefs(arenaFx, ("explosionPrefab", fxPrefab), ("particlesPrefab", particles),
            ("squareSprite", LoadSprite("Square")), ("ringSprite", LoadSprite("ThinRing")), ("shardSprite", ShardSprite()), ("circleSprite", LoadSprite("Circle")),
            ("auraSprite", LoadSprite("AuraRing")), ("mineSprite", GameSprite("Mine")),
            ("healthPackSprite", pickups != null ? pickups[0] : null), ("shieldPackSprite", pickups != null && pickups.Length > 1 ? pickups[1] : null));
        // Bomba Atar da aynı patlama görüntüsünü kullanır
        SetRefs(playerPrefab.GetComponent<WeaponController>(), ("explosionFxPrefab", fxPrefab), ("explosionParticles", particles));
        PrefabUtility.SavePrefabAsset(playerPrefab);
        SpawnRift riftPrefab = BuildSpawnRiftPrefab();
        ExitPortal exitPrefab = BuildExitPortalPrefab();
        Orb orbPrefab = BuildOrbPrefab();

        // Arena 64x40 tile, kamera oyuncuyu takip eder (GDD 9.1)
        var camGo = CreatePixelCamera(ArenaViewW, ArenaViewH);
        CreateGlobalLight(0.35f);
        // Engeller tur başında rastgele düzenden yazılır (GDD 9.1)
        var arenaWalls = CreateTileRoom(tiles, (int)ArenaW, (int)ArenaH);
        var pitMap = CreatePitMap(arenaWalls.transform.parent);
        SetRefs(arenaWalls.transform.parent.gameObject.AddComponent<ArenaLayout>(),
            ("walls", arenaWalls), ("frontTile", tiles.northWall), ("topTile", tiles.northTop),
            ("pits", pitMap), ("pitTile", tiles.northTop),
            ("edgeSprite", LoadSprite("Square")), ("edgeMaterial", UnlitMaterial));
        arenaWalls.transform.parent.gameObject.AddComponent<ArenaPieces>(); // harita parçaları (GDD 9.1)
        BindMapTiles(arenaWalls.transform.parent.gameObject);
        SetArenaArt(arenaWalls.transform.parent.GetComponent<ArenaLayout>(), arenaWalls.transform.parent.Find("Floor").GetComponent<UnityEngine.Tilemaps.Tilemap>(), (int)ArenaW, (int)ArenaH);

        // Oyuncu ortada
        var player = (GameObject)PrefabUtility.InstantiatePrefab(playerPrefab);
        player.transform.position = Vector3.zero;
        SetRefs(arenaWalls.transform.parent.GetComponent<ArenaLayout>(), ("player", player.transform));

        // Kamera takibi: takip eden kök, sarsılan çocuk kamera
        var rig = new GameObject("CameraRig");
        rig.transform.position = new Vector3(0, 0, -10);
        camGo.transform.SetParent(rig.transform, false);
        camGo.transform.localPosition = Vector3.zero;
        SetRefs(rig.AddComponent<CameraFollow>(), ("target", player.transform), ("cam", camGo.GetComponent<Camera>()));
        var fso = new SerializedObject(rig.GetComponent<CameraFollow>());
        fso.FindProperty("boundsHalfSize").vector2Value = new Vector2(ArenaW / 2f + 1f, ArenaH / 2f + 1f);
        fso.FindProperty("viewHalfSize").vector2Value = ArenaViewHalf;
        fso.ApplyModifiedPropertiesWithoutUndo();

        // Düşman çıkarıcı
        var spawnerGo = new GameObject("WaveSpawner");
        var spawner = spawnerGo.AddComponent<WaveSpawner>();
        var sso = new SerializedObject(spawner);
        // İlk raundlar (GDD 8). Koşucu ilk eleman olmalı.
        var entries = sso.FindProperty("enemies");
        var waves = new (Enemy prefab, int start)[]
        {
            (runnerPrefab, 1), (shooterPrefab, 2), (exploderPrefab, 3), (dasherPrefab, 4),
            (splitterPrefab, 6), (swarmPrefab, 7), (shielderPrefab, 8), (summonerPrefab, 10), (chameleonPrefab, 11),
            (orbiterPrefab, 12), (prismPrefab, 13), (wardenPrefab, 14), (minerPrefab, 16), (blinkerPrefab, 17),
        };
        entries.arraySize = waves.Length;
        for (int i = 0; i < waves.Length; i++)
        {
            var e = entries.GetArrayElementAtIndex(i);
            e.FindPropertyRelative("prefab").objectReferenceValue = waves[i].prefab;
            e.FindPropertyRelative("firstRound").intValue = waves[i].start;
            bool swarm = waves[i].prefab == swarmPrefab;
            e.FindPropertyRelative("groupMin").intValue = swarm ? 6 : 1;
            e.FindPropertyRelative("groupMax").intValue = swarm ? 8 : 1;
            // İlk dördü ve Kalkanlı, Çağıran, Prizma (GDD 9.4) Bekçi olabilir
            var gp = waves[i].prefab;
            e.FindPropertyRelative("canBeGuardian").boolValue = i < 4 || gp == shielderPrefab || gp == summonerPrefab || gp == prismPrefab;
        }
        sso.FindProperty("minionPrefab").objectReferenceValue = minionPrefab;
        sso.FindProperty("miniBossPrefab").objectReferenceValue = BuildMiniBossPrefab();
        sso.FindProperty("riftPrefab").objectReferenceValue = riftPrefab;
        sso.FindProperty("player").objectReferenceValue = player.transform;
        sso.FindProperty("arenaHalfSize").vector2Value = new Vector2(ArenaW / 2f, ArenaH / 2f);
        sso.FindProperty("viewHalfSize").vector2Value = ArenaViewHalf;
        sso.ApplyModifiedPropertiesWithoutUndo();

        // Düşman mermileri havuzu
        var ebp = new GameObject("EnemyBullets").AddComponent<EnemyBulletPool>();
        var eso = new SerializedObject(ebp);
        eso.FindProperty("bulletPrefab").objectReferenceValue = enemyBulletPrefab;
        eso.ApplyModifiedPropertiesWithoutUndo();

        // Tur takibi ve orb düşürme
        var runGo = new GameObject("Run");
        var tracker = runGo.AddComponent<RunTracker>();
        var orbSpawner = runGo.AddComponent<OrbSpawner>();
        var oso = new SerializedObject(orbSpawner);
        oso.FindProperty("orbPrefab").objectReferenceValue = orbPrefab;
        oso.FindProperty("player").objectReferenceValue = player.transform;
        oso.FindProperty("tracker").objectReferenceValue = tracker;
        oso.FindProperty("flashPrefab").objectReferenceValue = BuildOrbFlashPrefab();
        oso.ApplyModifiedPropertiesWithoutUndo();
        var tso = new SerializedObject(tracker);
        tso.FindProperty("player").objectReferenceValue = player.GetComponent<PlayerHealth>();
        tso.ApplyModifiedPropertiesWithoutUndo();

        // Çıkış kapısı (GDD 9.5) ve raund düzeni (GDD 9.2)
        var exit = (GameObject)PrefabUtility.InstantiatePrefab(exitPrefab.gameObject);
        var schedule = runGo.AddComponent<ExitSchedule>();
        SetRefs(schedule, ("portal", exit.GetComponent<ExitPortal>()), ("tracker", tracker), ("player", player.transform));
        var xso = new SerializedObject(schedule);
        xso.FindProperty("arenaHalfSize").vector2Value = new Vector2(ArenaW / 2f, ArenaH / 2f);
        xso.ApplyModifiedPropertiesWithoutUndo();
        var rounds = runGo.AddComponent<RoundManager>();
        SetRefs(rounds, ("spawner", spawner), ("exit", schedule), ("tracker", tracker), ("orbs", orbSpawner));

        // Arayüz: HUD ve duraklatma menüsü (GDD 13)
        var canvas = CreateCanvas();
        var hud = CreateLayer(canvas, "HUD").gameObject.AddComponent<ArenaHud>();
        SetRefs(hud, ("player", player.GetComponent<PlayerHealth>()), ("tracker", tracker),
            ("weapons", player.GetComponent<WeaponController>()), ("rounds", rounds), ("spawner", spawner),
            ("orbSprite", GameSprite("IconOrb")),  ("dashDisc", GameSprite("DashDisc")), ("dashIcon", UpgradeIconSprites()?[3] ?? GameSprite("IconDash")), ("dashRing", GameSprite("DashRing")),
            ("cardSprite", LoadSprite("Card")), ("arrowSprite", LoadSprite("Arrow")));
        SetSprites(hud, "orbIcons", OrbIconSprites());
        SetHealthHudSprites(hud);
        var hso = new SerializedObject(hud);
        hso.FindProperty("viewHalfSize").vector2Value = ArenaViewHalf;
        hso.ApplyModifiedPropertiesWithoutUndo();
        CreateLayer(canvas, "Pause").gameObject.AddComponent<PauseMenu>();
        CreateAudioManager();

        EnsureFolder(SceneDir);
        string scenePath = SceneDir + "/Arena.unity";
        EditorSceneManager.SaveScene(scene, scenePath);
        AddSceneToBuild(scenePath);
        AssetDatabase.SaveAssets();

        Debug.Log("[PrototypeBuilder] Arena kuruldu: " + scenePath);
    }

    [MenuItem("Dört Tüp/Hub'ı kur", priority = 21)]
    public static void BuildHub()
    {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;

        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

        // Hub kendi prefab üretmez, Arena'nın kurduklarını kullanır.
        var playerPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabDir + "/Player.prefab");
        if (playerPrefab == null)
        {
            Debug.LogError("[PrototypeBuilder] Önce Arena'yı kur: Player prefab'ı yok.");
            return;
        }

        // 384x216 referansla yakın kamera (1920x1080'de tam 5 kat); oda bundan büyük, kamera oyuncuyu izler
        TileSet tiles = EnsureTiles();
        GenerateHubArt();
        var camGo = CreatePixelCamera(384, 216);
        CreateGlobalLight(0.45f);
        CreateTileRoom(tiles, (int)HubW, (int)HubH);

        // Üst duvar boyunca 4 tüp (GDD 12)
        float tubeY = HubH / 2f - 1.5f;   // 16x48 piksel tüp, üst duvara yaslı
        float[] xs = { -4.5f, -1.5f, 1.5f, 4.5f };
        // Arayüz önce kurulur: tüp yazıları onun bir katmanına konur
        var canvas = CreateCanvas();
        var worldLabels = CreateLayer(canvas, "WorldLabels");

        var tubes = new GameObject("Tubes");
        var tubeComps = new Tube[4];
        for (int i = 0; i < 4; i++)
        {
            var color = (EnemyColor)i;
            tubeComps[i] = CreateTube(tubes.transform, color, new Vector2(xs[i], tubeY), worldLabels);
            CreateArt("PowerPanel_" + color, "HubPowerPanel", new Vector2(xs[i], tubeY + 0.25f), -1).transform.SetParent(tubes.transform, true);
        }

        // Kablolar: her tüpten boss kapısının kendi ışığına; portal platformunun etrafından dolaşır
        float bottom = tubeY - 1.5f, doorTop = -HubH / 2f + 0.3f;
        CreateCable(tubeComps[0], new[] { new Vector2(-4.5f, bottom), new Vector2(-4.5f, -6.4f), new Vector2(-0.9f, -6.4f), new Vector2(-0.9f, doorTop) });
        CreateCable(tubeComps[1], new[] { new Vector2(-1.5f, bottom), new Vector2(-1.5f, 3.4f), new Vector2(-3.9f, 3.4f), new Vector2(-3.9f, -5.8f), new Vector2(-0.3f, -5.8f), new Vector2(-0.3f, doorTop) });
        CreateCable(tubeComps[2], new[] { new Vector2(1.5f, bottom), new Vector2(1.5f, 3.4f), new Vector2(3.9f, 3.4f), new Vector2(3.9f, -5.8f), new Vector2(0.3f, -5.8f), new Vector2(0.3f, doorTop) });
        CreateCable(tubeComps[3], new[] { new Vector2(4.5f, bottom), new Vector2(4.5f, -6.4f), new Vector2(0.9f, -6.4f), new Vector2(0.9f, doorTop) });

        // Solda atölye: silah ve gelişim tezgâhı; sağda arcade dolabı ve altında çıkış masası;
        // ortada platformun üstünde portal (GDD 12)
        var table = CreateArt("WeaponStand", "HubWeaponBench", new Vector2(-9f, 2.5f), 0);
        var upgradeStand = CreateArt("UpgradeStand", "HubUpgradeBench", new Vector2(-9f, -1.5f), 0);
        var exitDesk = CreateArt("ExitDesk", "HubExitDesk", new Vector2(9f, -2.5f), 0);
        // Arcade dolabı: final boss yenilene kadar kilitli (GDD 11.3)
        Vector2 arcadePos = new Vector2(9f, 2.2f);
        var arcade = CreateArt("ArcadeTable", "HubArcade", arcadePos, 0);
        // Arka (alt) duvarın ortasında boss kapısı ve 4 renk ışığı (GDD 11.1)
        var bossDoor = CreateBossDoor(new Vector2(0f, -HubH / 2f - 0.5f));
        CreateArt("PortalPad", "HubPortalPad", new Vector2(0f, -0.35f), -2);
        var portal = CreateBox("Portal", new Vector2(0f, -0.2f), new Vector2(2f, 2f), Hex("#8A6BD1"), 0);
        portal.GetComponent<SpriteRenderer>().sprite = LoadSprite("Circle");
        AddPointLight(portal, Hex("#8A6BD1"), 2.5f, 1.2f); // ışık çocuk nesnede, ölçek 2: yarıçap 5 birim değil

        // Oyuncu portalın önünde. Odada ateş edilmez, can gösterilmez.
        var player = (GameObject)PrefabUtility.InstantiatePrefab(playerPrefab);
        player.transform.position = new Vector3(0f, -4.6f, 0f);

        var rig = new GameObject("CameraRig");
        rig.transform.position = new Vector3(0, 0, -10);
        camGo.transform.SetParent(rig.transform, false);
        camGo.transform.localPosition = Vector3.zero;
        SetRefs(rig.AddComponent<CameraFollow>(), ("target", player.transform), ("cam", camGo.GetComponent<Camera>()));
        var fso = new SerializedObject(rig.GetComponent<CameraFollow>());
        fso.FindProperty("boundsHalfSize").vector2Value = new Vector2(HubW / 2f + 1f, HubH / 2f + 1f);
        fso.FindProperty("viewHalfSize").vector2Value = new Vector2(384f / 32f, 216f / 32f);
        fso.FindProperty("lookAhead").floatValue = 0f; // odada fareye kayma yok
        fso.ApplyModifiedPropertiesWithoutUndo();
        player.GetComponent<WeaponController>().enabled = false;
        player.GetComponent<PlayerHealth>().enabled = false;
        player.transform.Find("GunPivot").gameObject.SetActive(false);

        var input = AssetDatabase.LoadAssetAtPath<InputActionAsset>(InputAssetPath);

        // Portal: E ile Arena'ya geçiş
        var portalComp = portal.AddComponent<Portal>();
        SetRefs(portalComp, ("inputActions", input), ("player", player.transform), ("prompt", CreatePrompt(portal, 1.6f)));

        // Arayüz: XP ve tur özeti yazısı, silah ağacı ekranı, duraklatma menüsü
        var hubHud = CreateLayer(canvas, "HUD").gameObject.AddComponent<HubHud>();
        SetRefs(hubHud, ("orbIcon", GameSprite("IconOrb")), ("portal", portal.transform));
        SetSprites(hubHud, "orbIcons", OrbIconSprites());
        var treeUI = CreateLayer(canvas, "WeaponTree").gameObject.AddComponent<WeaponTreeUI>();
        SetRefs(treeUI, ("upgrades", AssetDatabase.LoadAssetAtPath<UpgradeData>("Assets/Data/Upgrades.asset")),
            ("player", player.GetComponent<PlayerController>()), ("orbIcon", GameSprite("IconOrb")), ("cardSprite", LoadSprite("Card")));
        var upgradeUI = CreateLayer(canvas, "UpgradeStand").gameObject.AddComponent<UpgradeStandUI>();
        SetRefs(upgradeUI, ("upgrades", AssetDatabase.LoadAssetAtPath<UpgradeData>("Assets/Data/Upgrades.asset")),
            ("player", player.GetComponent<PlayerController>()), ("orbIcon", GameSprite("IconOrb")));
        SetSprites(upgradeUI, "rowIcons", UpgradeIconSprites() ?? new[] { HudSprite("HudHeart", 0, 1) ?? LoadSprite("Heart"), GameSprite("IconSpeed"), GameSprite("IconMagnet"), GameSprite("IconDash"), HudSprite("HudShield", 0, 2) ?? GameSprite("IconShield") });
        SetSprites(upgradeUI, "orbIcons", OrbIconSprites());
        SetSprites(treeUI, "orbIcons", OrbIconSprites());
        var pause = CreateLayer(canvas, "Pause").gameObject.AddComponent<PauseMenu>();
        SetRefs(pause, ("treeUI", treeUI), ("upgradeUI", upgradeUI));
        var exitScreen = CreateLayer(canvas, "Exit").gameObject.AddComponent<ExitScreen>();
        SetRefs(exitScreen, ("player", player.GetComponent<PlayerController>()));

        // Çıkış masası (E: kaydet ve çık) ve boss kapısı
        // Dolabın ekranı ve kilit: sprite'taki ekran çerçevesinin içine
        var arcadeScreen = CreateBox("ArcadeScreen", arcadePos + new Vector2(0f, 0.1875f), new Vector2(0.75f, 0.625f), Hex("#2A2E40"), 1);
        var arcadeLock = CreateBox("ArcadeLock", arcadePos + new Vector2(0f, 0.1875f), new Vector2(0.375f, 0.375f), Hex("#B5B9CC"), 2);
        arcadeLock.GetComponent<SpriteRenderer>().sprite = LoadSprite("Diamond");
        arcadeScreen.transform.SetParent(arcade.transform, true);
        arcadeLock.transform.SetParent(arcade.transform, true);
        SetRefs(arcade.AddComponent<ArcadeTable>(), ("inputActions", input), ("player", player.transform),
            ("prompt", CreatePrompt(arcade, 1.6f)), ("uiLayer", worldLabels), ("screen", arcadeScreen.GetComponent<SpriteRenderer>()),
            ("lockIcon", arcadeLock));
        SetRefs(exitDesk.AddComponent<ExitDesk>(), ("inputActions", input), ("player", player.transform), ("screen", exitScreen),
            ("prompt", CreatePrompt(exitDesk, 1.1f)));
        SetRefs(bossDoor, ("inputActions", input), ("player", player.transform), ("prompt", CreatePrompt(bossDoor.gameObject, 2.3f))); // kapının önünde duran oyuncunun başının üstünde

        // Gelişim standı (E ile açılır): Can, Hız, Çekim, Atılma, Kalkan
        SetRefs(upgradeStand.AddComponent<UpgradeStand>(), ("inputActions", input), ("player", player.transform), ("ui", upgradeUI),
            ("prompt", CreatePrompt(upgradeStand, 1.3f)));

        // Silah ağacı masası (E ile açılır)
        var tableComp = table.AddComponent<WeaponTable>();
        SetRefs(tableComp, ("inputActions", input), ("player", player.transform), ("treeUI", treeUI),
            ("prompt", CreatePrompt(table, 1.1f)));

        // Tur özeti: orb'lar portaldan tüplere akar (GDD 10)
        var summaryOrb = new GameObject("SummaryOrb");
        summaryOrb.transform.localScale = new Vector3(0.5f, 0.5f, 1);
        var soSr = summaryOrb.AddComponent<SpriteRenderer>();
        soSr.sprite = LoadSprite("Circle");
        soSr.sortingOrder = 25;
        soSr.sharedMaterial = UnlitMaterial;
        var summaryOrbPrefab = SavePrefab(summaryOrb, "SummaryOrb").GetComponent<SpriteRenderer>();
        var summary = new GameObject("RunSummary").AddComponent<RunSummary>();
        var sumSo = new SerializedObject(summary);
        var tubesProp = sumSo.FindProperty("tubes");
        tubesProp.arraySize = 4;
        for (int i = 0; i < 4; i++) tubesProp.GetArrayElementAtIndex(i).objectReferenceValue = tubeComps[i];
        sumSo.FindProperty("source").objectReferenceValue = portal.transform;
        sumSo.FindProperty("orbPrefab").objectReferenceValue = summaryOrbPrefab;
        sumSo.FindProperty("hud").objectReferenceValue = hubHud;
        sumSo.ApplyModifiedPropertiesWithoutUndo();

        // Tüplere elle yükleme (GDD 10): camın önünde E basılı tut
        foreach (var tube in tubeComps)
        {
            var glass = tube.transform.Find("Glass").gameObject;
            var loader = glass.AddComponent<TubeLoader>();
            SetRefs(loader, ("inputActions", input), ("player", player.transform), ("tube", tube),
                ("orbPrefab", summaryOrbPrefab), ("prompt", CreatePrompt(glass, 0f))); // işaret camın ortasında
        }

        CreateAudioManager();

        EnsureFolder(SceneDir);
        string scenePath = SceneDir + "/Hub.unity";
        EditorSceneManager.SaveScene(scene, scenePath);
        AddSceneToBuild(scenePath, first: true); // oyun odada açılır (GDD 2)
        AssetDatabase.SaveAssets();

        Debug.Log("[PrototypeBuilder] Hub kuruldu: " + scenePath);
    }

    static Tube CreateTube(Transform parent, EnemyColor color, Vector2 pos, RectTransform uiLayer)
    {
        var root = new GameObject("Tube_" + color);
        root.transform.SetParent(parent);
        root.transform.position = pos;

        var glass = CreateBox("Glass", pos, new Vector2(1f, 3f), Hex("#2A2E45"), 0);
        glass.transform.SetParent(root.transform, true);

        var fill = CreateBox("Fill", pos, new Vector2(0.6f, 0f), Color.white, 1);
        fill.transform.SetParent(root.transform, true);

        var glow = AddPointLight(root, color.ToColor(), 2.2f, 0.5f, 0.5f);

        var tube = root.AddComponent<Tube>();
        var so = new SerializedObject(tube);
        so.FindProperty("color").enumValueIndex = (int)color;
        so.FindProperty("fill").objectReferenceValue = fill.GetComponent<SpriteRenderer>();
        so.FindProperty("glow").objectReferenceValue = glow;
        so.FindProperty("uiLayer").objectReferenceValue = uiLayer;
        so.ApplyModifiedPropertiesWithoutUndo();
        return tube;
    }

    // Duvarın üstüne oturan 3x1 kapı, üstünde 4 renk ışığı (kırmızı, mavi, sarı, yeşil)
    static BossDoor CreateBossDoor(Vector2 pos)
    {
        var door = CreateBox("BossDoor", pos, new Vector2(3f, 1f), Hex("#2A2E45"), 1);
        var lights = new SpriteRenderer[4];
        for (int i = 0; i < 4; i++)
        {
            // Kapı ölçeği 3x1: çocukların yerel konum ve ölçeği buna göre
            var l = new GameObject("Light_" + (EnemyColor)i);
            l.transform.SetParent(door.transform, false);
            l.transform.localPosition = new Vector3((-0.9f + i * 0.6f) / 3f, 0.15f, 0f);
            l.transform.localScale = new Vector3(0.25f / 3f, 0.25f, 1f);
            var sr = l.AddComponent<SpriteRenderer>();
            sr.sprite = LoadSprite("Square");
            sr.sortingOrder = 2;
            sr.sharedMaterial = UnlitMaterial;
            lights[i] = sr;
        }
        var bd = door.AddComponent<BossDoor>();
        var so = new SerializedObject(bd);
        var lp = so.FindProperty("lights");
        lp.arraySize = 4;
        for (int i = 0; i < 4; i++) lp.GetArrayElementAtIndex(i).objectReferenceValue = lights[i];
        so.FindProperty("body").objectReferenceValue = door.GetComponent<SpriteRenderer>();
        so.ApplyModifiedPropertiesWithoutUndo();
        return bd;
    }

    // ---------- Prefab'lar ----------

    // GDD 6'daki 4 silah, ağaç sırasıyla.
    // Silahlar masa ve kayıt sırasıyla (GDD 6.2): Tek Atış, Üçlü (kırmızı), Sniper (mavi), Taramalı (sarı), Bomba Atar (yeşil).
    static WeaponData[] EnsureWeapons()
    {
        var single = EnsureWeapon("TekAtis", w =>
        {
            // Tepme (GDD 13.1, 0.31)
            w.gunKick = 0.2f; w.cameraKick = 0.06f; w.feel = WeaponFeel.Basic;
            w.displayName = "Tek Atış"; w.damage = 10f; w.fireInterval = 0.35f; w.bulletSpeed = 14f;
        });
        var triple = EnsureWeapon("UcluAtis", w =>
        {
            // Tepme (GDD 13.1, 0.31)
            w.gunKick = 0.22f; w.cameraKick = 0.08f;
            w.displayName = "Üçlü Atış"; w.damage = 10f; w.fireInterval = 0.4f; w.bulletSpeed = 13f; // 0.68: hasar 9 → 10 (+%15, O4)
            w.projectiles = 3; w.spreadAngle = 8f;
            w.description = "Dar yelpazede 3 mermi. Yakında üçü birden vurur.";
        });
        var sniper = EnsureWeapon("Sniper", w =>
        {
            // Tepme (GDD 13.1, 0.31)
            // 0.69: tepki sertleşti (kamera 0,35 → 0,5, sarsıntı 0,22 → 0,32, geri itme 7 → 11, donma 0,04 → 0,06, isabet donması 0,04)
            w.gunKick = 0.55f; w.cameraKick = 0.5f; w.fireShake = 0.32f; w.playerRecoil = 11f; w.fireFreeze = 0.06f; w.flashScale = 2f; w.hitStop = 0.04f; w.knockback = 2f;
            // 0.69: hasar 46 → 55, isabette hedefin en yüksek canının %30'u kadar ek hasar (ileride de öldürücü; Bekçide dörtte biri)
            w.maxHealthDamage = 0.3f;
            w.displayName = "Sniper"; w.damage = 55f; w.fireInterval = 0.9f; w.bulletSpeed = 30f; // 0.68: hasar 40 → 46 (+%15, O4); bulletSpeed yorumdan kurtarıldı (0.67: 1,2 → 0,9)
            w.maxHits = 5; w.bulletSize = new Vector2(12f, 4f); // 0.67: 3 → 5 düşman deler, iki kat kalın
            w.description = "Yavaş, öldürücü, 5 düşmandan geçer. Güçlü düşmanda da sert.";
        });
        var auto = EnsureWeapon("Taramali", w =>
        {
            // Tepme (GDD 13.1, 0.31)
            w.gunKick = 0.12f; w.cameraKick = 0.035f; w.feel = WeaponFeel.Rapid;
            w.displayName = "Taramalı"; w.damage = 6f; w.fireInterval = 0.08f; w.bulletSpeed = 16f; // 0.68: hasar 5 → 6 (+%15, O4)
            w.randomSpread = 5f;
            w.description = "Çok hızlı, zayıf mermiler.";
        });
        var bomb = EnsureWeapon("BombaAtar", w =>
        {
            // Tepme (GDD 13.1, 0.31)
            // Tok atış, patlamada şok dalgası (GDD 0.42); ekran atışta değil, patlamada titrer
            w.gunKick = 0.45f; w.cameraKick = 0.24f; w.fireShake = 0f; w.playerRecoil = 5f; w.flashScale = 1.5f; w.feel = WeaponFeel.Bomb;
            w.displayName = "Bomba Atar"; w.damage = 37f; w.fireInterval = 0.9f; w.bulletSpeed = 9f; // 0.68: hasar 32 → 37 (+%15, O4)
            w.bulletSize = new Vector2(6f, 6f); w.fuseTime = 0.8f;
            w.description = "Çarpınca ya da 0,8 sn sonra 2 birimde patlar.";
        });
        single.description = "Hep elde, mermisi sınırsız.";

        // İkinci ve üçüncü sıra silahlar (GDD 6.3)
        var shotgun = EnsureWeapon("Pompali", w =>
        {
            // Tepme (GDD 13.1, 0.31)
            // 0.69: daha oturaklı: kamera 0,25 → 0,42, silah tepmesi 0,4 → 0,55
            w.gunKick = 0.55f; w.cameraKick = 0.42f;
            w.displayName = "Pompalı"; w.damage = 10f; w.fireInterval = 0.7f; w.bulletSpeed = 16f; // 0.68: hasar 6 → 9 (O3), 0.69: 9 → 10
            w.projectiles = 9; w.spreadAngle = 3f; w.randomSpread = 2f; w.lifetime = 0.65f; w.bulletSize = new Vector2(5f, 5f); // 0.68: saçma 8 → 9, ömür 0,6 → 0,65 (O3)
            // 0.69: sarsıntı 0,18 → 0,32, geri itme 9 → 14, isabet donması 0,03 → 0,05, itme 1,3 → 1,8, atış donması 0,03; 2,5 birim içinde saçma 1,6 kat
            w.speedJitter = 0.15f; w.knockback = 1.8f; w.fireShake = 0.32f; w.playerRecoil = 14f; w.hitStop = 0.05f; w.flashScale = 2.1f; w.fireFreeze = 0.03f;
            w.closeRange = 2.5f; w.closeRangeBonus = 1.6f;
            w.description = "9 iri saçma, dar küme. Dibinden 1,6 kat sert.";
        });
        var ice = EnsureWeapon("BuzTufegi", w =>
        {
            // Tepme (GDD 13.1, 0.31)
            w.gunKick = 0.18f; w.cameraKick = 0.06f;
            w.displayName = "Buz Tüfeği"; w.damage = 13f; w.fireInterval = 0.3f; w.bulletSpeed = 15f; // 0.68: hasar 11 → 13 (+%15, O4)
            w.slowFactor = 0.5f; w.slowTime = 1.5f;
            w.icePatchRadius = 1.8f; w.icePatchTime = 3f; w.icePatchSlow = 0.4f;
            w.description = "Çarptığı yere buz bırakır: üstündeki düşmanlar 3 sn %60 yavaşlar.";
        });
        var lightning = EnsureWeapon("Simsek", w =>
        {
            // Tepme (GDD 13.1, 0.31)
            w.gunKick = 0.2f; w.cameraKick = 0.08f; w.fireShake = 0.05f; w.flashScale = 1.3f;
            w.displayName = "Şimşek"; w.damage = 13f; w.fireInterval = 0.4f; w.bulletSpeed = 20f; // 0.68: hasar 9 → 13 (O1)
            w.kind = WeaponKind.Arc; w.arcRange = 11f; w.feel = WeaponFeel.Lightning; // 0.68: arcRange 10 → 11 (O1)
            w.chainCount = 3; w.chainRange = 5f; w.bulletSize = new Vector2(8f, 2f); // 0.68: chainCount 2 → 3, chainRange 4 → 5 (O1)
            w.description = "Anında giden ark (~11 birim), 5 birimdeki 3 düşmana sıçrar.";
        });
        var mines = EnsureWeapon("MayinBirakici", w =>
        {
            // Tepme (GDD 13.1, 0.31)
            w.gunKick = 0.08f; w.feel = WeaponFeel.Mine;
            w.displayName = "Mayın Bırakıcı"; w.damage = 35f; w.fireInterval = 0.7f; w.bulletSpeed = 0f; // 0.68: hasar 30 → 35 (+%15, O4)
            w.kind = WeaponKind.Mine; w.maxMines = 6; w.lifetime = 30f; w.bulletSize = new Vector2(6f, 6f);
            // 0.69: avcı mayın (kod Bullet.cs): 3 birim içine giren düşmana zıplar, patlayınca yakındaki mayınları zincirler; patlama 1,5 → 1,8
            w.description = "Avcı mayın: yaklaşan düşmana zıplar, patlayınca yakındaki mayınları da patlatır. En fazla 6.";
        });
        var flame = EnsureWeapon("AlevPuskurtucu", w =>
        {
            // Tepme (GDD 13.1, 0.31)
            w.gunKick = 0.06f; w.cameraKick = 0.015f;
            w.displayName = "Alev Püskürtücü"; w.damage = 5f; w.fireInterval = 0.05f; w.bulletSpeed = 11f; // 0.68: hasar 4 → 5 (+%15, O4)
            w.maxHits = 3; w.lifetime = 0.545f; w.randomSpread = 12f; w.bulletSize = new Vector2(8f, 8f); w.fadeOut = true; // 0.68: randomSpread/bulletSize/fadeOut yorumdan kurtarıldı (0.67: menzil ~7,5 → ~6 birim)
            w.knockback = 0f; // yakın silah: düşmanı itmez, alevin içinde kalır (GDD 0.28)
            w.description = "Alev seli (~6 birim), 3 düşmandan geçer, itmez.";
        });
        var laser = EnsureWeapon("Lazer", w =>
        {
            w.displayName = "Lazer"; w.damage = 7f; w.fireInterval = 0.1f; w.bulletSpeed = 0f; // 0.68: hasar 6 → 7 (O2)
            w.kind = WeaponKind.Beam;
            w.description = "Basılı tut: duvara kadar ışın, değdiği her şeye vurur.";
        });
        var boomerang = EnsureWeapon("Bumerang", w =>
        {
            // Tepme (GDD 13.1, 0.31)
            w.gunKick = 0.2f; w.cameraKick = 0.08f;
            w.feel = WeaponFeel.Boomerang;
            w.displayName = "Bumerang"; w.damage = 20f; w.fireInterval = 0.55f; w.bulletSpeed = 18f; // 0.69: hasar 17 → 20, hız 16 → 18
            // 0.69: uzakta etkisizdi → uç noktada 0,5 sn asılı kalıp döner, etrafındaki düşmanlara 0,1 sn'de bir vurur; mermi 6 → 8 piksel (çizimle aynı)
            w.returnDistance = 9f; w.returnHitDamage = 1.5f; w.lifetime = 3.5f; w.bulletSize = new Vector2(8f, 8f); w.hoverTime = 0.5f;
            w.knockback = 1f; w.cameraKick = 0.1f;
            w.description = "9 birim gidip ucunda yarım saniye döner ve öğütür, sonra geri gelir. Her şeyi deler.";
        });
        var rocket = EnsureWeapon("GudumluRoket", w =>
        {
            // Tepme (GDD 13.1, 0.31)
            // Ağır atış (GDD 0.42). Hasar 15 → 30; kesin sayı dengede (Parça 4)
            w.gunKick = 0.45f; w.cameraKick = 0.26f; w.fireShake = 0.08f; w.playerRecoil = 5f; w.flashScale = 1.6f; w.feel = WeaponFeel.Rocket;
            w.displayName = "Güdümlü Roket"; w.damage = 35f; w.fireInterval = 0.7f; w.bulletSpeed = 8f; // 0.68: hasar 30 → 35 (+%15, O4)
            w.homingTurn = 300f; w.lifetime = 3f; w.bulletSize = new Vector2(8f, 4f);
            w.description = "En yakın düşmana döner, 2 birimde patlar.";
        });

        // Renk, mermi ve patlama silahın kimliği: varlık önceden varsa da her kurulumda yazılır (GDD 6.1-6.2)
        SetIdentity(single, false, EnemyColor.Red, 1, 0f);
        // 0.67: orb başına atışlar düştü (B paketi); Bomba ve Mayın 2 orb = 1 atış
        SetIdentity(triple, true, EnemyColor.Red, 3, 0f);
        SetIdentity(sniper, true, EnemyColor.Blue, 1, 0f);
        SetIdentity(auto, true, EnemyColor.Yellow, 6, 0f);
        SetIdentity(bomb, true, EnemyColor.Green, 1, 2f);
        bomb.orbsPerShot = 2;
        SetIdentity(shotgun, true, EnemyColor.Red, 1, 0f);
        SetIdentity(ice, true, EnemyColor.Blue, 3, 0f);
        SetIdentity(lightning, true, EnemyColor.Yellow, 2, 0f);
        SetIdentity(mines, true, EnemyColor.Green, 1, 1.8f); // 0.69: 1,5 → 1,8
        mines.orbsPerShot = 2;
        SetIdentity(flame, true, EnemyColor.Red, 10, 0f);
        SetIdentity(laser, true, EnemyColor.Blue, 5, 0f); // 0,5 sn = 1 orb
        SetIdentity(boomerang, true, EnemyColor.Yellow, 2, 0f);
        SetIdentity(rocket, true, EnemyColor.Green, 1, 2f);
        return new[] { single, triple, sniper, auto, bomb, shotgun, ice, lightning, mines, flame, laser, boomerang, rocket };
    }

    static void SetIdentity(WeaponData w, bool colored, EnemyColor color, int shotsPerOrb, float explosionRadius)
    {
        w.colored = colored;
        w.color = color;
        w.shotsPerOrb = shotsPerOrb;
        w.explosionRadius = explosionRadius;
        EditorUtility.SetDirty(w);
    }

    // Silah ağacı ve yükseltme maliyetleri (GDD 7). Elle ayarlanabilsin diye sadece yoksa oluşturulur.
    static UpgradeData EnsureUpgrades(WeaponData[] weapons)
    {
        const string path = "Assets/Data/Upgrades.asset";
        var data = AssetDatabase.LoadAssetAtPath<UpgradeData>(path);
        // Elle yapılan ayar korunur; sadece yapı ya da fiyat düzeni değişince (GDD 0.6, 0.7) baştan yazılır.
        if (data != null && data.dataVersion >= UpgradeData.LatestVersion) return data;

        bool create = data == null;
        var fresh = ScriptableObject.CreateInstance<UpgradeData>();
        if (create) data = fresh;
        else
        {
            EditorUtility.CopySerialized(fresh, data);
            data.name = "Upgrades"; // kopyalama adı da siler
        }
        if (!create) Object.DestroyImmediate(fresh);

        int[] costs = { 0, 60, 150, 150, 200, 500, 500, 500, 500, 1500, 1500, 1500, 1500 }; // GDD 7.1, silahın renginden
        data.weapons = new UpgradeData.WeaponNode[weapons.Length];
        for (int i = 0; i < weapons.Length; i++)
            data.weapons[i] = new UpgradeData.WeaponNode { weapon = weapons[i], unlockCost = costs[i] };
        data.dataVersion = UpgradeData.LatestVersion;
        if (create) AssetDatabase.CreateAsset(data, path);
        else EditorUtility.SetDirty(data);
        return data;
    }

    // Silah değerleri elle ayarlanabilsin diye varlık sadece yoksa oluşturulur.
    static WeaponData EnsureWeapon(string fileName, System.Action<WeaponData> init)
    {
        string path = $"{DataDir}/{fileName}.asset";
        // Değerler GDD'den her kurulumda yazılır (denge GDD'de tutulur). Ses ve simge korunur.
        var data = AssetDatabase.LoadAssetAtPath<WeaponData>(path);
        if (data != null)
        {
            init(data);
            EditorUtility.SetDirty(data);
            return data;
        }

        EnsureFolder(DataDir);
        data = ScriptableObject.CreateInstance<WeaponData>();
        init(data);
        AssetDatabase.CreateAsset(data, path);
        return data;
    }

    // Değerler elle ayarlanabilsin diye varlık sadece yoksa oluşturulur.
    static T EnsureEnemyData<T>(string name, System.Action<T> init) where T : EnemyData
    {
        const string dir = "Assets/Data/Enemies";
        string path = $"{dir}/{name}.asset";
        // Değerler GDD'den her kurulumda yazılır
        var data = AssetDatabase.LoadAssetAtPath<T>(path);
        if (data != null)
        {
            init(data);
            EditorUtility.SetDirty(data);
            return data;
        }

        EnsureFolder(dir);
        data = ScriptableObject.CreateInstance<T>();
        init(data);
        AssetDatabase.CreateAsset(data, path);
        return data;
    }

    // Normal düşmanların canı (GDD 8): "süngere sıkma" hissi olmasın diye %25 düşük (Bekçi ve boss hariç)
    const float EnemyHealthScale = 1.2f; // GDD 0.17: daha az ama daha sağlam düşman
    const float EnemySpeedScale = 1.1f;

    static void Stats(EnemyData d, float hp, float speed, int contact, int orbs)
    {
        d.maxHealth = Mathf.Round(hp * EnemyHealthScale); d.moveSpeed = speed * EnemySpeedScale; d.contactDamage = contact; d.orbCount = orbs; d.orbChance = 1f;
    }

    // Ara boss (GDD 9.4): eski renk boss çizimleri (48 piksel), Bekçi boyuyla 2 birim
    static MiniBoss BuildMiniBossPrefab()
    {
        var data = EnsureEnemyData<EnemyData>("MiniBoss", d => Stats(d, 200, 1.6f, 2, 0));
        var boss = (MiniBoss)BuildEnemyPrefab<MiniBoss>("MiniBoss", "Circle", data, radius: 0.45f);
        var c = new Vector2(0.5f, 0.5f);
        SetSprites(boss, "ramFrames", AsepriteLayer("BossKoc", "Body", 4, c, 48f) ?? new Sprite[0]);
        SetSprites(boss, "watcherFrames", AsepriteLayer("BossGozcu", "Body", 3, c, 48f) ?? new Sprite[0]);
        SetSprites(boss, "hiveFrames", AsepriteLayer("BossKovan", "Body", 3, c, 48f) ?? new Sprite[0]);
        SetSprites(boss, "sporeFrames", AsepriteLayer("BossSpor", "Body", 3, c, 48f) ?? new Sprite[0]);
        var first = AsepriteLayer("BossKoc", "Body", 4, c, 48f);
        if (first != null) boss.GetComponent<SpriteRenderer>().sprite = first[0];
        EditorUtility.SetDirty(boss.gameObject);
        AssetDatabase.SaveAssets();
        return AssetDatabase.LoadAssetAtPath<MiniBoss>(PrefabDir + "/MiniBoss.prefab");
    }

    // Düşman çarpışma yarıçapları (GDD 0.31): 24 piksel çizim ~0,6 birim, 32 piksel ~0,8 birim
    const float R24 = 0.6f, R32 = 0.8f;

    static Enemy BuildEnemyPrefab<T>(string name, string spriteName, EnemyData data, float scale = 1f,
        (string file, int loop, float loopTime, int action)? art = null, float artPpu = 16f, float radius = 0.45f,
        bool gun = false, bool rotate = false, int dirs = 1) where T : Enemy
    {
        var go = new GameObject(name);
        go.transform.localScale = new Vector3(scale, scale, 1f);
        go.layer = LayerMask.NameToLayer("Enemy");

        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = LoadSprite(spriteName);
        sr.sortingOrder = 5;
        sr.sharedMaterial = UnlitMaterial;

        var rb = go.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Dynamic;
        rb.gravityScale = 0f;
        rb.constraints = RigidbodyConstraints2D.FreezeRotation;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;

        var col = go.AddComponent<CircleCollider2D>();
        col.radius = radius;

        var enemy = go.AddComponent<T>();
        var so = new SerializedObject(enemy);
        so.FindProperty("data").objectReferenceValue = data;
        so.ApplyModifiedPropertiesWithoutUndo();
        if (art is { } a) AddEnemyArt(go, a.file, a.loop, a.loopTime, a.action, artPpu, gun, rotate, dirs);

        return SavePrefab(go, name).GetComponent<Enemy>();
    }

    // Ekranda çıkan düşmanın yarığı (GDD 9.2): büyüyen halka ve ortaya toplanan parçacıklar
    static SpawnRift BuildSpawnRiftPrefab()
    {
        var go = new GameObject("SpawnRift");

        var ringGo = new GameObject("Ring");
        ringGo.transform.SetParent(go.transform, false);
        var sr = ringGo.AddComponent<SpriteRenderer>();
        sr.sprite = LoadSprite("Ring");
        sr.sortingOrder = 1;
        sr.sharedMaterial = UnlitMaterial;

        var psGo = new GameObject("Gather");
        psGo.transform.SetParent(go.transform, false);
        var ps = psGo.AddComponent<ParticleSystem>();
        ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        var main = ps.main;
        main.loop = true;
        main.playOnAwake = false;
        main.startLifetime = 0.55f;
        main.startSpeed = -2.2f;                           // eksi hız: kenardan ortaya doğru
        main.startSize = new ParticleSystem.MinMaxCurve(2f / 16f, 3f / 16f);
        main.maxParticles = 60;
        main.simulationSpace = ParticleSystemSimulationSpace.Local;
        var emission = ps.emission;
        emission.rateOverTime = 45f;
        var shape = ps.shape;
        shape.shapeType = ParticleSystemShapeType.Circle;
        shape.radius = 1.3f;
        shape.radiusThickness = 0f;                         // sadece çemberin kenarından çıksın
        var psr = psGo.GetComponent<ParticleSystemRenderer>();
        psr.sharedMaterial = UnlitMaterial;
        psr.sortingOrder = 2;

        var rift = go.AddComponent<SpawnRift>();
        SetRefs(rift, ("ring", sr), ("gather", ps));
        return SavePrefab(go, "SpawnRift").GetComponent<SpawnRift>();
    }

    // Arenadaki çıkış kapısı (GDD 9.3): dönen mor halka, içinde soluk daire, ortaya toplanan parçacıklar, ışık
    static ExitPortal BuildExitPortalPrefab()
    {
        var color = Hex("#B58CFF");
        var go = new GameObject("ExitPortal");

        var visual = new GameObject("Visual");
        visual.transform.SetParent(go.transform, false);
        visual.transform.localScale = new Vector3(2f, 2f, 1); // 32x32 piksel
        var sr = visual.AddComponent<SpriteRenderer>();
        sr.sprite = LoadSprite("Ring");
        sr.color = color;
        sr.sortingOrder = 3;
        sr.sharedMaterial = UnlitMaterial;

        var core = new GameObject("Core");
        core.transform.SetParent(visual.transform, false);
        core.transform.localScale = new Vector3(0.7f, 0.7f, 1);
        var coreSr = core.AddComponent<SpriteRenderer>();
        coreSr.sprite = LoadSprite("Diamond");
        coreSr.color = new Color(color.r, color.g, color.b, 0.35f);
        coreSr.sortingOrder = 2;
        coreSr.sharedMaterial = UnlitMaterial;

        var psGo = new GameObject("Gather");
        psGo.transform.SetParent(go.transform, false);
        var ps = psGo.AddComponent<ParticleSystem>();
        ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        var main = ps.main;
        main.loop = true;
        main.playOnAwake = false;
        main.startLifetime = 0.7f;
        main.startSpeed = -2.4f;
        main.startSize = new ParticleSystem.MinMaxCurve(2f / 16f, 3f / 16f);
        main.startColor = color;
        main.maxParticles = 80;
        main.simulationSpace = ParticleSystemSimulationSpace.Local;
        var emission = ps.emission;
        emission.rateOverTime = 40f;
        var shape = ps.shape;
        shape.shapeType = ParticleSystemShapeType.Circle;
        shape.radius = 1.8f;
        shape.radiusThickness = 0f;
        var psr = psGo.GetComponent<ParticleSystemRenderer>();
        psr.sharedMaterial = UnlitMaterial;
        psr.sortingOrder = 4;

        AddPointLight(go, color, 4f, 1.2f, 0.5f);

        var portal = go.AddComponent<ExitPortal>();
        SetRefs(portal, ("visual", visual.transform), ("gather", ps));
        return SavePrefab(go, "ExitPortal").GetComponent<ExitPortal>();
    }

    static Orb BuildOrbPrefab()
    {
        var go = new GameObject("Orb");
        go.layer = LayerMask.NameToLayer("Orb");
        // Çizim kendi boyunda (8-14 piksel), ölçek 1 (GDD 9.3, 14.5)
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = GameSprite("Orb8_0");
        sr.sortingOrder = 4;
        sr.sharedMaterial = UnlitMaterial;
        AddPointLight(go, Color.white, 1f, 0.6f, 0.15f); // hafif parıltı (GDD 14.1), rengi Orb verir

        // Büyük orb'un ince halkası ve dev orb'un etrafında dönen parça (GDD 9.3), Orb açıp kapar
        var ring = new GameObject("Ring");
        ring.transform.SetParent(go.transform, false);
        ring.transform.localScale = Vector3.one * 0.95f;
        var rsr = ring.AddComponent<SpriteRenderer>();
        rsr.sprite = LoadSprite("ThinRing");
        rsr.sortingOrder = 3;
        rsr.sharedMaterial = UnlitMaterial;
        ring.SetActive(false);

        var orbiter = new GameObject("Orbiter");
        orbiter.transform.SetParent(go.transform, false);
        var dot = new GameObject("Dot");
        dot.transform.SetParent(orbiter.transform, false);
        dot.transform.localPosition = new Vector3(0.55f, 0f, 0f);
        dot.transform.localScale = Vector3.one * 0.125f; // 2x2 piksel
        var dsr = dot.AddComponent<SpriteRenderer>();
        dsr.sprite = LoadSprite("Square");
        dsr.sortingOrder = 5;
        dsr.sharedMaterial = UnlitMaterial;
        var dot2 = Object.Instantiate(dot, orbiter.transform);
        dot2.name = "Dot2";
        dot2.transform.localPosition = new Vector3(-0.55f, 0f, 0f);
        orbiter.SetActive(false);

        var orb = go.AddComponent<Orb>();
        SetRefs(orb, ("ring", rsr), ("orbiter", orbiter.transform));
        var frames = new Sprite[8];
        for (int t = 0; t < 4; t++)
            for (int f = 0; f < 2; f++) frames[t * 2 + f] = GameSprite($"Orb{OrbSizes[t]}_{f}");
        SetSprites(orb, "tierFrames", frames);
        return SavePrefab(go, "Orb").GetComponent<Orb>();
    }

    // Büyük orb toplanınca çıkan ışık patlaması (GDD 13.1)
    static OrbFlash BuildOrbFlashPrefab()
    {
        var go = new GameObject("OrbFlash");
        go.transform.localScale = Vector3.one;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = LoadSprite("ThinRing");
        sr.sortingOrder = 11;
        sr.sharedMaterial = UnlitMaterial;
        var light = AddPointLight(go, Color.white, 2.5f, 0f);
        var flash = go.AddComponent<OrbFlash>();
        SetRefs(flash, ("sprite", sr), ("glow", light));
        return SavePrefab(go, "OrbFlash").GetComponent<OrbFlash>();
    }

    static Bullet BuildBulletPrefab()
    {
        var go = new GameObject("PlayerBullet");
        go.layer = LayerMask.NameToLayer("PlayerBullet");
        go.transform.localScale = new Vector3(6f / 16f, 3f / 16f, 1); // 6x3 piksel (GDD 14.5)

        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = LoadSprite("Square");
        sr.color = White;
        sr.sortingOrder = 9;
        sr.sharedMaterial = UnlitMaterial;

        var rb = go.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Kinematic;
        rb.gravityScale = 0f;

        var col = go.AddComponent<BoxCollider2D>();
        col.isTrigger = true;

        go.AddComponent<Bullet>();
        return SavePrefab(go, "PlayerBullet").GetComponent<Bullet>();
    }

    // Düşman mermisi: 6x6 piksel, oyuncuya hasar verir. Rengi atan düşmandan gelir.
    static Bullet BuildEnemyBulletPrefab()
    {
        var go = new GameObject("EnemyBullet");
        go.layer = LayerMask.NameToLayer("EnemyBullet");

        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = GameSprite("BulletEnemy"); // 6x6 piksel, kendi boyunda
        sr.sortingOrder = 8;
        sr.sharedMaterial = UnlitMaterial;

        var rb = go.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Kinematic;
        rb.gravityScale = 0f;

        var col = go.AddComponent<CircleCollider2D>();
        col.isTrigger = true;
        col.radius = 3f / 16f;

        var bullet = go.AddComponent<Bullet>();
        var so = new SerializedObject(bullet);
        so.FindProperty("targetLayerName").stringValue = "Player";
        so.ApplyModifiedPropertiesWithoutUndo();
        return SavePrefab(go, "EnemyBullet").GetComponent<Bullet>();
    }

    static GameObject BuildPlayerPrefab(WeaponData weapon, Bullet bulletPrefab, UpgradeData upgrades)
    {
        var go = new GameObject("Player");
        go.layer = LayerMask.NameToLayer("Player");

        // Çizim Aseprite'tan (GDD 14.4): 16x24, ayaklar çarpışma dairesinin altında (pivot 7. pikselde)
        var pivotPos = new Vector2(0.5f, 7f / 24f);
        // 33 kare: vurulma, ateş etme ve atılmanın ikinci karesiyle (0.74); dosya eskiyse 21
        var bodyFrames = AsepriteLayer("Player", "Body", 33, pivotPos);
        if (bodyFrames != null && bodyFrames[32] == null) bodyFrames = AsepriteLayer("Player", "Body", 21, pivotPos);
        int pf = bodyFrames != null ? bodyFrames.Length : 21;
        var scarfFrames = bodyFrames != null ? AsepriteLayer("Player", "Scarf", pf, pivotPos) : null;

        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = bodyFrames != null ? bodyFrames[0] : LoadSprite("Square");
        sr.color = bodyFrames != null ? Color.white : White;
        sr.sortingOrder = 10;
        if (bodyFrames != null)
        {
            var scarfGo = new GameObject("Scarf");
            scarfGo.transform.SetParent(go.transform, false);
            var scarfSr = scarfGo.AddComponent<SpriteRenderer>();
            scarfSr.sprite = scarfFrames != null ? scarfFrames[0] : null;
            scarfSr.sortingOrder = 11;
            var ps = go.AddComponent<PlayerSprite>();
            SetSprites(ps, "bodyFrames", bodyFrames);
            if (scarfFrames != null) SetSprites(ps, "scarfFrames", scarfFrames);
            var deathBody = AsepriteLayer("PlayerDeath", "Body", 6, pivotPos);
            var deathScarf = deathBody != null ? AsepriteLayer("PlayerDeath", "Scarf", 6, pivotPos) : null;
            if (deathBody != null) SetSprites(ps, "deathBodyFrames", deathBody);
            if (deathScarf != null) SetSprites(ps, "deathScarfFrames", deathScarf);
            SetRefs(ps, ("body", sr), ("scarf", scarfSr));
        }

        var rb = go.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Dynamic;
        rb.gravityScale = 0f;
        rb.constraints = RigidbodyConstraints2D.FreezeRotation;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        rb.collisionDetectionMode = CollisionDetectionMode2D.Continuous;

        var col = go.AddComponent<CircleCollider2D>();
        col.radius = 0.45f;

        var input = AssetDatabase.LoadAssetAtPath<InputActionAsset>(InputAssetPath);

        var pc = go.AddComponent<PlayerController>();
        var so = new SerializedObject(pc);
        so.FindProperty("inputActions").objectReferenceValue = input;
        so.ApplyModifiedPropertiesWithoutUndo();

        // Silah: fareye dönen pivot, altında silah kutusu ve namlu ucu
        var pivot = new GameObject("GunPivot").transform;
        pivot.SetParent(go.transform, false);

        var gun = new GameObject("Gun");
        gun.transform.SetParent(pivot, false);
        gun.transform.localPosition = new Vector3(0.6f, 0, 0);
        var gunSr = gun.AddComponent<SpriteRenderer>();
        if (weapon.heldSprite != null)
        {
            gunSr.sprite = weapon.heldSprite; // Aseprite çizimi (16x8), seçili silaha göre değişir
        }
        else
        {
            gun.transform.localScale = new Vector3(12f / 16f, 6f / 16f, 1); // ~12x6 piksel
            gunSr.sprite = LoadSprite("Square");
        }
        gunSr.color = White;
        gunSr.sortingOrder = 11;

        var muzzle = new GameObject("Muzzle").transform;
        muzzle.SetParent(pivot, false);
        muzzle.localPosition = new Vector3(1.0f, 0, 0);

        // Namlu parlaması (GDD 13.1): atışta 0,05 sn görünen küçük baklava
        var flash = new GameObject("MuzzleFlash");
        flash.transform.SetParent(muzzle, false);
        var flashSr = flash.AddComponent<SpriteRenderer>();
        flashSr.sprite = GameSprite("Flash_0"); // 8x8 piksel
        flashSr.color = White;
        flashSr.sortingOrder = 12;
        flashSr.sharedMaterial = UnlitMaterial;
        flashSr.enabled = false;

        var wc = go.AddComponent<WeaponController>();
        so = new SerializedObject(wc);
        so.FindProperty("inputActions").objectReferenceValue = input;
        so.FindProperty("weapon").objectReferenceValue = weapon;
        so.FindProperty("bulletPrefab").objectReferenceValue = bulletPrefab;
        so.FindProperty("gunPivot").objectReferenceValue = pivot;
        so.FindProperty("muzzle").objectReferenceValue = muzzle;
        so.FindProperty("muzzleFlash").objectReferenceValue = flashSr;
        so.FindProperty("gun").objectReferenceValue = gun.transform;
        so.FindProperty("gunSprite").objectReferenceValue = gunSr;
        so.ApplyModifiedPropertiesWithoutUndo();
        SetSprites(wc, "flashFrames", GameSprites("Flash", 2));

        var health = go.AddComponent<PlayerHealth>();
        SetRefs(health, ("ringSprite", LoadSprite("ThinRing")), ("ringMaterial", UnlitMaterial));
        // Kalkan baloncuğu (0.31): 32x32, ortası pivot
        var shieldFrames = AsepriteLayer("Shield", "Body", 6, new Vector2(0.5f, 0.5f));
        if (shieldFrames != null) SetSprites(health, "shieldFrames", shieldFrames);

        // Oyuncunun etrafında yumuşak ışık (GDD 14.1)
        AddPointLight(go, Hex("#FFF4E0"), 7f, 1f, 1.5f);

        // Kayıttaki can, hız ve silah seviyelerini uygular
        var loadout = go.AddComponent<PlayerLoadout>();
        so = new SerializedObject(loadout);
        so.FindProperty("upgrades").objectReferenceValue = upgrades;
        so.ApplyModifiedPropertiesWithoutUndo();

        return SavePrefab(go, "Player");
    }

    static GameObject SavePrefab(GameObject go, string name)
    {
        EnsureFolder(PrefabDir);
        var prefab = PrefabUtility.SaveAsPrefabAsset(go, $"{PrefabDir}/{name}.prefab");
        Object.DestroyImmediate(go);
        return prefab;
    }

    // ---------- Sahne parçaları ----------

    static GameObject CreateBox(string name, Vector2 pos, Vector2 size, Color color, int order)
    {
        var go = new GameObject(name);
        go.transform.position = pos;
        go.transform.localScale = new Vector3(size.x, size.y, 1);
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = LoadSprite("Square");
        sr.color = color;
        sr.sortingOrder = order;
        return go;
    }

    // ---------- Proje ayarları ----------

    static void EnsureLayers()
    {
        var tagManager = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0]);
        var layers = tagManager.FindProperty("layers");
        for (int i = 0; i < Layers.Length; i++)
            layers.GetArrayElementAtIndex(6 + i).stringValue = Layers[i];
        tagManager.ApplyModifiedPropertiesWithoutUndo();
    }

    // Hangi katman hangisiyle çarpışır (GDD 17.3). Listede olmayan çiftler çarpışmaz.
    static readonly (string, string)[] CollidingPairs =
    {
        ("Player", "Enemy"), ("Player", "EnemyBullet"), ("Player", "Orb"), ("Player", "Wall"),
        ("Enemy", "Enemy"), ("Enemy", "PlayerBullet"), ("Enemy", "Wall"),
        ("PlayerBullet", "Wall"), ("EnemyBullet", "Wall"),
        ("Player", "Pit"), ("Enemy", "Pit"), // çukur: yürünmez (GDD 9.1)
        ("PlayerBullet", "Pit"), ("EnemyBullet", "Pit"), // 0.67: çukur mermiyi de durdurur, duvar gibi (Bullet renk bariyerinin gövdesini atlar)
    };

    static void ConfigurePhysics()
    {
        foreach (var a in Layers)
            foreach (var b in Layers)
                Physics2D.IgnoreLayerCollision(LayerMask.NameToLayer(a), LayerMask.NameToLayer(b), true);

        foreach (var (a, b) in CollidingPairs)
            Physics2D.IgnoreLayerCollision(LayerMask.NameToLayer(a), LayerMask.NameToLayer(b), false);

        // Ayarın ProjectSettings'e yazılması için
        EditorUtility.SetDirty(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/Physics2DSettings.asset")[0]);
    }

    static void AddSceneToBuild(string path, bool first = false)
    {
        // Sahne zaten listedeyse yerini korur (ilk sahne oyunun açıldığı sahnedir).
        var scenes = new System.Collections.Generic.List<EditorBuildSettingsScene>();
        bool found = false;
        foreach (var s in EditorBuildSettings.scenes)
        {
            if (s.path.EndsWith("SampleScene.unity")) continue;
            if (s.path == path) found = true;
            scenes.Add(s);
        }
        if (first)
        {
            scenes.RemoveAll(s => s.path == path);
            scenes.Insert(0, new EditorBuildSettingsScene(path, true));
        }
        else if (!found)
        {
            scenes.Add(new EditorBuildSettingsScene(path, true));
        }
        EditorBuildSettings.scenes = scenes.ToArray();
    }

    // ---------- Yer tutucu sprite'lar ----------

    // 16x16 beyaz yer tutucu şekiller. Renk SpriteRenderer.color ile verilir (GDD 14.3).
    static void EnsurePlaceholderSprites()
    {
        EnsureFolder(PlaceholderDir);
        MakeSprite("Square", (x, y) => true);
        MakeSprite("Circle", (x, y) =>
        {
            float dx = x - 7.5f, dy = y - 7.5f;
            return dx * dx + dy * dy <= 8f * 8f;
        });
        MakeSprite("Triangle", (x, y) => Mathf.Abs(x - 7.5f) <= (15.5f - y) / 2f);
        MakeSprite("Ring", (x, y) =>
        {
            float dx = x - 7.5f, dy = y - 7.5f, d = dx * dx + dy * dy;
            return d <= 8f * 8f && d >= 4f * 4f;
        });
        MakeSprite("Diamond", (x, y) => Mathf.Abs(x - 7.5f) + Mathf.Abs(y - 7.5f) <= 8f);
        // Büyük orb halkası ve toplama patlaması için 1 piksellik ince halka
        // Geniş, 1 piksel kalınlığında halka (128 piksel = 8 birim): Renk Kalkancısı'nın etki alanı
        MakeSprite("AuraRing", (x, y) =>
        {
            float dx = x - 63.5f, dy = y - 63.5f, d = dx * dx + dy * dy;
            return d <= 64f * 64f && d >= 62.6f * 62.6f;
        }, 128);
        MakeSprite("ThinRing", (x, y) =>
        {
            float dx = x - 7.5f, dy = y - 7.5f, d = dx * dx + dy * dy;
            return d <= 8f * 8f && d >= 6.6f * 6.6f;
        });
    }

    static void MakeSprite(string name, System.Func<int, int, bool> filled, int size = 16)
    {
        string path = $"{PlaceholderDir}/{name}.png";
        if (File.Exists(path)) return;

        var tex = new Texture2D(size, size, TextureFormat.RGBA32, false);
        for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
                tex.SetPixel(x, y, filled(x, y) ? Color.white : Color.clear);
        File.WriteAllBytes(path, tex.EncodeToPNG());
        Object.DestroyImmediate(tex);

        AssetDatabase.ImportAsset(path);
        var importer = (TextureImporter)AssetImporter.GetAtPath(path);
        importer.textureType = TextureImporterType.Sprite;
        importer.spriteImportMode = SpriteImportMode.Single;
        importer.spritePixelsPerUnit = 16;
        importer.filterMode = FilterMode.Point;
        importer.textureCompression = TextureImporterCompression.Uncompressed;
        importer.SaveAndReimport();
    }

    static Sprite LoadSprite(string name) =>
        AssetDatabase.LoadAssetAtPath<Sprite>($"{PlaceholderDir}/{name}.png");

    // ---------- Yardımcılar ----------

    static void EnsureFolder(string path)
    {
        if (AssetDatabase.IsValidFolder(path)) return;
        string parent = Path.GetDirectoryName(path).Replace('\\', '/');
        EnsureFolder(parent);
        AssetDatabase.CreateFolder(parent, Path.GetFileName(path));
    }

    static Color Hex(string hex)
    {
        ColorUtility.TryParseHtmlString(hex, out var c);
        return c;
    }
}
