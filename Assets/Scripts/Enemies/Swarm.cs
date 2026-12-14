using UnityEngine;

// Sürü: 6-8'lik gruplar halinde çıkar. Oyuncunun etrafında 3 birim mesafede dolanır,
// 1,5-3 sn sonra üstüne çullanır, sonra yine dolanmaya döner (GDD 8).
public class Swarm : Enemy
{
    const float CircleRadius = 3f;
    const float LungeTime = 0.6f;

    private float timer;
    private bool lunging;
    private float side;

    protected override void OnSpawn()
    {
        timer = Random.Range(1.5f, 3f);
        lunging = false;
        side = Random.value < 0.5f ? 1f : -1f;
    }

    protected override void Move()
    {
        Vector2 toPlayer = (Vector2)target.position - body.position;
        float distance = toPlayer.magnitude;
        Vector2 dir = toPlayer / Mathf.Max(distance, 0.001f);
        float speed = data.moveSpeed * SpeedMultiplier;

        timer -= Time.fixedDeltaTime;
        if (timer <= 0f)
        {
            lunging = !lunging;
            timer = lunging ? LungeTime : Random.Range(1.5f, 3f);
        }

        if (lunging)
        {
            body.linearVelocity = Steer(dir) * speed * 1.4f;
            return;
        }

        // Dolanma: teğet yönde, mesafeyi 3 birime çeken bir bileşenle
        Vector2 tangent = Vector2.Perpendicular(dir) * side;
        Vector2 radial = dir * Mathf.Clamp(distance - CircleRadius, -1f, 1f);
        body.linearVelocity = Separate(Steer((tangent + radial).normalized) * speed, speed);
    }
}
