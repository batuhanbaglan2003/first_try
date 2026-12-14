using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Renk boss'ları da (GDD 11.4) bu sınıftır: soloColor verilince tek aşamalı, tek renkli olur ve kendi saldırılarını yapar
// (Koç, Gözcü, Kovan, Spor). Temel silah her boss'a tam vurur.
// Final boss, çalışma adı Çekirdek (GDD 11.2). Arenanın ortasında 48x48.
// Dört aşaması var, her aşamada bir renge bürünür: kırmızı, mavi, sarı, yeşil. Her aşama 6000 can: gelişmiş silahla ~40 sn, gelişmemişle birkaç dakika (oyuncu önce arenada güçlenmeli).
// Hasar: sadece o anki rengindeki renkli silah vurur (1,5 kat, Bullet.ApplyHit verir); diğer her şey engellenir.
// Turda o renkte silah yoksa diğer her şey %50 vurur (savaş kilitlenmesin).
// Aşama değişimi: 1,5 sn beyaz parlar ve dokunulmaz olur, sonra yeni rengine geçer.
// Saldırıların hepsi uyarılıdır (GDD 8: uyarısız hasar yok).
public class FinalBoss : Enemy
{
    static readonly EnemyColor[] Phases = { EnemyColor.Red, EnemyColor.Blue, EnemyColor.Yellow, EnemyColor.Green };

    // Renk boss'ları (GDD 11.4)
    // Koç: duvara çarpana kadar hücum, çarptığı yerden şok dalgası; sonra iki halkalı yere vurma
    const float RamChargeSpeed = 18f;
    const int RamWave = 13, RamStompRing = 18;
    // Gözcü: sütunların yanına ışınlanır, oyuncuyu izleyen nişan çizgisinden sonra kalın ışın atar
    const float SnipeAim = 1.0f, SnipeLock = 0.25f, SnipeFire = 0.35f, SnipeWidth = 0.55f;
    // Kovan: mermi yağmuru, dron sürüsü, sarmal
    const int HiveVolleys = 6, HiveDrones = 3;
    // Spor: asit havuzlarıyla alanı böler (sade tutuldu: mayın ve Koşucu yok)
    const int SporePools = 2;
    const float PoolRadius = 1.5f, PoolTime = 5f, PoolDelay = 0.8f;

    const float TransitionTime = 1.5f;
    const float OffColorMultiplier = 0.5f; // GDD 11.2: kendi renginden başka her şey %50
    const float BodyRadius = 1.3f;         // 48 piksel gövdenin yarıçapı (birim), duvara çarpma hesabı için
    const float BulletLife = 5f;           // boss mermileri bütün arenayı geçsin

    // Kırmızı: 3 hücum, sonra 8'li halka
    const float ChargeWarn = 0.5f, ChargeSpeed = 16f, ChargeRest = 0.3f;
    const int RingBullets = 14, ChargeBurst = 5;
    const float RingSpeed = 6f;
    // Mavi: 3 ışın, 0,8 sn uyarı, sonra dönerek ateş
    const float BeamWarn = 0.8f, BeamTime = 3.5f, BeamSpin = 38f, BeamWidth = 0.45f, BeamShotEvery = 0.7f;
    // Sarı: 4 kollu dönen sarmal
    // Kollar arasında geçilecek geniş boşluk kalsın: 3 kol, seyrek atış
    const int SpiralArms = 3;
    const float SpiralTime = 4f, SpiralGap = 0.16f, SpiralStep = 11f, SpiralSpeed = 4.5f;
    // Yeşil: 6 mayın, 4 sn'de bir 2 Koşucu
    // Yeşil: 9 mayın 6 sn'de bir, 3,5 sn'de bir 3 Koşucu ve yavaş 10'lu halka
    const int MineCount = 9, GreenRing = 10;
    const float MineEvery = 6f, MineArm = 2.2f, SummonEvery = 3.5f, SummonWarn = 0.5f;
    const float BossBulletDamage = 3f; // mermi başına 3 birim (24 can)

    [SerializeField] private SpriteRenderer ring;  // gövdenin etrafında dönen halka
    [SerializeField] private Transform core;       // içte dönen baklava
    [SerializeField] private Light2D glow;
    [SerializeField] private int soloColor = -1;     // 0-3: tek renkli renk boss'u, -1: Çekirdek
    [SerializeField] private Vector2[] perches;      // Gözcü'nün ışınlandığı yerler (sütun kenarları)

    public bool Solo => soloColor >= 0;
    public int PhaseTotal => Solo ? 1 : Phases.Length;
    public EnemyColor PhaseColor(int i) => Solo ? (EnemyColor)soloColor : Phases[i];
    public EnemyColor StartColor => PhaseColor(0);
    public string DisplayName => !Solo ? Loc.T("ÇEKİRDEK", "THE CORE") : soloColor switch
    {
        0 => Loc.T("KOÇ", "THE RAM"),
        1 => Loc.T("GÖZCÜ", "THE WATCHER"),
        2 => Loc.T("KOVAN", "THE HIVE"),
        _ => Loc.T("SPOR", "THE SPORE"),
    };
    // Renk boss'u canı yarıya inince öfkelenir: saldırılar sıklaşır ve çoğalır
    public bool Rage => Solo && HealthRatio < 0.5f;
    private float Pace => Rage ? 0.65f : 1f;
    private bool raged;

    // Sahnedeki boss (can barı için)
    public static FinalBoss Current { get; private set; }

    public int Phase { get; private set; }
    public bool Transitioning { get; private set; }
    public bool Started { get; private set; }

    // Bütün savaşın kalan canı (0-1): biten aşamalar boş, sonrakiler dolu
    public float TotalHealthRatio => (PhaseTotal - 1 - Phase + HealthRatio) / PhaseTotal;

    // Yeni aşama başlayınca (ilki dahil): BossArena ortada rengini yazar
    public event Action<EnemyColor> PhaseStarted;

    // Çizim için (BossSprite, GDD 14.5): 0 bekleme, 1 saldırı, 2 özel (sersemleme ya da aşama değişimi)
    public int Pose => Transitioning || stunned ? 2 : Time.time < attackPoseUntil ? 1 : 0;
    // Özel hareketin ilerlemesi 0-1 (aşama değişiminin kareleri için)
    public float PoseProgress { get; private set; }
    private float attackPoseUntil;
    private bool stunned;
    private void AttackPose(float time) => attackPoseUntil = Mathf.Max(attackPoseUntil, Time.time + time);

    private Vector2 moveVelocity;
    private readonly List<SpriteRenderer> lines = new List<SpriteRenderer>();
    private PlayerHealth playerHealth;
    private Vector2 arenaHalf = new Vector2(13f, 7f);
    private int wallMask;
    private float spinDir = 1f;
    private bool halted;

    protected override void Awake()
    {
        base.Awake();
        wallMask = LayerMask.GetMask("Wall");
    }

    private void OnDestroy()
    {
        if (Current == this) Current = null;
        ClearLines();
    }

    protected override void OnSpawn()
    {
        Current = this;
        Phase = 0;
        Started = false;
        Transitioning = false;
        halted = false;
        raged = false;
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
        moveVelocity = Vector2.zero;
    }

    // ---------- Hasar ve aşamalar ----------

    protected override bool CanBeKnockedBack => false;

    protected override float ModifyDamage(float amount, Vector2 hitDirection, bool colorBonus)
    {
        if (!Started || Transitioning) return 0f;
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
        moveVelocity = Vector2.zero;
        StartCoroutine(Transition());
        return true;
    }

    private IEnumerator Transition()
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
        Phase++;
        SetColorType(Phases[Phase]);
        RestoreHealth();
        Transitioning = false;
        PhaseStarted?.Invoke(ColorType);
        StartCoroutine(PhaseLoop());
    }

    protected override void OnDeath()
    {
        StopAllCoroutines();
        ClearLines();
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

    private Vector2 ToPlayer => target != null ? (Vector2)target.position - body.position : Vector2.down;

    // Oyuncuya doğru yavaşça yürür (saldırı aralarında)
    // Engelin etrafından dolaşarak (BossSteer) yürür
    private IEnumerator Drift(float time, float speed)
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

    private int steerSide = 1;
    private float orbitDir = 1f, orbitFlip;
    private float stuckTime, escapeTime;
    private Vector2 escapeDir;
    private Rigidbody2D targetBody;
    private int lastAttack = -1;

    private Vector2 PlayerVel => targetBody != null ? targetBody.linearVelocity : Vector2.zero;
    private Vector2 PlayerPos => target != null ? (Vector2)target.position : Vector2.zero;

    // Oyuncunun t saniye sonra olacağı yer (arena içinde)
    private Vector2 Predict(float t)
    {
        Vector2 p = PlayerPos + PlayerVel * t;
        p.x = Mathf.Clamp(p.x, -arenaHalf.x + 1f, arenaHalf.x - 1f);
        p.y = Mathf.Clamp(p.y, -arenaHalf.y + 1f, arenaHalf.y - 1f);
        return p;
    }

    // from noktasından oyuncu görünüyor mu (duvar ve sütunlar keser)
    private bool CanSee(Vector2 from)
    {
        if (target == null) return false;
        Vector2 d = PlayerPos - from;
        float dist = d.magnitude;
        if (dist < 0.5f) return true;
        return !Physics2D.CircleCast(from, 0.25f, d / dist, dist - 0.4f, wallMask);
    }

    private bool Blocked(Vector2 dir, float distance) =>
        Physics2D.CircleCast(body.position, BodyRadius * 0.85f, dir, distance, wallMask);

    private static Vector2 Rotate(Vector2 v, float deg)
    {
        float a = deg * Mathf.Deg2Rad, c = Mathf.Cos(a), s = Mathf.Sin(a);
        return new Vector2(v.x * c - v.y * s, v.x * s + v.y * c);
    }

    // İstenen hızı engele göre büker: önü kapalıysa 30'ar derece yana dener (aynı yana sadık kalır).
    // Yine de ilerleyemiyorsa (köşe) yarım saniye yana kaçar.
    private Vector2 BossSteer(Vector2 desired)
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
    private void HoverStep(float speed, float range, float orbit = 1f)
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

    private IEnumerator Hover(float time, float speed, float range, float orbit = 1f)
    {
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            HoverStep(speed, range, orbit);
            yield return null;
        }
        moveVelocity = Vector2.zero;
    }

    // Oyuncuyu görene kadar (en fazla maxTime) sütunun etrafından yaklaşır
    private IEnumerator SeekSight(float maxTime, float speed)
    {
        for (float t = 0f; t < maxTime && !CanSee(body.position); t += Time.deltaTime)
        {
            moveVelocity = BossSteer(ToPlayer.normalized * speed);
            yield return null;
        }
        moveVelocity = Vector2.zero;
    }

    // Saldırı öncesi parlama: beyazla kendi rengi arasında yanıp söner ve hafifçe şişer
    private IEnumerator Warn(float time)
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

    private IEnumerator PhaseLoop()
    {
        if (Solo)
        {
            yield return SoloLoop();
            yield break;
        }
        yield return Drift(1f, 1.2f);
        if (ColorType == EnemyColor.Green) ScatterMines(); // yeşil aşama mayınla açılır
        float mineTimer = MineEvery;
        while (true)
        {
            switch (ColorType)
            {
                case EnemyColor.Red: yield return RedCycle(); break;
                case EnemyColor.Blue: yield return BlueCycle(); break;
                case EnemyColor.Yellow: yield return YellowCycle(); break;
                default:
                    yield return GreenCycle();
                    mineTimer -= SummonEvery;
                    if (mineTimer <= 0f)
                    {
                        mineTimer = MineEvery;
                        ScatterMines();
                    }
                    break;
            }
        }
    }

    // Kırmızı: uyarı çizgisiyle oyuncuya 3 kez hücum, ardından etrafına 8 mermilik halka
    private IEnumerator RedCycle()
    {
        for (int i = 0; i < 3; i++)
        {
            yield return SeekSight(1.2f, 2f); // sütun arkasındaysan önce açı alır
            moveVelocity = Vector2.zero;
            Vector2 dir = ToPlayer.normalized;
            float length = ChargeLength(dir);
            var line = AddLine(ColorType.ToColor(), 0.15f);
            for (float t = 0f; t < ChargeWarn; t += Time.deltaTime)
            {
                // Uyarı sırasında oyuncuyu izler, son 0,2 sn kilitlenir
                if (t < ChargeWarn - 0.2f)
                {
                    dir = ToPlayer.normalized;
                    length = ChargeLength(dir);
                }
                ArenaFx.PlaceLine(line, body.position, body.position + dir * length, 0.15f);
                Color lc = ColorType.ToColor();
                lc.a = Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.9f : 0.35f;
                line.color = lc;
                sprite.color = Mathf.FloorToInt(t * 16f) % 2 == 0 ? Color.white : ColorType.ToColor();
                yield return null;
            }
            RemoveLine(line);
            sprite.color = ColorType.ToColor();

            Sfx.Play(Sfx.Lib?.dash, 0.8f);
            Vector2 start = body.position;
            float maxTime = length / ChargeSpeed + 0.2f;
            for (float t = 0f; t < maxTime && Vector2.Distance(start, body.position) < length; t += Time.deltaTime)
            {
                moveVelocity = dir * ChargeSpeed;
                yield return null;
            }
            moveVelocity = Vector2.zero;
            CameraShake.Shake(0.15f, 0.15f);
            // Durunca oyuncuya doğru 5'li yelpaze
            float aim = Mathf.Atan2(ToPlayer.y, ToPlayer.x) * Mathf.Rad2Deg;
            for (int k = 0; k < ChargeBurst; k++) Shoot(aim + (k - (ChargeBurst - 1) / 2f) * 12f, 7f);
            yield return new WaitForSeconds(ChargeRest);
        }

        yield return Warn(0.5f);
        float offset = UnityEngine.Random.Range(0f, 360f);
        for (int i = 0; i < RingBullets; i++) Shoot(offset + i * 360f / RingBullets, RingSpeed);
        Sfx.Play(Sfx.Lib?.explosion, 0.4f);
        yield return Drift(1.2f, 1.5f);
    }

    // Hücum duvara ya da sütuna kadar gider
    private float ChargeLength(Vector2 dir)
    {
        RaycastHit2D hit = Physics2D.CircleCast(body.position, BodyRadius, dir, 30f, wallMask);
        float d = hit ? hit.distance - 0.1f : 12f;
        return Mathf.Clamp(d, 0f, 14f);
    }

    // Mavi: 3 ince ışının yeri 0,8 sn çizgiyle gösterilir, sonra ateşlenir ve yavaşça döner
    private IEnumerator BlueCycle()
    {
        moveVelocity = Vector2.zero;
        spinDir = -spinDir; // her seferinde ters yöne döner
        float angle = Mathf.Atan2(ToPlayer.y, ToPlayer.x) * Mathf.Rad2Deg + 60f; // ilk ışın oyuncunun yanından geçer
        var beams = new SpriteRenderer[3];
        for (int i = 0; i < 3; i++) beams[i] = AddLine(ColorType.ToColor(), 0.06f);

        Sfx.Play(Sfx.Lib?.dashWarning, 0.6f);
        for (float t = 0f; t < BeamWarn; t += Time.deltaTime)
        {
            Color c = Color.Lerp(ColorType.ToColor(), Color.white, 0.3f);
            c.a = Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.8f : 0.3f;
            PlaceBeams(beams, angle, 0.06f, c);
            sprite.color = Mathf.FloorToInt(t * 16f) % 2 == 0 ? Color.white : ColorType.ToColor();
            yield return null;
        }
        sprite.color = ColorType.ToColor();

        Sfx.Play(Sfx.Lib?.explosion, 0.5f);
        CameraShake.Shake(0.15f, 0.2f);
        float beamShot = BeamShotEvery;
        for (float t = 0f; t < BeamTime; t += Time.deltaTime)
        {
            beamShot -= Time.deltaTime;
            if (beamShot <= 0f)
            {
                beamShot = BeamShotEvery;
                Shoot(Mathf.Atan2(ToPlayer.y, ToPlayer.x) * Mathf.Rad2Deg, 8f); // ışınlar dönerken oyuncuya tek mermi
            }
            angle += BeamSpin * spinDir * Time.deltaTime;
            // Ateşlenince kalınlaşarak açılır
            float w = BeamWidth * Mathf.Clamp01(t / 0.1f);
            PlaceBeams(beams, angle, w, Color.Lerp(ColorType.ToColor(), Color.white, 0.25f));
            HurtPlayerOnBeams(beams, w);
            yield return null;
        }
        foreach (var b in beams) RemoveLine(b);
        yield return Drift(1.4f, 1.2f);
    }

    private void PlaceBeams(SpriteRenderer[] beams, float angle, float width, Color color)
    {
        for (int i = 0; i < beams.Length; i++)
        {
            float a = (angle + i * 120f) * Mathf.Deg2Rad;
            Vector2 dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            // Işın duvara ya da sütuna kadar gider: sütunlar siper olur (GDD 11.1)
            RaycastHit2D hit = Physics2D.Raycast(body.position, dir, 40f, wallMask);
            float length = hit ? hit.distance : 40f;
            ArenaFx.PlaceLine(beams[i], body.position, body.position + dir * length, width);
            beams[i].color = color;
        }
    }

    private void HurtPlayerOnBeams(SpriteRenderer[] beams, float width)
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

    private static float DistanceToSegment(Vector2 p, Vector2 a, Vector2 b)
    {
        Vector2 ab = b - a;
        float k = Mathf.Clamp01(Vector2.Dot(p - a, ab) / Mathf.Max(ab.sqrMagnitude, 0.0001f));
        return Vector2.Distance(p, a + ab * k);
    }

    // Sarı: etrafına dönen mermi sarmalı yağdırır, kolların arasında geçilecek boşluklar kalır
    private IEnumerator YellowCycle()
    {
        yield return Warn(0.6f);
        spinDir = -spinDir;
        float angle = UnityEngine.Random.Range(0f, 360f);
        float shotTimer = 0f;
        for (float t = 0f; t < SpiralTime; t += Time.deltaTime)
        {
            shotTimer -= Time.deltaTime;
            if (shotTimer <= 0f)
            {
                shotTimer += SpiralGap;
                for (int k = 0; k < SpiralArms; k++) Shoot(angle + k * 360f / SpiralArms, SpiralSpeed);
                angle += SpiralStep * spinDir;
            }
            yield return null;
        }
        yield return Drift(1.5f, 1.5f);
    }

    // Yeşil: 4 sn'de bir parlayıp yanına 2 Koşucu çağırır (mayınlar PhaseLoop'ta)
    private IEnumerator GreenCycle()
    {
        yield return Drift(SummonEvery - SummonWarn, 1.3f);
        yield return Warn(SummonWarn);
        var arena = BossArena.Current;
        if (arena != null)
        {
            Vector2 side = Vector2.Perpendicular(ToPlayer.normalized) * (BodyRadius + 0.6f);
            arena.SpawnMinion(body.position + side, ColorType);
            arena.SpawnMinion(body.position - side, ColorType);
            arena.SpawnMinion(body.position - ToPlayer.normalized * (BodyRadius + 0.6f), ColorType);
            float off = UnityEngine.Random.Range(0f, 360f);
            for (int k = 0; k < GreenRing; k++) Shoot(off + k * 360f / GreenRing, 3.5f);
            Sfx.Play(Sfx.Lib?.dashWarning, 0.4f);
        }
    }

    // Arenaya 6 mayın saçar: her biri yanıp sönerek uyarır, sonra patlar (ArenaFx)
    private void ScatterMines(int count = MineCount)
    {
        var fx = ArenaFx.Instance;
        if (fx == null) return;
        Color c = ColorType.ToColor();
        for (int i = 0; i < count; i++)
        {
            Vector2 pos = FreeSpot();
            fx.Flash(body.position, pos, Color.Lerp(c, Color.white, 0.3f), 0.08f, 0.12f);
            fx.DropMine(pos, c, MineArm, damage: 2); // 36 can
        }
        Sfx.Play(Sfx.Lib?.dashWarning, 0.5f);
    }

    // Duvardan, sütundan ve boss'un gövdesinden uzak rastgele bir yer
    private Vector2 FreeSpot()
    {
        Vector2 p = Vector2.zero;
        for (int tries = 0; tries < 20; tries++)
        {
            p = new Vector2(UnityEngine.Random.Range(-arenaHalf.x + 1f, arenaHalf.x - 1f),
                            UnityEngine.Random.Range(-arenaHalf.y + 1f, arenaHalf.y - 1f));
            if (Vector2.Distance(p, body.position) < BodyRadius + 1.5f) continue;
            if (Physics2D.OverlapCircle(p, 0.6f, wallMask) != null) continue;
            break;
        }
        return p;
    }

    // ---------- Renk boss'ları (GDD 11.4, 11.5) ----------
    // Her turda duruma bakıp (mesafe, görüş, yaşayan dron) bir saldırı seçerler; aynı saldırıyı üst üste yapmazlar.

    private float AngleToPlayer => Mathf.Atan2(ToPlayer.y, ToPlayer.x) * Mathf.Rad2Deg;
    private static float AngleOf(Vector2 v) => Mathf.Atan2(v.y, v.x) * Mathf.Rad2Deg;

    private IEnumerator SoloLoop()
    {
        yield return Drift(1f, 1.2f);
        int cycle = 0;
        while (true)
        {
            switch (ColorType)
            {
                case EnemyColor.Red: yield return RamCycle(); break;
                case EnemyColor.Blue: yield return WatcherCycle(cycle); break;
                case EnemyColor.Yellow: yield return HiveCycle(); break;
                default: yield return SporeCycle(cycle); break;
            }
            cycle++;
        }
    }

    // ----- Koç -----
    // Yakındaysan yere vurur, uzaktaysan hücum eder. Hücumdan önce seni göremiyorsa sütunun etrafından açı alır.
    // Gideceğin yere nişan alır. Son hücumda duvara çarparsa sersemler: vurma fırsatı.
    private IEnumerator RamCycle()
    {
        bool close = ToPlayer.magnitude < 4.5f;
        if (close && lastAttack != 1)
        {
            lastAttack = 1;
            yield return RamStomp();
        }
        else
        {
            lastAttack = 0;
            yield return RamCharges();
        }
        yield return Hover(0.9f * Pace, 2.2f, 5f);
    }

    private IEnumerator RamCharges()
    {
        int charges = Rage ? 4 : 3;
        for (int i = 0; i < charges; i++)
        {
            yield return SeekSight(1.5f, 2.5f);
            moveVelocity = Vector2.zero;
            Vector2 dir = RamAim();
            float length = WallDistance(dir);
            var line = AddLine(ColorType.ToColor(), 0.2f);
            float warn = ChargeWarn * (Rage ? 0.8f : 1f) + 0.1f;
            AttackPose(warn + length / RamChargeSpeed + 0.3f); // hücum çizimi
            for (float t = 0f; t < warn; t += Time.deltaTime)
            {
                if (t < warn - 0.2f)
                {
                    dir = RamAim();
                    length = WallDistance(dir);
                }
                if (line != null)
                {
                    ArenaFx.PlaceLine(line, body.position, body.position + dir * length, 0.2f);
                    Color lc = ColorType.ToColor();
                    lc.a = Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.9f : 0.35f;
                    line.color = lc;
                }
                sprite.color = Mathf.FloorToInt(t * 16f) % 2 == 0 ? Color.white : ColorType.ToColor();
                yield return null;
            }
            RemoveLine(line);
            sprite.color = ColorType.ToColor();

            Sfx.Play(Sfx.Lib?.dash, 0.9f);
            Vector2 start = body.position;
            float maxTime = length / RamChargeSpeed + 0.25f;
            for (float t = 0f; t < maxTime && Vector2.Distance(start, body.position) < length; t += Time.deltaTime)
            {
                moveVelocity = dir * RamChargeSpeed;
                yield return null;
            }
            moveVelocity = Vector2.zero;

            bool hitWall = length < 19f;
            Vector2 hitPoint = body.position + dir * BodyRadius;
            CameraShake.Shake(0.25f, 0.35f);
            ArenaFx.Instance?.Explosion(hitPoint, 1.6f, ColorType.ToColor(), 0f);
            float away = AngleOf(-dir);
            for (int k = 0; k < RamWave; k++)
                ShootFrom(hitPoint - dir * 0.4f, away - 80f + k * 160f / (RamWave - 1), 5.5f);

            if (i == charges - 1 && hitWall) yield return Stunned(Rage ? 0.75f : 1.1f);
            else yield return new WaitForSeconds(0.45f * Pace);
        }
    }

    // Kaçış yönünü tahmin eder: hücumun sana varma süresinin bir kısmı kadar ileriye
    private Vector2 RamAim()
    {
        float lead = ToPlayer.magnitude / RamChargeSpeed * 0.7f;
        Vector2 d = Predict(lead) - body.position;
        return d.sqrMagnitude > 0.01f ? d.normalized : ToPlayer.normalized;
    }

    // Sersemleme: durur, sönük renkte titrer
    private IEnumerator Stunned(float time)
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

    private IEnumerator RamStomp()
    {
        yield return Warn(0.6f * Pace + 0.1f);
        float off = UnityEngine.Random.Range(0f, 360f);
        for (int r = 0; r < 2; r++)
        {
            for (int k = 0; k < RamStompRing; k++) Shoot(off + (k + r * 0.5f) * 360f / RamStompRing, 5f);
            CameraShake.Shake(0.2f, 0.25f);
            Sfx.Play(Sfx.Lib?.explosion, 0.5f);
            yield return new WaitForSeconds(0.35f);
        }
    }

    // Gövdenin sığdığı en uzak nokta (duvar ya da sütun)
    private float WallDistance(Vector2 dir)
    {
        RaycastHit2D hit = Physics2D.CircleCast(body.position, BodyRadius * 0.9f, dir, 40f, wallMask);
        return hit ? Mathf.Max(0f, hit.distance - 0.05f) : 20f;
    }

    // ----- Gözcü -----
    // Seni görebildiği bir yere ışınlanır. Nişan alırken saklanırsan atışı bırakıp yandan sana döner.
    // Çok yaklaşırsan hızla uzağa kaçar ve halka atar.
    private bool snipeAborted;

    private IEnumerator WatcherCycle(int cycle)
    {
        if (ToPlayer.magnitude < 4.5f)
        {
            yield return Teleport(0.3f);
            yield return Warn(0.3f);
            float off = UnityEngine.Random.Range(0f, 360f);
            for (int k = 0; k < 12; k++) Shoot(off + k * 30f, 4.5f);
        }
        else yield return Teleport(0.6f);

        int shots = Rage ? 3 : 2;
        for (int i = 0; i < shots; i++)
        {
            if (!CanSee(body.position)) yield return Teleport(0.45f);
            yield return Snipe(Rage ? 3 : 1);
            if (snipeAborted) yield return Teleport(0.45f); // saklandın: yandan döner
            if (ToPlayer.magnitude < 4.5f) break;           // yaklaştın: tur başında kaçar
            yield return new WaitForSeconds(0.35f * Pace);
        }
        if (cycle % 2 == 1 && ToPlayer.magnitude >= 4.5f)
        {
            yield return Warn(0.4f);
            float off = UnityEngine.Random.Range(0f, 360f);
            for (int k = 0; k < 12; k++) Shoot(off + k * 30f, 4.5f);
        }
        yield return new WaitForSeconds(0.4f * Pace);
    }

    private IEnumerator Teleport(float fade)
    {
        moveVelocity = Vector2.zero;
        Vector2 dest = PickPerch();
        Color c = ColorType.ToColor();
        ArenaFx.Instance?.Mark(dest, c, fade, 3f);
        Sfx.Play(Sfx.Lib?.dashWarning, 0.5f);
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

    // Aday yerler: sütun kenarları ve rastgele boş yerler. Seni gören, 6-13 birim uzakta, bulunduğu yerden farklı olan seçilir.
    private Vector2 PickPerch()
    {
        var candidates = new List<Vector2>();
        if (perches != null) candidates.AddRange(perches);
        for (int i = 0; i < 6; i++) candidates.Add(FreeSpot());
        Vector2 best = candidates[0];
        float bestScore = float.NegativeInfinity;
        foreach (var p in candidates)
        {
            if (Vector2.Distance(p, body.position) < 3f) continue;
            if (Physics2D.OverlapCircle(p, BodyRadius, wallMask) != null) continue;
            float d = Vector2.Distance(p, PlayerPos);
            float score = UnityEngine.Random.Range(0f, 3f);
            if (CanSee(p)) score += 10f;
            if (d >= 6f && d <= 13f) score += 5f;
            else if (d < 4f) score -= 10f;
            if (score > bestScore)
            {
                bestScore = score;
                best = p;
            }
        }
        return best;
    }

    // Nişan çizgisi oyuncuyu gecikmeyle izler, son anda kilitlenir ve kalın ışına döner.
    // Nişan sırasında 0,7 sn görüşten çıkarsan atış iptal olur (snipeAborted).
    private IEnumerator Snipe(int count)
    {
        snipeAborted = false;
        moveVelocity = Vector2.zero;
        var beams = new SpriteRenderer[count];
        for (int i = 0; i < count; i++) beams[i] = AddLine(ColorType.ToColor(), 0.05f);
        float aim = AngleToPlayer;
        float aimTime = SnipeAim * Pace + 0.25f;
        AttackPose(aimTime + SnipeFire); // nişan çizimi
        float hidden = 0f;
        Sfx.Play(Sfx.Lib?.dashWarning, 0.6f);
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
    private void PlaceFan(SpriteRenderer[] beams, float angle, float width, Color color)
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

    // ----- Kovan -----
    // 6,5 birim mesafede çevrende döner, saldırırken de hareket eder.
    // Dron azsa sürü salar (gittiğin yöne), uzaktaysan salvo yağdırır, yakındaysan sarmal açar.
    const float HiveRange = 6.5f, HiveSpeed = 2f;

    private IEnumerator HiveCycle()
    {
        float d = ToPlayer.magnitude;
        int drones = BossArena.Current != null ? BossArena.Current.MinionCount : 99;
        int pick;
        if (drones < 2 && lastAttack != 1) pick = 1;
        else if (d < HiveRange - 1f && lastAttack != 2) pick = 2;
        else pick = lastAttack == 0 ? 2 : 0;
        lastAttack = pick;

        if (pick == 0) yield return HiveRain();
        else if (pick == 1) yield return HiveDronesAttack();
        else yield return HiveSpiral();
        yield return Hover(1.1f * Pace, HiveSpeed, HiveRange);
    }

    private IEnumerator HiveRain()
    {
        yield return Warn(0.45f);
        int volleys = Rage ? HiveVolleys + 3 : HiveVolleys;
        for (int v = 0; v < volleys; v++)
        {
            float lead = ToPlayer.magnitude / 6.5f;
            float aim = AngleOf(Predict(lead * 0.8f) - body.position);
            for (int k = 0; k < 5; k++) Shoot(aim + UnityEngine.Random.Range(-28f, 28f), UnityEngine.Random.Range(5.5f, 8f));
            float wait = 0.22f * Pace + 0.04f;
            for (float t = 0f; t < wait; t += Time.deltaTime)
            {
                HoverStep(HiveSpeed * 0.6f, HiveRange);
                yield return null;
            }
        }
        moveVelocity = Vector2.zero;
    }

    // Dronlar gittiğin yönün önüne, yerleri yanıp söndükten sonra çıkar
    private IEnumerator HiveDronesAttack()
    {
        var arena = BossArena.Current;
        if (arena == null) yield break;
        yield return Warn(0.35f);
        int n = Rage ? HiveDrones + 2 : HiveDrones;
        Vector2 ahead = PlayerVel.sqrMagnitude > 1f ? PlayerVel.normalized : -ToPlayer.normalized;
        var spots = new List<Vector2>();
        for (int k = 0; k < n; k++)
        {
            Vector2 p = PlayerPos + Rotate(ahead, (k - (n - 1) / 2f) * 35f) * 4f;
            p.x = Mathf.Clamp(p.x, -arenaHalf.x + 1f, arenaHalf.x - 1f);
            p.y = Mathf.Clamp(p.y, -arenaHalf.y + 1f, arenaHalf.y - 1f);
            if (Physics2D.OverlapCircle(p, 0.5f, wallMask) != null)
                p = body.position + Rotate(Vector2.right, k * 360f / n) * (BodyRadius + 0.7f);
            spots.Add(p);
            ArenaFx.Instance?.Mark(p, ColorType.ToColor(), 0.5f, 1.2f);
        }
        Sfx.Play(Sfx.Lib?.dashWarning, 0.4f);
        for (float t = 0f; t < 0.5f; t += Time.deltaTime)
        {
            HoverStep(HiveSpeed * 0.5f, HiveRange);
            yield return null;
        }
        foreach (var p in spots) arena.SpawnMinion(p, ColorType, drone: true);
        moveVelocity = Vector2.zero;
    }

    private IEnumerator HiveSpiral()
    {
        yield return Warn(0.4f);
        spinDir = -spinDir;
        int arms = Rage ? 4 : 3;
        float angle = UnityEngine.Random.Range(0f, 360f), shotTimer = 0f;
        for (float t = 0f; t < 3f; t += Time.deltaTime)
        {
            shotTimer -= Time.deltaTime;
            if (shotTimer <= 0f)
            {
                shotTimer += SpiralGap;
                for (int k = 0; k < arms; k++) Shoot(angle + k * 360f / arms, SpiralSpeed);
                angle += SpiralStep * spinDir;
            }
            HoverStep(HiveSpeed * 0.4f, HiveRange);
            yield return null;
        }
        moveVelocity = Vector2.zero;
    }

    // ----- Spor -----
    // Yavaşça takip eder (havuzlarının içinden geçer, ona zarar vermez). Havuzları gittiğin yere ve kaçış yollarına atar;
    // durursan etrafını havuzla çevirir. Arada yavaş halka. Ekran karışmasın diye sadece bunlar.
    private IEnumerator SporeCycle(int cycle)
    {
        yield return Hover(1.8f * Pace, 1.3f, 4f, 0.5f);
        yield return Warn(0.5f);
        var fx = ArenaFx.Instance;
        Color c = ColorType.ToColor();
        foreach (var p in SporeTargets(Rage ? SporePools + 1 : SporePools))
        {
            fx?.Flash(body.position, p, Color.Lerp(c, Color.white, 0.3f), 0.08f, 0.12f);
            fx?.AcidPool(p, PoolRadius, PoolDelay, PoolTime, c, playerHealth);
        }
        Sfx.Play(Sfx.Lib?.dashWarning, 0.5f);
        yield return Hover(0.6f, 1.1f, 4f, 0.5f);

        if (cycle % 2 == 1)
        {
            float off = UnityEngine.Random.Range(0f, 360f);
            for (int k = 0; k < 10; k++) Shoot(off + k * 36f, 3.5f);
        }
    }

    // Hareket ediyorsan: varacağın yer, önün ve iki yanın. Duruyorsan: üstün ve etrafında halka.
    private List<Vector2> SporeTargets(int n)
    {
        var list = new List<Vector2>();
        Vector2 v = PlayerVel;
        if (v.magnitude > 1f)
        {
            Vector2 f = v.normalized, side = Vector2.Perpendicular(f);
            list.Add(Predict(PoolDelay + 0.2f));
            list.Add(PlayerPos + f * 4f);
            list.Add(PlayerPos + f * 2f + side * 3f);
            list.Add(PlayerPos + f * 2f - side * 3f);
            list.Add(PlayerPos - f * 3f);
        }
        else
        {
            list.Add(PlayerPos);
            float off = UnityEngine.Random.Range(0f, 360f);
            for (int k = 0; k < 4; k++) list.Add(PlayerPos + Rotate(Vector2.right, off + k * 90f) * 3.4f);
        }
        while (list.Count < n) list.Add(PlayerPos + UnityEngine.Random.insideUnitCircle * 5f);
        if (list.Count > n) list.RemoveRange(n, list.Count - n);
        for (int i = 0; i < list.Count; i++)
        {
            Vector2 p = list[i];
            p.x = Mathf.Clamp(p.x, -arenaHalf.x + 1.5f, arenaHalf.x - 1.5f);
            p.y = Mathf.Clamp(p.y, -arenaHalf.y + 1.5f, arenaHalf.y - 1.5f);
            list[i] = p;
        }
        return list;
    }

    // ---------- Yardımcılar ----------

    private void Shoot(float angleDeg, float speed)
    {
        float a = angleDeg * Mathf.Deg2Rad;
        ShootFrom(body.position + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * BodyRadius, angleDeg, speed);
    }

    private void ShootFrom(Vector2 origin, float angleDeg, float speed)
    {
        var pool = EnemyBulletPool.Instance;
        if (pool == null) return;
        float a = angleDeg * Mathf.Deg2Rad;
        Vector2 dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
        Bullet b = pool.Fire(origin, dir, speed, BossBulletDamage, ColorType.ToColor());
        b.SetLifetime(BulletLife);
    }

    private SpriteRenderer AddLine(Color color, float width)
    {
        if (ArenaFx.Instance == null) return null;
        var line = ArenaFx.Instance.MakeLine(color, width, 7);
        lines.Add(line);
        return line;
    }

    private void RemoveLine(SpriteRenderer line)
    {
        if (line == null) return;
        lines.Remove(line);
        Destroy(line.gameObject);
    }

    private void ClearLines()
    {
        foreach (var l in lines)
            if (l != null) Destroy(l.gameObject);
        lines.Clear();
    }
}
