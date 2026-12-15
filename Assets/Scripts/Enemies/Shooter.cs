using UnityEngine;

// Nişancı: oyuncuyla 7 birim mesafe korur. 2,2 sn'de bir 0,3 sn beyaz yanıp söner,
// sonra oyuncunun gideceği yere 3 mermilik seri atar (GDD 8).
// Bekçi hâli: her mermi 5'li yelpaze (GDD 8.1).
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

    public override float ActionProgress => burstLeft > 0 ? 0f : -1f;

    protected override void OnSpawn()
    {
        fireTimer = Stats.fireInterval * Random.Range(0.6f, 1f);
        burstLeft = 0;
        targetBody = target != null ? target.GetComponent<Rigidbody2D>() : null;
    }

    protected override void Move()
    {
        Vector2 toPlayer = (Vector2)target.position - body.position;
        float distance = toPlayer.magnitude;
        Vector2 dir = toPlayer / Mathf.Max(distance, 0.001f);
        float speed = data.moveSpeed * SpeedMultiplier;

        if (wallMaskS == 0) wallMaskS = LayerMask.GetMask("Wall");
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
