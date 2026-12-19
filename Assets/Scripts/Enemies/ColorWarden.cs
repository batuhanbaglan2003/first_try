using UnityEngine;

// Renk Kalkancısı: oyuncudan 6 birim uzakta durur. 4 birim içindeki düşmanlara kendi renginde
// bir vuruşu emen kalkan verir, 2 sn'de bir yeniler (GDD 8). Etrafında etki alanını gösteren soluk bir halka var.
public class ColorWarden : Enemy
{
    const float KeepDistance = 6f, Band = 0.6f;
    const float AuraRadius = 5.5f, Every = 1.5f; // 0.67: daha az ama daha etkili (4 → 5,5; 2 → 1,5)
    // Güçlü tür (GDD 0.44): kalkan menzili 6 birim, kendine de kalkan verir (5 sn'de yenilenir)
    const float EliteAuraRadius = 6f, SelfShieldEvery = 5f;
    private float Radius => IsElite ? EliteAuraRadius : AuraRadius;
    private float selfTimer;

    private float timer;
    private SpriteRenderer aura;

    protected override void OnSpawn()
    {
        timer = 0.5f;
        selfTimer = 0f;
        if (aura == null && (AuraSprite != null || RingSprite != null))
        {
            var go = new GameObject("Aura");
            go.transform.SetParent(transform, false);
            aura = go.AddComponent<SpriteRenderer>();
            aura.sprite = WardenAuraFrames != null && WardenAuraFrames.Length > 0 ? WardenAuraFrames[0] : AuraSprite != null ? AuraSprite : RingSprite;
            if (RingMaterial != null) aura.sharedMaterial = RingMaterial;
            aura.sortingOrder = 1;
        }
        if (aura != null)
        {
            // Halka, ebeveynin ölçeğinden bağımsız 4 birim yarıçap
            aura.transform.localScale = Vector3.one * Radius * 2f / aura.sprite.bounds.size.x / transform.localScale.x;
            Color c = ColorType.ToColor();
            c.a = WardenAuraFrames != null && WardenAuraFrames.Length > 0 ? 0.6f : 0.35f; // çizim zaten silik
            aura.color = c;
        }
    }

    // 0.67: alan çizimi yavaşça döner (E paketi)
    protected override void OnUpdate()
    {
        if (aura != null && WardenAuraFrames != null && WardenAuraFrames.Length > 0)
            aura.sprite = Frame(WardenAuraFrames, 1f / 0.18f, Time.time);
    }

    protected override void Move()
    {
        Vector2 toPlayer = (Vector2)target.position - body.position;
        float distance = toPlayer.magnitude;
        Vector2 dir = toPlayer / Mathf.Max(distance, 0.001f);
        float speed = data.moveSpeed * SpeedMultiplier;
        if (distance > KeepDistance + Band) body.linearVelocity = Steer(dir) * speed;
        else if (distance < KeepDistance - Band) body.linearVelocity = Steer(-dir) * speed;
        else body.linearVelocity = Vector2.zero;

        if (IsElite && !HasShield)
        {
            selfTimer -= Time.fixedDeltaTime;
            if (selfTimer <= 0f) { selfTimer = SelfShieldEvery; GiveShield(ColorType.ToColor()); SpecialFor(0.4f); }
        }

        timer -= Time.fixedDeltaTime;
        if (timer > 0f) return;
        timer = Every;
        float r2 = Radius * Radius;
        foreach (var e in Active)
        {
            if (e == this || e is ColorWarden || !e.IsAlive || e.HasShield) continue;
            if (((Vector2)e.transform.position - body.position).sqrMagnitude <= r2) { e.GiveShield(ColorType.ToColor()); SpecialFor(0.4f); }
        }
    }
}
