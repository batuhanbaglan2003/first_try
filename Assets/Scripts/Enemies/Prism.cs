using System.Collections;
using UnityEngine;

// Prizma: yavaşça oyuncuya yürür. Sadece kendi rengindeki renkli silahtan tam hasar alır,
// diğer her şeyden %20 (GDD 8). Üstünde dönen bir prizma parlar.
public class Prism : Enemy
{
    const float OtherDamage = 0.2f;
    // Güçlü tür (GDD 0.44): 2,5 sn'de bir, 0,6 sn uyarı çizgisinden sonra 3 ışınlık yelpaze (±20°). Yön uyarının başında kilitlenir.
    const float BeamEvery = 2.5f, BeamWarn = 0.6f, BeamTime = 0.25f, BeamLength = 12f, BeamHalfWidth = 0.35f; // 0.68: BeamEvery 4 → 2,5, BeamLength 9 → 12 (O11)
    const float MoveSpeedBonus = 1.3f; // 0.68: Prizma yürüme hızı +%30 (O11)
    const float EliteFanAngle = 20f;   // 0.68: güçlü Prizma 3 ışınlık yelpaze (±20°) (O11)

    private Transform spinner;
    private float beamTimer;
    private Vector2 beamDir;
    private bool beamHit;
    private readonly SpriteRenderer[] beamLines = new SpriteRenderer[3]; // 0.68: 3 ışınlık yelpaze (O11)
    private PlayerHealth playerHealth;
    private static int wallMaskP;
    // Bekçinin büyük hareketi (GDD 8.1): sırayla üçe bölünme ve 3 kollu dönen ışın.
    // Bölününce üçü de ışın atar; gerçeği vurulursa kopyalar kırılır ve sersemler. Vurulmazsa kopyalar kaybolur, açık vermez.
    const float ArmsWarn = 1f, ArmsTime = 3f, ArmsSpin = 35f, ArmsLength = 7f, ArmsHitGap = 0.8f;
    const float SplitTime = 0.45f, SplitDistance = 5.5f, SplitWarn = 1.1f, SplitLock = 0.3f, SplitFire = 0.3f, SplitRest = 0.7f;
    const int SplitVolleys = 3;
    private bool armsNext, splitDone, revealed;
    private readonly SpriteRenderer[] arms = new SpriteRenderer[3];
    private readonly PrismCopy[] copies = new PrismCopy[2];

    protected override void OnSpawn()
    {
        beamTimer = BeamEvery * Random.Range(0.6f, 1f);
        armsNext = splitDone = revealed = false;
        HideBeam();
        if (target != null) target.TryGetComponent(out playerHealth);
        if (spinner == null && ArenaFx.Instance != null)
        {
            spinner = new GameObject("Prism").transform;
            spinner.SetParent(transform, false);
            for (int i = 0; i < 2; i++)
            {
                var l = ArenaFx.Instance.MakeLine(Color.white, 0.12f, 6);
                l.transform.SetParent(spinner, false);
                l.transform.localScale = new Vector3(1.5f, 0.12f, 1f);
                l.transform.localRotation = Quaternion.Euler(0, 0, i * 90f);
            }
        }
    }

    protected override void OnDeath() => HideBeam();
    private void OnDestroy()
    {
        foreach (var a in arms) if (a != null) Destroy(a.gameObject);
        foreach (var b in beamLines) if (b != null) Destroy(b.gameObject);
        BreakCopies();
    }

    // ---------- Bekçinin büyük hareketi ----------

    protected override bool HasBigMove => true;
    private bool opens;
    protected override bool BigOpens => opens;

    protected override IEnumerator BigMove()
    {
        if (wallMaskP == 0) wallMaskP = LayerMask.GetMask("Wall", "Pit"); // 0.67: ışın çukurda durur
        bool turn = armsNext;
        armsNext = !armsNext;
        opens = turn;
        return turn ? Arms() : Split();
    }

    // 3 kollu dönen ışın: uyarıda ince çizgiler, sonra kalın ışınlar; değen oyuncu 0,8 sn'de bir vurulur
    private IEnumerator Arms()
    {
        float angle = Random.Range(0f, 360f), cooldown = 0f;
        Sfx.Warn(0.6f);
        for (float t = 0f; t < ArmsWarn + ArmsTime; t += Time.fixedDeltaTime)
        {
            bool firing = t >= ArmsWarn;
            bigWarn = firing ? -1f : t / ArmsWarn;
            if (firing) angle += ArmsSpin * Time.fixedDeltaTime;
            cooldown -= Time.fixedDeltaTime;
            for (int i = 0; i < 3; i++)
                if (Ray(i, body.position, Direction(angle + i * 120f), ArmsLength, firing, t) && cooldown <= 0f) { cooldown = ArmsHitGap; Hurt(Direction(angle + i * 120f)); }
            yield return Step;
        }
    }

    private IEnumerator Split()
    {
        // Oyuncunun çevresinde üç yer; gerçeği rastgele birine gider
        var spots = new Vector2[3];
        float off = Random.Range(0f, 360f);
        for (int i = 0; i < 3; i++) spots[i] = Spot(off + i * 120f);
        int mine = Random.Range(0, 3);
        Vector2 from = body.position;
        for (int i = 0, k = 0; i < 3; i++) if (i != mine) copies[k++] = PrismCopy.Make(this, from, 0.45f * BodyScale * GuardianScale);
        SetVulnerable(false);
        Sfx.Warn(0.6f);
        for (float t = 0f; t < SplitTime; t += Time.fixedDeltaTime)
        {
            float e = Mathf.SmoothStep(0f, 1f, t / SplitTime);
            Teleport(Vector2.Lerp(from, spots[mine], e));
            for (int i = 0, k = 0; i < 3; i++)
            {
                if (i == mine) continue;
                if (copies[k] != null) copies[k].transform.position = Vector2.Lerp(from, spots[i], e);
                k++;
            }
            yield return Step;
        }
        Teleport(spots[mine]);
        SetVulnerable(true);
        splitDone = true;

        var dirs = new Vector2[3];
        for (int v = 0; v < SplitVolleys; v++)
        {
            bool hit = false;
            for (float t = 0f; t < SplitWarn + SplitFire + SplitRest; t += Time.fixedDeltaTime)
            {
                if (revealed) { opens = true; yield break; }
                bool resting = t >= SplitWarn + SplitFire, firing = t >= SplitWarn;
                for (int i = 0; i < 3; i++)
                {
                    PrismCopy copy = i == 0 ? null : copies[i - 1];
                    if (resting || i > 0 && (copy == null || copy.Broken)) { if (arms[i] != null) arms[i].gameObject.SetActive(false); continue; }
                    Vector2 at = i == 0 ? body.position : (Vector2)copy.transform.position;
                    if (t < SplitWarn - SplitLock) dirs[i] = ((Vector2)target.position - at).normalized;
                    if (Ray(i, at, dirs[i], BeamLength, firing, t) && !hit) { hit = true; Hurt(dirs[i]); }
                }
                yield return Step;
            }
        }
    }

    protected override void OnBigEnd()
    {
        splitDone = revealed = false;
        HideArms();
        BreakCopies();
        SetVulnerable(true);
    }

    private void BreakCopies()
    {
        for (int i = 0; i < copies.Length; i++)
        {
            if (copies[i] != null) { if (gameObject.activeInHierarchy) copies[i].Break(); else Destroy(copies[i].gameObject); }
            copies[i] = null;
        }
    }

    // Oyuncunun çevresinde duvarsız bir yer; sığmazsa yaklaşır
    private Vector2 Spot(float angle)
    {
        float r = 0.45f * BodyScale * GuardianScale;
        for (float d = SplitDistance; d >= 3.5f; d -= 0.5f)
            for (int k = 0; k < 5; k++)
            {
                Vector2 p = (Vector2)target.position + Direction(angle + (k + 1) / 2 * (k % 2 == 0 ? 12f : -12f)) * new Vector2(d, d * 0.75f); // ekran yassı: üstte ve altta daha yakın
                if (WaveSpawner.Instance != null) p = WaveSpawner.Instance.ClampToArena(p);
                if (Vector2.Distance(p, target.position) > 3f && Physics2D.OverlapCircle(p, r, wallMaskP) == null) return p;
            }
        return body.position;
    }

    private static Vector2 Direction(float deg) => new Vector2(Mathf.Cos(deg * Mathf.Deg2Rad), Mathf.Sin(deg * Mathf.Deg2Rad));

    private void Hurt(Vector2 dir) { if (playerHealth != null) playerHealth.TakeHit(PlayerHealth.BulletHp, dir); }

    // Uyarı çizgisi ya da ışın çizer; ışın oyuncuya değiyorsa true
    private bool Ray(int i, Vector2 from, Vector2 dir, float length, bool firing, float t)
    {
        if (arms[i] == null && ArenaFx.Instance != null) arms[i] = ArenaFx.Instance.MakeLine(Color.white, 0.06f, 7);
        if (arms[i] == null) return false;
        RaycastHit2D wall = Physics2D.Raycast(from, dir, length, wallMaskP);
        Vector2 seg = dir * (wall ? wall.distance : length);
        arms[i].gameObject.SetActive(true);
        Color c = Color.Lerp(ColorType.ToColor(), Color.white, firing ? 0.7f : 0.5f);
        if (!firing) c.a = Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.7f : 0.25f;
        arms[i].color = c;
        ArenaFx.PlaceLine(arms[i], from, from + seg, firing ? BeamHalfWidth * 2f * 0.7f : 0.06f);
        if (!firing || playerHealth == null) return false;
        Vector2 p = playerHealth.transform.position;
        float k = Mathf.Clamp01(Vector2.Dot(p - from, seg) / Mathf.Max(seg.sqrMagnitude, 0.001f));
        return (p - (from + seg * k)).sqrMagnitude < BeamHalfWidth * BeamHalfWidth;
    }

    private void HideArms() { foreach (var a in arms) if (a != null) a.gameObject.SetActive(false); }
    public override float WarnProgress => IsGuardian ? bigWarn
        : IsElite && beamTimer > BeamTime && beamTimer < BeamWarn ? 1f - beamTimer / BeamWarn : -1f;

    protected override void Move()
    {
        if (IsGuardian) { body.linearVelocity = ChaseVelocity(data.moveSpeed * MoveSpeedBonus * SpeedMultiplier); return; }
        bool busy = IsElite && beamTimer < BeamWarn;
        body.linearVelocity = busy ? Vector2.zero : ChaseVelocity(data.moveSpeed * MoveSpeedBonus * SpeedMultiplier); // 0.68: hız +%30 (O11)
        if (!IsElite || ArenaFx.Instance == null) return;

        float before = beamTimer;
        beamTimer -= Time.fixedDeltaTime;
        if (before >= BeamWarn && beamTimer < BeamWarn)
        {
            Vector2 d = (Vector2)target.position - body.position;
            beamDir = d.sqrMagnitude > 0.001f ? d.normalized : Vector2.right;
            beamHit = false;
        }
        if (beamTimer > BeamWarn) return;
        if (wallMaskP == 0) wallMaskP = LayerMask.GetMask("Wall", "Pit"); // 0.67: ışın çukurda durur

        // 0.68: güçlü Prizma tek ışın yerine 3 ışınlık yelpaze (-20°, 0°, +20°) atar (O11)
        float baseAngle = Mathf.Atan2(beamDir.y, beamDir.x) * Mathf.Rad2Deg;
        bool warning = beamTimer > 0f;
        Color warnColor = Color.Lerp(ColorType.ToColor(), Color.white, 0.5f);
        warnColor.a = Mathf.FloorToInt(beamTimer * 16f) % 2 == 0 ? 0.7f : 0.25f;
        Color fireColor = Color.Lerp(ColorType.ToColor(), Color.white, 0.7f);

        for (int i = 0; i < 3; i++)
        {
            float rad = (baseAngle + (i - 1) * EliteFanAngle) * Mathf.Deg2Rad;
            Vector2 d = new Vector2(Mathf.Cos(rad), Mathf.Sin(rad));
            RaycastHit2D wall = Physics2D.Raycast(body.position, d, BeamLength, wallMaskP);
            Vector2 end = body.position + d * (wall ? wall.distance : BeamLength);
            if (beamLines[i] == null) beamLines[i] = ArenaFx.Instance.MakeLine(Color.white, 0.06f, 7);
            beamLines[i].gameObject.SetActive(true);
            if (warning)
            {
                beamLines[i].color = warnColor;
                ArenaFx.PlaceLine(beamLines[i], body.position, end, 0.06f);
                continue;
            }
            beamLines[i].color = fireColor;
            ArenaFx.PlaceLine(beamLines[i], body.position, end, BeamHalfWidth * 2f * 0.7f);
            if (!beamHit && playerHealth != null)
            {
                Vector2 p = playerHealth.transform.position;
                Vector2 seg = end - body.position;
                float t = Mathf.Clamp01(Vector2.Dot(p - body.position, seg) / Mathf.Max(seg.sqrMagnitude, 0.001f));
                Vector2 closest = body.position + seg * t;
                if ((p - closest).sqrMagnitude < BeamHalfWidth * BeamHalfWidth)
                {
                    beamHit = true;
                    playerHealth.TakeHit(PlayerHealth.BulletHp, d);
                }
            }
        }
        if (beamTimer <= -BeamTime)
        {
            beamTimer = BeamEvery;
            HideBeam();
        }
    }

    private void HideBeam()
    {
        foreach (var b in beamLines) if (b != null) b.gameObject.SetActive(false);
        HideArms();
    }

    protected override void OnUpdate()
    {
        if (spinner == null) return;
        spinner.localScale = Vector3.one * (IsGuardian ? 0.5f : 1f); // büyük gövdede kalın artı gibi durmasın
        spinner.Rotate(0, 0, 180f * Time.deltaTime);
        Color c = Color.Lerp(ColorType.ToColor(), Color.white, 0.5f + 0.5f * Mathf.Sin(Time.time * 6f));
        foreach (var sr in spinner.GetComponentsInChildren<SpriteRenderer>()) sr.color = c;
    }

    protected override float ModifyDamage(float amount, Vector2 hitDirection, bool colorBonus)
    {
        if (splitDone) revealed = true; // gerçeği bulundu
        return colorBonus || IsOpen || splitDone ? amount : amount * OtherDamage; // açıkken her silah tam vurur
    }
}
