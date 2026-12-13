using UnityEngine;

// Bölünen: oyuncuya koşar, ölünce iki küçük, hızlı koşucuya bölünür (GDD 8).
public class Splitter : Enemy
{
    protected override void Move()
    {
        Vector2 dir = ((Vector2)target.position - body.position).normalized;
        body.linearVelocity = Steer(dir) * data.moveSpeed * SpeedMultiplier;
    }

    protected override void OnDeath()
    {
        var spawner = WaveSpawner.Instance;
        if (spawner == null) return;
        Vector2 side = Vector2.Perpendicular(((Vector2)target.position - body.position).normalized) * 0.5f;
        spawner.SpawnMinion(body.position + side, ColorType);
        spawner.SpawnMinion(body.position - side, ColorType);
    }
}
