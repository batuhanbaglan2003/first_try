using UnityEngine;

// Kalkanlı: yavaşça oyuncuya yürür. Önünde oyuncuya dönük bir kalkan var:
// önden gelen mermiler engellenir, sadece yandan ve arkadan hasar alır (GDD 8). Patlamalar kalkanı aşar.
// Kalkan saniyede en fazla TurnSpeed derece döner: etrafında dolaşan oyuncu arkasını bulur.
// Kalkanın kendi canı var: önden ShieldHealth hasar emince kırılır, ShieldRegrow sn sonra geri gelir.
public class Shielder : Enemy
{
    const float ShieldDistance = 0.55f;
    const float BlockCos = 0.57f;   // önden ±55°
    const float EliteBlockCos = -0.5f; // güçlü tür: önden ve iki yandan korur, sadece arkadan (±60°) hasar alır (GDD 0.44)
    const float EliteSideAngle = 80f;  // yan kalkanların açısı
    const float TurnSpeed = 70f;    // derece/sn (oyuncu 3 birimden dolaşınca ~95°/sn döner)
    const float ShieldHealth = 30f;
    const float ShieldRegrow = 4f;
    // Bekçi numarası (GDD 9.4): önde ve arkada iki kalkan, oyuncudan bağımsız sürekli döner; açık yanlar sürekli değişir
    const float GuardianSpin = 55f, GuardianShieldHealth = 90f;
    // 0.68: Kalkanlı Bekçi 5 sn'de bir 0,6 sn titreyip uyarır, sonra 0,35 sn 3,5x hızla atılır (O8)
    const float LungeEvery = 5f, LungeWarn = 0.6f, LungeTime = 0.35f, LungeSpeed = 3.5f, LungeShakeSpeed = 1.5f;
    private float MaxShield => IsGuardian ? GuardianShieldHealth : ShieldHealth;

    private float shieldHealth = ShieldHealth;
    private float brokenTimer;   // > 0: kalkan kırık
    private float shieldFlash;   // kalkan vuruş alınca kısa beyaz
    private float lungeTimer;    // 0.68: > LungeWarn bekleme, (0, LungeWarn] uyarı, (-LungeTime, 0] atılma (O8)
    private Vector2 lungeDir, lungeShake;
    private int lungeStep;

    public override float WarnProgress => IsGuardian && lungeTimer > 0f && lungeTimer <= LungeWarn ? 1f - lungeTimer / LungeWarn : -1f;

    private SpriteRenderer shield;
    private readonly SpriteRenderer[] sides = new SpriteRenderer[2]; // güçlü türün yan kalkanları
    private Vector2 facing = Vector2.right;
    private float breakTime = -1f; // 0.67: kırılma canlandırmasının geçen süresi
    private static bool Drawn => ShielderIdle != null && ShielderIdle.Length > 0;

    protected override void OnSpawn()
    {
        shieldHealth = MaxShield;
        brokenTimer = 0f;
        lungeTimer = LungeEvery; // 0.68: ilk hamle 5 sn sonra (O8)
        lungeDir = Vector2.zero;
        lungeStep = 0;
        // Kalkan doğarken oyuncuya dönük başlar
        if (target != null)
        {
            Vector2 d = (Vector2)target.position - (Vector2)transform.position;
            if (d.sqrMagnitude > 0.001f) facing = d.normalized;
        }
        if (shield == null && ArenaFx.Instance != null)
        {
            shield = ArenaFx.Instance.MakeLine(Color.white, 0.38f, 6);
            shield.transform.SetParent(transform, false);
        }
        if (IsElite && sides[0] == null && ArenaFx.Instance != null)
            for (int i = 0; i < 2; i++)
            {
                sides[i] = ArenaFx.Instance.MakeLine(Color.white, 0.38f, 6);
                sides[i].transform.SetParent(transform, false);
            }
        if (IsGuardian && sides[0] == null && ArenaFx.Instance != null)
        {
            sides[0] = ArenaFx.Instance.MakeLine(Color.white, 0.38f, 6);
            sides[0].transform.SetParent(transform, false);
        }
        for (int i = 0; i < 2; i++) if (sides[i] != null) sides[i].gameObject.SetActive(IsElite || IsGuardian && i == 0);
    }

    protected override void Move()
    {
        Vector2 toPlayer = (Vector2)target.position - body.position;
        if (IsGuardian)
        {
            facing = Quaternion.Euler(0f, 0f, GuardianSpin * Time.fixedDeltaTime) * facing;
            // 0.68: Kalkanlı Bekçi kalkan hamlesi (5 sn'de bir, 0,6 sn titreme uyarısı + 0,35 sn 3,5x atılma) (O8)
            float prev = lungeTimer;
            lungeTimer -= Time.fixedDeltaTime;
            if (prev > LungeWarn && lungeTimer <= LungeWarn)
            {
                lungeDir = toPlayer.sqrMagnitude > 0.001f ? toPlayer.normalized : facing;
                Sfx.Play(Sfx.Lib?.dashWarning, 0.6f);
            }
            if (lungeTimer > 0f && lungeTimer <= LungeWarn)
            {
                if (lungeStep++ % 2 == 0) lungeShake = Random.insideUnitCircle.normalized * LungeShakeSpeed;
                else lungeShake = -lungeShake;
                body.linearVelocity = lungeShake;
                sprite.color = Mathf.FloorToInt(lungeTimer * 20f) % 2 == 0 ? Color.white : ColorType.ToColor();
                return;
            }
            if (lungeTimer <= 0f && lungeTimer > -LungeTime)
            {
                if (prev > 0f)
                {
                    sprite.color = ColorType.ToColor();
                    if (toPlayer.sqrMagnitude > 0.001f) lungeDir = toPlayer.normalized;
                    SpecialFor(LungeTime);
                }
                body.linearVelocity = lungeDir * data.moveSpeed * LungeSpeed * SpeedMultiplier;
                return;
            }
            if (lungeTimer <= -LungeTime)
            {
                lungeTimer = LungeEvery;
                lungeDir = Vector2.zero;
            }
        }
        else if (toPlayer.sqrMagnitude > 0.001f)
            facing = Vector3.RotateTowards(facing, toPlayer.normalized, TurnSpeed * Mathf.Deg2Rad * Time.fixedDeltaTime, 0f);
        body.linearVelocity = ChaseVelocity(data.moveSpeed * SpeedMultiplier);
    }

    protected override void OnUpdate()
    {
        if (shield == null) return;
        if (brokenTimer > 0f)
        {
            brokenTimer -= Time.deltaTime;
            if (brokenTimer <= 0f)
            {
                shieldHealth = MaxShield;
                ArenaFx.Instance?.Mark((Vector2)transform.position + facing * ShieldDistance * BodyScale, Color.white, 0.25f, 0.8f);
            }
        }
        if (shieldFlash > 0f) shieldFlash -= Time.deltaTime;
        float angle = Mathf.Atan2(facing.y, facing.x) * Mathf.Rad2Deg;
        shield.transform.localPosition = (Vector3)(facing * ShieldDistance * BodyScale);
        if (Drawn)
        {
            // 0.67: çizilmiş kalkan (24x8, kavisi yukarı): kavis oyuncuya döner; kırılınca parçalanma kareleri
            shield.transform.localRotation = Quaternion.Euler(0, 0, angle - 90f);
            shield.transform.localScale = Vector3.one * (0.9f * BodyScale / 1.5f * 1.15f);
            if (brokenTimer > 0f && breakTime >= 0f)
            {
                breakTime += Time.deltaTime;
                int f = Mathf.FloorToInt(breakTime / 0.08f);
                if (f < ShielderBreak.Length) shield.sprite = ShielderBreak[f];
                else breakTime = -1f;
            }
            else if (shieldFlash > 0f && ShielderHit != null && ShielderHit.Length > 0) shield.sprite = ShielderHit[0];
            else shield.sprite = Frame(ShielderIdle, 1f / 0.24f, Time.time);
            shield.enabled = brokenTimer <= 0f || breakTime >= 0f;
        }
        else
        {
            // Kalkan: 6x14 piksel, oyuncuya dönük
            shield.enabled = brokenTimer <= 0f;
            shield.transform.localRotation = Quaternion.Euler(0, 0, angle);
            shield.transform.localScale = new Vector3(0.38f, 0.9f * BodyScale, 1f); // boyu gövdeyle büyür (0.31)
        }
        // Hasar aldıkça soluklaşır, vuruşta kısa beyaz parlar
        Color c = Color.Lerp(ColorType.ToColor(), Color.white, 0.6f);
        c.a = Mathf.Lerp(0.35f, 1f, shieldHealth / MaxShield);
        shield.color = shieldFlash > 0f ? Color.white : c;
        if (IsGuardian && sides[0] != null)
        {
            // Arka kalkan: öndekinin tam tersi
            sides[0].enabled = shield.enabled;
            sides[0].sprite = shield.sprite;
            sides[0].transform.localPosition = -shield.transform.localPosition;
            sides[0].transform.localRotation = shield.transform.localRotation * (Drawn ? Quaternion.Euler(0, 0, 180f) : Quaternion.identity);
            sides[0].transform.localScale = shield.transform.localScale;
            sides[0].color = shield.color;
        }
        if (!IsElite) return;
        for (int i = 0; i < 2; i++)
        {
            if (sides[i] == null) continue;
            float a = Mathf.Atan2(facing.y, facing.x) * Mathf.Rad2Deg + (i == 0 ? EliteSideAngle : -EliteSideAngle);
            Vector2 d = new Vector2(Mathf.Cos(a * Mathf.Deg2Rad), Mathf.Sin(a * Mathf.Deg2Rad));
            sides[i].enabled = shield.enabled;
            sides[i].transform.localPosition = (Vector3)(d * ShieldDistance * BodyScale);
            sides[i].sprite = shield.sprite;
            sides[i].transform.localRotation = Quaternion.Euler(0, 0, Drawn ? a - 90f : a);
            sides[i].transform.localScale = shield.transform.localScale;
            sides[i].color = shield.color;
        }
    }

    protected override float ModifyDamage(float amount, Vector2 hitDirection, bool colorBonus)
    {
        if (hitDirection.sqrMagnitude < 0.0001f) return amount;
        // Mermi kalkanın önünden geliyorsa (hareket yönü kalkanın baktığı yönün tersi) engellenir
        float dot = Vector2.Dot(-hitDirection.normalized, facing);
        bool fromFront = IsGuardian ? Mathf.Abs(dot) > BlockCos : dot > (IsElite ? EliteBlockCos : BlockCos);
        if (!fromFront || brokenTimer > 0f) return amount;

        // Kalkan emer; kırılınca fazlası geçmez, sonraki vuruşlar önden de işler
        shieldHealth -= amount;
        shieldFlash = 0.05f;
        SpecialFor(0.25f);
        if (shieldHealth <= 0f)
        {
            brokenTimer = ShieldRegrow;
            breakTime = Drawn && ShielderBreak != null && ShielderBreak.Length > 0 ? 0f : -1f;
            Vector2 at = (Vector2)transform.position + facing * ShieldDistance * BodyScale;
            ArenaFx.Instance?.Mark(at, Color.Lerp(ColorType.ToColor(), Color.white, 0.6f), 0.3f, 1.1f);
            CameraShake.Shake(0.08f, 0.08f);
            Sfx.Play(Sfx.Lib?.hit, 0.8f);
        }
        return 0f;
    }
}
