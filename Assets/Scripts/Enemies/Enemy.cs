using System;
using System.Collections.Generic;
using UnityEngine;

// Bütün düşmanların ortak kısmı: can, renk, vurulma geri bildirimi, ölüm.
// Ayrıca: raundlarla güçlenme, Bekçi (dalga sonu elit hâli), Renk Kalkancısı'nın verdiği kalkan,
// Buz Tüfeği'nin yavaşlatması. Hareket her tipin kendi sınıfında (Runner vb.).
[RequireComponent(typeof(Rigidbody2D), typeof(SpriteRenderer))]
public abstract class Enemy : MonoBehaviour, IDamageable
{
    [SerializeField] protected EnemyData data;

    // GDD 8: vurulan düşman 0,05 sn beyaz yanar ve hafifçe geri itilir.
    const float FlashTime = 0.05f;
    const float KnockbackTime = 0.1f;
    const float KnockbackSpeed = 10f; // vuruş hissi: düşman belirgin geri savrulur
    const float StuckTime = 0.2f, FlowTime = 0.8f;
    // Yarıktan çıkan düşman bu sürede belirir: hareket etmez, vurulmaz, çarpmaz.
    const float EmergeTime = 0.4f;
    // Bekçi: 2 kat boy (GDD 8.1)
    public const float GuardianScale = 2f;

    // Bir düşman öldüğünde haber verir (orb düşürme için kullanılacak).
    public static event Action<Enemy> Died;

    // Renkli silah kendi rengindeki düşmana bu kadar fazla vurur (GDD 6.1).
    public const float ColorBonus = 1.5f;

    // Düşman vurulunca: konum, hasar ve renk bonusu alıp almadığı (hasar sayıları için, GDD 13.1).
    public static event Action<Enemy, float, bool> Damaged;

    // Sahnedeki etkin düşmanlar (ekran kenarı okları, Şimşek sıçraması, Renk Kalkancısı için)
    public static readonly List<Enemy> Active = new List<Enemy>();

    // Halka sprite'ı (kalkan ve Bekçi halkası). WaveSpawner verir: prefab'lar sahneye bağlanamaz.
    public static Sprite RingSprite;
    public static Sprite AuraSprite; // geniş ince halka (Renk Kalkancısı)
    public static Material RingMaterial;

    private static int wallMask;
    private float preferredSide; // engele tam karşıdan çarpınca döneceği yan
    private Collider2D hitbox;
    private Vector3 baseScale;
    private float emergeTimer;

    public EnemyColor ColorType { get; private set; }
    public EnemyData Data => data;
    public bool IsGuardian { get; private set; }
    public float HealthRatio => maxHealth > 0f ? Mathf.Clamp01(health / maxHealth) : 0f;
    public bool IsAlive => alive;
    public bool HasShield => shieldCharges > 0;

    protected Rigidbody2D body;
    protected Transform target;
    protected SpriteRenderer sprite;
    private Action<Enemy> release;
    private float health;
    private float maxHealth;
    private float flashTimer;
    private float knockbackTimer;
    // Takılma: istenen hızın çok altında kalırsa bir süre yol haritasıyla (FlowField) yürür
    private Vector2 lastPos, lastCommand;
    private float stuckTimer, flowTimer;
    private Vector2 knockbackVelocity;
    private bool alive;

    // Kalkan (Renk Kalkancısı verir): bir vuruşu tamamen emer
    private int shieldCharges;
    private SpriteRenderer shieldRing;
    // Bekçi halkası
    private SpriteRenderer guardianRing;
    // Yavaşlatma (Buz Tüfeği)
    private float slowTimer;
    private float slowFactor = 1f;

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

    // Raundlarla güçlenme (GDD 9.2) ve yavaşlatma: hareket ve atılma hızı bununla çarpılır.
    private float roundSpeed = 1f;
    protected float SpeedMultiplier => roundSpeed * (slowTimer > 0f ? slowFactor : 1f);

    // Boy: Bekçi 2 kat (tipler kendi ölçek değişikliklerinde bunu kullanır)
    protected Vector3 BaseSize => baseScale * (IsGuardian ? GuardianScale : 1f);

    // Önünde engel varsa engelin kenarı boyunca kayan bir yön verir (GDD 9.1: engellerin etrafından dolaşır).
    protected Vector2 Steer(Vector2 dir)
    {
        bool towardTarget = target != null && Vector2.Dot(dir, ((Vector2)target.position - body.position).normalized) > 0.3f;
        if (towardTarget && flowTimer > 0f)
        {
            Vector2 f = FlowField.Direction(body.position, target.position);
            if (f != Vector2.zero) return f;
        }
        RaycastHit2D hit = Physics2D.CircleCast(body.position, 0.4f * (IsGuardian ? GuardianScale : 1f), dir, 1.2f, wallMask);
        if (!hit) return dir;
        // Oyuncuya giderken önü kapalıysa duvarın etrafından yol haritasıyla dolaşır
        if (towardTarget)
        {
            Vector2 f = FlowField.Direction(body.position, target.position);
            if (f != Vector2.zero) return f;
        }

        Vector2 tangent = new Vector2(-hit.normal.y, hit.normal.x);
        float side = Vector2.Dot(tangent, dir);
        // Tam karşıdan çarpınca her düşman hep aynı yana dönsün, titremesin
        if (Mathf.Abs(side) < 0.15f) side = preferredSide;
        if (side < 0f) tangent = -tangent;
        return tangent;
    }

    // emerge: yarıktan çıkıyorsa önce kısa sürede belirir (ekranda doğduğunda)
    // healthMultiplier / speedMultiplier: raundun güçlenmesi. guardianHealth > 0: Bekçi olarak çıkar (GDD 8.1)
    public void Spawn(Vector2 position, EnemyColor color, Transform chaseTarget, Action<Enemy> releaseToPool, bool emerge = false,
        float healthMultiplier = 1f, float speedMultiplier = 1f, float guardianHealth = 0f)
    {
        transform.position = position;
        body.position = position;
        body.linearVelocity = Vector2.zero;

        IsGuardian = guardianHealth > 0f;
        ColorType = color;
        sprite.color = color.ToColor();
        target = chaseTarget;
        release = releaseToPool;
        maxHealth = IsGuardian ? guardianHealth : data.maxHealth * healthMultiplier;
        health = maxHealth;
        roundSpeed = speedMultiplier;
        slowTimer = 0f;
        flashTimer = 0f;
        knockbackTimer = 0f;
        alive = true;
        transform.localScale = BaseSize;
        SetShield(0);
        RefreshGuardianRing();
        OnSpawn();

        emergeTimer = emerge ? EmergeTime : 0f;
        hitbox.enabled = !emerge;
        ApplyEmerge();
    }

    // Geri itilir mi (Bekçi ve final boss itilmez)
    protected virtual bool CanBeKnockedBack => !IsGuardian;

    // Can sıfırlanınca ölmeden önce sorulur. true dönerse ölmez (final boss'un aşama değişimi).
    protected virtual bool SurviveLethalHit() => false;

    // Canı yeniden doldurur (final boss'un yeni aşaması)
    protected void RestoreHealth() => health = maxHealth;

    // Tipe özel başlangıç ayarları (örn. Nişancının atış sayacı).
    protected virtual void OnSpawn() { }

    // Tipe özel hasar kuralı: Kalkanlı önden, Prizma başka renkten az hasar alır.
    // colorBonus: hasar kendi renginde renkli silahtan mı geliyor.
    protected virtual float ModifyDamage(float amount, Vector2 hitDirection, bool colorBonus) => amount;

    // Ölürken tipe özel iş (Bölünen ikiye ayrılır).
    protected virtual void OnDeath() { }

    public void TakeDamage(float amount, Vector2 hitDirection) => TakeDamage(amount, hitDirection, false);

    // colorBonus: hasar renk bonusuyla artırılmış mı (hasar sayısı düşmanın renginde yazar)
    public void TakeDamage(float amount, Vector2 hitDirection, bool colorBonus)
    {
        if (!alive || !hitbox.enabled) return;

        // Kalkan bir vuruşu tamamen emer
        if (shieldCharges > 0)
        {
            SetShield(shieldCharges - 1);
            Sfx.Play(Sfx.Lib?.hit, 0.3f);
            flashTimer = FlashTime;
            sprite.color = Color.white;
            return;
        }

        amount = ModifyDamage(amount, hitDirection, colorBonus);
        if (amount <= 0f)
        {
            Sfx.Play(Sfx.Lib?.hit, 0.2f); // engellendi
            return;
        }

        health -= amount;
        Damaged?.Invoke(this, amount, colorBonus);
        flashTimer = FlashTime;
        sprite.color = Color.white;
        // Bekçi ve final boss geri itilmez
        if (CanBeKnockedBack)
        {
            knockbackVelocity = hitDirection.normalized * KnockbackSpeed;
            knockbackTimer = KnockbackTime;
        }

        if (health <= 0f && !SurviveLethalHit()) Die();
        else Sfx.PlayVaried(Sfx.Lib?.hit, 0.5f);
    }

    // Pompalı gibi silahların güçlü itmesi: normal itmenin scale katı, biraz daha uzun sürer
    public void Knock(Vector2 direction, float scale)
    {
        if (!CanBeKnockedBack || health <= 0f || direction.sqrMagnitude < 0.0001f) return;
        knockbackVelocity = direction.normalized * KnockbackSpeed * scale;
        knockbackTimer = KnockbackTime * Mathf.Sqrt(scale);
    }

    // Buz Tüfeği: kısa süre yavaşlatır (factor 0,5: yarı hız)
    public void ApplySlow(float factor, float duration)
    {
        slowFactor = Mathf.Min(slowTimer > 0f ? slowFactor : 1f, factor);
        slowTimer = Mathf.Max(slowTimer, duration);
    }

    // Renk Kalkancısı çağırır: bir vuruşu emen kalkan
    public void GiveShield(Color color)
    {
        if (!alive || IsGuardian) return;
        SetShield(1);
        if (shieldRing != null)
        {
            color.a = 0.85f;
            shieldRing.color = color;
        }
    }

    private void SetShield(int charges)
    {
        shieldCharges = charges;
        if (charges > 0 && shieldRing == null) shieldRing = MakeRing("ShieldRing", 1.6f, 6);
        if (shieldRing != null) shieldRing.gameObject.SetActive(charges > 0);
    }

    private void RefreshGuardianRing()
    {
        if (IsGuardian && guardianRing == null) guardianRing = MakeRing("GuardianRing", 1.5f, 4);
        if (guardianRing == null) return;
        guardianRing.gameObject.SetActive(IsGuardian);
        Color c = ColorType.ToColor();
        c.a = 0.8f;
        guardianRing.color = c;
    }

    private SpriteRenderer MakeRing(string name, float size, int order)
    {
        if (RingSprite == null) return null;
        var go = new GameObject(name);
        go.transform.SetParent(transform, false);
        go.transform.localScale = Vector3.one * size;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = RingSprite;
        if (RingMaterial != null) sr.sharedMaterial = RingMaterial;
        sr.sortingOrder = order;
        return sr;
    }

    // Bukalemun rengini değiştirir. Düşürdüğü orb ölüm anındaki renktedir.
    protected void SetColorType(EnemyColor color)
    {
        ColorType = color;
        sprite.color = color.ToColor();
        RefreshGuardianRing();
    }

    // Işınlanan: başka yere geçer
    protected void Teleport(Vector2 position)
    {
        transform.position = position;
        body.position = position;
        body.linearVelocity = Vector2.zero;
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

        if (slowTimer > 0f)
        {
            slowTimer -= Time.deltaTime;
            if (slowTimer <= 0f && flashTimer <= 0f) sprite.color = ColorType.ToColor();
        }

        if (flashTimer > 0f)
        {
            flashTimer -= Time.deltaTime;
            if (flashTimer <= 0f) sprite.color = RestColor();
        }

        if (guardianRing != null && IsGuardian)
            guardianRing.transform.localScale = Vector3.one * (1.5f + 0.08f * Mathf.Sin(Time.time * 5f));
        OnUpdate();
    }

    // Yavaşlayan düşman hafif buz mavisine çalar
    protected Color RestColor()
    {
        Color c = ColorType.ToColor();
        return slowTimer > 0f ? Color.Lerp(c, new Color(0.75f, 0.9f, 1f), 0.45f) : c;
    }

    // Tipe özel her kare işi (görsel)
    protected virtual void OnUpdate() { }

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
            lastCommand = Vector2.zero;
            lastPos = body.position;
            return;
        }

        // Geçen karede istenen yolun üçte birini bile gidemediyse takılmıştır
        float expected = lastCommand.magnitude * Time.fixedDeltaTime;
        float moved = (body.position - lastPos).magnitude;
        if (expected > 0.005f && moved < expected * 0.35f) stuckTimer += Time.fixedDeltaTime;
        else stuckTimer = 0f;
        if (stuckTimer > StuckTime) { flowTimer = FlowTime; stuckTimer = 0f; }
        if (flowTimer > 0f) flowTimer -= Time.fixedDeltaTime;
        lastPos = body.position;

        Move();
        lastCommand = body.linearVelocity;
    }

    protected abstract void Move();

    // Belirme: saydamdan opağa, küçükten normal boya
    private void ApplyEmerge()
    {
        float k = emergeTimer > 0f ? 1f - emergeTimer / EmergeTime : 1f;
        Color c = ColorType.ToColor();
        c.a = k;
        sprite.color = c;
        transform.localScale = BaseSize * Mathf.Lerp(0.5f, 1f, k);
    }

    // Hitbox'ı aç/kapa (Işınlanan kaybolurken vurulmaz)
    protected void SetVulnerable(bool on) => hitbox.enabled = on;

    protected void Die()
    {
        if (!alive) return;
        alive = false;
        Sfx.PlayVaried(Sfx.Lib?.enemyDeath, IsGuardian ? 1f : 0.75f);
        HitStop.Freeze(IsGuardian ? 0.12f : 0.045f, ignoreGap: IsGuardian);
        if (IsGuardian) CameraShake.Shake(0.35f, 0.3f);
        OnDeath();
        Died?.Invoke(this);
        release(this);
    }
}
