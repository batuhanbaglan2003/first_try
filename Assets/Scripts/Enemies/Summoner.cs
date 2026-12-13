using UnityEngine;

// Çağıran: oyuncudan 8 birim uzakta durur, 4 sn'de bir 0,5 sn parlar ve yanına 2 küçük koşucu çıkarır (GDD 8).
public class Summoner : Enemy
{
    const float KeepDistance = 8f, Band = 0.6f;
    const float Every = 4f, Warn = 0.5f;

    private float timer;

    protected override void OnSpawn() => timer = Every * Random.Range(0.5f, 1f);

    protected override void Move()
    {
        Vector2 toPlayer = (Vector2)target.position - body.position;
        float distance = toPlayer.magnitude;
        Vector2 dir = toPlayer / Mathf.Max(distance, 0.001f);
        float speed = data.moveSpeed * SpeedMultiplier;
        if (distance > KeepDistance + Band) body.linearVelocity = Steer(dir) * speed;
        else if (distance < KeepDistance - Band) body.linearVelocity = Steer(-dir) * speed;
        else body.linearVelocity = Vector2.zero;

        timer -= Time.fixedDeltaTime;
        if (timer < Warn && timer > 0f)
        {
            // Parlama: büyüyüp yanıp söner
            transform.localScale = BaseSize * (1f + 0.25f * (1f - timer / Warn));
            sprite.color = Mathf.FloorToInt(timer * 16f) % 2 == 0 ? Color.white : ColorType.ToColor();
        }
        if (timer <= 0f)
        {
            timer = Every;
            transform.localScale = BaseSize;
            sprite.color = ColorType.ToColor();
            var spawner = WaveSpawner.Instance;
            if (spawner != null)
            {
                Vector2 side = Vector2.Perpendicular(dir) * 0.8f;
                spawner.SpawnMinion(body.position + side, ColorType);
                spawner.SpawnMinion(body.position - side, ColorType);
                Sfx.Play(Sfx.Lib?.dashWarning, 0.4f);
            }
        }
    }
}
