using System.Collections.Generic;
using UnityEngine;

// Renk bariyeri (GDD 9.1): dalganın renginde ışık duvarı. O renkteki mermiler ve düşmanlar geçer, diğerleri geçemez.
// Oyuncu her zaman geçer. Mermi için "Wall" katmanında tetikleyici (Bullet rengine bakar),
// düşman için "Pit" katmanında katı gövde: oyuncu ve aynı renkli düşmanlar onunla çarpışmaz.
public class ColorBarrier : MonoBehaviour
{
    const float CheckRadius = 4f;
    const float AnimFps = 8f;

    [SerializeField] private Sprite[] barrierIdle;

    private ArenaLayout layout;
    private BoxCollider2D solid;
    private SpriteRenderer sr;
    private readonly List<SpriteRenderer> tiles = new List<SpriteRenderer>();

    public EnemyColor Color => layout != null ? layout.WallColor : EnemyColor.Red;

    public void Init(ArenaLayout owner) => Init(owner, default, null);

    public void Init(ArenaLayout owner, RectInt rect, Sprite[] idleFrames)
    {
        layout = owner;
        sr = GetComponent<SpriteRenderer>();
        if (idleFrames != null && idleFrames.Length > 0) barrierIdle = idleFrames;
        // Tetikleyici (mermiler): kendisi, Wall katmanında
        gameObject.layer = LayerMask.NameToLayer("Wall");
        var trigger = gameObject.AddComponent<BoxCollider2D>();
        trigger.isTrigger = true;
        // Katı gövde (düşmanlar): çocuk, Pit katmanında
        var body = new GameObject("Solid");
        body.transform.SetParent(transform, false);
        body.layer = LayerMask.NameToLayer("Pit");
        solid = body.AddComponent<BoxCollider2D>();
        var rb = body.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Static;
        var player = FindAnyObjectByType<PlayerController>();
        if (player != null)
            foreach (var c in player.GetComponents<Collider2D>()) Physics2D.IgnoreCollision(solid, c, true);

        // Çizim varsa 1x1 karolarla döşenir; ana nesnenin ölçeği çarpışma için korunur
        if (barrierIdle != null && barrierIdle.Length > 0 && rect.width > 0 && rect.height > 0)
        {
            if (sr != null) sr.enabled = false;
            var root = new GameObject("Tiles");
            root.transform.SetParent(transform, false);
            root.transform.localScale = new Vector3(1f / rect.width, 1f / rect.height, 1f);
            Vector2 center = new Vector2((rect.xMin + rect.xMax) / 2f, (rect.yMin + rect.yMax) / 2f);
            int order = sr != null ? sr.sortingOrder : 4;
            Material mat = layout != null ? layout.EdgeMaterial : null;
            for (int y = rect.yMin; y < rect.yMax; y++)
                for (int x = rect.xMin; x < rect.xMax; x++)
                {
                    var go = new GameObject("BarrierTile");
                    go.transform.SetParent(root.transform, false);
                    go.transform.localPosition = new Vector3(x + 0.5f - center.x, y + 0.5f - center.y, 0f);
                    var tsr = go.AddComponent<SpriteRenderer>();
                    tsr.sprite = barrierIdle[0];
                    if (mat != null) tsr.sharedMaterial = mat;
                    tsr.sortingOrder = order;
                    tiles.Add(tsr);
                }
        }
        Paint();
    }

    public bool Lets(Bullet b) => b != null && b.IsColor(Color);

    private void FixedUpdate()
    {
        if (solid == null) return;
        Vector2 at = transform.position;
        float r2 = (CheckRadius + transform.localScale.magnitude) * (CheckRadius + transform.localScale.magnitude);
        foreach (var e in Enemy.Active)
        {
            if (e == null || ((Vector2)e.transform.position - at).sqrMagnitude > r2) continue;
            bool pass = e.ColorType == Color;
            foreach (var c in e.GetComponents<Collider2D>()) Physics2D.IgnoreCollision(solid, c, pass);
        }
    }

    // Dalga rengine göre boyanır, hafifçe titreşir; çizim varsa kareleri akar
    public void Paint()
    {
        Color c = ArenaLayout.Neon(Color);
        c.a = 0.32f + 0.12f * Mathf.Sin(Time.time * 5f + transform.position.x);
        if (tiles.Count > 0 && barrierIdle != null && barrierIdle.Length > 0)
        {
            Sprite sp = barrierIdle[Mathf.FloorToInt(Time.time * AnimFps) % barrierIdle.Length];
            foreach (var t in tiles)
            {
                if (t == null) continue;
                t.sprite = sp;
                t.color = c;
            }
            return;
        }
        if (sr != null) sr.color = c;
    }
}
