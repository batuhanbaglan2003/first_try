using UnityEngine;

// Vezir'in piyonu (GDD 11.4, boss yenileme): öfkede çağrılır. Satranç piyonu gibi baktığı yöne 2 birimlik adımlarla
// yürür, duvara gelince geri döner. 3 sn'de bir önündeki düz çizgi 0,8 sn yanıp söner, sonra ışın olur (boss ışını hasarı).
public class QueenPawn : Enemy
{
    const float StepEvery = 1.2f, StepTime = 0.3f, StepLength = 2f;
    const float FireEvery = 3f, FireWarn = 0.8f, FireTime = 0.35f, FireWidth = 0.45f;

    private Vector2 facing = Vector2.down;
    private float stepTimer, fireTimer, fireT = -1f;
    private SpriteRenderer beam;
    private PlayerHealth player;
    private int wallMask;

    public void SetFacing(Vector2 dir) => facing = dir.sqrMagnitude > 0.01f ? dir.normalized : Vector2.down;

    protected override bool CanBeKnockedBack => false;

    protected override void OnSpawn()
    {
        stepTimer = StepEvery;
        fireTimer = FireEvery * 0.6f;
        fireT = -1f;
        wallMask = LayerMask.GetMask("Wall");
        player = target != null ? target.GetComponent<PlayerHealth>() : null;
    }

    protected override void Move()
    {
        stepTimer -= Time.fixedDeltaTime;
        if (stepTimer <= 0f) stepTimer = StepEvery;
        bool stepping = stepTimer > StepEvery - StepTime && fireT < 0f;
        if (stepping && Physics2D.Raycast(body.position, facing, 1.1f, wallMask)) facing = -facing; // duvar: geri dön
        body.linearVelocity = stepping ? facing * StepLength / StepTime : Vector2.zero;
    }

    protected override void OnUpdate()
    {
        if (fireT < 0f)
        {
            fireTimer -= Time.deltaTime;
            if (fireTimer > 0f || ArenaFx.Instance == null) return;
            fireT = 0f;
            beam = ArenaFx.Instance.MakeLine(ColorType.ToColor(), 0.06f, 7);
        }
        fireT += Time.deltaTime;
        Color c = ColorType.ToColor();
        RaycastHit2D hit = Physics2D.Raycast(body.position, facing, 40f, wallMask);
        Vector2 end = body.position + facing * (hit ? hit.distance : 40f);
        if (fireT < FireWarn)
        {
            c.a = Mathf.FloorToInt(fireT * 14f) % 2 == 0 ? 0.8f : 0.3f;
            ArenaFx.PlaceLine(beam, body.position, end, 0.06f);
            beam.color = c;
            return;
        }
        float k = (fireT - FireWarn) / FireTime;
        if (k >= 1f)
        {
            EndBeam();
            fireTimer = FireEvery;
            return;
        }
        float w = FireWidth * (1f - 0.6f * k);
        ArenaFx.PlaceLine(beam, body.position, end, w);
        beam.color = Color.Lerp(c, Color.white, 0.4f);
        if (player != null)
        {
            Vector2 p = player.transform.position;
            Vector2 ab = end - body.position;
            float t = Mathf.Clamp01(Vector2.Dot(p - body.position, ab) / Mathf.Max(ab.sqrMagnitude, 0.0001f));
            if (Vector2.Distance(p, body.position + ab * t) < w / 2f + 0.35f)
                player.TakeHit(PlayerHealth.BossContactHp, p - body.position);
        }
    }

    private void EndBeam()
    {
        if (beam != null) Destroy(beam.gameObject);
        beam = null;
        fireT = -1f;
    }

    protected override void OnDeath() => EndBeam();

    // OnDisable Enemy'nin (Active listesinden çıkar): burada gizlenmemeli
    private void OnDestroy() => EndBeam();

    // Boss durunca: sessizce kaybolur (ödül ve ölüm sayımı yok)
    public void Vanish()
    {
        EndBeam();
        ArenaFx.Instance?.Explosion(transform.position, 0.8f, ColorType.ToColor(), 0f);
        Destroy(gameObject);
    }
}
