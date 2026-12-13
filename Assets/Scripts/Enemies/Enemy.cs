using System;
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

    // Bir düşman öldüğünde haber verir (orb düşürme için kullanılacak).
    public static event Action<Enemy> Died;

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
    }

    public void Spawn(Vector2 position, EnemyColor color, Transform chaseTarget, Action<Enemy> releaseToPool)
    {
        transform.position = position;
        body.position = position;
        body.linearVelocity = Vector2.zero;

        ColorType = color;
        sprite.color = color.ToColor();
        target = chaseTarget;
        release = releaseToPool;
        health = data.maxHealth;
        flashTimer = 0f;
        knockbackTimer = 0f;
        alive = true;
        OnSpawn();
    }

    // Tipe özel başlangıç ayarları (örn. Nişancının atış sayacı).
    protected virtual void OnSpawn() { }

    public void TakeDamage(float amount, Vector2 hitDirection)
    {
        if (!alive) return;

        health -= amount;
        flashTimer = FlashTime;
        sprite.color = Color.white;
        knockbackVelocity = hitDirection.normalized * KnockbackSpeed;
        knockbackTimer = KnockbackTime;

        if (health <= 0f) Die();
        else Sfx.Play(Sfx.Lib?.hit, 0.5f);
    }

    private void Update()
    {
        if (flashTimer > 0f)
        {
            flashTimer -= Time.deltaTime;
            if (flashTimer <= 0f) sprite.color = ColorType.ToColor();
        }
    }

    private void FixedUpdate()
    {
        if (!alive || target == null) return;

        if (knockbackTimer > 0f)
        {
            knockbackTimer -= Time.fixedDeltaTime;
            body.linearVelocity = knockbackVelocity;
            return;
        }
        Move();
    }

    protected abstract void Move();

    protected bool IsAlive => alive;

    protected void Die()
    {
        alive = false;
        Sfx.Play(Sfx.Lib?.enemyDeath, 0.7f);
        Died?.Invoke(this);
        release(this);
    }
}
