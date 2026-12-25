using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Kırmızı renk boss'u: Dövüş devi (GDD 11.4, boss yenileme). Eski bir dövüş oyununun virüsle bozulmuş devi.
// Hücum (Koç'tan kalan tahminli hücum ve sersemleme), zıplayıp yere vurma, yakında üçlü yumruk.
// Öfke: hücumlar ikişer gelir, ikinci hücum birincinin bittiği yerden döner.
public class BossBrawler : FinalBoss
{
    // 0.68: hücum ve yere vurma güçlendirmesi (DashSpeed 18→20, ChargeWave 13→16, SlamRing 18→20, öfke 2. halka 12, SlamAir 0.8→0.65)
    const float DashSpeed = 20f;
    const int ChargeWave = 16, SlamRing = 20, SlamRingRage = 12;
    const float SlamAir = 0.65f, SlamRise = 0.25f;
    // 0.68: yumruk sıkılaştırması (PunchWarn 0.35→0.28, PunchReach 4→4.5, PunchBullets 5→6; öfke 4. yumruk 72° ve 7 mermi)
    const float ComboRange = 4.5f, PunchWarn = 0.28f, PunchCone = 60f, PunchConeRage = 72f, PunchReach = 4.5f;
    const int PunchBullets = 6, PunchBulletsRage = 7;
    const float ShockwaveFrameTime = 0.07f, PunchConeFrameTime = 0.095f;

    [SerializeField] private Sprite[] shockwaveFrames; // FxShockwave (80x80, play: 5 kare, 70 ms)
    [SerializeField] private Sprite[] punchConeFrames; // FxPunchCone (72x84, play: 3 kare, 95 ms)

    private readonly List<GameObject> marks = new List<GameObject>();
    private readonly List<GameObject> fxObjects = new List<GameObject>();

    public override string DisplayName => Loc.T("DEV", "THE BRAWLER");
    protected override BulletArt Shot => BulletArt.Crescent;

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
        // 0.68: tempo artışı (Hover 0.9f*Pace, 2.2f, 5f → 0.5f*Pace, 2.8f, 6f)
        yield return Hover(0.5f * Pace, 2.8f, 6f);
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
            // 0.68: görüş arama hızlandı (SeekSight 1.5f, 2.5f → 1.0f, 3.0f)
            if (!second) yield return SeekSight(1.0f, 3.0f);
            moveVelocity = Vector2.zero;
            Vector2 dir = Aim();
            float length = WallDistance(dir);
            var line = AddLine(ColorType.ToColor(), 0.2f);
            // 0.68: hücum uyarıları kısaldı (ikinci hücum 0.3→0.25, normal +0.1→+0.02)
            float warn = second ? 0.25f : ChargeWarn * (rage ? 0.8f : 1f) + 0.02f;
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
            // 0.68: hücum sonu patlama görseli 1.6 → 1.8
            if (shockwaveFrames != null && shockwaveFrames.Length > 0)
            {
                Sfx.Play(Sfx.Lib?.explosion, 0.6f);
                StartCoroutine(PlayShockwave(hitPoint, 1.8f, ColorType.ToColor()));
            }
            else ArenaFx.Instance?.Explosion(hitPoint, 1.8f, ColorType.ToColor(), 0f);
            float away = AngleOf(-dir);
            for (int k = 0; k < ChargeWave; k++)
                ShootFrom(hitPoint - dir * 0.4f, away - 80f + k * 160f / (ChargeWave - 1), 5.5f);

            // 0.68: sersemleme kısaldı (1.1 → 0.9, öfke 0.75 → 0.6)
            if (i == charges - 1 && hitWall) yield return Stunned(rage ? 0.6f : 0.9f);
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
        // 0.68: yere vurma patlama görseli 2.2 → 2.5
        if (shockwaveFrames != null && shockwaveFrames.Length > 0)
            StartCoroutine(PlayShockwave(body.position, 2.5f, c));
        else fx?.Explosion(body.position, 2.5f, c, 0f);
        float off = Random.Range(0f, 360f);
        for (int k = 0; k < SlamRing; k++) Shoot(off + k * 360f / SlamRing, 5.5f);
        // 0.68: öfkede 0.35 sn sonra dönüşümlü açıyla ikinci 12'li halka
        if (Rage)
        {
            yield return new WaitForSeconds(0.35f);
            float off2 = off + 180f / SlamRingRage;
            for (int k = 0; k < SlamRingRage; k++) Shoot(off2 + k * 360f / SlamRingRage, 5.5f);
            Sfx.Play(Sfx.Lib?.explosion, 0.5f);
        }
        yield return new WaitForSeconds(0.3f * Pace);
    }

    // ----- Üçlü yumruk -----
    // Her yumruktan önce oyuncuya bakan koni yanıp söner, sonra koniye yelpaze ve küçük bir adım.
    // 0.68: öfkede 4 yumruk; dördüncüsü geniş koni (72°) ve 7 mermi; adım 0.12 → 0.16 sn
    private IEnumerator Combo()
    {
        Color c = ColorType.ToColor();
        int punches = Rage ? 4 : 3;
        for (int p = 0; p < punches; p++)
        {
            bool wide = p == 3;
            float coneDeg = wide ? PunchConeRage : PunchCone;
            int bullets = wide ? PunchBulletsRage : PunchBullets;
            moveVelocity = Vector2.zero;
            Vector2 dir = ToPlayer.normalized;
            float baseAngle = AngleOf(dir);
            bool hasConeArt = punchConeFrames != null && punchConeFrames.Length > 0;
            SpriteRenderer coneArt = null;
            SpriteRenderer[] cone = null;
            if (hasConeArt)
            {
                var go = new GameObject("FxPunchCone");
                coneArt = go.AddComponent<SpriteRenderer>();
                coneArt.sortingOrder = 7;
                if (sprite != null && sprite.sharedMaterial != null) coneArt.sharedMaterial = sprite.sharedMaterial;
                lines.Add(coneArt);
            }
            else
            {
                cone = new SpriteRenderer[3];
                for (int i = 0; i < cone.Length; i++) cone[i] = AddLine(c, 0.12f);
            }
            AttackPose(PunchWarn + 0.3f);
            PoseAs("punch", PunchWarn * (p == 0 ? 1.4f : 1f) + 0.3f);
            float warn = PunchWarn * (p == 0 ? 1.4f : 1f);
            for (float t = 0f; t < warn; t += Time.deltaTime)
            {
                Color lc = c;
                lc.a = Mathf.FloorToInt(t * 16f) % 2 == 0 ? 0.85f : 0.3f;
                if (hasConeArt)
                {
                    if (coneArt != null)
                    {
                        // 72x84 (16 PPU = 4,5 birim uzun, 60 derece), sağa bakan koni; yumruk yönüne döner ve PunchReach'e ölçeklenir
                        coneArt.transform.position = body.position + dir * (BodyRadius + PunchReach * 0.5f);
                        coneArt.transform.rotation = Quaternion.Euler(0f, 0f, baseAngle);
                        float reachScale = PunchReach / 4.5f;
                        coneArt.transform.localScale = new Vector3(reachScale, reachScale * (coneDeg / PunchCone), 1f);
                        int fi = Mathf.FloorToInt(t / PunchConeFrameTime) % punchConeFrames.Length;
                        if (punchConeFrames[fi] != null) coneArt.sprite = punchConeFrames[fi];
                        coneArt.color = lc;
                    }
                }
                else
                {
                    for (int i = 0; i < cone.Length; i++)
                    {
                        if (cone[i] == null) continue;
                        float a = (baseAngle - coneDeg / 2f + i * coneDeg / 2f) * Mathf.Deg2Rad;
                        Vector2 d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                        ArenaFx.PlaceLine(cone[i], body.position + d * BodyRadius, body.position + d * (BodyRadius + PunchReach), 0.12f);
                        cone[i].color = lc;
                    }
                }
                yield return null;
            }
            if (hasConeArt) RemoveLine(coneArt);
            else foreach (var l in cone) RemoveLine(l);

            Sfx.Play(Sfx.Lib?.dash, 0.7f);
            CameraShake.Shake(0.12f, 0.18f);
            for (int k = 0; k < bullets; k++)
                Shoot(baseAngle - coneDeg / 2f + k * coneDeg / (bullets - 1), 7f);
            // 0.68: yumruk adımı 0.12 → 0.16 sn (daha baskıcı takip)
            for (float t = 0f; t < 0.16f; t += Time.deltaTime)
            {
                moveVelocity = BossSteer(dir * 6f);
                yield return null;
            }
            moveVelocity = Vector2.zero;
            yield return new WaitForSeconds(0.15f * Pace);
        }
    }

    // 80x80 (16 PPU = 5 birim) şok dalgası çizimini yarıçapa ölçekleyip oynatır
    private IEnumerator PlayShockwave(Vector2 pos, float radius, Color color)
    {
        var go = new GameObject("FxShockwave");
        go.transform.position = pos;
        go.transform.localScale = Vector3.one * (radius * 2f / 5f);
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sortingOrder = 12;
        if (sprite != null && sprite.sharedMaterial != null) sr.sharedMaterial = sprite.sharedMaterial;
        sr.color = new Color(color.r, color.g, color.b, 0.85f);
        fxObjects.Add(go);
        for (int i = 0; i < shockwaveFrames.Length; i++)
        {
            if (go == null) yield break;
            if (shockwaveFrames[i] != null) sr.sprite = shockwaveFrames[i];
            yield return new WaitForSeconds(ShockwaveFrameTime);
        }
        fxObjects.Remove(go);
        if (go != null) Destroy(go);
    }

    private void ClearMarks()
    {
        foreach (var m in marks) if (m != null) Destroy(m);
        marks.Clear();
    }

    private void ClearFx()
    {
        foreach (var g in fxObjects) if (g != null) Destroy(g);
        fxObjects.Clear();
    }

    protected override void OnHalt()
    {
        ClearMarks();
        ClearFx();
        transform.localScale = BaseSize;
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        ClearMarks();
        ClearFx();
    }
}
