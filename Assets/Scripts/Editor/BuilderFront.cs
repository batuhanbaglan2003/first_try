using UnityEditor;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

// Gerçek evin öbür yerleri (5d): koridor ve ev önü, açılışın kargo sahnesi (HomeCargo).
// Çizimler EvGercek (ev_gercek.py), sokak ve Ev* parçaları (sokak_oyun.py). Sokağın kendisi BuilderStreet.cs'te.
public static partial class PrototypeBuilder
{
    static void BuildRealHouse(InputActionAsset input, HomeChild child, HomeCamera homeCam, Transform root, SpriteRenderer screen, Light2D tvLight,
        Light2D global, GameObject cushion, GameObject padFloor, GameObject padCable)
    {
        var center = new Vector2(0.5f, 0.5f);
        var foot = new Vector2(0.5f, 0f);
        var hall = new HouseRoom
        {
            file = "EvGercek", moves = "EvKoridorOyun", w = 660, h = 262, ambient = new Color(.80f, .72f, .82f),
            flat = new[] { ("FrontDoor", -900) },
            items = new[] { ("PhoneTable", 114f, 0), ("Shoes", 84f, 0) },
            blocks = new[] { new Rect(430, 105, 40, 9), new Rect(380, 77, 28, 7), new Rect(112, 175, 13, 7), new Rect(538, 175, 13, 7) },
            edge = new float[] { 10, 169, 130, 169, 130, 105, 270, 105, 270, 77, 420, 77, 420, 105, 530, 105, 530, 169, 650, 169, 650, 223, 639, 234, 21, 234, 10, 223 },
            lights = new[]
            {
                (474f, 62f, 60f, 50f, .50f, .32f, .10f), (220f, 62f, 60f, 50f, .50f, .32f, .10f), (80f, 128f, 60f, 54f, .50f, .32f, .10f), (578f, 128f, 60f, 54f, .50f, .32f, .10f),
                (157f, 110f, 60f, 46f, .40f, .26f, .10f), (345f, 84f, 60f, 44f, .36f, .22f, .14f),
            },
        };
        var yard = StreetRoom();
        var rooms = new[] { hall, yard };
        for (int i = 0; i < rooms.Length; i++)
        {
            rooms[i].center = new Vector2(i == 0 ? 60f : 200f, 0f); // sokak 95 birim, koridora değmesin
            BuildHouseRoom(rooms[i], i == 0 ? 1.3f : StreetGlow);
        }
        yard.parts["Door1"].GetComponent<SpriteRenderer>().sharedMaterial = UnlitMaterial; // içerinin ışığı çizimde
        BuildStreet(yard, input, child.transform);

        var kid = child.transform;
        AddToy(hall, "Phone 8", 114f, 2, new Rect(430, 105, 24, 9), 441, 60, input, kid, new ToySpec
        {
            start = "1 2 1 2 1 2 1 2 1 2 0*8 1 2 1 2 1 2 1 2 1 2 0*4 3*2 4", fps = 14f, loop = "5 6 7 6", loopFps = 10f, loopTime = 1.6f, end = "4*2 3 0",
        });
        AddToy(hall, "Coats 25", 0f, -940, new Rect(278, 70, 32, 8), 295, 14, input, kid, new ToySpec { start = "1-24" });
        AddToy(hall, "PlantL 9", 182f, 0, new Rect(112, 175, 13, 7), 118, 146, input, kid, new ToySpec { start = "1-8" });
        AddToy(hall, "PlantR 9", 182f, 0, new Rect(538, 175, 13, 7), 544, 146, input, kid, new ToySpec { start = "1-8" });

        AddHallToys(hall, false, input, kid);

        var canvas = CreateCanvas();
        var talk = CreateLayer(canvas, "GuideTalk").gameObject.AddComponent<GuideTalk>(); // yalnız son sahnede
        SetTalkFaces(talk);
        SetSprites(talk, "kidFaces", AsepriteLayer("HomeCocukYuzRenk", "Face", 18, center));
        CreateLayer(canvas, "Pause").gameObject.AddComponent<PauseMenu>();
        CreateAudioManager();

        var so = MakeHouse(kid, rooms, new Object[0], out _);
        Vector2 up = Vector2.up, down = Vector2.down;
        Vector2 childDoor = HomePos(149, 228);
        AddHouseDoor(so, 0, 1, new Rect(childDoor.x, childDoor.y - 1f, 34f / 16f, 1.6f), down, hall.Pos(157, 117));
        AddHouseDoor(so, 1, 0, hall.Area(146, 104, 22, 12), up, HomePos(166, 214));
        AddHouseDoor(so, 1, 2, hall.Area(331, 76, 28, 12), up, yard.Pos(StreetHome + 200, 160));
        AddHouseDoor(so, 2, 1, yard.Area(StreetHome + 186, 136, 28, 14), up, hall.Pos(345, 92));
        so.ApplyModifiedPropertiesWithoutUndo();

        // Kargo sahnesi
        var cargo = new GameObject("Cargo").AddComponent<HomeCargo>();
        SpriteRenderer Add(string name, Sprite sprite, int order, bool lit, Transform parent = null)
        {
            var sr = new GameObject(name).AddComponent<SpriteRenderer>();
            sr.transform.SetParent(parent != null ? parent : cargo.transform, false);
            sr.sprite = sprite;
            sr.sortingOrder = order;
            if (!lit) sr.sharedMaterial = UnlitMaterial;
            return sr;
        }
        Sprite[] Load(string file, int count, Vector2 pivot, string layer = "Body") =>
            AsepriteLayer(file, layer, count, pivot) ?? throw new System.Exception(file + ".aseprite katmanı yok: " + layer);
        Sprite[] vans = Load("EvArac", 5, foot), couriers = Load("EvKurye", 18, foot);
        var van = Add("Van", vans[0], 0, true);
        var smoke = Load("EvDuman", 36, center);
        var puff = Add("Smoke", smoke[0], -950, false);
        puff.transform.position = yard.Pos(StreetHome + 258f, 0f);
        var flip = puff.gameObject.AddComponent<SpriteFlipbook>();
        SetSprites(flip, "frames", smoke);
        var flipSo = new SerializedObject(flip);
        flipSo.FindProperty("fps").floatValue = 5f;
        flipSo.ApplyModifiedPropertiesWithoutUndo();

        var boxes = Load("EvPaket", 4, foot, "Box");
        HomeParcel Parcel(string name, Vector2 at, Rect zone, Vector2 prompt, int step)
        {
            var sr = Add(name, step == HomeCargo.Delivery ? boxes[0] : null, HomeRoom.Order(at.y), true);
            sr.transform.position = at;
            var use = sr.gameObject.AddComponent<HomeParcel>();
            var key = CreatePrompt(sr.gameObject, 0f);
            key.transform.position = prompt;
            key.GetComponent<SpriteRenderer>().sortingOrder = 590;
            SetRefs(use, ("inputActions", input), ("player", kid), ("prompt", key));
            var p = new SerializedObject(use);
            p.FindProperty("zone").rectValue = zone;
            p.FindProperty("step").intValue = step;
            p.ApplyModifiedPropertiesWithoutUndo();
            return use;
        }
        Vector2 spot = HomePos(118f, 116f); // sehpanın önü
        var parcel = Parcel("Parcel", yard.Pos(StreetHome + 217f, 163f), yard.Area(StreetHome + 206, 152, 22, 9), yard.Pos(StreetHome + 217f, 136f), HomeCargo.Delivery);
        var drop = Parcel("Drop", spot, new Rect(spot.x, spot.y, 24f / 16f, 0.5f), HomePos(130f, 56f), HomeCargo.Carry);
        // Sehpanın önünde sırayla: kutuyu aç, kaseti tak, TV'yi aç
        HomeParcel Stage(string name, float x, float width, Vector2 prompt, int step) =>
            Parcel(name, HomePos(x, 104f), new Rect(HomePos(x - width / 2f, 104f), new Vector2(width / 16f, 0.3f)), prompt, step);
        var open = Stage("OpenBox", 129f, 22f, HomePos(130f, 56f), HomeCargo.Open);
        var insert = Stage("InsertTape", 206f, 26f, HomePos(206f, 50f), HomeCargo.Insert);
        var switchOn = Stage("SwitchOn", 166f, 28f, HomePos(166f, 30f), HomeCargo.SwitchOn);
        var tape = Add("Case", Load("EvKaset", 1, center, "Case")[0], 595, false);
        var held = Add("Held", Load("EvKucak", 1, center, "Held")[0], 0, true);
        var target = BuildHomeTarget(cargo.transform, kid, homeCam.GetComponent<Camera>());
        var boxLight = AddPointLight(parcel.gameObject, Hex("#A8D4FF"), 2.4f, 1f);
        boxLight.transform.position = yard.Pos(StreetHome + 217f, 150f);
        var doorLight = AddPointLight(cargo.gameObject, Hex("#FFC880"), 3.4f, 1.4f);
        doorLight.transform.position = yard.Pos(StreetHome + 200f, 158f);
        var noBox = Load("HomeAcilis", 1, center, "NoBox")[0];
        var shelfBox = Add("ShelfBox", noBox, HomeRoom.Order(HomePos(0f, 100f).y) + 2, true, root);
        var empty = Add("ConEmpty", AsepriteLayer("HomeDonus", "ConEmpty", 2, center)[0], HomeRoom.Order(HomePos(0f, 100f).y) + 2, true, root);

        SetRefs(cargo, ("child", child), ("cam", homeCam), ("house", Object.FindAnyObjectByType<HomeHouse>()), ("van", van), ("courier", Add("Courier", couriers[0], 0, true)),
            ("door", yard.parts["Door1"].GetComponent<SpriteRenderer>()), ("parcel", parcel), ("drop", drop), ("shelfBox", shelfBox), ("noBox", noBox), ("closedBox", Load("HomeAcilis", 1, center, "Closed")[0]), ("emptyConsole", empty.gameObject),
            ("open", open), ("insert", insert), ("switchOn", switchOn), ("seat", cushion.GetComponent<HomeSeat>()), ("target", target), ("parcelLight", boxLight), ("doorLight", doorLight), ("tape", tape), ("held", held));
        SetSprites(cargo, "vanFrames", vans);
        SetSprites(cargo, "courierFrames", couriers);
        SetSprites(cargo, "parcelFrames", boxes);
        SetSprites(cargo, "doorFrames", new[] { Load("EvOnu", 1, center, "Door1")[0], Load("EvOnu", 1, center, "Door2")[0], Load("EvOnu", 1, center, "Door3")[0] });
        SetRefs(cargo, ("gameScreen", screen.gameObject), ("tvLight", tvLight.gameObject), ("pull", BuildPull(child, homeCam, tvLight, global, cushion, padFloor, padCable)));
        var c = new SerializedObject(cargo);
        c.FindProperty("yard").vector2Value = yard.Pos(StreetHome, 0f);
        foreach (var (field, at) in new[] { ("boxTop", HomePos(130f, 62f)), ("consoleTop", HomePos(209f, 62f)), ("tvTop", HomePos(166f, 38f)), ("seatTop", HomePos(166f, 131f)) })
            c.FindProperty(field).vector2Value = at;
        c.FindProperty("hallStart").vector2Value = hall.Pos(345f, 92f);
        c.ApplyModifiedPropertiesWithoutUndo();
        BuildEnding(child, homeCam, root, yard, talk, global, tvLight, doorLight, empty.gameObject);
    }

    // Son sahne (HomeEnding); çizimler son_oyun.py
    static void BuildEnding(HomeChild child, HomeCamera cam, Transform root, HouseRoom yard, GuideTalk talk, Light2D global, Light2D tvLight, Light2D doorLight, GameObject emptyConsole)
    {
        var center = new Vector2(0.5f, 0.5f);
        var ending = new GameObject("Ending").AddComponent<HomeEnding>();
        int tv = HomeRoom.Order(HomePos(0f, 100f).y);
        Vector2 screen = HomePos(166.5f, 59.5f);
        Sprite One(string layer) => AsepriteLayer("SonKaset", layer, 1, center)[0];
        Sprite[] Tv(string layer) => AsepriteLayer("SonEkran", layer, 8, center, 64f);
        SpriteRenderer Add(string name, Sprite sprite, int order, Vector2 at, bool lit = false)
        {
            var sr = new GameObject(name).AddComponent<SpriteRenderer>();
            sr.transform.SetParent(ending.transform, false);
            sr.transform.position = at;
            sr.sprite = sprite;
            sr.sortingOrder = order;
            if (!lit) sr.sharedMaterial = UnlitMaterial;
            return sr;
        }
        var views = Tv("View");
        var view = Add("View", views[0], tv + 9, screen);
        var thumb = Add("Thumb", Tv("Thumb")[0], tv + 10, screen);
        thumb.transform.SetParent(view.transform, true);
        SetRefs(ending, ("child", child), ("cam", cam), ("house", Object.FindAnyObjectByType<HomeHouse>()), ("room", root.GetComponent<HomeRoom>()), ("talk", talk),
            ("globalLight", global), ("tvLight", tvLight), ("doorLight", doorLight), ("tapeLight", AddPointLight(ending.gameObject, Hex("#FFE2B0"), 2.6f, 0.8f)),
            ("door", yard.parts["Door1"].GetComponent<SpriteRenderer>()), ("tape", Add("Tape", null, 595, Vector2.zero, true)),
            ("yardSky", yard.parts["Back"].transform.Find("BackGlow").GetComponent<SpriteRenderer>()),
            ("console", Add("ConsoleTape", AsepriteLayer("HomeKasetTak", "ConD", 1, center)[0], tv + 3, Vector2.zero, true)),
            ("view", view), ("glass", Add("Glass", Tv("Glass")[0], tv + 12, screen)), ("thumb", thumb), ("far", Add("FarScreen", null, tv + 9, Vector2.zero)),
            ("openDoor", AsepriteLayer("EvOnu", "Door3", 1, center)[0]), ("bigTape", One("Big")), ("smallTape", One("Dusty")), ("greyTape", One("Grey")), ("list", Tv("List")[0]), ("emptyConsole", emptyConsole));
        SetSprites(ending, "views", views);
        SetSprites(ending, "fars", AsepriteLayer("SonEkranUzak", "View", 2, center));
        SetSprites(ending, "snows", AsepriteLayer("HomePilotKar", "Snow", 4, center));
        SetSprites(ending, "dust", AsepriteLayer("EvBits", "DustGlow", 4, center));
        var so = new SerializedObject(ending);
        so.FindProperty("yard").vector2Value = yard.Pos(StreetHome, 0f);
        foreach (var (field, at) in new[]
        {
            ("roomStart", HomePos(120f, 134f)), ("box", HomePos(127f, 60f)), ("overHead", HomePos(120f, 95f)), ("consoleSlot", HomePos(204f, 69f)), ("consoleFront", HomePos(204f, 114f)),
            ("seatFront", HomePos(168f, 146f)), ("seat", HomePos(166f, 136f)), ("screenCenter", HomePos(166f, 60f)), ("look", HomePos(166f, 86f)),
        }) so.FindProperty(field).vector2Value = at;
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // İçeri çekilme (HomePull); çizimler cekilme_oyun.py
    static HomePull BuildPull(HomeChild child, HomeCamera cam, Light2D tvLight, Light2D global, GameObject cushion, GameObject padFloor, GameObject padCable)
    {
        var center = new Vector2(0.5f, 0.5f);
        var pull = new GameObject("Pull").AddComponent<HomePull>();
        Sprite[] Load(string file, string layer, int count) =>
            AsepriteLayer(file, layer, count, center, gaps: true) ?? throw new System.Exception(file + ".aseprite katmanı yok: " + layer);
        SpriteRenderer Add(string name, int order, bool lit = false)
        {
            var sr = new GameObject(name).AddComponent<SpriteRenderer>();
            sr.transform.SetParent(pull.transform, false);
            sr.sortingOrder = order;
            if (!lit) sr.sharedMaterial = UnlitMaterial;
            return sr;
        }
        int seat = HomeRoom.Order(HomePos(0f, 136f).y);
        var screen = Add("Screen", HomeRoom.Order(HomePos(0f, 100f).y) + 8);
        screen.transform.position = HomePos(166.5f, 61f);
        var fan = new GameObject("Fan").AddComponent<Light2D>();
        fan.transform.SetParent(pull.transform, false);
        fan.lightType = Light2D.LightType.Sprite;
        fan.lightCookieSprite = Load("HomeCekilmeIsik", "Fan", 1)[0];
        fan.intensity = 0f;
        var rug = Add("Rug", -600, true);
        rug.sprite = Load("HomeCekilmeHali", "Rug", 1)[0];
        SetRefs(pull, ("rug", rug), ("child", child), ("cam", cam), ("screen", screen), ("back", Add("Back", seat - 2)), ("kid", Add("Kid", seat, true)), ("front", Add("Front", seat + 2)),
            ("fan", fan), ("tvLight", tvLight), ("globalLight", global), ("cushion", cushion), ("padFloor", padFloor), ("padCable", padCable));
        SetSprites(pull, "snows", Load("HomePilotKar", "Snow", 4));
        SetSprites(pull, "swirls", Load("HomeCekilmeEkran", "Swirl", 12));
        SetSprites(pull, "closes", Load("HomeCekilmeKapan", "Close", 6));
        SetSprites(pull, "backs", Load("HomeCekilme", "Back", 94));
        SetSprites(pull, "kids", Load("HomeCekilmeCocuk", "Body", 46));
        SetSprites(pull, "fronts", Load("HomeCekilme", "Front", 94));
        var so = new SerializedObject(pull);
        so.FindProperty("look").vector2Value = HomePos(166f, 96f);
        so.ApplyModifiedPropertiesWithoutUndo();
        return pull;
    }
}
