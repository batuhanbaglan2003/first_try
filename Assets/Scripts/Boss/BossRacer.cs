using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Sarı renk boss'u: Yarış arabası (GDD 11.4, boss yenileme). Eski bir yarış oyununun virüsle bozulmuş, üstten görünen arabası.
// Hep sürer: yön (Heading) yumuşak döner. Tur (arkasında elektrik izi), hücum (düz çizgide arenayı geçer, duvarda sersemler),
// drift (yerinde döner, yanlarından seri mermi), şeritler (dört şeridin üçünden araba geçer), lastikler (duvardan seken üç lastik).
// Yarı can: hayalet tur. Az önce geçtiği yolu arkasından tekrar süren hayaleti çıkar.
public class BossRacer : FinalBoss
{
    const float TurnRate = 220f;            // derece/sn
    // 0.68: tempo artışı (CruiseSpeed 6→7.5, LapSpeed 9→10.5; daha baskıcı sürüş)
    const float CruiseSpeed = 7.5f, LapSpeed = 10.5f, RushSpeed = 20f;
    // 0.68: iz güçlendirme (LapTime 4→4.5, TrailEvery 0.15→0.12, TrailRadius 0.45→0.6, TrailLife 3→4, TrailLifeRage 5→6)
    const float LapTime = 4.5f, TrailEvery = 0.12f, TrailRadius = 0.6f, TrailLife = 4f;
    // 0.68: koridor dash'ı uyarı ve kenar ölçüleri (eski serbest RushWarn 0.6 → koridor 0.9 / öfke 2. hücum 0.5, yarı genişlik 1.6, elektrikli kenar 1 sn)
    const float RushWarn = 0.9f, RushOpen = 1.3f;
    const float CorridorHalf = 1.6f, CorridorEdgeLife = 1f;
    const float DriftTime = 1.5f, DriftSpin = 540f, DriftShotEvery = 0.08f;
    const float TrailFrameTime = 0.07f;
    // 0.69: daralan pist (G paketi "ileride" notu: belli anlarda arena daralsın, kaçacak yer azalsın).
    // Dört elektrikli duvar içeri kayar, arena %62'ye iner; içeride tur atar (iz daha sıkışık). Duvarın dışı yakar ve iter.
    const float SqueezeScale = 0.62f, SqueezeWarn = 1f, SqueezeClose = 1.4f, SqueezeHold = 5.5f, SqueezeOpen = 0.8f;
    const int LaneCount = 4, LaneWaves = 3;
    const float LaneWarn = 1.3f, LaneSpeed = 25f, LaneOpen = 2f;
    const int TireCount = 3, TireBounces = 5;
    const float TireSpeed = 9.5f, TireRadius = 0.75f, TireLife = 9f;
    const float GhostDelay = 2.2f, GhostRadius = 1.35f;
    private Vector2 fullArenaHalf;
    private bool squeezed;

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
    private int turn;

    public override string DisplayName => Loc.T("YARIŞÇI", "THE RACER");
    protected override BulletArt Shot => BulletArt.Ring;

    protected override void OnSpawn()
    {
        base.OnSpawn();
        Heading = Vector2.down;
        speed = 0f;
        turn = 0;
    }

    protected override bool HasRageRule => true;
    protected override float Pace => 1f;

    // 0 tur, 1 hücum, 2 drift, 3 daralan pist, 4 lastikler, 5 şeritler
    private static readonly int[] Order = { 1, 0, 4, 1, 5, 2, 0, 3 };

    protected override IEnumerator SoloCycle(int cycle)
    {
        // Yakındaysan drift öne geçer, sıra beklemede kalır
        int pick = ToPlayer.magnitude < 4f && lastAttack != 2 && cycle > 0 ? 2 : Order[turn++ % Order.Length];
        lastAttack = pick;
        switch (pick)
        {
            case 0: CurrentAttack = "lap"; yield return Lap(); break;
            case 1: CurrentAttack = "rush"; yield return Rush(); break;
            case 3: CurrentAttack = "squeeze"; yield return Squeeze(); break;
            case 4: CurrentAttack = "tires"; yield return Tires(); break;
            case 5: CurrentAttack = "lanes"; yield return Lanes(); break;
            default: CurrentAttack = "drift"; yield return Spin(); break;
        }
        // 0.68: saldırı arası süre 1f*Pace → 0.6f*Pace (daha sık saldırı)
        yield return Cruise(0.6f);
    }

    // ----- Parçalar (lastik, hayalet arabalar) -----
    private readonly List<GameObject> pieces = new List<GameObject>();

    private SpriteRenderer Piece(string pieceName, Sprite art, Color c, int order)
    {
        var sr = MakePiece(pieceName, art, c, order);
        pieces.Add(sr.gameObject);
        return sr;
    }

    private void Drop(SpriteRenderer sr)
    {
        if (sr == null) return;
        pieces.Remove(sr.gameObject);
        Destroy(sr.gameObject);
    }

    private void ClearPieces()
    {
        foreach (var g in pieces) if (g != null) Destroy(g);
        pieces.Clear();
        path.Clear();
        ghost = null;
    }

    // ----- Hayalet tur (yarı can) -----
    // Sürdüğü yolu GhostDelay kadar geriden, aynı çizimle tekrar sürer. Dururken çarpmaz ve söner.
    private struct PathPoint { public float time; public Vector2 pos; public Sprite art; }
    private readonly Queue<PathPoint> path = new Queue<PathPoint>();
    private SpriteRenderer ghost;
    private Vector2 ghostPos;
    private bool ghostAway; // şeritlerde hayalet yarışmaz: güvenli şeridi kapatmasın

    private void Ghost()
    {
        if (!RageOn || halted || ghostAway || !IsAlive) return;
        path.Enqueue(new PathPoint { time = Time.time, pos = body.position, art = sprite.sprite });
        if (path.Peek().time > Time.time - GhostDelay) return;
        PathPoint at = path.Peek();
        while (path.Count > 0 && path.Peek().time <= Time.time - GhostDelay) at = path.Dequeue();
        Color c = Color.Lerp(ColorType.ToColor(), Color.white, 0.35f);
        if (ghost == null)
        {
            ghost = Piece("HayaletAraba", at.art, c, 8);
            ghostPos = at.pos;
            ArenaFx.Instance?.Ring(at.pos, c, 1f, 6f, 0.4f);
        }
        float pace = Time.deltaTime > 0f ? Vector2.Distance(at.pos, ghostPos) / Time.deltaTime : 0f;
        ghostPos = at.pos;
        bool moving = pace > 1.5f;
        ghost.transform.position = at.pos;
        ghost.transform.localScale = BaseSize;
        if (at.art != null) ghost.sprite = at.art;
        c.a = moving ? 0.5f + 0.1f * Mathf.Sin(Time.time * 12f) : 0.2f;
        ghost.color = c;
        if (moving && Vector2.Distance(PlayerPos, at.pos) < GhostRadius) HurtPlayer(PlayerHealth.ExplosionHp, at.pos);
    }

    private void SendGhostAway(bool away)
    {
        ghostAway = away;
        path.Clear();
        Drop(ghost);
        ghost = null;
    }

    // ----- Şeritler -----
    // Pist dört şeride bölünür; üçü yanar ve arabalar geçer (biri kendisi). Boş şerit hep oyuncunun yanındakidir. Üç dalga, sonunda açık kalır.
    private IEnumerator Lanes()
    {
        SendGhostAway(true);
        Color c = ColorType.ToColor(), faint = Color.Lerp(c, Color.white, 0.35f);
        float h = arenaHalf.y * 2f / LaneCount, edge = arenaHalf.x - BodyRadius - 0.2f;
        for (float t = 0f; t < 1.4f && Mathf.Abs(body.position.x) < edge - 1f; t += Time.deltaTime)
        {
            DriveToward(new Vector2(body.position.x <= 0f ? -edge : edge, body.position.y), LapSpeed * 1.4f);
            yield return null;
        }
        for (int wave = 0; wave < LaneWaves; wave++)
        {
            bool fromLeft = body.position.x <= 0f;
            Vector2 dir = fromLeft ? Vector2.right : Vector2.left;
            float startX = fromLeft ? -edge : edge;
            int mine = Mathf.Clamp(Mathf.FloorToInt((PlayerPos.y + arenaHalf.y) / h), 0, LaneCount - 1);
            int free = mine == 0 ? 1 : mine == LaneCount - 1 ? mine - 1 : mine + (Random.value < 0.5f ? 1 : -1);
            float Y(int lane) => -arenaHalf.y + h * (lane + 0.5f);
            int own = -1;
            for (int k = 0; k < LaneCount; k++)
                if (k != free && (own < 0 || Mathf.Abs(Y(k) - body.position.y) < Mathf.Abs(Y(own) - body.position.y))) own = k;

            var tints = new List<SpriteRenderer>();
            var cars = new List<SpriteRenderer>();
            for (int k = 0; k < LaneCount; k++)
            {
                if (k == free) continue;
                var tint = AddLine(c, h);
                if (tint != null)
                {
                    tint.sortingOrder = 1;
                    ArenaFx.PlaceLine(tint, new Vector2(-arenaHalf.x, Y(k)), new Vector2(arenaHalf.x, Y(k)), h - 0.2f);
                    tints.Add(tint);
                }
                if (k == own) continue;
                var car = Piece("SeritArabasi", sprite.sprite, faint, 8);
                car.transform.position = new Vector3(startX, Y(k), 0f);
                car.transform.localScale = BaseSize * 1.25f;
                cars.Add(car);
            }
            AttackPose(LaneWarn + 1.6f);
            Sfx.Warn(0.6f);
            speed = 0f;
            for (float t = 0f; t < LaneWarn; t += Time.deltaTime)
            {
                Vector2 want = new Vector2(startX, Y(own)) - body.position;
                moveVelocity = Vector2.ClampMagnitude(want * 6f, 18f);
                float a = Mathf.MoveTowardsAngle(AngleOf(Heading), AngleOf(dir), 720f * Time.deltaTime);
                Heading = new Vector2(Mathf.Cos(a * Mathf.Deg2Rad), Mathf.Sin(a * Mathf.Deg2Rad));
                Color tc = c;
                tc.a = Mathf.Lerp(0.05f, 0.14f, t / LaneWarn) + 0.03f * Mathf.Sin(t * 12f);
                foreach (var s in tints) s.color = tc;
                foreach (var car in cars) { car.sprite = sprite.sprite; car.color = new Color(faint.r, faint.g, faint.b, Mathf.Lerp(0.15f, 0.7f, t / LaneWarn)); }
                sprite.color = Mathf.FloorToInt(t * 16f) % 2 == 0 ? Color.white : c;
                yield return null;
            }
            sprite.color = c;
            Heading = dir;
            Sfx.Play(Sfx.Lib?.dash, 0.9f);
            float run = edge * 2f / LaneSpeed;
            PoseAs("boost", run + 0.1f);
            for (float t = 0f; t < run; t += Time.deltaTime)
            {
                moveVelocity = dir * LaneSpeed;
                float x = startX + dir.x * LaneSpeed * t;
                foreach (var car in cars)
                {
                    car.sprite = sprite.sprite;
                    car.transform.position = new Vector3(x, car.transform.position.y, 0f);
                    Vector2 d = PlayerPos - (Vector2)car.transform.position;
                    if (Mathf.Abs(d.x) < 1.9f && Mathf.Abs(d.y) < h * 0.5f - 0.75f) HurtPlayer(PlayerHealth.ExplosionHp, car.transform.position);
                }
                yield return null;
            }
            moveVelocity = Vector2.zero;
            foreach (var s in tints) RemoveLine(s);
            foreach (var car in cars) Drop(car);
            CameraShake.Shake(0.15f, 0.2f);
            yield return new WaitForSeconds(0.25f);
        }
        ArenaFx.Instance?.Explosion(body.position + Heading * BodyRadius, 1.4f, c, 0f);
        SendGhostAway(false);
        yield return Open(LaneOpen);
    }

    // ----- Lastikler -----
    // Üç lastik fırlatır; duvarlardan sekerek yuvarlanırlar. Boss bu sırada öbür saldırılarına geçer.
    private IEnumerator Tires()
    {
        speed = 0f;
        yield return Warn(0.5f);
        Color c = ColorType.ToColor();
        float aim = AngleToPlayer;
        for (int i = 0; i < TireCount; i++)
            StartCoroutine(Tire(aim + (i - (TireCount - 1) / 2f) * 32f, c));
        Sfx.Play(Sfx.Lib?.dash, 0.7f);
        yield return Cruise(1.2f);
    }

    private IEnumerator Tire(float angle, Color c)
    {
        var tire = Piece("Lastik", Bit(2), Color.Lerp(c, Color.white, 0.25f), 6);
        Vector2 dir = Rotate(Vector2.right, angle), pos = body.position + dir * BodyRadius;
        Vector2 room = arenaHalf - Vector2.one * TireRadius;
        int bounces = 0;
        for (float t = 0f; t < TireLife && bounces <= TireBounces; t += Time.deltaTime)
        {
            pos += dir * TireSpeed * Time.deltaTime;
            bool hitX = Mathf.Abs(pos.x) > room.x && pos.x * dir.x > 0f, hitY = Mathf.Abs(pos.y) > room.y && pos.y * dir.y > 0f;
            if (hitX) dir.x = -dir.x;
            if (hitY) dir.y = -dir.y;
            if (hitX || hitY)
            {
                bounces++;
                ArenaFx.Instance?.Sparks(pos, 5, c, 4f, 0.2f, 0.12f);
            }
            tire.transform.position = pos;
            tire.transform.Rotate(0f, 0f, -420f * Time.deltaTime * Mathf.Sign(dir.x));
            if (Vector2.Distance(PlayerPos, pos) < TireRadius + 0.3f) HurtPlayer(PlayerHealth.MineHp, pos);
            yield return null;
        }
        ArenaFx.Instance?.Sparks(pos, 8, c, 4f, 0.25f, 0.12f);
        Drop(tire);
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
    // Arenanın %78'i boyutundaki oval üstünde sürer, arkasında dokunana hasar veren elektrik izi bırakır
    private IEnumerator Lap()
    {
        // 0.68: oval 0.7 → 0.78 (arenanın daha büyük kısmını izle sarar)
        Vector2 r = arenaHalf * 0.78f;
        float dir = Random.value < 0.5f ? 1f : -1f;
        float trail = 0f;
        const float life = TrailLife;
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
        Ghost();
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
        // 0.68: iz hasar kontrolü 0.1 → 0.08 sn (daha duyarlı tehdit)
        trailHazardTick = 0.08f;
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

    // ----- Hücum (koridor dash'ı) -----
    // 0.68: serbest nişanlı hücum → yatay koridor dash'ı (oyuncu üst/alt şeride kaçar, kenarlar elektriklenir)
    private IEnumerator Rush()
    {
        Color c = ColorType.ToColor();
        float marginY = Mathf.Min(arenaHalf.y - 0.5f, CorridorHalf + 0.5f);
        float maxY = Mathf.Max(0f, arenaHalf.y - marginY);
        float leftLineX = -arenaHalf.x + 0.2f;
        float rightLineX = arenaHalf.x - 0.2f;

        {
            // En yakın yan duvara sür ve oyuncunun y hizasına yanaş
            bool fromLeft = body.position.x <= 0f;
            float edgeX = fromLeft ? (-arenaHalf.x + BodyRadius + 0.2f) : (arenaHalf.x - BodyRadius - 0.2f);
            Vector2 dir = fromLeft ? Vector2.right : Vector2.left;

            for (float t = 0f; t < 1.4f; t += Time.deltaTime)
            {
                float targetY = Mathf.Clamp(PlayerPos.y, -maxY, maxY);
                Vector2 entry = new Vector2(edgeX, targetY);
                if (Vector2.Distance(body.position, entry) < 1f) break;
                DriveToward(entry, LapSpeed * 1.25f);
                yield return null;
            }

            // Koridor merkezini oyuncunun o anki y'sine oturt ve iki kenarı paralel çizgilerle uyar
            float corridorY = Mathf.Clamp(PlayerPos.y, -maxY, maxY);
            const float warn = RushWarn;
            var topLine = AddLine(c, 0.2f);
            var botLine = AddLine(c, 0.2f);
            AttackPose(warn + 1.4f);

            for (float t = 0f; t < warn; t += Time.deltaTime)
            {
                speed = Mathf.MoveTowards(speed, 0f, 45f * Time.deltaTime);
                float a = Mathf.MoveTowardsAngle(AngleOf(Heading), AngleOf(dir), 720f * Time.deltaTime);
                Heading = new Vector2(Mathf.Cos(a * Mathf.Deg2Rad), Mathf.Sin(a * Mathf.Deg2Rad));
                // Uyarı sırasında gövdeyi koridorun merkez y'sine hafifçe oturt
                float dy = corridorY - body.position.y;
                moveVelocity = Heading * speed + new Vector2(0f, Mathf.Clamp(dy * 5f, -6f, 6f));
                Color lc = c;
                lc.a = Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.9f : 0.35f;
                if (topLine != null)
                {
                    ArenaFx.PlaceLine(topLine, new Vector2(leftLineX, corridorY + CorridorHalf), new Vector2(rightLineX, corridorY + CorridorHalf), 0.2f);
                    topLine.color = lc;
                }
                if (botLine != null)
                {
                    ArenaFx.PlaceLine(botLine, new Vector2(leftLineX, corridorY - CorridorHalf), new Vector2(rightLineX, corridorY - CorridorHalf), 0.2f);
                    botLine.color = lc;
                }
                sprite.color = Mathf.FloorToInt(t * 16f) % 2 == 0 ? Color.white : c; // egzoz parlaması
                yield return null;
            }
            RemoveLine(topLine);
            RemoveLine(botLine);
            sprite.color = c;
            Heading = dir;

            // Dash başlarken koridorun iki kenarını dash süresi + 1 sn elektrik yüklü bırak
            float length = WallDistance(dir);
            float dashEst = length / RushSpeed;
            SpawnCorridorEdges(leftLineX, rightLineX, corridorY, dashEst + CorridorEdgeLife, c);

            Sfx.Play(Sfx.Lib?.dash, 0.9f);
            PoseAs("boost", dashEst + 0.25f);
            Vector2 start = body.position;
            float maxTime = dashEst + 0.25f;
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
            yield return Open(RushOpen);
        }
    }

    // 0.68: koridorun üst ve alt kenarlarını mevcut elektrik iziyle döşer
    private void SpawnCorridorEdges(float leftX, float rightX, float centerY, float life, Color color)
    {
        const float step = 1.2f;
        bool hasFrames = electricTrailFrames != null && electricTrailFrames.Length > 0;
        for (int side = -1; side <= 1; side += 2)
        {
            float y = centerY + side * CorridorHalf;
            bool hasPrev = false;
            Vector2 prev = Vector2.zero;
            for (float x = leftX; x <= rightX + 0.01f; x += step)
            {
                Vector2 pos = new Vector2(Mathf.Min(x, rightX), y);
                if (hasFrames)
                {
                    SpawnTrailSeg(pos, prev, hasPrev, life, color);
                    prev = pos;
                    hasPrev = true;
                }
                else ArenaFx.Instance?.Hazard(pos, TrailRadius, life, color);
            }
        }
    }

    // ----- Daralan pist -----
    private IEnumerator Squeeze()
    {
        Color c = ColorType.ToColor();
        fullArenaHalf = arenaHalf;
        Vector2 inner = fullArenaHalf * SqueezeScale;
        var walls = new SpriteRenderer[4];
        for (int i = 0; i < 4; i++) walls[i] = AddLine(c, 0.25f);
        var playerBody = target != null ? target.GetComponent<Rigidbody2D>() : null;

        // Uyarı: duvarlar arenanın kenarında yanıp söner
        for (float t = 0f; t < SqueezeWarn; t += Time.deltaTime)
        {
            DriveToward(Vector2.zero, CruiseSpeed);
            PlaceWalls(walls, fullArenaHalf, c, Mathf.FloorToInt(t * 12f) % 2 == 0 ? 0.9f : 0.3f);
            yield return null;
        }
        // Kapanma: duvarlar içeri kayar, dışarıda kalan oyuncu içeri itilir
        Sfx.Play(Sfx.Lib?.dash, 0.7f);
        for (float t = 0f; t < SqueezeClose; t += Time.deltaTime)
        {
            Vector2 h = Vector2.Lerp(fullArenaHalf, inner, Mathf.SmoothStep(0f, 1f, t / SqueezeClose));
            DriveToward(Vector2.zero, CruiseSpeed);
            PlaceWalls(walls, h, c, 0.9f);
            KeepInside(playerBody, h);
            yield return null;
        }
        // İçeride tur: Lap küçük arenayı kullanır
        arenaHalf = inner;
        squeezed = true;
        var lap = StartCoroutine(Lap());
        for (float t = 0f; t < SqueezeHold; t += Time.deltaTime)
        {
            PlaceWalls(walls, inner, c, 0.75f + 0.2f * Mathf.Sin(t * 10f));
            KeepInside(playerBody, inner);
            yield return null;
        }
        StopCoroutine(lap);
        arenaHalf = fullArenaHalf;
        squeezed = false;
        // Açılma
        for (float t = 0f; t < SqueezeOpen; t += Time.deltaTime)
        {
            PlaceWalls(walls, Vector2.Lerp(inner, fullArenaHalf, t / SqueezeOpen), c, 0.9f * (1f - t / SqueezeOpen));
            DriveToward(PlayerPos, CruiseSpeed);
            yield return null;
        }
        foreach (var w in walls) RemoveLine(w);
    }

    private static void PlaceWalls(SpriteRenderer[] walls, Vector2 h, Color c, float alpha)
    {
        Vector2 a = new Vector2(-h.x, -h.y), b = new Vector2(h.x, -h.y), d = new Vector2(h.x, h.y), e = new Vector2(-h.x, h.y);
        Vector2[,] seg = { { a, b }, { b, d }, { d, e }, { e, a } };
        c.a = alpha;
        for (int i = 0; i < 4; i++)
        {
            if (walls[i] == null) continue;
            ArenaFx.PlaceLine(walls[i], seg[i, 0], seg[i, 1], 0.25f);
            walls[i].color = c;
        }
    }

    // Duvarın dışında kalan oyuncu içeri itilir ve elektrik hasarı alır
    private void KeepInside(Rigidbody2D pb, Vector2 h)
    {
        if (pb == null) return;
        Vector2 p = pb.position;
        Vector2 lim = new Vector2(Mathf.Max(0.5f, h.x - 0.45f), Mathf.Max(0.5f, h.y - 0.45f));
        Vector2 q = new Vector2(Mathf.Clamp(p.x, -lim.x, lim.x), Mathf.Clamp(p.y, -lim.y, lim.y));
        if ((q - p).sqrMagnitude < 0.0001f) return;
        pb.position = q;
        if (playerHealth != null && !halted) playerHealth.TakeHit(PlayerHealth.SmallContactHp, q - p);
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
        if (squeezed) { arenaHalf = fullArenaHalf; squeezed = false; }
        ClearTrailSegs();
        ClearPieces();
        ArenaFx.Instance?.ClearHazards();
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        ClearTrailSegs();
        ClearPieces();
    }
}
