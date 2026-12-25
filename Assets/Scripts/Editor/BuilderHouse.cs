using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

// Öbür boyutun evi (5d): koridor, salon ve dört renk odası. Çizimler Ev*.aseprite (ev_katman.py);
// her eşya ayrı katman, "Glow" ile bitenler ışıktan etkilenmez. Sayılar tuval pikselidir (sol üstten).
public static partial class PrototypeBuilder
{
    const int RoomChild = 0, RoomHall = 1, RoomLiving = 2, RoomKitchen = 3, RoomBath = 4, RoomParents = 5, RoomLaundry = 6;

    class HouseRoom
    {
        public string file, moves; // moves: kıpırdayan eşyaların dosyası başka evdense
        public float w, h;
        public Color ambient;
        public (string layer, float ground, int plus)[] items; // eşyanın yere bastığı satır; plus: aynı yerdekilerden öndeki
        public (string layer, int order)[] flat = { };  // duvardakiler: sabit sıra
        public (Rect zone, float x, float y)? cassette;  // saklı kaset: eşyanın yerdeki alanı, E işaretinin yeri
        public (int frames, float ground, int plus) hide; // kaset saklayan eşya (Ev*Oyun "Hide"); ground 0: duvarda
        public List<Light2D> lamps = new List<Light2D>();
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

    // Öbür boyutun ortak karanlığı ve lambalarının gücü (çocuğun odasıyla aynı: ışık adaları)
    static readonly Color HouseNight = new Color(.20f, .21f, .27f);
    const float HouseNightGlow = 3f;

    static HouseRoom[] HouseRooms() => new[]
    {
        // Kademeli koridor: her renkli kapı kendi duvarında (soldan yeşil, çocuğun odası, mavi, dış kapı, kırmızı, sarı)
        new HouseRoom
        {
            file = "EvKoridor", w = 660, h = 262, ambient = HouseNight,
            flat = new[] { ("ExitDoor", -900), ("SockR", -890), ("SockB", -890), ("SockY", -890), ("SockG", -890), ("Seam", -889),
                ("CableB", -997), ("CableR", -997), ("CableG", -997), ("CableY", -997) },
            items = new[] { ("PhoneTable", 114f, 0), ("Shoes", 84f, 0) },
            blocks = new[] { new Rect(430, 105, 40, 9), new Rect(380, 77, 28, 7), new Rect(112, 175, 13, 7), new Rect(538, 175, 13, 7) },
            edge = new float[] { 10, 169, 130, 169, 130, 105, 270, 105, 270, 77, 420, 77, 420, 105, 530, 105, 530, 169, 650, 169, 650, 223, 639, 234, 379, 234, 379, 246, 311, 246, 311, 234, 21, 234, 10, 223 },
            lights = new[]
            {
                (157f, 112f, 80f, 56f, .12f, .26f, .50f), (345f, 80f, 80f, 50f, .26f, .34f, .50f), (474f, 62f, 60f, 50f, .48f, .32f, .10f), (220f, 62f, 60f, 50f, .48f, .32f, .10f),
                (80f, 128f, 60f, 54f, .48f, .32f, .10f), (578f, 128f, 60f, 54f, .48f, .32f, .10f), (345f, 244f, 80f, 44f, .24f, .28f, .36f),
                (200f, 180f, 110f, 80f, .16f, .17f, .20f), (345f, 160f, 110f, 80f, .16f, .17f, .20f), (490f, 180f, 110f, 80f, .16f, .17f, .20f),
            },
        },
        new HouseRoom
        {
            file = "EvSalon", w = 340, h = 214, ambient = HouseNight,
            items = new[] { ("Arcade", 108f, 0), ("ArcadeScreen", 108f, 2), ("Buffet", 104f, 0), ("CoffeeTable", 168f, 0), ("Sofa", 134f, 0), ("Throw", 134f, 4), ("Armchair", 146f, 0) },
            blocks = new[] { new Rect(22, 95, 40, 13), new Rect(267, 94, 54, 10), new Rect(142, 153, 56, 14), new Rect(122, 121, 96, 12), new Rect(239, 133, 44, 12), new Rect(97, 129, 13, 5) },
            edge = new float[] { 10, 95, 95, 95, 95, 83, 246, 83, 246, 95, 330, 95, 330, 187, 319, 198, 21, 198, 10, 187 },
            lights = new[] { (104f, 96f, 90f, 66f, .54f, .35f, .10f), (80f, 48f, 60f, 50f, .36f, .23f, .07f), (42f, 60f, 54f, 60f, .20f, .26f, .54f), (170f, 86f, 60f, 44f, .20f, .26f, .42f), (300f, 70f, 54f, 54f, .24f, .18f, .16f), (190f, 160f, 110f, 80f, .17f, .16f, .17f) },
        },
        // Renk odalarında ilk ışık odanın rengidir: kaset alınınca söner
        new HouseRoom
        {
            file = "EvMutfak", w = 268, h = 204, ambient = HouseNight, cassette = (new Rect(138, 130, 80, 24), 178f, 104f),
            items = new[] { ("Counter", 92f, 0), ("ChairsBack", 130f, 0), ("Table", 156f, 0), ("ChairsFront", 176f, 0) }, hide = (6, 156f, 2),
            blocks = new[] { new Rect(18, 79, 228, 13), new Rect(138, 130, 80, 24), new Rect(150, 122, 16, 8), new Rect(190, 122, 16, 8), new Rect(150, 166, 16, 9), new Rect(190, 166, 16, 9) },
            edge = new float[] { 10, 79, 258, 79, 258, 177, 247, 188, 151, 188, 151, 200, 117, 200, 117, 188, 21, 188, 10, 177 },
            lights = new[] { (178f, 130f, 100f, 70f, .48f, .35f, .06f), (99f, 56f, 56f, 56f, .10f, .14f, .34f), (134f, 196f, 50f, 36f, .22f, .27f, .38f) },
        },
        new HouseRoom
        {
            file = "EvBanyo", w = 220, h = 196, ambient = HouseNight, cassette = (new Rect(114, 77, 22, 15), 125f, 60f),
            items = new[] { ("Tub", 104f, 0), ("Basin", 92f, 0), ("Toilet", 97f, 0) }, hide = (6, 0f, 0),
            blocks = new[] { new Rect(18, 78, 78, 26), new Rect(114, 77, 22, 15), new Rect(151, 77, 22, 19), new Rect(182, 138, 22, 10), new Rect(22, 141, 30, 10) },
            edge = new float[] { 10, 77, 210, 77, 210, 167, 199, 178, 127, 178, 127, 190, 93, 190, 93, 178, 21, 178, 10, 167 },
            lights = new[] { (125f, 44f, 80f, 64f, .05f, .20f, .42f), (54f, 84f, 70f, 40f, .04f, .12f, .26f), (110f, 188f, 50f, 36f, .22f, .27f, .38f) },
        },
        new HouseRoom
        {
            file = "EvYatak", w = 268, h = 204, ambient = HouseNight, cassette = (new Rect(134, 100, 38, 37), 164f, 90f),
            items = new[] { ("Stands", 92f, 0), ("Vanity", 92f, 0), ("Stool", 108f, 0), ("Weights", 132f, 0) }, hide = (6, 138f, 0),
            blocks = new[] { new Rect(16, 79, 45, 12), new Rect(67, 79, 24, 13), new Rect(179, 79, 23, 13), new Rect(91, 79, 86, 22), new Rect(96, 100, 76, 37), new Rect(208, 79, 44, 12), new Rect(219, 100, 22, 8), new Rect(38, 125, 18, 7) },
            edge = new float[] { 10, 79, 258, 79, 258, 175, 247, 186, 151, 186, 151, 198, 117, 198, 117, 186, 21, 186, 10, 175 },
            lights = new[] { (150f, 118f, 70f, 46f, .32f, .08f, .11f), (77f, 56f, 60f, 54f, .54f, .33f, .12f), (196f, 56f, 60f, 54f, .54f, .33f, .12f), (134f, 196f, 50f, 36f, .22f, .27f, .38f) },
        },
        new HouseRoom
        {
            file = "EvCamasir", w = 220, h = 196, ambient = HouseNight, cassette = (new Rect(59, 77, 32, 14), 74f, 48f),
            flat = new[] { ("Micro", -940) },
            items = new[] { ("Bucket", 92f, 0), ("Ironing", 100f, 0), ("Basket", 152f, 0), ("Plant", 156f, 0) }, hide = (5, 92f, 2),
            blocks = new[] { new Rect(20, 77, 71, 14), new Rect(104, 84, 18, 8), new Rect(152, 86, 48, 13), new Rect(20, 141, 34, 10), new Rect(184, 149, 13, 7) },
            edge = new float[] { 10, 77, 210, 77, 210, 167, 199, 178, 127, 178, 127, 190, 93, 190, 93, 178, 21, 178, 10, 167 },
            lights = new[] { (74f, 78f, 80f, 62f, .08f, .42f, .20f), (110f, 188f, 50f, 36f, .22f, .27f, .38f), (150f, 40f, 80f, 50f, .16f, .16f, .20f) },
        },
    };

    static void BuildHouseRoom(HouseRoom room, float glowPower = 1.3f)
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
        foreach (var (layer, ground, plus) in room.items)
            Part(layer, HomeRoom.Order(room.Pos(0f, ground).y) + plus);
        if (room.cassette != null)
        {
            int order = room.hide.ground > 0f ? HomeRoom.Order(room.Pos(0f, room.hide.ground).y) + room.hide.plus : -930;
            Moving(room, "Hide", room.hide.frames, order, out _);
            int front = order + 2;
            foreach (var layer in new[] { "CableTop", "CableTopOpen" }) Part(layer, front);
            Part("Tape", front + 2);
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
            var light = AddPointLight(room.root.gameObject, new Color(l.r / strength, l.g / strength, l.b / strength), (l.rx + l.ry) / 32f, strength * glowPower);
            light.transform.position = room.Pos(l.x, l.y);
            room.lamps.Add(light);
        }
    }

    static void AddBlock(HouseRoom room, GameObject owner, Rect r)
    {
        var box = owner.AddComponent<BoxCollider2D>();
        box.offset = room.Pos(r.center.x, r.center.y) - (Vector2)owner.transform.position;
        box.size = r.size / 16f;
    }

    // Kablolarda TV'den odalara akan sinyal
    static GameObject AddFlow(Transform root, Sprite[] frames)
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
        return sr.gameObject;
    }

    // Bir rengin bir odadaki kablosu: kaset alınınca kaybolur (HomeCable). dim: ışıktan kalan pay
    static HomeCable AddCable(Transform root, EnemyColor color, float dim, Light2D[] lights, params GameObject[] parts)
    {
        var cable = new GameObject("HomeCable" + color).AddComponent<HomeCable>();
        cable.transform.SetParent(root, false);
        SetArray(cable, "parts", parts);
        SetArray(cable, "lights", lights);
        var so = new SerializedObject(cable);
        so.FindProperty("color").enumValueIndex = (int)color;
        so.FindProperty("dim").floatValue = dim;
        so.ApplyModifiedPropertiesWithoutUndo();
        return cable;
    }

    static T AddUse<T>(HouseRoom room, string name, Rect zone, float promptX, float promptY, float range, InputActionAsset input, Transform child) where T : Interactable
    {
        var go = new GameObject(name);
        go.transform.SetParent(room.root, false);
        go.AddComponent<SpriteRenderer>(); // çizimi yok, Interactable ister
        var use = go.AddComponent<T>();
        var prompt = CreatePrompt(go, 0f);
        prompt.transform.position = room.Pos(promptX, promptY);
        prompt.GetComponent<SpriteRenderer>().sortingOrder = 590;
        SetRefs(use, ("inputActions", input), ("player", child), ("prompt", prompt));
        var so = new SerializedObject(use);
        so.FindProperty("zone").rectValue = room.Area(zone.x, zone.y, zone.width, zone.height);
        so.FindProperty("range").floatValue = range;
        so.ApplyModifiedPropertiesWithoutUndo();
        return use;
    }

    // Renk odasının kaseti, kablosu ve odanın rengindeki ışığı
    static void AddCassette(HouseRoom room, EnemyColor color, InputActionAsset input, Transform child)
    {
        var middle = new Vector2(0.5f, 0.5f);
        var pull = AsepriteLayer(room.file + "Kablo", "Pull", 12, middle);
        var sr = new GameObject("Cable").AddComponent<SpriteRenderer>();
        sr.transform.SetParent(room.root, false);
        sr.sprite = pull[0];
        sr.sortingOrder = -996;
        sr.sharedMaterial = UnlitMaterial;
        var cable = AddCable(room.root, color, 0.4f, new[] { room.lamps[0] }, AddFlow(room.root, AsepriteLayer(room.file + "Akis", "Flow", 16, middle)));
        SetRefs(cable, ("pull", sr));
        SetSprites(cable, "pullFrames", pull);

        var (zone, x, y) = room.cassette.Value;
        var use = AddUse<HomeCassette>(room, "Cassette", zone, x, y, 1f, input, child);
        SetRefs(use, ("sound", ToySound(new[] { "kumas", "dolap", "dolap", "dolap" }[(int)color])));
        SetRefs(use, ("hide", room.parts["Hide"].GetComponent<SpriteRenderer>()), ("cableClosed", room.parts["CableTop"]),
            ("cableOpen", room.parts["CableTopOpen"]), ("tape", room.parts["Tape"].GetComponent<SpriteRenderer>()));
        var so = new SerializedObject(use);
        so.FindProperty("color").enumValueIndex = (int)color;
        so.ApplyModifiedPropertiesWithoutUndo();
        SetSprites(use, "hideFrames", MoveFrames(room, "Hide", room.hide.frames));
        foreach (var hidden in new[] { "CableTopOpen", "Tape" }) room.parts[hidden].SetActive(false);
    }

    static string MoveFile(HouseRoom room) => room.moves != null ? room.moves : room.file == "HomeRoom" ? "HomeOyun" : room.file + "Oyun";
    static Sprite[] MoveFrames(HouseRoom room, string layer, int count) => AsepriteLayer(MoveFile(room), layer, count, new Vector2(0.5f, 0.5f), gaps: true);

    // Kareleri olan eşya (ev_oyun.py): ışıklı ve "Glow" parçası
    static SpriteRenderer Moving(HouseRoom room, string layer, int count, int order, out SpriteRenderer glow)
    {
        SpriteRenderer Make(string name, int at)
        {
            var frames = MoveFrames(room, name, count);
            if (frames == null) return null;
            var sr = new GameObject(name).AddComponent<SpriteRenderer>();
            sr.transform.SetParent(room.root, false);
            sr.sprite = frames[0];
            sr.sortingOrder = at;
            room.parts[name] = sr.gameObject;
            return sr;
        }
        var body = Make(layer, order);
        glow = Make(layer + "Glow", order + 1);
        if (glow != null) glow.sharedMaterial = UnlitMaterial;
        if (body == null && glow == null) throw new System.Exception(MoveFile(room) + ".aseprite katmanı yok: " + layer);
        return body;
    }

    // Kare listesi: "1-8 0 0 5*3" → aralık (geriye de olur), tek kare, tekrar
    static int[] Seq(string text)
    {
        var list = new List<int>();
        foreach (var part in text.Split(' ', System.StringSplitOptions.RemoveEmptyEntries))
        {
            int star = part.IndexOf('*'), dash = part.IndexOf('-');
            if (star > 0) for (int i = int.Parse(part[(star + 1)..]); i > 0; i--) list.Add(int.Parse(part[..star]));
            else if (dash > 0)
            {
                int a = int.Parse(part[..dash]), b = int.Parse(part[(dash + 1)..]);
                for (int i = a; i != b; i += a < b ? 1 : -1) list.Add(i);
                list.Add(b);
            }
            else list.Add(int.Parse(part));
        }
        return list.ToArray();
    }

    // Küçük etkileşim (ödülsüz). ground 0: duvarda, "plus" doğrudan sıra. layers: "Ad kareSayısı [kayma]"
    class ToySpec
    {
        public string start = "", loop = "", end = "";
        public float fps = 12f, loopFps = 12f, loopTime;
        public bool stays, closeOnLeave, ramp;
        public int idle, lamp = -1;
        public string rest = ""; // beklerken dönen kareler
        public float restFps = 5f, puffLife = HomePuff.Life;
        public (string kind, float x, float y, float vx, float vy, float spread, float every, int frame, int count)[] puffs = { };
    }

    static AudioClip ToySound(string file) => AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/Audio/" + (file == "tvStatic" ? "Sfx/" : "Ev/") + file + ".wav");

    // Eşyaların sesi (Tools/ses/ev_sesleri.py): çizim adı -> dosya, döngüde tekrar aralığı
    static readonly System.Collections.Generic.Dictionary<string, (string file, float every)> ToySounds = new()
    {
        ["Phone"] = ("telefon", 0f), ["Coats"] = ("kumas", 0f), ["PlantL"] = ("yaprak", 0f), ["PlantR"] = ("yaprak", 0f), ["Noise"] = ("tvStatic", 0.38f),
        ["FloorLamp"] = ("dugme", 0f), ["LampL"] = ("dugme", 0f), ["LampR"] = ("dugme", 0f), ["Lamp"] = ("dugme", 0f), ["LampN"] = ("dugme", 0f),
        ["Clock"] = ("saat", 0f), ["Pillow"] = ("minder", 0f), ["Book"] = ("kagit", 0f), ["Fridge"] = ("dolap", 0f), ["Toaster"] = ("ekmek", 0f),
        ["Kettle"] = ("caydanlik", 0f), ["Tap"] = ("su", 0.5f), ["CarY"] = ("araba", 0f), ["Curtain"] = ("perde", 0f), ["Duck"] = ("ordek", 0f),
        ["Hamper"] = ("kumas", 0f), ["Chess"] = ("tikirti", 0f), ["Flush"] = ("sifon", 0f), ["Wardrobe"] = ("dolap", 0f), ["Ball"] = ("top", 0f),
        ["WasherL"] = ("makine", 0.4f), ["MicroView"] = ("dugme", 0f), ["Iron"] = ("buhar", 0.6f), ["Line"] = ("kumas", 0f), ["TruckMove"] = ("motor", 0f),
        ["Drawer"] = ("cekmece", 0f), ["Bear"] = ("ayicik", 0f), ["Blocks"] = ("tikirti", 0f), ["Mirror"] = ("cam", 0f), ["Shoe"] = ("tikirti", 0f),
        ["Buffet"] = ("dolap", 0f), ["Pot"] = ("kapak", 0.5f), ["Cal"] = ("kagit", 0f), ["Roll"] = ("kagit", 0f), ["Towel"] = ("kumas", 0f),
        ["Music"] = ("muzikkutusu", 5f), ["Drw"] = ("cekmece", 0f), ["Dumbbell"] = ("halter", 0f), ["Det"] = ("kagit", 0f), ["Foam"] = ("kopuk", 0.55f),
        ["Tree"] = ("yaprak", 0f), ["TreeA"] = ("yaprak", 0f), ["TreeB"] = ("yaprak", 0f), ["TreeC"] = ("yaprak", 0f),
        ["BedA"] = ("yaprak", 0f), ["BedB"] = ("yaprak", 0f), ["BedC"] = ("yaprak", 0f), ["BedD"] = ("yaprak", 0f), ["Mail"] = ("posta", 0f),
        ["Bike"] = ("bisiklet", 0f), ["Bell"] = ("zil", 0f), ["Cat"] = ("kedi", 0f),
    };

    static HomeToy AddToy(HouseRoom room, string layers, float ground, int plus, Rect zone, float promptX, float promptY, InputActionAsset input, Transform child, ToySpec spec)
    {
        var names = layers.Split(',');
        var toy = AddUse<HomeToy>(room, "Toy" + names[0].Split(' ')[0], zone, promptX, promptY, 0.8f, input, child);
        SetRefs(toy, ("puffMaterial", UnlitMaterial));
        if (spec.lamp >= 0) SetArray(toy, "lights", room.lamps[spec.lamp]);
        var so = new SerializedObject(toy);
        void Ints(string field, string text)
        {
            var p = so.FindProperty(field);
            var seq = Seq(text);
            p.arraySize = seq.Length;
            for (int i = 0; i < seq.Length; i++) p.GetArrayElementAtIndex(i).intValue = seq[i];
        }
        void Sprites(SerializedProperty p, Sprite[] list)
        {
            p.arraySize = list?.Length ?? 0;
            for (int i = 0; i < p.arraySize; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = list[i];
        }
        Ints("start", spec.start); Ints("loop", spec.loop); Ints("end", spec.end); Ints("rest", spec.rest);
        so.FindProperty("restFps").floatValue = spec.restFps;
        so.FindProperty("puffLife").floatValue = spec.puffLife;
        so.FindProperty("fps").floatValue = spec.fps;
        so.FindProperty("loopFps").floatValue = spec.loopFps;
        so.FindProperty("loopTime").floatValue = spec.loopTime;
        so.FindProperty("stays").boolValue = spec.stays;
        so.FindProperty("closeOnLeave").boolValue = spec.closeOnLeave;
        so.FindProperty("ramp").boolValue = spec.ramp;
        so.FindProperty("idle").intValue = spec.idle;
        if (ToySounds.TryGetValue(names[0].Split(' ')[0], out var sound))
        {
            so.FindProperty("sound").objectReferenceValue = ToySound(sound.file);
            so.FindProperty("soundEvery").floatValue = sound.every;
        }

        int order = ground > 0f ? HomeRoom.Order(room.Pos(0f, ground).y) + plus : plus;
        var list = so.FindProperty("layers");
        list.arraySize = names.Length;
        for (int i = 0; i < names.Length; i++)
        {
            var bits = names[i].Split(' ');
            int count = int.Parse(bits[1]);
            bool paper = bits[0].StartsWith("Hint"); // ipucu resmi: her şeyin önünde, parlamadan aydınlık
            var body = Moving(room, bits[0], count, paper ? 578 : order, out var glow);
            if (paper)
            {
                glow.sharedMaterial = UnlitMaterial;
                glow.color = new Color(0.84f, 0.84f, 0.84f);
            }
            foreach (var sr in new[] { body, glow })
                if (sr != null && spec.idle < 0) sr.sprite = null;
            var p = list.GetArrayElementAtIndex(i);
            p.FindPropertyRelative("body").objectReferenceValue = body;
            p.FindPropertyRelative("glow").objectReferenceValue = glow;
            Sprites(p.FindPropertyRelative("frames"), MoveFrames(room, bits[0], count));
            Sprites(p.FindPropertyRelative("glowFrames"), MoveFrames(room, bits[0] + "Glow", count));
            p.FindPropertyRelative("offset").intValue = bits.Length > 2 ? int.Parse(bits[2]) : 0;
        }
        var puffs = so.FindProperty("puffs");
        puffs.arraySize = spec.puffs.Length;
        for (int i = 0; i < spec.puffs.Length; i++)
        {
            var s = spec.puffs[i];
            var p = puffs.GetArrayElementAtIndex(i);
            var frames = AsepriteLayer("EvBits", s.kind + "Glow", 4, new Vector2(0.5f, 0.5f)) ?? AsepriteLayer("EvSokakBits", s.kind + "Glow", 4, new Vector2(0.5f, 0.5f));
            if (frames == null) throw new System.Exception("EvBits.aseprite katmanı yok: " + s.kind);
            Sprites(p.FindPropertyRelative("frames"), frames);
            p.FindPropertyRelative("at").vector2Value = room.Pos(s.x, s.y);
            p.FindPropertyRelative("speed").vector2Value = new Vector2(s.vx, s.vy);
            p.FindPropertyRelative("spread").floatValue = s.spread / 16f;
            p.FindPropertyRelative("every").floatValue = s.every;
            p.FindPropertyRelative("frame").intValue = s.frame;
            p.FindPropertyRelative("count").intValue = s.count;
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        return toy;
    }

    // Çocuğun odasındaki kurmalı kamyon: geri çekilir, bırakılınca ileri fırlar
    static void AddTruck(Transform root, SpriteRenderer still, InputActionAsset input, Transform child)
    {
        var room = new HouseRoom { file = "HomeRoom", w = HomeCanvasW, h = HomeCanvasH, root = root, center = Vector2.zero };
        AddToy(room, "TruckMove 20", 202f, 0, new Rect(198, 196, 24, 7), 210, 176, input, child, new ToySpec
        {
            idle = 14, start = "13-0 0*3 1 0 1 0 3 7 11 15 18 19 18 19 18*2 17 16 15", fps = 16f,
            puffs = new[] { ("Dust", 192f, 200f, -1.2f, .5f, 3f, 0f, 3, 3), ("Dust", 226f, 200f, .8f, .8f, 3f, 0f, 15, 2) },
        });
        Object.DestroyImmediate(still.gameObject);
    }

    // Renkli kapı: önünde E basılı tutulunca orb'la dolar (Tube, TubeLoader), dolunca itilir (HomeHouse). (px, py) sol kenarı ve eşiği.
    static HomeDoor AddColorDoor(HouseRoom hall, EnemyColor color, string layer, float px, float py, InputActionAsset input, Transform child, RectTransform labels, SpriteRenderer orb)
    {
        const int frames = 55;
        var middle = new Vector2(0.5f, 0.5f);
        var body = AsepriteLayer("EvKapi", layer, frames, middle);
        var glow = AsepriteLayer("EvKapi", layer + "Glow", frames, middle);
        if (body == null || glow == null) throw new System.Exception("EvKapi.aseprite katmanı yok: " + layer);
        SpriteRenderer Renderer(string name, Sprite sprite, int order, Transform parent)
        {
            var sr = new GameObject(name).AddComponent<SpriteRenderer>();
            sr.transform.SetParent(parent, false);
            sr.sprite = sprite;
            sr.sortingOrder = order;
            return sr;
        }
        var bodySr = Renderer("Door" + color, body[0], -900, hall.root);
        var root = bodySr.gameObject;
        root.transform.position = hall.Pos(px + 17f, py - 58f + 29.5f);
        var glowSr = Renderer("Glow", glow[0], -899, root.transform);
        glowSr.sharedMaterial = UnlitMaterial;
        var door = root.AddComponent<HomeDoor>();
        SetRefs(door, ("body", bodySr), ("glow", glowSr));
        SetSprites(door, "bodyFrames", body);
        SetSprites(door, "glowFrames", glow);

        var light = AddPointLight(root, color.ToColor(), 3.2f, 0.4f);
        light.transform.position = hall.Pos(px + 17f, py - 14f);
        var tube = root.AddComponent<Tube>();
        SetRefs(tube, ("door", door), ("glow", light), ("uiLayer", labels));
        var so = new SerializedObject(tube);
        so.FindProperty("color").enumValueIndex = (int)color;
        so.FindProperty("mouthHeight").floatValue = 0.25f; // kapının ortasındaki yuva
        so.FindProperty("labelHeight").floatValue = 2.2f;
        so.ApplyModifiedPropertiesWithoutUndo();
        var loader = root.AddComponent<TubeLoader>();
        var prompt = CreatePrompt(root, 0f);
        prompt.transform.position = hall.Pos(px + 17f, py - 44f);
        prompt.GetComponent<SpriteRenderer>().sortingOrder = 590;
        SetRefs(loader, ("inputActions", input), ("player", child), ("tube", tube), ("orbPrefab", orb), ("prompt", prompt));
        SetSprites(loader, "orbIcons", OrbIconSprites());
        return door;
    }

    static readonly (EnemyColor color, string layer)[] CableLayers = { (EnemyColor.Red, "R"), (EnemyColor.Blue, "B"), (EnemyColor.Yellow, "Y"), (EnemyColor.Green, "G") };

    static void BuildHouse(InputActionAsset input, Transform child, RectTransform labels, SpriteRenderer orb)
    {
        var rooms = HouseRooms();
        for (int i = 0; i < rooms.Length; i++)
        {
            rooms[i].center = new Vector2(60f * (i + 1), 0f); // odalar birbirini görmeyecek kadar uzak
            BuildHouseRoom(rooms[i], HouseNightGlow);
        }
        HouseRoom hall = rooms[RoomHall - 1], living = rooms[RoomLiving - 1], kitchen = rooms[RoomKitchen - 1],
                  bath = rooms[RoomBath - 1], parents = rooms[RoomParents - 1], laundry = rooms[RoomLaundry - 1];

        var leaves = new Object[4];
        leaves[(int)EnemyColor.Green] = AddColorDoor(hall, EnemyColor.Green, "G", 40, 168, input, child, labels, orb);
        leaves[(int)EnemyColor.Blue] = AddColorDoor(hall, EnemyColor.Blue, "B", 226, 104, input, child, labels, orb);
        leaves[(int)EnemyColor.Red] = AddColorDoor(hall, EnemyColor.Red, "R", 482, 104, input, child, labels, orb);
        leaves[(int)EnemyColor.Yellow] = AddColorDoor(hall, EnemyColor.Yellow, "Y", 586, 168, input, child, labels, orb);
        foreach (var (color, layer) in CableLayers)
        {
            var flow = AddFlow(hall.root, AsepriteLayer(hall.file + "Akis", "Flow" + layer, 16, new Vector2(0.5f, 0.5f)));
            AddCable(hall.root, color, 0f, new Light2D[0], hall.parts["Cable" + layer], flow);
        }

        AddCassette(kitchen, EnemyColor.Yellow, input, child);
        AddCassette(bath, EnemyColor.Blue, input, child);
        AddCassette(parents, EnemyColor.Red, input, child);
        AddCassette(laundry, EnemyColor.Green, input, child);

        // Koridor
        AddToy(hall, "Phone 8", 114f, 2, new Rect(430, 105, 24, 9), 441, 60, input, child, new ToySpec
        {
            start = "1 2 1 2 1 2 1 2 1 2 0*8 1 2 1 2 1 2 1 2 1 2 0*4 3*2 4", fps = 14f, loop = "5 6 7 6", loopFps = 10f, loopTime = 1.6f, end = "4*2 3 0",
        });
        AddToy(hall, "Coats 25", 0f, -940, new Rect(278, 70, 32, 8), 295, 14, input, child, new ToySpec { start = "1-24" });
        AddToy(hall, "PlantL 9", 182f, 0, new Rect(112, 175, 13, 7), 118, 146, input, child, new ToySpec { start = "1-8" });
        AddToy(hall, "PlantR 9", 182f, 0, new Rect(538, 175, 13, 7), 544, 146, input, child, new ToySpec { start = "1-8" });
        AddToy(hall, "Noise 6", 0f, -940, new Rect(184, 98, 28, 8), 197, 46, input, child, new ToySpec { idle = -1, loop = "0-5", loopFps = 14f, loopTime = 1.5f });
        // Salon
        AddToy(living, "FloorLamp 3", 135f, 0, new Rect(97, 129, 13, 5), 104, 78, input, child, new ToySpec { start = "2 1 0 2 1 2", end = "2 0 2 1 0 1", fps = 16f, stays = true, lamp = 0 });
        AddToy(living, "Clock 26", 104f, 2, new Rect(270, 94, 12, 10), 283, 42, input, child, new ToySpec
        {
            start = "1-23 0*3 24 25 24 25 24 25 0*5 24 25 24 25 24 25 0*3", fps = 20f, puffs = new[] { ("Note", 283f, 48f, 0f, 1.4f, 7f, 0f, 24, 1) },
        });
        AddToy(living, "Noise 6", 0f, -940, new Rect(306, 94, 14, 10), 293, 22, input, child, new ToySpec { idle = -1, loop = "0-5", loopFps = 14f, loopTime = 1.5f });
        AddToy(living, "Pillow 11", 134f, 2, new Rect(128, 121, 26, 12), 141, 88, input, child, new ToySpec
        {
            start = "1*2 2-10", fps = 16f, puffs = new[] { ("Dust", 141f, 118f, 0f, .9f, 8f, 0f, 7, 4) },
        });
        AddToy(living, "Book 7", 168f, 2, new Rect(158, 153, 22, 14), 169, 136, input, child, new ToySpec { start = "1-6 0*4 1-6", fps = 14f });
        // Mutfak
        AddToy(kitchen, "Fridge 6", 92f, 0, new Rect(18, 79, 32, 13), 34, 26, input, child, new ToySpec
        {
            start = "1-5", end = "4-0", fps = 14f, stays = true, puffs = new[] { ("Steam", 34f, 82f, .2f, -.5f, 9f, 0f, 3, 3) },
        });
        AddToy(kitchen, "Toaster 13", 92f, 2, new Rect(188, 79, 11, 13), 199, 40, input, child, new ToySpec
        {
            start = "1*3 2 3 2 3 4 3 2 3 4 3 5-12 12*3", fps = 14f, puffs = new[] { ("Steam", 199f, 48f, 0f, 1.2f, 5f, 0f, 7, 2), ("Spark", 199f, 54f, 0f, .8f, 7f, 0f, 5, 2) },
        });
        AddToy(kitchen, "Kettle 4", 92f, 2, new Rect(152, 79, 12, 13), 158, 38, input, child, new ToySpec
        {
            start = "1 0 0 1 0 1 0", fps = 10f, loop = "2 3 0 1", loopFps = 14f, loopTime = 2.6f, end = "1 0 0 1 0", puffs = new[] { ("Steam", 166f, 50f, .7f, 1.5f, 2f, .16f, 0, 1) },
        });
        AddToy(kitchen, "Tap 4", 92f, 2, new Rect(88, 79, 20, 13), 97, 46, input, child, new ToySpec
        {
            loop = "1-3", loopFps = 14f, stays = true, puffs = new[] { ("Drop", 96f, 66f, 0f, 1f, 4f, .3f, 0, 1) },
        });
        AddToy(kitchen, "CarY 24,CarR 24 3", 0f, -900, new Rect(24, 134, 54, 26), 51, 126, input, child, new ToySpec { loop = "0-23", loopFps = 26f, loopTime = 6f, ramp = true });
        // Banyo
        AddToy(bath, "Curtain 11", 0f, -940, new Rect(76, 78, 20, 26), 83, 46, input, child, new ToySpec { start = "1-10", end = "9-0", fps = 14f, stays = true });
        AddToy(bath, "Duck 35", 104f, 2, new Rect(18, 78, 46, 26), 55, 62, input, child, new ToySpec
        {
            start = "1-34", fps = 10f, puffs = new[] { ("Bubble", 55f, 78f, 0f, 1f, 7f, 0f, 4, 3), ("Bubble", 80f, 78f, 0f, 1f, 5f, 0f, 19, 2) },
        });
        AddToy(bath, "Hamper 9", 148f, 0, new Rect(182, 138, 22, 10), 193, 108, input, child, new ToySpec { start = "1-8" });
        AddToy(bath, "Chess 10", 152f, 0, new Rect(22, 141, 30, 10), 37, 122, input, child, new ToySpec { start = "1-9", end = "8-0", stays = true });
        AddToy(bath, "Flush 7", 97f, 2, new Rect(151, 77, 17, 19), 163, 50, input, child, new ToySpec
        {
            start = "1-4 1-4 1-4 1-4 5*4 6*5", fps = 14f, puffs = new[] { ("Drop", 163f, 80f, 0f, 1.2f, 6f, 0f, 1, 1) },
        });
        // Anne babanın odası
        AddToy(parents, "LampL 3", 92f, 2, new Rect(67, 79, 24, 13), 76, 40, input, child, new ToySpec { start = "2 1 0 2 1 2", end = "2 0 2 1 0 1", fps = 16f, stays = true, lamp = 1 });
        AddToy(parents, "LampR 3", 92f, 2, new Rect(179, 79, 9, 13), 195, 40, input, child, new ToySpec { start = "2 1 0 2 1 2", end = "2 0 2 1 0 1", fps = 16f, stays = true, lamp = 2 });
        AddToy(parents, "Wardrobe 5", 92f, 0, new Rect(16, 79, 45, 12), 38, 26, input, child, new ToySpec { start = "1-4", end = "3-0", stays = true });
        AddToy(parents, "Noise 6", 0f, -940, new Rect(96, 104, 10, 16), 134, 16, input, child, new ToySpec { idle = -1, loop = "0-5", loopFps = 14f, loopTime = 1.5f });
        AddToy(parents, "Ball 19", 132f, 0, new Rect(21, 126, 13, 6), 27, 100, input, child, new ToySpec
        {
            start = "1-18", fps = 16f, puffs = new[] { ("Dust", 27f, 130f, 0f, .7f, 6f, 0f, 8, 2), ("Dust", 27f, 130f, 0f, .5f, 5f, 0f, 14, 1) },
        });
        // Çamaşırlık
        AddToy(laundry, "WasherL 17", 92f, 0, new Rect(20, 77, 18, 14), 30, 48, input, child, new ToySpec
        {
            start = "1-8 1-8", fps = 14f, loop = "9-16", loopFps = 18f, loopTime = 2.8f, end = "1-8", puffs = new[] { ("Bubble", 37f, 54f, 0f, 1.2f, 9f, .22f, 0, 1) },
        });
        AddToy(laundry, "MicroView 12", 0f, 578, new Rect(42, 77, 13, 14), 54, 18, input, child, new ToySpec { start = "1-3", loop = "4-11", loopFps = 5f, end = "3-1", stays = true, closeOnLeave = true });
        AddToy(laundry, "Iron 5", 100f, 2, new Rect(152, 86, 48, 13), 178, 66, input, child, new ToySpec
        {
            loop = "0-4 4-0", loopFps = 12f, loopTime = 2.4f, puffs = new[] { ("Steam", 184f, 80f, 0f, 1.2f, 7f, .22f, 0, 1) },
        });
        AddHallToys(hall, true, input, child);
        AddHouseToys(living, kitchen, bath, parents, laundry, input, child);
        AddToy(laundry, "Line 25", 0f, -940, new Rect(124, 77, 26, 6), 138, 62, input, child, new ToySpec { start = "1-24" });

        GameObject Prompt(GameObject owner, Vector2 at)
        {
            var prompt = CreatePrompt(owner, 0f);
            prompt.transform.position = at;
            prompt.GetComponent<SpriteRenderer>().sortingOrder = 590;
            return prompt;
        }
        var exitDoor = hall.parts["ExitDoor"];
        var exit = exitDoor.AddComponent<HomeExit>();
        SetRefs(exit, ("inputActions", input), ("player", child), ("prompt", Prompt(exitDoor, hall.Pos(345, 22))));
        SetArray(exit, "pieces", hall.parts["SockR"], hall.parts["SockB"], hall.parts["SockY"], hall.parts["SockG"]);
        SetRefs(exit, ("seam", hall.parts["Seam"].GetComponent<SpriteRenderer>()));
        var exitSo = new SerializedObject(exit);
        var sockets = exitSo.FindProperty("sockets"); // mührün ortasından çeyreklere
        sockets.arraySize = 4;
        for (int i = 0; i < 4; i++) sockets.GetArrayElementAtIndex(i).vector2Value = hall.Pos(345.5f + (i % 2 == 0 ? -6f : 6f), 46.5f + (i < 2 ? -6f : 6f));
        exitSo.ApplyModifiedPropertiesWithoutUndo();

        var arcade = living.parts["Arcade"];
        var arcadeScreen = living.parts["ArcadeScreen"].transform;
        arcadeScreen.SetParent(arcade.transform, true); // sarsılınca birlikte oynasın
        GameObject ArcadeLayer(string layer, int plus)
        {
            var sr = new GameObject(layer).AddComponent<SpriteRenderer>();
            sr.sprite = AsepriteLayer("EvSalonZincir", layer, 1, new Vector2(0.5f, 0.5f))[0];
            sr.sortingOrder = HomeRoom.Order(living.Pos(0f, 108f).y) + plus;
            sr.transform.SetParent(arcade.transform, false);
            return sr.gameObject;
        }
        var arcadeTable = arcade.AddComponent<ArcadeTable>();
        var fallen = ArcadeLayer("Fallen", 5);
        fallen.SetActive(false);
        SetRefs(arcadeTable, ("inputActions", input), ("player", child), ("prompt", Prompt(arcade, living.Pos(42, 39))), ("glow", living.lamps[2]), // odanın lights listesindeki makine ışığı
            ("dark", ArcadeLayer("Dark", 4)), ("chain", ArcadeLayer("Chain", 5)), ("fallen", fallen));
        SetArray(arcadeTable, "lit", arcadeScreen.GetComponentsInChildren<SpriteRenderer>().Skip(1).Select(s => (Object)s.gameObject).ToArray());

        var so = MakeHouse(child, rooms, leaves, out var cam);
        void AddDoor(int from, int to, Rect area, Vector2 dir, Vector2 spawn, int color = -1) => AddHouseDoor(so, from, to, area, dir, spawn, color);
        Vector2 up = Vector2.up, down = Vector2.down;
        Vector2 childDoor = HomePos(149, 228);
        AddDoor(RoomChild, RoomHall, new Rect(childDoor.x, childDoor.y - 1f, 34f / 16f, 1.6f), down, hall.Pos(157, 117));
        AddDoor(RoomHall, RoomChild, hall.Area(146, 104, 22, 12), up, HomePos(166, 214));
        AddDoor(RoomHall, RoomBath, hall.Area(232, 104, 22, 12), up, bath.Pos(110, 176), (int)EnemyColor.Blue);
        AddDoor(RoomBath, RoomHall, bath.Area(93, 181, 34, 24), down, hall.Pos(243, 117));
        AddDoor(RoomHall, RoomParents, hall.Area(488, 104, 22, 12), up, parents.Pos(134, 184), (int)EnemyColor.Red);
        AddDoor(RoomParents, RoomHall, parents.Area(117, 189, 34, 24), down, hall.Pos(499, 117));
        AddDoor(RoomHall, RoomLaundry, hall.Area(46, 168, 22, 12), up, laundry.Pos(110, 176), (int)EnemyColor.Green);
        AddDoor(RoomLaundry, RoomHall, laundry.Area(93, 181, 34, 24), down, hall.Pos(57, 181));
        AddDoor(RoomHall, RoomKitchen, hall.Area(592, 168, 22, 12), up, kitchen.Pos(134, 186), (int)EnemyColor.Yellow);
        AddDoor(RoomKitchen, RoomHall, kitchen.Area(117, 191, 34, 24), down, hall.Pos(603, 181));
        AddDoor(RoomHall, RoomLiving, hall.Area(311, 237, 68, 24), down, living.Pos(170, 95));
        AddDoor(RoomLiving, RoomHall, living.Area(148, 82, 44, 12), up, hall.Pos(345, 232));
        so.ApplyModifiedPropertiesWithoutUndo();
        BuildGuide(child, cam.GetComponent<HomeCamera>(), hall, (RectTransform)labels.parent);
    }

    // Odaları bilen HomeHouse ve kararma perdesi. Kapılar sonra AddHouseDoor ile eklenir
    static SerializedObject MakeHouse(Transform child, HouseRoom[] rooms, Object[] leaves, out Camera cam)
    {
        // Kararma perdesi kameranın önünde
        cam = Camera.main != null && Camera.main.gameObject.scene == child.gameObject.scene ? Camera.main : null;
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

        so.FindProperty("doors").arraySize = 0;
        return so;
    }

    static void AddHouseDoor(SerializedObject so, int from, int to, Rect area, Vector2 dir, Vector2 spawn, int color = -1)
    {
        var doors = so.FindProperty("doors");
        var p = doors.GetArrayElementAtIndex(doors.arraySize++);
        p.FindPropertyRelative("from").intValue = from;
        p.FindPropertyRelative("to").intValue = to;
        p.FindPropertyRelative("area").rectValue = area;
        p.FindPropertyRelative("dir").vector2Value = dir;
        p.FindPropertyRelative("spawn").vector2Value = spawn;
        p.FindPropertyRelative("color").intValue = color;
    }

    // Rehber pilot (GDD 1.1): gövdesi, TV'den fırlama parçaları, konuşma kutusu ve balonu
    static void BuildGuide(Transform child, HomeCamera cam, HouseRoom hall, RectTransform canvas)
    {
        var center = new Vector2(0.5f, 0.5f);
        Sprite[] Load(string file, string layer, int count, Vector2 pivot) =>
            AsepriteLayer(file, layer, count, pivot) ?? throw new System.Exception(file + ".aseprite katmanı yok: " + layer);
        var guide = new GameObject("Guide").AddComponent<HomeGuide>();
        SpriteRenderer Add(string name, Sprite sprite, int order)
        {
            var sr = new GameObject(name).AddComponent<SpriteRenderer>();
            sr.transform.SetParent(guide.transform, false);
            sr.sprite = sprite;
            sr.sortingOrder = order;
            return sr;
        }
        var frames = Load("HomePilot", "Body", 37, new Vector2(0.5f, 1f / 42f));
        var body = Add("Pilot", frames[0], 0).gameObject.AddComponent<GuideWalker>();
        SetSprites(body, "frames", frames);

        int tv = HomeRoom.Order(HomePos(0f, 100f).y) + 8;
        var snows = Load("HomePilotKar", "Snow", 4, center);
        var snow = Add("Snow", snows[0], tv);
        snow.sharedMaterial = UnlitMaterial;
        snow.transform.position = HomePos(166.5f, 61f);
        var light = AddPointLight(guide.gameObject, Hex("#BED2FF"), 7f, 1.3f);
        light.transform.position = HomePos(166f, 84f);
        var lies = Load("HomeUyan", "Body", 2, center);
        var lying = Add("Lying", lies[0], HomeRoom.Order(HomePos(0f, 125f).y));
        lying.transform.position = HomePos(156f, 118f);
        var sleeps = Load("HomeYatakta", "Body", 6, center);
        var sleeper = Add("Sleeper", sleeps[0], HomeRoom.Order(HomePos(0f, 174f).y) + 1); // yatağın üstünde, ayıcığın arkasında
        var glove = Load("HomePilotEl", "Hand", 1, center)[0];
        SpriteRenderer left = Add("HandL", glove, tv + 1), right = Add("HandR", glove, tv + 1);
        left.transform.position = HomePos(152f, 74f);
        right.transform.position = HomePos(181f, 74f);

        var arrow = Add("Arrow", Load("EvOk", "Arrow", 1, center)[0], 594);
        arrow.sharedMaterial = UnlitMaterial;
        arrow.color = new Color(1f, 1f, 1f, 0.85f);
        arrow.enabled = false;

        BuildFarewell(child, cam, hall, body);
        var talk = CreateLayer(canvas, "GuideTalk").gameObject.AddComponent<GuideTalk>();
        talk.transform.SetSiblingIndex(1); // yazıların üstünde, panellerin altında
        SetTalkFaces(talk);

        SetRefs(guide, ("child", child.GetComponent<HomeChild>()), ("cam", cam), ("talk", talk), ("body", body), ("arrow", arrow),
            ("snow", snow), ("snowLight", light), ("lying", lying), ("sleeper", sleeper), ("gameScreen", GameObject.Find("Room/ScreenOn")));
        SetArray(guide, "hands", left, right);
        SetSprites(guide, "snows", snows);
        SetSprites(guide, "lies", lies);
        SetSprites(guide, "sleeps", sleeps);
        SetSprites(guide, "dust", Load("EvBits", "DustGlow", 4, center));
        var so = new SerializedObject(guide);
        foreach (var (field, at) in new[]
        {
            ("screen", HomePos(166f, 62f)), ("look", HomePos(166f, 112f)), ("childBack", HomePos(122f, 161f)), ("wakeSpot", HomePos(157f, 125f)), ("landing", HomePos(204f, 160f)),
            ("tvSpot", HomePos(218f, 146f)), ("chestSpot", HomePos(250f, 209f)), ("homeSpot", HomePos(116f, 182f)),
            ("exitSpot", hall.Pos(378f, 112f)), ("exitLook", hall.Pos(345f, 62f)),
            ("exitFront", hall.Pos(345f, 90f)), ("photoSpot", hall.Pos(198f, 110f)), ("cableSpot", HomePos(232f, 146f)),
            ("windowSpot", HomePos(104f, 98f)), ("shelfSpot", HomePos(45f, 114f)), ("bedSpot", HomePos(98f, 150f)), ("bedLook", HomePos(60f, 150f)),
        }) so.FindProperty(field).vector2Value = at;
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // Son sahnenin başı (HomeFarewell): açık dış kapı, yere ve duvara vuran akşam ışığı. Çizimler son_oyun.py
    static void BuildFarewell(Transform child, HomeCamera cam, HouseRoom hall, GuideWalker pilot)
    {
        var center = new Vector2(0.5f, 0.5f);
        var farewell = new GameObject("Farewell").AddComponent<HomeFarewell>();
        var open = new GameObject("OpenDoor").AddComponent<SpriteRenderer>();
        open.transform.SetParent(farewell.transform, false);
        open.transform.position = hall.center;
        open.sprite = AsepriteLayer("EvKoridorSon", "Door", 1, center)[0];
        open.sortingOrder = -880; // kapının ve parçaların üstünde
        open.sharedMaterial = UnlitMaterial;
        var beam = new GameObject("Beam").AddComponent<Light2D>();
        beam.transform.SetParent(open.transform, false);
        beam.lightType = Light2D.LightType.Sprite;
        beam.lightCookieSprite = AsepriteLayer("EvKoridorSon", "Beam", 1, center)[0];
        beam.intensity = 1.6f;
        AddPointLight(open.gameObject, Hex("#FFC890"), 5f, 1.1f).transform.position = hall.Pos(345f, 66f);
        SetRefs(farewell, ("child", child.GetComponent<HomeChild>()), ("cam", cam), ("house", Object.FindAnyObjectByType<HomeHouse>()), ("pilot", pilot), ("door", open.gameObject));
        var so = new SerializedObject(farewell);
        foreach (var (field, at) in new[] { ("threshold", hall.Pos(345f, 83f)), ("pilotSpot", hall.Pos(392f, 129f)), ("look", hall.Pos(345f, 90f)), ("outside", hall.Pos(345f, 58f)) })
            so.FindProperty(field).vector2Value = at;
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
