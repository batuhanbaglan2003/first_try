using UnityEngine;

// Nişancı: oyuncuyla 6 birim mesafe korur, 2 sn'de bir oyuncuya mermi atar (GDD 8).
public class Shooter : Enemy
{
    const float DistanceBand = 0.5f; // bu aralıkta yerinde durur, titremesin diye

    private ShooterData Stats => (ShooterData)data;
    private float fireTimer;

    protected override void OnSpawn()
    {
        fireTimer = Stats.fireInterval;
    }

    protected override void Move()
    {
        Vector2 toPlayer = (Vector2)target.position - body.position;
        float distance = toPlayer.magnitude;
        Vector2 dir = toPlayer / Mathf.Max(distance, 0.001f);

        if (distance > Stats.keepDistance + DistanceBand) body.linearVelocity = Steer(dir) * data.moveSpeed * SpeedMultiplier;
        else if (distance < Stats.keepDistance - DistanceBand) body.linearVelocity = Steer(-dir) * data.moveSpeed * SpeedMultiplier;
        else body.linearVelocity = Vector2.zero;

        fireTimer -= Time.fixedDeltaTime;
        if (fireTimer <= 0f)
        {
            fireTimer = Stats.fireInterval;
            EnemyBulletPool.Instance?.Fire(body.position, dir, Stats.bulletSpeed, Stats.bulletDamage, ColorType.ToColor());
        }
    }
}
