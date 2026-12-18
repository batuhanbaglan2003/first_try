using UnityEngine;

// Prizma: yavaşça oyuncuya yürür. Sadece kendi rengindeki renkli silahtan tam hasar alır,
// diğer her şeyden %20 (GDD 8). Üstünde dönen bir prizma parlar.
public class Prism : Enemy
{
    const float OtherDamage = 0.2f;
    // Güçlü tür (GDD 0.44): 4 sn'de bir, 0,6 sn uyarı çizgisinden sonra kısa bir ışın. Yön uyarının başında kilitlenir.
    const float BeamEvery = 4f, BeamWarn = 0.6f, BeamTime = 0.25f, BeamLength = 9f, BeamHalfWidth = 0.35f;

    private Transform spinner;
    private float beamTimer;
    private Vector2 beamDir;
    private bool beamHit;
    private SpriteRenderer beamLine;
    private PlayerHealth playerHealth;
    private static int wallMaskP;
    // Bekçi numarası (GDD 9.4): 7 sn'de bir 1 sn uyarı, sonra 3 sn yavaş dönen 3 kollu ışın (durur)
    const float ArmsEvery = 7f, ArmsWarn = 1f, ArmsTime = 3f, ArmsSpin = 35f, ArmsLength = 7f, ArmsHitGap = 0.8f;
    private float armsTimer, armsAngle, armsHitCooldown;
    private readonly SpriteRenderer[] arms = new SpriteRenderer[3];

    protected override void OnSpawn()
    {
        beamTimer = BeamEvery * Random.Range(0.6f, 1f);
        armsTimer = ArmsEvery * 0.5f;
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
    private void OnDestroy() { foreach (var a in arms) if (a != null) Destroy(a.gameObject); }

    // Bekçi: 3 kollu dönen ışın. Uyarıda ince çizgiler, sonra kalın ışınlar; değen oyuncu 0,8 sn'de bir vurulur.
    private void GuardianArms()
    {
        armsTimer -= Time.fixedDeltaTime;
        if (armsTimer > ArmsWarn) { HideArms(); body.linearVelocity = ChaseVelocity(data.moveSpeed * SpeedMultiplier); return; }
        body.linearVelocity = Vector2.zero;
        if (armsTimer > 0f && armsTimer + Time.fixedDeltaTime > ArmsWarn) armsAngle = Random.Range(0f, 360f);
        bool firing = armsTimer <= 0f;
        if (firing) armsAngle += ArmsSpin * Time.fixedDeltaTime;
        if (armsHitCooldown > 0f) armsHitCooldown -= Time.fixedDeltaTime;
        if (wallMaskP == 0) wallMaskP = LayerMask.GetMask("Wall", "Pit"); // 0.67: ışın çukurda durur
        for (int i = 0; i < 3; i++)
        {
            if (arms[i] == null && ArenaFx.Instance != null) arms[i] = ArenaFx.Instance.MakeLine(Color.white, 0.06f, 7);
            if (arms[i] == null) continue;
            float a = (armsAngle + i * 120f) * Mathf.Deg2Rad;
            Vector2 d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            RaycastHit2D wall = Physics2D.Raycast(body.position, d, ArmsLength, wallMaskP);
            Vector2 end = body.position + d * (wall ? wall.distance : ArmsLength);
            arms[i].gameObject.SetActive(true);
            if (!firing)
            {
                Color c = Color.Lerp(ColorType.ToColor(), Color.white, 0.5f);
                c.a = Mathf.FloorToInt(armsTimer * 14f) % 2 == 0 ? 0.7f : 0.25f;
                arms[i].color = c;
                ArenaFx.PlaceLine(arms[i], body.position, end, 0.06f);
                continue;
            }
            arms[i].color = Color.Lerp(ColorType.ToColor(), Color.white, 0.7f);
            ArenaFx.PlaceLine(arms[i], body.position, end, BeamHalfWidth * 2f * 0.7f);
            if (armsHitCooldown <= 0f && playerHealth != null)
            {
                Vector2 p = playerHealth.transform.position;
                Vector2 seg = end - body.position;
                float t = Mathf.Clamp01(Vector2.Dot(p - body.position, seg) / Mathf.Max(seg.sqrMagnitude, 0.001f));
                if ((p - (body.position + seg * t)).sqrMagnitude < BeamHalfWidth * BeamHalfWidth)
                {
                    armsHitCooldown = ArmsHitGap;
                    playerHealth.TakeHit(PlayerHealth.BulletHp, d);
                }
            }
        }
        if (armsTimer <= -ArmsTime) { armsTimer = ArmsEvery; HideArms(); }
    }

    private void HideArms() { foreach (var a in arms) if (a != null) a.gameObject.SetActive(false); }
    public override float WarnProgress => IsGuardian ? (armsTimer > 0f && armsTimer < ArmsWarn ? 1f - armsTimer / ArmsWarn : -1f)
        : IsElite && beamTimer > BeamTime && beamTimer < BeamWarn ? 1f - beamTimer / BeamWarn : -1f;

    protected override void Move()
    {
        if (IsGuardian) { GuardianArms(); return; }
        bool busy = IsElite && beamTimer < BeamWarn;
        body.linearVelocity = busy ? Vector2.zero : ChaseVelocity(data.moveSpeed * SpeedMultiplier);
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
        RaycastHit2D wall = Physics2D.Raycast(body.position, beamDir, BeamLength, wallMaskP);
        Vector2 end = body.position + beamDir * (wall ? wall.distance : BeamLength);
        if (beamLine == null) beamLine = ArenaFx.Instance.MakeLine(Color.white, 0.06f, 7);
        beamLine.gameObject.SetActive(true);

        if (beamTimer > 0f)
        {
            // Uyarı: ince, yanıp sönen çizgi
            Color c = Color.Lerp(ColorType.ToColor(), Color.white, 0.5f);
            c.a = Mathf.FloorToInt(beamTimer * 16f) % 2 == 0 ? 0.7f : 0.25f;
            beamLine.color = c;
            ArenaFx.PlaceLine(beamLine, body.position, end, 0.06f);
            return;
        }
        // Işın: kalın, parlak; oyuncu çizgiye yakınsa bir kez vurur
        beamLine.color = Color.Lerp(ColorType.ToColor(), Color.white, 0.7f);
        ArenaFx.PlaceLine(beamLine, body.position, end, BeamHalfWidth * 2f * 0.7f);
        if (!beamHit && playerHealth != null)
        {
            Vector2 p = playerHealth.transform.position;
            Vector2 seg = end - body.position;
            float t = Mathf.Clamp01(Vector2.Dot(p - body.position, seg) / Mathf.Max(seg.sqrMagnitude, 0.001f));
            Vector2 closest = body.position + seg * t;
            if ((p - closest).sqrMagnitude < BeamHalfWidth * BeamHalfWidth)
            {
                beamHit = true;
                playerHealth.TakeHit(PlayerHealth.BulletHp, beamDir);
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
        if (beamLine != null) beamLine.gameObject.SetActive(false);
        HideArms();
    }

    protected override void OnUpdate()
    {
        if (spinner == null) return;
        spinner.Rotate(0, 0, 180f * Time.deltaTime);
        Color c = Color.Lerp(ColorType.ToColor(), Color.white, 0.5f + 0.5f * Mathf.Sin(Time.time * 6f));
        foreach (var sr in spinner.GetComponentsInChildren<SpriteRenderer>()) sr.color = c;
    }

    protected override float ModifyDamage(float amount, Vector2 hitDirection, bool colorBonus)
        => colorBonus ? amount : amount * OtherDamage;
}
