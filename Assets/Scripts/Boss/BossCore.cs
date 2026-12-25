using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Son boss: Çekirdek (GDD 11.2). Oyuncuya kendi kasetlerini oynatan konsol; her renkte yüzü, odası ve dövüşü değişir.
// Kırmızı: yerinde durur, iki dev eliyle dövüşür (yumruk, tokat, alkış). Son yumruk yere saplanır, o sırada açık kalır.
// Mavi: satranç. Taşları iner (kaleler düz, atlar L), tahtadan kareler düşer; kaçan şah vurulunca açık kalır (BossCoreBoard.cs).
// Sarı: akan yol (BossCoreRoad.cs). Yeşil: yükselen asit ve batan adalar (BossCoreSwamp.cs).
// Geri sarma sahnesi ve kendi yüzü: BossCoreFinal.cs.
// Çizimler Resources/Core*.png (cekirdek_oyun.py). Sahnedeki SpriteRenderer yalnız renk durumunu taşır, görünen gövde ayrıdır.
public partial class BossCore : FinalBoss
{
    const float HitRadius = 2.2f, Px = 1f / 16f;
    static readonly Vector2 Home = new Vector2(0f, 1.5f);
    const int FaceBlank = 4, FaceOwn = 5, FaceShock = 6; // CoreBody kareleri; 0-3 renklerin kendisi

    // Yumruk: el üstünde dolaşır, son anda kilitlenir ve iner
    const float PunchFollow = 0.75f, PunchLock = 0.35f, PunchFall = 0.1f, PunchRadius = 1.9f, PunchLift = 3.6f, PunchRest = 0.3f, StuckOpen = 2.4f;
    const int PunchBullets = 8;
    // Tokat: açık el bir satırı baştan başa süpürür
    const float SlapFollow = 0.6f, SlapLock = 0.4f, SlapSpeed = 30f, SlapRadius = 1.7f;
    // Alkış: iki el oyuncunun iki yanından gelip ortada birleşir
    const float ClapFollow = 0.6f, ClapLock = 0.4f, ClapTime = 0.16f, ClapReach = 7f, ClapRadius = 2.3f;
    const int ClapBullets = 14;
    // Satranç
    const float RookWarn = 0.95f, RookSpeed = 24f, RookStep = 0.4f, RookRadius = 1f;
    const float KnightWarn = 0.75f, KnightAir = 0.32f, KnightRest = 0.4f;
    const float LaneWarn = 1.05f, LaneRest = 0.2f;
    const int KnightHops = 3, LaneBeats = 4;

    private sealed class Hand
    {
        public int side; // -1 sol, 1 sağ
        public SpriteRenderer art, shadow;
        public readonly List<SpriteRenderer> cable = new List<SpriteRenderer>();
        public Vector2 at;      // yerdeki yeri
        public float lift;      // yerden yüksekliği
        public bool fist, busy; // busy: saldırı yönetiyor, değilse gövdenin yanına döner
    }

    const int CableLinks = 80;
    private readonly Hand[] hands = new Hand[2];
    private SpriteRenderer view;
    private Sprite[] faces;
    private bool handsOut, shocked;
    private int turn, running;

    private bool Half => HealthRatio < 0.5f;
    protected override float DizzyHeight => 3.6f;
    public override float CameraPull => 1.6f;

    protected override void Awake()
    {
        base.Awake();
        float scale = transform.localScale.x;
        GetComponent<CircleCollider2D>().radius = HitRadius / scale;
        sprite.enabled = false;
        faces = Cells("CoreBody", 120);
        view = MakePiece("CoreBody", faces[0], Color.white, 5);
        view.transform.SetParent(transform, false);
        view.transform.localScale = Vector3.one / scale;
    }

    protected override void OnSpawn()
    {
        base.OnSpawn();
        turn = 0;
        handsOut = shocked = false;
        ResetStory();
    }

    // ---------- Akış ----------

    protected override IEnumerator PhaseLoop()
    {
        yield return Glide(Home);
        turn = 0;
        if (Phase == Own)
        {
            yield return OwnLoop();
            yield break;
        }
        if (ColorType == EnemyColor.Red)
        {
            ShowHands();
            yield return new WaitForSeconds(0.6f);
        }
        while (true)
        {
            switch (ColorType)
            {
                case EnemyColor.Red: yield return RedRound(); break;
                case EnemyColor.Blue: yield return BlueTurn(); break;
                case EnemyColor.Yellow: yield return YellowRound(); break;
                default: yield return GreenRound(); break;
            }
        }
    }

    // Renk bitti: takılan el, açık kalma ve çağrılan her şey kalkar
    protected override void OnPhaseEnd()
    {
        EndOpen();
        Settle();
        handsOut = false;
    }

    protected override void OnHalt()
    {
        Settle();
        ScreenWave.Hide();
        TvFeel.Static(0f);
    }

    protected override void OnUpdate()
    {
        base.OnUpdate();
        if (halted || !IsAlive) return;
        UpdateRoad();
        UpdateAcid();
        UpdateBoard();
        if (Phase == Own && Started && !lastStand && HealthRatio < LastAt) BeginLastStand();
    }

    private void Settle()
    {
        shocked = false;
        running = 0;
        StopRoad();
        StopAcid();
        StopBoard();
        foreach (var h in hands)
            if (h != null) { h.busy = false; h.fist = false; }
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        foreach (var h in hands)
        {
            if (h == null) continue;
            if (h.art != null) Destroy(h.art.gameObject);
            if (h.shadow != null) Destroy(h.shadow.gameObject);
            foreach (var c in h.cable) if (c != null) Destroy(c.gameObject);
        }
    }

    private IEnumerator Glide(Vector2 goal)
    {
        for (float t = 0f; t < 2f && Vector2.Distance(body.position, goal) > 0.15f; t += Time.deltaTime)
        {
            moveVelocity = Vector2.ClampMagnitude((goal - body.position) * 6f, 14f);
            yield return null;
        }
        moveVelocity = Vector2.zero;
    }

    // ---------- Kırmızı: iki dev el ----------

    private IEnumerator RedRound()
    {
        CurrentAttack = "punch";
        int punches = Half ? 4 : 3;
        for (int i = 0; i < punches; i++) yield return Punch(hands[i % 2], i == punches - 1);
        yield return new WaitForSeconds(0.5f);

        CurrentAttack = "slap";
        int first = PlayerPos.x < 0f ? 0 : 1; // önce yakındaki el
        if (Half)
        {
            StartCoroutine(Slap(hands[first]));
            yield return new WaitForSeconds(0.75f);
        }
        else yield return Slap(hands[first]);
        yield return Slap(hands[1 - first]);
        yield return new WaitForSeconds(0.5f);

        CurrentAttack = "clap";
        yield return Clap();
        yield return Clap();
        yield return new WaitForSeconds(0.6f);
    }

    private IEnumerator Punch(Hand h, bool stuck)
    {
        Color c = ColorType.ToColor();
        h.busy = h.fist = true;
        var disc = Marker(false, c, PunchRadius);
        var ring = Marker(true, c, PunchRadius);
        Sfx.Warn(0.5f);
        float total = PunchFollow + PunchLock;
        for (float t = 0f; t < total; t += Time.deltaTime)
        {
            if (t < PunchFollow) h.at = Vector2.MoveTowards(h.at, PlayerPos, 26f * Time.deltaTime);
            h.lift = Mathf.MoveTowards(h.lift, PunchLift + (t > PunchFollow ? 0.8f : 0f), 14f * Time.deltaTime);
            WarnTint(disc, ring, c, h.at, t / total);
            yield return null;
        }
        float from = h.lift;
        for (float t = 0f; t < PunchFall; t += Time.deltaTime)
        {
            h.lift = from * (1f - t / PunchFall);
            yield return null;
        }
        h.lift = 0f;
        Drop(disc);
        Drop(ring);
        Impact(h.at, PunchRadius, c);
        float a = Random.Range(0f, 360f);
        for (int k = 0; k < PunchBullets; k++) ShootFrom(h.at, a + k * 360f / PunchBullets, 5.5f);

        if (stuck)
        {
            // El yere saplandı: çekip durur, o sırada açık
            shocked = true;
            BeginOpen(StuckOpen);
            Vector2 at = h.at;
            while (IsOpen)
            {
                h.at = at + new Vector2(Mathf.Sin(Time.time * 45f) * 0.09f, 0f);
                yield return null;
            }
            EndOpen();
            shocked = false;
            h.at = at;
            Sfx.Play(Sfx.Lib?.dash, 0.5f);
        }
        else yield return new WaitForSeconds(PunchRest);
        h.fist = h.busy = false;
    }

    private IEnumerator Slap(Hand h)
    {
        Color c = ColorType.ToColor();
        h.busy = true;
        h.fist = false;
        float edge = arenaHalf.x - 1.2f;
        var row = Row(c, SlapRadius * 2f);
        Sfx.Warn(0.5f);
        float total = SlapFollow + SlapLock, y = PlayerPos.y;
        for (float t = 0f; t < total; t += Time.deltaTime)
        {
            if (t < SlapFollow) y = Mathf.Clamp(PlayerPos.y, -arenaHalf.y + 1.5f, arenaHalf.y - 1.5f);
            h.at = Vector2.MoveTowards(h.at, new Vector2(h.side * edge, y), 34f * Time.deltaTime);
            h.lift = Mathf.MoveTowards(h.lift, 0.3f, 6f * Time.deltaTime);
            ArenaFx.PlaceLine(row, new Vector2(-arenaHalf.x, y), new Vector2(arenaHalf.x, y), SlapRadius * 2f);
            row.color = Fade(c, 0.1f + 0.16f * t / total + 0.04f * Mathf.Sin(t * 14f));
            yield return null;
        }
        Drop(row);
        Sfx.Play(Sfx.Lib?.dash, 0.9f);
        CameraShake.Shake(0.12f, 0.25f);
        h.at = new Vector2(h.side * edge, y);
        var goal = new Vector2(-h.side * edge, y);
        while (h.at != goal)
        {
            h.at = Vector2.MoveTowards(h.at, goal, SlapSpeed * Time.deltaTime);
            if (Vector2.Distance(PlayerPos, h.at) < SlapRadius) HurtPlayer(PlayerHealth.ExplosionHp, h.at);
            yield return null;
        }
        CameraShake.Shake(0.15f, 0.15f);
        yield return new WaitForSeconds(0.15f);
        h.busy = false;
    }

    private IEnumerator Clap()
    {
        Color c = ColorType.ToColor();
        foreach (var h in hands) { h.busy = true; h.fist = false; }
        var disc = Marker(false, c, ClapRadius);
        var ring = Marker(true, c, ClapRadius);
        var row = Row(c, 0.2f);
        Sfx.Warn(0.5f);
        Vector2 p = PlayerPos;
        float total = ClapFollow + ClapLock;
        for (float t = 0f; t < total; t += Time.deltaTime)
        {
            if (t < ClapFollow) p = PlayerPos;
            foreach (var h in hands)
            {
                h.at = Vector2.MoveTowards(h.at, ClapStart(h, p), 34f * Time.deltaTime);
                h.lift = Mathf.MoveTowards(h.lift, 0.3f, 6f * Time.deltaTime);
            }
            WarnTint(disc, ring, c, p, t / total);
            ArenaFx.PlaceLine(row, hands[0].at, hands[1].at, 0.2f);
            row.color = Fade(c, 0.45f);
            yield return null;
        }
        for (float t = 0f; t < ClapTime; t += Time.deltaTime)
        {
            float k = t / ClapTime;
            foreach (var h in hands)
            {
                h.at = Vector2.Lerp(ClapStart(h, p), p + Vector2.right * h.side * 1.5f, k * k);
                if (Vector2.Distance(PlayerPos, h.at) < SlapRadius) HurtPlayer(PlayerHealth.ExplosionHp, h.at);
            }
            yield return null;
        }
        Drop(disc);
        Drop(ring);
        Drop(row);
        foreach (var h in hands) h.at = p + Vector2.right * h.side * 1.5f;
        Impact(p, ClapRadius, c);
        float a = Random.Range(0f, 360f);
        int n = Half ? ClapBullets + 4 : ClapBullets;
        for (int k = 0; k < n; k++) ShootFrom(p, a + k * 360f / n, 6f);
        yield return new WaitForSeconds(0.35f);
        foreach (var h in hands) h.busy = false;
        yield return new WaitForSeconds(0.25f);
    }

    private Vector2 ClapStart(Hand h, Vector2 p) =>
        new Vector2(Mathf.Clamp(p.x + h.side * ClapReach, -arenaHalf.x + 1f, arenaHalf.x - 1f), p.y);

    // ---------- Mavi: sıralı satranç ----------

    // Kaleler: her biri kenara iner, satırı ya da sütunu yanar, sonra baştan başa kayar
    private IEnumerator Rooks(int count)
    {
        int mine = 0;
        for (int i = 0; i < count; i++)
        {
            mine++;
            StartCoroutine(Run(Rook(i % 2 == 0), () => mine--));
            yield return new WaitForSeconds(RookStep);
        }
        while (mine > 0) yield return null;
    }

    private IEnumerator Run(IEnumerator move, System.Action done)
    {
        running++;
        yield return move;
        running--;
        done?.Invoke();
    }

    private IEnumerator Rook(bool row)
    {
        Color c = ColorType.ToColor();
        Vector2Int p = CellOf(PlayerPos);
        int length = row ? Board.x : Board.y;
        bool fromEnd = Random.value < 0.5f;
        var path = new List<Vector2Int>();
        for (int k = 0; k < length; k++) path.Add(row ? new Vector2Int(k, p.y) : new Vector2Int(p.x, k));
        if (fromEnd) path.Reverse();
        Vector2 from = CellCenter(path[0]), to = CellCenter(path[length - 1]);

        var root = MakeTiles(path, c, out var tiles);
        var piece = Piece(0);
        Sfx.Warn(0.4f);
        for (float t = 0f; t < RookWarn; t += Time.deltaTime)
        {
            PlacePiece(piece, from, 7f * Mathf.Pow(1f - Mathf.Clamp01(t / 0.35f), 2f));
            foreach (var s in tiles) s.color = Fade(c, 0.12f + 0.2f * t / RookWarn + 0.05f * Mathf.Sin(t * 14f));
            yield return null;
        }
        Sfx.Play(Sfx.Lib?.dash, 0.6f);
        Vector2 at = from;
        while (at != to)
        {
            at = Vector2.MoveTowards(at, to, RookSpeed * Time.deltaTime);
            PlacePiece(piece, at, 0f);
            if (Vector2.Distance(PlayerPos, at) < RookRadius + 0.25f) HurtPlayer(PlayerHealth.ExplosionHp, at);
            yield return null;
        }
        CameraShake.Shake(0.1f, 0.12f);
        RemoveFx(root);
        yield return Break(piece, at, c);
    }

    // Atlar: L çizerek sana yaklaşır, indikleri artı biçimli beş kare yanar
    private IEnumerator Knights(int count)
    {
        int mine = 0;
        for (int i = 0; i < count; i++)
        {
            mine++;
            StartCoroutine(Run(Knight(i == 0 ? -1 : 1), () => mine--));
            yield return new WaitForSeconds(0.55f);
        }
        while (mine > 0) yield return null;
    }

    private IEnumerator Knight(int side)
    {
        Color c = ColorType.ToColor();
        Vector2Int p = CellOf(PlayerPos);
        var here = new Vector2Int(Mathf.Clamp(p.x + side * 4, 1, Board.x - 2), Mathf.Clamp(p.y + 2, 1, Board.y - 2));
        var last = new Vector2Int(-9, -9);
        var piece = Piece(1);
        piece.flipX = side < 0;
        for (float t = 0f; t < 0.35f; t += Time.deltaTime)
        {
            PlacePiece(piece, CellCenter(here), 7f * Mathf.Pow(1f - t / 0.35f, 2f));
            yield return null;
        }
        for (int hop = 0; hop < KnightHops; hop++)
        {
            Vector2Int best = KnightStep(here, last, out Vector2 corner);
            last = here;
            Vector2 from = CellCenter(here), goal = CellCenter(best);
            here = best;
            var a = AddLine(c, 0.25f);
            var b = AddLine(c, 0.25f);
            if (a != null) ArenaFx.PlaceLine(a, from, corner, 0.25f);
            if (b != null) ArenaFx.PlaceLine(b, corner, goal, 0.25f);
            StartCoroutine(Burn(Plus(best), KnightWarn + KnightAir, c));
            for (float t = 0f; t < KnightWarn; t += Time.deltaTime)
            {
                PlacePiece(piece, from, 0f);
                yield return null;
            }
            piece.flipX = goal.x > from.x;
            Sfx.Play(Sfx.Lib?.dash, 0.5f);
            for (float t = 0f; t < KnightAir; t += Time.deltaTime)
            {
                float k = t / KnightAir;
                PlacePiece(piece, k < 0.6f ? Vector2.Lerp(from, corner, k / 0.6f) : Vector2.Lerp(corner, goal, (k - 0.6f) / 0.4f), 1.6f * Mathf.Sin(k * Mathf.PI));
                yield return null;
            }
            PlacePiece(piece, goal, 0f);
            RemoveLine(a);
            RemoveLine(b);
            yield return new WaitForSeconds(KnightRest);
        }
        yield return Break(piece, piece.transform.position, c);
    }

    // Kareler: tahtanın her üç şeridinden ikisi yanar; güvenli şerit her vuruşta bir yana kayar
    private IEnumerator Lanes(int beats)
    {
        Color c = ColorType.ToColor();
        bool columns = Random.value < 0.5f;
        int safe = Random.Range(0, 3), step = Random.value < 0.5f ? 1 : 2;
        for (int beat = 0; beat < beats; beat++, safe = (safe + step) % 3)
        {
            AttackPose(LaneWarn);
            var cells = new List<Vector2Int>();
            for (int x = 0; x < Board.x; x++)
                for (int y = 0; y < Board.y; y++)
                    if ((columns ? x : y) % 3 != safe) cells.Add(new Vector2Int(x, y));
            yield return Burn(cells, LaneWarn, c, 0.65f);
            yield return new WaitForSeconds(LaneRest);
        }
    }

    private SpriteRenderer Piece(int i)
    {
        var sr = MakePiece("CorePiece", Cells("CoreChess", 48)[i], Color.white, 9);
        boardFx.Add(sr.gameObject);
        return sr;
    }

    private static void PlacePiece(SpriteRenderer piece, Vector2 ground, float lift) =>
        piece.transform.position = ground + Vector2.up * (lift + 0.8f);

    // Taş işini bitirince dağılır
    private IEnumerator Break(SpriteRenderer piece, Vector2 at, Color c)
    {
        yield return new WaitForSeconds(0.1f);
        ArenaFx.Instance?.Sparks(at, 10, c, 6f, 0.35f, 0.16f);
        if (piece != null) RemoveFx(piece.gameObject);
    }

    // ---------- Uyarılar ----------

    private static Color Fade(Color c, float a) { c.a = a; return c; }

    private SpriteRenderer Marker(bool ring, Color c, float radius)
    {
        var sr = ArenaFx.Instance.MakeMarker(ring, Fade(c, 0f), radius, 1);
        boardFx.Add(sr.gameObject);
        return sr;
    }

    private SpriteRenderer Row(Color c, float width)
    {
        var sr = ArenaFx.Instance.MakeLine(Fade(c, 0f), width, 1);
        boardFx.Add(sr.gameObject);
        return sr;
    }

    private static void WarnTint(SpriteRenderer disc, SpriteRenderer ring, Color c, Vector2 at, float k)
    {
        disc.transform.position = ring.transform.position = at;
        disc.color = Fade(c, 0.12f + 0.25f * k);
        ring.color = Fade(Color.Lerp(c, Color.white, 0.6f * k), 0.9f);
    }

    private void Drop(SpriteRenderer sr) { if (sr != null) RemoveFx(sr.gameObject); }

    private void Impact(Vector2 at, float radius, Color c, int damage = PlayerHealth.ExplosionHp)
    {
        ArenaFx.Instance?.Explosion(at, radius, c, 0.25f);
        ArenaFx.Instance?.Scorch(at, radius * 1.4f, 3f);
        Sfx.Play(Sfx.Lib?.explosion, 0.5f);
        if (Vector2.Distance(PlayerPos, at) < radius + 0.25f) HurtPlayer(damage, at);
    }

    // ---------- Hasar ----------

    const float Guarded = 0.5f; // açık değilken hasarın yarısı işler: savaş ateş etmekle değil, açığını kollamakla biter
    const float GuardLimit = 130f, OpenLimit = 250f, OverLimit = 0.2f; // açıkken Enemy ayrıca ikiyle çarpar
    private float taken, takenAt;
    protected override float ModifyDamage(float amount, Vector2 hitDirection, bool colorBonus)
    {
        if (Phase == Own) amount = !Started || Airborne || (lastStand && !lastReady) ? 0f : amount; // kendi yüzünde bütün silahlar vurur
        else amount = base.ModifyDamage(amount, hitDirection, colorBonus);
        if (lastReady) return amount;
        if (!IsOpen) amount *= Guarded;
        // Saniyede yiyebileceği hasarın sınırı: üstü çok azalır. Zayıf silah sınıra ulaşmaz, güçlü silah boss'u eritemez
        float limit = IsOpen ? OpenLimit : GuardLimit;
        taken = Mathf.Max(0f, taken - limit * (Time.time - takenAt));
        takenAt = Time.time;
        float full = Mathf.Min(amount, Mathf.Max(0f, limit - taken));
        taken += full;
        return full + (amount - full) * OverLimit;
    }

    // ---------- Görünüm ----------

    private void ShowHands()
    {
        handsOut = true;
        for (int i = 0; i < 2; i++)
        {
            if (hands[i] == null)
            {
                var h = hands[i] = new Hand { side = i * 2 - 1 };
                h.art = MakePiece("CoreHand", Cells("CoreHands", 88)[1 + i], Color.white, 13);
                h.shadow = ArenaFx.Instance.MakeMarker(false, new Color(0f, 0f, 0f, 0.35f), 1f, 2);
                h.shadow.transform.localScale = new Vector3(3f, 0.9f, 1f);
                for (int k = 0; k < CableLinks; k++) h.cable.Add(MakePiece("CoreCable", Cells("CoreLink", 8)[0], Color.white, 4));
            }
            hands[i].at = body.position;
            hands[i].lift = 0f;
        }
    }

    private Vector2 Rest(Hand h) => (Vector2)transform.position + new Vector2(h.side * 5.6f, -1.4f + 0.2f * Mathf.Sin(Time.time * 2.2f + h.side));

    private void LateUpdate()
    {
        if (view == null) return;
        view.sprite = faces[Face()];
        // Vurulunca ve hazırlıkta parlar: taşıyıcı rengin beyaza yakınlığı gövdenin parlaklığı olur
        Color state = sprite.color;
        float white = Mathf.InverseLerp(0.55f, 1f, Mathf.Min(state.r, Mathf.Min(state.g, state.b)));
        float b = IsOpen && white <= 0f ? 0.86f + 0.14f * Mathf.Sin(Time.time * 9f) : 1f + 0.7f * white;
        view.color = new Color(b, b, b, state.a);
        float bob = halted ? 0f : Mathf.Sin(Time.time * (IsOpen ? 5f : 2.4f)) * 0.12f;
        view.transform.position = transform.position + Vector3.up * Mathf.Round(bob / Px) * Px;

        foreach (var h in hands) if (h != null) DrawHand(h);
    }

    private int Face()
    {
        if (!IsAlive || Phase == Own) return FaceOwn;
        if (mask >= 0) return mask;
        if (Transitioning) return Mathf.FloorToInt(Time.time * 9f) % 2 == 0 ? Phase : Phase + 1;
        if (shocked) return FaceShock;
        return ColorType == EnemyColor.Green && (Half || IsOpen) ? FaceBlank : Phase;
    }

    private void DrawHand(Hand h)
    {
        if (h.art.gameObject.activeSelf != handsOut)
        {
            h.art.gameObject.SetActive(handsOut);
            h.shadow.gameObject.SetActive(handsOut);
            foreach (var c in h.cable) c.gameObject.SetActive(handsOut);
        }
        if (!handsOut) return;
        if (!h.busy)
        {
            h.at = Vector2.Lerp(h.at, Rest(h), 1f - Mathf.Exp(-7f * Time.deltaTime));
            h.lift = Mathf.MoveTowards(h.lift, 0.4f, 8f * Time.deltaTime);
        }
        Vector2 at = h.at + Vector2.up * (h.lift + 0.6f);
        h.art.sprite = Cells("CoreHands", 88)[(h.fist ? 0 : h.side < 0 ? 1 : 2) + (Phase == Own ? 3 : 0)];
        h.art.transform.position = at;
        h.shadow.transform.position = h.at + Vector2.down * 1.1f;
        float s = 1f - 0.1f * h.lift;
        h.shadow.transform.localScale = new Vector3(3f * s, 0.9f * s, 1f);

        // Kablo: gövdenin yanından bileğe, yumrukta yukarı kavisli, açık elde sarkık
        Vector2 from = (Vector2)view.transform.position + new Vector2(h.side * 1.6f, -1.8f);
        Vector2 to = at + (h.fist ? new Vector2(0f, 2.3f) : new Vector2(0f, -2.1f));
        float sag = h.fist ? 1.6f : -1.8f;
        int links = Mathf.Clamp(Mathf.CeilToInt((Vector2.Distance(from, to) + 3f) / 0.25f), 8, CableLinks);
        for (int k = 0; k < h.cable.Count; k++)
        {
            h.cable[k].enabled = k < links;
            if (k >= links) continue;
            float t = k / (links - 1f);
            Vector2 p = Vector2.Lerp(from, to, t) + Vector2.up * sag * 4f * t * (1f - t);
            h.cable[k].transform.position = p;
        }
    }
}
