using System.IO;
using UnityEditor;
using UnityEngine;

// Koddan üretilen piksel çizimler (GDD 14.5'in geometrik kısmı): orb'lar, mermiler, namlu parlaması,
// patlama, mayın ve arayüz ikonları. Hepsi beyaz ve gri tonlarda çizilir, renk koddan verilir (GDD 14.3).
// Dosyalar Assets/Art/Sprites altına yazılır; her kurulumda yeniden üretilir.
// Aseprite'ta elle çizilen bir dosya aynı ada konursa onun yerine o kullanılabilir (üretici üzerine yazar, dikkat).
public static partial class PrototypeBuilder
{
    const string SpriteDir = "Assets/Art/Sprites";

    [MenuItem("Dört Tüp/Sprite'ları üret", priority = 30)]
    public static void GenerateSprites()
    {
        EnsureFolder(SpriteDir);
        GenerateOrbs();
        GenerateBullets();
        GenerateEffects();
        GenerateIcons();
        AssignWeaponSprites();
        AssetDatabase.SaveAssets();
        Debug.Log("[PrototypeBuilder] Sprite'lar üretildi: " + SpriteDir);
    }

    // ---------- Çizim tuvali ----------

    // Küçük piksel tuvali: v parlaklık (0-1), a saydamlık. (0,0) sol alt.
    class Px
    {
        public readonly int W, H;
        readonly Color[] c;

        public Px(int w, int h)
        {
            W = w; H = h;
            c = new Color[w * h];
        }

        public void Set(int x, int y, float v, float a = 1f)
        {
            if (x < 0 || y < 0 || x >= W || y >= H) return;
            c[y * W + x] = new Color(v, v, v, a);
        }

        public bool Filled(int x, int y) => x >= 0 && y >= 0 && x < W && y < H && c[y * W + x].a > 0f;

        // Merkezi (cx, cy) piksel köşesinde, yarıçapı r olan dolu daire
        public void Disc(float cx, float cy, float r, float v, float a = 1f)
        {
            for (int y = 0; y < H; y++)
                for (int x = 0; x < W; x++)
                {
                    float dx = x + 0.5f - cx, dy = y + 0.5f - cy;
                    if (dx * dx + dy * dy <= r * r) Set(x, y, v, a);
                }
        }

        public void Ring(float cx, float cy, float r, float thickness, float v, float a = 1f)
        {
            for (int y = 0; y < H; y++)
                for (int x = 0; x < W; x++)
                {
                    float dx = x + 0.5f - cx, dy = y + 0.5f - cy, d = Mathf.Sqrt(dx * dx + dy * dy);
                    if (d <= r && d >= r - thickness) Set(x, y, v, a);
                }
        }

        // Dolu şeklin dış kenarını koyulaştırır (okunurluk için)
        public void Outline(float v)
        {
            var copy = (Color[])c.Clone();
            for (int y = 0; y < H; y++)
                for (int x = 0; x < W; x++)
                {
                    if (copy[y * W + x].a <= 0f) continue;
                    bool edge = x == 0 || y == 0 || x == W - 1 || y == H - 1
                        || copy[y * W + x - 1].a <= 0f || copy[y * W + x + 1].a <= 0f
                        || copy[(y - 1) * W + x].a <= 0f || copy[(y + 1) * W + x].a <= 0f;
                    if (edge) c[y * W + x] = new Color(v, v, v, copy[y * W + x].a);
                }
        }

        public void Save(string name, int ppu = 16)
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
            importer.spritePixelsPerUnit = ppu;
            importer.filterMode = FilterMode.Point;
            importer.textureCompression = TextureImporterCompression.Uncompressed;
            importer.alphaIsTransparency = true;
            importer.mipmapEnabled = false;
            importer.SaveAndReimport();
        }
    }

    static Sprite GameSprite(string name) => AssetDatabase.LoadAssetAtPath<Sprite>($"{SpriteDir}/{name}.png");

    static Sprite[] GameSprites(string prefix, int count)
    {
        var a = new Sprite[count];
        for (int i = 0; i < count; i++) a[i] = GameSprite($"{prefix}_{i}");
        return a;
    }

    // ---------- Orb'lar (GDD 9.3): 8, 10, 12, 14 piksel, 2'şer parıltı karesi ----------

    static readonly int[] OrbSizes = { 8, 10, 12, 14 };

    static void GenerateOrbs()
    {
        for (int tier = 0; tier < OrbSizes.Length; tier++)
        {
            int s = OrbSizes[tier];
            for (int frame = 0; frame < 2; frame++)
            {
                var p = new Px(s, s);
                float c = s / 2f;
                p.Disc(c, c, c, 0.85f);
                p.Outline(0.6f);
                // Büyük orb'larda parlak çekirdek
                if (tier >= 2) p.Disc(c, c, c * 0.45f, 1f);
                // Sol üstte parlama; ikinci karede biraz daha büyük ve sağ altta küçük bir yansıma
                int h = Mathf.Max(1, s / 5);
                for (int y = 0; y < h; y++)
                    for (int x = 0; x < h; x++)
                        p.Set(Mathf.RoundToInt(c - c * 0.45f) + x - (frame == 1 ? 1 : 0), Mathf.RoundToInt(c + c * 0.3f) + y, 1f);
                if (frame == 1) p.Set(Mathf.RoundToInt(c + c * 0.4f), Mathf.RoundToInt(c - c * 0.45f), 1f);
                p.Save($"Orb{s}_{frame}");
            }
        }
    }

    // ---------- Mermiler (GDD 14.5): sağa bakar, kod döndürür ----------

    static void GenerateBullets()
    {
        // Oyuncu mermisi 6x3: parlak uç, arkaya doğru incelen gövde
        var p = new Px(6, 3);
        for (int x = 0; x < 6; x++) p.Set(x, 1, x >= 4 ? 1f : 0.85f, x == 0 ? 0.5f : 1f);
        for (int x = 2; x < 5; x++) { p.Set(x, 0, 0.7f); p.Set(x, 2, 0.7f); }
        p.Save("BulletBolt");

        // Sniper 12x2: arkadan öne kuvvetlenen ince iz
        p = new Px(12, 2);
        for (int x = 0; x < 12; x++)
        {
            float a = Mathf.Lerp(0.25f, 1f, x / 11f);
            p.Set(x, 0, x >= 9 ? 1f : 0.8f, a);
            p.Set(x, 1, x >= 9 ? 1f : 0.8f, a);
        }
        p.Save("BulletSniper");

        // Bomba 6x6: yuvarlak gövde, parlama ve fitil
        p = new Px(6, 6);
        p.Disc(3f, 2.6f, 2.6f, 0.8f);
        p.Outline(0.55f);
        p.Set(2, 3, 1f);
        p.Set(4, 5, 1f);
        p.Save("BulletBomb");

        // Saçma 5x5: iri boncuk, sol üstte parlama
        p = new Px(5, 5);
        p.Disc(2.5f, 2.5f, 2.6f, 0.85f);
        p.Outline(0.6f);
        p.Set(1, 3, 1f); p.Set(2, 2, 1f);
        p.Save("BulletPellet");

        // Alev 8x8: yumuşak kenarlı alev topu (kod büyütüp söndürür)
        p = new Px(8, 8);
        p.Disc(4f, 4f, 3.6f, 0.75f, 0.55f);
        p.Disc(4.5f, 4f, 2.6f, 0.9f, 0.85f);
        p.Disc(5f, 4f, 1.4f, 1f);
        p.Save("BulletFlame");

        // Şimşek 12x4: zikzak
        p = new Px(12, 4);
        int[] zig = { 1, 2, 2, 3, 2, 1, 0, 1, 2, 2, 1, 1 };
        for (int x = 0; x < 12; x++)
        {
            p.Set(x, zig[x], 1f);
            if (x > 0 && zig[x] != zig[x - 1]) p.Set(x, zig[x - 1], 0.8f);
        }
        p.Save("BulletLightning");

        // Bumerang 8x8: V şekli (kod döndürür)
        p = new Px(8, 8);
        for (int i = 0; i < 7; i++)
        {
            p.Set(i, 6, 0.9f); p.Set(i, 7, 0.7f);   // üst kol
            p.Set(1, 6 - i, 0.9f); p.Set(0, 6 - i, 0.7f); // sol kol
        }
        p.Set(1, 6, 1f);
        p.Save("BulletBoomerang");

        // Roket 8x4: sivri burun, gövde, kanatçık, arkada alev
        p = new Px(8, 4);
        for (int x = 2; x < 7; x++) { p.Set(x, 1, 0.85f); p.Set(x, 2, 0.85f); }
        p.Set(7, 1, 1f); p.Set(7, 2, 1f);
        p.Set(2, 0, 0.6f); p.Set(2, 3, 0.6f); p.Set(3, 0, 0.6f); p.Set(3, 3, 0.6f);
        p.Set(1, 1, 1f, 0.7f); p.Set(1, 2, 1f, 0.7f); p.Set(0, 1, 1f, 0.35f); p.Set(0, 2, 1f, 0.35f);
        p.Save("BulletRocket");

        // Düşman mermisi 6x6: koyu kenarlı, parlak merkezli top (oyuncu mermisinden ayırt edilsin)
        p = new Px(6, 6);
        p.Disc(3f, 3f, 3f, 0.85f);
        p.Outline(0.5f);
        p.Disc(3f, 3f, 1.2f, 1f);
        p.Save("BulletEnemy");

        // Mayın 8x8: dört dikenli yuvarlak, ortada ışık
        p = new Px(8, 8);
        p.Disc(4f, 4f, 2.8f, 0.7f);
        p.Outline(0.5f);
        p.Set(3, 7, 0.8f); p.Set(4, 7, 0.8f); p.Set(3, 0, 0.8f); p.Set(4, 0, 0.8f);
        p.Set(0, 3, 0.8f); p.Set(0, 4, 0.8f); p.Set(7, 3, 0.8f); p.Set(7, 4, 0.8f);
        p.Set(3, 4, 1f); p.Set(4, 4, 1f); p.Set(3, 3, 1f); p.Set(4, 3, 1f);
        p.Save("Mine");
    }

    // I paketi: silah adı -> mermi/vuruş Aseprite dosyası, kare sayısı ve kare süresi (sn).
    static (string file, int frames, float time) BulletSpec(string displayName) => displayName switch
    {
        "Tek Atış" => ("BulletSingle", 2, 0.08f),
        "Üçlü Atış" => ("BulletTriple", 2, 0.08f),
        "Taramalı" => ("BulletAuto", 2, 0.06f),
        "Sniper" => ("BulletSniper", 2, 0.07f),
        "Pompalı" => ("BulletShotgun", 2, 0.08f),
        "Buz Tüfeği" => ("BulletIce", 2, 0.09f),
        "Alev Püskürtücü" => ("BulletFlame", 4, 0.07f),
        "Bumerang" => ("BulletBoomerang", 4, 0.06f),
        "Bomba Atar" => ("BulletBomb", 2, 0.09f),
        "Güdümlü Roket" => ("BulletRocket", 2, 0.07f),
        "Mayın Bırakıcı" => ("BulletMines", 2, 0.26f),
        "Dolan Top" => ("BulletCharge", 12, 0.08f), // altı boy, ikişer kare
        "Seken Disk" => ("BulletDisc", 4, 0.035f),
        "Elektrik Küresi" => ("BulletOrb", 4, 0.07f),
        "Yapışkan Bomba" => ("BulletSticky", 5, 0.1f), // uçuş 2, yapışmış, lamba sönük ve yanık
        _ => (null, 0, 0f), // Lazer (Beam) ve Şimşek (Arc) mermi atmaz
    };

    static (string file, int frames, float time) HitSpec(string displayName) => displayName switch
    {
        "Tek Atış" => ("HitSingle", 3, 0.06f),
        "Üçlü Atış" => ("HitTriple", 3, 0.06f),
        "Taramalı" => ("HitAuto", 2, 0.055f),
        "Sniper" => ("HitSniper", 4, 0.055f),
        "Pompalı" => ("HitShotgun", 3, 0.06f),
        "Buz Tüfeği" => ("HitIce", 4, 0.065f),
        "Alev Püskürtücü" => ("HitFlame", 3, 0.06f),
        "Şimşek" => ("HitLightning", 3, 0.055f),
        "Bumerang" => ("HitBoomerang", 3, 0.06f),
        "Bomba Atar" => ("HitBomb", 5, 0.06f),
        "Güdümlü Roket" => ("HitRocket", 5, 0.06f),
        "Mayın Bırakıcı" => ("HitMines", 5, 0.06f),
        "Lazer" => ("HitLaser", 3, 0.06f),
        "Dolan Top" => ("HitShotgun", 3, 0.06f),
        "Seken Disk" => ("HitTriple", 3, 0.06f),
        "Elektrik Küresi" => ("HitLightning", 3, 0.055f),
        "Yapışkan Bomba" => ("HitBomb", 5, 0.06f),
        _ => (null, 0, 0f),
    };

    // Silah verisine mermi ve vuruş sprite'ları (I paketi Aseprite dosyaları). Lazer ve Şimşek mermi atmaz.
    static void AssignWeaponSprites()
    {
        foreach (string guid in AssetDatabase.FindAssets("t:WeaponData", new[] { DataDir }))
        {
            var w = AssetDatabase.LoadAssetAtPath<WeaponData>(AssetDatabase.GUIDToAssetPath(guid));
            var center = new Vector2(0.5f, 0.5f);
            var bs = BulletSpec(w.displayName);
            if (bs.file != null)
            {
                var bf = AsepriteLayer(bs.file, "Body", bs.frames, center);
                if (bf != null) { w.bulletFrames = bf; w.bulletSprite = bf[0]; w.bulletFrameTime = bs.time; }
            }
            var hs = HitSpec(w.displayName);
            if (hs.file != null)
            {
                var hf = AsepriteLayer(hs.file, "Body", hs.frames, center);
                if (hf != null) { w.hitFrames = hf; w.hitFrameTime = hs.time; }
            }
            string icon = w.displayName switch
            {
                "Tek Atış" => "WIcon_Single",
                "Üçlü Atış" => "WIcon_Triple",
                "Pompalı" => "WIcon_Shotgun",
                "Alev Püskürtücü" => "WIcon_Flame",
                "Sniper" => "WIcon_Sniper",
                "Lazer" => "WIcon_Laser",
                "Buz Tüfeği" => "WIcon_Ice",
                "Taramalı" => "WIcon_Rapid",
                "Şimşek" => "WIcon_Lightning",
                "Bumerang" => "WIcon_Boomerang",
                "Bomba Atar" => "WIcon_Bomb",
                "Mayın Bırakıcı" => "WIcon_Mine",
                "Güdümlü Roket" => "WIcon_Rocket",
                _ => null,
            };
            if (icon != null && w.icon == null) w.icon = GameSprite(icon);
            (w.displayNameEn, w.descriptionEn) = w.displayName switch
            {
                "Tek Atış" => ("Single Shot", "Your trusty starter gun."),
                "Üçlü Atış" => ("Triple Shot", "3 bullets in a narrow fan. Up close, all three hit."),
                "Sniper" => ("Sniper", "Slow and deadly, pierces 5 enemies. Hurts tough ones too."),
                "Taramalı" => ("Machine Gun", "Very fast, weak bullets."),
                "Bomba Atar" => ("Grenade Launcher", "Explodes on impact or after 0.8 s, 2 unit radius."),
                "Pompalı" => ("Shotgun", "9 big pellets in a tight cluster. 1.6x harder point-blank."),
                "Buz Tüfeği" => ("Ice Rifle", "Leaves ice where it lands: enemies on it are 60% slower for 3 s."),
                "Şimşek" => ("Lightning", "An instant arc (~11 units) that jumps to 3 enemies within 5 units."),
                "Mayın Bırakıcı" => ("Mine Layer", "Hunter mines: hop onto nearby enemies and set off the mines around them. Up to 6."),
                "Alev Püskürtücü" => ("Flamer", "A stream of fire (~6 units), passes through 3 enemies, no knockback."),
                "Lazer" => ("Laser", "Hold: a beam up to the wall that hits everything it touches."),
                "Bumerang" => ("Boomerang", "Flies 9 units, spins there for half a second, then returns. Pierces everything."),
                "Güdümlü Roket" => ("Homing Rocket", "Turns toward the nearest enemy, explodes in a 2 unit radius."),
                "Dolan Top" => ("Charge Ball", "Hold to grow it. At full size it pierces everyone."),
                "Seken Disk" => ("Ricochet Disc", "Bounces off walls and hits harder each time."),
                "Elektrik Küresi" => ("Shock Orb", "Drifts slowly and shocks the 3 nearest enemies."),
                "Yapışkan Bomba" => ("Sticky Bomb", "Sticks to an enemy or a wall, then explodes."),
                _ => (w.displayNameEn, w.descriptionEn),
            };
            EditorUtility.SetDirty(w);
        }
    }

    // ---------- Efektler ----------

    static void GenerateEffects()
    {
        // Namlu parlaması 8x8, 2 kare: yıldız ve baklava
        var p = new Px(8, 8);
        for (int i = 0; i < 8; i++) { p.Set(i, 3, 0.9f); p.Set(i, 4, 0.9f); p.Set(3, i, 0.9f); p.Set(4, i, 0.9f); }
        p.Disc(4f, 4f, 1.6f, 1f);
        p.Save("Flash_0");
        p = new Px(8, 8);
        for (int y = 0; y < 8; y++)
            for (int x = 0; x < 8; x++)
                if (Mathf.Abs(x + 0.5f - 4f) + Mathf.Abs(y + 0.5f - 4f) <= 3.5f) p.Set(x, y, 0.85f);
        p.Disc(4f, 4f, 1.4f, 1f);
        p.Save("Flash_1");

        // Patlama 32x32, 5 kare: parlak çekirdek, genişleyen halka, dağılan kıvılcımlar.
        // 32 PPU: sprite 1 birim, kod yarıçapa göre büyütür.
        var rng = new System.Random(7);
        for (int f = 0; f < 5; f++)
        {
            p = new Px(32, 32);
            float k = f / 4f;
            if (f == 0) p.Disc(16f, 16f, 8f, 1f);
            if (f == 1) { p.Disc(16f, 16f, 12f, 0.85f); p.Disc(16f, 16f, 7f, 1f); }
            if (f >= 1) p.Ring(16f, 16f, Mathf.Lerp(12f, 16f, k), Mathf.Lerp(4f, 1f, k), 1f, Mathf.Lerp(1f, 0.6f, k));
            if (f == 2) p.Disc(16f, 16f, 5f, 0.9f, 0.7f);
            // Kıvılcımlar: karelere göre dışa kayan noktalar, son karede seyrek
            int sparks = f == 4 ? 8 : 14;
            for (int i = 0; i < sparks; i++)
            {
                float ang = (float)rng.NextDouble() * Mathf.PI * 2f;
                float r = Mathf.Lerp(6f, 15f, k) + (float)rng.NextDouble() * 2f;
                int x = Mathf.RoundToInt(16f + Mathf.Cos(ang) * r), y = Mathf.RoundToInt(16f + Mathf.Sin(ang) * r);
                p.Set(x, y, 1f, 1f - k * 0.4f);
            }
            p.Save($"Explosion_{f}", 32);
        }
    }

    // ---------- Arayüz ikonları ----------

    static void Pattern(string name, string[] rows)
    {
        int h = rows.Length, w = rows[0].Length;
        var q = new Px(w, h);
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
                if (rows[h - 1 - y][x] == '#') q.Set(x, y, 1f);
        q.Save(name);
    }

    static void GenerateIcons()
    {
        // Kalkan 8x8: üstü düz, altı sivri
        var p = new Px(8, 8);
        for (int y = 0; y < 8; y++)
        {
            int half = y >= 3 ? 4 : y + 1; // aşağıdan yukarı: sivri uç, sonra tam genişlik
            for (int x = 4 - half; x < 4 + half; x++) p.Set(x, y, 0.85f);
        }
        p.Outline(0.6f);
        p.Set(3, 5, 1f); p.Set(4, 5, 1f); p.Set(3, 4, 1f);
        p.Save("IconShield");

        // Gelişim standı ikonları 10x10 (üstten alta satırlar): hız (çizgili ok) ve mıknatıs (U)
        Pattern("IconSpeed", new[]
        {
            "..........",
            "......#...",
            "......##..",
            "##.######.",
            "..........",
            "#########.",
            "..........",
            "##.######.",
            "......##..",
            "......#...",
        });
        Pattern("IconMagnet", new[]
        {
            "..........",
            ".###..###.",
            ".###..###.",
            ".#.#..#.#.",
            ".#.#..#.#.",
            ".#.####.#.",
            ".#......#.",
            "..#....#..",
            "...####...",
            "..........",
        });

        // Orb ikonu 8x8: küçük orb'un aynısı
        p = new Px(8, 8);
        p.Disc(4f, 4f, 4f, 0.85f);
        p.Outline(0.6f);
        p.Set(2, 5, 1f);
        p.Save("IconOrb");

        // Atılma göstergesi (HUD sol alt): 24x24 dolu daire (zemin ve dolgu) ve 10x10 atılma ikonu (ok ve hız çizgileri)
        p = new Px(24, 24);
        p.Disc(12f, 12f, 12f, 1f);
        p.Save("DashDisc");
        p = new Px(24, 24);
        p.Ring(12f, 12f, 12f, 2f, 1f);
        p.Save("DashRing");
        // Atılma ikonu: iki kalın ok ucu ">>" (arkadaki soluk)
        p = new Px(10, 10);
        for (int k = 0; k < 2; k++)
            for (int i = 0; i < 4; i++)
            {
                int x = 1 + k * 4 + i;
                float v = k == 0 ? 0.6f : 1f;
                p.Set(x, 4 - i + 4, v); p.Set(x + 1, 4 - i + 4, v);  // üst kol
                p.Set(x, 1 + i, v); p.Set(x + 1, 1 + i, v);          // alt kol
            }
        p.Save("IconDash");

        GenerateWeaponIcons();
    }

    // Silah kartı ikonları 10x10 (kartta 2 kat büyür): her silahın bir bakışta tanınan şekli
    static void GenerateWeaponIcons()
    {
        Px p;
        // Tek Atış: tek mermi
        p = new Px(10, 10);
        for (int x = 2; x < 8; x++) { p.Set(x, 4, 0.85f); p.Set(x, 5, 0.85f); }
        p.Set(8, 4, 1f); p.Set(8, 5, 1f); p.Set(1, 4, 0.5f); p.Set(1, 5, 0.5f);
        p.Save("WIcon_Single");
        // Üçlü Atış: yelpaze üç mermi
        p = new Px(10, 10);
        for (int x = 1; x < 9; x++) p.Set(x, 4, x > 5 ? 1f : 0.6f);
        for (int i = 0; i < 4; i++) { p.Set(5 + i, 6 + i / 2, 1f); p.Set(5 + i, 2 - i / 2, 1f); }
        p.Set(2, 5, 0.6f); p.Set(3, 5, 0.6f); p.Set(2, 3, 0.6f); p.Set(3, 3, 0.6f);
        p.Save("WIcon_Triple");
        // Pompalı: boncuk öbeği
        p = new Px(10, 10);
        int[,] beads = { { 2, 4 }, { 5, 6 }, { 5, 2 }, { 7, 4 }, { 4, 4 }, { 8, 7 }, { 8, 1 } };
        for (int i = 0; i < beads.GetLength(0); i++) { p.Disc(beads[i, 0] + 0.5f, beads[i, 1] + 0.5f, 1.2f, 0.9f); p.Set(beads[i, 0], beads[i, 1], 1f); }
        p.Save("WIcon_Shotgun");
        // Alev Püskürtücü: klasik yukarı yanan alev, içinde parlak çekirdek (# dış, o iç)
        {
            string[] rows =
            {
                "....#.....",
                "....##....",
                "...###..#.",
                "..####.##.",
                "..#######.",
                ".####o###.",
                ".###ooo##.",
                ".##ooooo#.",
                ".##ooooo#.",
                "..#ooo##..",
            };
            p = new Px(10, 10);
            for (int y = 0; y < 10; y++)
                for (int x = 0; x < 10; x++)
                {
                    char ch = rows[9 - y][x];
                    if (ch == '#') p.Set(x, y, 0.7f); else if (ch == 'o') p.Set(x, y, 1f);
                }
            p.Save("WIcon_Flame");
        }
        // Sniper: nişangâh
        p = new Px(10, 10);
        p.Ring(5f, 5f, 4.6f, 1.1f, 0.85f);
        for (int i = 0; i < 10; i++) if (i < 3 || i > 6) { p.Set(i, 4, 1f); p.Set(i, 5, 1f); p.Set(4, i, 1f); p.Set(5, i, 1f); }
        p.Set(4, 4, 1f); p.Set(5, 5, 1f); p.Set(4, 5, 1f); p.Set(5, 4, 1f);
        p.Save("WIcon_Sniper");
        // Lazer: uzun ışın ve uçta parıltı
        p = new Px(10, 10);
        for (int x = 0; x < 10; x++) { p.Set(x, 4, 1f); p.Set(x, 5, 1f); p.Set(x, 3, 0.6f, 0.6f); p.Set(x, 6, 0.6f, 0.6f); }
        p.Set(8, 2, 1f); p.Set(8, 7, 1f); p.Set(9, 1, 0.8f); p.Set(9, 8, 0.8f);
        p.Save("WIcon_Laser");
        // Buz Tüfeği: kar tanesi
        p = new Px(10, 10);
        for (int i = 0; i < 10; i++) { p.Set(i, 5, 0.9f); p.Set(5, i, 0.9f); }
        for (int i = 1; i < 9; i++) { p.Set(i, i, 0.75f); p.Set(i, 10 - i, 0.75f); }
        p.Set(5, 5, 1f); p.Set(4, 8, 1f); p.Set(6, 8, 1f); p.Set(4, 2, 1f); p.Set(6, 2, 1f);
        p.Save("WIcon_Ice");
        // Taramalı: ardışık mermi dizisi
        p = new Px(10, 10);
        for (int k = 0; k < 3; k++) for (int x = 0; x < 2; x++) { p.Set(1 + k * 3 + x, 2 + k * 3, 1f); p.Set(1 + k * 3 + x, 3 + k * 3, 0.8f); }
        p.Save("WIcon_Rapid");
        // Şimşek: yıldırım
        p = new Px(10, 10);
        int[] bx = { 6, 6, 5, 5, 4, 6, 5, 4, 3, 3 };
        for (int y = 0; y < 10; y++) { p.Set(bx[9 - y], y, 1f); p.Set(bx[9 - y] + 1, y, 0.85f); }
        p.Set(4, 5, 1f); p.Set(5, 4, 1f); p.Set(6, 4, 1f);
        p.Save("WIcon_Lightning");
        // Bumerang: V
        p = new Px(10, 10);
        for (int i = 0; i < 8; i++) { p.Set(1 + i, 8, 0.9f); p.Set(1 + i, 7, 0.7f); p.Set(1, 8 - i, 0.9f); p.Set(2, 8 - i, 0.7f); }
        p.Save("WIcon_Boomerang");
        // Bomba Atar: fitilli bomba
        p = new Px(10, 10);
        p.Disc(4.5f, 4f, 3.8f, 0.85f); p.Outline(0.6f); p.Set(3, 5, 1f);
        p.Set(7, 7, 0.7f); p.Set(8, 8, 0.7f); p.Set(9, 9, 1f);
        p.Save("WIcon_Bomb");
        // Mayın Bırakıcı: dikenli mayın
        p = new Px(10, 10);
        p.Disc(5f, 5f, 3f, 0.8f); p.Outline(0.55f);
        p.Set(4, 9, 0.9f); p.Set(5, 9, 0.9f); p.Set(4, 0, 0.9f); p.Set(5, 0, 0.9f); p.Set(0, 4, 0.9f); p.Set(0, 5, 0.9f); p.Set(9, 4, 0.9f); p.Set(9, 5, 0.9f);
        p.Set(4, 5, 1f); p.Set(5, 5, 1f); p.Set(4, 4, 1f); p.Set(5, 4, 1f);
        p.Save("WIcon_Mine");
        // Güdümlü Roket: çapraz roket ve kıvrık iz
        p = new Px(10, 10);
        for (int i = 3; i < 9; i++) { p.Set(i, i, 0.9f); p.Set(i + 1, i, 0.9f); p.Set(i, i + 1, 0.9f); }
        p.Set(9, 9, 1f); p.Set(3, 5, 0.6f); p.Set(5, 3, 0.6f);
        p.Set(2, 2, 1f, 0.7f); p.Set(1, 2, 1f, 0.5f); p.Set(0, 1, 1f, 0.35f);
        p.Save("WIcon_Rocket");
    }
}
