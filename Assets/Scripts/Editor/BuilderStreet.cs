using UnityEngine;
using UnityEngine.InputSystem;

// Ev önü (5d, 4. paket): beş evlik sokak, bizimki ortada. Işık çizimde değil, oyunun kendi ışığıdır;
// bitkiler rüzgârda sallanır. Sayılar tuval pikselidir (sol üstten). Çizimler sokak_oyun.py.
public static partial class PrototypeBuilder
{
    const float StreetHome = 560f; // bizim evin parselinin sol kenarı
    const float StreetGlow = 2.2f;
    static readonly float[] StreetPosts = { 912f, 40f, 300f, 1210f, 1450f }; // ilki E ile titreyen lamba

    // Çalılar: ad, yer, yerdeki yarı en
    static readonly (string layer, float x, float y, float half)[] StreetBushes =
    {
        ("BushA", 912, 182, 20), ("BushB", 938, 190, 17), ("BushC", 652, 172, 11), ("BushD", 254, 164, 14), ("BushE", 504, 164, 15), ("BushF", 1020, 162, 18), ("BushG", 1432, 162, 14),
    };
    static readonly (string layer, float x, float y)[] StreetTrees = { ("Tree", 604, 190), ("TreeA", 22, 186), ("TreeB", 974, 182), ("TreeC", 1266, 186) };

    static HouseRoom StreetRoom()
    {
        const float H = StreetHome;
        var blocks = new System.Collections.Generic.List<Rect>();
        foreach (var (a, b) in new[] { (0f, 106f), (150f, 276f), (284f, 398f), (444f, 556f), (562f, 741f), (780f, 956f), (964f, 1056f), (1246f, 1352f), (1398f, 1520f) }) blocks.Add(new Rect(a, 201, b - a, 7)); // çitler
        foreach (var t in StreetTrees) blocks.Add(new Rect(t.x - 9, t.y - 6, 18, 7));
        foreach (var b in StreetBushes) blocks.Add(new Rect(b.x - b.half * 0.9f, b.y - 7, b.half * 1.8f, 7));
        foreach (float x in StreetPosts) blocks.Add(new Rect(x + 15, 219, 10, 5));
        blocks.AddRange(new[] { new Rect(206, 189, 8, 5), new Rect(525, 184, 14, 6), new Rect(1158, 218, 12, 5), new Rect(798, 211, 8, 4), new Rect(452, 211, 8, 4) });

        var lights = new System.Collections.Generic.List<(float, float, float, float, float, float, float)>();
        foreach (float x in StreetPosts) lights.Add((x, 206f, 62f, 50f, .62f, .50f, .26f));
        lights.AddRange(new[]
        {
            (362f, 134f, 62f, 46f, .10f, .24f, .50f), // komşunun televizyonu
            (H + 228f, 114f, 62f, 56f, .72f, .44f, .14f), (H + 138f, 130f, 54f, 46f, .50f, .30f, .10f), (H + 262f, 130f, 54f, 46f, .50f, .30f, .10f), (H + 200f, 174f, 40f, 34f, .26f, .16f, .05f),
            (480f, 132f, 44f, 40f, .46f, .30f, .10f), (444f, 114f, 40f, 46f, .50f, .34f, .12f), (1029f, 130f, 50f, 42f, .46f, .30f, .10f), (1104f, 114f, 42f, 46f, .50f, .34f, .12f),
            (1328f, 130f, 44f, 40f, .46f, .30f, .10f), (1420f, 130f, 44f, 40f, .46f, .30f, .10f), (1398f, 114f, 42f, 46f, .50f, .34f, .12f),
            (26f, 216f, 34f, 22f, .70f, .34f, .06f), (1494f, 216f, 34f, 22f, .70f, .34f, .06f), // bariyerlerin lambaları
        });
        return new HouseRoom
        {
            file = "EvOnu", w = 1520, h = 270, ambient = new Color(.78f, .77f, .84f),
            items = new[] { ("Fence", 208f, 0), ("Sign", 194f, 0), ("Bin", 190f, 0), ("Hydrant", 223f, 0), ("Lamps", 224f, 0), ("BarrierA", 223f, 0), ("BarrierB", 264f, 0) },
            flat = new[] { ("Door1", -900) },
            blocks = blocks.ToArray(),
            edge = new float[] { 52, 156, H + 60, 156, H + 60, 160, H + 168, 160, H + 168, 153, H + 184, 153, H + 184, 134, H + 216, 134, H + 216, 153, H + 232, 153, H + 232, 160, H + 340, 160, H + 340, 156, 1468, 156, 1468, 262, 52, 262 },
            lights = lights.ToArray(),
        };
    }

    // Kıpırdayan eşyalar: küçük tuvalde (120x130) ayakları (60, 124)'tedir
    static void BuildStreet(HouseRoom yard, InputActionAsset input, Transform child)
    {
        const float H = StreetHome, FootX = 60f, FootY = 124f;
        yard.lamps[5].gameObject.AddComponent<LightFlicker>();

        HouseRoom Spot(string name, float x, float y)
        {
            var room = new HouseRoom { file = "EvSokakOyun", moves = "EvSokakOyun", w = 120, h = 130, lamps = yard.lamps };
            room.center = yard.Pos(x, y) + new Vector2(0f, (FootY - 65f) / 16f);
            room.root = new GameObject("Street" + name).transform;
            room.root.SetParent(yard.root, false);
            room.root.position = room.center;
            return room;
        }
        // zone, prompt ve parçacık yerleri sokağın pikselidir
        void Prop(string layers, float x, float y, int plus, Rect zone, float promptX, float promptY, ToySpec spec)
        {
            var room = Spot(layers.Split(' ')[0], x, y);
            float dx = FootX - x, dy = FootY - y;
            for (int i = 0; i < spec.puffs.Length; i++) { spec.puffs[i].x += dx; spec.puffs[i].y += dy; }
            AddToy(room, layers, FootY, plus, new Rect(zone.x + dx, zone.y + dy, zone.width, zone.height), promptX + dx, promptY + dy, input, child, spec);
        }

        const string shake = "12 13 12 13 14 15";
        foreach (var (layer, x, y) in StreetTrees) // yaprak döker
            Prop(layer + " 16", x, y, 0, new Rect(x - 8, y - 5, 16, 6), x, y - 40, new ToySpec
            {
                rest = "0-11", start = shake + " 12 15 14 15 0 0", fps = 11f, puffLife = 1.8f,
                puffs = new[] { ("Leaf", x - 14f, y - 42f, -.3f, -1.3f, 18f, 0f, 13, 2), ("Leaf", x + 14f, y - 44f, .3f, -1.4f, 18f, 0f, 15, 2) },
            });
        foreach (var (layer, x, half) in new[] { ("BedA", H + 137f, 30f), ("BedB", H + 248f, 13f), ("BedC", 363f, 31f), ("BedD", 1329f, 23f) })
            Prop(layer + " 16", x, 153, 0, new Rect(x - half, 153, half * 2f, 6), x, 126, new ToySpec
            {
                rest = "0-11", start = shake + " 0", fps = 11f, puffs = new[] { ("Petal", x, 142f, .3f, 1.3f, half, 0f, 13, 3) },
            });
        for (int i = 0; i < StreetBushes.Length; i++)
        {
            var b = StreetBushes[i];
            var room = Spot(b.layer, b.x, b.y);
            var body = Moving(room, b.layer, 12, HomeRoom.Order(room.Pos(0f, FootY).y), out _);
            var flip = body.gameObject.AddComponent<SpriteFlipbook>();
            SetSprites(flip, "frames", MoveFrames(room, b.layer, 12));
            var so = new UnityEditor.SerializedObject(flip);
            so.FindProperty("fps").floatValue = 5f;
            so.FindProperty("startAt").floatValue = i * 0.37f;
            so.ApplyModifiedPropertiesWithoutUndo();
        }
        foreach (float x in new[] { H + 242f, 456f })
            Prop("Mail 3", x, 215, 0, new Rect(x - 6, 212, 12, 5), x, 166, new ToySpec { start = "1 2", end = "1 0", stays = true, closeOnLeave = true });
        Prop("Bike 3", H + 280f, 157, 0, new Rect(H + 264, 158, 34, 4), H + 290f, 116, new ToySpec
        {
            start = "1 2 1 2 0*3 1 2 1 2 0", fps = 14f, puffs = new[] { ("Bell", H + 292f, 126f, .2f, 1.5f, 3f, 0f, 1, 1) },
        });
        Prop("Lamp 3", StreetPosts[0] + 20f, 224, 0, new Rect(StreetPosts[0] + 15, 219, 10, 5), StreetPosts[0] + 20f, 184, new ToySpec { lamp = 0, start = "2 0 2 1 2 0 0 2 2 1 2*7 1 2 0", fps = 13f });
        Prop("Bell 5", H + 176f, 141, 0, new Rect(H + 168, 154, 15, 5), H + 176f, 98, new ToySpec
        {
            start = "1-4 1-4 0*3 1-4", fps = 14f, puffs = new[] { ("Bell", H + 170f, 116f, -.3f, 1.4f, 2f, 0f, 1, 1) },
        });
        Prop("Cat 5", 358, 190, 38, new Rect(350, 208, 16, 5), 358, 168, new ToySpec { rest = "0 1", restFps = 1f, start = "2*5 3*6 2*4 4*7 2*4 1*3", fps = 9f });
        Prop("Ball 23", 1140, 178, 0, new Rect(1126, 174, 12, 5), 1132, 156, new ToySpec { start = "1-22 0", fps = 17f });
    }
}
