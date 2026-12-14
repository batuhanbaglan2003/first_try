using System.IO;
using UnityEditor;
using UnityEngine;

// Oda çizimleri (GDD 12): silah ve gelişim tezgâhı, arcade dolabı, çıkış masası, tüp arkasındaki güç paneli,
// portal platformu. Elle çizilmiş gibi sade piksel çizim, sabit palet. Sonra Aseprite'ta yeniden çizilebilir:
// dosya adları ve boyları aynı kaldıkça sahne kendiliğinden yeniyi kullanır.
public static partial class PrototypeBuilder
{
    // Oda paleti: koyu lacivert-gri tonlar + birkaç vurgu
    static readonly Color HK = Hex("#0B0C14");  // dış çizgi
    static readonly Color HD = Hex("#1B1E2E");  // koyu
    static readonly Color HM = Hex("#2C3150");  // orta
    static readonly Color HL = Hex("#454C72");  // açık
    static readonly Color HH = Hex("#68709A");  // parlak kenar
    static readonly Color HW = Hex("#B5B9CC");  // beyazımsı
    static readonly Color HS = Hex("#0F1220");  // kapalı ekran
    static readonly Color AR = Hex("#E8434F"), AB = Hex("#3D7BE0"), AY = Hex("#F2C641"), AG = Hex("#3FD16B"), AP = Hex("#8A6BD1"), AC = Hex("#7FE3F0");

    // Renkli piksel tuvali, (0,0) sol alt
    class Pal
    {
        public readonly int W, H;
        readonly Color[] c;
        public Pal(int w, int h) { W = w; H = h; c = new Color[w * h]; }
        public void Set(int x, int y, Color col) { if (x >= 0 && y >= 0 && x < W && y < H) c[y * W + x] = col; }
        public void Fill(int x, int y, int w, int h, Color col)
        {
            for (int j = y; j < y + h; j++) for (int i = x; i < x + w; i++) Set(i, j, col);
        }
        public void Ellipse(float cx, float cy, float rx, float ry, Color col)
        {
            for (int y = 0; y < H; y++)
                for (int x = 0; x < W; x++)
                {
                    float dx = (x + 0.5f - cx) / rx, dy = (y + 0.5f - cy) / ry;
                    if (dx * dx + dy * dy <= 1f) Set(x, y, col);
                }
        }
        // Dolu şeklin dış kenarına koyu çizgi
        public void Outline(Color col)
        {
            var copy = (Color[])c.Clone();
            bool Empty(int x, int y) => x < 0 || y < 0 || x >= W || y >= H || copy[y * W + x].a <= 0f;
            for (int y = 0; y < H; y++)
                for (int x = 0; x < W; x++)
                    if (!Empty(x, y) && (Empty(x - 1, y) || Empty(x + 1, y) || Empty(x, y - 1) || Empty(x, y + 1))) c[y * W + x] = col;
        }
        public void Save(string name)
        {
            string path = $"{SpriteDir}/{name}.png";
            var tex = new Texture2D(W, H, TextureFormat.RGBA32, false);
            tex.SetPixels(c);
            File.WriteAllBytes(path, tex.EncodeToPNG());
            Object.DestroyImmediate(tex);
            AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
            var importer = (TextureImporter)AssetImporter.GetAtPath(path);
            importer.textureType = TextureImporterType.Sprite;
            importer.spriteImportMode = SpriteImportMode.Single;
            importer.spritePixelsPerUnit = 16;
            importer.filterMode = FilterMode.Point;
            importer.textureCompression = TextureImporterCompression.Uncompressed;
            importer.alphaIsTransparency = true;
            importer.mipmapEnabled = false;
            importer.SaveAndReimport();
        }
    }

    // Tezgâh gövdesi: üst yüzey, ön yüz, çekmeceler, ayaklar (32x18)
    static Pal Bench(int h = 18)
    {
        var p = new Pal(32, h);
        p.Fill(3, 0, 3, 4, HD); p.Fill(26, 0, 3, 4, HD);      // ayaklar
        p.Fill(1, 3, 30, 8, HM);                              // ön yüz
        p.Fill(1, 10, 30, 1, HL);                             // ön kenar
        p.Fill(3, 5, 12, 4, HD); p.Fill(17, 5, 12, 4, HD);    // çekmeceler
        p.Fill(8, 7, 2, 1, HH); p.Fill(22, 7, 2, 1, HH);      // kulplar
        p.Fill(1, 11, 30, 6, HL);                             // üst yüzey
        p.Fill(1, 16, 30, 1, HH);                             // arka kenar
        return p;
    }

    static void GenerateHubArt()
    {
        // Silah tezgâhı: üstünde iki silah (kırmızı ve mavi şeritli)
        var p = Bench();
        p.Fill(4, 13, 9, 2, HD); p.Fill(13, 14, 4, 1, HD); p.Fill(6, 12, 2, 1, HD); p.Fill(5, 14, 3, 1, AR);
        p.Fill(19, 12, 8, 2, HD); p.Fill(27, 13, 3, 1, HD); p.Fill(21, 11, 2, 1, HD); p.Fill(20, 13, 3, 1, AB);
        p.Outline(HK);
        p.Save("HubWeaponBench");

        // Gelişim tezgâhı: üstünde dört renk çubuklu küçük monitör (32x26)
        p = Bench(26);
        p.Fill(14, 16, 4, 2, HM);                             // ayak
        p.Fill(8, 17, 16, 9, HD);                             // monitör kasası
        p.Fill(9, 18, 14, 7, HS);                             // ekran
        p.Fill(10, 19, 2, 2, AR); p.Fill(13, 19, 2, 4, AG); p.Fill(16, 19, 2, 3, AY); p.Fill(19, 19, 2, 5, AB);
        p.Fill(9, 24, 14, 1, HM);
        p.Outline(HK);
        p.Save("HubUpgradeBench");

        // Çıkış masası: üstünde disket (kaydet) (32x18)
        p = Bench();
        p.Fill(12, 11, 7, 6, AB); p.Fill(13, 14, 5, 3, HW); p.Fill(14, 11, 3, 2, HD); p.Fill(15, 15, 1, 1, HD);
        p.Fill(23, 12, 4, 2, HD); p.Fill(24, 13, 2, 1, AG); // küçük yeşil "açık" ışığı
        p.Outline(HK);
        p.Save("HubExitDesk");

        // Arcade dolabı (22x36): mor başlık, ekran, kumanda (kol ve iki düğme), jeton kapağı
        p = new Pal(22, 36);
        p.Fill(2, 0, 18, 30, HM);
        p.Fill(2, 0, 2, 30, HD); p.Fill(18, 0, 2, 30, HD);    // yan paneller
        p.Fill(1, 29, 20, 6, AP); p.Fill(3, 31, 16, 2, Hex("#B79BF0")); // başlık
        p.Fill(4, 15, 14, 12, HK); p.Fill(5, 16, 12, 10, HS); // ekran çerçevesi ve ekran
        p.Fill(1, 11, 20, 4, HL); p.Fill(1, 14, 20, 1, HH);   // kumanda paneli
        p.Fill(6, 13, 1, 3, HK); p.Fill(5, 15, 3, 2, AR);     // kol
        p.Fill(11, 13, 2, 1, AY); p.Fill(14, 13, 2, 1, AC);   // düğmeler
        p.Fill(8, 3, 6, 5, HD); p.Fill(10, 5, 2, 1, AY);      // jeton kapağı
        p.Outline(HK);
        p.Save("HubArcade");

        // Tüp arkasındaki güç paneli (24x56): havalandırma ızgarası, perçinler
        p = new Pal(24, 56);
        p.Fill(0, 0, 24, 56, HD);
        p.Fill(2, 2, 20, 52, HM);
        for (int y = 44; y < 52; y += 2) p.Fill(4, y, 16, 1, HD); // ızgara
        for (int y = 6; y < 12; y += 2) p.Fill(4, y, 16, 1, HD);
        p.Set(3, 53, HH); p.Set(20, 53, HH); p.Set(3, 2, HH); p.Set(20, 2, HH); // perçinler
        p.Outline(HK);
        p.Save("HubPowerPanel");

        // Portal platformu (56x36): basamaklı yuvarlak kaide, kenarında dört renk ışığı
        p = new Pal(56, 36);
        p.Ellipse(28f, 16f, 27f, 15f, HD);
        p.Ellipse(28f, 19f, 25f, 14f, HM);
        p.Ellipse(28f, 20f, 21f, 11.5f, HL);
        p.Ellipse(28f, 20.5f, 18f, 9.5f, HM);
        p.Set(28, 31, AR); p.Set(28, 30, AR);   // üst: kırmızı
        p.Set(48, 20, AB); p.Set(49, 20, AB);   // sağ: mavi
        p.Set(28, 10, AY); p.Set(28, 9, AY);    // alt: sarı
        p.Set(7, 20, AG); p.Set(8, 20, AG);     // sol: yeşil
        p.Outline(HK);
        p.Save("HubPortalPad");
    }

    // Kendi boyunda sprite'lı nesne (ölçek 1: 16 piksel = 1 birim)
    static GameObject CreateArt(string name, string sprite, Vector2 pos, int order)
    {
        var go = new GameObject(name);
        go.transform.position = pos;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = GameSprite(sprite);
        sr.sortingOrder = order;
        return go;
    }

    // Tüpten kapıya kablo: path dünya noktaları
    static void CreateCable(Tube tube, Vector2[] path)
    {
        var go = new GameObject("Cable_" + tube.Color);
        var cable = go.AddComponent<TubeCable>();
        var so = new SerializedObject(cable);
        so.FindProperty("tube").objectReferenceValue = tube;
        var pts = so.FindProperty("points");
        pts.arraySize = path.Length;
        for (int i = 0; i < path.Length; i++) pts.GetArrayElementAtIndex(i).vector2Value = path[i];
        so.FindProperty("square").objectReferenceValue = LoadSprite("Square");
        so.FindProperty("litMaterial").objectReferenceValue = UnlitMaterial;
        so.ApplyModifiedPropertiesWithoutUndo();
    }
}
