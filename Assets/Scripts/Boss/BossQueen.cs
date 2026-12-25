using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Mavi renk boss'u: Satranç Veziri (GDD 11.4, boss yenileme). Eski bir satranç oyununun virüsle bozulmuş veziri.
// Arena 2x2 birimlik karelere bölünür, zemin savaşta sönük bir satranç tahtası olur.
// Hamle (kareden kareye ışınlanma), çizgi ateşi (düz ve çapraz 8 yönde delici ışın), nişan (Gözcü'den kalan).
// Kareler (tahtanın bir rengi, sonra öbürü patlar), at hamlesi (L çizen üç sıçrama, sonunda açık kalır).
// Yarı can: terfi. Üç piyon karşı kenara yürür, varan kaleye döner. Hepsi gidince bir süre sonra yeni sıra gelir.
public class BossQueen : FinalBoss
{
    const float Cell = 2f;
    const float HopFade = 0.6f, LineWarn = 0.8f, LineFire = 0.35f, PawnRespawn = 7f;
    const int PawnRow = 3;
    const float SquareWarn = 1.15f, SquareBurn = 0.35f, SquareRest = 0.25f;
    const int SquareBeats = 4;
    const float KnightWarn = 0.7f, KnightAir = 0.32f, KnightRest = 0.2f, KnightOpen = 1.8f;
    const int KnightHops = 3;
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
    private float pawnTimer;

    public override string DisplayName => Loc.T("VEZİR", "THE QUEEN");

    protected override void OnSpawn()
    {
        base.OnSpawn();
        pawnTimer = 0f;
        order = Random.Range(0, 4);
        pawns.Clear();
    }

    protected override bool HasRageRule => true;
    protected override float Pace => 1f;
    private int order;

    protected override IEnumerator SoloCycle(int cycle)
    {
        if (board.Count == 0) BuildBoard();
        if (RageOn && pawnTimer <= 0f && pawns.Count == 0)
        {
            CurrentAttack = "pawns";
            yield return CallPawns();
        }
        CurrentAttack = "move";
        PoseAs("vanish", HopFade + 0.3f);
        yield return Teleport(HopFade, PickCell());
        // Dört saldırı sırayla: çizgiler, kareler, nişan, at
        lastAttack = order++ % 4;
        switch (lastAttack)
        {
            case 0:
                CurrentAttack = "lines";
                yield return LineSet(0f);
                break;
            case 1:
                CurrentAttack = "squares";
                yield return Squares();
                break;
            case 2:
                CurrentAttack = "snipe";
                PoseAs("aim", SnipeAim + 0.25f + SnipeFire);
                yield return Snipe(1);
                break;
            default:
                CurrentAttack = "knight";
                yield return Knight();
                break;
        }
        yield return new WaitForSeconds(0.5f);
    }

    protected override void OnUpdate()
    {
        base.OnUpdate();
        if (!RageOn || halted) return;
        pawns.RemoveAll(p => p == null || !p.IsAlive);
        if (pawns.Count == 0) pawnTimer -= Time.deltaTime;
    }

    // ----- Kareler -----
    // Tahtanın bir rengi yanıp söner ve patlar, ardından öbürü: oyuncu her vuruşta öbür renge geçer
    private IEnumerator Squares()
    {
        Color c = ColorType.ToColor();
        var n = Cells;
        int parity = Random.Range(0, 2);
        AttackPose(SquareBeats * (SquareWarn + SquareBurn + SquareRest));
        for (int beat = 0; beat < SquareBeats; beat++, parity = 1 - parity)
        {
            PoseAs("cast", SquareWarn + SquareBurn);
            var cells = new List<Vector2Int>();
            for (int x = 0; x < n.x; x++)
                for (int y = 0; y < n.y; y++)
                    if ((x + y) % 2 == parity) cells.Add(new Vector2Int(x, y));
            yield return Burn(cells, SquareWarn, c);
            yield return new WaitForSeconds(SquareRest);
        }
    }

    // Kareler warn süresince yanıp söner, sonra kısa süre yakar
    private IEnumerator Burn(List<Vector2Int> cells, float warn, Color c)
    {
        var root = new GameObject("YananKareler");
        fxObjects.Add(root);
        var tiles = new List<SpriteRenderer>();
        foreach (var cell in cells)
        {
            var sq = ArenaFx.Instance != null ? ArenaFx.Instance.MakeLine(c, Cell, 1) : null;
            if (sq == null) continue;
            sq.transform.SetParent(root.transform, false);
            sq.transform.position = CellCenter(cell);
            sq.transform.localScale = new Vector3(Cell - 0.15f, Cell - 0.15f, 1f);
            tiles.Add(sq);
        }
        Sfx.Warn(0.5f);
        for (float t = 0f; t < warn; t += Time.deltaTime)
        {
            float k = t / warn;
            Color tc = c;
            // Yarım tahta birden yandığı için göz yormasın: sert yanıp sönme yok, yavaş dalgayla koyulaşır
            tc.a = Mathf.Lerp(0.06f, 0.26f, k) + 0.05f * Mathf.Sin(t * 14f);
            foreach (var s in tiles) s.color = tc;
            yield return null;
        }
        Sfx.Play(Sfx.Lib?.explosion, 0.4f);
        CameraShake.Shake(0.12f, 0.15f);
        var hot = new HashSet<Vector2Int>(cells);
        for (float t = 0f; t < SquareBurn; t += Time.deltaTime)
        {
            Color tc = Color.Lerp(c, Color.white, 0.25f * (1f - t / SquareBurn));
            tc.a = 0.5f * (1f - 0.7f * t / SquareBurn);
            foreach (var s in tiles) s.color = tc;
            // Kenarda pay: karenin tam içindeysen yanarsın
            Vector2Int on = CellOf(PlayerPos);
            Vector2 d = PlayerPos - CellCenter(on);
            if (t < SquareBurn * 0.7f && hot.Contains(on) && Mathf.Abs(d.x) < Cell * 0.42f && Mathf.Abs(d.y) < Cell * 0.42f)
                HurtPlayer(PlayerHealth.ExplosionHp, CellCenter(on));
            yield return null;
        }
        fxObjects.Remove(root);
        Destroy(root);
    }

    // ----- At hamlesi -----
    // L çizerek sana en yakın kareye sıçrar; yolu ve ineceği artı biçimli beş kare önceden yanar. Sonunda açık kalır.
    private static readonly Vector2Int[] KnightMoves =
    {
        new Vector2Int(1, 2), new Vector2Int(2, 1), new Vector2Int(2, -1), new Vector2Int(1, -2),
        new Vector2Int(-1, -2), new Vector2Int(-2, -1), new Vector2Int(-2, 1), new Vector2Int(-1, 2),
    };

    private IEnumerator Knight()
    {
        Color c = ColorType.ToColor();
        Vector2Int last = new Vector2Int(-9, -9);
        for (int hop = 0; hop < KnightHops; hop++)
        {
            Vector2Int here = CellOf(body.position), best = here, move = Vector2Int.zero;
            float score = float.MaxValue;
            foreach (var m in KnightMoves)
            {
                Vector2Int to = here + m;
                if (to.x < 1 || to.y < 1 || to.x > Cells.x - 2 || to.y > Cells.y - 2 || to == last) continue;
                float d = Vector2.Distance(CellCenter(to), PlayerPos);
                if (d < score) { score = d; best = to; move = m; }
            }
            last = here;
            Vector2 from = body.position, goal = CellCenter(best);
            // Önce uzun kenar, sonra kısa kenar: atın L'si
            Vector2 corner = Mathf.Abs(move.x) > Mathf.Abs(move.y) ? new Vector2(goal.x, from.y) : new Vector2(from.x, goal.y);
            var a = AddLine(c, 0.25f);
            var b = AddLine(c, 0.25f);
            if (a != null) ArenaFx.PlaceLine(a, from, corner, 0.25f);
            if (b != null) ArenaFx.PlaceLine(b, corner, goal, 0.25f);

            var cells = new List<Vector2Int> { best, best + Vector2Int.up, best + Vector2Int.down, best + Vector2Int.left, best + Vector2Int.right };
            AttackPose(KnightWarn + KnightAir);
            PoseAs("cast", KnightWarn + KnightAir);
            StartCoroutine(Burn(cells, KnightWarn + KnightAir, c));
            for (float t = 0f; t < KnightWarn; t += Time.deltaTime)
            {
                sprite.color = Mathf.FloorToInt(t * 16f) % 2 == 0 ? Color.white : c;
                yield return null;
            }
            sprite.color = c;
            Sfx.Play(Sfx.Lib?.dash, 0.6f);
            for (float t = 0f; t < KnightAir; t += Time.deltaTime)
            {
                float k = t / KnightAir;
                Vector2 p = k < 0.6f ? Vector2.Lerp(from, corner, k / 0.6f) : Vector2.Lerp(corner, goal, (k - 0.6f) / 0.4f);
                Teleport(p);
                transform.localScale = BaseSize * (1f + 0.35f * Mathf.Sin(k * Mathf.PI));
                yield return null;
            }
            Teleport(goal);
            transform.localScale = BaseSize;
            RemoveLine(a);
            RemoveLine(b);
            yield return new WaitForSeconds(SquareBurn + KnightRest);
        }
        yield return Open(KnightOpen);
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
    // Düz ve çapraz 8 çizgi yerde yanıp söner, sonra delici ışın olur.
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
        Sfx.Warn(0.5f);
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

    // Oyuncuya uzak olan üst ya da alt kenardan üç piyon çıkar, karşı kenara yürür
    private IEnumerator CallPawns()
    {
        yield return Warn(0.5f);
        var arena = BossArena.Current;
        if (arena == null) yield break;
        bool top = PlayerPos.y < 0f;
        int y = top ? Cells.y - 1 : 0;
        int mid = Mathf.Clamp(CellOf(PlayerPos).x, 5, Cells.x - 6);
        for (int i = 0; i < PawnRow; i++)
        {
            var pawn = arena.SpawnPawn(CellCenter(new Vector2Int(mid + (i - 1) * 4, y)), top ? Vector2.down : Vector2.up, ColorType);
            if (pawn != null) pawns.Add(pawn);
        }
        pawnTimer = PawnRespawn;
        yield return new WaitForSeconds(0.4f);
    }

    private void ClearFx()
    {
        foreach (var g in fxObjects) if (g != null) Destroy(g);
        fxObjects.Clear();
    }

    protected override void OnHalt()
    {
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
