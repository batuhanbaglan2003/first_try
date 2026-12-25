using UnityEngine;

// Yörüngeci: oyuncunun etrafında 5 birim mesafede daire çizer,
// 1,5 sn'de bir 0,25 sn yanıp söner ve oyuncuya mermi atar (GDD 8).
public class Orbiter : Enemy
{
    const float Radius = 5f;
    const float FireEvery = 1.5f, Warn = 0.25f, BulletSpeed = 7f;
    public override float WarnProgress => fireTimer > 0f && fireTimer < Warn ? 1f - fireTimer / Warn : -1f;

    private float angle;
    private float direction;
    private float fireTimer;
    // Güçlü tür (GDD 0.44): ara sıra dönme yönünü değiştirir, tek mermi yerine 2'li seri atar
    const float EliteSecondShot = 0.15f;
    private float turnTimer, secondShot;

    protected override void OnSpawn()
    {
        direction = Random.value < 0.5f ? 1f : -1f;
        fireTimer = FireEvery;
        turnTimer = Random.Range(2f, 4f);
        secondShot = 0f;
        if (target != null)
        {
            Vector2 d = body.position - (Vector2)target.position;
            angle = Mathf.Atan2(d.y, d.x);
        }
    }

    protected override void Move()
    {
        float speed = data.moveSpeed * SpeedMultiplier;
        if (IsElite)
        {
            turnTimer -= Time.fixedDeltaTime;
            if (turnTimer <= 0f) { turnTimer = Random.Range(2f, 4f); direction = -direction; }
            if (secondShot > 0f)
            {
                secondShot -= Time.fixedDeltaTime;
                if (secondShot <= 0f) Shoot();
            }
        }
        angle += direction * speed / Radius * Time.fixedDeltaTime;
        Vector2 goal = (Vector2)target.position + new Vector2(Mathf.Cos(angle), Mathf.Sin(angle)) * Radius;
        Vector2 toGoal = goal - body.position;
        body.linearVelocity = toGoal.magnitude > 0.1f ? Steer(toGoal.normalized) * Mathf.Min(speed * 1.5f, toGoal.magnitude * 6f) : Vector2.zero;

        fireTimer -= Time.fixedDeltaTime;
        if (fireTimer < Warn && fireTimer > 0f)
            sprite.color = Mathf.FloorToInt(fireTimer * 20f) % 2 == 0 ? Color.white : ColorType.ToColor();
        if (fireTimer <= 0f)
        {
            fireTimer = FireEvery;
            sprite.color = ColorType.ToColor();
            Shoot();
            if (IsElite) secondShot = EliteSecondShot;
        }
    }

    private void Shoot()
    {
        Vector2 dir = ((Vector2)target.position - body.position).normalized;
        NotifyFired();
        EnemyBulletPool.Instance?.Fire(body.position + dir * 0.6f * BodyScale, dir, BulletSpeed, 1, ColorType, BulletArt.Ring);
    }
}
