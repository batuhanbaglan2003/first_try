using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Sarı renk boss'u: Yarış arabası (GDD 11.4, boss yenileme). Eski bir yarış oyununun virüsle bozulmuş, üstten görünen arabası.
// Hep sürer: yön (Heading) yumuşak döner. Tur (arkasında elektrik izi), hücum (düz çizgide arenayı geçer, duvarda sersemler),
// drift (yerinde döner, yanlarından seri mermi). Öfke (nitro): iz daha uzun kalır, hücum arka arkaya iki kez.
public class BossRacer : FinalBoss
{
    const float TurnRate = 220f;            // derece/sn
    const float CruiseSpeed = 6f, LapSpeed = 9f, RushSpeed = 20f;
    const float LapTime = 4f, TrailEvery = 0.15f, TrailRadius = 0.45f, TrailLife = 3f, TrailLifeRage = 5f;
    const float RushWarn = 0.6f, RushStun = 0.8f;
    const float DriftTime = 1.5f, DriftSpin = 540f, DriftShotEvery = 0.08f;
    const float TrailFrameTime = 0.07f;

    [SerializeField] private Sprite[] electricTrailFrames; // FxElectricTrail (16x16, play: 4 kare, 70 ms)

    private struct TrailSeg
    {
        public SpriteRenderer sr;
        public Vector2 pos;
        public float age, life;
        public Color color;
    }

    private readonly List<TrailSeg> trailSegs = new List<TrailSeg>();
    private float trailHazardTick;

    // Gidiş yönü (birim vektör). Çizim gelince 8 yönlü kare seçimi buna bağlanacak.
    public Vector2 Heading { get; private set; } = Vector2.down;
    private float speed;
    private bool lapNext; // hücumdan sonra sırayla tur ya da drift

    public override string DisplayName => Loc.T("YARIŞÇI", "THE RACER");

    protected override void OnSpawn()
    {
        base.OnSpawn();
        Heading = Vector2.down;
        speed = 0f;
    }

    protected override IEnumerator SoloCycle(int cycle)
    {
        // Sıra: tur → hücum → drift → hücum ... (aynısı üst üste yok); yakındaysan drift öne geçer
        int pick;
        if (ToPlayer.magnitude < 4f && lastAttack != 2) pick = 2;
        else if (lastAttack == 1) { lapNext = !lapNext; pick = lapNext ? 0 : 2; }
        else pick = 1;
        lastAttack = pick;
        switch (pick)
        {
            case 0: CurrentAttack = "lap"; yield return Lap(); break;
            case 1: CurrentAttack = "rush"; yield return Rush(); break;
            default: CurrentAttack = "drift"; yield return Spin(); break;
        }
        yield return Cruise(1f * Pace);
    }

    // 8 yönlü çizim (drive/boost) gidiş yönüne göre seçilir
    public override string IdleClip => "drive";
    public override float FacingAngle => AngleOf(Heading);

    // ----- Sürüş -----

    // Yönü hedefe doğru en fazla TurnRate ile çevirir, hızı yumuşak değiştirir; duvara yaklaşınca içeri kıvrılır
    private void DriveToward(Vector2 point, float targetSpeed)
    {
        Vector2 want = point - body.position;
        Vector2 inner = new Vector2(arenaHalf.x - BodyRadius - 1.5f, arenaHalf.y - BodyRadius - 1.5f);
        if (Mathf.Abs(body.position.x) > inner.x || Mathf.Abs(body.position.y) > inner.y)
            want = Vector2.Lerp(want.normalized, -body.position.normalized, 0.6f);
        if (want.sqrMagnitude > 0.0001f)
        {
            float a = Mathf.MoveTowardsAngle(AngleOf(Heading), AngleOf(want), TurnRate * Time.deltaTime);
            Heading = new Vector2(Mathf.Cos(a * Mathf.Deg2Rad), Mathf.Sin(a * Mathf.Deg2Rad));
        }
        speed = Mathf.MoveTowards(speed, targetSpeed, 25f * Time.deltaTime);
        moveVelocity = Heading * speed;
    }

    // Saldırı arası: oyuncunun yanından geçecek şekilde dolaşır
    private IEnumerator Cruise(float time)
    {
        Vector2 side = Vector2.Perpendicular(ToPlayer.normalized) * (Random.value < 0.5f ? 1f : -1f);
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            DriveToward(PlayerPos + side * 5f, CruiseSpeed);
            yield return null;
        }
    }

    // ----- Tur -----
    // Arenanın %70'i boyutundaki oval üstünde sürer, arkasında dokunana hasar veren elektrik izi bırakır
    private IEnumerator Lap()
    {
        Vector2 r = arenaHalf * 0.7f;
        float dir = Random.value < 0.5f ? 1f : -1f;
        float trail = 0f;
        float life = Rage ? TrailLifeRage : TrailLife;
        Color c = ColorType.ToColor();
        bool hasPrev = false;
        Vector2 prevPos = Vector2.zero;
        AttackPose(LapTime);
        for (float t = 0f; t < LapTime; t += Time.deltaTime)
        {
            // Ovalde bulunduğu açıdan biraz ileri bir nokta
            Vector2 p = body.position;
            float ang = Mathf.Atan2(p.y / r.y, p.x / r.x) + dir * 0.6f;
            DriveToward(new Vector2(Mathf.Cos(ang) * r.x, Mathf.Sin(ang) * r.y), LapSpeed);
            trail -= Time.deltaTime;
            if (trail <= 0f)
            {
                trail = TrailEvery;
                Vector2 dropPos = body.position - Heading * BodyRadius;
                if (electricTrailFrames != null && electricTrailFrames.Length > 0)
                {
                    SpawnTrailSeg(dropPos, prevPos, hasPrev, life, c);
                    prevPos = dropPos;
                    hasPrev = true;
                }
                else ArenaFx.Instance?.Hazard(dropPos, TrailRadius, life, c);
            }
            yield return null;
        }
    }

    // 16x16 (16 PPU = 1 birim) yatay elektrik izi parçası; önceki noktayla birleşecek şekilde döner
    private void SpawnTrailSeg(Vector2 pos, Vector2 fromPos, bool connect, float life, Color color)
    {
        var go = new GameObject("FxElectricTrail");
        Vector2 d = pos - fromPos;
        float len = d.magnitude;
        if (!connect || len < 0.05f || len > 3f)
        {
            go.transform.position = pos;
            go.transform.rotation = Quaternion.Euler(0f, 0f, AngleOf(Heading));
            go.transform.localScale = new Vector3(1f, TrailRadius * 2f, 1f);
        }
        else
        {
            go.transform.position = (fromPos + pos) * 0.5f;
            go.transform.rotation = Quaternion.Euler(0f, 0f, AngleOf(d));
            go.transform.localScale = new Vector3(Mathf.Max(0.9f, len), TrailRadius * 2f, 1f);
        }
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sortingOrder = 2;
        if (sprite != null && sprite.sharedMaterial != null) sr.sharedMaterial = sprite.sharedMaterial;
        if (electricTrailFrames[0] != null) sr.sprite = electricTrailFrames[0];
        sr.color = new Color(color.r, color.g, color.b, 0.85f);
        trailSegs.Add(new TrailSeg { sr = sr, pos = pos, age = 0f, life = life, color = color });
    }

    protected override void OnUpdate()
    {
        base.OnUpdate();
        if (trailSegs.Count == 0) return;
        float dt = Time.deltaTime;
        for (int i = trailSegs.Count - 1; i >= 0; i--)
        {
            var seg = trailSegs[i];
            seg.age += dt;
            if (seg.age >= seg.life || seg.sr == null)
            {
                if (seg.sr != null) Destroy(seg.sr.gameObject);
                trailSegs.RemoveAt(i);
                continue;
            }
            if (electricTrailFrames != null && electricTrailFrames.Length > 0)
            {
                int fi = Mathf.FloorToInt(seg.age / TrailFrameTime) % electricTrailFrames.Length;
                if (electricTrailFrames[fi] != null) seg.sr.sprite = electricTrailFrames[fi];
            }
            Color col = seg.color;
            col.a = 0.85f * (1f - seg.age / seg.life);
            seg.sr.color = col;
            trailSegs[i] = seg;
        }
        if (halted || trailSegs.Count == 0) return;
        trailHazardTick -= dt;
        if (trailHazardTick > 0f) return;
        trailHazardTick = 0.1f;
        if (playerHealth == null) return;
        Vector2 p = PlayerPos;
        float rr = (TrailRadius + 0.25f) * (TrailRadius + 0.25f);
        foreach (var seg in trailSegs)
        {
            Vector2 d = p - seg.pos;
            if (d.sqrMagnitude < rr)
            {
                playerHealth.TakeHit(PlayerHealth.SmallContactHp, d);
                break;
            }
        }
    }

    // ----- Hücum -----
    // Durur, egzoz parlar ve yerde gideceği çizgi yanıp söner; sonra düz çizgide duvara kadar gider ve sersemler.
    private IEnumerator Rush()
    {
        int rushes = Rage ? 2 : 1;
        Color c = ColorType.ToColor();
        for (int i = 0; i < rushes; i++)
        {
            // Yavaşlayıp oyuncuya döner
            var line = AddLine(c, 0.2f);
            float warn = i == 0 ? RushWarn : RushWarn * 0.6f;
            AttackPose(warn + 1.2f);
            Vector2 dir = ToPlayer.normalized;
            float length = WallDistance(dir);
            for (float t = 0f; t < warn; t += Time.deltaTime)
            {
                speed = Mathf.MoveTowards(speed, 0f, 40f * Time.deltaTime);
                if (t < warn - 0.15f)
                {
                    dir = ToPlayer.normalized;
                    length = WallDistance(dir);
                }
                float a = Mathf.MoveTowardsAngle(AngleOf(Heading), AngleOf(dir), 720f * Time.deltaTime);
                Heading = new Vector2(Mathf.Cos(a * Mathf.Deg2Rad), Mathf.Sin(a * Mathf.Deg2Rad));
                moveVelocity = Heading * speed;
                if (line != null)
                {
                    ArenaFx.PlaceLine(line, body.position, body.position + dir * length, 0.2f);
                    Color lc = c;
                    lc.a = Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.9f : 0.35f;
                    line.color = lc;
                }
                sprite.color = Mathf.FloorToInt(t * 16f) % 2 == 0 ? Color.white : c; // egzoz parlaması
                yield return null;
            }
            RemoveLine(line);
            sprite.color = c;
            Heading = dir;

            Sfx.Play(Sfx.Lib?.dash, 0.9f);
            PoseAs("boost", length / RushSpeed + 0.25f);
            Vector2 start = body.position;
            float maxTime = length / RushSpeed + 0.25f;
            for (float t = 0f; t < maxTime && Vector2.Distance(start, body.position) < length; t += Time.deltaTime)
            {
                speed = RushSpeed;
                moveVelocity = dir * RushSpeed;
                yield return null;
            }
            speed = 0f;
            moveVelocity = Vector2.zero;
            CameraShake.Shake(0.25f, 0.3f);
            ArenaFx.Instance?.Explosion(body.position + dir * BodyRadius, 1.4f, c, 0f);
            if (i == rushes - 1) yield return Stunned(Rage ? RushStun * 0.75f : RushStun);
            else yield return new WaitForSeconds(0.15f);
        }
    }

    // ----- Drift -----
    // Yerinde kayarak 540° döner, her 0,08 sn'de sol ve sağ yanından birer mermi savurur
    private IEnumerator Spin()
    {
        Color c = ColorType.ToColor();
        yield return Warn(0.35f);
        float spin = Random.value < 0.5f ? 1f : -1f;
        float shot = 0f;
        AttackPose(DriftTime);
        for (float t = 0f; t < DriftTime; t += Time.deltaTime)
        {
            float a = AngleOf(Heading) + spin * DriftSpin / DriftTime * Time.deltaTime;
            Heading = new Vector2(Mathf.Cos(a * Mathf.Deg2Rad), Mathf.Sin(a * Mathf.Deg2Rad));
            speed = Mathf.MoveTowards(speed, 1.5f, 30f * Time.deltaTime);
            moveVelocity = Heading * speed;
            shot -= Time.deltaTime;
            if (shot <= 0f)
            {
                shot = DriftShotEvery;
                Shoot(a + 90f, 6f);
                Shoot(a - 90f, 6f);
            }
            yield return null;
        }
        sprite.color = c;
    }

    private void ClearTrailSegs()
    {
        foreach (var seg in trailSegs)
            if (seg.sr != null) Destroy(seg.sr.gameObject);
        trailSegs.Clear();
    }

    protected override void OnHalt()
    {
        speed = 0f;
        ClearTrailSegs();
        ArenaFx.Instance?.ClearHazards();
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        ClearTrailSegs();
    }
}
