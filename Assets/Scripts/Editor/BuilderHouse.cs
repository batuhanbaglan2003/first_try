using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

// Öbür boyutun evi (5d): koridor, salon ve dört renk odası. Çizimler Ev*.aseprite (ev_odalar.py katman);
// her eşya ayrı katman, "Glow" ile bitenler ışıktan etkilenmez. Sayılar tuval pikselidir (sol üstten).
public static partial class PrototypeBuilder
{
    const int RoomChild = 0, RoomHall = 1, RoomLiving = 2, RoomKitchen = 3, RoomBath = 4, RoomParents = 5, RoomLaundry = 6;

    class HouseRoom
    {
        public string file;
        public float w, h;
        public Color ambient;
        public (string layer, float ground)[] items; // eşyanın yere bastığı satır
        public (string layer, int order)[] flat = { };  // duvardakiler: sabit sıra
        public string tapeOn;                         // kasetin üstünde durduğu eşya
        public Rect[] blocks;
        public float[] edge;                          // x, y, x, y...
        public (float x, float y, float rx, float ry, float r, float g, float b)[] lights;
        public Transform root;
        public Vector2 center;
        public Vector2 Pos(float x, float y) => center + new Vector2((x - w / 2f) / 16f, (h / 2f - y) / 16f);
        public Rect Area(float x, float y, float width, float height)
        {
            Vector2 a = Pos(x, y + height);
            return new Rect(a.x, a.y, width / 16f, height / 16f);
        }
        public Dictionary<string, GameObject> parts = new Dictionary<string, GameObject>();
    }

    static HouseRoom[] HouseRooms() => new[]
    {
        new HouseRoom
        {
            file = "EvKoridor", w = 560, h = 232, ambient = new Color(.66f, .64f, .92f),
            flat = new[] { ("DoorB", -900), ("DoorR", -900), ("ExitDoor", -900), ("SockR", -890), ("SockB", -890), ("SockY", -890), ("SockG", -890) },
            items = new[] { ("Phone", 114f), ("Shoes", 85f), ("DoorG", 214f), ("DoorY", 214f), ("TubeG", 203f), ("TubeY", 203f) },
            blocks = new[] { new Rect(246, 103, 40, 11), new Rect(520, 77, 24, 8), new Rect(84, 196, 8, 7), new Rect(324, 196, 8, 7) },
            edge = new float[] { 10, 109, 424, 109, 424, 77, 550, 77, 550, 193, 539, 204, 373, 204, 373, 216, 339, 216, 339, 204, 266, 204, 266, 216, 198, 216, 198, 204, 133, 204, 133, 216, 99, 216, 99, 204, 21, 204, 10, 193 },
            lights = new[]
            {
                (45f, 112f, 80f, 60f, .10f, .30f, .62f), (228f, 70f, 70f, 60f, .50f, .32f, .11f), (366f, 70f, 70f, 60f, .50f, .32f, .11f), (490f, 78f, 74f, 50f, .34f, .38f, .60f),
                (116f, 212f, 60f, 40f, .06f, .46f, .20f), (356f, 212f, 60f, 40f, .50f, .36f, .06f), (232f, 216f, 80f, 40f, .40f, .22f, .40f),
            },
        },
        new HouseRoom
        {
            file = "EvSalon", w = 340, h = 214, ambient = new Color(.70f, .68f, .90f),
            items = new[] { ("Arcade", 108f), ("ArcadeScreen", 108f), ("Buffet", 106f), ("CoffeeTable", 148f), ("Sofa", 183f), ("Armchair", 153f), ("FloorLamp", 188f) },
            blocks = new[] { new Rect(22, 94, 40, 14), new Rect(267, 94, 54, 12), new Rect(142, 134, 56, 14), new Rect(114, 164, 113, 19), new Rect(246, 134, 33, 19), new Rect(37, 184, 13, 5) },
            edge = new float[] { 10, 95, 95, 95, 95, 83, 246, 83, 246, 95, 330, 95, 330, 187, 319, 198, 21, 198, 10, 187 },
            lights = new[] { (43f, 134f, 96f, 70f, .58f, .36f, .10f), (80f, 48f, 60f, 50f, .36f, .23f, .07f), (42f, 60f, 54f, 60f, .26f, .20f, .60f), (170f, 86f, 60f, 44f, .24f, .18f, .46f), (300f, 70f, 54f, 54f, .24f, .18f, .16f) },
        },
        new HouseRoom
        {
            file = "EvMutfak", w = 268, h = 204, ambient = new Color(.76f, .70f, .84f), tapeOn = "Table",
            items = new[] { ("Counter", 89f), ("Fridge", 90f), ("ChairsBack", 125f), ("Table", 152f), ("ChairsFront", 170f) },
            blocks = new[] { new Rect(62, 79, 132, 10), new Rect(198, 79, 38, 11), new Rect(100, 126, 80, 22), new Rect(112, 118, 16, 8), new Rect(152, 118, 16, 8), new Rect(112, 160, 16, 9), new Rect(152, 160, 16, 9) },
            edge = new float[] { 10, 79, 258, 79, 258, 177, 247, 188, 21, 188, 10, 177 },
            lights = new[] { (140f, 124f, 110f, 74f, .52f, .38f, .06f), (108f, 60f, 60f, 60f, .10f, .14f, .34f), (35f, 84f, 50f, 40f, .12f, .14f, .40f) },
        },
        new HouseRoom
        {
            file = "EvBanyo", w = 220, h = 196, ambient = new Color(.76f, .76f, .90f), tapeOn = "Tub",
            items = new[] { ("Tub", 100f), ("Sink", 85f), ("Toilet", 92f), ("Basket", 147f) },
            blocks = new[] { new Rect(22, 77, 80, 23), new Rect(128, 77, 14, 8), new Rect(167, 77, 28, 15), new Rect(178, 136, 22, 11) },
            edge = new float[] { 10, 77, 210, 77, 210, 167, 199, 178, 127, 178, 127, 190, 93, 190, 93, 178, 21, 178, 10, 167 },
            lights = new[] { (62f, 80f, 100f, 66f, .05f, .18f, .36f), (110f, 188f, 50f, 36f, .30f, .24f, .44f), (136f, 36f, 40f, 34f, .24f, .28f, .34f) },
        },
        new HouseRoom
        {
            file = "EvYatak", w = 268, h = 204, ambient = new Color(.72f, .66f, .86f), tapeOn = "Bed",
            items = new[] { ("Bed", 134f), ("Nightstands", 89f), ("Wardrobe", 90f), ("Vanity", 89f), ("Stool", 105f) },
            blocks = new[] { new Rect(19, 79, 46, 11), new Rect(68, 79, 21, 10), new Rect(180, 79, 21, 10), new Rect(94, 79, 80, 55), new Rect(206, 79, 42, 10), new Rect(217, 97, 20, 8) },
            edge = new float[] { 10, 79, 258, 79, 258, 175, 247, 186, 151, 186, 151, 198, 117, 198, 117, 186, 21, 186, 10, 175 },
            lights = new[] { (134f, 112f, 84f, 50f, .32f, .08f, .10f), (78f, 60f, 60f, 54f, .56f, .34f, .12f), (191f, 60f, 60f, 54f, .56f, .34f, .12f), (134f, 196f, 50f, 36f, .28f, .22f, .44f) },
        },
        new HouseRoom
        {
            file = "EvCamasir", w = 220, h = 196, ambient = new Color(.70f, .72f, .88f), tapeOn = "Washers",
            items = new[] { ("Washers", 91f), ("Ironing", 86f), ("Basket", 159f), ("Plant", 157f) },
            blocks = new[] { new Rect(62, 77, 73, 14), new Rect(146, 77, 54, 9), new Rect(34, 148, 30, 11), new Rect(180, 150, 13, 7) },
            edge = new float[] { 10, 77, 210, 77, 210, 169, 199, 180, 21, 180, 10, 169 },
            lights = new[] { (79f, 80f, 96f, 66f, .08f, .48f, .22f), (35f, 84f, 50f, 40f, .14f, .16f, .42f), (176f, 40f, 60f, 50f, .20f, .20f, .24f) },
        },
    };

    static void BuildHouseRoom(HouseRoom room)
    {
        room.root = new GameObject(room.file).transform;
        room.root.position = room.center;
        var middle = new Vector2(0.5f, 0.5f);

        GameObject Part(string layer, int order)
        {
            GameObject go = null;
            foreach (bool glow in new[] { false, true })
            {
                var sprite = AsepriteLayer(room.file, glow ? layer + "Glow" : layer, 1, middle);
                if (sprite == null) continue;
                var part = new GameObject(glow ? layer + "Glow" : layer);
                part.transform.SetParent(go == null ? room.root : go.transform, false);
                var sr = part.AddComponent<SpriteRenderer>();
                sr.sprite = sprite[0];
                sr.sortingOrder = glow ? order + 1 : order;
                if (glow) sr.sharedMaterial = UnlitMaterial;
                go ??= part;
            }
            if (go == null) throw new System.Exception(room.file + ".aseprite katmanı yok: " + layer);
            room.parts[layer] = go;
            return go;
        }
        Part("Back", -1000);
        foreach (var (layer, order) in room.flat) Part(layer, order);
        foreach (var (layer, ground) in room.items)
            Part(layer, HomeRoom.Order(room.Pos(0f, ground).y) + (layer == "ArcadeScreen" ? 2 : 0));
        if (room.tapeOn != null) Part("Tape", room.parts[room.tapeOn].GetComponent<SpriteRenderer>().sortingOrder + 2);

        var flow = AsepriteLayer(room.file + "Akis", "Flow", 16, middle);
        if (flow != null)
        {
            Part("Cables", -996);
            AddFlow(room.root, flow);
        }

        var walls = new GameObject("Walls") { layer = LayerMask.NameToLayer("Wall") };
        walls.transform.SetParent(room.root, false);
        foreach (var r in room.blocks) AddBlock(room, walls, r);
        var points = new List<Vector2>();
        for (int i = 0; i < room.edge.Length; i += 2) points.Add(room.Pos(room.edge[i], room.edge[i + 1]) - room.center);
        points.Add(points[0]);
        walls.AddComponent<EdgeCollider2D>().points = points.ToArray();

        foreach (var l in room.lights)
        {
            float strength = Mathf.Max(l.r, l.g, l.b);
            var light = AddPointLight(room.root.gameObject, new Color(l.r / strength, l.g / strength, l.b / strength), (l.rx + l.ry) / 32f, strength * 1.3f);
            light.transform.position = room.Pos(l.x, l.y);
        }
    }

    static void AddBlock(HouseRoom room, GameObject owner, Rect r)
    {
        var box = owner.AddComponent<BoxCollider2D>();
        box.offset = room.Pos(r.center.x, r.center.y) - (Vector2)owner.transform.position;
        box.size = r.size / 16f;
    }

    // Kablolarda TV'den odalara akan sinyal
    static void AddFlow(Transform root, Sprite[] frames)
    {
        var sr = new GameObject("CableFlow").AddComponent<SpriteRenderer>();
        sr.transform.SetParent(root, false);
        sr.sprite = frames[0];
        sr.sortingOrder = -994;
        sr.sharedMaterial = UnlitMaterial;
        var flip = sr.gameObject.AddComponent<SpriteFlipbook>();
        SetSprites(flip, "frames", frames);
        var so = new SerializedObject(flip);
        so.FindProperty("fps").floatValue = 14f;
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // Kapının yanındaki tüp: camı ve dolgusu burada, çerçevesi çizimde. (px, py) camın ortası.
    static void AddDoorTube(HouseRoom hall, EnemyColor color, float px, float py, int order, InputActionAsset input, Transform child, RectTransform labels, SpriteRenderer orb)
    {
        const float height = 24f / 16f;
        Vector2 pos = hall.Pos(px, py);
        var root = new GameObject("Tube_" + color);
        root.transform.SetParent(hall.root, false);
        root.transform.position = pos;
        var glass = CreateBox("Glass", pos, new Vector2(6f / 16f, height), Hex("#1A1C30"), order);
        glass.transform.SetParent(root.transform, true);
        var fill = CreateBox("Fill", pos, new Vector2(6f / 16f, 0f), Color.white, order + 1).GetComponent<SpriteRenderer>();
        fill.transform.SetParent(root.transform, true);
        fill.sharedMaterial = UnlitMaterial;
        var tube = root.AddComponent<Tube>();
        SetRefs(tube, ("fill", fill), ("glow", AddPointLight(root, color.ToColor(), 2f, 0.4f)), ("uiLayer", labels));
        var so = new SerializedObject(tube);
        so.FindProperty("color").enumValueIndex = (int)color;
        so.FindProperty("innerHeight").floatValue = height;
        so.ApplyModifiedPropertiesWithoutUndo();
        var loader = glass.AddComponent<TubeLoader>();
        var prompt = CreatePrompt(glass, 0f);
        prompt.GetComponent<SpriteRenderer>().sortingOrder = 590;
        SetRefs(loader, ("inputActions", input), ("player", child), ("tube", tube), ("orbPrefab", orb), ("prompt", prompt));
        so = new SerializedObject(loader);
        so.FindProperty("range").floatValue = 2f; // üst duvardaki tüp yerden yüksekte
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    static void BuildHouse(InputActionAsset input, Transform child, RectTransform labels, SpriteRenderer orb)
    {
        var rooms = HouseRooms();
        for (int i = 0; i < rooms.Length; i++)
        {
            rooms[i].center = new Vector2(60f * (i + 1), 0f); // odalar birbirini görmeyecek kadar uzak
            BuildHouseRoom(rooms[i]);
        }
        HouseRoom hall = rooms[RoomHall - 1], living = rooms[RoomLiving - 1], kitchen = rooms[RoomKitchen - 1],
                  bath = rooms[RoomBath - 1], parents = rooms[RoomParents - 1], laundry = rooms[RoomLaundry - 1];

        // Tüpler: üst duvarda kapının sağında, altta kapının solunda
        AddDoorTube(hall, EnemyColor.Blue, 202, 80, -950, input, child, labels, orb);
        AddDoorTube(hall, EnemyColor.Red, 342, 80, -950, input, child, labels, orb);
        int front = HomeRoom.Order(hall.Pos(0f, 203).y) + 1;
        AddDoorTube(hall, EnemyColor.Green, 88, 186, front, input, child, labels, orb);
        AddDoorTube(hall, EnemyColor.Yellow, 328, 186, front, input, child, labels, orb);

        var leaves = new Object[4];
        leaves[(int)EnemyColor.Red] = hall.parts["DoorR"];
        leaves[(int)EnemyColor.Blue] = hall.parts["DoorB"];
        leaves[(int)EnemyColor.Yellow] = hall.parts["DoorY"];
        leaves[(int)EnemyColor.Green] = hall.parts["DoorG"];
        foreach (var (layer, x) in new[] { ("DoorG", 99f), ("DoorY", 339f) }) // alttakiler geçidi kapatır
        {
            hall.parts[layer].layer = LayerMask.NameToLayer("Wall");
            AddBlock(hall, hall.parts[layer], new Rect(x, 205, 34, 8));
        }

        GameObject Prompt(GameObject owner, Vector2 at)
        {
            var prompt = CreatePrompt(owner, 0f);
            prompt.transform.position = at;
            prompt.GetComponent<SpriteRenderer>().sortingOrder = 590;
            return prompt;
        }
        var exitDoor = hall.parts["ExitDoor"];
        var exit = exitDoor.AddComponent<HomeExit>();
        SetRefs(exit, ("inputActions", input), ("player", child), ("prompt", Prompt(exitDoor, hall.Pos(490, 20))));
        SetArray(exit, "pieces", hall.parts["SockR"], hall.parts["SockB"], hall.parts["SockY"], hall.parts["SockG"]);

        var arcade = living.parts["Arcade"];
        SetRefs(arcade.AddComponent<ArcadeTable>(), ("inputActions", input), ("player", child), ("prompt", Prompt(arcade, living.Pos(42, 60))),
            ("screen", living.parts["ArcadeScreen"].GetComponent<SpriteRenderer>()));

        // Kararma perdesi kameranın önünde
        var cam = Camera.main != null && Camera.main.gameObject.scene == child.gameObject.scene ? Camera.main : null;
        foreach (var go in child.gameObject.scene.GetRootGameObjects())
            if (go.TryGetComponent<HomeCamera>(out var hc)) cam = hc.GetComponent<Camera>();
        var fade = CreateBox("Fade", Vector2.zero, new Vector2(60f, 40f), Hex("#0E0B16"), 32000);
        fade.transform.SetParent(cam.transform, false);
        fade.transform.localPosition = new Vector3(0f, 0f, 5f);
        fade.GetComponent<SpriteRenderer>().sharedMaterial = UnlitMaterial;
        fade.SetActive(false);

        Light2D global = null;
        foreach (var go in child.gameObject.scene.GetRootGameObjects())
            if (go.TryGetComponent<Light2D>(out var l) && l.lightType == Light2D.LightType.Global) global = l;

        var house = new GameObject("House").AddComponent<HomeHouse>();
        SetRefs(house, ("child", child.GetComponent<HomeChild>()), ("cam", cam.GetComponent<HomeCamera>()), ("globalLight", global), ("fade", fade.GetComponent<SpriteRenderer>()));
        SetArray(house, "leaves", leaves);

        var so = new SerializedObject(house);
        var list = so.FindProperty("rooms");
        list.arraySize = rooms.Length + 1;
        void SetRoom(int i, Vector2 center, Vector2 half, Color ambient)
        {
            var p = list.GetArrayElementAtIndex(i);
            p.FindPropertyRelative("center").vector2Value = center;
            p.FindPropertyRelative("halfSize").vector2Value = half;
            p.FindPropertyRelative("ambient").colorValue = ambient;
        }
        SetRoom(RoomChild, Vector2.zero, new Vector2(HomeCanvasW, HomeCanvasH) / 32f, global.color);
        for (int i = 0; i < rooms.Length; i++) SetRoom(i + 1, rooms[i].center, new Vector2(rooms[i].w, rooms[i].h) / 32f, rooms[i].ambient);

        var doors = so.FindProperty("doors");
        doors.arraySize = 0;
        void AddDoor(int from, int to, Rect area, Vector2 dir, Vector2 spawn, int color = -1)
        {
            var p = doors.GetArrayElementAtIndex(doors.arraySize++);
            p.FindPropertyRelative("from").intValue = from;
            p.FindPropertyRelative("to").intValue = to;
            p.FindPropertyRelative("area").rectValue = area;
            p.FindPropertyRelative("dir").vector2Value = dir;
            p.FindPropertyRelative("spawn").vector2Value = spawn;
            p.FindPropertyRelative("color").intValue = color;
        }
        Vector2 up = Vector2.up, down = Vector2.down;
        Vector2 childDoor = HomePos(149, 228);
        AddDoor(RoomChild, RoomHall, new Rect(childDoor.x, childDoor.y - 1f, 34f / 16f, 1.6f), down, hall.Pos(45, 121));
        AddDoor(RoomHall, RoomChild, hall.Area(34, 108, 22, 12), up, HomePos(166, 214));
        AddDoor(RoomHall, RoomBath, hall.Area(170, 108, 22, 12), up, bath.Pos(110, 176), (int)EnemyColor.Blue);
        AddDoor(RoomBath, RoomHall, bath.Area(93, 181, 34, 24), down, hall.Pos(181, 121));
        AddDoor(RoomHall, RoomParents, hall.Area(310, 108, 22, 12), up, parents.Pos(134, 184), (int)EnemyColor.Red);
        AddDoor(RoomParents, RoomHall, parents.Area(117, 189, 34, 24), down, hall.Pos(321, 121));
        AddDoor(RoomHall, RoomLaundry, hall.Area(99, 207, 34, 24), down, laundry.Pos(35, 89), (int)EnemyColor.Green);
        AddDoor(RoomLaundry, RoomHall, laundry.Area(24, 76, 22, 12), up, hall.Pos(116, 202));
        AddDoor(RoomHall, RoomKitchen, hall.Area(339, 207, 34, 24), down, kitchen.Pos(35, 91), (int)EnemyColor.Yellow);
        AddDoor(RoomKitchen, RoomHall, kitchen.Area(24, 78, 22, 12), up, hall.Pos(356, 202));
        AddDoor(RoomHall, RoomLiving, hall.Area(198, 207, 68, 24), down, living.Pos(170, 95));
        AddDoor(RoomLiving, RoomHall, living.Area(148, 82, 44, 12), up, hall.Pos(232, 203));
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    static void SetArray(Object target, string field, params Object[] values)
    {
        var so = new SerializedObject(target);
        var p = so.FindProperty(field);
        p.arraySize = values.Length;
        for (int i = 0; i < values.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = values[i];
        so.ApplyModifiedPropertiesWithoutUndo();
    }
}
