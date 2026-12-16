using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Kırmızı renk boss'u: Dövüş devi (GDD 11.4, boss yenileme). Eski bir dövüş oyununun virüsle bozulmuş devi.
// Hücum (Koç'tan kalan tahminli hücum ve sersemleme), zıplayıp yere vurma, yakında üçlü yumruk.
// Öfke: hücumlar ikişer gelir, ikinci hücum birincinin bittiği yerden döner.
public class BossBrawler : FinalBoss
{
    const float DashSpeed = 18f;
    const int ChargeWave = 13, SlamRing = 18;
    const float SlamAir = 0.8f, SlamRise = 0.25f;
    const float ComboRange = 4.5f, PunchWarn = 0.35f, PunchCone = 60f, PunchReach = 4f;
    const int PunchBullets = 5;

    private readonly List<GameObject> marks = new List<GameObject>();

    public override string DisplayName => Loc.T("DEV", "THE BRAWLER");

    // Yürürken yürüme çizimi
    public override string IdleClip => body != null && body.linearVelocity.sqrMagnitude > 1f ? "walk" : "idle";

    protected override IEnumerator SoloCycle(int cycle)
    {
        // Yakındaysan yumruk; uzakta hücum ve yere vurma sırayla
        int pick;
        if (ToPlayer.magnitude < ComboRange && lastAttack != 2) pick = 2;
        else pick = lastAttack == 0 ? 1 : 0;
        // Oyuncuya doğru hücum yolu çok kısaysa (duvara dayalı) hücum yerine yere vurma
        if (pick == 0 && WallDistance(ToPlayer.normalized) < 2.5f) pick = 1;
        lastAttack = pick;
        switch (pick)
        {
            case 0: CurrentAttack = "charge"; yield return Charges(); break;
            case 1: CurrentAttack = "slam"; yield return Slam(); break;
            default: CurrentAttack = "combo"; yield return Combo(); break;
        }
        yield return Hover(0.9f * Pace, 2.2f, 5f);
    }

    // ----- Hücum -----
    // Normalde 3 hücum. Öfkede 2 çift: çiftin ikincisi kısa uyarıyla hemen döner. Son hücum duvara çarparsa sersemler.
    private IEnumerator Charges()
    {
        bool rage = Rage;
        int charges = rage ? 4 : 3;
        for (int i = 0; i < charges; i++)
        {
            bool second = rage && i % 2 == 1;
            if (!second) yield return SeekSight(1.5f, 2.5f);
            moveVelocity = Vector2.zero;
            Vector2 dir = Aim();
            float length = WallDistance(dir);
            var line = AddLine(ColorType.ToColor(), 0.2f);
            float warn = second ? 0.3f : ChargeWarn * (rage ? 0.8f : 1f) + 0.1f;
            AttackPose(warn + length / DashSpeed + 0.3f);
            PoseAs("charge", warn + length / DashSpeed + 0.3f);
            for (float t = 0f; t < warn; t += Time.deltaTime)
            {
                if (t < warn - 0.2f)
                {
                    dir = Aim();
                    length = WallDistance(dir);
                }
                if (line != null)
                {
                    ArenaFx.PlaceLine(line, body.position, body.position + dir * length, 0.2f);
                    Color lc = ColorType.ToColor();
                    lc.a = Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.9f : 0.35f;
                    line.color = lc;
                }
                sprite.color = Mathf.FloorToInt(t * 16f) % 2 == 0 ? Color.white : ColorType.ToColor();
                yield return null;
            }
            RemoveLine(line);
            sprite.color = ColorType.ToColor();

            Sfx.Play(Sfx.Lib?.dash, 0.9f);
            Vector2 start = body.position;
            float maxTime = length / DashSpeed + 0.25f;
            for (float t = 0f; t < maxTime && Vector2.Distance(start, body.position) < length; t += Time.deltaTime)
            {
                moveVelocity = dir * DashSpeed;
                yield return null;
            }
            moveVelocity = Vector2.zero;

            bool hitWall = length < 19f;
            Vector2 hitPoint = body.position + dir * BodyRadius;
            CameraShake.Shake(0.25f, 0.35f);
            ArenaFx.Instance?.Explosion(hitPoint, 1.6f, ColorType.ToColor(), 0f);
            float away = AngleOf(-dir);
            for (int k = 0; k < ChargeWave; k++)
                ShootFrom(hitPoint - dir * 0.4f, away - 80f + k * 160f / (ChargeWave - 1), 5.5f);

            if (i == charges - 1 && hitWall) yield return Stunned(rage ? 0.75f : 1.1f);
            else if (rage && !second) yield return new WaitForSeconds(0.1f); // çiftin ikincisi hemen
            else yield return new WaitForSeconds(0.45f * Pace);
        }
    }

    // Kaçış yönünü tahmin eder: hücumun sana varma süresinin bir kısmı kadar ileriye
    private Vector2 Aim()
    {
        float lead = ToPlayer.magnitude / DashSpeed * 0.7f;
        Vector2 d = Predict(lead) - body.position;
        return d.sqrMagnitude > 0.01f ? d.normalized : ToPlayer.normalized;
    }

    // ----- Zıplayıp yere vurma -----
    // Düşeceği yer (gideceğin yerin tahmini) yerde yanıp söner; boss büyüyerek oraya süzülür, iner, 18'li halka.
    private IEnumerator Slam()
    {
        yield return Warn(SlamRise);
        Color c = ColorType.ToColor();
        Vector2 target = Predict(SlamAir);
        target.x = Mathf.Clamp(target.x, -arenaHalf.x + BodyRadius + 0.3f, arenaHalf.x - BodyRadius - 0.3f);
        target.y = Mathf.Clamp(target.y, -arenaHalf.y + BodyRadius + 0.3f, arenaHalf.y - BodyRadius - 0.3f);
        var fx = ArenaFx.Instance;
        var disc = fx != null ? fx.MakeMarker(false, new Color(c.r, c.g, c.b, 0.15f), 2.2f) : null;
        var ring = fx != null ? fx.MakeMarker(true, c, 2.2f) : null;
        if (disc != null) { disc.transform.position = target; marks.Add(disc.gameObject); }
        if (ring != null) { ring.transform.position = target; marks.Add(ring.gameObject); }

        AttackPose(SlamAir + 0.4f);
        PoseAs("jump", SlamAir);
        Vector2 from = body.position;
        for (float t = 0f; t < SlamAir; t += Time.deltaTime)
        {
            float k = t / SlamAir;
            // Havada: büyür (yükseklik), düşeceği yere doğru süzülür
            transform.localScale = BaseSize * (1f + 0.35f * Mathf.Sin(k * Mathf.PI));
            Vector2 want = Vector2.Lerp(from, target, Mathf.SmoothStep(0f, 1f, Mathf.Min(1f, k * 1.15f)));
            // Hız eğrinin türevinden (kare hızından bağımsız) + konum hatasını yumuşak düzelten küçük pay
            float u = Mathf.Min(1f, k * 1.15f);
            Vector2 curve = u < 1f ? (target - from) * (6f * u * (1f - u) * 1.15f / SlamAir) : Vector2.zero;
            moveVelocity = curve + (want - body.position) * 6f;
            if (ring != null) ring.color = new Color(c.r, c.g, c.b, Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.9f : 0.35f);
            yield return null;
        }
        moveVelocity = Vector2.zero;
        transform.localScale = BaseSize;
        ClearMarks();
        PoseAs("land", 0.4f);

        CameraShake.Shake(0.3f, 0.4f);
        Sfx.Play(Sfx.Lib?.explosion, 0.7f);
        fx?.Explosion(body.position, 2.2f, c, 0f);
        float off = Random.Range(0f, 360f);
        for (int k = 0; k < SlamRing; k++) Shoot(off + k * 360f / SlamRing, 5.5f);
        yield return new WaitForSeconds(0.3f * Pace);
    }

    // ----- Üçlü yumruk -----
    // Her yumruktan önce oyuncuya bakan koni yanıp söner, sonra koniye 5'li yelpaze ve küçük bir adım.
    private IEnumerator Combo()
    {
        Color c = ColorType.ToColor();
        for (int p = 0; p < 3; p++)
        {
            moveVelocity = Vector2.zero;
            Vector2 dir = ToPlayer.normalized;
            float baseAngle = AngleOf(dir);
            var cone = new SpriteRenderer[3];
            for (int i = 0; i < cone.Length; i++) cone[i] = AddLine(c, 0.12f);
            AttackPose(PunchWarn + 0.3f);
            PoseAs("punch", PunchWarn * (p == 0 ? 1.4f : 1f) + 0.3f);
            float warn = PunchWarn * (p == 0 ? 1.4f : 1f);
            for (float t = 0f; t < warn; t += Time.deltaTime)
            {
                for (int i = 0; i < cone.Length; i++)
                {
                    if (cone[i] == null) continue;
                    float a = (baseAngle - PunchCone / 2f + i * PunchCone / 2f) * Mathf.Deg2Rad;
                    Vector2 d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    ArenaFx.PlaceLine(cone[i], body.position + d * BodyRadius, body.position + d * (BodyRadius + PunchReach), 0.12f);
                    Color lc = c;
                    lc.a = Mathf.FloorToInt(t * 16f) % 2 == 0 ? 0.85f : 0.3f;
                    cone[i].color = lc;
                }
                yield return null;
            }
            foreach (var l in cone) RemoveLine(l);

            Sfx.Play(Sfx.Lib?.dash, 0.7f);
            CameraShake.Shake(0.12f, 0.18f);
            for (int k = 0; k < PunchBullets; k++)
                Shoot(baseAngle - PunchCone / 2f + k * PunchCone / (PunchBullets - 1), 7f);
            // Yumrukla birlikte öne küçük adım
            for (float t = 0f; t < 0.12f; t += Time.deltaTime)
            {
                moveVelocity = BossSteer(dir * 6f);
                yield return null;
            }
            moveVelocity = Vector2.zero;
            yield return new WaitForSeconds(0.15f * Pace);
        }
    }

    private void ClearMarks()
    {
        foreach (var m in marks) if (m != null) Destroy(m);
        marks.Clear();
    }

    protected override void OnHalt()
    {
        ClearMarks();
        transform.localScale = BaseSize;
    }
}
