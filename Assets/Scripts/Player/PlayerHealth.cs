using System;
using UnityEngine;

// Oyuncunun canı (GDD 5): 100 can (Can gelişimi +20/seviye), hasar sonrası 0,8 sn dokunulmazlık ve yanıp sönme.
// Hasar türe göre: küçük düşman teması 5, temas 10, mermi 8, mayın 15, patlama 20, boss teması 15.
// Düşmana değince geri itilir. Dalga sonunda canın %20'si dolar.
// Kalkan (GDD 5, 7.3): bir vuruşu tamamen emer ve kırılır, her raund başında yenilenir.
public class PlayerHealth : MonoBehaviour, IDamageable
{
    [SerializeField] private int maxHealth = 100;

    // Hasar değerleri (can puanı). IDamageable ile gelen hasar (mermiler) "birim" sayılır: 1 birim = BulletHp.
    public const int ContactHp = 15, SmallContactHp = 8, BulletHp = 10, MineHp = 18, ExplosionHp = 24, BossContactHp = 40, AcidHp = 12; // boss ışını
    public const float WaveHeal = 0f; // 0.67: dalga sonunda can dolması kaldırıldı (0,2 → 0)
    const float ContactPush = 7f;
    [SerializeField] private float invulnerableTime = 0.8f;
    [SerializeField] private float blinkInterval = 0.1f;
    [SerializeField] private Sprite ringSprite; // kalkan halkası
    [SerializeField] private Material ringMaterial;
    // Kalkan baloncuğu çizimi (0.31): bekleme 2, darbe 1, kırılma 3. Yoksa eski halka kullanılır.
    [SerializeField] private Sprite[] shieldFrames;
    const float ShieldCenterY = 5f / 16f; // gövdenin ortası (pivot ayakta; çizim 16x24)

    // Can gelişimi seviyesine göre en fazla can (GDD 5, 7.3)
    public static int MaxHealthFor(UpgradeData u, int level) => u.baseHealth + u.healthPerLevel * level;

    public int Health { get; private set; }
    public int MaxHealth => maxHealth;
    public float HealthRatio => maxHealth > 0 ? (float)Health / maxHealth : 0f;
    public int Shields { get; private set; }
    public int MaxShields => shieldLevel >= 3 ? 2 : shieldLevel >= 1 ? 1 : 0;
    // Kalkan sayısı değişince (HUD için)
    public event Action ShieldsChanged;

    // Can ya da en fazla can değişince (can barı için).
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
    // İyileşince (HUD yeşil parlaması)
    public event Action<int> Healed;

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
    // Hasar tepkisi (GDD 13.1): gövde beyaz-kırmızı yanar, esner ve titrer; ekran bozulur
    const float HitFxTime = 0.16f;
    private SpriteRenderer bodySprite, hitVisual;
    private float hitFxTimer, hitFxStrength;
    private Vector2 hitFxDir;
    private float breakTimer; // kırılma efekti

    private void Awake()
    {
        Health = maxHealth;
        sprites = GetComponentsInChildren<SpriteRenderer>();
        bodySprite = GetComponent<SpriteRenderer>();
        controls = new Behaviour[] { GetComponent<PlayerController>(), GetComponent<WeaponController>() };
        body = GetComponent<Rigidbody2D>();
        mover = GetComponent<PlayerController>();
        enemyLayer = LayerMask.NameToLayer("Enemy");
    }

    private void Start()
    {
        if (RoundManager.Current != null)
        {
            RoundManager.Current.WaveCleared += OnWaveCleared; // kalkan sadece dalga sonunda dolar (her raundda değil)
        }
    }

    private void OnDestroy()
    {
        if (RoundManager.Current != null)
        {
            RoundManager.Current.WaveCleared -= OnWaveCleared;
        }
    }

    private void OnWaveCleared()
    {
        // 0.67: dalga sonunda can dolması ve kalkan yenilenmesi kaldırıldı
    }

    // Can paketi ve dalga sonu (GDD 5). En fazla canı geçmez.
    public void Heal(int amount)
    {
        if (dead || amount <= 0 || Health >= maxHealth) return;
        Health = Mathf.Min(maxHealth, Health + amount);
        HealthChanged?.Invoke();
        Healed?.Invoke(amount);
    }

    // Kalkan paketi: bir kalkan ekler (kalkan gelişimi olmasa da en az 1)
    public void AddShield()
    {
        if (dead) return;
        int cap = Mathf.Max(1, MaxShields);
        if (Shields < cap) SetShields(Shields + 1);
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

    private bool HasBubble => shieldFrames != null && shieldFrames.Length >= 6;

    private void SetShields(int n)
    {
        Shields = n;
        if (shieldRing == null && ringSprite != null && n > 0)
        {
            var go = new GameObject("ShieldRing");
            go.transform.SetParent(transform, false);
            go.transform.localPosition = new Vector3(0f, ShieldCenterY, 0f);
            go.transform.localScale = Vector3.one * (HasBubble ? 1f : 1.9f);
            shieldRing = go.AddComponent<SpriteRenderer>();
            shieldRing.sprite = HasBubble ? shieldFrames[0] : ringSprite;
            if (ringMaterial != null) shieldRing.sharedMaterial = ringMaterial;
            shieldRing.sortingOrder = 11;
        }
        if (shieldRing != null)
        {
            shieldRing.enabled = n > 0 || breakTimer > 0f;
            shieldRing.color = HasBubble ? new Color(0.8f, 0.92f, 1f, n >= 2 ? 0.9f : 0.6f) : new Color(0.75f, 0.9f, 1f, n >= 2 ? 0.85f : 0.5f);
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
        if (HasBubble)
        {
            // Baloncuk: beklerken iki kare parıltı; kırılırken parçalanma kareleri
            if (breakTimer > 0f)
            {
                breakTimer -= Time.deltaTime;
                float kb = 1f - Mathf.Clamp01(breakTimer / 0.25f);
                shieldRing.sprite = shieldFrames[Mathf.Min(shieldFrames.Length - 1, 3 + Mathf.FloorToInt(kb * 3f))];
                shieldRing.color = new Color(1f, 1f, 1f, 1f - kb * 0.5f);
                if (breakTimer <= 0f) SetShields(Shields);
                return;
            }
            shieldRing.sprite = shieldFrames[Mathf.FloorToInt(Time.time / 0.3f) % 2];
            return;
        }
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
        if (!collision.gameObject.TryGetComponent(out Enemy enemy) || enemy.Data.contactDamage <= 0) return;
        if (invulnerableTimer > 0f) return;
        // Küçük düşmanlar (Sürü, yavru) daha az acıtır. Değince geri itilir, içinde kalıp art arda yemezsin.
        bool small = enemy.transform.localScale.x < 0.75f;
        Vector2 away = (Vector2)transform.position - (Vector2)collision.transform.position;
        TakeHit(enemy.Data.contactDamage * (small ? SmallContactHp : ContactHp), away);
        enemy.OnHitPlayer(); // vur-kaç: değen düşman geri çekilir
    }

    // Can yükseltmesi (GDD 7.3). Tur başında çağrılır, can doldurulur.
    public void SetMaxHealth(int hp)
    {
        maxHealth = hp;
        Health = hp;
        HealthChanged?.Invoke();
    }

    // Mermiler (IDamageable): 1 birim = BulletHp can
    public void TakeDamage(float amount, Vector2 hitDirection) => TakeHit(Mathf.CeilToInt(amount * BulletHp), hitDirection);

    // Can puanı cinsinden hasar
    public void TakeHit(int hp, Vector2 hitDirection)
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
            StartHitFx(0.3f, hitDirection);
            return;
        }

        Health = Mathf.Max(0, Health - hp);
        HealthChanged?.Invoke();
        if (mover != null && hitDirection.sqrMagnitude > 0.0001f) mover.Recoil(hitDirection.normalized * ContactPush);
        Hurt?.Invoke();
        float strength = Mathf.Clamp01(hp / 30f) * 0.7f + 0.3f; // 8 can ~0,4; 24+ can ~1
        StartHitFx(strength, hitDirection);
        CameraShake.Shake(Mathf.Lerp(0.2f, 0.4f, strength), Mathf.Lerp(0.15f, 0.3f, strength));
        HitStop.Freeze(0.08f, ignoreGap: true);
        if (Health == 0)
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
        invulnerableTimer = 0f;
        hitFxTimer = 0f;
        if (hitVisual != null) hitVisual.enabled = false;
        foreach (var c in controls) c.enabled = false;
        body.linearVelocity = Vector2.zero;
        SetVisible(false);
        if (TryGetComponent(out PlayerSprite ps) && ps.HasDeathAnim) ps.PlayDeath();
        Sfx.Play(Sfx.Lib?.playerDeath);
        if (AudioManager.Instance != null) AudioManager.Instance.FadeMusic(0.25f); // müzik geri çekilir
        CameraShake.Shake(0.4f, 0.35f);
        Died?.Invoke();
    }

    private void StartHitFx(float strength, Vector2 dir)
    {
        hitFxTimer = HitFxTime;
        hitFxStrength = strength;
        hitFxDir = dir.sqrMagnitude > 0.0001f ? dir.normalized : Vector2.up;
        CrtEffect.Glitch(strength);
        if (hitVisual == null && bodySprite != null)
        {
            // Fiziği etkilememek için gövdenin bir kopyası titrer (asıl sprite o sırada gizlenir)
            var go = new GameObject("HitVisual");
            go.transform.SetParent(transform, false);
            hitVisual = go.AddComponent<SpriteRenderer>();
            hitVisual.sharedMaterial = bodySprite.sharedMaterial;
            hitVisual.sortingLayerID = bodySprite.sortingLayerID;
            hitVisual.sortingOrder = bodySprite.sortingOrder;
        }
    }

    private void LateUpdate()
    {
        if (hitVisual == null) return;
        if (hitFxTimer <= 0f)
        {
            if (hitVisual.enabled)
            {
                hitVisual.enabled = false;
                if (!dead) bodySprite.enabled = true;
            }
            return;
        }
        hitFxTimer -= Time.unscaledDeltaTime;
        float t = 1f - Mathf.Clamp01(hitFxTimer / HitFxTime);
        bool visible = bodySprite.enabled; // Update yanıp sönmeyi bu karede ayarladı
        hitVisual.sprite = bodySprite.sprite;
        hitVisual.flipX = bodySprite.flipX;
        hitVisual.enabled = !dead && visible;
        bodySprite.enabled = false;
        // İlk yarı beyaz, sonra kırmızı, sonra normale döner
        hitVisual.color = t < 0.35f ? Color.white : Color.Lerp(new Color(1f, 0.25f, 0.3f), bodySprite.color, (t - 0.35f) / 0.65f);
        // Vuruş yönünde basılıp geri esner, birkaç piksel titrer
        float squash = Mathf.Sin(t * Mathf.PI) * 0.35f * hitFxStrength;
        bool horizontal = Mathf.Abs(hitFxDir.x) > Mathf.Abs(hitFxDir.y);
        hitVisual.transform.localScale = horizontal ? new Vector3(1f - squash, 1f + squash * 0.6f, 1f) : new Vector3(1f + squash * 0.6f, 1f - squash, 1f);
        float jitter = (1f - t) * 0.12f * hitFxStrength;
        hitVisual.transform.localPosition = new Vector3(UnityEngine.Random.Range(-jitter, jitter), UnityEngine.Random.Range(-jitter, jitter), 0f);
    }

    private void SetVisible(bool visible)
    {
        foreach (var s in sprites) s.enabled = visible;
    }
}
