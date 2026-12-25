using UnityEngine;

// Çekirdek'in savaşta vurulabilen parçaları (GDD 11.2): yürüyen piyon, kaçan şah, adada şişen mantar.
// Kendi canı vardır; hareketini BossCore yönetir, burada yalnız vuruş ve can durur.
public class CoreTarget : MonoBehaviour, IDamageable
{
    const float FlashTime = 0.08f;
    private SpriteRenderer art;
    private float health, flash;
    public bool Down { get; private set; }

    public static CoreTarget On(SpriteRenderer art, int layer, float radius, float health)
    {
        var go = art.gameObject;
        go.layer = layer;
        go.AddComponent<Rigidbody2D>().bodyType = RigidbodyType2D.Kinematic;
        var hitbox = go.AddComponent<CircleCollider2D>();
        hitbox.isTrigger = true;
        hitbox.radius = radius;
        var t = go.AddComponent<CoreTarget>();
        t.art = art;
        t.health = health;
        return t;
    }

    public void TakeDamage(float amount, Vector2 hitDirection)
    {
        if (Down || amount <= 0f) return;
        health -= amount;
        flash = FlashTime;
        Sfx.PlayVaried(Sfx.Lib?.hit, 0.4f);
        ArenaFx.Instance?.Sparks(transform.position, 2, Color.white, 4f, 0.2f, 0.1f);
        if (health <= 0f) Down = true;
    }

    // Artık vurulmaz (piyon vezir oldu)
    public void Close()
    {
        if (TryGetComponent(out Collider2D c)) c.enabled = false;
    }

    private void Update()
    {
        flash -= Time.deltaTime;
        art.color = flash > 0f ? new Color(0.6f, 0.62f, 0.7f, art.color.a) : new Color(1f, 1f, 1f, art.color.a);
    }
}
