using UnityEngine;

// Atılan: 1,5 sn bekler, 0,5 sn titreyerek uyarır, 0,3 sn boyunca oyuncunun
// o anki konumuna 14 hızla atılır, sonra yine bekler (GDD 8).
public class Dasher : Enemy
{
    enum State { Wait, Warn, Dash }

    const float BlinkInterval = 0.1f;

    private DasherData Stats => (DasherData)data;
    private State state;
    private float timer;
    private Vector2 dashDir;
    private Vector2 shake;
    private int step;

    protected override void OnSpawn()
    {
        state = State.Wait;
        timer = Stats.waitTime;
    }

    protected override void Move()
    {
        timer -= Time.fixedDeltaTime;

        switch (state)
        {
            case State.Wait:
                body.linearVelocity = Vector2.zero;
                if (timer <= 0f)
                {
                    Enter(State.Warn, Stats.warnTime);
                    Sfx.Play(Sfx.Lib?.dashWarning, 0.6f);
                }
                break;

            case State.Warn:
                // Titreme: her adımda ters yöne kısa bir itiş, yerinden kaymaz.
                if (step++ % 2 == 0) shake = Random.insideUnitCircle.normalized * Stats.shakeSpeed;
                else shake = -shake;
                body.linearVelocity = shake;
                bool white = Mathf.FloorToInt(timer / BlinkInterval) % 2 == 0;
                sprite.color = white ? Color.white : ColorType.ToColor();

                if (timer <= 0f)
                {
                    // Yön, atılmanın başladığı andaki oyuncu konumuna kilitlenir.
                    dashDir = ((Vector2)target.position - body.position).normalized;
                    sprite.color = ColorType.ToColor();
                    Enter(State.Dash, Stats.dashTime);
                }
                break;

            case State.Dash:
                body.linearVelocity = dashDir * Stats.dashSpeed * SpeedMultiplier;
                if (timer <= 0f) Enter(State.Wait, Stats.waitTime);
                break;
        }
    }

    private void Enter(State next, float duration)
    {
        state = next;
        timer = duration;
        step = 0;
    }
}
