using System.Collections.Generic;
using UnityEngine;

// Harita parçaları (GDD 9.1, 9.4): bazı düzenlere sabit bağlı, köşeli ve neon, koddan çizilir.
// Neon kapı (Koridorlar, Kale), renk bariyeri (Dört oda, Halter), hız şeridi (Açık alan, Çerçeve): 3. dalgadan.
// Kayan blok (Sütunlar, Siperler) ve elektrikli zemin (Göller): 4. dalgadan ("ağır" parçalar).
// Parçanın dalgası gelmediyse düzen sade oynanır. Düzen her kurulunca parçalar yeniden kurulur.
[RequireComponent(typeof(ArenaLayout))]
public class ArenaPieces : MonoBehaviour
{
    public const int LightFromWave = 3, HeavyFromWave = 4;

    // Neon kapı: açık, uyarı (yanıp söner), kapalı (duvar). Kapanacağı an içinde biri varsa açık bekler.
    const float GateOpen = 4f, GateWarn = 1f, GateClosed = 2.5f;
    // Hız şeridi: üstündekini bu hızla iter (birim/sn)
    const float LanePush = 17.5f; // 0.67: hız şeridi itişi 3,5 → 17,5 (5 kat)
    // Kayan blok: 5 sn'de bir 0,8 sn yanıp söner, 0,35 sn'de 2 karo kayar
    const float SlideEvery = 5f, SlideWarn = 0.8f, SlideTime = 0.35f;
    const int SlideTiles = 2, SlidingCount = 4;
    // Elektrikli zemin: göllerin kenarı sırayla 0,9 sn yanıp söner, 0,7 sn hasar verir
    const float ShockWarn = 0.9f, ShockOn = 0.7f, ShockGap = 0.6f;

    [Header("Harita parçası çizimleri (Görev E, 16 PPU; boşsa eski görünüm)")]
    [SerializeField] private Sprite[] gateOpen;
    [SerializeField] private Sprite[] gateWarn;
    [SerializeField] private Sprite[] gateClosed;
    [SerializeField] private Sprite[] barrierIdle;
    [SerializeField] private Sprite[] laneFlow;
    [SerializeField] private Sprite[] sliderIdle;
    [SerializeField] private Sprite[] sliderWarn;
    [SerializeField] private Sprite[] shockOff;
    [SerializeField] private Sprite[] shockWarn;
    [SerializeField] private Sprite[] shockOn;

    public static ArenaPieces Instance { get; private set; }

    private ArenaLayout layout;
    private RoundManager rounds;
    private PlayerHealth playerHealth;
    private int playerMask, bodyMask;
    private readonly List<GameObject> spawned = new List<GameObject>();

    private class Gate { public RectInt rect; public List<Vector3Int> cells; public SpriteRenderer sr; public List<SpriteRenderer> tiles; public float phase; public bool closed; }
    private class Lane { public RectInt rect; public Vector2 dir; public List<SpriteRenderer> arrows; public List<SpriteRenderer> tiles; }
    private class Slider { public int index; public RectInt rect; public float timer; public int sign = 1; public bool vertical; public List<SpriteRenderer> parts; public List<SpriteRenderer> hiddenParts; public Vector3[] basePos; public bool drawn; }
    private class Shock { public List<RectInt> rects = new List<RectInt>(); public List<SpriteRenderer> srs = new List<SpriteRenderer>(); }

    private readonly List<Gate> gates = new List<Gate>();
    private readonly List<Lane> lanes = new List<Lane>();
    private readonly List<ColorBarrier> barriers = new List<ColorBarrier>();
    private readonly List<Slider> sliders = new List<Slider>();
    private readonly List<Shock> shocks = new List<Shock>();
    private float shockTimer;
    private int shockIndex;
    private bool shockHit;
    private bool active;

    // Düzenin parçası ve dalgası
    public enum Piece { None, Gates, Barrier, Lanes, Sliding, Electric }
    public static Piece PieceOf(ArenaLayout.Kind k) => k switch
    {
        ArenaLayout.Kind.Corridors or ArenaLayout.Kind.Fort => Piece.Gates,
        ArenaLayout.Kind.FourRooms or ArenaLayout.Kind.Dumbbell => Piece.Barrier,
        ArenaLayout.Kind.OpenField or ArenaLayout.Kind.Frame => Piece.Lanes,
        ArenaLayout.Kind.Pillars or ArenaLayout.Kind.Cover => Piece.Sliding,
        ArenaLayout.Kind.Lakes => Piece.Electric,
        _ => Piece.None,
    };
    static int WaveOf(Piece p) => p is Piece.Sliding or Piece.Electric ? HeavyFromWave : LightFromWave;
    // Bu düzen bu dalgada parçasıyla mı oynanır
    public static bool HasPiece(ArenaLayout.Kind k, int wave) => PieceOf(k) != Piece.None && wave >= WaveOf(PieceOf(k));
    // Ağır parçalı (kuşatma, bomba yağmuru, dalga kuralı gelmez; tek özel raund)
    public static bool IsHeavy(ArenaLayout.Kind k, int wave) => HasPiece(k, wave) && WaveOf(PieceOf(k)) == HeavyFromWave;

    // ---------- Düzen koordinatları (aynalanmadan önce) ----------
    static readonly RectInt[] CorridorGates = { new RectInt(-4, 7, 4, 2), new RectInt(-18, -9, 4, 2), new RectInt(16, -9, 4, 2) };
    static readonly RectInt[] FortGates = { new RectInt(-3, 7, 6, 2), new RectInt(8, -3, 2, 6), new RectInt(-3, -9, 6, 2), new RectInt(-10, -3, 2, 6) };
    static readonly RectInt[] FourRoomsBarriers = { new RectInt(-1, 13, 2, 3), new RectInt(-1, -16, 2, 3), new RectInt(-22, -1, 4, 2), new RectInt(18, -1, 4, 2) };
    // 0.67: koridor ağzının sadece ortası (18 karenin 6'sı); üst ve alttan 6'şar kare açık kalır.
    // Önceden ağzı tamamen kapatıyordu: başka renkteki düşmanlar yan odada yığılıp hiç gelemiyordu.
    static readonly RectInt[] DumbbellBarriers = { new RectInt(-8, -3, 1, 6), new RectInt(7, -3, 1, 6) };
    static readonly (RectInt, Vector2)[] OpenLanes = { (new RectInt(-20, 8, 40, 2), Vector2.right), (new RectInt(-20, -10, 40, 2), Vector2.left) };
    static readonly (RectInt, Vector2)[] FrameLanes =
    {
        (new RectInt(-18, 14, 36, 2), Vector2.left), (new RectInt(-26, -10, 2, 20), Vector2.down),
        (new RectInt(-18, -16, 36, 2), Vector2.right), (new RectInt(24, -10, 2, 20), Vector2.up),
    };

    private void Awake()
    {
        Instance = this;
        layout = GetComponent<ArenaLayout>();
        layout.Built += Rebuild;
        playerMask = LayerMask.GetMask("Player");
        bodyMask = LayerMask.GetMask("Player", "Enemy");
    }

    private void Start()
    {
        rounds = RoundManager.Current;
        if (rounds != null) rounds.RoundStarted += Refresh;
        var p = GameObject.FindWithTag("Player");
        if (p != null) p.TryGetComponent(out playerHealth);
        if (playerHealth == null) playerHealth = FindAnyObjectByType<PlayerHealth>();
        Rebuild();
    }

    private void OnDestroy()
    {
        if (Instance == this) Instance = null;
        if (layout != null) layout.Built -= Rebuild;
        if (rounds != null) rounds.RoundStarted -= Refresh;
        FlowField.ExtraBlocked.Clear();
    }

    private int Wave => RoundManager.Current != null ? RoundManager.Current.Wave : 1;

    // Hız şeridi itişi (oyuncu ve düşmanlar her fizik adımında ekler)
    public static Vector2 PushAt(Vector2 pos)
    {
        var p = Instance;
        if (p == null || !p.active || p.lanes.Count == 0) return Vector2.zero;
        foreach (var l in p.lanes)
            if (pos.x >= l.rect.xMin && pos.x < l.rect.xMax && pos.y >= l.rect.yMin && pos.y < l.rect.yMax) return l.dir * LanePush;
        return Vector2.zero;
    }

    // Dalga başında: parçanın dalgası geldiyse açılır
    private void Refresh()
    {
        bool want = !layout.IsTemporaryOpen && HasPiece(layout.Current, Wave);
        if (want != active) Rebuild();
    }

    private void Rebuild()
    {
        Clear();
        if (layout.IsTemporaryOpen || !HasPiece(layout.Current, Wave)) return;
        active = true;
        switch (PieceOf(layout.Current))
        {
            case Piece.Gates: BuildGates(layout.Current == ArenaLayout.Kind.Fort ? FortGates : CorridorGates); break;
            case Piece.Barrier: BuildBarriers(layout.Current == ArenaLayout.Kind.Dumbbell ? DumbbellBarriers : FourRoomsBarriers); break;
            case Piece.Lanes: BuildLanes(layout.Current == ArenaLayout.Kind.Frame ? FrameLanes : OpenLanes); break;
            case Piece.Sliding: BuildSliders(); break;
            case Piece.Electric: BuildShocks(); break;
        }
    }

    private void Clear()
    {
        active = false;
        // Kapalı kapılar açılır (düzen değişince duvarda kalmasın)
        foreach (var g in gates) if (g.closed) layout.SetWallCells(g.cells, false);
        foreach (var s in sliders)
            if (s.hiddenParts != null)
                foreach (var p in s.hiddenParts) if (p != null) p.enabled = true;
        gates.Clear();
        lanes.Clear();
        barriers.Clear();
        sliders.Clear();
        shocks.Clear();
        FlowField.ExtraBlocked.Clear();
        foreach (var go in spawned) if (go != null) Destroy(go);
        spawned.Clear();
    }

    private RectInt Mirror(RectInt r)
    {
        RectInt b = r;
        if (layout.MirroredX) b.x = -(r.x + r.width);
        if (layout.MirroredY) b.y = -(r.y + r.height);
        return b;
    }

    private Vector2 Mirror(Vector2 d) => new Vector2(layout.MirroredX ? -d.x : d.x, layout.MirroredY ? -d.y : d.y);

    private SpriteRenderer Quad(string name, Vector2 center, Vector2 size, int order, Color color)
    {
        var go = new GameObject(name);
        go.transform.SetParent(transform, false);
        go.transform.position = center;
        go.transform.localScale = new Vector3(size.x, size.y, 1f);
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = layout.EdgeSprite;
        if (layout.EdgeMaterial != null) sr.sharedMaterial = layout.EdgeMaterial;
        sr.sortingOrder = order;
        sr.color = color;
        spawned.Add(go);
        return sr;
    }

    static Vector2 Center(RectInt r) => new Vector2((r.xMin + r.xMax) / 2f, (r.yMin + r.yMax) / 2f);
    static List<Vector3Int> Cells(RectInt r)
    {
        var list = new List<Vector3Int>();
        for (int y = r.yMin; y < r.yMax; y++)
            for (int x = r.xMin; x < r.xMax; x++) list.Add(new Vector3Int(x, y, 0));
        return list;
    }

    static bool Has(Sprite[] frames) => frames != null && frames.Length > 0;
    static Sprite Frame(Sprite[] frames, float fps) => frames[Mathf.FloorToInt(Time.time * fps) % frames.Length];

    private SpriteRenderer Tile(string name, int x, int y, int order, Sprite sprite, Color color, float rotZ = 0f)
    {
        var go = new GameObject(name);
        go.transform.SetParent(transform, false);
        go.transform.position = new Vector3(x + 0.5f, y + 0.5f, 0f);
        if (rotZ != 0f) go.transform.rotation = Quaternion.Euler(0f, 0f, rotZ);
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = sprite;
        if (layout.EdgeMaterial != null) sr.sharedMaterial = layout.EdgeMaterial;
        sr.sortingOrder = order;
        sr.color = color;
        spawned.Add(go);
        return sr;
    }

    private Color Neon => ArenaLayout.Neon(layout.WallColor);

    // ---------- Neon kapı ----------

    private void BuildGates(RectInt[] rects)
    {
        float cycle = GateOpen + GateWarn + GateClosed;
        bool drawn = Has(gateOpen) && Has(gateWarn) && Has(gateClosed);
        for (int i = 0; i < rects.Length; i++)
        {
            RectInt r = Mirror(rects[i]);
            var g = new Gate { rect = r, cells = Cells(r), phase = cycle * i / rects.Length };
            if (drawn)
            {
                g.tiles = new List<SpriteRenderer>(r.width * r.height);
                for (int y = r.yMin; y < r.yMax; y++)
                    for (int x = r.xMin; x < r.xMax; x++)
                        g.tiles.Add(Tile("NeonGate", x, y, 4, gateOpen[0], Neon));
            }
            else
            {
                g.sr = Quad("NeonGate", Center(r), new Vector2(r.width, r.height), 4, Neon);
            }
            gates.Add(g);
        }
    }

    private void UpdateGates(float dt)
    {
        float cycle = GateOpen + GateWarn + GateClosed;
        foreach (var g in gates)
        {
            float before = g.phase;
            g.phase += dt;
            bool wantClosed = g.phase % cycle >= GateOpen + GateWarn;
            if (wantClosed && !g.closed)
            {
                // İçinde oyuncu ya da düşman varsa kapanmaz, uyarıda bekler
                Vector2 c = Center(g.rect);
                if (Physics2D.OverlapBox(c, new Vector2(g.rect.width, g.rect.height) * 0.98f, 0f, bodyMask) != null)
                {
                    g.phase = before;
                    wantClosed = false;
                }
                else
                {
                    g.closed = true;
                    layout.SetWallCells(g.cells, true);
                    Sfx.Play(Sfx.Lib?.dashWarning, 0.25f);
                }
            }
            else if (!wantClosed && g.closed)
            {
                g.closed = false;
                layout.SetWallCells(g.cells, false);
            }
            float t = g.phase % cycle;
            bool warn = !g.closed && (t >= GateOpen || wantClosed);
            Color col = Neon;
            if (g.closed) col.a = 0.8f;
            else if (warn) col.a = Mathf.FloorToInt(Time.time * 12f) % 2 == 0 ? 0.65f : 0.15f; // uyarı
            else col.a = 0.1f;
            if (g.tiles != null)
            {
                Sprite sp = g.closed ? Frame(gateClosed, 8f) : warn ? Frame(gateWarn, 12f) : gateOpen[0];
                foreach (var sr in g.tiles)
                {
                    if (sr == null) continue;
                    sr.sprite = sp;
                    sr.color = col;
                }
            }
            else if (g.sr != null)
            {
                g.sr.color = col;
            }
        }
    }

    // ---------- Renk bariyeri ----------

    private void BuildBarriers(RectInt[] rects)
    {
        foreach (var raw in rects)
        {
            RectInt r = Mirror(raw);
            var sr = Quad("ColorBarrier", Center(r), new Vector2(r.width, r.height), 4, Neon);
            var b = sr.gameObject.AddComponent<ColorBarrier>();
            b.Init(layout, r, barrierIdle);
            barriers.Add(b);
            foreach (var c in Cells(r)) FlowField.ExtraBlocked.Add((Vector2Int)c);
        }
    }

    // ---------- Hız şeridi ----------

    private void BuildLanes((RectInt, Vector2)[] defs)
    {
        bool drawn = Has(laneFlow);
        foreach (var (raw, rawDir) in defs)
        {
            RectInt r = Mirror(raw);
            Vector2 dir = Mirror(rawDir);
            var lane = new Lane { rect = r, dir = dir, arrows = new List<SpriteRenderer>() };
            if (drawn)
            {
                // Çizim sağa bakar; şeridin yönüne göre döndürülür
                float ang = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg;
                Color c = Neon; c.a = 0.55f;
                lane.tiles = new List<SpriteRenderer>(r.width * r.height);
                for (int y = r.yMin; y < r.yMax; y++)
                    for (int x = r.xMin; x < r.xMax; x++)
                        lane.tiles.Add(Tile("SpeedLane", x, y, 1, laneFlow[0], c, ang));
            }
            else
            {
                Color bg = Neon; bg.a = 0.07f;
                Quad("LaneFloor", Center(r), new Vector2(r.width, r.height), 1, bg);
                // Oklar: şerit boyunca 2 birimde bir ince ">" işareti (iki kısa çizgi)
                bool horizontal = Mathf.Abs(dir.x) > 0.5f;
                float length = horizontal ? r.width : r.height;
                for (float s = 1f; s < length; s += 2f)
                {
                    Vector2 at = horizontal ? new Vector2(r.xMin + s, Center(r).y) : new Vector2(Center(r).x, r.yMin + s);
                    for (int k = -1; k <= 1; k += 2)
                    {
                        var a = Quad("LaneArrow", at, new Vector2(0.55f, 0.08f), 1, Neon);
                        float ang = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg + 180f + k * 40f;
                        a.transform.rotation = Quaternion.Euler(0f, 0f, ang);
                        a.transform.position = (Vector3)(at + (Vector2)(Quaternion.Euler(0f, 0f, ang) * Vector2.right) * 0.22f);
                        lane.arrows.Add(a);
                    }
                }
            }
            lanes.Add(lane);
        }
    }

    private void UpdateLanes()
    {
        // Oklar akış yönünde sırayla parlar (çizim varsa kareler akar)
        foreach (var l in lanes)
        {
            if (l.tiles != null)
            {
                Sprite sp = Frame(laneFlow, 8f);
                Color c = Neon; c.a = 0.55f;
                foreach (var sr in l.tiles)
                {
                    if (sr == null) continue;
                    sr.sprite = sp;
                    sr.color = c;
                }
                continue;
            }
            for (int i = 0; i < l.arrows.Count; i++)
            {
                if (l.arrows[i] == null) continue;
                Color c = Neon;
                float wave = Mathf.Repeat(Time.time * 2.5f - (i / 2) * 0.5f, 3f);
                c.a = wave < 1f ? 0.55f : 0.18f;
                l.arrows[i].color = c;
            }
        }
    }

    // ---------- Kayan blok ----------

    private void BuildSliders()
    {
        bool drawn = Has(sliderIdle) && Has(sliderWarn);
        var idx = new List<int>();
        for (int i = 0; i < layout.BlockParts.Count; i++) idx.Add(i);
        for (int i = idx.Count - 1; i > 0; i--) { int j = Random.Range(0, i + 1); (idx[i], idx[j]) = (idx[j], idx[i]); }
        for (int k = 0; k < Mathf.Min(SlidingCount, idx.Count); k++)
        {
            var (rect, parts) = layout.BlockParts[idx[k]];
            List<SpriteRenderer> activeParts = parts;
            List<SpriteRenderer> hidden = null;
            if (drawn)
            {
                hidden = parts;
                foreach (var p in hidden) if (p != null) p.enabled = false;
                activeParts = new List<SpriteRenderer>(rect.width * rect.height);
                for (int y = rect.yMin; y < rect.yMax; y++)
                    for (int x = rect.xMin; x < rect.xMax; x++)
                        activeParts.Add(Tile("SlidingBlock", x, y, 2, sliderIdle[0], Neon));
            }
            var s = new Slider { index = idx[k], rect = rect, parts = activeParts, hiddenParts = hidden, drawn = drawn, timer = SlideEvery * (0.5f + k * 0.25f), vertical = Random.value < 0.5f, sign = Random.value < 0.5f ? 1 : -1 };
            s.basePos = new Vector3[activeParts.Count];
            sliders.Add(s);
        }
    }

    private bool FreeFor(RectInt from, RectInt to)
    {
        var walls = LayerMask.GetMask("Wall", "Pit");
        var area = Center(to);
        var size = new Vector2(to.width, to.height) * 0.96f;
        // Arenanın içinde, oyuncuya/düşmana ve başka bir engele çarpmadan (kendi eski yeri hariç)
        if (to.xMin < -32 || to.xMax > 32 || to.yMin < -20 || to.yMax > 20) return false;
        if (Physics2D.OverlapBox(area, size, 0f, bodyMask) != null) return false;
        foreach (var c in Physics2D.OverlapBoxAll(area, size, 0f, walls))
        {
            // Çarpışma tek parça (composite): hücre hücre bakılır
            for (int y = to.yMin; y < to.yMax; y++)
                for (int x = to.xMin; x < to.xMax; x++)
                    if (!from.Contains(new Vector2Int(x, y)) && Physics2D.OverlapPoint(new Vector2(x + 0.5f, y + 0.5f), walls) != null) return false;
            break;
        }
        // Oyuncunun başladığı orta alan boş kalır
        if (to.Overlaps(new RectInt(-5, -4, 10, 8))) return false;
        return true;
    }

    private System.Collections.IEnumerator Slide(Slider s, Vector2Int delta)
    {
        RectInt from = s.rect;
        RectInt to = new RectInt(from.x + delta.x, from.y + delta.y, from.width, from.height);
        layout.MoveBlockCells(from, delta);
        s.rect = to;
        for (int i = 0; i < s.parts.Count; i++) if (s.parts[i] != null) s.basePos[i] = s.parts[i].transform.position;
        for (float t = 0f; t < SlideTime; t += Time.deltaTime)
        {
            float k = Mathf.SmoothStep(0f, 1f, t / SlideTime);
            for (int i = 0; i < s.parts.Count; i++)
                if (s.parts[i] != null) s.parts[i].transform.position = s.basePos[i] + (Vector3)(Vector2)delta * k;
            yield return null;
        }
        for (int i = 0; i < s.parts.Count; i++)
            if (s.parts[i] != null) s.parts[i].transform.position = s.basePos[i] + (Vector3)(Vector2)delta;
        CameraShake.Shake(0.06f, 0.08f);
    }

    private void UpdateSliders(float dt)
    {
        foreach (var s in sliders)
        {
            s.timer -= dt;
            bool warn = s.timer > 0f && s.timer < SlideWarn;
            if (s.drawn)
            {
                Sprite sp = warn ? Frame(sliderWarn, 12f) : Frame(sliderIdle, 8f);
                Color col = warn && Mathf.FloorToInt(Time.time * 14f) % 2 == 0 ? Color.white : Neon;
                foreach (var p in s.parts)
                {
                    if (p == null) continue;
                    p.sprite = sp;
                    p.color = col;
                }
            }
            else if (warn)
            {
                foreach (var p in s.parts)
                    if (p != null) p.color = Mathf.FloorToInt(Time.time * 14f) % 2 == 0 ? Color.white : Neon;
            }
            if (s.timer > 0f) continue;
            s.timer = SlideEvery;
            if (!s.drawn) layout.Repaint();
            // İleri-geri: bu sefer gidilecek yön dolu ise ters yön denenir
            Vector2Int d = (s.vertical ? Vector2Int.up : Vector2Int.right) * SlideTiles * s.sign;
            RectInt to = new RectInt(s.rect.x + d.x, s.rect.y + d.y, s.rect.width, s.rect.height);
            if (!FreeFor(s.rect, to))
            {
                d = -d;
                to = new RectInt(s.rect.x + d.x, s.rect.y + d.y, s.rect.width, s.rect.height);
                if (!FreeFor(s.rect, to)) continue;
            }
            s.sign = -(int)Mathf.Sign(d.x + d.y);
            StartCoroutine(Slide(s, d));
        }
    }

    // ---------- Elektrikli zemin ----------

    private void BuildShocks()
    {
        bool drawn = Has(shockOff) && Has(shockWarn) && Has(shockOn);
        // Her gölün etrafında bir karo kalınlığında halka; göller sırayla elektriklenir
        foreach (var pit in ArenaLayout.PitRects(layout.Current))
        {
            RectInt r = Mirror(pit);
            var s = new Shock();
            s.rects.Add(new RectInt(r.xMin - 1, r.yMax, r.width + 2, 1));
            s.rects.Add(new RectInt(r.xMin - 1, r.yMin - 1, r.width + 2, 1));
            s.rects.Add(new RectInt(r.xMin - 1, r.yMin, 1, r.height));
            s.rects.Add(new RectInt(r.xMax, r.yMin, 1, r.height));
            foreach (var q in s.rects)
            {
                if (drawn)
                {
                    for (int y = q.yMin; y < q.yMax; y++)
                        for (int x = q.xMin; x < q.xMax; x++)
                            s.srs.Add(Tile("ShockFloor", x, y, 1, shockOff[0], Color.clear));
                }
                else
                {
                    s.srs.Add(Quad("ShockFloor", Center(q), new Vector2(q.width, q.height), 1, Color.clear));
                }
            }
            shocks.Add(s);
        }
        shockTimer = ShockGap;
        shockIndex = 0;
    }

    static readonly Color ShockColor = new Color(1f, 0.97f, 0.75f);

    private void UpdateShocks(float dt)
    {
        if (shocks.Count == 0) return;
        shockTimer -= dt;
        // Sıra: bekleme (ShockGap) → uyarı (ShockWarn) → hasar (ShockOn) → sonraki göl
        if (shockTimer <= -(ShockWarn + ShockOn))
        {
            shockTimer = ShockGap;
            shockIndex = (shockIndex + 1) % shocks.Count;
            shockHit = false;
        }
        bool warn = shockTimer <= 0f && shockTimer > -ShockWarn;
        bool on = shockTimer <= -ShockWarn;
        bool drawn = Has(shockOff) && Has(shockWarn) && Has(shockOn);
        for (int i = 0; i < shocks.Count; i++)
        {
            bool current = i == shockIndex;
            Sprite sp = !drawn ? null : !current ? shockOff[0] : on ? Frame(shockOn, 8f) : warn ? Frame(shockWarn, 10f) : shockOff[0];
            foreach (var sr in shocks[i].srs)
            {
                if (sr == null) continue;
                if (sp != null) sr.sprite = sp;
                Color c = ShockColor;
                c.a = !current ? 0.06f : on ? (Mathf.FloorToInt(Time.time * 20f) % 2 == 0 ? 0.9f : 0.6f)
                    : warn ? (Mathf.FloorToInt(Time.time * 10f) % 2 == 0 ? 0.45f : 0.12f) : 0.06f;
                sr.color = c;
            }
        }
        if (!on || shockHit || playerHealth == null) return;
        Vector2 p = playerHealth.transform.position;
        foreach (var q in shocks[shockIndex].rects)
            if (p.x >= q.xMin && p.x < q.xMax && p.y >= q.yMin && p.y < q.yMax)
            {
                shockHit = true;
                playerHealth.TakeHit(PlayerHealth.AcidHp, Vector2.zero);
                ArenaFx.Instance?.Sparks(p, 8, ShockColor, 5f, 0.2f, 0.08f);
                break;
            }
    }

    private void Update()
    {
        if (!active) return;
        float dt = Time.deltaTime;
        if (gates.Count > 0) UpdateGates(dt);
        if (lanes.Count > 0) UpdateLanes();
        if (sliders.Count > 0) UpdateSliders(dt);
        if (shocks.Count > 0) UpdateShocks(dt);
        foreach (var b in barriers) if (b != null) b.Paint();
    }
}
