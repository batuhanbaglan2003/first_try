using UnityEngine;

// Bukalemun: oyuncuya koşar, 3 sn'de bir rengini değiştirir. Değiştirmeden 0,5 sn önce
// yeni renginde yanıp söner. Öldüğü andaki renginde orb düşürür (GDD 8).
public class Chameleon : Enemy
{
    const float Every = 3f, Warn = 0.5f;

    private float timer;
    private EnemyColor next;
    // Güçlü tür (GDD 0.44): renk değiştirdiği anda 1 sn %60 hızlanır
    const float EliteBoost = 1.6f, EliteBoostTime = 1f;
    private float boostTimer;

    protected override void OnSpawn()
    {
        timer = Every;
        next = ColorType;
        boostTimer = 0f;
    }

    protected override bool CanDodge => !IsGuardian;

    protected override void Move()
    {
        if (boostTimer > 0f) boostTimer -= Time.fixedDeltaTime;
        body.linearVelocity = ChaseVelocity(data.moveSpeed * SpeedMultiplier * (boostTimer > 0f ? EliteBoost : 1f));

        timer -= Time.fixedDeltaTime;
        if (timer < Warn && timer > 0f)
        {
            // Renk görevinde herkes tek renk: rengi değişmez, gerisi aynı
            if (next == ColorType && GameState.Instance.Mission < 0) next = (EnemyColor)(((int)ColorType + Random.Range(1, 4)) % 4);
            sprite.color = Mathf.FloorToInt(timer * 14f) % 2 == 0 ? next.ToColor() : ColorType.ToColor();
        }
        if (timer <= 0f)
        {
            timer = Every;
            SetColorType(next);
            SpecialFor(0.3f);
            if (IsElite) boostTimer = EliteBoostTime;
        }
    }
}
