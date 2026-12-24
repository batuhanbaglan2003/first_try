using UnityEditor;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

// Gerçek evin öbür yerleri (5d): koridor ve ev önü, açılışın kargo sahnesi (HomeCargo).
// Çizimler EvGercek (ev_gercek.py), EvOnu ve Ev* parçaları (ev_onu_oyun.py). Ev önünün ışığı çizimin içindedir.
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
        // y'ler tuval pikseli: çizimdeki satır + 14 (üstteki gök payı)
        var yard = new HouseRoom
        {
            file = "EvOnu", w = 400, h = 270, ambient = new Color(.86f, .76f, .90f),
            items = new[] { ("Bike", 157f, 0), ("Tree", 190f, 0), ("BushA", 182f, 0), ("BushB", 190f, 0), ("BushC", 172f, 0), ("Fence", 208f, 0), ("Mailbox", 215f, 0), ("Lamp", 224f, 0) },
            flat = new[] { ("Door1", -900) },
            blocks = new[] { new Rect(35, 184, 18, 7), new Rect(332, 174, 40, 9), new Rect(361, 182, 34, 9), new Rect(81, 166, 22, 7) },
            edge = new float[] { 4, 160, 168, 160, 168, 153, 184, 153, 184, 134, 216, 134, 216, 153, 232, 153, 232, 160, 396, 160, 396, 203, 4, 203 },
            lights = new[] { (228f, 114f, 60f, 56f, .62f, .40f, .14f), (333f, 214f, 66f, 40f, .30f, .24f, .12f) },
        };
        var rooms = new[] { hall, yard };
        for (int i = 0; i < rooms.Length; i++)
        {
            rooms[i].center = new Vector2(60f * (i + 1), 0f);
            BuildHouseRoom(rooms[i]);
        }
        foreach (var sr in yard.root.GetComponentsInChildren<SpriteRenderer>()) sr.sharedMaterial = UnlitMaterial;

        var kid = child.transform;
        AddToy(hall, "Phone 8", 114f, 2, new Rect(430, 105, 24, 9), 441, 60, input, kid, new ToySpec
        {
            start = "1 2 1 2 1 2 1 2 1 2 0*8 1 2 1 2 1 2 1 2 1 2 0*4 3*2 4", fps = 14f, loop = "5 6 7 6", loopFps = 10f, loopTime = 1.6f, end = "4*2 3 0",
        });
        AddToy(hall, "Coats 25", 0f, -940, new Rect(278, 70, 32, 8), 295, 14, input, kid, new ToySpec { start = "1-24" });
        AddToy(hall, "PlantL 9", 182f, 0, new Rect(112, 175, 13, 7), 118, 146, input, kid, new ToySpec { start = "1-8" });
        AddToy(hall, "PlantR 9", 182f, 0, new Rect(538, 175, 13, 7), 544, 146, input, kid, new ToySpec { start = "1-8" });

        var canvas = CreateCanvas();
        CreateLayer(canvas, "Pause").gameObject.AddComponent<PauseMenu>();
        CreateAudioManager();

        var so = MakeHouse(kid, rooms, new Object[0], out _);
        Vector2 up = Vector2.up, down = Vector2.down;
        Vector2 childDoor = HomePos(149, 228);
        AddHouseDoor(so, 0, 1, new Rect(childDoor.x, childDoor.y - 1f, 34f / 16f, 1.6f), down, hall.Pos(157, 117));
        AddHouseDoor(so, 1, 0, hall.Area(146, 104, 22, 12), up, HomePos(166, 214));
        AddHouseDoor(so, 1, 2, hall.Area(331, 76, 28, 12), up, yard.Pos(200, 160));
        AddHouseDoor(so, 2, 1, yard.Area(186, 136, 28, 14), up, hall.Pos(345, 92));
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
        Sprite[] vans = Load("EvArac", 6, foot), couriers = Load("EvKurye", 18, foot), rings = Load("EvZil", 4, center);
        var van = Add("Van", vans[0], 0, true);
        var beam = Add("Beam", Load("EvFar", 1, center)[0], HomeRoom.Order(yard.Pos(0f, 259f).y) - 1, false, van.transform);
        beam.transform.localPosition = new Vector3((-52f - 35.5f) / 16f, 13f / 16f, 0f);
        var ring = Add("Ring", rings[0], 500, false);
        ring.transform.position = yard.Pos(176.5f, 121f);
        var smoke = Load("EvDuman", 36, center);
        var puff = Add("Smoke", smoke[0], -950, false);
        puff.transform.position = yard.Pos(258f, 0f);
        var flip = puff.gameObject.AddComponent<SpriteFlipbook>();
        SetSprites(flip, "frames", smoke);
        var flipSo = new SerializedObject(flip);
        flipSo.FindProperty("fps").floatValue = 5f;
        flipSo.ApplyModifiedPropertiesWithoutUndo();

        var closed = Load("EvPaket", 1, foot, "Closed")[0];
        HomeParcel Parcel(string name, Vector2 at, Rect zone, Vector2 prompt, int step)
        {
            var sr = Add(name, closed, HomeRoom.Order(at.y), true);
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
        var parcel = Parcel("Parcel", yard.Pos(217f, 163f), yard.Area(208, 152, 18, 9), yard.Pos(217f, 138f), HomeCargo.Delivery);
        var drop = Parcel("Drop", spot, new Rect(spot.x, spot.y, 24f / 16f, 0.5f), HomePos(130f, 56f), HomeCargo.Carry);
        var noBox = Load("HomeAcilis", 1, center, "NoBox")[0];
        var shelfBox = Add("ShelfBox", noBox, HomeRoom.Order(HomePos(0f, 100f).y) + 2, true, root);
        var empty = Add("ConEmpty", AsepriteLayer("HomeDonus", "ConEmpty", 2, center)[0], HomeRoom.Order(HomePos(0f, 100f).y) + 2, true, root);

        SetRefs(cargo, ("child", child), ("cam", homeCam), ("house", Object.FindAnyObjectByType<HomeHouse>()), ("van", van), ("courier", Add("Courier", couriers[0], 0, true)),
            ("door", yard.parts["Door1"].GetComponent<SpriteRenderer>()), ("ring", ring), ("parcel", parcel), ("drop", drop), ("shelfBox", shelfBox), ("noBox", noBox), ("closedBox", Load("HomeAcilis", 1, center, "Closed")[0]), ("emptyConsole", empty.gameObject));
        SetSprites(cargo, "vanFrames", vans);
        SetSprites(cargo, "courierFrames", couriers);
        SetSprites(cargo, "ringFrames", rings);
        SetSprites(cargo, "doorFrames", new[] { Load("EvOnu", 1, center, "Door1")[0], Load("EvOnu", 1, center, "Door2")[0], Load("EvOnu", 1, center, "Door3")[0] });
        SetRefs(cargo, ("gameScreen", screen.gameObject), ("tvLight", tvLight.gameObject), ("pull", BuildPull(child, homeCam, tvLight, global, cushion, padFloor, padCable)));
        var c = new SerializedObject(cargo);
        c.FindProperty("yard").vector2Value = yard.Pos(0f, 0f);
        c.FindProperty("hallStart").vector2Value = hall.Pos(345f, 92f);
        c.ApplyModifiedPropertiesWithoutUndo();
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
