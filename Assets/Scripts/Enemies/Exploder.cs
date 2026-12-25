using System.Collections;
using UnityEngine;

// Patlayan: oyuncuya koşar, 1,5 birim yaklaşınca durur, 0,6 sn şişip yanıp söner,
// sonra 2 birim yarıçapta patlar. Patlama oyuncuya ve diğer düşmanlara hasar verir (GDD 8).
// Bekçi hâli: patlamaz, oyuncuyu kovalarken arada arkasına mayın bırakır. Büyük hareketi üç bomba atmaktır;
// yere inen bomba vurulursa ona geri uçar ve sersemletir (GuardianBomb, GDD 8.1).
// Bekçi numarası (0.56): ölünce etrafına 6 parça saçar; parçalar düştükleri yerde 1 sn yanıp söner ve patlar.
public class Exploder : Enemy
{
    const float BlinkInterval = 0.08f;
    const float SprintDistance = 6f, SprintSpeed = 1.5f; // 0.68: normal Bombacı 6 birimden yakınken 1,5 kat hızlanır (O10)
    const float GuardianSpeedMult = 1.1f;                // 0.68: Bekçi hızı 0,8 → 1,1 (O10)
    const float GuardianMineInterval = 2.7f;             // bombalar gelince seyreldi (1,33 → 2,7 sn)
    const float ThrowWarn = 0.6f, ThrowGap = 0.35f;

    [SerializeField] private SpriteRenderer explosionFxPrefab; // kısa süre görünen patlama dairesi
    [SerializeField] private ParticleSystem particlesPrefab;    // patlama partikülleri

    private ExploderData Stats => (ExploderData)data;
    // Güçlü tür (GDD 0.44): daha uzaktan patlamaya başlar, alanı daha geniş. Bölünmez.
    const float EliteReach = 1.6f, EliteRadius = 1.5f;
    private float Radius => Stats.radius * (IsElite ? EliteRadius : 1f);
    private float fuseTimer;
    private bool lit;
    private bool sprinting; // 0.68: yakın mesafe koşu durumu (O10)
    private int hitMask;
    private float mineTimer;

    protected override void Awake()
    {
        base.Awake();
        hitMask = LayerMask.GetMask("Player", "Enemy");
    }

    // Bekçi, bomba atmadan önce şişme karelerini kullanır
    public override float ActionProgress => IsGuardian ? bigWarn : lit ? 1f - Mathf.Clamp01(fuseTimer / Stats.fuseTime) : -1f;

    protected override void OnSpawn()
    {
        lit = false;
        sprinting = false;
        mineTimer = GuardianMineInterval;
        transform.localScale = BaseSize;
    }

    protected override bool HasBigMove => true;
    protected override bool BigOpens => false; // yalnızca kendi bombası dönerse sersemler

    protected override IEnumerator BigMove()
    {
        Sfx.Warn(0.6f);
        for (float t = 0f; t < ThrowWarn; t += Time.fixedDeltaTime)
        {
            bigWarn = t / ThrowWarn;
            transform.localScale = BaseSize * (1f + 0.15f * bigWarn);
            yield return Step;
        }
        bigWarn = -1f;
        transform.localScale = BaseSize;
        // İlki gittiğin yere, ötekiler iki yanına
        Vector2 side = Vector2.Perpendicular(((Vector2)target.position - body.position).normalized) * (Random.value < 0.5f ? 3f : -3f);
        var player = target.GetComponent<Rigidbody2D>();
        for (int i = 0; i < 3; i++)
        {
            Vector2 lead = player != null ? player.linearVelocity * 0.5f : Vector2.zero;
            Vector2 at = (Vector2)target.position + (i == 0 ? lead : i == 1 ? side : -side);
            GuardianBomb.Throw(this, FreeSpot(at));
            Sfx.Play(Sfx.Lib?.dash, 0.5f);
            for (float t = 0f; t < ThrowGap; t += Time.fixedDeltaTime) yield return Step;
        }
    }

    protected override void OnBigEnd() => transform.localScale = BaseSize;

    // Duvarın ya da çukurun üstüne düşmesin: oyuncuya doğru kaydırılır
    private Vector2 FreeSpot(Vector2 p)
    {
        if (WaveSpawner.Instance != null) p = WaveSpawner.Instance.ClampToArena(p);
        int mask = LayerMask.GetMask("Wall", "Pit");
        for (int k = 0; k < 8 && Physics2D.OverlapCircle(p, 0.6f, mask) != null; k++) p = Vector2.MoveTowards(p, target.position, 0.6f);
        return p;
    }

    protected override void Move()
    {
        if (IsGuardian)
        {
            Vector2 d = (Vector2)target.position - body.position;
            body.linearVelocity = Steer(d.normalized) * data.moveSpeed * GuardianSpeedMult * SpeedMultiplier; // 0.68: 0,8 → 1,1 (O10)
            mineTimer -= Time.fixedDeltaTime;
            if (mineTimer <= 0f)
            {
                mineTimer = GuardianMineInterval;
                ArenaFx.Instance?.DropMine(body.position, ColorType.ToColor());
            }
            return;
        }

        if (!lit)
        {
            Vector2 toPlayer = (Vector2)target.position - body.position;
            float dist = toPlayer.magnitude;
            if (dist <= Stats.triggerDistance * (IsElite ? EliteReach : 1f))
            {
                lit = true;
                sprinting = false;
                fuseTimer = Stats.fuseTime;
                // Güçlü tür daha geniş patlar: alanı fitil boyunca beyaz halkayla gösterilir (uyarısız hasar yok)
                if (IsElite) ArenaFx.Instance?.Ring(body.position, new Color(1f, 1f, 1f, 0.8f), Radius * 2f, Radius * 2f, Stats.fuseTime, 3);
            }
            else
            {
                bool nowSprinting = dist < SprintDistance; // 0.68: 6 birimden yakınken 1,5x hızlanıp kendi renginde yanıp söner (O10)
                if (nowSprinting)
                {
                    Color baseC = ColorType.ToColor();
                    sprite.color = Mathf.FloorToInt(Time.time * 12f) % 2 == 0 ? Color.Lerp(baseC, Color.white, 0.45f) : baseC;
                }
                else if (sprinting) sprite.color = RestColor();
                sprinting = nowSprinting;
                body.linearVelocity = Steer(toPlayer.normalized) * data.moveSpeed * (nowSprinting ? SprintSpeed : 1f) * SpeedMultiplier;
                return;
            }
        }

        // Fitil: yerinde durur, şişer ve beyazla kendi rengi arasında yanıp söner.
        body.linearVelocity = Vector2.zero;
        fuseTimer -= Time.fixedDeltaTime;
        float t = 1f - Mathf.Clamp01(fuseTimer / Stats.fuseTime);
        transform.localScale = BaseSize * Mathf.Lerp(1f, Stats.swellScale, t);
        bool white = Mathf.FloorToInt(fuseTimer / BlinkInterval) % 2 == 0;
        sprite.color = white ? Color.white : ColorType.ToColor();

        if (fuseTimer <= 0f) Explode();
    }

    protected override void OnDeath()
    {
        if (!IsGuardian || ArenaFx.Instance == null) return;
        var fx = ArenaFx.Instance;
        Color c = ColorType.ToColor();
        int walls = LayerMask.GetMask("Wall");
        float off = Random.Range(0f, 360f);
        for (int i = 0; i < 6; i++)
        {
            float a = (off + i * 60f + Random.Range(-15f, 15f)) * Mathf.Deg2Rad;
            Vector2 dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            float dist = Random.Range(2.5f, 4f);
            RaycastHit2D hit = Physics2D.Raycast(body.position, dir, dist, walls);
            if (hit) dist = Mathf.Max(0.5f, hit.distance - 0.5f);
            Vector2 land = body.position + dir * dist;
            fx.Shard(body.position, dir * dist * 5f, c, 0.25f);
            fx.DropMine(land, c, 1f, 1.3f);
        }
    }

    private void Explode()
    {
        Vector2 center = body.position;
        foreach (var hit in Physics2D.OverlapCircleAll(center, Radius, hitMask))
        {
            if (hit.gameObject == gameObject) continue;
            if (!hit.TryGetComponent(out IDamageable target)) continue;
            if (target is Enemy e && e.IsGuardian) continue; // Bekçi düşman patlamasından etkilenmez

            bool isPlayer = hit.gameObject.layer == LayerMask.NameToLayer("Player");
            Vector2 away = (Vector2)hit.transform.position - center;
            if (isPlayer && target is PlayerHealth ph) ph.TakeHit(Stats.playerDamage * PlayerHealth.ExplosionHp, away);
            else target.TakeDamage(isPlayer ? Stats.playerDamage : Stats.enemyDamage, away);
        }

        if (explosionFxPrefab != null)
        {
            var fx = Instantiate(explosionFxPrefab, center, Quaternion.identity);
            fx.transform.localScale = Vector3.one * Radius * 2f;
            Color c = ColorType.ToColor();
            c.a = 0.85f; // çizimli patlama karelerinin içi zaten seyrek
            fx.color = c;
            Destroy(fx.gameObject, 0.15f);
        }

        if (particlesPrefab != null)
        {
            var ps = Instantiate(particlesPrefab, center, Quaternion.identity);
            var main = ps.main;
            main.startColor = ColorType.ToColor();
            ps.Play();
        }
        Sfx.Play(Sfx.Lib?.explosion);
        CameraShake.Shake(0.3f, 0.25f);

        transform.localScale = BaseSize;
        Die();
    }
}
