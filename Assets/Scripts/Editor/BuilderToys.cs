using UnityEditor;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

// Evin yeni küçük etkileşimleri (5d, 5. paket). Kareler HomeEk ve Ev*Ek dosyalarında (etkilesim2_oyun.py).
// Dört renk odasında saklı birer çocuk resmi vardır: o odanın boss'unu yazısız anlatır (GDD 1.1).
public static partial class PrototypeBuilder
{
    // Aynı oda, kareleri başka dosyadan
    static HouseRoom Extra(HouseRoom r, string moves) => new HouseRoom { file = r.file, moves = moves, w = r.w, h = r.h, root = r.root, center = r.center, lamps = r.lamps };

    // Resmin saklandığı eşya açılır, resim büyür; E ile ya da uzaklaşınca kapanır
    static ToySpec HintSpec() => new ToySpec { start = "1 1 2 2 2 3 4 5", end = "4 3 2 1", fps = 12f, stays = true, closeOnLeave = true };

    // Çocuğun odası: gerçek evde ve öbür boyutta aynı yerlerde. still: kareli hâli gelen eşyanın duran çizimi
    static void AddChildRoomToys(Transform root, bool night, Light2D lamp, GameObject still, InputActionAsset input, Transform child)
    {
        var room = new HouseRoom { file = "HomeRoom", moves = "HomeEk", w = HomeCanvasW, h = HomeCanvasH, root = root, center = Vector2.zero };
        room.lamps.Add(lamp);
        // Öbür boyutta lamba sönüktür: titreyip kısa süre yanar, yine söner
        AddToy(room, night ? "LampN 3" : "Lamp 3", 205f, 3, new Rect(30, 183, 7, 6), 20, 154, input, child, night
            ? new ToySpec { idle = 2, start = "1 2 2 1 0 1 0*9 1 0 2 0 1 2", fps = 13f, lamp = 0 }
            : new ToySpec { start = "1 0 2", end = "1 2 0", fps = 16f, stays = true, lamp = 0 });
        AddToy(room, "Drawer 4", 205f, 2, new Rect(30, 197, 8, 8), 46, 176, input, child, new ToySpec { start = "1-3", end = "2-0", fps = 14f, stays = true });
        AddToy(room, "Bear 5", 174f, 2, new Rect(38, 168, 12, 6), 31, 130, input, child, new ToySpec { start = "1 1 2 2 3 4 3 4 3 4 1 0", fps = 9f });
        AddToy(room, "Ball 32", 206f, 0, new Rect(106, 201, 12, 5), 112, 182, input, child, new ToySpec { start = "1-31 0", fps = 22f });
        AddToy(room, "Blocks 3", 196f, 0, new Rect(229, 189, 38, 8), 246, 158, input, child, new ToySpec
        {
            start = "1*2 2", end = "1*2 0", fps = 12f, stays = true, puffs = new[] { ("Dust", 246f, 190f, 0f, .8f, 20f, 0f, 2, 5) },
        });
        Object.DestroyImmediate(still);
    }

    // Aynadaki yansıma yalnız öbür boyutta göz kırpar ve karıncalanır
    static void AddHallToys(HouseRoom hall, bool night, InputActionAsset input, Transform child)
    {
        var room = Extra(hall, "EvKoridorEk");
        AddToy(room, "Mirror 4", 0f, -935, new Rect(400, 77, 9, 8), 409, 30, input, child, new ToySpec { start = night ? "1*12 2*4 1*7 3 1 3*4" : "1*20", fps = 12f });
        AddToy(room, "Shoe 5", 84f, 2, new Rect(376, 77, 9, 8), 380, 52, input, child, new ToySpec { start = "1 2 3 4*14 3 2 1 0", fps = 12f });
    }

    static void AddHouseToys(HouseRoom living, HouseRoom kitchen, HouseRoom bath, HouseRoom parents, HouseRoom laundry, InputActionAsset input, Transform child)
    {
        AddToy(Extra(living, "EvSalonEk"), "Buffet 3", 104f, 1, new Rect(289, 94, 8, 10), 304, 62, input, child, new ToySpec { start = "1 2", end = "1 0", stays = true });

        var room = Extra(kitchen, "EvMutfakEk");
        AddToy(room, "Pot 4", 92f, 1, new Rect(170, 79, 12, 13), 174, 36, input, child, new ToySpec
        {
            loop = "1 2 3 1 0", loopFps = 13f, loopTime = 2.4f, puffs = new[] { ("Steam", 173f, 50f, .1f, 1.3f, 6f, .2f, 0, 1) },
        });
        AddToy(room, "Cal 6,HintY 6", 0f, -935, new Rect(206, 79, 12, 13), 210, 74, input, child, HintSpec());

        room = Extra(bath, "EvBanyoEk");
        AddToy(room, "Roll 5", 0f, -936, new Rect(176, 77, 8, 10), 184, 54, input, child, new ToySpec { start = "1-4", end = "3-0", fps = 9f, stays = true });
        AddToy(room, "Towel 6,HintB 6", 0f, -935, new Rect(196, 77, 9, 6), 200, 74, input, child, HintSpec());

        room = Extra(parents, "EvYatakEk");
        AddToy(room, "Music 4", 92f, 2, new Rect(242, 79, 10, 12), 246, 46, input, child, new ToySpec
        {
            loop = "1 2 3 2", loopFps = 5f, stays = true, puffs = new[] { ("Note", 246f, 56f, 0f, 1.3f, 8f, .55f, 0, 1) },
        });
        AddToy(room, "Drw 6,HintR 6", 92f, 1, new Rect(194, 79, 8, 13), 204, 74, input, child, HintSpec());
        Object.DestroyImmediate(parents.parts["Weights"]);
        AddToy(room, "Dumbbell 5", 132f, 0, new Rect(38, 125, 18, 7), 48, 104, input, child, new ToySpec
        {
            start = "1 0 1 2 1 2 1 2 3*5 4 0", fps = 11f, puffs = new[] { ("Dust", 46f, 130f, 0f, .7f, 10f, 0f, 4, 4) },
        });

        room = Extra(laundry, "EvCamasirEk");
        AddToy(room, "Det 6,HintG 6", 0f, -935, new Rect(93, 80, 8, 10), 98, 74, input, child, HintSpec());
        AddToy(room, "Foam 3", 92f, 1, new Rect(106, 84, 16, 8), 113, 44, input, child, new ToySpec
        {
            start = "1", loop = "1 2", loopFps = 6f, loopTime = 2.8f, end = "1 0", puffs = new[] { ("Bubble", 113f, 70f, 0f, 1.5f, 8f, .16f, 0, 1) },
        });
    }
}
