using UnityEngine;

// Renk bariyeri (GDD 9.1): dalganın renginde ışık duvarı. O renkteki mermiler ve düşmanlar geçer, diğerleri geçemez.
// Oyuncu her zaman geçer. Mermi için "Wall" katmanında tetikleyici (Bullet rengine bakar),
// düşman için "Pit" katmanında katı gövde: oyuncu ve aynı renkli düşmanlar onunla çarpışmaz.
public class ColorBarrier : MonoBehaviour
{
    const float CheckRadius = 4f;

    private ArenaLayout layout;
    private BoxCollider2D solid;
    private SpriteRenderer sr;

    public EnemyColor Color => layout != null ? layout.WallColor : EnemyColor.Red;

    public void Init(ArenaLayout owner)
    {
        layout = owner;
        sr = GetComponent<SpriteRenderer>();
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

    // Dalga rengine göre boyanır, hafifçe titreşir
    public void Paint()
    {
        if (sr == null) return;
        Color c = ArenaLayout.Neon(Color);
        c.a = 0.32f + 0.12f * Mathf.Sin(Time.time * 5f + transform.position.x);
        sr.color = c;
    }
}
