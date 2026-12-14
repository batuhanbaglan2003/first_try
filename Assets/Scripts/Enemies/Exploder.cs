using UnityEngine;

// Patlayan: oyuncuya koşar, 1,5 birim yaklaşınca durur, 0,6 sn şişip yanıp söner,
// sonra 2 birim yarıçapta patlar. Patlama oyuncuya ve diğer düşmanlara hasar verir (GDD 8).
// Bekçi hâli: patlamaz, oyuncuyu kovalarken 2 sn'de bir arkasına mayın bırakır (GDD 8.1).
public class Exploder : Enemy
{
    const float BlinkInterval = 0.08f;

    [SerializeField] private SpriteRenderer explosionFxPrefab; // kısa süre görünen patlama dairesi
    [SerializeField] private ParticleSystem particlesPrefab;    // patlama partikülleri

    private ExploderData Stats => (ExploderData)data;
    private float fuseTimer;
    private bool lit;
    private int hitMask;
    private float mineTimer;

    protected override void Awake()
    {
        base.Awake();
        hitMask = LayerMask.GetMask("Player", "Enemy");
    }

    public override float ActionProgress => lit && !IsGuardian ? 1f - Mathf.Clamp01(fuseTimer / Stats.fuseTime) : -1f;

    protected override void OnSpawn()
    {
        lit = false;
        mineTimer = 2f;
        transform.localScale = BaseSize;
    }

    protected override void Move()
    {
        if (IsGuardian)
        {
            Vector2 d = (Vector2)target.position - body.position;
            body.linearVelocity = Steer(d.normalized) * data.moveSpeed * 0.8f * SpeedMultiplier;
            mineTimer -= Time.fixedDeltaTime;
            if (mineTimer <= 0f)
            {
                mineTimer = 2f;
                ArenaFx.Instance?.DropMine(body.position, ColorType.ToColor());
            }
            return;
        }

        if (!lit)
        {
            Vector2 toPlayer = (Vector2)target.position - body.position;
            if (toPlayer.magnitude <= Stats.triggerDistance)
            {
                lit = true;
                fuseTimer = Stats.fuseTime;
            }
            else
            {
                body.linearVelocity = Steer(toPlayer.normalized) * data.moveSpeed * SpeedMultiplier;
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

    private void Explode()
    {
        Vector2 center = body.position;
        foreach (var hit in Physics2D.OverlapCircleAll(center, Stats.radius, hitMask))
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
            fx.transform.localScale = Vector3.one * Stats.radius * 2f;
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
