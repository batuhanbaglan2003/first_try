using UnityEngine;

// Koşucu: düz oyuncuya koşar (GDD 8).
// Bekçi hâli: 3 sn'de bir 0,3 sn beyaz yanıp söner, sonra kısa bir atılma yapar (GDD 8.1).
public class Runner : Enemy
{
    const float GuardianDashEvery = 3f, GuardianWarn = 0.3f, GuardianDashTime = 0.3f, GuardianDashSpeed = 3.2f;

    private float dashTimer;
    private Vector2 dashDir;
    private float trailTimer; // güçlü tür: arkasında hasar veren iz (GDD 0.44)

    protected override void OnSpawn() => dashTimer = GuardianDashEvery;

    protected override void Move()
    {
        Vector2 dir = ((Vector2)target.position - body.position).normalized;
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

    protected override bool CanDodge => !IsGuardian;
}
