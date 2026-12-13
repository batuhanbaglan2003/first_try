using System;
using UnityEngine;

// Mermi (oyuncunun ve düşmanların). Havuzdan alınır, süresi dolunca ya da duvara çarpınca havuza döner.
// Renkli silahın mermisi kendi rengindeki düşmana fazla vurur (GDD 6.1).
// Patlayan mermi (Bomba Atar) çarpınca ya da süresi dolunca alandaki bütün düşmanlara vurur.
[RequireComponent(typeof(Rigidbody2D))]
public class Bullet : MonoBehaviour
{
    [SerializeField] private float lifetime = 1.5f; // GDD 6
    [SerializeField] private string targetLayerName = "Enemy"; // kime hasar verir

    private Rigidbody2D body;
    private Action<Bullet> release;
    private float timer;
    private bool active;
    private int wallLayer;
    private int targetLayer;
    private int targetMask;
    private int hitsLeft;

    // Renk ve patlama (oyuncu mermisi için, Launch'tan sonra SetPayload ile verilir)
    private bool colored;
    private EnemyColor color;
    private float explosionRadius;
    private Action<Vector2, float, Color> onExplode; // patlama görüntüsü

    public float Damage { get; private set; }

    private void Awake()
    {
        body = GetComponent<Rigidbody2D>();
        wallLayer = LayerMask.NameToLayer("Wall");
        targetLayer = LayerMask.NameToLayer(targetLayerName);
        targetMask = 1 << targetLayer;
    }

    public void Launch(Vector2 position, Vector2 direction, float speed, float damage, Action<Bullet> releaseToPool, int maxHits = 1)
    {
        float angle = Mathf.Atan2(direction.y, direction.x) * Mathf.Rad2Deg;
        transform.SetPositionAndRotation(position, Quaternion.Euler(0, 0, angle));
        body.position = position;
        body.linearVelocity = direction.normalized * speed;

        Damage = damage;
        release = releaseToPool;
        timer = lifetime;
        hitsLeft = Mathf.Max(1, maxHits);
        active = true;

        colored = false;
        explosionRadius = 0f;
        onExplode = null;
    }

    // Silahın rengi ve patlaması. fuse: patlayan merminin ömrü.
    public void SetPayload(bool isColored, EnemyColor bulletColor, float radius, float fuse, Action<Vector2, float, Color> explodeFx)
    {
        colored = isColored;
        color = bulletColor;
        explosionRadius = radius;
        onExplode = explodeFx;
        if (radius > 0f) timer = fuse;
    }

    private void Update()
    {
        timer -= Time.deltaTime;
        if (timer > 0f) return;
        if (explosionRadius > 0f) Explode();
        else Despawn();
    }

    private void OnTriggerEnter2D(Collider2D other)
    {
        if (!active) return;

        if (other.gameObject.layer == targetLayer && other.TryGetComponent(out IDamageable target))
        {
            if (explosionRadius > 0f)
            {
                Explode();
                return;
            }
            Hit(target, body.linearVelocity);
            // Delici mermi (Sniper) birkaç düşmandan geçer.
            if (--hitsLeft <= 0) Despawn();
        }
        else if (other.gameObject.layer == wallLayer)
        {
            if (explosionRadius > 0f) Explode();
            else Despawn();
        }
    }

    // Renk bonusu: renkli mermi kendi rengindeki düşmana 1,5 kat vurur
    private void Hit(IDamageable target, Vector2 direction)
    {
        if (colored && target is Enemy enemy && enemy.ColorType == color)
            enemy.TakeDamage(Damage * Enemy.ColorBonus, direction, true);
        else
            target.TakeDamage(Damage, direction);
    }

    private void Explode()
    {
        if (!active) return;
        Vector2 center = body.position;
        foreach (var col in Physics2D.OverlapCircleAll(center, explosionRadius, targetMask))
            if (col.TryGetComponent(out IDamageable target))
                Hit(target, (Vector2)col.transform.position - center);

        onExplode?.Invoke(center, explosionRadius, colored ? color.ToColor() : Color.white);
        Despawn();
    }

    private void Despawn()
    {
        // Aynı karede iki kez havuza dönmesin.
        if (!active) return;
        active = false;
        release(this);
    }
}
