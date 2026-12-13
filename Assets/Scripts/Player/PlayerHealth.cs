using System;
using UnityEngine;

// Oyuncunun canı (GDD 5): 3 kalp, hasar sonrası 0,8 sn dokunulmazlık ve yanıp sönme.
// Kalkan (GDD 5, 7.3): bir vuruşu tamamen emer ve kırılır, her raund başında yenilenir.
public class PlayerHealth : MonoBehaviour, IDamageable
{
    [SerializeField] private int maxHearts = 3;
    [SerializeField] private float invulnerableTime = 0.8f;
    [SerializeField] private float blinkInterval = 0.1f;
    [SerializeField] private Sprite ringSprite; // kalkan halkası
    [SerializeField] private Material ringMaterial;

    public int Hearts { get; private set; }
    public int MaxHearts => maxHearts;
    public int Shields { get; private set; }
    public int MaxShields => shieldLevel >= 3 ? 2 : shieldLevel >= 1 ? 1 : 0;
    // Kalkan sayısı değişince (HUD için)
    public event Action ShieldsChanged;

    // Kalp sayısı ya da en fazla kalp değişince (kalp barı için).
    public event Action HealthChanged;
    public bool IsDead => dead;

    // Çıkış kapısına çekilirken hasar almaz, kontrol edilemez.
    public bool IsEscaping { get; private set; }

    // Final boss yenildikten sonra ortalıkta kalan mermi ya da mayın vurmasın.
    public bool Invulnerable { get; set; }

    // Can sıfırlanınca bir kez haber verir. Turu RunTracker bitirir.
    public event Action Died;

    // Hasar alınca (kombo sıfırlanır).
    public event Action Hurt;

    private SpriteRenderer[] sprites;
    private Behaviour[] controls; // ölünce kapatılacak bileşenler
    private Rigidbody2D body;
    private PlayerController mover;
    private float invulnerableTimer;
    private bool dead;
    private int enemyLayer;
    private int shieldLevel;
    private float shieldRegenTime = 15f;
    private float regenTimer;
    private SpriteRenderer shieldRing;
    private float breakTimer; // kırılma efekti

    private void Awake()
    {
        Hearts = maxHearts;
        sprites = GetComponentsInChildren<SpriteRenderer>();
        controls = new Behaviour[] { GetComponent<PlayerController>(), GetComponent<WeaponController>() };
        body = GetComponent<Rigidbody2D>();
        mover = GetComponent<PlayerController>();
        enemyLayer = LayerMask.NameToLayer("Enemy");
    }

    private void Start()
    {
        if (RoundManager.Current != null) RoundManager.Current.RoundStarted += RefillShields;
    }

    private void OnDestroy()
    {
        if (RoundManager.Current != null) RoundManager.Current.RoundStarted -= RefillShields;
    }

    // Kalkan seviyesi (PlayerLoadout verir). Odada kalkan gösterilmez.
    public void SetShieldLevel(int level, float regenTime)
    {
        shieldLevel = level;
        shieldRegenTime = regenTime;
        // Arenada ve boss savaşında kalkan dolu başlar, odada gösterilmez
        if (RoundManager.Current != null || BossArena.Current != null) RefillShields();
        else SetShields(0);
    }

    // Her raund başında kalkan dolar (GDD 9.2)
    public void RefillShields()
    {
        regenTimer = 0f;
        SetShields(MaxShields);
    }

    private void SetShields(int n)
    {
        Shields = n;
        if (shieldRing == null && ringSprite != null && n > 0)
        {
            var go = new GameObject("ShieldRing");
            go.transform.SetParent(transform, false);
            go.transform.localScale = Vector3.one * 1.9f;
            shieldRing = go.AddComponent<SpriteRenderer>();
            shieldRing.sprite = ringSprite;
            if (ringMaterial != null) shieldRing.sharedMaterial = ringMaterial;
            shieldRing.sortingOrder = 11;
        }
        if (shieldRing != null)
        {
            shieldRing.enabled = n > 0 || breakTimer > 0f;
            shieldRing.color = new Color(0.75f, 0.9f, 1f, n >= 2 ? 0.85f : 0.5f);
        }
        ShieldsChanged?.Invoke();
    }

    private void UpdateShield()
    {
        // Seviye 2+: kırılan kalkan 15 sn sonra yenilenir
        if (shieldLevel >= 2 && Shields < MaxShields && !dead)
        {
            regenTimer += Time.deltaTime;
            if (regenTimer >= shieldRegenTime)
            {
                regenTimer = 0f;
                SetShields(Shields + 1);
            }
        }

        if (shieldRing == null) return;
        if (breakTimer > 0f)
        {
            // Kırılma: halka büyüyüp söner
            breakTimer -= Time.deltaTime;
            float k = 1f - Mathf.Clamp01(breakTimer / 0.25f);
            shieldRing.transform.localScale = Vector3.one * Mathf.Lerp(1.9f, 3.2f, k);
            shieldRing.color = new Color(1f, 1f, 1f, 1f - k);
            if (breakTimer <= 0f) SetShields(Shields);
            return;
        }
        shieldRing.transform.localScale = Vector3.one * (1.9f + 0.06f * Mathf.Sin(Time.time * 4f));
    }

    private void Update()
    {
        UpdateShield();
        if (invulnerableTimer <= 0f) return;

        invulnerableTimer -= Time.deltaTime;
        bool visible = invulnerableTimer <= 0f || Mathf.FloorToInt(invulnerableTimer / blinkInterval) % 2 == 0;
        SetVisible(visible);
    }

    // Düşmana değdiği sürece hasar dener. Dokunulmazlık bitince tekrar hasar alır.
    private void OnCollisionStay2D(Collision2D collision)
    {
        if (collision.gameObject.layer != enemyLayer) return;
        if (collision.gameObject.TryGetComponent(out Enemy enemy) && enemy.Data.contactDamage > 0)
            TakeDamage(enemy.Data.contactDamage, Vector2.zero);
    }

    // Can yükseltmesi (GDD 7.3). Tur başında çağrılır, can doldurulur.
    public void SetMaxHearts(int hearts)
    {
        maxHearts = hearts;
        Hearts = hearts;
        HealthChanged?.Invoke();
    }

    public void TakeDamage(float amount, Vector2 hitDirection)
    {
        if (dead || IsEscaping || Invulnerable || invulnerableTimer > 0f) return;
        if (mover != null && mover.IsDashing) return; // atılırken hasar alınmaz (GDD 5)

        // Kalkan vuruşu emer ve kırılır, dokunulmazlık başlar
        if (Shields > 0)
        {
            regenTimer = 0f;
            breakTimer = 0.25f;
            SetShields(Shields - 1);
            if (shieldRing != null) shieldRing.enabled = true;
            invulnerableTimer = invulnerableTime;
            CameraShake.Shake(0.15f, 0.12f);
            Sfx.Play(Sfx.Lib?.hit, 0.8f);
            return;
        }

        Hearts = Mathf.Max(0, Hearts - Mathf.CeilToInt(amount));
        HealthChanged?.Invoke();
        Hurt?.Invoke();
        CameraShake.Shake(0.25f, 0.2f);
        HitStop.Freeze(0.08f, ignoreGap: true);
        if (Hearts == 0)
        {
            Die();
            return;
        }
        invulnerableTimer = invulnerableTime;
        Sfx.Play(Sfx.Lib?.playerHurt);
    }

    // RunTracker çağırır (GDD 9.3).
    public void BeginEscape()
    {
        IsEscaping = true;
        foreach (var c in controls) c.enabled = false;
        body.linearVelocity = Vector2.zero;
        body.simulated = false; // kapıya çekilirken fizik itmesin
        invulnerableTimer = 0f;
        SetVisible(true);
    }

    private void Die()
    {
        dead = true;
        foreach (var c in controls) c.enabled = false;
        body.linearVelocity = Vector2.zero;
        SetVisible(false);
        Sfx.Play(Sfx.Lib?.playerDeath);
        CameraShake.Shake(0.4f, 0.35f);
        Died?.Invoke();
    }

    private void SetVisible(bool visible)
    {
        foreach (var s in sprites) s.enabled = visible;
    }
}
