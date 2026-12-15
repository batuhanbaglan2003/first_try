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

    protected override void OnSpawn()
    {
        beamTimer = BeamEvery * Random.Range(0.6f, 1f);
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

    protected override void Move()
    {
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
        if (wallMaskP == 0) wallMaskP = LayerMask.GetMask("Wall");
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
