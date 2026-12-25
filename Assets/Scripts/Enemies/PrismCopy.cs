using UnityEngine;

// Prizma Bekçisinin kopyası (GDD 8.1): soluktur ve üstünde dönen parıltı yoktur. İlk vuruşta kırılır.
public class PrismCopy : MonoBehaviour, IDamageable
{
    private SpriteRenderer source, body;
    private Color color;
    public bool Broken { get; private set; }

    public static PrismCopy Make(Enemy owner, Vector2 at, float radius)
    {
        var go = new GameObject("PrismCopy") { layer = owner.gameObject.layer };
        go.transform.position = at;
        go.transform.localScale = owner.transform.localScale;
        var c = go.AddComponent<PrismCopy>();
        c.source = owner.BodySprite;
        c.color = owner.ColorType.ToColor();
        c.body = go.AddComponent<SpriteRenderer>();
        c.body.sprite = c.source.sprite;
        c.body.sharedMaterial = c.source.sharedMaterial;
        c.body.sortingLayerID = c.source.sortingLayerID;
        c.body.sortingOrder = c.source.sortingOrder;
        go.AddComponent<Rigidbody2D>().bodyType = RigidbodyType2D.Kinematic;
        var col = go.AddComponent<CircleCollider2D>();
        col.isTrigger = true;
        col.radius = radius / go.transform.localScale.x;
        return c;
    }

    private void LateUpdate()
    {
        if (source == null) { Destroy(gameObject); return; }
        body.sprite = source.sprite;
        body.flipX = source.flipX;
        Color c = Color.Lerp(color, new Color(0.35f, 0.36f, 0.42f), 0.35f);
        c.a = 0.6f;
        body.color = c;
    }

    public void TakeDamage(float amount, Vector2 hitDirection) => Break();

    public void Break()
    {
        if (Broken) return;
        Broken = true;
        var fx = ArenaFx.Instance;
        if (fx != null)
            for (int i = 0; i < 6; i++)
            {
                float a = (i * 60f + Random.Range(-20f, 20f)) * Mathf.Deg2Rad;
                fx.Shard(transform.position, new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * Random.Range(5f, 9f), color, 0.35f);
            }
        Sfx.Play(Sfx.Lib?.hit, 0.6f);
        Destroy(gameObject);
    }
}
