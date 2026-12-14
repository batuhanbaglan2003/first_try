using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Final boss, çalışma adı Çekirdek (GDD 11.2). Arenanın ortasında 48x48.
// Dört aşaması var, her aşamada bir renge bürünür: kırmızı, mavi, sarı, yeşil. Her aşama 6000 can: gelişmiş silahla ~40 sn, gelişmemişle birkaç dakika (oyuncu önce arenada güçlenmeli).
// Hasar: sadece o anki rengindeki renkli silah vurur (1,5 kat, Bullet.ApplyHit verir); diğer her şey engellenir.
// Turda o renkte silah yoksa diğer her şey %50 vurur (savaş kilitlenmesin).
// Aşama değişimi: 1,5 sn beyaz parlar ve dokunulmaz olur, sonra yeni rengine geçer.
// Saldırıların hepsi uyarılıdır (GDD 8: uyarısız hasar yok).
public class FinalBoss : Enemy
{
    static readonly EnemyColor[] Phases = { EnemyColor.Red, EnemyColor.Blue, EnemyColor.Yellow, EnemyColor.Green };
    public static int PhaseCount => Phases.Length;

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

    // Sahnedeki boss (can barı için)
    public static FinalBoss Current { get; private set; }

    public int Phase { get; private set; }
    public bool Transitioning { get; private set; }
    public bool Started { get; private set; }

    // Bütün savaşın kalan canı (0-1): biten aşamalar boş, sonrakiler dolu
    public float TotalHealthRatio => (PhaseCount - 1 - Phase + HealthRatio) / PhaseCount;

    // Yeni aşama başlayınca (ilki dahil): BossArena ortada rengini yazar
    public event Action<EnemyColor> PhaseStarted;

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
        moveVelocity = Vector2.zero;
        playerHealth = target != null ? target.GetComponent<PlayerHealth>() : null;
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
        if (colorBonus) return amount;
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
        if (Phase >= PhaseCount - 1) return false;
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
        EnemyColor next = Phases[Phase + 1];
        for (float t = 0f; t < TransitionTime; t += Time.deltaTime)
        {
            float k = t / TransitionTime;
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
    }

    private Vector2 ToPlayer => target != null ? (Vector2)target.position - body.position : Vector2.down;

    // Oyuncuya doğru yavaşça yürür (saldırı aralarında)
    private IEnumerator Drift(float time, float speed)
    {
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            Vector2 d = ToPlayer;
            moveVelocity = d.magnitude > 3f ? d.normalized * speed : Vector2.zero;
            yield return null;
        }
        moveVelocity = Vector2.zero;
    }

    // Saldırı öncesi parlama: beyazla kendi rengi arasında yanıp söner ve hafifçe şişer
    private IEnumerator Warn(float time)
    {
        moveVelocity = Vector2.zero;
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
    private void ScatterMines()
    {
        var fx = ArenaFx.Instance;
        if (fx == null) return;
        Color c = ColorType.ToColor();
        for (int i = 0; i < MineCount; i++)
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

    // ---------- Yardımcılar ----------

    private void Shoot(float angleDeg, float speed)
    {
        var pool = EnemyBulletPool.Instance;
        if (pool == null) return;
        float a = angleDeg * Mathf.Deg2Rad;
        Vector2 dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
        Bullet b = pool.Fire(body.position + dir * BodyRadius, dir, speed, BossBulletDamage, ColorType.ToColor());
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
