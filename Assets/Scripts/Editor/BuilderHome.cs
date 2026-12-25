using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

// Çocuğun odası denemesi (5d). Çizimler HomeRoom.aseprite'ta: her eşya ayrı katman, hepsi aynı tuvalde,
// yerleri tuvaldeki yerlerinden gelir (parcala.py). Öbür boyutun odası aynı odadır, üstüne HomeNight.aseprite gelir (gece.py).
public static partial class PrototypeBuilder
{
    const string HomePath = SceneDir + "/Home.unity", HomeNightPath = SceneDir + "/HomeNight.unity";
    const float HomeCanvasW = 332f, HomeCanvasH = 240f;

    // Tuval pikseli (sol üstten) → dünya
    static Vector2 HomePos(float x, float y) => new Vector2((x - HomeCanvasW / 2f) / 16f, (HomeCanvasH / 2f - y) / 16f);

    [MenuItem("Dört Tüp/Evi kur", priority = 21)]
    public static void BuildHome()
    {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        // Evin kendisi açıkken üstüne kurulamaz: önce arenaya geçilir, sonra geri açılır
        string back = SceneManager.GetActiveScene().path;
        bool home = back == HomePath || back == HomeNightPath;
        if (home) EditorSceneManager.OpenScene(SceneDir + "/Arena.unity");
        BuildHomeScene(HomePath, false);
        BuildHomeScene(HomeNightPath, true);
        if (home) EditorSceneManager.OpenScene(back);
    }

    // Turdan dönünce TV'den cüzdana, kapıya yüklerken çocuktan kapıya uçan küçük orb
    static SpriteRenderer BuildSummaryOrb()
    {
        var go = new GameObject("SummaryOrb");
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = OrbIconSprites()[0]; // rengini uçuran koyar
        sr.sortingOrder = 25;
        sr.sharedMaterial = UnlitMaterial;
        return SavePrefab(go, "SummaryOrb").GetComponent<SpriteRenderer>();
    }

    static void BuildHomeScene(string path, bool night)
    {
        // Açık sahneye dokunmadan yanına kurulur, bitince kapatılır
        var previous = SceneManager.GetActiveScene();
        var open = SceneManager.GetSceneByPath(path);
        if (open.isLoaded && open == previous)
        {
            Debug.LogError("[PrototypeBuilder] Ev sahnesi açıkken kurulamaz, önce başka sahneyi aç.");
            return;
        }
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Additive);
        SceneManager.SetActiveScene(scene);
        try
        {
            BuildHomeObjects(night);
            EditorSceneManager.SaveScene(scene, path);
            AddSceneToBuild(path, first: night); // oyun öbür boyutun evinde açılır (GDD 2)
        }
        finally
        {
            SceneManager.SetActiveScene(previous);
            EditorSceneManager.CloseScene(scene, true);
        }
        Debug.Log("[PrototypeBuilder] Ev kuruldu: " + path);
    }

    static void BuildHomeObjects(bool night)
    {
        var center = new Vector2(0.5f, 0.5f);
        var root = new GameObject("Room").transform;
        SpriteRenderer Part(string layer, int order, bool lit = true, string file = "HomeRoom")
        {
            var sprite = AsepriteLayer(file, layer, 1, center);
            if (sprite == null) throw new System.Exception(file + ".aseprite katmanı yok: " + layer);
            var go = new GameObject(layer);
            go.transform.SetParent(root, false);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = sprite[0];
            sr.sortingOrder = order;
            if (!lit) sr.sharedMaterial = UnlitMaterial;
            return sr;
        }
        int At(float py) => HomeRoom.Order(HomePos(0f, py).y); // eşyanın yere bastığı satır

        if (night) Part("NightBack", -1000, true, "HomeNight"); // aynı kabuk, mor gölgesiz
        else Part("Back", -1000);
        var skyDay = Part("SkyDay", -999, false);
        var skyEvening = Part("SkyEvening", -999, false);
        var bulbs = Part("BulbGlow", -998, false);
        var beamDay = Part("BeamDay", -997, false);
        var beamEvening = Part("BeamEvening", -997, false);
        var cushion = Part("Cushion", -500);
        var padFloor = Part("PadFloor", -400);
        var padCable = Part("PadCable", -400);
        var shelf = Part("Shelf", At(110));
        Part("Tv", At(100));
        var screen = Part("ScreenOn", At(100) + 1, false);
        var desk = Part("Desk", At(116));
        var deskGlow = Part("DeskGlow", At(116) + 1, false);
        Part("Bag", At(122));
        Part("Chair", At(124));
        Part("Bed", At(174));
        Part("Nightstand", At(205));
        var lampGlow = Part("LampGlow", At(205) + 1, false);
        var castle = Part("Castle", At(196));
        var truck = Part("Truck", At(202));
        var chest = Part("Chest", At(202));
        padCable.gameObject.SetActive(false);

        // Yürünemeyen yerler: (sol, üst, genişlik, yükseklik) tuval pikseli, yalnız eşyanın yere bastığı alan
        var walls = new GameObject("Walls") { layer = LayerMask.NameToLayer("Wall") };
        foreach (var r in new[]
        {
            new Rect(17, 100, 54, 10), new Rect(116, 86, 100, 14), new Rect(261, 100, 58, 16), new Rect(279, 116, 36, 7),
            new Rect(12, 118, 9, 13), new Rect(12, 131, 77, 43), new Rect(12, 174, 25, 31),
            new Rect(281, 160, 41, 42), new Rect(229, 189, 38, 8), new Rect(198, 196, 24, 7),
        })
        {
            var box = walls.AddComponent<BoxCollider2D>();
            box.offset = HomePos(r.center.x, r.center.y);
            box.size = r.size / 16f;
        }
        var edge = walls.AddComponent<EdgeCollider2D>();
        edge.points = new[]
        {
            HomePos(10, 101), HomePos(71, 101), HomePos(71, 87), HomePos(261, 87), HomePos(261, 101), HomePos(322, 101),
            HomePos(322, 203), HomePos(308, 217), HomePos(185, 217), HomePos(185, 228), HomePos(147, 228), HomePos(147, 217),
            HomePos(24, 217), HomePos(10, 203), HomePos(10, 101),
        };

        // Işık: akşam lambalar ve TV, gündüz düz ışık
        Light2D Lamp(string name, float px, float py, string color, float radius, float intensity)
        {
            var light = AddPointLight(root.gameObject, Hex(color), radius, intensity);
            light.name = name;
            light.transform.position = HomePos(px, py);
            return light;
        }
        if (night)
        {
            SpriteRenderer Night(string layer, int order, bool lit = false) => Part(layer, order, lit, "HomeNight");
            Night("NightSky", -999);
            Night("NightBulbs", -998);
            Night("NightBeam", -997);
            Night("PhotoMissing", At(110) + 1, true);
            Night("ShelfBooks", At(110) + 1);
            Night("DeskClear", At(116) + 1, true);
            Night("Disk", At(116) + 2);
            Night("LampOff", At(205) + 2, true);
            Night("ChestWeapons", At(202) + 1);
            foreach (var s in new[] { skyDay, skyEvening, bulbs, beamDay, beamEvening, deskGlow, lampGlow }) Object.DestroyImmediate(s.gameObject);
        }
        var lights = night ? new[]
        {
            // Işık adaları: oda karanlık, TV, sandık, kitaplık ve kabloların çevresi aydınlık
            Lamp("TvLight", 166, 78, "#64A8FF", 10f, 4.2f), Lamp("ChestLight", 294, 170, "#96CDFF", 4.5f, 1f),
            Lamp("ShelfLight", 45, 74, "#FFC482", 3.4f, 0.8f), Lamp("DiskLight", 288, 94, "#BECDFF", 2.8f, 0.6f),
            Lamp("MoonLeft", 104, 104, "#A4C4E8", 3.2f, 0.2f), Lamp("MoonRight", 240, 104, "#A4C4E8", 3.2f, 0.2f),
            // Sırası CableLayers'la aynı: her rengin ışığı kablosuyla söner
            Lamp("CableRed", 166, 194, "#FF4058", 3f, 0.55f), Lamp("CableBlue", 240, 116, "#4080FF", 3f, 0.55f),
            Lamp("CableYellow", 218, 176, "#FFC030", 3f, 0.45f), Lamp("CableGreen", 246, 158, "#40E080", 3f, 0.5f),
        } : new[]
        {
            Lamp("BedLamp", 20, 172, "#FFA83C", 5.2f, 1.25f), Lamp("DeskLamp", 298, 94, "#FFC058", 3.8f, 1.1f),
            Lamp("TvLight", 166, 96, "#7AB8F0", 6f, 0.7f),
            Lamp("BulbsLeft", 41, 36, "#FFB450", 2.6f, 0.6f), Lamp("BulbsRight", 289, 36, "#FFB450", 2.6f, 0.6f),
        };

        var cables = new Object[CableLayers.Length];
        if (night)
            for (int i = 0; i < CableLayers.Length; i++) // dört kablo TV'den kapıya, üstünde odalara akan sinyal
            {
                var (color, layer) = CableLayers[i];
                var cable = Part("Cable" + layer, -995 + (layer == "B" ? 1 : layer == "G" ? 2 : layer == "Y" ? 3 : 0), true, "HomeNight");
                var flow = AddFlow(root, AsepriteLayer("HomeCables", "Flow" + layer, 16, center));
                flow.GetComponent<SpriteRenderer>().sortingOrder = -991;
                cables[(int)color] = AddCable(root, color, 0f, new[] { lights[lights.Length - CableLayers.Length + i] }, cable.gameObject, flow);
            }

        // Çocuk: ayağı pivot, küçük ayak kutusuyla çarpar
        var input = AssetDatabase.LoadAssetAtPath<InputActionAsset>(InputAssetPath);
        var feet = new Vector2(0.5f, 0f);
        var childGo = new GameObject("Child") { layer = LayerMask.NameToLayer("Player") };
        childGo.transform.position = HomePos(166, night ? 160 : 200); // gecede TV'nin önünde uyanır
        var childSr = childGo.AddComponent<SpriteRenderer>();
        var body = childGo.AddComponent<Rigidbody2D>();
        body.gravityScale = 0f;
        body.freezeRotation = true;
        body.interpolation = RigidbodyInterpolation2D.Interpolate;
        body.collisionDetectionMode = CollisionDetectionMode2D.Continuous; // atılırken ince duvarı atlamasın
        var foot = childGo.AddComponent<BoxCollider2D>();
        foot.size = new Vector2(0.6f, 0.3f);
        foot.offset = new Vector2(0f, 0.2f);
        var frames = AsepriteLayer(night ? "PlayerHomeWhite" : "PlayerHome", "Body", night ? 18 : 36, feet);
        childSr.sprite = frames[0];
        var child = childGo.AddComponent<HomeChild>();
        SetRefs(child, ("inputActions", input));
        var childSo = new SerializedObject(child);
        childSo.FindProperty("moveSpeed").floatValue = night ? 7f : 5.5f; // öbür boyutta oyun hızında
        childSo.FindProperty("canDash").boolValue = night;
        childSo.ApplyModifiedPropertiesWithoutUndo();
        SetSprites(child, "frames", frames);
        SetSprites(child, "walk", AsepriteLayer(night ? "HomeWalkWhite" : "HomeWalk", "Body", 14, feet));
        SetSprites(child, "sitFrames", AsepriteLayer(night ? "HomeSitWhite" : "HomeSit", "Body", 2, feet));

        AddChildRoomToys(root, night, night ? Lamp("BedLamp", 20, 172, "#FFA83C", 5.2f, 1.25f) : lights[0], castle.gameObject, input, childGo.transform);

        // Kamera: tam piksele yuvarlanan yakınlıkla çocuğu izler
        var camGo = new GameObject("Main Camera") { tag = "MainCamera" };
        camGo.transform.position = new Vector3(0f, 0f, -10f);
        var cam = camGo.AddComponent<Camera>();
        cam.orthographic = true;
        cam.orthographicSize = 4.5f;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = Hex(night ? "#0D0E11" : "#0E0B16");
        camGo.AddComponent<UniversalAdditionalCameraData>();
        camGo.AddComponent<AudioListener>();
        var homeCam = camGo.AddComponent<HomeCamera>();
        SetRefs(homeCam, ("target", childGo.transform));

        // TV ekranındaki kaset seçimi: camın içinde, oda pikselinden 5 kat ince
        var menu = new GameObject("TvMenu");
        Vector2 screenCenter = HomePos(166, 60f);
        menu.transform.position = screenCenter;
        SpriteRenderer MenuPart(string layer, int order, Transform parent)
        {
            var go = new GameObject(layer);
            go.transform.SetParent(parent, false);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = AsepriteLayer("HomeTvMenu", layer, 1, center, 80f)[0];
            sr.sortingOrder = order;
            sr.sharedMaterial = UnlitMaterial;
            return sr;
        }
        MenuPart("Back", 600, menu.transform);
        var cassettes = new[] { "CasR", "CasB", "CasO", "CasY", "CasG" }.Select(n => MenuPart(n, 601, menu.transform).transform).ToArray();
        var frame = MenuPart("Frame", 602, menu.transform);
        var flash = MenuPart("Flash", 700, menu.transform);
        flash.gameObject.SetActive(false);
        menu.SetActive(false);

        // Minder: E ile oturulur
        var seat = cushion.gameObject.AddComponent<HomeSeat>();
        var prompt = CreatePrompt(cushion.gameObject, 0f);
        prompt.transform.position = HomePos(166, 112);
        prompt.GetComponent<SpriteRenderer>().sortingOrder = 590;
        SetRefs(seat, ("inputActions", input), ("player", childGo.transform), ("prompt", prompt), ("child", child), ("cam", homeCam),
            ("padFloor", padFloor.gameObject), ("padCable", padCable.gameObject), ("menu", menu), ("frame", frame.transform), ("flash", flash));
        var so = new SerializedObject(seat);
        if (night)
        {
            Sprite Arcade(string layer) => AsepriteLayer("HomeTvArcade", layer, 1, center, 80f)[0];
            var arcade = new GameObject("Arcade").AddComponent<SpriteRenderer>();
            arcade.transform.SetParent(menu.transform, false);
            arcade.sprite = Arcade("Locked");
            arcade.sortingOrder = 601;
            arcade.sharedMaterial = UnlitMaterial;
            var core = new GameObject("Core").AddComponent<SpriteRenderer>(); // oyun bitince görünür
            core.transform.SetParent(menu.transform, false);
            core.sortingOrder = 601;
            core.sharedMaterial = UnlitMaterial;
            core.enabled = false;
            SetRefs(seat, ("core", core));
            SetSprites(seat, "coreFrames", AsepriteLayer("HomeTvCore", "Core", 4, center, 80f));
            SetRefs(seat, ("replay", BuildHomeReplay(menu.transform)), ("arcade", arcade), ("arcadeOpen", Arcade("Open")));
        }
        so.Update();
        SetSprites(seat, "found", CableLayers.Select(c => AsepriteLayer("HomeTvMenu", "Found" + c.layer, 1, center, 80f)[0]).ToArray());
        so.Update();
        so.FindProperty("night").boolValue = night;
        so.FindProperty("seat").vector2Value = HomePos(166, 136);
        so.FindProperty("screenCenter").vector2Value = screenCenter;
        var list = so.FindProperty("cassettes");
        list.arraySize = cassettes.Length;
        for (int i = 0; i < cassettes.Length; i++) list.GetArrayElementAtIndex(i).objectReferenceValue = cassettes[i];
        so.ApplyModifiedPropertiesWithoutUndo();

        var room = root.gameObject.AddComponent<HomeRoom>();
        var global = CreateGlobalLight(1f);
        global.color = night ? new Color(0.12f, 0.13f, 0.18f) : new Color(0.78f, 0.73f, 0.87f); // akşam; oyunda HomeRoom ayarlar
        SetRefs(room, ("globalLight", global));
        so = new SerializedObject(room);
        if (night)
        {
            so.FindProperty("night").boolValue = true;
            so.ApplyModifiedPropertiesWithoutUndo();
            AddTruck(root, truck, input, childGo.transform);
            new GameObject("IntroGate").AddComponent<IntroGate>(); // yeni kayıtta gerçek eve yollar
            BuildHomeReturn(root, child, homeCam);
            BuildInsert(root, child, homeCam, input, seat, lights[0], cables);
            BuildHomeNightUses(input, childGo.transform, homeCam, chest.gameObject, shelf.gameObject, desk.gameObject);
            return;
        }
        void Fill(string field, GameObject[] items)
        {
            var p = so.FindProperty(field);
            p.arraySize = items.Length;
            for (int i = 0; i < items.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = items[i];
        }
        Fill("eveningOnly", lights.Select(l => l.gameObject).Concat(new[] { skyEvening, bulbs, beamEvening, screen, deskGlow, lampGlow }.Select(s => s.gameObject)).ToArray());
        Fill("dayOnly", new[] { skyDay.gameObject, beamDay.gameObject });
        so.ApplyModifiedPropertiesWithoutUndo();
        skyDay.gameObject.SetActive(false);
        beamDay.gameObject.SetActive(false);
        BuildRealHouse(input, child, homeCam, root, screen, lights[2], global, cushion.gameObject, padFloor.gameObject, padCable.gameObject);

        // Son sahnenin gecesi: başucu lambası (lights[0]) dışında akşamdan kalan her şey söner
        var backDrop = root.Find("Back").gameObject;
        SpriteRenderer NightPart(string layer, int order, bool lit) => Part(layer, order, lit, "HomeNight");
        var nightOn = new[] { NightPart("NightBack", -1000, true), NightPart("NightSky", -999, false), NightPart("NightBulbs", -998, false), NightPart("NightBeam", -997, false) }.Select(s => s.gameObject)
            .Concat(new[] { Lamp("MoonLeft", 104, 104, "#A4C4E8", 3.2f, 0.2f), Lamp("MoonRight", 240, 104, "#A4C4E8", 3.2f, 0.2f) }.Select(l => l.gameObject)).ToArray();
        foreach (var g in nightOn) g.SetActive(false);
        so.Update();
        Fill("nightOn", nightOn);
        Fill("nightOff", lights.Skip(1).Select(l => l.gameObject).Concat(new[] { skyEvening, bulbs, beamEvening, screen, deskGlow }.Select(s => s.gameObject)).Append(backDrop).ToArray());
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // Bitmiş kasetin kanal ekranı (HomeReplay): TV ekranıyla aynı tuval, kasetlerin önünde
    static HomeReplay BuildHomeReplay(Transform menu)
    {
        var center = new Vector2(0.5f, 0.5f);
        string[] keys = { "R", "B", "Y", "G" };
        Sprite[] Load(string layer) => AsepriteLayer("HomeTekrar", layer, 2, center, 80f) ?? throw new System.Exception("HomeTekrar.aseprite katmanı yok: " + layer);
        Sprite[] First(params string[] layers) => layers.Select(l => Load(l)[0]).ToArray();
        var replay = new GameObject("Replay").AddComponent<HomeReplay>();
        replay.transform.SetParent(menu, false);
        SpriteRenderer Add(string name, Sprite sprite, int order)
        {
            var sr = new GameObject(name).AddComponent<SpriteRenderer>();
            sr.transform.SetParent(replay.transform, false);
            sr.sprite = sprite;
            sr.sortingOrder = order;
            sr.sharedMaterial = UnlitMaterial;
            return sr;
        }
        var rooms = First(keys.Select(k => "Room" + k).ToArray());
        var bosses = keys.SelectMany(k => Load("Boss" + k)).ToArray();
        var names = First("NameBoss", "NameDalga", "NameArcade", "NameBoss", "NameWaves", "NameArcade");
        var dots = First("Dots0", "Dots1", "Dots2");
        var snow = Load("Snow");
        SetRefs(replay, ("back", Add("Back", rooms[0], 610)), ("actor", Add("Actor", bosses[0], 611)),
            ("title", Add("Title", names[0], 612)), ("dot", Add("Dots", dots[0], 612)), ("snow", Add("Snow", snow[0], 620)));
        Add("Arrows", Load("Arrows")[0], 612);
        Sprite Arcade(string layer) => AsepriteLayer("TvArcade", layer, 1, center, 80f)[0];
        SetRefs(replay, ("chain", Add("Chain", Arcade("Chain"), 613)), ("lockedMachine", Arcade("Locked")));
        SetSprites(replay, "rooms", rooms);
        SetSprites(replay, "plain", First(keys.Select(k => "Arc" + k).ToArray()));
        SetSprites(replay, "bosses", bosses);
        SetSprites(replay, "squads", keys.SelectMany(k => Load("Squad" + k)).ToArray());
        SetSprites(replay, "machine", Load("Machine"));
        SetSprites(replay, "titles", names);
        SetSprites(replay, "dots", dots);
        SetSprites(replay, "snows", snow);
        replay.gameObject.SetActive(false);
        return replay;
    }

    // Boss'tan sonra eve dönüş (HomeReturn): kasetin camlı dolaba girmesi, parçanın çocuğu izlemesi
    static void BuildHomeReturn(Transform root, HomeChild child, HomeCamera cam)
    {
        var center = new Vector2(0.5f, 0.5f);
        string[] keys = { "R", "B", "Y", "G" };
        SpriteRenderer Add(Transform parent, string name, Sprite sprite, int order, bool lit = true)
        {
            if (sprite == null) throw new System.Exception("Eve dönüş çizimi yok: " + name);
            var sr = new GameObject(name).AddComponent<SpriteRenderer>();
            sr.transform.SetParent(parent, false);
            sr.sprite = sprite;
            sr.sortingOrder = order;
            if (!lit) sr.sharedMaterial = UnlitMaterial;
            return sr;
        }
        Sprite[] Room(string layer) => AsepriteLayer("HomeDonus", layer, 2, center);
        Sprite[] Loose(string kind) => keys.Select(k => AsepriteLayer("HomeParca", kind + k, 1, center)[0]).ToArray();

        var back = new GameObject("Return").AddComponent<HomeReturn>();
        back.transform.SetParent(root, false);
        var parent = back.transform;
        Sprite[] left = Room("LeafL"), right = Room("LeafR"), pieces = Loose("Piece"), tapes = Loose("Tape");
        SetArray(back, "inside", Add(parent, "InL", Room("InL")[0], -990), Add(parent, "InR", Room("InR")[0], -990));
        SetArray(back, "shelf", keys.Select(k => (Object)Add(parent, "Cas" + k, Room("Cas" + k)[0], -989).gameObject).ToArray());
        SetArray(back, "leaves", Add(parent, "LeafL", left[0], -988), Add(parent, "LeafR", right[0], -988));
        var halo = AsepriteLayer("HomeParca", "Halo", 1, center)[0];
        var tape = Add(parent, "Tape", tapes[0], 571, false);
        var piece = Add(parent, "Piece", pieces[0], 571, false);
        SetRefs(back, ("child", child), ("cam", cam), ("tape", tape), ("piece", piece),
            ("tapeHalo", Add(tape.transform, "Halo", halo, 570, false)), ("pieceHalo", Add(piece.transform, "Halo", halo, 570, false)),
            ("emptyConsole", Add(parent, "ConEmpty", Room("ConEmpty")[0], HomeRoom.Order(HomePos(0f, 100f).y) + 2).gameObject));
        SetSprites(back, "leafLeft", left);
        SetSprites(back, "leafRight", right);
        SetSprites(back, "pieces", pieces);
        SetSprites(back, "tapes", tapes);
        SetSprites(back, "sparks", AsepriteLayer("EvBits", "SparkGlow", 4, center));
        var so = new SerializedObject(back);
        so.FindProperty("consoleSlot").vector2Value = HomePos(204f, 69f);
        so.FindProperty("tvScreen").vector2Value = HomePos(166f, 60f);
        so.FindProperty("look").vector2Value = HomePos(166f, 80f);
        var slots = so.FindProperty("shelfSlots");
        slots.arraySize = 4;
        for (int i = 0; i < 4; i++) slots.GetArrayElementAtIndex(i).vector2Value = HomePos(145f + i * 14f, 23.5f);
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // Renkli kaseti taşıma ve takma (HomeInsert). Çizimler son_oyun.py
    static void BuildInsert(Transform root, HomeChild child, HomeCamera cam, InputActionAsset input, HomeSeat seat, Light2D tvLight, Object[] cables)
    {
        var center = new Vector2(0.5f, 0.5f);
        string[] keys = { "R", "B", "Y", "G" };
        int tv = HomeRoom.Order(HomePos(0f, 100f).y);
        var go = new GameObject("Insert");
        go.transform.SetParent(root, false);
        go.AddComponent<SpriteRenderer>(); // çizimi yok, Interactable ister
        var insert = go.AddComponent<HomeInsert>();
        SpriteRenderer Add(string name, int order, bool lit, Transform parent = null)
        {
            var sr = new GameObject(name).AddComponent<SpriteRenderer>();
            sr.transform.SetParent(parent != null ? parent : go.transform, false);
            sr.sortingOrder = order;
            if (!lit) sr.sharedMaterial = UnlitMaterial;
            return sr;
        }
        var prompt = CreatePrompt(go, 0f);
        prompt.transform.position = HomePos(206f, 50f);
        prompt.GetComponent<SpriteRenderer>().sortingOrder = 590;
        var target = BuildHomeTarget(go.transform, child.transform, cam.GetComponent<Camera>());
        var snow = Add("Static", tv + 8, false);
        snow.transform.position = HomePos(166.5f, 61f);
        var glow = AddPointLight(go, Color.white, 2.8f, 1.1f);
        SetRefs(insert, ("inputActions", input), ("player", child.transform), ("prompt", prompt), ("child", child), ("target", target), ("seat", seat),
            ("held", Add("Held", 0, false)), ("tape", Add("FlyingTape", 571, false)), ("console", Add("ConsoleTape", tv + 3, true)), ("screen", Add("ReadyScreen", tv + 8, false)), ("snow", snow),
            ("ownTape", AsepriteLayer("SonKaset", "Grey", 1, center)[0]), ("emptyConsole", GameObject.Find("Room/Return/ConEmpty")), ("glow", glow), ("tvLight", tvLight));
        SetSprites(insert, "heldFrames", keys.SelectMany(k => AsepriteLayer("HomeKucak", "Held" + k, 2, new Vector2(0.5f, 0f))).ToArray());
        SetSprites(insert, "consoles", keys.Select(k => AsepriteLayer("HomeKasetTak", "Con" + k, 1, center)[0]).ToArray());
        SetSprites(insert, "screens", keys.Select(k => AsepriteLayer("HomeKasetTak", "Ready" + k, 1, center)[0]).ToArray());
        SetSprites(insert, "tapes", keys.Select(k => AsepriteLayer("HomeParca", "Tape" + k, 1, center)[0]).ToArray());
        SetSprites(insert, "snows", AsepriteLayer("HomePilotKar", "Snow", 4, center));
        SetSprites(insert, "sparks", AsepriteLayer("EvBits", "SparkGlow", 4, center));
        SetArray(insert, "cables", cables);
        var so = new SerializedObject(insert);
        so.FindProperty("zone").rectValue = new Rect(HomePos(193f, 104f), new Vector2(26f / 16f, 0.3f));
        foreach (var (field, at) in new[] { ("consoleSlot", HomePos(204f, 69f)), ("box", HomePos(127f, 60f)), ("consoleTop", HomePos(209f, 62f)), ("seatTop", HomePos(166f, 131f)) })
            so.FindProperty(field).vector2Value = at;
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // Sıradaki yeri gösteren ışık ve ok (HomeTarget)
    static HomeTarget BuildHomeTarget(Transform parent, Transform child, Camera cam)
    {
        var target = new GameObject("Target").AddComponent<HomeTarget>();
        target.transform.SetParent(parent, false);
        var arrow = new GameObject("Arrow").AddComponent<SpriteRenderer>();
        arrow.transform.SetParent(target.transform, false);
        arrow.sprite = AsepriteLayer("EvOk", "Arrow", 1, new Vector2(0.5f, 0.5f))[0];
        arrow.sortingOrder = 594;
        arrow.sharedMaterial = UnlitMaterial;
        var glow = AddPointLight(target.gameObject, Hex("#FFDFA0"), 2.2f, 0.5f);
        SetRefs(target, ("arrow", arrow), ("glow", glow), ("child", child), ("cam", cam));
        return target;
    }

    // Tur sonucu (RunSummary): TV ekranında dolan dört kaset, sonra cüzdana uçan orb'lar
    static void BuildRunSummary(HomeCamera cam, HubHud hud, SpriteRenderer orb)
    {
        var center = new Vector2(0.5f, 0.5f);
        Sprite One(string layer) => AsepriteLayer("TvSonuc", layer, 1, center, 80f)[0];
        var source = new GameObject("RunSummary");
        source.transform.position = HomePos(166, 60);
        var screen = new GameObject("Screen");
        screen.transform.SetParent(source.transform, false);
        SpriteRenderer Add(string name, Sprite sprite, int order)
        {
            var sr = new GameObject(name).AddComponent<SpriteRenderer>();
            sr.transform.SetParent(screen.transform, false);
            sr.sprite = sprite;
            sr.sortingOrder = order;
            sr.sharedMaterial = UnlitMaterial;
            return sr;
        }
        Add("Back", One("Back"), 630);
        var snows = AsepriteLayer("HomeTekrar", "Snow", 2, center, 80f);
        var titles = new[] { "Kacis", "Kopma", "Bitti", "Escaped", "Lost", "Won" }.Select(One).ToArray();
        var summary = source.AddComponent<RunSummary>();
        SetRefs(summary, ("cam", cam), ("screen", screen), ("title", Add("Title", titles[0], 632)), ("snow", Add("Snow", snows[0], 640)),
            ("spark", One("Spark")), ("material", UnlitMaterial), ("source", source.transform), ("orbPrefab", orb), ("hud", hud));
        SetSprites(summary, "orbIcons", OrbIconSprites());
        SetSprites(summary, "cells", new[] { "R", "B", "Y", "G" }.Select(k => One("Cell" + k)).ToArray());
        SetSprites(summary, "noise", AsepriteLayer("TvSonuc", "Noise", 2, center, 80f));
        SetSprites(summary, "digits", AsepriteLayer("TvSonuc", "Digits", 10, center, 80f));
        SetSprites(summary, "titles", titles);
        SetSprites(summary, "snows", snows);
        screen.SetActive(false);
    }

    // Gece eşyaların işleri: sandık silahlar, kitaplık gelişimler, masa kaydet ve çık.
    static void BuildHomeNightUses(InputActionAsset input, Transform child, HomeCamera homeCam, GameObject chest, GameObject shelf, GameObject desk)
    {
        var upgrades = AssetDatabase.LoadAssetAtPath<UpgradeData>("Assets/Data/Upgrades.asset");
        var canvas = CreateCanvas();
        var labels = CreateLayer(canvas, "WorldLabels");
        var hud = CreateLayer(canvas, "HUD").gameObject.AddComponent<HubHud>();
        SetRefs(hud, ("orbIcon", GameSprite("IconOrb")));
        SetSprites(hud, "orbIcons", OrbIconSprites());
        var treeUI = CreateLayer(canvas, "WeaponTree").gameObject.AddComponent<WeaponTreeUI>();
        var middle = new Vector2(0.5f, 0.5f);
        Sprite Shelf(string layer) => AsepriteLayer("MenuRaf", layer, 1, middle, 1f)[0];
        SetRefs(treeUI, ("upgrades", upgrades), ("back", AsepriteLayer("MenuSandik", "Back", 1, middle, 1f)[0]), ("demoHero", ExistingFrames("Player", "Body", 4, 1)[0]));
        SetSprites(treeUI, "demoEnemy", ExistingFrames("Runner", "Body", 0, 4));
        SetSprites(treeUI, "orbIcons", OrbIconSprites());
        var upgradeUI = CreateLayer(canvas, "UpgradeStand").gameObject.AddComponent<UpgradeStandUI>();
        SetRefs(upgradeUI, ("upgrades", upgrades), ("back", Shelf("Back")), ("glow", Shelf("Light")));
        SetSprites(upgradeUI, "items", Enumerable.Range(0, 5).Select(i => Shelf("Item" + i)).ToArray());
        SetSprites(upgradeUI, "orbIcons", OrbIconSprites());
        SetRefs(CreateLayer(canvas, "Pause").gameObject.AddComponent<PauseMenu>(), ("treeUI", treeUI), ("upgradeUI", upgradeUI));
        var exitScreen = CreateLayer(canvas, "Exit").gameObject.AddComponent<ExitScreen>();

        GameObject Prompt(GameObject owner, float px, float py)
        {
            var prompt = CreatePrompt(owner, 0f);
            prompt.transform.position = HomePos(px, py);
            prompt.GetComponent<SpriteRenderer>().sortingOrder = 590;
            return prompt;
        }
        SetRefs(chest.AddComponent<WeaponTable>(), ("inputActions", input), ("player", child), ("treeUI", treeUI), ("prompt", Prompt(chest, 298, 146)));
        SetRefs(shelf.AddComponent<UpgradeStand>(), ("inputActions", input), ("player", child), ("ui", upgradeUI), ("prompt", Prompt(shelf, 44, 28)));
        SetRefs(desk.AddComponent<ExitDesk>(), ("inputActions", input), ("player", child), ("screen", exitScreen), ("prompt", Prompt(desk, 288, 70)));

        var orb = BuildSummaryOrb();
        BuildRunSummary(homeCam, hud, orb);
        CreateAudioManager();
        BuildHouse(input, child, labels, orb);
    }
}
