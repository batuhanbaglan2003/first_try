using UnityEngine;

// Vezir'in piyonu (GDD 11.4): yarı canda üçü birden çıkar. Baktığı yöne 2 birimlik adımlarla karşı kenara yürür;
// varacağı kare yanar. Varan piyon terfi edip kale olur: durur, dört düz yöne uyarılı ışın atar.
public class QueenPawn : Enemy
{
    const float StepEvery = 1.1f, StepTime = 0.3f, StepLength = 2f;
    const float PromoteTime = 0.9f, RookSize = 1.5f;
    const float FireEvery = 3f, FireWarn = 1f, FireTime = 0.35f, FireWidth = 0.45f;
    static readonly Vector2[] Sides = { Vector2.right, Vector2.up, Vector2.left, Vector2.down };

    private Vector2 facing = Vector2.down;
    private float stepTimer, fireTimer, fireT = -1f, promoteT = -1f;
    private bool rook;
    private readonly SpriteRenderer[] beams = new SpriteRenderer[4];
    private SpriteRenderer goal;
    private PlayerHealth player;
    private int wallMask;

    public void SetFacing(Vector2 dir)
    {
        facing = dir.sqrMagnitude > 0.01f ? dir.normalized : Vector2.down;
        // Varacağı kare: terfi etmeden vurulması gerektiği görünsün
        RaycastHit2D hit = Physics2D.Raycast(body.position, facing, 40f, wallMask);
        if (!hit || ArenaFx.Instance == null) return;
        goal = ArenaFx.Instance.MakeLine(ColorType.ToColor(), StepLength, 1);
        goal.transform.position = hit.point - facing * StepLength * 0.5f;
        goal.transform.localScale = Vector3.one * (StepLength - 0.15f);
    }

    protected override bool CanBeKnockedBack => false;

    protected override void OnSpawn()
    {
        stepTimer = StepEvery;
        fireTimer = 0.5f;
        fireT = promoteT = -1f;
        rook = false;
        wallMask = LayerMask.GetMask("Wall");
        player = target != null ? target.GetComponent<PlayerHealth>() : null;
    }

    protected override void Move()
    {
        body.linearVelocity = Vector2.zero;
        if (rook || promoteT >= 0f) return;
        stepTimer -= Time.fixedDeltaTime;
        if (stepTimer > 0f) { if (stepTimer > StepEvery - StepTime) body.linearVelocity = facing * StepLength / StepTime; return; }
        if (Physics2D.Raycast(body.position, facing, StepLength * 0.75f, wallMask)) promoteT = 0f; // kenara vardı
        else stepTimer = StepEvery;
    }

    protected override void OnUpdate()
    {
        if (goal != null)
        {
            Color g = ColorType.ToColor();
            g.a = 0.12f + 0.1f * Mathf.Sin(Time.time * 6f);
            goal.color = g;
        }
        if (promoteT >= 0f) { Promote(); return; }
        if (rook) Fire();
    }

    private void Promote()
    {
        promoteT += Time.deltaTime;
        float k = Mathf.Clamp01(promoteT / PromoteTime);
        sprite.color = Mathf.FloorToInt(promoteT * Mathf.Lerp(8f, 24f, k)) % 2 == 0 ? Color.white : ColorType.ToColor();
        transform.localScale = BaseSize * (1f + 0.3f * k);
        if (k < 1f) return;
        promoteT = -1f;
        rook = true;
        RemoveGoal();
        if (TryGetComponent(out EnemySprite art)) art.enabled = false;
        sprite.sprite = FinalBoss.Bit(1);
        sprite.flipX = false;
        sprite.color = RestColor();
        transform.localScale = BaseSize * RookSize;
        RestoreHealth();
        CameraShake.Shake(0.15f, 0.2f);
        ArenaFx.Instance?.Ring(body.position, ColorType.ToColor(), 1f, 6f, 0.4f);
    }

    private void Fire()
    {
        var fx = ArenaFx.Instance;
        if (fireT < 0f)
        {
            fireTimer -= Time.deltaTime;
            if (fireTimer > 0f || fx == null) return;
            fireT = 0f;
            for (int i = 0; i < beams.Length; i++) beams[i] = fx.MakeLine(ColorType.ToColor(), 0.06f, 7);
        }
        fireT += Time.deltaTime;
        bool firing = fireT >= FireWarn;
        float k = (fireT - FireWarn) / FireTime;
        if (k >= 1f)
        {
            EndBeams();
            fireTimer = FireEvery;
            return;
        }
        float w = firing ? FireWidth * (1f - 0.6f * k) : 0.06f;
        Color c = firing ? Color.Lerp(ColorType.ToColor(), Color.white, 0.4f) : ColorType.ToColor();
        if (!firing) c.a = Mathf.FloorToInt(fireT * 14f) % 2 == 0 ? 0.8f : 0.3f;
        for (int i = 0; i < beams.Length; i++)
        {
            RaycastHit2D hit = Physics2D.Raycast(body.position, Sides[i], 40f, wallMask);
            Vector2 seg = Sides[i] * (hit ? hit.distance : 40f);
            ArenaFx.PlaceLine(beams[i], body.position, body.position + seg, w);
            beams[i].color = c;
            if (!firing || player == null) continue;
            Vector2 p = (Vector2)player.transform.position - body.position;
            float t = Mathf.Clamp01(Vector2.Dot(p, seg) / Mathf.Max(seg.sqrMagnitude, 0.0001f));
            if (Vector2.Distance(p, seg * t) < w / 2f + 0.35f) player.TakeHit(PlayerHealth.ExplosionHp, p);
        }
    }

    private void EndBeams()
    {
        for (int i = 0; i < beams.Length; i++)
        {
            if (beams[i] != null) Destroy(beams[i].gameObject);
            beams[i] = null;
        }
        fireT = -1f;
    }

    private void RemoveGoal()
    {
        if (goal != null) Destroy(goal.gameObject);
        goal = null;
    }

    protected override void OnDeath()
    {
        EndBeams();
        RemoveGoal();
        if (!rook) BossFall.Play(sprite, BossFall.Pawn, ColorType.ToColor(), 0.7f);
    }

    // OnDisable Enemy'nin (Active listesinden çıkar): burada gizlenmemeli
    private void OnDestroy()
    {
        EndBeams();
        RemoveGoal();
    }

    // Boss durunca: sessizce kaybolur (ödül ve ölüm sayımı yok)
    public void Vanish()
    {
        EndBeams();
        RemoveGoal();
        ArenaFx.Instance?.Explosion(transform.position, 0.8f, ColorType.ToColor(), 0f);
        Destroy(gameObject);
    }
}
