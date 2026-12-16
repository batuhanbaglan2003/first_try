using UnityEngine;
using UnityEngine.Tilemaps;

// Arena düzenleri (GDD 9.1): tura girişte ve her dalga sonunda biri seçilir, bloklar rastgele aynalanır.
// Düzenler karışık bir sırayla gelir: 10'unun hepsi gelmeden aynısı tekrar gelmez (sıra turlar arasında da sürer).
// Duvarlar her dalgada dört renkten birine bürünür (yine karışık sıra), değişirken parlar.
// Engeller duvar tilemap'ine yazılır. Orta 10 x 8 tile her düzende boştur.
public class ArenaLayout : MonoBehaviour
{
    public enum Kind { OpenField, Pillars, Cover, Corridors, Ring, Cross, FourRooms, Islands, Hourglass, Fort }

    [SerializeField] private Tilemap walls;
    [SerializeField] private TileBase frontTile; // bloğun alt sırası (ön yüz)
    [SerializeField] private TileBase topTile;   // üst sıralar (üst yüz)
    [SerializeField] private Transform player;   // düzen değişince yeni bloğun içinde kalırsa ortaya alınır
    [SerializeField] private Sprite edgeSprite;     // duvar kenarlarındaki ince renkli çizgi
    [SerializeField] private Material edgeMaterial; // ışıksız: karanlıkta da parlar
    [Header("Çizim (GDD 0.40, arena_gen.py): varsa eski neon çizgiler yerine bunlar")]
    [SerializeField] private Sprite blockSprite; // iç blok üst yüzü (9 dilim)
    [SerializeField] private Sprite faceSprite;  // iç bloğun ön yüzü
    [SerializeField] private Sprite frameSprite; // çevre duvarı halkası (ortası saydam)
    [SerializeField] private Vector2Int arenaMin = new Vector2Int(-32, -20); // iç alan (çevre duvarın kenar çizgisi için)
    [SerializeField] private Vector2Int arenaSize = new Vector2Int(64, 40);

    [Header("Test (sadece Editor'de)")]
    [Tooltip("-1: rastgele. 0-9: Açık alan, Sütunlar, Siperler, Koridorlar, Halka, Çarpı, Dört oda, Adalar, Kum saati, Kale")]
    [SerializeField] private int editorLayout = -1;

    public Kind Current { get; private set; }
    public static ArenaLayout Instance { get; private set; }
    // Açık alan özel raundu (GDD 0.43): bloklar geçici olarak kalkar, raund bitince dalganın düzeni geri gelir
    public bool IsTemporaryOpen { get; private set; }
    private bool mirroredX, mirroredY;

    // Son kurulan düzenin hücreleri: değişince bunlar silinir, çevre duvarlar kalır
    private readonly System.Collections.Generic.List<Vector3Int> placed = new System.Collections.Generic.List<Vector3Int>();
    private readonly System.Collections.Generic.List<SpriteRenderer> edges = new System.Collections.Generic.List<SpriteRenderer>();
    private readonly System.Collections.Generic.List<SpriteRenderer> outerEdges = new System.Collections.Generic.List<SpriteRenderer>();
    const float EdgeWidth = 1.5f / 16f, EdgeFlashWidth = 3f / 16f, GlowScale = 4f;

    public static readonly string[] Names = { "Açık alan", "Sütunlar", "Siperler", "Koridorlar", "Halka", "Çarpı", "Dört oda", "Adalar", "Kum saati", "Kale" };
    public static readonly string[] NamesEn = { "Open field", "Pillars", "Cover", "Corridors", "Ring", "Cross", "Four rooms", "Islands", "Hourglass", "Fort" };
    public static string NameOf(Kind k) => Loc.En ? NamesEn[(int)k] : Names[(int)k];

    // Karışık sıralar: düzenler ve duvar renkleri. Statik: oyun açık kaldıkça turlar arasında sürer.
    static readonly System.Collections.Generic.List<int> layoutBag = new System.Collections.Generic.List<int>();
    static readonly System.Collections.Generic.List<int> colorBag = new System.Collections.Generic.List<int>();

    static int Draw(System.Collections.Generic.List<int> bag, int count, int avoid)
    {
        if (bag.Count == 0)
        {
            for (int i = 0; i < count; i++) bag.Add(i);
            for (int i = bag.Count - 1; i > 0; i--) { int j = Random.Range(0, i + 1); (bag[i], bag[j]) = (bag[j], bag[i]); }
            // Yeni sıranın ilki bir öncekinin aynısı olmasın
            if (bag.Count > 1 && bag[bag.Count - 1] == avoid) (bag[0], bag[bag.Count - 1]) = (bag[bag.Count - 1], bag[0]);
        }
        int v = bag[bag.Count - 1];
        bag.RemoveAt(bag.Count - 1);
        return v;
    }

    public EnemyColor WallColor { get; private set; }
    private float wallFlash;
    const float WallTint = 0.75f;   // duvar gövdesi rengin ne kadarına bürünür (düşmanlar duvarda kaybolmasın)
    const float WallFlashTime = 0.7f;

    // Tile koordinatları: sol alt köşe + boyut. Arena iç alanı x -32..31, y -20..19.
    static readonly RectInt[] OpenField =
    {
        new RectInt(-26, 12, 2, 2), new RectInt(24, 12, 2, 2), new RectInt(-26, -14, 2, 2), new RectInt(24, -14, 2, 2),
        new RectInt(-1, 15, 2, 2), new RectInt(-1, -17, 2, 2),
    };

    static readonly RectInt[] Pillars =
    {
        new RectInt(-21, 7, 2, 2), new RectInt(-8, 7, 2, 2), new RectInt(6, 7, 2, 2), new RectInt(19, 7, 2, 2),
        new RectInt(-21, -9, 2, 2), new RectInt(-8, -9, 2, 2), new RectInt(6, -9, 2, 2), new RectInt(19, -9, 2, 2),
        new RectInt(-21, -1, 2, 2), new RectInt(19, -1, 2, 2),
        new RectInt(-8, 14, 2, 2), new RectInt(6, -16, 2, 2),
    };

    static readonly RectInt[] Cover =
    {
        new RectInt(-10, 4, 2, 2), new RectInt(8, 4, 2, 2), new RectInt(-10, -6, 2, 2), new RectInt(8, -6, 2, 2),
        new RectInt(-3, 11, 6, 2), new RectInt(-3, -13, 6, 2),
        new RectInt(-23, 9, 4, 2), new RectInt(19, 9, 4, 2), new RectInt(-23, -11, 4, 2), new RectInt(19, -11, 4, 2),
        new RectInt(-28, -1, 2, 3), new RectInt(26, -1, 2, 3),
    };

    // Arenayı üçe bölen iki uzun duvar, her birinde 3 geçit
    static readonly RectInt[] Corridors =
    {
        new RectInt(-32, 7, 12, 2), new RectInt(-16, 7, 12, 2), new RectInt(0, 7, 14, 2), new RectInt(18, 7, 14, 2),
        new RectInt(-32, -9, 14, 2), new RectInt(-14, -9, 14, 2), new RectInt(4, -9, 12, 2), new RectInt(20, -9, 12, 2),
    };

    // Ortayı çevreleyen kırık halka (4 parça) ve dışında birkaç küçük blok
    static readonly RectInt[] Ring =
    {
        new RectInt(-6, 8, 12, 2), new RectInt(-6, -10, 12, 2), new RectInt(-15, -4, 2, 8), new RectInt(13, -4, 2, 8),
        new RectInt(-25, 12, 2, 2), new RectInt(23, 12, 2, 2), new RectInt(-25, -14, 2, 2), new RectInt(23, -14, 2, 2),
    };

    // Köşelerden ortaya doğru basamaklı dört çapraz kol
    static readonly RectInt[] Cross =
    {
        new RectInt(-24, 13, 3, 2), new RectInt(-21, 11, 3, 2), new RectInt(-18, 9, 3, 2), new RectInt(-15, 7, 3, 2), new RectInt(-12, 5, 3, 2),
        new RectInt(21, 13, 3, 2), new RectInt(18, 11, 3, 2), new RectInt(15, 9, 3, 2), new RectInt(12, 7, 3, 2), new RectInt(9, 5, 3, 2),
        new RectInt(-24, -15, 3, 2), new RectInt(-21, -13, 3, 2), new RectInt(-18, -11, 3, 2), new RectInt(-15, -9, 3, 2), new RectInt(-12, -7, 3, 2),
        new RectInt(21, -15, 3, 2), new RectInt(18, -13, 3, 2), new RectInt(15, -11, 3, 2), new RectInt(12, -9, 3, 2), new RectInt(9, -7, 3, 2),
    };

    // Arena dört odaya bölünür, her duvarda bir kapı; ortada geniş meydan
    static readonly RectInt[] FourRooms =
    {
        new RectInt(-1, 8, 2, 5), new RectInt(-1, 16, 2, 4), new RectInt(-1, -20, 2, 4), new RectInt(-1, -13, 2, 5),
        new RectInt(-32, -1, 10, 2), new RectInt(-18, -1, 9, 2), new RectInt(9, -1, 9, 2), new RectInt(22, -1, 10, 2),
    };

    // Dağınık orta boy bloklar
    static readonly RectInt[] Islands =
    {
        new RectInt(-25, 11, 4, 3), new RectInt(-15, 14, 3, 3), new RectInt(-3, 11, 5, 3), new RectInt(10, 13, 4, 3), new RectInt(21, 9, 3, 4),
        new RectInt(-20, 2, 3, 3), new RectInt(13, 1, 4, 3), new RectInt(-27, -6, 4, 3), new RectInt(-13, -10, 4, 3), new RectInt(0, -13, 3, 3),
        new RectInt(9, -8, 3, 3), new RectInt(20, -14, 4, 3), new RectInt(-6, -18, 4, 2), new RectInt(24, -3, 3, 3),
    };

    // Sol ve sağ kenardan ortaya uzanan kalın dilimler: arena ortada daralır, geçiş üstten ve alttan
    static readonly RectInt[] Hourglass =
    {
        new RectInt(-32, -3, 12, 6), new RectInt(-20, -2, 6, 4), new RectInt(20, -3, 12, 6), new RectInt(14, -2, 6, 4),
        new RectInt(-24, 12, 2, 2), new RectInt(22, 12, 2, 2), new RectInt(-24, -14, 2, 2), new RectInt(22, -14, 2, 2),
    };

    // Ortada dört kapılı kare sur, köşelerde kuleler
    static readonly RectInt[] Fort =
    {
        new RectInt(-10, 7, 7, 2), new RectInt(3, 7, 7, 2), new RectInt(-10, -9, 7, 2), new RectInt(3, -9, 7, 2),
        new RectInt(-10, -7, 2, 4), new RectInt(-10, 3, 2, 4), new RectInt(8, -7, 2, 4), new RectInt(8, 3, 2, 4),
        new RectInt(-22, 12, 3, 3), new RectInt(19, 12, 3, 3), new RectInt(-22, -15, 3, 3), new RectInt(19, -15, 3, 3),
    };

    static RectInt[] Blocks(Kind k) => k switch
    {
        Kind.OpenField => OpenField,
        Kind.Pillars => Pillars,
        Kind.Cover => Cover,
        Kind.Corridors => Corridors,
        Kind.Ring => Ring,
        Kind.Cross => Cross,
        Kind.FourRooms => FourRooms,
        Kind.Islands => Islands,
        Kind.Hourglass => Hourglass,
        _ => Fort,
    };

    private void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }

    bool Drawn => blockSprite != null && faceSprite != null && frameSprite != null;

    // Daralan arenanın kayan çevre duvarı (GDD 0.47): çevre halkasının kopyası, duvarlarla aynı renkte boyanır.
    // Düzen değişse de silinmez (ClearBlocks'a girmez).
    private readonly System.Collections.Generic.List<SpriteRenderer> movingFrames = new System.Collections.Generic.List<SpriteRenderer>();

    public SpriteRenderer MakeFrame(int order)
    {
        if (frameSprite == null) return null;
        var go = new GameObject("WallFrame");
        go.transform.SetParent(transform, false);
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = Ui.Sliced(frameSprite, new Vector4(16, 16, 16, 16));
        sr.drawMode = SpriteDrawMode.Sliced;
        if (edgeMaterial != null) sr.sharedMaterial = edgeMaterial;
        sr.sortingOrder = order;
        movingFrames.Add(sr);
        ApplyWallColor();
        return sr;
    }

    // Duvarın ötesindeki boşluk: ışıksız, opak düz renk dikdörtgen
    public SpriteRenderer MakeVoid(Color color, int order)
    {
        if (edgeSprite == null) return null;
        var go = new GameObject("Void");
        go.transform.SetParent(transform, false);
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = edgeSprite;
        if (edgeMaterial != null) sr.sharedMaterial = edgeMaterial;
        sr.sortingOrder = order;
        sr.color = color;
        return sr;
    }

    // Kayan duvarın rengini duvarların şu anki rengine döndürür (uyarı yanıp sönmesinden sonra)
    public void Repaint() => ApplyWallColor();
    const float FaceH = 6f / 16f;          // ön yüz yüksekliği (3/4 bakış)
    const float WallGlowBoost = 1.35f;     // çizgiler ışımaya girsin diye renk biraz yükseltilir

    private void Awake()
    {
        Instance = this;
        // Çizimli duvarda tile'lar sadece çarpışma için kalır
        if (Drawn && walls.TryGetComponent(out TilemapRenderer tr)) tr.enabled = false;
        int pick = Draw(layoutBag, Names.Length, -1);
#if UNITY_EDITOR
        if (editorLayout >= 0 && editorLayout < Names.Length) pick = editorLayout;
#endif
        Build((Kind)pick, Random.value < 0.5f, Random.value < 0.5f);
        SetWallColor((EnemyColor)Draw(colorBag, 4, -1), flash: false);
    }

    // Duvarlar yeni rengine bürünür; flash ise önce parlak yanıp yavaşça oturur
    private void SetWallColor(EnemyColor c, bool flash)
    {
        WallColor = c;
        wallFlash = flash ? WallFlashTime : 0f;
        ApplyWallColor();
    }

    private void ApplyWallColor()
    {
        Color tint = Color.Lerp(Color.white, Neon(WallColor), WallTint);
        if (wallFlash > 0f)
        {
            float k = wallFlash / WallFlashTime; // 1 -> 0
            Color bright = Color.Lerp(Color.white, WallColor.ToColor(), 0.6f) * 3f;
            bright.a = 1f;
            tint = Color.Lerp(tint, bright, k * k);
        }
        walls.color = tint;

        // Neon kenarlar (GDD 9.1): ışıksız, parlak çekirdek çizgi + geniş soluk hale; iç bloklarda hafif renkli dolgu.
        // Karanlıkta da (çevre duvarlar dahil) seçilir. Geçişte çizgiler kalınlaşıp beyaza yaklaşır.
        float f = wallFlash > 0f ? wallFlash / WallFlashTime : 0f;
        Color neon = Neon(WallColor);
        Color core = Color.Lerp(neon, Color.white, 0.35f + 0.55f * f);
        float w = Mathf.Lerp(EdgeWidth, EdgeFlashWidth, f);
        Color glow = neon; glow.a = Mathf.Lerp(0.4f, 0.8f, f);
        Color fill = neon; fill.a = Mathf.Lerp(0.12f, 0.4f, f);
        if (outerEdges.Count == 0 && edgeSprite != null) AddRectEdges(new RectInt(arenaMin.x, arenaMin.y, arenaSize.x, arenaSize.y), outerEdges, false);
        foreach (var e in edges) Paint(e, core, glow, fill, w);
        foreach (var e in outerEdges) Paint(e, core, glow, fill, w);
        foreach (var e in movingFrames) if (e != null && e.enabled) Paint(e, core, glow, fill, w);
    }

    // Duvar rengi düşman renginin daha doygun, daha parlak (neon) hâli
    public static Color Neon(EnemyColor c)
    {
        Color.RGBToHSV(c.ToColor(), out float h, out _, out _);
        return Color.HSVToRGB(h, 0.78f, 1f);
    }

    public static void Paint(SpriteRenderer e, Color core, Color glow, Color fill, float w)
    {
        if (e == null) return;
        switch (e.name)
        {
            case "WallBlock":
            case "WallFace":
            case "WallFrame":
            {
                // Gri çizim dalga rengiyle boyanır; geçişte beyaza yaklaşıp parlar
                Color c = core * WallGlowBoost; c.a = 1f;
                e.color = c;
                return;
            }
            case "WallFill": e.color = fill; return;
            case "WallGlow": SetEdge(e, glow, w * GlowScale); return;
            default: SetEdge(e, core, w); return;
        }
    }

    private static void SetEdge(SpriteRenderer e, Color c, float w)
    {
        e.color = c;
        var s = e.transform.localScale;
        e.transform.localScale = s.x > s.y ? new Vector3(s.x, w, 1f) : new Vector3(w, s.y, 1f);
    }

    // Bir dikdörtgenin dört kenarına çekirdek çizgi ve hale, istenirse içine soluk dolgu (tile koordinatı = dünya birimi)
    private void AddRectEdges(RectInt r, System.Collections.Generic.List<SpriteRenderer> list, bool fill = true)
    {
        if (Drawn)
        {
            AddDrawn(r, list, fill);
            return;
        }
        if (edgeSprite == null) return;
        void Quad(string name, Vector2 center, Vector2 size, int order)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform, false);
            go.transform.position = center;
            go.transform.localScale = new Vector3(size.x, size.y, 1f);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = edgeSprite;
            if (edgeMaterial != null) sr.sharedMaterial = edgeMaterial;
            sr.sortingOrder = order;
            list.Add(sr);
        }
        void Line(Vector2 center, Vector2 size)
        {
            Quad("WallGlow", center, size, 3);
            Quad("WallEdge", center, size, 4);
        }
        float x0 = r.xMin, x1 = r.xMax, y0 = r.yMin, y1 = r.yMax;
        if (fill) Quad("WallFill", new Vector2((x0 + x1) / 2f, (y0 + y1) / 2f), new Vector2(r.width, r.height), 2);
        float sx = r.width + EdgeWidth, sy = r.height + EdgeWidth;
        Line(new Vector2((x0 + x1) / 2f, y1), new Vector2(sx, EdgeWidth));
        Line(new Vector2((x0 + x1) / 2f, y0), new Vector2(sx, EdgeWidth));
        Line(new Vector2(x0, (y0 + y1) / 2f), new Vector2(EdgeWidth, sy));
        Line(new Vector2(x1, (y0 + y1) / 2f), new Vector2(EdgeWidth, sy));
    }

    // Çizimli duvar: iç blokta üst yüz + ön yüz, çevrede bir karo kalınlığında halka (hepsi 9 dilimli)
    private void AddDrawn(RectInt r, System.Collections.Generic.List<SpriteRenderer> list, bool block)
    {
        SpriteRenderer Part(string name, Sprite s, Vector4 border, Vector2 center, Vector2 size)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform, false);
            go.transform.position = center;
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = Ui.Sliced(s, border);
            sr.drawMode = SpriteDrawMode.Sliced;
            sr.size = size;
            if (edgeMaterial != null) sr.sharedMaterial = edgeMaterial;
            sr.sortingOrder = 2;
            list.Add(sr);
            return sr;
        }
        float x0 = r.xMin, x1 = r.xMax, y0 = r.yMin, y1 = r.yMax, cx = (x0 + x1) / 2f;
        if (block)
        {
            Part("WallBlock", blockSprite, new Vector4(8, 8, 8, 8), new Vector2(cx, (y0 + FaceH + y1) / 2f), new Vector2(r.width, r.height - FaceH));
            Part("WallFace", faceSprite, new Vector4(4, 0, 4, 0), new Vector2(cx, y0 + FaceH / 2f), new Vector2(r.width, FaceH));
        }
        else
        {
            Part("WallFrame", frameSprite, new Vector4(16, 16, 16, 16), new Vector2(cx, (y0 + y1) / 2f), new Vector2(r.width + 2, r.height + 2));
        }
    }

    private void Update()
    {
        if (wallFlash <= 0f) return;
        wallFlash -= Time.deltaTime;
        ApplyWallColor();
    }

    // Dalga sonu (GDD 9.1): bir öncekinden farklı bir düzen kurar. Arenada düşman yokken çağrılır.
    public void Change()
    {
        RestoreLayout(); // açık alan açık kaldıysa önce dalganın düzenine dön
        int pick = Draw(layoutBag, Names.Length, (int)Current);
        if (pick == (int)Current) pick = Draw(layoutBag, Names.Length, (int)Current);
        ClearBlocks();
        Build((Kind)pick, Random.value < 0.5f, Random.value < 0.5f);
        int color = Draw(colorBag, 4, (int)WallColor);
        if (color == (int)WallColor) color = Draw(colorBag, 4, (int)WallColor);
        SetWallColor((EnemyColor)color, flash: true);

        // Oyuncu yeni bir bloğun içinde kaldıysa her düzende boş olan ortaya alınır
        if (player != null && Physics2D.OverlapCircle(player.position, 0.5f, LayerMask.GetMask("Wall")) != null)
            MovePlayerToCenter();
        CameraShake.Shake(0.2f, 0.15f);
    }

    // Açık alan özel raundu: bütün iç bloklar kalkar, oyuncu ortaya alınır (dalga sonundaki gibi)
    public void ShowOpen()
    {
        if (IsTemporaryOpen) return;
        IsTemporaryOpen = true;
        ClearBlocks();
        RefreshColliders();
        SetWallColor(WallColor, flash: true);
        MovePlayerToCenter();
        CameraShake.Shake(0.2f, 0.15f);
    }

    // Açık alan bitti: dalganın asıl düzeni (aynı aynalamayla) geri kurulur
    public void RestoreLayout()
    {
        if (!IsTemporaryOpen) return;
        IsTemporaryOpen = false;
        ClearBlocks();
        Build(Current, mirroredX, mirroredY);
        SetWallColor(WallColor, flash: true);
        int wall = LayerMask.GetMask("Wall");
        if (player != null && Physics2D.OverlapCircle(player.position, 0.5f, wall) != null)
            MovePlayerToCenter();
        // Geri gelen blokların içinde kalan can/kalkan paketleri ortaya alınır (alınamaz olmasınlar)
        foreach (var p in FindObjectsByType<Pickup>(FindObjectsInactive.Exclude))
            if (Physics2D.OverlapCircle(p.transform.position, 0.4f, wall) != null)
                p.transform.position = new Vector3(Random.Range(-1.5f, 1.5f), Random.Range(-1.5f, 1.5f), p.transform.position.z);
    }

    private void ClearBlocks()
    {
        foreach (var cell in placed) walls.SetTile(cell, null);
        placed.Clear();
        foreach (var e in edges) if (e != null) Destroy(e.gameObject);
        edges.Clear();
    }

    private void MovePlayerToCenter()
    {
        if (player == null) return;
        if (player.TryGetComponent(out Rigidbody2D rb)) rb.position = Vector2.zero;
        player.position = Vector3.zero;
        ArenaFx.Instance?.Mark(Vector2.zero, Color.white, 0.4f);
    }

    private void RefreshColliders()
    {
        if (walls.TryGetComponent(out TilemapCollider2D tc)) tc.ProcessTilemapChanges();
        if (walls.TryGetComponent(out CompositeCollider2D cc)) cc.GenerateGeometry();
    }

    public void Build(Kind kind, bool mirrorX, bool mirrorY)
    {
        Current = kind;
        mirroredX = mirrorX;
        mirroredY = mirrorY;
        foreach (RectInt r in Blocks(kind))
        {
            RectInt b = r;
            if (mirrorX) b.x = -(r.x + r.width);
            if (mirrorY) b.y = -(r.y + r.height);
            AddRectEdges(b, edges);
            for (int y = b.yMin; y < b.yMax; y++)
                for (int x = b.xMin; x < b.xMax; x++)
                {
                    var cell = new Vector3Int(x, y, 0);
                    walls.SetTile(cell, y == b.yMin ? frontTile : topTile);
                    placed.Add(cell);
                }
        }

        // Çarpışma şekli hemen yenilensin: düşman çıkarıcı ve kapı ilk karede duvara bakar
        RefreshColliders();
    }
}
