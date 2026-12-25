using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Renk boss'ları da (GDD 11.4) bu sınıftır: soloColor verilince tek aşamalı, tek renkli olur ve kendi saldırılarını yapar
// (Koç, Gözcü, Kovan, Spor). Temel silah her boss'a tam vurur.
// Final boss, çalışma adı Çekirdek (GDD 11.2). Arenanın ortasında 48x48.
// Çekirdek'in saldırıları BossCore'dadır; burada aşama değişimi ve ortak hareketler var.
// Dört renge bürünür: kırmızı, mavi, sarı, yeşil; sonunda kendi yüzü kalır (BossCoreFinal). Her aşama 7500 can, açık değilken hasarın yarısı işler (BossCore) (oyuncu önce arenada güçlenmeli).
// Hasar: sadece o anki rengindeki renkli silah vurur (1,5 kat, Bullet.ApplyHit verir); diğer her şey engellenir.
// Turda o renkte silah yoksa diğer her şey %50 vurur (savaş kilitlenmesin).
// Aşama değişimi: 1,5 sn beyaz parlar ve dokunulmaz olur, sonra yeni rengine geçer.
// Saldırıların hepsi uyarılıdır (GDD 8: uyarısız hasar yok).
public class FinalBoss : Enemy
{
    static readonly EnemyColor[] Phases = { EnemyColor.Red, EnemyColor.Blue, EnemyColor.Yellow, EnemyColor.Green };

    // Renk boss'ları (GDD 11.4)
    // Gözcü: sütunların yanına ışınlanır, oyuncuyu izleyen nişan çizgisinden sonra kalın ışın atar
    protected const float SnipeAim = 1.0f, SnipeLock = 0.25f, SnipeFire = 0.35f, SnipeWidth = 0.55f;
    // Asit havuzu ölçüleri (Mantar ve Çekirdek)
    protected const float PoolRadius = 1.5f, PoolTime = 5f, PoolDelay = 0.8f;

    protected const float TransitionTime = 1.5f;
    protected const float OffColorMultiplier = 0.5f; // GDD 11.2: kendi renginden başka her şey %50
    protected const float BodyRadius = 1.3f;         // 48 piksel gövdenin yarıçapı (birim), duvara çarpma hesabı için
    protected const float BulletLife = 5f;           // boss mermileri bütün arenayı geçsin

    protected const float ChargeWarn = 0.5f; // Dev'in hücumu
    protected const float BossBulletDamage = 3f; // mermi başına 3 birim (24 can)

    [SerializeField] private SpriteRenderer ring;  // gövdenin etrafında dönen halka
    [SerializeField] private Transform core;       // içte dönen baklava
    [SerializeField] private Light2D glow;
    [SerializeField] private int soloColor = -1;     // 0-3: tek renkli renk boss'u, -1: Çekirdek
    [SerializeField] private Vector2[] perches;      // Gözcü'nün ışınlandığı yerler (sütun kenarları)

    public bool Solo => soloColor >= 0;
    public virtual int PhaseTotal => Solo ? 1 : Phases.Length;
    public EnemyColor PhaseColor(int i) => Solo ? (EnemyColor)soloColor : Phases[Mathf.Min(i, Phases.Length - 1)]; // Çekirdek'in son aşaması renksizdir (BossCore)
    // Geri sarma sahnesinde barın dolu tüpleri (0-4), yoksa -1 (BossCore)
    public virtual float Rewound => -1f;
    // Çekirdek'te ölünce ulaşılan renkten devam edilir (GDD 11.2): BossArena Spawn'dan önce verir
    public int StartPhase { get; set; }
    public EnemyColor StartColor => PhaseColor(StartPhase);
    public virtual string DisplayName => !Solo ? Loc.T("ÇEKİRDEK", "THE CORE") : soloColor switch
    {
        0 => Loc.T("KOÇ", "THE RAM"),
        1 => Loc.T("GÖZCÜ", "THE WATCHER"),
        2 => Loc.T("KOVAN", "THE HIVE"),
        _ => Loc.T("SPOR", "THE SPORE"),
    };
    // Renk boss'u canı yarıya inince öfkelenir: saldırılar sıklaşır ve çoğalır
    public bool Rage => Solo && HealthRatio < 0.5f;
    protected virtual float Pace => Rage ? 0.65f : 1f;
    // Yarı canda savaşın kuralı değişen boss'lar (GDD 11.4): saldırı bitince durup parlar, yeni kural ondan sonra başlar
    protected virtual bool HasRageRule => false;
    protected bool RageOn { get; private set; }
    private const float RagePause = 1.3f;
    protected bool raged;

    // Renk boss'larının alt sınıfları için (boss yenileme, GDD 0.55)
    // O anki saldırının adı (test ve çizim için); saldırı başında atanır
    public string CurrentAttack { get; protected set; } = "";
    // Havadayken (Mantar'ın zıplaması) vurulamaz
    private bool airborne;
    protected bool Airborne
    {
        get => airborne;
        set { airborne = value; SetVulnerable(!value); }
    }
    // Halt ve ölümde: alt sınıf yerde bıraktıklarını temizler
    protected virtual void OnHalt() { }

    // Kamera boss'a ne kadar kayar (büyük boss'ta fazla, başı barın altında kalmasın)
    public virtual float CameraPull => 1f;

    // Zeminin oyuncuyu sürüklemesi (Çekirdek'in akan yolu); PlayerController ekler
    public static Vector2 Flow { get; protected set; }

    // Sahnedeki boss (can barı için)
    public static FinalBoss Current { get; private set; }

    public int Phase { get; private set; }
    public bool Transitioning { get; protected set; }
    public bool Started { get; private set; }

    // Bütün savaşın kalan canı (0-1): biten aşamalar boş, sonrakiler dolu
    public float TotalHealthRatio => (PhaseTotal - 1 - Phase + HealthRatio) / PhaseTotal;

    // Yeni aşama başlayınca (ilki dahil): BossArena ortada rengini yazar
    public event Action<EnemyColor> PhaseStarted;

    // Çizim için (BossSprite, GDD 14.5): 0 bekleme, 1 saldırı, 2 özel (sersemleme ya da aşama değişimi)
    public int Pose => Transitioning || stunned ? 2 : Time.time < attackPoseUntil ? 1 : 0;
    // Özel hareketin ilerlemesi 0-1 (aşama değişiminin kareleri için)
    public float PoseProgress { get; private set; }
    protected float attackPoseUntil;
    protected bool stunned;
    protected void AttackPose(float time) => attackPoseUntil = Mathf.Max(attackPoseUntil, Time.time + time);

    // Adlı çizim hareketi (yeni boss çizimleri, 16 Aralık): BossSprite bu etiketi oynatır, süre bitince bekleme
    private string namedPose;
    private float namedPoseUntil;
    public string NamedPose => Time.time < namedPoseUntil ? namedPose : null;
    protected void PoseAs(string tag, float time)
    {
        namedPose = tag;
        namedPoseUntil = Time.time + time;
    }
    protected void ClearPose() => namedPoseUntil = 0f;
    public virtual string IdleClip => "idle";
    public virtual float FacingAngle => float.NaN; // 8 yönlü çizim için (derece, 0 = sağ)

    protected Vector2 moveVelocity;
    protected readonly List<SpriteRenderer> lines = new List<SpriteRenderer>();
    protected PlayerHealth playerHealth;
    protected Vector2 arenaHalf = new Vector2(13f, 7f);
    protected int wallMask;
    protected float spinDir = 1f;
    protected bool halted;

    protected override void Awake()
    {
        base.Awake();
        wallMask = LayerMask.GetMask("Wall");
    }

    protected virtual void OnDestroy()
    {
        if (Current == this) { Current = null; Flow = Vector2.zero; }
        ClearLines();
    }

    protected override void OnSpawn()
    {
        Current = this;
        Phase = StartPhase;
        Started = false;
        Transitioning = false;
        halted = false;
        raged = false;
        RageOn = false;
        stunned = false;
        attackPoseUntil = 0f;
        moveVelocity = Vector2.zero;
        playerHealth = target != null ? target.GetComponent<PlayerHealth>() : null;
        targetBody = target != null ? target.GetComponent<Rigidbody2D>() : null;
        lastAttack = -1;
    }

    // BossArena açılış yazısından sonra çağırır
    public void Begin(Vector2 arenaHalfSize)
    {
        arenaHalf = arenaHalfSize;
        Started = true;
        PhaseStarted?.Invoke(ColorType);
        StartCoroutine(PhaseLoop());
    }

    // Oyuncu ölünce saldırılar durur
    public void Halt()
    {
        halted = true;
        StopAllCoroutines();
        ClearLines();
        if (airborne) Airborne = false;
        CloseUp();
        ArtOverride = null;
        OnHalt();
        moveVelocity = Vector2.zero;
        sprite.color = ColorType.ToColor(); // saldırı ortasında kalan beyaz/soluk/küçük görünüm kalmasın
        ClearPose();
        transform.localScale = BaseSize;
    }

    // ---------- Hasar ve aşamalar ----------

    protected override bool CanBeKnockedBack => false;

    protected override float ModifyDamage(float amount, Vector2 hitDirection, bool colorBonus)
    {
        if (!Started || Transitioning || airborne) return 0f;
        if (colorBonus || Enemy.BaseWeaponHit) return amount; // temel silah her boss'a tam vurur
        return PlayerHasColor(ColorType) ? 0f : amount * OffColorMultiplier;
    }

    // Oyuncunun turda bu renkte silahı var mı (yoksa diğer silahlar %50 vurur)
    public static bool PlayerHasColor(EnemyColor c)
    {
        var w = UnityEngine.Object.FindAnyObjectByType<WeaponController>();
        if (w == null) return false;
        foreach (var s in w.Slots)
            if (s.weapon != null && s.weapon.colored && s.weapon.color == c) return true;
        return false;
    }

    // Son aşama değilse ölmez: yeni renge geçer
    protected override bool SurviveLethalHit()
    {
        if (Phase >= PhaseTotal - 1) return false;
        StopAllCoroutines();
        ClearLines();
        OnPhaseEnd();
        moveVelocity = Vector2.zero;
        StartCoroutine(Transition());
        return true;
    }

    // Aşaması bitince saldırıdan kalanları toplar (BossCore)
    protected virtual void OnPhaseEnd() { }

    protected virtual IEnumerator Transition()
    {
        Transitioning = true;
        CameraShake.Shake(0.3f, 0.25f);
        HitStop.Freeze(0.1f, ignoreGap: true);
        Sfx.Play(Sfx.Lib?.enemyDeath);
        EnemyColor next = PhaseColor(Phase + 1);
        for (float t = 0f; t < TransitionTime; t += Time.deltaTime)
        {
            float k = t / TransitionTime;
            PoseProgress = k;
            // Beyaz parlar, sona doğru yeni rengi yanıp sönmeye başlar
            bool hint = k > 0.6f && Mathf.FloorToInt(t * 14f) % 2 == 0;
            sprite.color = hint ? next.ToColor() : Color.white;
            transform.localScale = BaseSize * (1f + 0.12f * Mathf.Sin(t * 20f) * (1f - k));
            yield return null;
        }
        transform.localScale = BaseSize;
        NextPhase();
    }

    protected void NextPhase()
    {
        Phase++;
        SetColorType(PhaseColor(Phase));
        RestoreHealth();
        Transitioning = false;
        PhaseStarted?.Invoke(ColorType);
        StartCoroutine(PhaseLoop());
    }

    protected override void OnDeath()
    {
        StopAllCoroutines();
        ClearLines();
        if (airborne) Airborne = false;
        OnHalt();
        moveVelocity = Vector2.zero;
        body.linearVelocity = Vector2.zero;
        if (Current == this) Current = null;
    }

    // ---------- Hareket ----------

    // Buz Tüfeği'nin yavaşlatması boss'u etkilemez: hız doğrudan saldırılardan gelir
    protected override void Move() => body.linearVelocity = Started && !halted ? moveVelocity : Vector2.zero;

    protected override void OnUpdate()
    {
        Color c = Transitioning ? Color.white : ColorType.ToColor();
        if (ring != null)
        {
            ring.transform.Rotate(0f, 0f, 40f * Time.deltaTime);
            c.a = 0.8f;
            ring.color = c;
        }
        if (core != null) core.Rotate(0f, 0f, -120f * Time.deltaTime);
        if (glow != null) glow.color = Transitioning ? Color.white : ColorType.ToColor();
        if (Rage && !raged && Started)
        {
            raged = true;
            CameraShake.Shake(0.4f, 0.35f);
            Sfx.Play(Sfx.Lib?.enemyDeath);
            ArenaFx.Instance?.Explosion(body.position, 2.5f, Color.white, 0f);
        }
    }

    protected Vector2 ToPlayer => target != null ? (Vector2)target.position - body.position : Vector2.down;

    // Oyuncuya doğru yavaşça yürür (saldırı aralarında)
    // Engelin etrafından dolaşarak (BossSteer) yürür
    protected IEnumerator Drift(float time, float speed)
    {
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            Vector2 d = ToPlayer;
            moveVelocity = d.magnitude > 3f ? BossSteer(d.normalized * speed) : Vector2.zero;
            yield return null;
        }
        moveVelocity = Vector2.zero;
    }

    // ---------- Ortak hareket (GDD 11.5): engelden kaçma, mesafe tutma, görüş ----------

    protected int steerSide = 1;
    protected float orbitDir = 1f, orbitFlip;
    protected float stuckTime, escapeTime;
    protected Vector2 escapeDir;
    protected Rigidbody2D targetBody;
    protected int lastAttack = -1;

    protected Vector2 PlayerVel => targetBody != null ? targetBody.linearVelocity : Vector2.zero;
    protected Vector2 PlayerPos => target != null ? (Vector2)target.position : Vector2.zero;

    // Oyuncunun t saniye sonra olacağı yer (arena içinde)
    protected Vector2 Predict(float t)
    {
        Vector2 p = PlayerPos + PlayerVel * t;
        p.x = Mathf.Clamp(p.x, -arenaHalf.x + 1f, arenaHalf.x - 1f);
        p.y = Mathf.Clamp(p.y, -arenaHalf.y + 1f, arenaHalf.y - 1f);
        return p;
    }

    // from noktasından oyuncu görünüyor mu (duvar ve sütunlar keser)
    protected bool CanSee(Vector2 from)
    {
        if (target == null) return false;
        Vector2 d = PlayerPos - from;
        float dist = d.magnitude;
        if (dist < 0.5f) return true;
        return !Physics2D.CircleCast(from, 0.25f, d / dist, dist - 0.4f, wallMask);
    }

    protected bool Blocked(Vector2 dir, float distance) =>
        Physics2D.CircleCast(body.position, BodyRadius * 0.85f, dir, distance, wallMask);

    protected static Vector2 Rotate(Vector2 v, float deg)
    {
        float a = deg * Mathf.Deg2Rad, c = Mathf.Cos(a), s = Mathf.Sin(a);
        return new Vector2(v.x * c - v.y * s, v.x * s + v.y * c);
    }

    // İstenen hızı engele göre büker: önü kapalıysa 30'ar derece yana dener (aynı yana sadık kalır).
    // Yine de ilerleyemiyorsa (köşe) yarım saniye yana kaçar.
    protected Vector2 BossSteer(Vector2 desired)
    {
        float speed = desired.magnitude;
        if (speed < 0.01f) return Vector2.zero;

        if (escapeTime > 0f)
        {
            escapeTime -= Time.deltaTime;
            return escapeDir * speed;
        }
        // Takılma: istenen hızın üçte birinden yavaş ilerliyorsa
        if (body.linearVelocity.magnitude < speed * 0.3f) stuckTime += Time.deltaTime;
        else stuckTime = 0f;
        Vector2 dir = desired / speed;
        if (stuckTime > 0.3f)
        {
            stuckTime = 0f;
            steerSide = -steerSide;
            escapeDir = Rotate(dir, 100f * steerSide);
            escapeTime = 0.5f;
            return escapeDir * speed;
        }

        float look = 0.8f + speed * 0.35f;
        if (!Blocked(dir, look)) return desired;
        for (int k = 1; k <= 4; k++)
            for (int side = 0; side < 2; side++)
            {
                int sgn = side == 0 ? steerSide : -steerSide;
                Vector2 d = Rotate(dir, sgn * k * 30f);
                if (Blocked(d, look)) continue;
                steerSide = sgn;
                return d * speed;
            }
        return Rotate(dir, steerSide * 140f) * speed;
    }

    // Oyuncuyla range kadar mesafe tutar: uzaksa yaklaşır, yakınsa uzaklaşır, aradaysa çevresinde döner.
    // Oyuncuyu göremiyorsa (sütun arkası) sütunun etrafından yaklaşır.
    protected void HoverStep(float speed, float range, float orbit = 1f)
    {
        orbitFlip -= Time.deltaTime;
        if (orbitFlip <= 0f)
        {
            orbitFlip = UnityEngine.Random.Range(3f, 5f);
            if (UnityEngine.Random.value < 0.5f) orbitDir = -orbitDir;
        }
        Vector2 to = ToPlayer;
        float d = to.magnitude;
        Vector2 n = to / Mathf.Max(d, 0.01f);
        Vector2 want;
        if (!CanSee(body.position) || d > range + 1.5f) want = n;
        else if (d < range - 1.5f) want = -n;
        else want = Vector2.Perpendicular(n) * orbitDir * orbit + n * (d - range) * 0.4f;
        moveVelocity = want.sqrMagnitude > 0.0001f ? BossSteer(want.normalized * speed) : Vector2.zero;
    }

    protected IEnumerator Hover(float time, float speed, float range, float orbit = 1f)
    {
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            HoverStep(speed, range, orbit);
            yield return null;
        }
        moveVelocity = Vector2.zero;
    }

    // Oyuncuyu görene kadar (en fazla maxTime) sütunun etrafından yaklaşır
    protected IEnumerator SeekSight(float maxTime, float speed)
    {
        for (float t = 0f; t < maxTime && !CanSee(body.position); t += Time.deltaTime)
        {
            moveVelocity = BossSteer(ToPlayer.normalized * speed);
            yield return null;
        }
        moveVelocity = Vector2.zero;
    }

    // Saldırı öncesi parlama: beyazla kendi rengi arasında yanıp söner ve hafifçe şişer
    protected IEnumerator Warn(float time)
    {
        moveVelocity = Vector2.zero;
        AttackPose(time + 0.6f); // uyarı ve ardından gelen saldırı boyunca saldırı çizimi
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            sprite.color = Mathf.FloorToInt(t * 16f) % 2 == 0 ? Color.white : ColorType.ToColor();
            transform.localScale = BaseSize * (1f + 0.15f * (t / time));
            yield return null;
        }
        sprite.color = ColorType.ToColor();
        transform.localScale = BaseSize;
    }

    // ---------- Aşama döngüsü ----------

    protected virtual IEnumerator PhaseLoop() { yield return SoloLoop(); }

    protected void HurtPlayerOnBeams(SpriteRenderer[] beams, float width)
    {
        if (playerHealth == null || target == null) return;
        Vector2 p = target.position;
        foreach (var b in beams)
        {
            // Çizginin iki ucu: ortası ± yarı uzunluk
            Vector2 center = b.transform.position;
            Vector2 axis = b.transform.right;
            float half = b.transform.localScale.x / 2f;
            Vector2 from = center - axis * half, to = center + axis * half;
            if (DistanceToSegment(p, from, to) < width / 2f + 0.35f)
            {
                playerHealth.TakeHit(PlayerHealth.BossContactHp, p - body.position);
                return;
            }
        }
    }

    protected static float DistanceToSegment(Vector2 p, Vector2 a, Vector2 b)
    {
        Vector2 ab = b - a;
        float k = Mathf.Clamp01(Vector2.Dot(p - a, ab) / Mathf.Max(ab.sqrMagnitude, 0.0001f));
        return Vector2.Distance(p, a + ab * k);
    }

    // ---------- Renk boss'ları (GDD 11.4, 11.5) ----------
    // Her turda duruma bakıp (mesafe, görüş, yaşayan dron) bir saldırı seçerler; aynı saldırıyı üst üste yapmazlar.

    protected float AngleToPlayer => Mathf.Atan2(ToPlayer.y, ToPlayer.x) * Mathf.Rad2Deg;
    protected static float AngleOf(Vector2 v) => Mathf.Atan2(v.y, v.x) * Mathf.Rad2Deg;

    protected IEnumerator SoloLoop()
    {
        yield return Drift(1f, 1.2f);
        int cycle = 0;
        while (true)
        {
            if (HasRageRule && Rage && !RageOn) yield return BeginRage();
            yield return SoloCycle(cycle);
            cycle++;
        }
    }

    // Renk boss'unun bir saldırı turu; alt sınıflar kendi saldırılarıyla değiştirir
    protected virtual IEnumerator SoloCycle(int cycle)
    {
        switch (ColorType)
        {
            case EnemyColor.Red: CurrentAttack = "idle"; yield return Hover(1f, 2f, 5f); break; // BossBrawler değiştirir
            case EnemyColor.Blue: CurrentAttack = "idle"; yield return Hover(1f, 2f, 5f); break; // BossQueen değiştirir
            case EnemyColor.Yellow: CurrentAttack = "idle"; yield return Hover(1f, 2f, 5f); break; // BossRacer değiştirir
            default: CurrentAttack = "idle"; yield return Hover(1f, 2f, 5f); break; // BossShroom değiştirir
        }
    }

    private IEnumerator BeginRage()
    {
        moveVelocity = Vector2.zero;
        CurrentAttack = "rage";
        AttackPose(RagePause);
        for (float t = 0f; t < RagePause; t += Time.deltaTime)
        {
            float k = t / RagePause;
            sprite.color = Mathf.FloorToInt(t * Mathf.Lerp(6f, 22f, k)) % 2 == 0 ? Color.white : ColorType.ToColor();
            transform.localScale = BaseSize * (1f + 0.2f * k);
            yield return null;
        }
        sprite.color = ColorType.ToColor();
        transform.localScale = BaseSize;
        ArenaFx.Instance?.Ring(body.position, ColorType.ToColor(), 2f, 14f, 0.5f);
        CameraShake.Shake(0.3f, 0.3f);
        RageOn = true;
    }

    // Açık kalma: durur, başında üç ışık döner, iki kat hasar alır (Bekçilerle aynı kural)
    protected IEnumerator Open(float time)
    {
        moveVelocity = Vector2.zero;
        ClearPose();
        BeginOpen(time);
        while (IsOpen) yield return null;
        EndOpen();
    }

    protected void BeginOpen(float time)
    {
        stunned = true;
        ClearPose();
        OpenUp(time);
    }

    protected void EndOpen()
    {
        CloseUp();
        stunned = false;
        sprite.color = ColorType.ToColor();
    }

    protected void HurtPlayer(int hp, Vector2 from) { if (playerHealth != null) playerHealth.TakeHit(hp, PlayerPos - from); }

    // Küçük boss parçaları (Resources/BossBits.png, 24x24): 0 yumruk, 1 kale, 2 lastik
    public static Sprite Bit(int i) => Cells("BossBits", 24)[i];

    // Resources'taki şeridi kare karelere böler (16 PPU). FullRect: asit gibi döşenen çizimler için
    private static readonly Dictionary<string, Sprite[]> sheets = new Dictionary<string, Sprite[]>();
    protected static Sprite[] Cells(string sheetName, int size)
    {
        if (sheets.TryGetValue(sheetName, out var cells) && cells[0] != null) return cells;
        var sheet = Resources.Load<Texture2D>(sheetName);
        cells = new Sprite[sheet.width / size];
        for (int k = 0; k < cells.Length; k++)
            cells[k] = Sprite.Create(sheet, new Rect(k * size, 0, size, size), new Vector2(0.5f, 0.5f), 16f, 0, SpriteMeshType.FullRect);
        sheets[sheetName] = cells;
        return cells;
    }

    protected SpriteRenderer MakePiece(string pieceName, Sprite art, Color color, int order)
    {
        var sr = new GameObject(pieceName).AddComponent<SpriteRenderer>();
        sr.sprite = art;
        sr.sharedMaterial = sprite.sharedMaterial;
        sr.sortingOrder = order;
        sr.color = color;
        return sr;
    }

    // Boss'un çiziminin yerine geçer (şapkasız Mantar); BossSprite bakar
    public Sprite ArtOverride { get; protected set; }

    // Sersemleme: durur, sönük renkte titrer
    protected IEnumerator Stunned(float time)
    {
        moveVelocity = Vector2.zero;
        stunned = true;
        Color dim = Color.Lerp(ColorType.ToColor(), Color.gray, 0.5f);
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            sprite.color = Mathf.FloorToInt(t * 8f) % 2 == 0 ? dim : ColorType.ToColor();
            transform.localScale = BaseSize * (1f + 0.04f * Mathf.Sin(t * 30f));
            yield return null;
        }
        stunned = false;
        sprite.color = ColorType.ToColor();
        transform.localScale = BaseSize;
    }

    // Gövdenin sığdığı en uzak nokta (duvar ya da sütun)
    protected float WallDistance(Vector2 dir)
    {
        RaycastHit2D hit = Physics2D.CircleCast(body.position, BodyRadius * 0.9f, dir, 40f, wallMask);
        return hit ? Mathf.Max(0f, hit.distance - 0.05f) : 20f;
    }

    // ----- Gözcü -----
    // Seni görebildiği bir yere ışınlanır. Nişan alırken saklanırsan atışı bırakıp yandan sana döner.
    // Çok yaklaşırsan hızla uzağa kaçar ve halka atar.
    protected bool snipeAborted;

    // dest'e ışınlanır: önce orada işaret yanar, boss solup küçülür, sonra orada belirir
    protected IEnumerator Teleport(float fade, Vector2 dest)
    {
        moveVelocity = Vector2.zero;
        Color c = ColorType.ToColor();
        ArenaFx.Instance?.Mark(dest, c, fade, 3f);
        Sfx.Warn(0.5f);
        for (float t = 0f; t < fade; t += Time.deltaTime)
        {
            float k = t / fade;
            c.a = 1f - k;
            sprite.color = c;
            transform.localScale = BaseSize * (1f - 0.5f * k);
            yield return null;
        }
        body.position = dest;
        transform.position = dest;
        for (float t = 0f; t < 0.25f; t += Time.deltaTime)
        {
            float k = t / 0.25f;
            c.a = k;
            sprite.color = c;
            transform.localScale = BaseSize * (0.5f + 0.5f * k);
            yield return null;
        }
        c.a = 1f;
        sprite.color = c;
        transform.localScale = BaseSize;
    }

    // Nişan çizgisi oyuncuyu gecikmeyle izler, son anda kilitlenir ve kalın ışına döner.
    // Nişan sırasında 0,7 sn görüşten çıkarsan atış iptal olur (snipeAborted).
    protected IEnumerator Snipe(int count)
    {
        snipeAborted = false;
        moveVelocity = Vector2.zero;
        var beams = new SpriteRenderer[count];
        for (int i = 0; i < count; i++) beams[i] = AddLine(ColorType.ToColor(), 0.05f);
        float aim = AngleToPlayer;
        float aimTime = SnipeAim * Pace + 0.25f;
        AttackPose(aimTime + SnipeFire); // nişan çizimi
        float hidden = 0f;
        Sfx.Warn(0.6f);
        for (float t = 0f; t < aimTime; t += Time.deltaTime)
        {
            bool locked = t >= aimTime - SnipeLock;
            if (!locked)
            {
                aim = Mathf.MoveTowardsAngle(aim, AngleToPlayer, 110f * Time.deltaTime);
                hidden = CanSee(body.position) ? 0f : hidden + Time.deltaTime;
                if (hidden > 0.7f)
                {
                    foreach (var b in beams) RemoveLine(b);
                    sprite.color = ColorType.ToColor();
                    snipeAborted = true;
                    yield break;
                }
            }
            Color c = Color.Lerp(ColorType.ToColor(), Color.white, 0.3f);
            c.a = locked ? (Mathf.FloorToInt(t * 20f) % 2 == 0 ? 1f : 0.4f) : 0.55f;
            PlaceFan(beams, aim, 0.05f, c);
            sprite.color = locked && Mathf.FloorToInt(t * 16f) % 2 == 0 ? Color.white : ColorType.ToColor();
            yield return null;
        }
        sprite.color = ColorType.ToColor();
        Sfx.Play(Sfx.Lib?.explosion, 0.5f);
        CameraShake.Shake(0.12f, 0.2f);
        for (float t = 0f; t < SnipeFire; t += Time.deltaTime)
        {
            float w = SnipeWidth * (1f - 0.6f * t / SnipeFire);
            PlaceFan(beams, aim, w, Color.Lerp(ColorType.ToColor(), Color.white, 0.4f));
            HurtPlayerOnBeams(beams, w);
            yield return null;
        }
        foreach (var b in beams) RemoveLine(b);
    }

    // Işın yelpazesi: ortadaki nişana, diğerleri 14'er derece yana. Duvar ve sütunda durur.
    protected void PlaceFan(SpriteRenderer[] beams, float angle, float width, Color color)
    {
        for (int i = 0; i < beams.Length; i++)
        {
            if (beams[i] == null) continue;
            float a = (angle + (i - (beams.Length - 1) / 2f) * 14f) * Mathf.Deg2Rad;
            Vector2 dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            RaycastHit2D hit = Physics2D.Raycast(body.position, dir, 40f, wallMask);
            ArenaFx.PlaceLine(beams[i], body.position, body.position + dir * (hit ? hit.distance : 40f), width);
            beams[i].color = color;
        }
    }

    // ----- Spor -----
    // Yavaşça takip eder (havuzlarının içinden geçer, ona zarar vermez). Havuzları gittiğin yere ve kaçış yollarına atar;
    // durursan etrafını havuzla çevirir. Arada yavaş halka. Ekran karışmasın diye sadece bunlar.
    // ---------- Satranç tahtası (Vezir ve Çekirdek) ----------

    protected const float Cell = 2f, SquareBurn = 0.35f;
    protected readonly List<GameObject> boardFx = new List<GameObject>(); // yerdeki işaretler ve taşlar; ClearLines siler

    protected Vector2Int Board => new Vector2Int(Mathf.FloorToInt(arenaHalf.x * 2f / Cell), Mathf.FloorToInt(arenaHalf.y * 2f / Cell));
    protected Vector2 CellCenter(Vector2Int c) => new Vector2(-arenaHalf.x + Cell * (c.x + 0.5f), -arenaHalf.y + Cell * (c.y + 0.5f));
    protected Vector2Int CellOf(Vector2 p) => new Vector2Int(
        Mathf.Clamp(Mathf.FloorToInt((p.x + arenaHalf.x) / Cell), 0, Board.x - 1),
        Mathf.Clamp(Mathf.FloorToInt((p.y + arenaHalf.y) / Cell), 0, Board.y - 1));

    protected void RemoveFx(GameObject go)
    {
        boardFx.Remove(go);
        Destroy(go);
    }

    protected static List<Vector2Int> Plus(Vector2Int c) =>
        new List<Vector2Int> { c, c + Vector2Int.up, c + Vector2Int.down, c + Vector2Int.left, c + Vector2Int.right };

    // Sıçrayabildiği kareler içinde oyuncuya en yakını. corner: L'nin köşesi (önce uzun kenar)
    protected Vector2Int KnightStep(Vector2Int here, Vector2Int last, out Vector2 corner)
    {
        Vector2Int best = here, move = Vector2Int.zero;
        float score = float.MaxValue;
        foreach (var m in KnightMoves)
        {
            Vector2Int to = here + m;
            if (to.x < 1 || to.y < 1 || to.x > Board.x - 2 || to.y > Board.y - 2 || to == last) continue;
            float d = Vector2.Distance(CellCenter(to), PlayerPos);
            if (d < score) { score = d; best = to; move = m; }
        }
        Vector2 from = CellCenter(here), goal = CellCenter(best);
        corner = Mathf.Abs(move.x) > Mathf.Abs(move.y) ? new Vector2(goal.x, from.y) : new Vector2(from.x, goal.y);
        return best;
    }

    protected GameObject MakeTiles(List<Vector2Int> cells, Color c, out List<SpriteRenderer> tiles)
    {
        var root = new GameObject("YananKareler");
        boardFx.Add(root);
        tiles = new List<SpriteRenderer>();
        c.a = 0f;
        foreach (var cell in cells)
        {
            var sq = ArenaFx.Instance != null ? ArenaFx.Instance.MakeLine(c, Cell, 1) : null;
            if (sq == null) continue;
            sq.transform.SetParent(root.transform, false);
            sq.transform.position = CellCenter(cell);
            sq.transform.localScale = new Vector3(Cell - 0.15f, Cell - 0.15f, 1f);
            tiles.Add(sq);
        }
        return root;
    }

    protected static readonly Vector2Int[] KnightMoves =
    {
        new Vector2Int(1, 2), new Vector2Int(2, 1), new Vector2Int(2, -1), new Vector2Int(1, -2),
        new Vector2Int(-1, -2), new Vector2Int(-2, -1), new Vector2Int(-2, 1), new Vector2Int(-1, 2),
    };

    // Kareler warn süresince yanıp söner, sonra kısa süre yakar. glow: çok kare birden yanınca parlaklık kısılır
    protected IEnumerator Burn(List<Vector2Int> cells, float warn, Color c, float glow = 1f)
    {
        var root = MakeTiles(cells, c, out var tiles);
        Sfx.Warn(0.5f);
        for (float t = 0f; t < warn; t += Time.deltaTime)
        {
            float k = t / warn;
            Color tc = c;
            // Yarım tahta birden yandığı için göz yormasın: sert yanıp sönme yok, yavaş dalgayla koyulaşır
            tc.a = Mathf.Lerp(0.06f, 0.26f, k) + 0.05f * Mathf.Sin(t * 14f);
            foreach (var s in tiles) s.color = tc;
            yield return null;
        }
        Sfx.Play(Sfx.Lib?.explosion, 0.4f);
        CameraShake.Shake(0.12f, 0.15f);
        var hot = new HashSet<Vector2Int>(cells);
        for (float t = 0f; t < SquareBurn; t += Time.deltaTime)
        {
            Color tc = Color.Lerp(c, Color.white, 0.25f * (1f - t / SquareBurn));
            tc.a = glow * 0.5f * (1f - 0.7f * t / SquareBurn);
            foreach (var s in tiles) s.color = tc;
            // Kenarda pay: karenin tam içindeysen yanarsın
            Vector2Int on = CellOf(PlayerPos);
            Vector2 d = PlayerPos - CellCenter(on);
            if (t < SquareBurn * 0.7f && hot.Contains(on) && Mathf.Abs(d.x) < Cell * 0.42f && Mathf.Abs(d.y) < Cell * 0.42f)
                HurtPlayer(PlayerHealth.ExplosionHp, CellCenter(on));
            yield return null;
        }
        RemoveFx(root);
    }

    // ---------- Yardımcılar ----------

    protected void Shoot(float angleDeg, float speed)
    {
        float a = angleDeg * Mathf.Deg2Rad;
        ShootFrom(body.position + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * BodyRadius, angleDeg, speed);
    }

    protected virtual BulletArt Shot => BulletArt.Core;

    protected void ShootFrom(Vector2 origin, float angleDeg, float speed)
    {
        var pool = EnemyBulletPool.Instance;
        if (pool == null) return;
        float a = angleDeg * Mathf.Deg2Rad;
        Vector2 dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
        Bullet b = pool.Fire(origin, dir, speed, BossBulletDamage, ColorType, Shot);
        b.SetLifetime(BulletLife);
    }

    protected SpriteRenderer AddLine(Color color, float width)
    {
        if (ArenaFx.Instance == null) return null;
        var line = ArenaFx.Instance.MakeLine(color, width, 7);
        lines.Add(line);
        return line;
    }

    protected void RemoveLine(SpriteRenderer line)
    {
        if (line == null) return;
        lines.Remove(line);
        Destroy(line.gameObject);
    }

    protected void ClearLines()
    {
        foreach (var l in lines)
            if (l != null) Destroy(l.gameObject);
        lines.Clear();
        foreach (var g in boardFx)
            if (g != null) Destroy(g);
        boardFx.Clear();
    }
}
