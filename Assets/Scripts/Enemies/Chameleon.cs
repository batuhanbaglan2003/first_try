using UnityEngine;

// Bukalemun: oyuncuya koşar, 3 sn'de bir rengini değiştirir. Değiştirmeden 0,5 sn önce
// yeni renginde yanıp söner. Öldüğü andaki renginde orb düşürür (GDD 8).
public class Chameleon : Enemy
{
    const float Every = 3f, Warn = 0.5f;

    private float timer;
    private EnemyColor next;

    protected override void OnSpawn()
    {
        timer = Every;
        next = ColorType;
    }

    protected override void Move()
    {
        Vector2 dir = ((Vector2)target.position - body.position).normalized;
        body.linearVelocity = Steer(dir) * data.moveSpeed * SpeedMultiplier;

        timer -= Time.fixedDeltaTime;
        if (timer < Warn && timer > 0f)
        {
            if (next == ColorType) next = (EnemyColor)(((int)ColorType + Random.Range(1, 4)) % 4);
            sprite.color = Mathf.FloorToInt(timer * 14f) % 2 == 0 ? next.ToColor() : ColorType.ToColor();
        }
        if (timer <= 0f)
        {
            timer = Every;
            SetColorType(next);
        }
    }
}
