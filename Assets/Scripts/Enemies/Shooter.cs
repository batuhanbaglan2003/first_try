using UnityEngine;

// Nişancı: oyuncuyla 7 birim mesafe korur. 2,2 sn'de bir 0,3 sn beyaz yanıp söner,
// sonra oyuncunun gideceği yere 3 mermilik seri atar (GDD 8).
// Bekçi hâli: her mermi 5'li yelpaze (GDD 8.1).
// Bekçi numarası (0.56): 6 sn'de bir durur, gideceğin yerin bir yanından öbür yanına 80° tarayan ışın atar
// (0,7 sn başlangıç çizgisi yanıp söner, 0,9 sn tarar, duvarda durur).
public class Shooter : Enemy
{
    const float DistanceBand = 0.5f; // bu aralıkta yerinde durur, titremesin diye
    const float GuardianFan = 14f;   // yelpazede mermiler arası açı

    private ShooterData Stats => (ShooterData)data;
    private float fireTimer;
    private int burstLeft;
    private float burstTimer;
    private Rigidbody2D targetBody;
    private float strafeSide = 1f, strafeTimer;
    private static int wallMaskS;
    const float SweepEvery = 6f, SweepWarn = 0.7f, SweepTime = 0.9f, SweepArc = 80f, SweepWidth = 0.35f;
    private float sweepTimer, sweepT = -1f, sweepFrom, sweepDir;
    private bool sweepHit;
    private SpriteRenderer sweepLine;
    private PlayerHealth playerHealth;

    public override float ActionProgress => burstLeft > 0 ? 0f : -1f;
    public override float WarnProgress => sweepT >= 0f && sweepT < SweepWarn ? sweepT / SweepWarn
        : burstLeft == 0 && fireTimer > 0f && fireTimer <= Stats.warnTime ? 1f - fireTimer / Stats.warnTime : -1f;

    protected override void OnSpawn()
    {
        fireTimer = Stats.fireInterval * Random.Range(0.6f, 1f);
        burstLeft = 0;
        targetBody = target != null ? target.GetComponent<Rigidbody2D>() : null;
        playerHealth = target != null ? target.GetComponent<PlayerHealth>() : null;
        sweepTimer = SweepEvery * 0.6f;
        EndSweep();
    }

    protected override void OnDeath() => EndSweep();
    private void OnDestroy() => EndSweep();

    private void EndSweep()
    {
        sweepT = -1f;
        if (sweepLine != null) Destroy(sweepLine.gameObject);
        sweepLine = null;
    }

    // Tarama ışını (Bekçi). true dönerse bu karede başka hareket yok.
    private bool Sweep()
    {
        if (sweepT < 0f)
        {
            sweepTimer -= Time.fixedDeltaTime;
            if (sweepTimer > 0f || burstLeft > 0 || ArenaFx.Instance == null) return false;
            if (Physics2D.Linecast(body.position, target.position, wallMaskS).collider != null) return false;
            // Gideceğin yerin bir yanından başlar, öbür yanına geçer
            Vector2 aim = AimDirection();
            float center = Mathf.Atan2(aim.y, aim.x) * Mathf.Rad2Deg;
            sweepDir = Random.value < 0.5f ? 1f : -1f;
            sweepFrom = center - sweepDir * SweepArc / 2f;
            sweepT = 0f;
            sweepHit = false;
            sweepLine = ArenaFx.Instance.MakeLine(ColorType.ToColor(), 0.06f, 7);
            Sfx.Play(Sfx.Lib?.dashWarning, 0.6f);
        }
        sweepT += Time.fixedDeltaTime;
        body.linearVelocity = Vector2.zero;
        Color c = ColorType.ToColor();
        float angle, width;
        if (sweepT < SweepWarn)
        {
            angle = sweepFrom;
            width = 0.06f;
            c.a = Mathf.FloorToInt(sweepT * 14f) % 2 == 0 ? 0.85f : 0.3f;
            sprite.color = Mathf.FloorToInt(sweepT * 16f) % 2 == 0 ? Color.white : ColorType.ToColor();
        }
        else
        {
            float k = (sweepT - SweepWarn) / SweepTime;
            if (k >= 1f)
            {
                EndSweep();
                sprite.color = ColorType.ToColor();
                sweepTimer = SweepEvery;
                fireTimer = Mathf.Max(fireTimer, 0.8f);
                return false;
            }
            angle = sweepFrom + sweepDir * SweepArc * k;
            width = SweepWidth;
            c = Color.Lerp(c, Color.white, 0.4f);
            sprite.color = ColorType.ToColor();
        }
        float r = angle * Mathf.Deg2Rad;
        Vector2 d = new Vector2(Mathf.Cos(r), Mathf.Sin(r));
        RaycastHit2D wall = Physics2D.Raycast(body.position, d, 30f, wallMaskS);
        Vector2 end = body.position + d * (wall ? wall.distance : 30f);
        ArenaFx.PlaceLine(sweepLine, body.position, end, width);
        sweepLine.color = c;
        if (width > 0.1f && !sweepHit && playerHealth != null)
        {
            Vector2 p = target.position, ab = end - body.position;
            float t = Mathf.Clamp01(Vector2.Dot(p - body.position, ab) / Mathf.Max(ab.sqrMagnitude, 0.0001f));
            if (Vector2.Distance(p, body.position + ab * t) < width / 2f + 0.3f)
            {
                sweepHit = true; // tarama başına bir kez
                playerHealth.TakeHit(PlayerHealth.ExplosionHp, p - body.position);
            }
        }
        return true;
    }

    protected override void Move()
    {
        Vector2 toPlayer = (Vector2)target.position - body.position;
        float distance = toPlayer.magnitude;
        Vector2 dir = toPlayer / Mathf.Max(distance, 0.001f);
        float speed = data.moveSpeed * SpeedMultiplier;

        if (wallMaskS == 0) wallMaskS = LayerMask.GetMask("Wall", "Pit"); // 0.67: çukur görüşü ve ışını keser
        if (IsGuardian && Sweep()) return;
        // Görüş hattı duvarla kapalıysa oyuncuyu görebileceği yere yürür, o sırada ateş etmez
        bool blocked = Physics2D.Linecast(body.position, target.position, wallMaskS).collider != null;
        strafeTimer -= Time.fixedDeltaTime;
        if (strafeTimer <= 0f)
        {
            strafeTimer = Random.Range(1.2f, 2.4f);
            if (Random.value < 0.6f) strafeSide = -strafeSide;
        }
        Vector2 strafe = Vector2.Perpendicular(dir) * strafeSide;
        Vector2 v;
        if (blocked) v = Steer(dir) * speed;
        else if (distance > Stats.keepDistance + DistanceBand) v = Steer((dir + strafe * 0.3f).normalized) * speed;
        else if (distance < Stats.keepDistance - DistanceBand) v = Steer((-dir + strafe * 0.4f).normalized) * speed * 1.1f; // geri çekilir
        else v = Steer(strafe) * speed * 0.55f; // mesafedeyken yan yan kayar, sabit hedef olmaz
        body.linearVelocity = Separate(v, speed);
        if (blocked && burstLeft == 0 && fireTimer < Stats.warnTime + 0.1f) fireTimer = Stats.warnTime + 0.1f;

        if (burstLeft > 0)
        {
            burstTimer -= Time.fixedDeltaTime;
            if (burstTimer <= 0f)
            {
                FireAt(AimDirection());
                burstLeft--;
                burstTimer = Stats.burstGap;
            }
            return;
        }

        fireTimer -= Time.fixedDeltaTime;
        if (fireTimer <= Stats.warnTime && fireTimer > 0f)
            sprite.color = Mathf.FloorToInt(fireTimer * 20f) % 2 == 0 ? Color.white : ColorType.ToColor();
        if (fireTimer <= 0f)
        {
            sprite.color = ColorType.ToColor();
            fireTimer = Stats.fireInterval;
            burstLeft = IsElite ? 1 : Stats.burstCount; // güçlü tür: 3'lü seri yerine tek 5'li yelpaze (GDD 0.44)
            burstTimer = 0f;
        }
    }

    // Oyuncunun hızına göre biraz önüne nişan alır
    private Vector2 AimDirection()
    {
        Vector2 aim = target.position;
        if (targetBody != null) aim += targetBody.linearVelocity * Stats.leadTime;
        Vector2 d = aim - body.position;
        return d.sqrMagnitude > 0.001f ? d.normalized : Vector2.right;
    }

    public override Vector2 AimPoint => target != null ? body.position + AimDirection() * 5f : base.AimPoint;

    private void FireAt(Vector2 dir)
    {
        NotifyFired();
        var pool = EnemyBulletPool.Instance;
        if (pool == null) return;
        int n = IsGuardian || IsElite ? 5 : 1;
        float baseAngle = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg;
        for (int i = 0; i < n; i++)
        {
            float a = (baseAngle + (i - (n - 1) / 2f) * GuardianFan) * Mathf.Deg2Rad;
            pool.Fire(body.position + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * 0.7f * BodyScale, new Vector2(Mathf.Cos(a), Mathf.Sin(a)), Stats.bulletSpeed, Stats.bulletDamage, ColorType.ToColor());
        }
    }
}
