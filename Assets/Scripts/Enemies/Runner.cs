using UnityEngine;

// Koşucu: düz oyuncuya koşar (GDD 8).
public class Runner : Enemy
{
    protected override void Move()
    {
        Vector2 dir = ((Vector2)target.position - body.position).normalized;
        body.linearVelocity = Steer(dir) * data.moveSpeed * SpeedMultiplier;
    }
}
