using System;
using System.Collections.Generic;
using UnityEngine;

// Bütün düşmanların ortak kısmı: can, renk, vurulma geri bildirimi, ölüm.
// Hareket her tipin kendi sınıfında (Runner vb.).
[RequireComponent(typeof(Rigidbody2D), typeof(SpriteRenderer))]
public abstract class Enemy : MonoBehaviour, IDamageable
{
    [SerializeField] protected EnemyData data;

    // GDD 8: vurulan düşman 0,05 sn beyaz yanar ve hafifçe geri itilir.
    const float FlashTime = 0.05f;
    const float KnockbackTime = 0.08f;
    const float KnockbackSpeed = 6f;
    // Yarıktan çıkan düşman bu sürede belirir: hareket etmez, vurulmaz, çarpmaz.
    const float EmergeTime = 0.4f;

    // Bir düşman öldüğünde haber verir (orb düşürme için kullanılacak).
    public static event Action<Enemy> Died;

    // Renkli silah kendi rengindeki düşmana bu kadar fazla vurur (GDD 6.1).
    public const float ColorBonus = 1.5f;

    // Düşman vurulunca: konum, hasar ve renk bonusu alıp almadığı (hasar sayıları için, GDD 13.1).
    public static event Action<Enemy, float, bool> Damaged;

    // Sahnedeki etkin düşmanlar (ekran kenarı okları için)
    public static readonly List<Enemy> Active = new List<Enemy>();
    private static int wallMask;
    private float preferredSide; // engele tam karşıdan çarpınca döneceği yan
    private Collider2D hitbox;
    private Vector3 baseScale;
    private float emergeTimer;

    public EnemyColor ColorType { get; private set; }
    public EnemyData Data => data;

    protected Rigidbody2D body;
    protected Transform target;
    protected SpriteRenderer sprite;
    private Action<Enemy> release;
    private float health;
    private float flashTimer;
    private float knockbackTimer;
    private Vector2 knockbackVelocity;
    private bool alive;

    protected virtual void Awake()
    {
        body = GetComponent<Rigidbody2D>();
        sprite = GetComponent<SpriteRenderer>();
        hitbox = GetComponent<Collider2D>();
        baseScale = transform.localScale;
        if (wallMask == 0) wallMask = LayerMask.GetMask("Wall");
        preferredSide = UnityEngine.Random.value < 0.5f ? 1f : -1f;
    }

    private void OnEnable() => Active.Add(this);
    private void OnDisable() => Active.Remove(this);

    // Önünde engel varsa engelin kenarı boyunca kayan bir yön verir (GDD 9.1: engellerin etrafından dolaşır).
    protected Vector2 Steer(Vector2 dir)
    {
        RaycastHit2D hit = Physics2D.CircleCast(body.position, 0.4f, dir, 1.2f, wallMask);
        if (!hit) return dir;

        Vector2 tangent = new Vector2(-hit.normal.y, hit.normal.x);
        float side = Vector2.Dot(tangent, dir);
        // Tam karşıdan çarpınca her düşman hep aynı yana dönsün, titremesin
        if (Mathf.Abs(side) < 0.15f) side = preferredSide;
        if (side < 0f) tangent = -tangent;
        return tangent;
    }

    // Raundlarla güçlenme (GDD 9.2): hareket ve atılma hızı bununla çarpılır.
    protected float SpeedMultiplier { get; private set; } = 1f;

    // emerge: yarıktan çıkıyorsa önce kısa sürede belirir (ekranda doğduğunda)
    // healthMultiplier / speedMultiplier: raundun güçlenmesi
    public void Spawn(Vector2 position, EnemyColor color, Transform chaseTarget, Action<Enemy> releaseToPool, bool emerge = false,
        float healthMultiplier = 1f, float speedMultiplier = 1f)
    {
        transform.position = position;
        body.position = position;
        body.linearVelocity = Vector2.zero;

        ColorType = color;
        sprite.color = color.ToColor();
        target = chaseTarget;
        release = releaseToPool;
        health = data.maxHealth * healthMultiplier;
        SpeedMultiplier = speedMultiplier;
        flashTimer = 0f;
        knockbackTimer = 0f;
        alive = true;
        transform.localScale = baseScale;
        OnSpawn();

        emergeTimer = emerge ? EmergeTime : 0f;
        hitbox.enabled = !emerge;
        ApplyEmerge();
    }

    // Tipe özel başlangıç ayarları (örn. Nişancının atış sayacı).
    protected virtual void OnSpawn() { }

    public void TakeDamage(float amount, Vector2 hitDirection) => TakeDamage(amount, hitDirection, false);

    // colorBonus: hasar renk bonusuyla artırılmış mı (hasar sayısı düşmanın renginde yazar)
    public void TakeDamage(float amount, Vector2 hitDirection, bool colorBonus)
    {
        if (!alive) return;

        health -= amount;
        Damaged?.Invoke(this, amount, colorBonus);
        flashTimer = FlashTime;
        sprite.color = Color.white;
        knockbackVelocity = hitDirection.normalized * KnockbackSpeed;
        knockbackTimer = KnockbackTime;

        if (health <= 0f) Die();
        else Sfx.Play(Sfx.Lib?.hit, 0.5f);
    }

    private void Update()
    {
        if (emergeTimer > 0f)
        {
            emergeTimer -= Time.deltaTime;
            if (emergeTimer <= 0f) hitbox.enabled = true;
            ApplyEmerge();
            return;
        }

        if (flashTimer > 0f)
        {
            flashTimer -= Time.deltaTime;
            if (flashTimer <= 0f) sprite.color = ColorType.ToColor();
        }
    }

    private void FixedUpdate()
    {
        if (!alive || target == null) return;
        if (emergeTimer > 0f)
        {
            body.linearVelocity = Vector2.zero;
            return;
        }

        if (knockbackTimer > 0f)
        {
            knockbackTimer -= Time.fixedDeltaTime;
            body.linearVelocity = knockbackVelocity;
            return;
        }
        Move();
    }

    protected abstract void Move();

    // Belirme: saydamdan opağa, küçükten normal boya
    private void ApplyEmerge()
    {
        float k = emergeTimer > 0f ? 1f - emergeTimer / EmergeTime : 1f;
        Color c = ColorType.ToColor();
        c.a = k;
        sprite.color = c;
        transform.localScale = baseScale * Mathf.Lerp(0.5f, 1f, k);
    }

    protected bool IsAlive => alive;

    protected void Die()
    {
        alive = false;
        Sfx.Play(Sfx.Lib?.enemyDeath, 0.7f);
        HitStop.Freeze(0.03f);
        Died?.Invoke(this);
        release(this);
    }
}
