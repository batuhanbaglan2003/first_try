using UnityEngine;

// Bölünen: oyuncuya koşar, ölünce iki küçük, hızlı koşucuya bölünür (GDD 8).
public class Splitter : Enemy
{
    protected override void Move()
    {
        body.linearVelocity = ChaseVelocity(data.moveSpeed * SpeedMultiplier);
    }

    protected override void OnDeath()
    {
        var spawner = WaveSpawner.Instance;
        if (spawner == null) return;
        Vector2 side = Vector2.Perpendicular(((Vector2)target.position - body.position).normalized) * 0.5f;
        Enemy a = spawner.SpawnMinion(body.position + side, ColorType);
        Enemy b = spawner.SpawnMinion(body.position - side, ColorType);
        // Güçlü tür: yavrular birer kalkanla doğar, ilk vuruşu emer (GDD 0.44)
        if (IsElite)
        {
            if (a != null) a.GiveShield(Color.white);
            if (b != null) b.GiveShield(Color.white);
        }
    }
}
