using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Mavi renk boss'u: Satranç Veziri (GDD 11.4, boss yenileme). Eski bir satranç oyununun virüsle bozulmuş veziri.
// Arena 2x2 birimlik karelere bölünür, zemin savaşta sönük bir satranç tahtası olur.
// Hamle (kareden kareye ışınlanma), çizgi ateşi (düz ve çapraz 8 yönde delici ışın), nişan (Gözcü'den kalan).
// Öfke: iki piyon çağırır; piyon ölünce 10 sn sonra yerine yenisi gelir (en fazla 2).
public class BossQueen : FinalBoss
{
    const float Cell = 2f;
    const float HopFade = 0.6f, LineWarn = 0.8f, LineFire = 0.35f, PawnRespawn = 10f;
    const float HopMin = 6f, HopMax = 12f;
    const float ChessWarnFrameTime = 0.09f, ChessPlayFrameTime = 0.065f;

    [SerializeField] private Sprite[] chessLineWarnFrames; // FxChessLine (16x16, warn: 2 kare, 90 ms)
    [SerializeField] private Sprite[] chessLinePlayFrames; // FxChessLine (16x16, play: 3 kare, 65 ms)

    private sealed class TiledRay
    {
        public GameObject root;
        public readonly List<SpriteRenderer> tiles = new List<SpriteRenderer>();
        public Vector2 from, to;
    }

    private readonly List<GameObject> board = new List<GameObject>();
    private readonly List<GameObject> fxObjects = new List<GameObject>();
    private readonly List<QueenPawn> pawns = new List<QueenPawn>();
    private bool pawnsCalled;
    private float pawnTimer;
    private int linesRunning;

    public override string DisplayName => Loc.T("VEZİR", "THE QUEEN");

    protected override void OnSpawn()
    {
        base.OnSpawn();
        pawnsCalled = false;
        pawnTimer = 0f;
        linesRunning = 0;
        pawns.Clear();
    }

    protected override IEnumerator SoloCycle(int cycle)
    {
        if (board.Count == 0) BuildBoard();
        if (Rage && !pawnsCalled)
        {
            pawnsCalled = true;
            pawnTimer = PawnRespawn; // çağırma sırasında yedek piyon çıkmasın
            CurrentAttack = "pawns";
            yield return CallPawns();
        }
        CurrentAttack = "move";
        PoseAs("vanish", HopFade + 0.3f);
        yield return Teleport(HopFade * (Rage ? 0.8f : 1f), PickCell());
        // Çizgi ateşi ve nişan sırayla (aynısı üst üste yok)
        int pick = lastAttack == 1 ? 2 : lastAttack == 2 ? 1 : Random.Range(1, 3);
        lastAttack = pick;
        if (pick == 1)
        {
            CurrentAttack = "lines";
            yield return Lines();
        }
        else
        {
            CurrentAttack = "snipe";
            PoseAs("aim", SnipeAim * Pace + 0.25f + SnipeFire);
            yield return Snipe(Rage ? 3 : 1);
        }
        yield return new WaitForSeconds(0.5f * Pace);
    }

    protected override void OnUpdate()
    {
        base.OnUpdate();
        if (!pawnsCalled || !Started || halted) return;
        pawns.RemoveAll(p => p == null || !p.IsAlive);
        if (pawns.Count >= 2) { pawnTimer = PawnRespawn; return; }
        pawnTimer -= Time.deltaTime;
        if (pawnTimer <= 0f)
        {
            pawnTimer = PawnRespawn;
            SpawnPawn(Random.value < 0.5f ? -1 : 1);
        }
    }

    // ----- Tahta -----

    private Vector2Int Cells => new Vector2Int(Mathf.FloorToInt(arenaHalf.x * 2f / Cell), Mathf.FloorToInt(arenaHalf.y * 2f / Cell));
    private Vector2 CellCenter(Vector2Int c) => new Vector2(-arenaHalf.x + Cell * (c.x + 0.5f), -arenaHalf.y + Cell * (c.y + 0.5f));
    private Vector2Int CellOf(Vector2 p) => new Vector2Int(
        Mathf.Clamp(Mathf.FloorToInt((p.x + arenaHalf.x) / Cell), 0, Cells.x - 1),
        Mathf.Clamp(Mathf.FloorToInt((p.y + arenaHalf.y) / Cell), 0, Cells.y - 1));

    private void BuildBoard()
    {
        var fx = ArenaFx.Instance;
        if (fx == null || (WallNeon.Instance != null && WallNeon.Instance.HasRoom)) return; // tahta odanın zemininde çizili
        var n = Cells;
        for (int x = 0; x < n.x; x++)
            for (int y = 0; y < n.y; y++)
            {
                if ((x + y) % 2 != 0) continue;
                var sq = fx.MakeLine(new Color(1f, 1f, 1f, 0.045f), Cell, 0);
                sq.transform.position = CellCenter(new Vector2Int(x, y));
                sq.transform.localScale = new Vector3(Cell, Cell, 1f);
                sq.gameObject.name = "BoardSquare";
                board.Add(sq.gameObject);
            }
    }

    // Kenar kareleri hariç, oyuncuyu gören ve 6-12 birim uzaktaki karelerden rastgele biri; yoksa en uygun olan
    private Vector2 PickCell()
    {
        var n = Cells;
        Vector2Int here = CellOf(body.position);
        var good = new List<Vector2>();
        Vector2 best = body.position;
        float bestScore = float.NegativeInfinity;
        for (int x = 1; x < n.x - 1; x++)
            for (int y = 1; y < n.y - 1; y++)
            {
                if (x == here.x && y == here.y) continue;
                Vector2 c = CellCenter(new Vector2Int(x, y));
                float d = Vector2.Distance(c, PlayerPos);
                bool see = CanSee(c);
                if (see && d >= HopMin && d <= HopMax) good.Add(c);
                float score = (see ? 10f : 0f) - Mathf.Abs(d - 9f);
                if (score > bestScore) { bestScore = score; best = c; }
            }
        return good.Count > 0 ? good[Random.Range(0, good.Count)] : best;
    }

    // ----- Çizgi ateşi -----
    // Düz ve çapraz 8 çizgi yerde yanıp söner, sonra delici ışın olur. Öfkede 0,4 sn sonra 22,5° kaymış ikinci set.
    private IEnumerator Lines()
    {
        moveVelocity = Vector2.zero;
        linesRunning = 0;
        if (Rage) StartCoroutine(DelayedLineSet(0.4f, 22.5f));
        yield return LineSet(0f);
        while (linesRunning > 0) yield return null;
    }

    private IEnumerator DelayedLineSet(float delay, float offset)
    {
        linesRunning++;
        yield return new WaitForSeconds(delay);
        yield return LineSet(offset);
        linesRunning--;
    }

    private IEnumerator LineSet(float offset)
    {
        Color c = ColorType.ToColor();
        bool hasWarn = chessLineWarnFrames != null && chessLineWarnFrames.Length > 0;
        bool hasPlay = chessLinePlayFrames != null && chessLinePlayFrames.Length > 0;
        bool useTiled = hasWarn || hasPlay;

        TiledRay[] tiled = null;
        SpriteRenderer[] beams = null;
        if (useTiled)
        {
            tiled = new TiledRay[8];
            for (int i = 0; i < tiled.Length; i++)
            {
                var root = new GameObject("FxChessLine");
                fxObjects.Add(root);
                tiled[i] = new TiledRay { root = root };
            }
        }
        else
        {
            beams = new SpriteRenderer[8];
            for (int i = 0; i < beams.Length; i++) beams[i] = AddLine(c, 0.06f);
        }

        AttackPose(LineWarn + LineFire);
        PoseAs("cast", LineWarn + LineFire);
        Sfx.Play(Sfx.Lib?.dashWarning, 0.5f);
        for (float t = 0f; t < LineWarn; t += Time.deltaTime)
        {
            Color lc = c;
            lc.a = Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.8f : 0.3f;
            if (useTiled)
            {
                Sprite[] wf = hasWarn ? chessLineWarnFrames : chessLinePlayFrames;
                Sprite frame = wf[Mathf.FloorToInt(t / ChessWarnFrameTime) % wf.Length];
                PlaceTiledRays(tiled, offset, 1f, lc, frame);
            }
            else PlaceRays(beams, offset, 0.06f, lc);
            yield return null;
        }
        Sfx.Play(Sfx.Lib?.explosion, 0.4f);
        CameraShake.Shake(0.1f, 0.15f);
        for (float t = 0f; t < LineFire; t += Time.deltaTime)
        {
            float w = SnipeWidth * (1f - 0.6f * t / LineFire);
            Color fc = Color.Lerp(c, Color.white, 0.4f);
            if (useTiled)
            {
                Sprite[] pf = hasPlay ? chessLinePlayFrames : chessLineWarnFrames;
                Sprite frame = pf[Mathf.FloorToInt(t / ChessPlayFrameTime) % pf.Length];
                PlaceTiledRays(tiled, offset, w / SnipeWidth, fc, frame);
                HurtPlayerOnTiledRays(tiled, w);
            }
            else
            {
                PlaceRays(beams, offset, w, fc);
                HurtPlayerOnBeams(beams, w);
            }
            yield return null;
        }
        if (useTiled)
        {
            foreach (var r in tiled)
            {
                if (r?.root == null) continue;
                fxObjects.Remove(r.root);
                Destroy(r.root);
            }
        }
        else foreach (var b in beams) RemoveLine(b);
    }

    // 16x16 (16 PPU = 1 birim) yatay döşenebilir ışın parçalarını 8 yönde duvara kadar dizer
    private void PlaceTiledRays(TiledRay[] rays, float offset, float scaleY, Color color, Sprite frame)
    {
        Material mat = sprite != null ? sprite.sharedMaterial : null;
        for (int i = 0; i < rays.Length; i++)
        {
            var r = rays[i];
            if (r == null || r.root == null) continue;
            float deg = offset + i * 45f;
            float a = deg * Mathf.Deg2Rad;
            Vector2 dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            RaycastHit2D hit = Physics2D.Raycast(body.position, dir, 40f, wallMask);
            float len = hit ? hit.distance : 40f;
            r.from = body.position;
            r.to = body.position + dir * len;
            r.root.transform.position = body.position;
            r.root.transform.rotation = Quaternion.Euler(0f, 0f, deg);

            int count = Mathf.Max(1, Mathf.CeilToInt(len));
            while (r.tiles.Count < count)
            {
                var seg = new GameObject("Seg");
                seg.transform.SetParent(r.root.transform, false);
                var sr = seg.AddComponent<SpriteRenderer>();
                sr.sortingOrder = 7;
                if (mat != null) sr.sharedMaterial = mat;
                r.tiles.Add(sr);
            }
            for (int k = 0; k < r.tiles.Count; k++)
            {
                var sr = r.tiles[k];
                if (k >= count) { sr.gameObject.SetActive(false); continue; }
                sr.gameObject.SetActive(true);
                float segLen = k == count - 1 ? Mathf.Max(0.01f, len - (count - 1)) : 1f;
                sr.transform.localPosition = new Vector3(k + segLen * 0.5f, 0f, 0f);
                sr.transform.localScale = new Vector3(segLen, scaleY, 1f);
                if (frame != null) sr.sprite = frame;
                sr.color = color;
            }
        }
    }

    private void HurtPlayerOnTiledRays(TiledRay[] rays, float width)
    {
        if (playerHealth == null || target == null) return;
        Vector2 p = target.position;
        foreach (var r in rays)
        {
            if (r == null || r.root == null) continue;
            if (DistanceToSegment(p, r.from, r.to) < width / 2f + 0.35f)
            {
                playerHealth.TakeHit(PlayerHealth.BossContactHp, p - body.position);
                return;
            }
        }
    }

    // 8 yön (45°'de bir, offset kadar kaymış); duvarda durur
    private void PlaceRays(SpriteRenderer[] beams, float offset, float width, Color color)
    {
        for (int i = 0; i < beams.Length; i++)
        {
            if (beams[i] == null) continue;
            float a = (offset + i * 45f) * Mathf.Deg2Rad;
            Vector2 dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            RaycastHit2D hit = Physics2D.Raycast(body.position, dir, 40f, wallMask);
            ArenaFx.PlaceLine(beams[i], body.position, body.position + dir * (hit ? hit.distance : 40f), width);
            beams[i].color = color;
        }
    }

    // ----- Piyonlar -----

    private IEnumerator CallPawns()
    {
        yield return Warn(0.5f);
        SpawnPawn(-1);
        SpawnPawn(1);
        pawnTimer = PawnRespawn;
        yield return new WaitForSeconds(0.4f);
    }

    // Vezir'in sağındaki ya da solundaki kare; oyuncuya bakan yönde yürür
    private void SpawnPawn(int side)
    {
        var arena = FindAnyObjectByType<BossArena>();
        if (arena == null) return;
        Vector2Int here = CellOf(body.position);
        Vector2Int c = here;
        c.x = here.x + side * 2;
        if (c.x < 1 || c.x > Cells.x - 2) c.x = here.x - side * 2; // kenarda: öbür yana
        c.x = Mathf.Clamp(c.x, 1, Cells.x - 2);
        Vector2 pos = CellCenter(c);
        Vector2 to = PlayerPos - pos;
        Vector2 facing = Mathf.Abs(to.x) > Mathf.Abs(to.y) ? new Vector2(Mathf.Sign(to.x), 0f) : new Vector2(0f, Mathf.Sign(to.y));
        var pawn = arena.SpawnPawn(pos, facing, ColorType);
        if (pawn != null) pawns.Add(pawn);
    }

    private void ClearFx()
    {
        foreach (var g in fxObjects) if (g != null) Destroy(g);
        fxObjects.Clear();
    }

    protected override void OnHalt()
    {
        linesRunning = 0;
        ClearFx();
        foreach (var g in board) if (g != null) Destroy(g);
        board.Clear();
        foreach (var p in pawns) if (p != null && p.IsAlive) p.Vanish();
        pawns.Clear();
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        ClearFx();
        foreach (var g in board) if (g != null) Destroy(g);
        board.Clear();
    }
}
