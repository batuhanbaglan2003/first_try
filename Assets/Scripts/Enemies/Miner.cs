using UnityEngine;

// Mayıncı: oyuncunun çevresinde dolaşır, 2,5 sn'de bir yere mayın bırakır.
// Mayın yanıp sönerek uyarır, 2 sn sonra 1,5 birimde patlar (GDD 8).
public class Miner : Enemy
{
    const float TurnEvery = 1.5f, MineEvery = 2.5f;

    private float turnTimer, mineTimer;
    private Vector2 heading;

    protected override void OnSpawn()
    {
        turnTimer = 0f;
        mineTimer = MineEvery;
    }

    protected override void Move()
    {
        turnTimer -= Time.fixedDeltaTime;
        if (turnTimer <= 0f)
        {
            turnTimer = TurnEvery;
            // Oyuncuya doğru ama ±90° sapan yön: etrafında dolaşır
            Vector2 toPlayer = ((Vector2)target.position - body.position).normalized;
            float a = Random.Range(-90f, 90f) * Mathf.Deg2Rad;
            heading = new Vector2(toPlayer.x * Mathf.Cos(a) - toPlayer.y * Mathf.Sin(a), toPlayer.x * Mathf.Sin(a) + toPlayer.y * Mathf.Cos(a));
        }
        body.linearVelocity = Steer(heading) * data.moveSpeed * SpeedMultiplier;

        mineTimer -= Time.fixedDeltaTime;
        if (mineTimer <= 0f)
        {
            mineTimer = MineEvery;
            SpecialFor(0.3f);
            if (!IsElite) ArenaFx.Instance?.DropMine(body.position, ColorType.ToColor());
            else
            {
                // Güçlü tür (GDD 0.44): üçgen dizilişte 3 mayın
                float a0 = Random.Range(0f, 360f);
                for (int i = 0; i < 3; i++)
                {
                    float a = (a0 + i * 120f) * Mathf.Deg2Rad;
                    Vector2 p = body.position + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * 1f;
                    if (Physics2D.OverlapCircle(p, 0.3f, LayerMask.GetMask("Wall")) != null) p = body.position;
                    ArenaFx.Instance?.DropMine(p, ColorType.ToColor());
                }
            }
        }
    }
}
