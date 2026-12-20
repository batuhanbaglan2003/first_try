using UnityEngine;

// Koşucu: düz oyuncuya koşar (GDD 8).
// Bekçi hâli: 3 sn'de bir 0,3 sn beyaz yanıp söner, sonra kısa bir atılma yapar (GDD 8.1).
// Bekçi numarası (0.56): 3,5 sn'de bir arkasına yavru Koşucu bırakır (aynı anda en fazla 4).
public class Runner : Enemy
{
    const float GuardianDashEvery = 1.8f, GuardianWarn = 0.3f, GuardianDashTime = 0.3f, GuardianDashSpeed = 3.2f; // 0.68: GuardianDashEvery 3 → 1,8 (O8)
    const int GuardianRingCount = 6; const float GuardianRingSpeed = 8f; const int GuardianRingDamage = 1; // 0.68: atılma sonu 6 mermilik halka, Atıcı hız/hasarı (O8)

    private float dashTimer;
    private Vector2 dashDir;
    private float trailTimer; // güçlü tür: arkasında hasar veren iz (GDD 0.44)
    const float BroodEvery = 3.5f; const int BroodMax = 4;
    private float broodTimer;
    private readonly System.Collections.Generic.List<Enemy> brood = new System.Collections.Generic.List<Enemy>();

    protected override void OnSpawn()
    {
        dashTimer = GuardianDashEvery;
        broodTimer = BroodEvery * 0.5f;
        brood.Clear();
    }

    private void DropBrood(Vector2 dir)
    {
        broodTimer -= Time.fixedDeltaTime;
        if (broodTimer > 0f) return;
        broodTimer = BroodEvery;
        brood.RemoveAll(m => m == null || !m.IsAlive);
        if (brood.Count >= BroodMax || WaveSpawner.Instance == null) return;
        Vector2 at = body.position - dir * 0.9f * BodyScale;
        var m = WaveSpawner.Instance.SpawnMinion(at, ColorType);
        if (m == null) return;
        brood.Add(m);
        ArenaFx.Instance?.Sparks(at, 6, ColorType.ToColor(), 3f, 0.3f, 0.15f);
    }

    protected override void Move()
    {
        Vector2 dir = ((Vector2)target.position - body.position).normalized;
        // Oyuncuya çok yaklaşınca atılma çizimi
        if (!IsGuardian && ((Vector2)target.position - body.position).sqrMagnitude < 2.2f * 2.2f) SpecialFor(0.12f);
        float speed = data.moveSpeed * SpeedMultiplier;
        if (IsElite)
        {
            trailTimer -= Time.fixedDeltaTime;
            if (trailTimer <= 0f && ArenaFx.Instance != null)
            {
                trailTimer = 0.12f;
                ArenaFx.Instance.Hazard(body.position, 0.3f, 1f, ColorType.ToColor());
            }
        }

        if (IsGuardian)
        {
            DropBrood(dir);
            dashTimer -= Time.fixedDeltaTime;
            if (dashTimer <= 0f && dashTimer > -GuardianDashTime)
            {
                if (dashDir == Vector2.zero) dashDir = dir;
                body.linearVelocity = dashDir * speed * GuardianDashSpeed;
                return;
            }
            if (dashTimer <= -GuardianDashTime)
            {
                dashTimer = GuardianDashEvery;
                dashDir = Vector2.zero;
                FireGuardianRing(); // 0.68: atılma sonunda 6 mermilik halka (O8)
            }
            else if (dashTimer < GuardianWarn)
            {
                // Uyarı: yerinde durup yanıp söner
                sprite.color = Mathf.FloorToInt(dashTimer * 20f) % 2 == 0 ? Color.white : ColorType.ToColor();
                body.linearVelocity = Vector2.zero;
                if (dashTimer < 0.02f) sprite.color = ColorType.ToColor();
                return;
            }
        }
        body.linearVelocity = ChaseVelocity(speed);
    }

    // 0.68: Bekçi atılmasının sonunda etrafına 6 mermilik halka (Atıcı hız ve hasarı) (O8)
    private void FireGuardianRing()
    {
        var pool = EnemyBulletPool.Instance;
        if (pool == null) return;
        float startAngle = Random.Range(0f, 360f);
        Color c = ColorType.ToColor();
        for (int i = 0; i < GuardianRingCount; i++)
        {
            float a = (startAngle + i * (360f / GuardianRingCount)) * Mathf.Deg2Rad;
            Vector2 d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            pool.Fire(body.position + d * 0.7f * BodyScale, d, GuardianRingSpeed, GuardianRingDamage, c);
        }
        NotifyFired();
    }

    protected override bool CanDodge => !IsGuardian;
}
