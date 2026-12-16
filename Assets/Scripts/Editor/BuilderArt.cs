using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.U2D.Sprites;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.Tilemaps;

// Builder'ın görsel kısmı: zemin/duvar tileset'i (GDD 14.6), arayüz yer tutucu sprite'ları,
// ışıklar, Pixel Perfect kamera ve patlama partikülleri.
public static partial class PrototypeBuilder
{
    const string TileDir = "Assets/Art/Tiles";
    const string TilesetPath = TileDir + "/Tileset.png";
    const string UnlitMaterialPath = "Packages/com.unity.render-pipelines.universal/Runtime/Materials/Sprite-Unlit-Default.mat";

    // Düşmanlar, mermiler ve orb'lar ışıktan etkilenmez: karanlıkta da hep görünürler.
    static Material UnlitMaterial => AssetDatabase.LoadAssetAtPath<Material>(UnlitMaterialPath);

    class TileSet
    {
        public Tile[] floors;
        public Tile northWall, northTop, sideWall, southWall, cornerTop, cornerBottom;
    }

    // ---------- Tileset ----------

    // 9 tile tek bir 64x48 PNG'de (GDD 14.6). Sütun, satır (üstten):
    // 0: zemin, zemin çatlak, zemin taş, kuzey duvar ön yüzü
    // 1: kuzey duvar üst kenarı, yan duvar (sol), güney duvar, üst köşe (sol)
    // 2: alt köşe (sol)
    static readonly string[] TileNames =
    {
        "Floor0", "Floor1", "Floor2", "NorthFace",
        "NorthTop", "Side", "South", "CornerTop",
        "CornerBottom",
    };

    static TileSet EnsureTiles()
    {
        EnsureFolder(TileDir);
        // PNG sadece yoksa üretilir: elle düzenlenirse üzerine yazılmasın.
        if (!File.Exists(TilesetPath)) GenerateTileset();

        var sprites = new Dictionary<string, Sprite>();
        foreach (var o in AssetDatabase.LoadAllAssetRepresentationsAtPath(TilesetPath))
            if (o is Sprite s) sprites[s.name] = s;

        Tile MakeTile(string name, bool solid)
        {
            string path = $"{TileDir}/{name}.asset";
            var tile = AssetDatabase.LoadAssetAtPath<Tile>(path);
            if (tile == null)
            {
                tile = ScriptableObject.CreateInstance<Tile>();
                AssetDatabase.CreateAsset(tile, path);
            }
            tile.sprite = sprites[name];
            tile.flags = TileFlags.None; // sağ duvar ve köşeler için yatay çevirmeye izin ver
            tile.colliderType = solid ? Tile.ColliderType.Grid : Tile.ColliderType.None;
            EditorUtility.SetDirty(tile);
            return tile;
        }

        return new TileSet
        {
            floors = new[] { MakeTile("Floor0", false), MakeTile("Floor1", false), MakeTile("Floor2", false) },
            northWall = MakeTile("NorthFace", true),
            northTop = MakeTile("NorthTop", true),
            sideWall = MakeTile("Side", true),
            southWall = MakeTile("South", true),
            cornerTop = MakeTile("CornerTop", true),
            cornerBottom = MakeTile("CornerBottom", true),
        };
    }

    static void GenerateTileset()
    {
        const int W = 64, H = 48;
        var px = new Color32[W * H];
        Color32 bg = Hex("#0B0B12");
        for (int i = 0; i < px.Length; i++) px[i] = bg;

        Color32 floor = Hex("#1C2033"), floorDetail = Hex("#252A40"), floorDark = Hex("#171A2A");
        Color32 top = Hex("#3A3F5C"), topLight = Hex("#474D6E"), face = Hex("#2A2E45"), mortar = Hex("#22253A"), shadow = Hex("#14162A");

        // (cx, cy) üstten sayılan hücre; (x, y) hücre içinde, y üstten aşağı
        void Put(int cx, int cy, int x, int y, Color32 c) => px[(H - 1 - (cy * 16 + y)) * W + cx * 16 + x] = c;
        void Fill(int cx, int cy, Color32 c) { for (int y = 0; y < 16; y++) for (int x = 0; x < 16; x++) Put(cx, cy, x, y, c); }
        // Sabit tohumlu sözde rastgele: her üretimde aynı desen
        int Hash(int a, int b, int seed) { unchecked { int h = a * 73856093 ^ b * 19349663 ^ seed * 83492791; return (h ^ (h >> 13)) & 0x7fffffff; } }

        // Zemin tabanı: düşük kontrastlı serpiştirilmiş noktalar
        for (int t = 0; t < 3; t++)
        {
            Fill(t, 0, floor);
            for (int y = 0; y < 16; y++)
                for (int x = 0; x < 16; x++)
                    if (Hash(x, y, t) % 23 == 0) Put(t, 0, x, y, floorDetail);
        }
        // Zemin 1: ince çatlak
        int[] crack = { 3, 4, 4, 5, 6, 6, 7, 8 };
        for (int i = 0; i < crack.Length; i++) { Put(1, 0, 4 + i, crack[i], floorDark); if (i % 3 == 0) Put(1, 0, 4 + i, crack[i] + 1, floorDark); }
        // Zemin 2: birkaç küçük taş
        foreach (var (x, y) in new[] { (3, 4), (10, 9), (6, 12) })
        {
            Put(2, 0, x, y, floorDetail); Put(2, 0, x + 1, y, floorDetail);
            Put(2, 0, x, y + 1, floorDetail); Put(2, 0, x + 1, y + 1, floorDark);
        }

        // Kuzey duvar ön yüzü: üstte kenar şeridi, tuğla dokusu, altta gölge çizgisi
        Fill(3, 0, face);
        for (int y = 0; y < 16; y++)
            for (int x = 0; x < 16; x++)
            {
                if (y < 3) Put(3, 0, x, y, y == 0 ? topLight : top);
                else if (y == 15) Put(3, 0, x, y, shadow);
                else if ((y - 3) % 4 == 3) Put(3, 0, x, y, mortar);
                else if (((y - 3) / 4) % 2 == 0 ? x == 7 : x == 15) Put(3, 0, x, y, mortar);
            }

        // Kuzey duvar üst kenarı
        Fill(0, 1, top);
        for (int x = 0; x < 16; x++) Put(0, 1, x, 0, topLight);

        // Yan duvar (sol): üst yüz, iç (sağ) kenarda koyu çizgi
        Fill(1, 1, top);
        for (int y = 0; y < 16; y++) { Put(1, 1, 14, y, face); Put(1, 1, 15, y, shadow); }

        // Güney duvar: üst yüz, iç (üst) kenarda açık çizgi
        Fill(2, 1, top);
        for (int x = 0; x < 16; x++) { Put(2, 1, x, 0, topLight); Put(2, 1, x, 1, topLight); }

        // Üst köşe (sol): üst yüz, sağ alt köşede ön yüz başlangıcı
        Fill(3, 1, top);
        for (int y = 3; y < 16; y++) { Put(3, 1, 14, y, face); Put(3, 1, 15, y, y == 15 ? shadow : face); }
        for (int x = 0; x < 16; x++) Put(3, 1, x, 0, topLight);

        // Alt köşe (sol): üst yüz, iç kenarlarda çizgi
        Fill(0, 2, top);
        for (int y = 0; y < 16; y++) Put(0, 2, 15, y, shadow);
        for (int x = 0; x < 16; x++) Put(0, 2, x, 0, topLight);

        var tex = new Texture2D(W, H, TextureFormat.RGBA32, false);
        tex.SetPixels32(px);
        File.WriteAllBytes(TilesetPath, tex.EncodeToPNG());
        Object.DestroyImmediate(tex);

        AssetDatabase.ImportAsset(TilesetPath);
        var importer = (TextureImporter)AssetImporter.GetAtPath(TilesetPath);
        importer.textureType = TextureImporterType.Sprite;
        importer.spriteImportMode = SpriteImportMode.Multiple;
        importer.spritePixelsPerUnit = 16;
        importer.filterMode = FilterMode.Point;
        importer.textureCompression = TextureImporterCompression.Uncompressed;
        importer.isReadable = true;
        importer.SaveAndReimport();

        // 16x16 ızgarayla dilimle (Sprite Editor > Slice > Grid By Cell Size 16x16 ile aynı)
        var factory = new SpriteDataProviderFactories();
        factory.Init();
        var provider = factory.GetSpriteEditorDataProviderFromObject(importer);
        provider.InitSpriteEditorDataProvider();
        var rects = new List<SpriteRect>();
        var pairs = new List<SpriteNameFileIdPair>();
        for (int i = 0; i < TileNames.Length; i++)
        {
            int col = i % 4, row = i / 4;
            var r = new SpriteRect
            {
                name = TileNames[i],
                rect = new Rect(col * 16, H - 16 - row * 16, 16, 16),
                alignment = SpriteAlignment.Center,
                pivot = new Vector2(0.5f, 0.5f),
                spriteID = GUID.Generate(),
            };
            rects.Add(r);
            pairs.Add(new SpriteNameFileIdPair(r.name, r.spriteID));
        }
        provider.SetSpriteRects(rects.ToArray());
        provider.GetDataProvider<ISpriteNameFileIdDataProvider>()?.SetNameFileIdPairs(pairs);
        provider.Apply();
        importer.SaveAndReimport();
    }

    // Zemin ve çevresinde 1 tile duvar: iki Tilemap (GDD 14.6, 5. adım).
    static Tilemap CreateTileRoom(TileSet tiles, int w, int h, RectInt[] obstacles = null)
    {
        var grid = new GameObject("Grid").AddComponent<Grid>();

        var floorMap = CreateTilemap(grid.transform, "Floor", -10);
        var wallMap = CreateTilemap(grid.transform, "Walls", -5);
        wallMap.gameObject.layer = LayerMask.NameToLayer("Wall");

        int x0 = -w / 2, y0 = -h / 2; // iç alan [x0, x0+w) x [y0, y0+h)
        for (int y = y0; y < y0 + h; y++)
            for (int x = x0; x < x0 + w; x++)
            {
                // Çoğunlukla düz zemin, arada bir varyasyon (sabit desen)
                int r = Mathf.Abs((x * 7349 + y * 1931) ^ 0x5bd1) % 10;
                floorMap.SetTile(new Vector3Int(x, y, 0), tiles.floors[r < 8 ? 0 : r == 8 ? 1 : 2]);
            }

        var flip = Matrix4x4.Scale(new Vector3(-1, 1, 1));
        int left = x0 - 1, right = x0 + w, bottom = y0 - 1, topY = y0 + h;
        for (int x = x0; x < x0 + w; x++)
        {
            wallMap.SetTile(new Vector3Int(x, topY, 0), tiles.northWall);
            wallMap.SetTile(new Vector3Int(x, bottom, 0), tiles.southWall);
        }
        for (int y = y0; y < y0 + h; y++)
        {
            SetTile(wallMap, new Vector3Int(left, y, 0), tiles.sideWall, false);
            SetTile(wallMap, new Vector3Int(right, y, 0), tiles.sideWall, true);
        }
        SetTile(wallMap, new Vector3Int(left, topY, 0), tiles.cornerTop, false);
        SetTile(wallMap, new Vector3Int(right, topY, 0), tiles.cornerTop, true);
        SetTile(wallMap, new Vector3Int(left, bottom, 0), tiles.cornerBottom, false);
        SetTile(wallMap, new Vector3Int(right, bottom, 0), tiles.cornerBottom, true);

        // Arena içindeki duvar blokları: alt sıra ön yüz, üst sıralar üst yüz
        if (obstacles != null)
            foreach (RectInt b in obstacles)
                for (int y = b.yMin; y < b.yMax; y++)
                    for (int x = b.xMin; x < b.xMax; x++)
                        wallMap.SetTile(new Vector3Int(x, y, 0), y == b.yMin ? tiles.northWall : tiles.northTop);

        // Duvar çarpışması: tile çarpıştırıcıları tek bir parçada birleşir
        var rb = wallMap.gameObject.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Static;
        var tc = wallMap.gameObject.AddComponent<TilemapCollider2D>();
        tc.compositeOperation = Collider2D.CompositeOperation.Merge;
        var composite = wallMap.gameObject.AddComponent<CompositeCollider2D>();
        composite.geometryType = CompositeCollider2D.GeometryType.Polygons; // içi dolu: mermi tetikleyicisi kaçmasın

        void SetTile(Tilemap map, Vector3Int pos, Tile tile, bool flipped)
        {
            map.SetTile(pos, tile);
            if (flipped) map.SetTransformMatrix(pos, flip);
        }
        return wallMap;
    }

    // Çukur katmanı (GDD 9.1): görünmez tilemap, sadece çarpışma (oyuncu ve düşman, mermi değil)
    static Tilemap CreatePitMap(Transform grid)
    {
        var map = CreateTilemap(grid, "Pits", -6);
        map.gameObject.layer = LayerMask.NameToLayer("Pit");
        map.GetComponent<TilemapRenderer>().enabled = false;
        var rb = map.gameObject.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Static;
        var tc = map.gameObject.AddComponent<TilemapCollider2D>();
        tc.compositeOperation = Collider2D.CompositeOperation.Merge;
        map.gameObject.AddComponent<CompositeCollider2D>().geometryType = CompositeCollider2D.GeometryType.Polygons;
        return map;
    }

    static Tilemap CreateTilemap(Transform grid, string name, int order)
    {
        var go = new GameObject(name);
        go.transform.SetParent(grid, false);
        var map = go.AddComponent<Tilemap>();
        var r = go.AddComponent<TilemapRenderer>();
        r.sortingOrder = order;
        return map;
    }

    // ---------- Arayüz yer tutucu sprite'ları ----------

    // Satırlar üstten aşağı. '#' dolu, '.' boş.
    static readonly string[] HeartPixels =
    {
        "................",
        "................",
        "..####....####..",
        ".######..######.",
        "################",
        "################",
        "################",
        "################",
        ".##############.",
        "..############..",
        "...##########...",
        "....########....",
        ".....######.....",
        "......####......",
        ".......##.......",
        "................",
    };

    // E tuşu: çerçeve ve E harfi
    static readonly string[] KeyEPixels =
    {
        "................",
        ".##############.",
        ".#............#.",
        ".#............#.",
        ".#...######...#.",
        ".#...##.......#.",
        ".#...##.......#.",
        ".#...#####....#.",
        ".#...##.......#.",
        ".#...##.......#.",
        ".#...######...#.",
        ".#............#.",
        ".#............#.",
        ".##############.",
        "..############..",
        "................",
    };

    static void EnsureUiSprites()
    {
        MakeSprite("Heart", (x, y) => HeartPixels[15 - y][x] == '#');
        MakeSprite("KeyE", (x, y) => KeyEPixels[15 - y][x] == '#');
        MakeCardSprite();
        // Ekran kenarı oku: sağa bakan üçgen
        MakeSprite("Arrow", (x, y) => x >= 4 && x <= 13 && Mathf.Abs(y - 7.5f) <= (13 - x) * 0.67f + 0.5f);
    }

    // Silah kartı: 1 piksel beyaz çerçeve, koyu iç. 9-slice ile her boyuta uzar.
    // Tek parça olduğu için yarı saydam yapılınca çerçeve içinden görünmez.
    static void MakeCardSprite()
    {
        string path = $"{PlaceholderDir}/Card.png";
        if (File.Exists(path)) return;

        var tex = new Texture2D(8, 8, TextureFormat.RGBA32, false);
        Color inner = Hex("#2A2E45");
        for (int y = 0; y < 8; y++)
            for (int x = 0; x < 8; x++)
                tex.SetPixel(x, y, x == 0 || y == 0 || x == 7 || y == 7 ? (Color)White : inner);
        File.WriteAllBytes(path, tex.EncodeToPNG());
        Object.DestroyImmediate(tex);

        AssetDatabase.ImportAsset(path);
        var importer = (TextureImporter)AssetImporter.GetAtPath(path);
        importer.textureType = TextureImporterType.Sprite;
        importer.spriteImportMode = SpriteImportMode.Single;
        importer.spritePixelsPerUnit = 16;
        importer.filterMode = FilterMode.Point;
        importer.textureCompression = TextureImporterCompression.Uncompressed;
        importer.spriteBorder = new Vector4(2, 2, 2, 2);
        importer.SaveAndReimport();
    }

    // ---------- Kamera ve ışık ----------

    // Pixel Perfect Camera (GDD 14.1): 16 PPU, verilen referans çözünürlük.
    static GameObject CreatePixelCamera(int refW, int refH)
    {
        var go = new GameObject("Main Camera");
        go.tag = "MainCamera";
        go.transform.position = new Vector3(0, 0, -10);
        var cam = go.AddComponent<Camera>();
        cam.orthographic = true;
        cam.orthographicSize = refH / 2f / 16f;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = Background;
        go.AddComponent<UniversalAdditionalCameraData>();

        var ppc = go.AddComponent<PixelPerfectCamera>();
        ppc.assetsPPU = 16;
        ppc.refResolutionX = refW;
        ppc.refResolutionY = refH;
        // Pencere hangi boyutta olursa olsun tam referans alanı gösterilsin, ekran dolsun.
        ppc.gridSnapping = PixelPerfectCamera.GridSnapping.UpscaleRenderTexture;
        ppc.cropFrame = PixelPerfectCamera.CropFrame.StretchFill;

        go.AddComponent<CameraShake>();
        go.AddComponent<AudioListener>();
        return go;
    }

    static Light2D CreateGlobalLight(float intensity)
    {
        var go = new GameObject("Global Light 2D");
        var light = go.AddComponent<Light2D>();
        light.lightType = Light2D.LightType.Global;
        light.intensity = intensity; // GDD 14.1: sahnede düşük bir Global Light
        return light;
    }

    static Light2D AddPointLight(GameObject parent, Color color, float outerRadius, float intensity, float innerRadius = 0.3f)
    {
        var go = new GameObject("Light");
        go.transform.SetParent(parent.transform, false);
        var light = go.AddComponent<Light2D>();
        light.lightType = Light2D.LightType.Point;
        light.color = color;
        light.intensity = intensity;
        light.pointLightOuterRadius = outerRadius;
        light.pointLightInnerRadius = innerRadius;
        light.falloffIntensity = 0.6f;
        return light;
    }

    // ---------- Partiküller ----------

    static ParticleSystem BuildExplosionParticles()
    {
        var go = new GameObject("ExplosionParticles");
        var ps = go.AddComponent<ParticleSystem>();
        ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);

        var main = ps.main;
        main.duration = 0.5f;
        main.loop = false;
        main.playOnAwake = false;
        main.startLifetime = new ParticleSystem.MinMaxCurve(0.25f, 0.5f);
        main.startSpeed = new ParticleSystem.MinMaxCurve(2f, 7f);
        main.startSize = new ParticleSystem.MinMaxCurve(2f / 16f, 4f / 16f); // 2-4 piksellik kareler
        main.maxParticles = 40;
        main.simulationSpace = ParticleSystemSimulationSpace.World;
        main.stopAction = ParticleSystemStopAction.Destroy;

        var emission = ps.emission;
        emission.rateOverTime = 0f;
        emission.SetBursts(new[] { new ParticleSystem.Burst(0f, 28) });

        var shape = ps.shape;
        shape.shapeType = ParticleSystemShapeType.Circle;
        shape.radius = 0.3f;

        var size = ps.sizeOverLifetime;
        size.enabled = true;
        size.size = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0, 1, 1, 0));

        var r = go.GetComponent<ParticleSystemRenderer>();
        r.sharedMaterial = UnlitMaterial;
        r.sortingOrder = 13;

        return SavePrefab(go, "ExplosionParticles").GetComponent<ParticleSystem>();
    }
}
