using UnityEngine;

// Atılan: oyuncuya yürür, 7 birim yaklaşınca 0,5 sn titreyerek uyarır ve yerde atılacağı yönü
// ince bir çizgiyle gösterir, sonra o yöne 0,4 sn 20 hızla atılır (8 birim). Ardından 0,8 sn durur (GDD 8).
// Yön uyarının başında kilitlenir: oyuncu yana kaçarak kurtulabilir.
// Bekçi hâli: arka arkaya 3 kez atılır, her birinde yeniden nişan alır (GDD 8.1).
// Bekçi numarası (0.56): atılırken duvara çarparsa sekip yön değiştirir ve atılmaya devam eder (atılma başına 2 sekme).
public class Dasher : Enemy
{
    enum State { Approach, Warn, Dash, Wait }

    const float BlinkInterval = 0.1f;
    const float LineWidth = 0.08f;

    private DasherData Stats => (DasherData)data;
    private State state;
    private float timer;
    private Vector2 dashDir;
    private Vector2 shake;
    private int step;
    private int dashesLeft;
    private SpriteRenderer line;
    private int bounces;
    private static int wallMaskD;

    public override float ActionProgress => state == State.Dash ? 0f : -1f;
    public override float WarnProgress => state == State.Warn ? 0.5f : -1f;

    protected override void OnSpawn()
    {
        state = State.Approach;
        timer = 0f;
        HideLine();
    }

    protected override void OnDeath() => HideLine();

    protected override void Move()
    {
        timer -= Time.fixedDeltaTime;
        Vector2 toPlayer = (Vector2)target.position - body.position;

        switch (state)
        {
            case State.Approach:
                body.linearVelocity = Steer(toPlayer.normalized) * data.moveSpeed * SpeedMultiplier;
                if (toPlayer.magnitude <= Stats.approachDistance * (IsGuardian ? 1.3f : 1f))
                {
                    dashesLeft = IsGuardian ? 3 : IsElite ? 2 : 1; // güçlü tür: arka arkaya 2 kez (GDD 0.44)
                    BeginWarn(toPlayer);
                }
                break;

            case State.Warn:
                // Titreme: her adımda ters yöne kısa bir itiş, yerinden kaymaz.
                if (step++ % 2 == 0) shake = Random.insideUnitCircle.normalized * Stats.shakeSpeed;
                else shake = -shake;
                body.linearVelocity = shake;
                bool white = Mathf.FloorToInt(timer / BlinkInterval) % 2 == 0;
                sprite.color = white ? Color.white : ColorType.ToColor();
                ShowLine();

                if (timer <= 0f)
                {
                    sprite.color = ColorType.ToColor();
                    HideLine();
                    bounces = 2;
                    Enter(State.Dash, Stats.dashTime);
                }
                break;

            case State.Dash:
                if (IsGuardian && bounces > 0) Bounce();
                body.linearVelocity = dashDir * Stats.dashSpeed * SpeedMultiplier;
                if (timer <= 0f)
                {
                    dashesLeft--;
                    if (dashesLeft > 0) BeginWarn(toPlayer, 0.35f);
                    else Enter(State.Wait, Stats.waitTime);
                }
                break;

            case State.Wait:
                body.linearVelocity = Vector2.zero;
                if (timer <= 0f) Enter(State.Approach, 0f);
                break;
        }
    }

    // Önü duvarsa yansıyıp atılmayı tazeler
    private void Bounce()
    {
        if (wallMaskD == 0) wallMaskD = LayerMask.GetMask("Wall");
        float ahead = Stats.dashSpeed * SpeedMultiplier * Time.fixedDeltaTime + 0.2f;
        RaycastHit2D hit = Physics2D.CircleCast(body.position, 0.4f * BodyScale, dashDir, ahead, wallMaskD);
        if (!hit) return;
        bounces--;
        dashDir = Vector2.Reflect(dashDir, hit.normal).normalized;
        timer = Mathf.Max(timer, Stats.dashTime * 0.7f);
        CameraShake.Shake(0.12f, 0.15f);
        ArenaFx.Instance?.Sparks(hit.point, 10, ColorType.ToColor(), 5f, 0.3f, 0.18f);
        Sfx.Play(Sfx.Lib?.dashWarning, 0.4f);
    }

    private void BeginWarn(Vector2 toPlayer, float warn = -1f)
    {
        dashDir = toPlayer.sqrMagnitude > 0.001f ? toPlayer.normalized : Vector2.right;
        Enter(State.Warn, warn > 0f ? warn : Stats.warnTime);
        Sfx.Play(Sfx.Lib?.dashWarning, 0.6f);
    }

    // Atılacağı yönü gösteren çizgi: atılma mesafesi kadar uzun
    private void ShowLine()
    {
        if (ArenaFx.Instance == null) return;
        if (line == null)
        {
            line = ArenaFx.Instance.MakeLine(ColorType.ToColor(), LineWidth, 2);
        }
        line.gameObject.SetActive(true);
        Color c = ColorType.ToColor();
        c.a = 0.55f;
        line.color = c;
        float length = Stats.dashSpeed * SpeedMultiplier * Stats.dashTime;
        ArenaFx.PlaceLine(line, body.position, body.position + dashDir * length, LineWidth * (IsGuardian ? 2f : 1f));
    }

    private void HideLine()
    {
        if (line != null) line.gameObject.SetActive(false);
    }

    private void Enter(State next, float duration)
    {
        state = next;
        timer = duration;
        step = 0;
    }
}
