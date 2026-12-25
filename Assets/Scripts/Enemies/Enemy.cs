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
    const float KnockbackTime = 0.12f;
    const float KnockbackSpeed = 15f; // vuruş hissi: düşman belirgin geri savrulur

    // Yapay zeka (GDD 8.2): kuşatma, saldırı sırası, vur-kaç, mermiden kaçma
    const int MaxAttackers = 3;          // aynı anda saldırıya geçen yakın dövüşçü
    const float RingRadius = 3.5f;       // bekleyenler oyuncunun bu kadar uzağında dolanır
    const float AttackTime = 1.6f, RetreatTime = 0.55f;
    const float FarDistance = 10f;       // bundan uzaktaysa doğrudan gelir
    const float SeparationRadius = 1.5f;
    const float DodgeChance = 0.5f, DodgeTime = 0.22f, DodgeCooldown = 1.3f, DodgeSpeed = 2.2f;
    static int attackers;
    enum Tactic { Approach, Circle, Attack, Retreat }
    const float StuckTime = 0.2f, FlowTime = 0.8f;
    // Yarıktan çıkan düşman bu sürede belirir: hareket etmez, vurulmaz, çarpmaz.
    const float EmergeTime = 0.4f;
    // Bekçi: 2 kat boy (GDD 8.1)
    public const float GuardianScale = 2f;

    // Bir düşman öldüğünde haber verir (orb düşürme için kullanılacak).
    public static event Action<Enemy> Died;

    // Şu anki vuruş temel silahtan mı (Bullet.ApplyHit ayarlar; boss'lar temel silahtan tam hasar alır)
    public static bool BaseWeaponHit;
    // Vuran silah itmiyorsa (knockback 0, Alev) mermi isabetten hemen önce açar
    public static bool NoKnockback;

    // Şu anki vuruşu yapan silah, atış kimliği ve delme sırası (Bullet.ApplyHit ayarlar, WeaponFx okur)
    public struct HitInfo { public WeaponData weapon; public int shot; public int pierce; }
    public static HitInfo HitContext;

    // Bu düşmana en son vuran silah (ölüm efekti için). Spawn'da sıfırlanır.
    public WeaponData LastHitWeapon { get; private set; }
    public Vector2 LastHitDirection { get; private set; }
    public int LastHitShot { get; private set; }
    public int LastHitPierce { get; private set; }
    // Son vuruş kendi rengindeki renkli silahtan mı geldi (renk serisi, GDD 0.48)
    public bool LastHitMatched { get; private set; }

    // Hasar gerçekten işlediğinde (kalkan emdiyse ya da engellendiyse değil)
    public static event Action<Enemy> Hit;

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
    // 0.67 kalkan çizimleri (E paketi). ArenaFx verir; boşsa eski halka/çizgi çizilir.
    public static Sprite[] ShielderIdle, ShielderHit, ShielderBreak; // Kalkanlı'nın kalkanı (24x8, kavis yukarı bakar)
    public static Sprite[] WardenAuraFrames;                          // Renk Kalkancısı alanı (64x64, döner)
    public static Sprite[] BubbleIdle, BubblePop;                     // Renk Kalkancısı'nın verdiği kalkan (32x32)
    protected static Sprite Frame(Sprite[] frames, float fps, float t) => frames[Mathf.FloorToInt(t * fps) % frames.Length];
    private static bool Has(Sprite[] f) => f != null && f.Length > 0;
    private float bubblePop = -1f; // >= 0: kalkan baloncuğu patlıyor (geçen süre)

    private static int wallMask;
    private float preferredSide; // engele tam karşıdan çarpınca döneceği yan
    private Collider2D hitbox;
    private Vector3 baseScale;
    private float emergeTimer;

    public EnemyColor ColorType { get; private set; }
    public EnemyData Data => data;
    public bool IsGuardian { get; private set; }
    // Güçlü tür (GDD 0.44): beyaz işaretli, daha fazla canı ve tipine göre fazladan bir özelliği var
    public bool IsElite { get; private set; }
    public float HealthRatio => maxHealth > 0f ? Mathf.Clamp01(health / maxHealth) : 0f;
    public float MaxHealth => maxHealth; // 0.69: Sniper'ın can oranlı ek hasarı için
    public bool IsAlive => alive;
    public int SpawnSerial { get; private set; } // havuzdan her çıkışta artar (Bumerang: aynı düşman mı)
    public bool HasShield => shieldCharges > 0;
    public Transform Target => target;
    // Nişan noktası ve ateş anı (EnemyGun namluyu buna çevirir ve geri teptirir; 0.33)
    public virtual Vector2 AimPoint => target != null ? (Vector2)target.position : (Vector2)transform.position + Vector2.right;
    public event Action Fired;
    protected void NotifyFired() => Fired?.Invoke();
    // Çizim (EnemySprite) için: özel hareketin ilerlemesi 0-1 (ateş, şişme, atılma); o sırada değilse -1
    public virtual float ActionProgress => -1f;

    protected Rigidbody2D body;
    protected Transform target;
    protected SpriteRenderer sprite;
    public SpriteRenderer BodySprite => sprite; // Alev erime efekti
    // Çizim (yeni hareketler): son vurulma anı ve saldırı hazırlığı ilerlemesi (0-1, yoksa -1)
    public float HitTime { get; private set; } = -10f;
    public virtual float WarnProgress => bigWarn;
    // Halka (Çağıran Bekçisi, GDD 9.4): yavru merkezin etrafında döner, merkez ölünce serbest kalır
    private Enemy orbitCenter;
    private Vector2 lanePush; // bu karede eklenen hız şeridi itişi
    private float orbitAngle, orbitRadius;
    const float OrbitSpin = 70f;
    public void SetOrbit(Enemy center, float angleDeg, float radius)
    {
        orbitCenter = center;
        orbitAngle = angleDeg;
        orbitRadius = radius;
        lane = false;
    }
    // Koşucu Bekçisi: yavru merkezin yanında sabit bir aralıkta gider (hücum düzeni)
    private bool lane;
    private Vector2 laneOffset;
    const float LaneSpeed = 17f;
    public void SetLane(Enemy center, Vector2 offset)
    {
        orbitCenter = center;
        laneOffset = offset;
        lane = true;
    }
    public bool InOrbitOf(Enemy center) => orbitCenter == center && !lane;
    public void LeaveFormation()
    {
        orbitCenter = null;
        lane = false;
    }
    // Çağıran Bekçisi: yavru fırlatılır, süre bitince ya da duvarda serbest kalır
    private Vector2 flingVelocity;
    private float flingTimer;
    public void Fling(Vector2 velocity, float time)
    {
        LeaveFormation();
        flingVelocity = velocity;
        flingTimer = time;
    }

    // ---------- Bekçinin büyük hareketi (GDD 8.1) ----------
    // Uyarı, hareket, sonra açık kalma: durur ve iki kat hasar alır. Aynı anda tek Bekçi yapar.
    const float BigFirst = 2.5f, BigEvery = 4.5f, BigRange = 11f, OpenTime = 2f, OpenDamage = 2f;
    private static Enemy bigMover;
    private float bigTimer, openTimer;
    protected bool BigRunning { get; private set; }
    protected bool IsOpen => openTimer > 0f;
    protected const float OpenFor = OpenTime;
    protected float bigWarn = -1f;          // uyarı ilerlemesi (EnemySprite yanıp söndürür)
    protected Vector2 bigVelocity;          // hareket sürerken hız
    protected static readonly WaitForFixedUpdate Step = new WaitForFixedUpdate();
    private readonly SpriteRenderer[] dizzy = new SpriteRenderer[3];

    protected virtual bool HasBigMove => false;
    protected virtual bool CanStartBig => true;
    protected virtual bool BigOpens => true;  // hareketin sonunda açık kalır mı
    protected virtual System.Collections.IEnumerator BigMove() { yield break; }
    protected virtual void OnBigEnd() { }     // çizgileri, kopyaları temizler; yarıda kesilince de çağrılır

    private bool TryStartBig()
    {
        if (!IsGuardian || !HasBigMove) return false;
        bigTimer -= Time.fixedDeltaTime;
        if (bigTimer > 0f || !CanStartBig) return false;
        if (((Vector2)target.position - body.position).sqrMagnitude > BigRange * BigRange) return false;
        if (bigMover != null && bigMover != this && bigMover.IsAlive && bigMover.BigRunning) return false;
        bigMover = this;
        BigRunning = true;
        bigVelocity = Vector2.zero;
        StartCoroutine(RunBig());
        return true;
    }

    private System.Collections.IEnumerator RunBig()
    {
        yield return BigMove();
        EndBig(BigOpens);
    }

    protected void EndBig(bool open)
    {
        if (BigRunning)
        {
            BigRunning = false;
            StopAllCoroutines();
            OnBigEnd();
        }
        if (bigMover == this) bigMover = null;
        bigWarn = -1f;
        bigVelocity = Vector2.zero;
        bigTimer = BigEvery;
        if (open && alive) OpenUp(OpenTime);
    }

    // Açık kalma (boss'lar da kullanır): durur, iki kat hasar alır
    protected void OpenUp(float time)
    {
        openTimer = time;
        ShowDizzy(true);
    }

    protected void CloseUp()
    {
        openTimer = 0f;
        ShowDizzy(false);
    }

    // Geri dönen bomba: hasar alır, hareketi yarıda kalır ve sersemler
    public void Stagger(float damage, Vector2 direction)
    {
        TakeDamage(damage, direction);
        if (alive) EndBig(true);
    }

    // Açıkken başının üstünde dönen üç küçük ışık
    private void ShowDizzy(bool on)
    {
        for (int i = 0; i < dizzy.Length; i++)
        {
            if (dizzy[i] == null)
            {
                if (!on || ArenaFx.Instance == null) continue;
                dizzy[i] = ArenaFx.Instance.MakeLine(Color.white, 0.12f, 13);
                dizzy[i].transform.SetParent(transform, false);
                dizzy[i].transform.localScale = Vector3.one * (0.24f / transform.localScale.x);
            }
            dizzy[i].gameObject.SetActive(on);
        }
    }

    protected virtual float DizzyHeight => 0.75f * BodyScale + 0.7f;

    private void UpdateOpen()
    {
        if (openTimer <= 0f) return;
        openTimer -= Time.deltaTime;
        if (openTimer <= 0f)
        {
            ShowDizzy(false);
            sprite.color = RestColor();
            return;
        }
        for (int i = 0; i < dizzy.Length; i++)
        {
            if (dizzy[i] == null) continue;
            float a = Time.time * 5f + i * Mathf.PI * 2f / 3f;
            dizzy[i].transform.position = transform.position + new Vector3(Mathf.Cos(a) * 0.9f, DizzyHeight + Mathf.Sin(a) * 0.25f);
        }
        if (flashTimer <= 0f) sprite.color = RestColor();
    }

    // Özel hareket çizimi (lunge, block, shift, cast, drop): kısa süre gösterilir
    private float specialUntil;
    public bool SpecialPose => Time.time < specialUntil;
    protected void SpecialFor(float time) => specialUntil = Mathf.Max(specialUntil, Time.time + time);
    private Action<Enemy> release;
    private float health;
    private float maxHealth;
    private float flashTimer;
    private float knockbackTimer;
    // Takılma: istenen hızın çok altında kalırsa bir süre yol haritasıyla (FlowField) yürür
    private Vector2 lastPos, lastCommand;
    private float stuckTimer, flowTimer;
    private Tactic tactic;
    private float tacticTimer, slotAngle, circleDir, dodgeTimer, dodgeCooldown, dodgeCheck;
    private bool hasToken;
    private Vector2 dodgeDir;
    private Vector2 knockbackVelocity;
    private bool alive;

    // Kalkan (Renk Kalkancısı verir): bir vuruşu tamamen emer
    private int shieldCharges;
    private SpriteRenderer shieldRing;
    // Bekçi halkası
    private SpriteRenderer guardianRing;
    // 0.68: güçlü tür işareti: halka (eliteRing) yerine gövde arkasında ×1,15 beyaz nabızlı kopya (T2)
    private SpriteRenderer eliteGlow;
    // Yavaşlatma (Buz Tüfeği)
    private float slowTimer;
    private float slowFactor = 1f;
    public float BodyScale { get; private set; } = 1f;

    protected virtual void Awake()
    {
        body = GetComponent<Rigidbody2D>();
        sprite = GetComponent<SpriteRenderer>();
        hitbox = GetComponent<Collider2D>();
        baseScale = transform.localScale;
        // Gövdenin eski 16 piksellik düşmana göre büyüklüğü (0.31: düşmanlar 24 ve 32 piksel); halkalar buna göre büyür
        BodyScale = hitbox is CircleCollider2D cc ? cc.radius / 0.45f : 1f;
        if (wallMask == 0) wallMask = LayerMask.GetMask("Wall", "Pit"); // yön bulma çukuru da engel sayar
        preferredSide = UnityEngine.Random.value < 0.5f ? 1f : -1f;
    }

    private void OnEnable() => Active.Add(this);
    private void OnDisable() { Active.Remove(this); ReleaseToken(); if (bigMover == this) bigMover = null; if (BigRunning) { BigRunning = false; OnBigEnd(); } }

    // Raundlarla güçlenme (GDD 9.2) ve yavaşlatma: hareket ve atılma hızı bununla çarpılır.
    private float roundSpeed = 1f;
    public bool IsSlowed => slowTimer > 0f; // Buz Tüfeği öldürme efekti
    protected float SpeedMultiplier => roundSpeed * (slowTimer > 0f ? slowFactor : 1f);

    // Boy: Bekçi 2 kat (tipler kendi ölçek değişikliklerinde bunu kullanır)
    protected Vector3 BaseSize => baseScale * (IsGuardian ? GuardianScale : 1f) * SizeFactor;
    // 0.67: alt sınıf boyu büyütebilir (üst kademe Bekçiden %25 büyük)
    protected virtual float SizeFactor => 1f;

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
    // elite: güçlü tür (Bekçi güçlü tür olmaz)
    public void Spawn(Vector2 position, EnemyColor color, Transform chaseTarget, Action<Enemy> releaseToPool, bool emerge = false,
        float healthMultiplier = 1f, float speedMultiplier = 1f, float guardianHealth = 0f, bool elite = false)
    {
        transform.position = position;
        body.position = position;
        body.linearVelocity = Vector2.zero;
        SpawnSerial++;
        LeaveFormation();
        flingTimer = openTimer = 0f;
        bigTimer = BigFirst;
        bigWarn = -1f;
        BigRunning = false;
        ShowDizzy(false);

        IsGuardian = guardianHealth > 0f;
        IsElite = elite && !IsGuardian;
        ColorType = color;
        LastHitWeapon = null;
        LastHitDirection = Vector2.zero;
        LastHitShot = LastHitPierce = 0;
        LastHitMatched = false;
        sprite.color = color.ToColor();
        target = chaseTarget;
        release = releaseToPool;
        maxHealth = IsGuardian ? guardianHealth : data.maxHealth * healthMultiplier * (IsElite ? data.eliteHealth : 1f);
        health = maxHealth;
        roundSpeed = speedMultiplier;
        slowTimer = 0f;
        flashTimer = 0f;
        knockbackTimer = 0f;
        alive = true;
        ReleaseToken();
        tactic = Tactic.Approach;
        tacticTimer = 0f;
        dodgeTimer = dodgeCooldown = 0f;
        circleDir = UnityEngine.Random.value < 0.5f ? 1f : -1f;
        // Kuşatma: geldiği yönün 40-80° yanındaki bir noktayı hedefler, böylece oyuncunun etrafına dağılırlar
        Vector2 fromPlayer = position - (chaseTarget != null ? (Vector2)chaseTarget.position : position);
        slotAngle = Mathf.Atan2(fromPlayer.y, fromPlayer.x) + UnityEngine.Random.Range(40f, 80f) * Mathf.Deg2Rad * (UnityEngine.Random.value < 0.5f ? 1f : -1f);
        transform.localScale = BaseSize;
        SetShield(0);
        RefreshGuardianRing();
        if (IsElite && eliteGlow == null) eliteGlow = MakeEliteGlow(); // 0.68: halka yerine gövde parlaması (T2)
        if (eliteGlow != null) eliteGlow.gameObject.SetActive(IsElite);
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
    protected void SetHealth(float value) => health = value;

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

        LastHitWeapon = HitContext.weapon;
        LastHitDirection = hitDirection;
        LastHitShot = HitContext.shot;
        LastHitPierce = HitContext.pierce;
        LastHitMatched = colorBonus;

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
        if (IsOpen) amount *= OpenDamage;
        if (amount <= 0f)
        {
            Sfx.Play(Sfx.Lib?.hit, 0.2f); // engellendi
            return;
        }

        health -= amount;
        Damaged?.Invoke(this, amount, colorBonus);
        HitTime = Time.time;
        flashTimer = FlashTime;
        sprite.color = Color.white;
        // Bekçi ve final boss geri itilmez; itmeyen silah (Alev) da itmez
        if (CanBeKnockedBack && !NoKnockback)
        {
            knockbackVelocity = hitDirection.normalized * KnockbackSpeed;
            knockbackTimer = KnockbackTime;
        }
        // Normal itmeden sonra: WeaponFx'in güçlü savurması (Üçlü Atış) ezilmesin
        Hit?.Invoke(this);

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
        bool popped = shieldCharges > 0 && charges <= 0 && alive;
        shieldCharges = charges;
        if (charges > 0 && shieldRing == null)
        {
            shieldRing = MakeRing("ShieldRing", 1.6f, 6);
            // 0.67: çizim varsa ince halka yerine köşe parantezli baloncuk, aynı boyda
            if (shieldRing != null && Has(BubbleIdle))
            {
                float k = RingSprite.bounds.size.x / BubbleIdle[0].bounds.size.x;
                shieldRing.sprite = BubbleIdle[0];
                shieldRing.transform.localScale *= k;
            }
        }
        if (shieldRing == null) return;
        if (popped && Has(BubblePop)) { bubblePop = 0f; return; } // patlama bitince gizlenir
        bubblePop = -1f;
        shieldRing.gameObject.SetActive(charges > 0);
    }

    // 0.67: kalkan baloncuğu canlandırması (bekleme kareleri, kırılınca patlama)
    private void AnimateBubble()
    {
        if (shieldRing == null || !Has(BubbleIdle) || !shieldRing.gameObject.activeSelf) return;
        if (bubblePop >= 0f)
        {
            bubblePop += Time.deltaTime;
            int f = Mathf.FloorToInt(bubblePop / 0.075f);
            if (f >= BubblePop.Length) { bubblePop = -1f; shieldRing.gameObject.SetActive(false); return; }
            shieldRing.sprite = BubblePop[f];
            return;
        }
        shieldRing.sprite = Frame(BubbleIdle, 1f / 0.26f, Time.time);
    }

    private void RefreshGuardianRing()
    {
        // 0.69: kullanıcı kararı: Bekçinin kendi büyük çizimi var, halka kalktı (havuzdan gelen eski halka da kapanır)
        if (guardianRing != null) guardianRing.gameObject.SetActive(false);
    }

    // 0.68: güçlü tür için gövde arkasında ×1,15 boyutunda beyaz, yarı saydam parlama kopyası (T2)
    private SpriteRenderer MakeEliteGlow()
    {
        var go = new GameObject("EliteGlow");
        go.transform.SetParent(transform, false);
        go.transform.localScale = Vector3.one * 1.2f;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = sprite.sprite;
        sr.sharedMaterial = sprite.sharedMaterial;
        sr.sortingLayerID = sprite.sortingLayerID;
        sr.sortingOrder = sprite.sortingOrder - 1;
        sr.color = new Color(1f, 1f, 1f, 0.25f);
        return sr;
    }

    private SpriteRenderer MakeRing(string name, float size, int order)
    {
        if (RingSprite == null) return null;
        var go = new GameObject(name);
        go.transform.SetParent(transform, false);
        go.transform.localScale = Vector3.one * size * BodyScale;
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
        if (eliteGlow != null && IsElite)
        {
            // 0.69: beyaz yarı saydam kopya bulanık/çift görünüyordu → düşmanın kendi renginde, nabızla büyüyüp küçülen hâle
            float k = 0.5f + 0.5f * Mathf.Sin(Time.time * 6f);
            Color c = Color.Lerp(ColorType.ToColor(), Color.white, 0.35f);
            c.a = Mathf.Lerp(0.35f, 0.75f, k);
            eliteGlow.color = c;
            eliteGlow.transform.localScale = Vector3.one * Mathf.Lerp(1.18f, 1.32f, k);
        }
        AnimateBubble();
        UpdateOpen();
        OnUpdate();
    }

    private void LateUpdate()
    {
        // 0.68: güçlü tür parlama kopyası her karede gövde sprite'ı ve yönüyle eşitlenir (T2)
        if (eliteGlow != null && IsElite)
        {
            eliteGlow.sprite = sprite.sprite;
            eliteGlow.flipX = sprite.flipX;
            eliteGlow.flipY = sprite.flipY;
        }
    }

    // Yavaşlayan düşman hafif buz mavisine çalar
    public Color RestColor()
    {
        Color c = ColorType.ToColor();
        // Açık kalan Bekçi soluk ve parlak arasında gidip gelir
        if (IsOpen) c = Color.Lerp(c, Mathf.FloorToInt(Time.time * 8f) % 2 == 0 ? Color.white : new Color(0.3f, 0.3f, 0.36f), 0.35f);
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
            lanePush = Vector2.zero;
            return;
        }

        if (knockbackTimer > 0f)
        {
            knockbackTimer -= Time.fixedDeltaTime;
            body.linearVelocity = knockbackVelocity;
            lanePush = Vector2.zero;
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

        if (orbitCenter != null && orbitCenter.IsAlive)
        {
            orbitAngle += OrbitSpin * Time.fixedDeltaTime;
            float a = orbitAngle * Mathf.Deg2Rad;
            Vector2 slot = lane ? laneOffset : new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * orbitRadius;
            Vector2 goal = (Vector2)orbitCenter.transform.position + slot;
            body.linearVelocity = lane
                ? orbitCenter.body.linearVelocity + Vector2.ClampMagnitude((goal - body.position) * 10f, LaneSpeed)
                : Vector2.ClampMagnitude((goal - body.position) * 8f, 9f);
            lanePush = Vector2.zero;
            lastCommand = Vector2.zero;
            return;
        }
        orbitCenter = null;
        if (flingTimer > 0f)
        {
            flingTimer -= Time.fixedDeltaTime;
            if (Physics2D.CircleCast(body.position, 0.25f, flingVelocity.normalized, 0.3f, wallMask)) flingTimer = 0f;
            body.linearVelocity = flingTimer > 0f ? flingVelocity : Vector2.zero;
            lanePush = Vector2.zero;
            lastCommand = Vector2.zero;
            return;
        }
        if (IsOpen || BigRunning || TryStartBig())
        {
            body.linearVelocity = IsOpen ? Vector2.zero : bigVelocity;
            lanePush = Vector2.zero;
            lastCommand = Vector2.zero;
            return;
        }
        Vector2 before = body.linearVelocity;
        Move();
        // Move hızı bu karede yazmadıysa önceki itiş hâlâ içinde: çıkarılır (itiş birikmesin)
        Vector2 own = body.linearVelocity == before ? before - lanePush : body.linearVelocity;
        lastCommand = own;
        lanePush = ArenaPieces.PushAt(body.position); // hız şeridi (GDD 9.1)
        body.linearVelocity = own + lanePush;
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

    private void ReleaseToken()
    {
        if (!hasToken) return;
        hasToken = false;
        attackers = Mathf.Max(0, attackers - 1);
    }

    // Oyuncuya değip hasar verdi: üstünde sürtünmez, geri çekilir (vur-kaç)
    public void OnHitPlayer()
    {
        if (tactic == Tactic.Attack || tactic == Tactic.Circle) StartRetreat();
    }

    private void StartRetreat()
    {
        ReleaseToken();
        tactic = Tactic.Retreat;
        tacticTimer = RetreatTime;
    }

    // Mermiden kaçabilen hızlı tipler (Koşucu, Bukalemun)
    protected virtual bool CanDodge => false;

    // Yakın dövüşçülerin hareketi: uzaktan doğrudan gelir, yakında kuşatır,
    // sırası gelince saldırır, değince ya da süre bitince geri çekilip yeniden dolanır.
    protected Vector2 ChaseVelocity(float speed)
    {
        Vector2 to = (Vector2)target.position - body.position;
        float d = to.magnitude;
        Vector2 dir = to / Mathf.Max(d, 0.001f);
        float dt = Time.fixedDeltaTime;

        if (CanDodge && TryDodge(dt)) return dodgeDir * speed * DodgeSpeed;

        Vector2 v;
        if (IsGuardian) v = Steer(dir) * speed;
        else if (d > FarDistance)
        {
            tactic = Tactic.Approach;
            ReleaseToken();
            v = Steer(SlotDirection(d)) * speed;
        }
        else
        {
            tacticTimer -= dt;
            switch (tactic)
            {
                case Tactic.Attack:
                    v = Steer(dir) * speed * 1.15f;
                    if (tacticTimer <= 0f) StartRetreat();
                    break;
                case Tactic.Retreat:
                    // Geri ve biraz yana çekilir
                    v = Steer((-dir + Vector2.Perpendicular(dir) * circleDir * 0.6f).normalized) * speed * 0.9f;
                    if (tacticTimer <= 0f)
                    {
                        tactic = Tactic.Circle;
                        tacticTimer = UnityEngine.Random.Range(0.6f, 1.6f);
                        slotAngle = Mathf.Atan2(-dir.y, -dir.x);
                    }
                    break;
                default:
                    if (tactic == Tactic.Approach && d < RingRadius + 1.5f)
                    {
                        tactic = Tactic.Circle;
                        tacticTimer = UnityEngine.Random.Range(0.3f, 1f);
                    }
                    if (tactic == Tactic.Circle) slotAngle += circleDir * speed * 0.45f / RingRadius * dt;
                    Vector2 goal = (Vector2)target.position + new Vector2(Mathf.Cos(slotAngle), Mathf.Sin(slotAngle)) * RingRadius;
                    Vector2 toGoal = goal - body.position;
                    v = toGoal.magnitude > 0.3f ? Steer(toGoal.normalized) * speed * (tactic == Tactic.Circle ? 0.75f : 1f) : Vector2.zero;
                    // Sırası geldiyse saldırır; oyuncu dibine girdiyse sıra beklemez
                    bool turn = tactic == Tactic.Circle && tacticTimer <= 0f && attackers < MaxAttackers;
                    if (turn || d < 1.6f)
                    {
                        if (turn) { hasToken = true; attackers++; }
                        tactic = Tactic.Attack;
                        tacticTimer = turn ? AttackTime : 0.8f;
                    }
                    break;
            }
        }
        return Separate(v, speed);
    }

    // Uzaktayken kuşatma noktasına doğru (oyuncuya yaklaştıkça doğrudan oyuncuya döner)
    private Vector2 SlotDirection(float distance)
    {
        Vector2 goal = (Vector2)target.position + new Vector2(Mathf.Cos(slotAngle), Mathf.Sin(slotAngle)) * RingRadius;
        Vector2 a = (goal - body.position).normalized;
        Vector2 b = ((Vector2)target.position - body.position).normalized;
        return Vector2.Lerp(a, b, Mathf.Clamp01((distance - FarDistance) / 12f)).normalized;
    }

    // Yakındaki düşmanlardan uzaklaşma: üst üste yığılmasınlar
    protected Vector2 Separate(Vector2 v, float speed)
    {
        Vector2 push = Vector2.zero;
        foreach (var e in Active)
        {
            if (e == this) continue;
            Vector2 away = body.position - (Vector2)e.transform.position;
            float m = away.magnitude;
            if (m < 0.001f || m > SeparationRadius) continue;
            push += away / m * (1f - m / SeparationRadius);
        }
        v += push * speed * 1.3f;
        float max = speed * 1.25f;
        return v.sqrMagnitude > max * max ? v.normalized * max : v;
    }

    // Üstüne gelen oyuncu mermisini görünce bazen yana adım atar
    private bool TryDodge(float dt)
    {
        if (dodgeTimer > 0f) { dodgeTimer -= dt; return true; }
        dodgeCooldown -= dt;
        dodgeCheck -= dt;
        if (dodgeCooldown > 0f || dodgeCheck > 0f) return false;
        dodgeCheck = 0.1f;
        foreach (var b in Bullet.LivePlayer)
        {
            if (b == null) continue; // yok edilmiş mermi
            Vector2 vel = b.Velocity;
            if (vel.sqrMagnitude < 1f) continue;
            Vector2 rel = body.position - (Vector2)b.transform.position;
            Vector2 vdir = vel.normalized;
            float along = Vector2.Dot(rel, vdir);
            if (along < 0.3f || along > 3.5f) continue;
            float lateral = vdir.x * rel.y - vdir.y * rel.x;
            if (Mathf.Abs(lateral) > 0.7f) continue;
            dodgeCooldown = DodgeCooldown;
            if (UnityEngine.Random.value > DodgeChance) return false;
            // Mermi çizgisinin dışına doğru yana atlar
            Vector2 side = Vector2.Perpendicular(vdir) * (lateral >= 0f ? 1f : -1f);
            if (Physics2D.CircleCast(body.position, 0.35f, side, 1.2f, wallMask)) side = -side;
            dodgeDir = side;
            dodgeTimer = DodgeTime;
            return true;
        }
        return false;
    }

    protected void Die()
    {
        if (!alive) return;
        alive = false;
        ReleaseToken();
        openTimer = 0f;
        EndBig(false);
        Sfx.PlayVaried(Sfx.Lib?.enemyDeath, IsGuardian ? 1f : 0.75f);
        HitStop.Freeze(IsGuardian ? 0.12f : 0.045f, ignoreGap: IsGuardian);
        if (IsGuardian) CameraShake.Shake(0.35f, 0.3f);
        OnDeath();
        Died?.Invoke(this);
        release(this);
    }
}
