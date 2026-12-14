using System.Collections.Generic;
using UnityEngine;

// Boss arenasının neon duvarları (GDD 11.1): normal arenadaki gibi parlak kenar çizgisi, hale ve iç dolgu.
// Çekirdek her renge geçtiğinde duvarlar da o renge döner, kısa bir an parlar.
public class WallNeon : MonoBehaviour
{
    [SerializeField] private UnityEngine.Tilemaps.Tilemap walls;
    [SerializeField] private Sprite edgeSprite;
    [SerializeField] private Material edgeMaterial;
    [SerializeField] private RectInt outer = new RectInt(-18, -11, 36, 22); // iç alan
    [SerializeField] private RectInt[] blocks;                              // sütunlar

    public static WallNeon Instance { get; private set; }

    const float EdgeWidth = 1.5f / 16f, EdgeFlashWidth = 3f / 16f, GlowScale = 4f, FlashTime = 0.7f, Tint = 0.75f;
    private readonly List<SpriteRenderer> parts = new List<SpriteRenderer>();
    private EnemyColor color = EnemyColor.Red;
    private float flash;

    private void Awake()
    {
        Instance = this;
        Add(outer, false);
        if (blocks != null) foreach (var b in blocks) Add(b, true);
        Apply();
    }

    private void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }

    public void SetColor(EnemyColor c, bool withFlash)
    {
        color = c;
        flash = withFlash ? FlashTime : 0f;
        Apply();
    }

    private void Update()
    {
        if (flash <= 0f) return;
        flash -= Time.deltaTime;
        Apply();
    }

    private void Apply()
    {
        float f = flash > 0f ? flash / FlashTime : 0f;
        Color neon = ArenaLayout.Neon(color);
        Color tint = Color.Lerp(Color.white, neon, Tint);
        if (f > 0f)
        {
            Color bright = Color.Lerp(Color.white, neon, 0.6f) * 3f;
            bright.a = 1f;
            tint = Color.Lerp(tint, bright, f * f);
        }
        if (walls != null) walls.color = tint;
        Color core = Color.Lerp(neon, Color.white, 0.35f + 0.55f * f);
        Color glow = neon; glow.a = Mathf.Lerp(0.4f, 0.8f, f);
        Color fill = neon; fill.a = Mathf.Lerp(0.12f, 0.4f, f);
        float w = Mathf.Lerp(EdgeWidth, EdgeFlashWidth, f);
        foreach (var p in parts) ArenaLayout.Paint(p, core, glow, fill, w);
    }

    private void Add(RectInt r, bool fill)
    {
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
            parts.Add(sr);
        }
        void Line(Vector2 c, Vector2 s) { Quad("WallGlow", c, s, 3); Quad("WallEdge", c, s, 4); }
        float x0 = r.xMin, x1 = r.xMax, y0 = r.yMin, y1 = r.yMax;
        if (fill) Quad("WallFill", new Vector2((x0 + x1) / 2f, (y0 + y1) / 2f), new Vector2(r.width, r.height), 2);
        float sx = r.width + EdgeWidth, sy = r.height + EdgeWidth;
        Line(new Vector2((x0 + x1) / 2f, y1), new Vector2(sx, EdgeWidth));
        Line(new Vector2((x0 + x1) / 2f, y0), new Vector2(sx, EdgeWidth));
        Line(new Vector2(x0, (y0 + y1) / 2f), new Vector2(EdgeWidth, sy));
        Line(new Vector2(x1, (y0 + y1) / 2f), new Vector2(EdgeWidth, sy));
    }
}
