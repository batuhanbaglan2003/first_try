using UnityEngine;

// Işınlanan: yavaşça oyuncuya süzülür. 3 sn'de bir oyuncunun 4 birim yakınında yerde
// 0,6 sn yanıp sönen bir işaret belirir, düşman kaybolur ve oraya ışınlanır (GDD 8). Temas hasarı 1.
public class Blinker : Enemy
{
    const float Every = 3f, MarkTime = 0.6f, Near = 4f;

    private float timer;
    private bool marking;
    private Vector2 destination;
    private int wallMask;

    // Çizim: işaret süresince piksel piksel dağılır
    public override float ActionProgress => marking ? 1f - Mathf.Clamp01(timer / MarkTime) : -1f;

    protected override void OnSpawn()
    {
        timer = Every * Random.Range(0.5f, 1f);
        marking = false;
        wallMask = LayerMask.GetMask("Wall");
    }

    protected override void Move()
    {
        timer -= Time.fixedDeltaTime;
        if (!marking)
        {
            Vector2 dir = ((Vector2)target.position - body.position).normalized;
            body.linearVelocity = Steer(dir) * data.moveSpeed * SpeedMultiplier;
            if (timer <= 0f && TryPickPoint(out destination))
            {
                marking = true;
                timer = MarkTime;
                ArenaFx.Instance?.Mark(destination, ColorType.ToColor(), MarkTime);
            }
            return;
        }

        // Kaybolma: işaret süresince solar, vurulamaz hâle gelmeden önce
        body.linearVelocity = Vector2.zero;
        Color c = ColorType.ToColor();
        c.a = Mathf.Clamp01(timer / MarkTime);
        sprite.color = c;
        if (timer <= 0f)
        {
            Teleport(destination);
            sprite.color = ColorType.ToColor();
            // Güçlü tür (GDD 0.44): vardığı anda 4 yöne mermi (yerdeki işaret uyarıdır)
            if (IsElite && EnemyBulletPool.Instance != null)
            {
                NotifyFired();
                for (int i = 0; i < 4; i++)
                {
                    float a = i * 90f * Mathf.Deg2Rad;
                    Vector2 d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    EnemyBulletPool.Instance.Fire(destination + d * 0.6f * BodyScale, d, 6f, 1, ColorType, BulletArt.Ghost);
                }
            }
            marking = false;
            timer = Every;
        }
    }

    private bool TryPickPoint(out Vector2 point)
    {
        for (int i = 0; i < 12; i++)
        {
            point = (Vector2)target.position + Random.insideUnitCircle.normalized * Random.Range(2.5f, Near);
            if (!Physics2D.OverlapCircle(point, 0.5f, wallMask)) return true;
        }
        point = default;
        return false;
    }
}
