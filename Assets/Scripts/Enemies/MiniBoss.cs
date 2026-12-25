using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Ara boss (GDD 9.4): eski renk boss'larının (Koç, Gözcü, Kovan, Spor) hafif hâli, normal arenada.
// Bekçi gibi doğar (Bekçi canının 2 katı, itilmez), öfke yok, saldırılar eski hâlinden %30 seyrek.
// Rengi dalganın rengi; rengine göre davranır: kırmızı Koç, mavi Gözcü, sarı Kovan, yeşil Spor.
// Saldırı yerleri oyuncunun çevresiyle sınırlı (arena büyük, kamera takip eder).
public class MiniBoss : Enemy
{
    const float Pace = 1.3f;              // %30 seyrek
    const float BulletDamage = 1.5f;      // mermi başına (1 birim = 10 can)
    const float BulletLife = 3.5f;
    const float ChargeWarn = 0.6f, ChargeSpeed = 13f, ChargeMax = 10f;
    const float SnipeAim = 1.1f, SnipeLock = 0.25f, SnipeFire = 0.35f, SnipeWidth = 0.5f;
    const float HiveRange = 6f, HiveSpeed = 2f;
    const float PoolRadius = 1.4f, PoolDelay = 0.8f, PoolTime = 4f;
    const int MaxDrones = 2;

    // Çizim: her renk için bekleme kareleri ve saldırı kareleri (eski boss çizimleri)
    [SerializeField] private Sprite[] ramFrames, watcherFrames, hiveFrames, sporeFrames;
    [SerializeField] private int idleCount = 2;

    private Vector2 moveVelocity;
    private PlayerHealth playerHealth;
    private Rigidbody2D playerBody;
    private readonly List<SpriteRenderer> lines = new List<SpriteRenderer>();
    private readonly List<Enemy> drones = new List<Enemy>();
    private float attackPoseUntil, animTimer;
    private bool stunned;
    private int lastAttack = -1;
    private static int wallMask, moveMask; // moveMask: çukur da engel (yer seçimi, hücum yolu)

    public string DisplayName => ColorType switch
    {
        EnemyColor.Red => Loc.T("KOÇ", "RAM"),
        EnemyColor.Blue => Loc.T("GÖZCÜ", "WATCHER"),
        EnemyColor.Yellow => Loc.T("KOVAN", "HIVE"),
        _ => Loc.T("SPOR", "SPORE"),
    };

    // 0.67: üst kademe (eski boss'lar) Bekçiden %25 büyük: "başka seviye" görünsün
    protected override float SizeFactor => 1.25f;

    private float BodyRadius => 0.45f * BaseSize.x;
    private Vector2 PlayerPos => target != null ? (Vector2)target.position : body.position;
    private Vector2 ToPlayer => PlayerPos - body.position;
    private Vector2 PlayerVel => playerBody != null ? playerBody.linearVelocity : Vector2.zero;
    private Vector2 Predict(float t) => PlayerPos + PlayerVel * t;

    protected override void OnSpawn()
    {
        if (wallMask == 0) { wallMask = LayerMask.GetMask("Wall"); moveMask = LayerMask.GetMask("Wall", "Pit"); }
        if (target != null)
        {
            target.TryGetComponent(out playerHealth);
            target.TryGetComponent(out playerBody);
        }
        moveVelocity = Vector2.zero;
        stunned = false;
        lastAttack = -1;
        drones.Clear();
        StopAllCoroutines();
        StartCoroutine(Loop());
    }

    protected override void OnDeath()
    {
        StopAllCoroutines();
        ClearLines();
    }

    private void OnDestroy() => ClearLines();

    protected override void Move() => body.linearVelocity = moveVelocity;

    protected override void OnUpdate()
    {
        var frames = ColorType switch
        {
            EnemyColor.Red => ramFrames,
            EnemyColor.Blue => watcherFrames,
            EnemyColor.Yellow => hiveFrames,
            _ => sporeFrames,
        };
        if (frames == null || frames.Length == 0) return;
        animTimer += Time.deltaTime;
        // Koç: bekleme, hücum, sersemleme (son kare). Diğerleri: bekleme ve saldırı kareleri.
        int attackCount = frames.Length - idleCount - (ColorType == EnemyColor.Red ? 1 : 0);
        int f;
        if (stunned && ColorType == EnemyColor.Red) f = frames.Length - 1;
        else if (Time.time < attackPoseUntil && attackCount > 0) f = idleCount + Mathf.FloorToInt(animTimer / 0.15f) % attackCount;
        else f = Mathf.FloorToInt(animTimer / 0.4f) % Mathf.Max(1, idleCount);
        if (f < frames.Length && frames[f] != null) sprite.sprite = frames[f];
    }

    private void AttackPose(float time) => attackPoseUntil = Mathf.Max(attackPoseUntil, Time.time + time);

    private IEnumerator Loop()
    {
        // Belirme bitene kadar bekler
        yield return new WaitForSeconds(1.2f);
        int cycle = 0;
        while (IsAlive)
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

    // ---------- Koç: yakınsa yere vurur, uzaksa 2 hücum; son hücum duvara çarparsa sersemler ----------

    private IEnumerator RamCycle()
    {
        if (ToPlayer.magnitude < 4f && lastAttack != 1)
        {
            lastAttack = 1;
            yield return Stomp();
        }
        else
        {
            lastAttack = 0;
            yield return Charges(2);
        }
        yield return Hover(1.2f * Pace, 2f, 5f);
    }

    private IEnumerator Charges(int count)
    {
        for (int i = 0; i < count; i++)
        {
            moveVelocity = Vector2.zero;
            Vector2 dir = Aim(ChargeSpeed);
            float length = PathLength(dir);
            var line = AddLine(0.2f);
            AttackPose(ChargeWarn + length / ChargeSpeed + 0.3f);
            for (float t = 0f; t < ChargeWarn; t += Time.deltaTime)
            {
                if (t < ChargeWarn - 0.2f) { dir = Aim(ChargeSpeed); length = PathLength(dir); }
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

            Sfx.Play(Sfx.Lib?.dash, 0.8f);
            Vector2 start = body.position;
            for (float t = 0f; t < length / ChargeSpeed + 0.25f && Vector2.Distance(start, body.position) < length; t += Time.deltaTime)
            {
                moveVelocity = dir * ChargeSpeed;
                yield return null;
            }
            moveVelocity = Vector2.zero;

            bool hitWall = length < ChargeMax - 0.1f;
            if (hitWall)
            {
                Vector2 hit = body.position + dir * BodyRadius;
                CameraShake.Shake(0.2f, 0.3f);
                ArenaFx.Instance?.Explosion(hit, 1.4f, ColorType.ToColor(), 0f);
                float away = AngleOf(-dir);
                for (int k = 0; k < 5; k++) ShootFrom(hit - dir * 0.4f, away - 60f + k * 30f, 5f);
            }
            if (i == count - 1 && hitWall) yield return Stunned(1.2f);
            else yield return new WaitForSeconds(0.5f * Pace);
        }
    }

    private IEnumerator Stomp()
    {
        yield return Warn(0.7f);
        float off = Random.Range(0f, 360f);
        for (int k = 0; k < 10; k++) Shoot(off + k * 36f, 4.5f);
        CameraShake.Shake(0.2f, 0.25f);
        Sfx.Play(Sfx.Lib?.explosion, 0.5f);
    }

    private IEnumerator Stunned(float time)
    {
        moveVelocity = Vector2.zero;
        stunned = true;
        AttackPose(time);
        Color dim = Color.Lerp(ColorType.ToColor(), Color.gray, 0.5f);
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            sprite.color = Mathf.FloorToInt(t * 8f) % 2 == 0 ? dim : ColorType.ToColor();
            yield return null;
        }
        stunned = false;
        sprite.color = ColorType.ToColor();
    }

    // ---------- Gözcü: oyuncuyu gören bir yere ışınlanır, tek nişanlı ışın; yakınsa kaçıp halka atar ----------

    private IEnumerator WatcherCycle(int cycle)
    {
        if (ToPlayer.magnitude < 4f)
        {
            yield return Teleport(0.35f);
            yield return Warn(0.35f);
            Ring(10, 4f);
        }
        else yield return Teleport(0.6f);
        yield return Snipe();
        if (cycle % 2 == 1)
        {
            yield return Warn(0.4f);
            Ring(10, 4f);
        }
        yield return Hover(1.3f * Pace, 1.2f, 7f);
    }

    private IEnumerator Teleport(float fade)
    {
        moveVelocity = Vector2.zero;
        Vector2 dest = PickPerch();
        Color c = ColorType.ToColor();
        ArenaFx.Instance?.Mark(dest, c, fade, 2.2f);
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

    // Oyuncunun 5-8 birim çevresinde, duvarsız ve oyuncuyu gören bir yer
    private Vector2 PickPerch()
    {
        Vector2 best = body.position;
        float bestScore = float.NegativeInfinity;
        for (int i = 0; i < 12; i++)
        {
            Vector2 p = PlayerPos + Random.insideUnitCircle.normalized * Random.Range(5f, 8f);
            if (WaveSpawner.Instance != null) p = WaveSpawner.Instance.ClampToArena(p);
            if (Physics2D.OverlapCircle(p, BodyRadius, moveMask) != null) continue;
            float score = Random.Range(0f, 2f);
            if (CanSee(p)) score += 10f;
            if (Vector2.Distance(p, PlayerPos) < 4f) score -= 10f;
            if (score > bestScore) { bestScore = score; best = p; }
        }
        return best;
    }

    private IEnumerator Snipe()
    {
        moveVelocity = Vector2.zero;
        var beam = AddLine(0.05f);
        float aim = AngleOf(ToPlayer);
        float aimTime = SnipeAim * Pace;
        AttackPose(aimTime + SnipeFire);
        Sfx.Play(Sfx.Lib?.dashWarning, 0.6f);
        for (float t = 0f; t < aimTime; t += Time.deltaTime)
        {
            bool locked = t >= aimTime - SnipeLock;
            if (!locked) aim = Mathf.MoveTowardsAngle(aim, AngleOf(ToPlayer), 100f * Time.deltaTime);
            Color c = Color.Lerp(ColorType.ToColor(), Color.white, 0.3f);
            c.a = locked ? (Mathf.FloorToInt(t * 20f) % 2 == 0 ? 1f : 0.4f) : 0.55f;
            PlaceBeam(beam, aim, 0.05f, c);
            sprite.color = locked && Mathf.FloorToInt(t * 16f) % 2 == 0 ? Color.white : ColorType.ToColor();
            yield return null;
        }
        sprite.color = ColorType.ToColor();
        Sfx.Play(Sfx.Lib?.explosion, 0.4f);
        CameraShake.Shake(0.1f, 0.15f);
        bool hit = false;
        for (float t = 0f; t < SnipeFire; t += Time.deltaTime)
        {
            float w = SnipeWidth * (1f - 0.6f * t / SnipeFire);
            Vector2 end = PlaceBeam(beam, aim, w, Color.Lerp(ColorType.ToColor(), Color.white, 0.4f));
            if (!hit && playerHealth != null && NearSegment(PlayerPos, body.position, end, w * 0.5f + 0.2f))
            {
                hit = true;
                playerHealth.TakeHit(PlayerHealth.AcidHp, end - body.position);
            }
            yield return null;
        }
        RemoveLine(beam);
    }

    private Vector2 PlaceBeam(SpriteRenderer beam, float angle, float width, Color color)
    {
        float a = angle * Mathf.Deg2Rad;
        Vector2 dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
        RaycastHit2D hit = Physics2D.Raycast(body.position, dir, 20f, wallMask);
        Vector2 end = body.position + dir * (hit ? hit.distance : 20f);
        if (beam != null)
        {
            ArenaFx.PlaceLine(beam, body.position, end, width);
            beam.color = color;
        }
        return end;
    }

    // ---------- Kovan: oyuncunun çevresinde döner; salvo, sarmal ve en fazla 2 dron ----------

    private IEnumerator HiveCycle()
    {
        drones.RemoveAll(d => d == null || !d.IsAlive);
        int pick;
        if (drones.Count < MaxDrones && lastAttack != 1) pick = 1;
        else if (ToPlayer.magnitude < HiveRange - 1f && lastAttack != 2) pick = 2;
        else pick = lastAttack == 0 ? 2 : 0;
        lastAttack = pick;
        if (pick == 0) yield return Rain();
        else if (pick == 1) yield return Drones();
        else yield return Spiral();
        yield return Hover(1.3f * Pace, HiveSpeed, HiveRange);
    }

    private IEnumerator Rain()
    {
        yield return Warn(0.45f);
        for (int v = 0; v < 4; v++)
        {
            float aim = AngleOf(Predict(ToPlayer.magnitude / 6.5f * 0.8f) - body.position);
            for (int k = 0; k < 4; k++) Shoot(aim + Random.Range(-25f, 25f), Random.Range(5f, 7f));
            for (float t = 0f; t < 0.3f * Pace; t += Time.deltaTime)
            {
                HoverStep(HiveSpeed * 0.6f, HiveRange);
                yield return null;
            }
        }
        moveVelocity = Vector2.zero;
    }

    private IEnumerator Drones()
    {
        var spawner = WaveSpawner.Instance;
        if (spawner == null) yield break;
        yield return Warn(0.35f);
        int n = MaxDrones - drones.Count;
        Vector2 ahead = PlayerVel.sqrMagnitude > 1f ? PlayerVel.normalized : -ToPlayer.normalized;
        var spots = new List<Vector2>();
        for (int k = 0; k < n; k++)
        {
            Vector2 p = spawner.ClampToArena(PlayerPos + Rotate(ahead, (k - (n - 1) / 2f) * 40f) * 4f);
            if (Physics2D.OverlapCircle(p, 0.5f, moveMask) != null) p = body.position + Rotate(Vector2.right, k * 180f) * (BodyRadius + 0.7f);
            spots.Add(p);
            ArenaFx.Instance?.Mark(p, ColorType.ToColor(), 0.5f, 1.2f);
        }
        Sfx.Play(Sfx.Lib?.dashWarning, 0.4f);
        for (float t = 0f; t < 0.5f; t += Time.deltaTime)
        {
            HoverStep(HiveSpeed * 0.5f, HiveRange);
            yield return null;
        }
        foreach (var p in spots)
        {
            var m = spawner.SpawnMinion(p, ColorType);
            if (m != null) drones.Add(m);
        }
        moveVelocity = Vector2.zero;
    }

    private IEnumerator Spiral()
    {
        yield return Warn(0.4f);
        float angle = Random.Range(0f, 360f), shotTimer = 0f, spin = Random.value < 0.5f ? 1f : -1f;
        for (float t = 0f; t < 2.4f; t += Time.deltaTime)
        {
            shotTimer -= Time.deltaTime;
            if (shotTimer <= 0f)
            {
                shotTimer += 0.16f;
                for (int k = 0; k < 3; k++) Shoot(angle + k * 120f, 4.5f);
                angle += 13f * spin;
            }
            HoverStep(HiveSpeed * 0.4f, HiveRange);
            yield return null;
        }
        moveVelocity = Vector2.zero;
    }

    // ---------- Spor: yavaşça takip eder, asit havuzlarını oyuncunun yoluna atar, arada yavaş halka ----------

    private IEnumerator SporeCycle(int cycle)
    {
        yield return Hover(2f * Pace, 1.3f, 4f, 0.5f);
        yield return Warn(0.5f);
        Color c = ColorType.ToColor();
        var fx = ArenaFx.Instance;
        foreach (var p in SporeTargets(3))
        {
            fx?.Flash(body.position, p, Color.Lerp(c, Color.white, 0.3f), 0.08f, 0.12f);
            fx?.AcidPool(p, PoolRadius, PoolDelay, PoolTime, c, playerHealth);
        }
        Sfx.Play(Sfx.Lib?.dashWarning, 0.5f);
        yield return Hover(0.7f, 1.1f, 4f, 0.5f);
        if (cycle % 2 == 1) Ring(8, 3.5f);
    }

    private List<Vector2> SporeTargets(int n)
    {
        var list = new List<Vector2>();
        Vector2 v = PlayerVel;
        if (v.magnitude > 1f)
        {
            Vector2 f = v.normalized, side = Vector2.Perpendicular(f);
            list.Add(Predict(PoolDelay + 0.2f));
            list.Add(PlayerPos + f * 2f + side * 3f);
            list.Add(PlayerPos + f * 2f - side * 3f);
        }
        else
        {
            list.Add(PlayerPos);
            float off = Random.Range(0f, 360f);
            for (int k = 0; k < 2; k++) list.Add(PlayerPos + Rotate(Vector2.right, off + k * 180f) * 3f);
        }
        if (list.Count > n) list.RemoveRange(n, list.Count - n);
        var spawner = WaveSpawner.Instance;
        for (int i = 0; i < list.Count && spawner != null; i++) list[i] = spawner.ClampToArena(list[i]);
        return list;
    }

    // ---------- Yardımcılar ----------

    // Oyuncunun çevresinde range uzaklıkta döner
    private IEnumerator Hover(float time, float speed, float range, float orbit = 1f)
    {
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            HoverStep(speed, range, orbit);
            yield return null;
        }
        moveVelocity = Vector2.zero;
    }

    private void HoverStep(float speed, float range, float orbit = 1f)
    {
        Vector2 to = ToPlayer;
        float d = to.magnitude;
        Vector2 dir = d > 0.01f ? to / d : Vector2.right;
        Vector2 radial = dir * Mathf.Clamp(d - range, -1f, 1f);
        Vector2 tangent = Vector2.Perpendicular(dir) * orbit;
        moveVelocity = Steer((radial + tangent).normalized) * speed * SpeedMultiplier;
    }

    private IEnumerator Warn(float time)
    {
        moveVelocity = Vector2.zero;
        AttackPose(time + 0.2f);
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            sprite.color = Mathf.FloorToInt(t * 16f) % 2 == 0 ? Color.white : ColorType.ToColor();
            yield return null;
        }
        sprite.color = ColorType.ToColor();
    }

    private Vector2 Aim(float speed)
    {
        Vector2 d = Predict(ToPlayer.magnitude / speed * 0.6f) - body.position;
        return d.sqrMagnitude > 0.01f ? d.normalized : Vector2.right;
    }

    private float PathLength(Vector2 dir)
    {
        RaycastHit2D hit = Physics2D.CircleCast(body.position, BodyRadius * 0.9f, dir, ChargeMax, moveMask);
        return hit ? Mathf.Max(0f, hit.distance - 0.05f) : ChargeMax;
    }

    private bool CanSee(Vector2 from) => !Physics2D.Linecast(from, PlayerPos, wallMask);

    private static bool NearSegment(Vector2 p, Vector2 a, Vector2 b, float r)
    {
        Vector2 seg = b - a;
        float t = Mathf.Clamp01(Vector2.Dot(p - a, seg) / Mathf.Max(seg.sqrMagnitude, 0.001f));
        return (p - (a + seg * t)).sqrMagnitude < r * r;
    }

    private void Ring(int count, float speed)
    {
        float off = Random.Range(0f, 360f);
        for (int k = 0; k < count; k++) Shoot(off + k * 360f / count, speed);
    }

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
        Bullet b = pool.Fire(origin, new Vector2(Mathf.Cos(a), Mathf.Sin(a)), speed, BulletDamage, ColorType, BulletArt.Crescent + (int)ColorType);
        b.SetLifetime(BulletLife);
    }

    private SpriteRenderer AddLine(float width)
    {
        if (ArenaFx.Instance == null) return null;
        var line = ArenaFx.Instance.MakeLine(ColorType.ToColor(), width, 7);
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
        foreach (var l in lines) if (l != null) Destroy(l.gameObject);
        lines.Clear();
    }

    private static float AngleOf(Vector2 v) => Mathf.Atan2(v.y, v.x) * Mathf.Rad2Deg;
    private static Vector2 Rotate(Vector2 v, float deg) => (Vector2)(Quaternion.Euler(0f, 0f, deg) * v);
}
