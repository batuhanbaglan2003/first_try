using UnityEngine;

// Kalkanlı: yavaşça oyuncuya yürür. Önünde oyuncuya dönük bir kalkan var:
// önden gelen mermiler engellenir, sadece yandan ve arkadan hasar alır (GDD 8). Patlamalar kalkanı aşar.
public class Shielder : Enemy
{
    const float ShieldDistance = 0.55f;
    const float BlockCos = 0.35f; // önden ±70°

    private SpriteRenderer shield;
    private Vector2 facing = Vector2.right;

    protected override void OnSpawn()
    {
        if (shield == null && ArenaFx.Instance != null)
        {
            shield = ArenaFx.Instance.MakeLine(Color.white, 0.38f, 6);
            shield.transform.SetParent(transform, false);
        }
    }

    protected override void Move()
    {
        Vector2 toPlayer = (Vector2)target.position - body.position;
        if (toPlayer.sqrMagnitude > 0.001f)
            facing = Vector2.Lerp(facing, toPlayer.normalized, 0.15f).normalized; // yavaş döner: arkasına dolaşılabilir
        body.linearVelocity = Steer(toPlayer.normalized) * data.moveSpeed * SpeedMultiplier;
    }

    protected override void OnUpdate()
    {
        if (shield == null) return;
        // Kalkan: 6x14 piksel, oyuncuya dönük
        float scale = transform.localScale.x;
        shield.transform.localPosition = (Vector3)(facing * ShieldDistance);
        shield.transform.localRotation = Quaternion.Euler(0, 0, Mathf.Atan2(facing.y, facing.x) * Mathf.Rad2Deg);
        shield.transform.localScale = new Vector3(0.38f, 0.9f, 1f);
        shield.color = Color.Lerp(ColorType.ToColor(), Color.white, 0.6f);
    }

    protected override float ModifyDamage(float amount, Vector2 hitDirection, bool colorBonus)
    {
        if (hitDirection.sqrMagnitude < 0.0001f) return amount;
        // Mermi kalkanın önünden geliyorsa (hareket yönü kalkanın baktığı yönün tersi) engellenir
        bool fromFront = Vector2.Dot(-hitDirection.normalized, facing) > BlockCos;
        return fromFront ? 0f : amount;
    }
}
