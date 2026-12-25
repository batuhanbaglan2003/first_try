using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Çekirdek'in mavi aşaması (GDD 11.2): satranç tahtası. Taşların kendi hareketleri BossCore.cs'dedir (kale, at, şerit).
// Her hamleden sonra tahtadan kareler düşer (atılarak üstünden geçilir). Piyonlar yürür, karşıya varan vezire dönüşür.
// Boss kendiliğinden açılmaz: kaçan şah vurulunca tahta yenilenir ve uzun süre açık kalır.
public partial class BossCore
{
    const int CrackCells = 9, MaxHoles = 28;
    const float CrackWarn = 1.1f;
    const float PawnBeat = 0.55f, PawnStep = 0.2f, PawnHealth = 110f, QueenWarn = 1.05f;
    const float KingHealth = 480f, KingTime = 9f, KingBeat = 0.75f, KingHop = 0.18f, KingOpen = 3.6f, KingGone = 1.2f;

    private sealed class Hole
    {
        public SpriteRenderer art;
        public Collider2D wall;
    }

    private readonly Dictionary<Vector2Int, Hole> holes = new Dictionary<Vector2Int, Hole>();
    private PlayerController dasher;

    // Onun hamleleri, aralarda düşen kareler, sonra şah
    private IEnumerator BlueTurn()
    {
        int move = turn++ % 3;
        yield return Glide(new Vector2(move == 0 ? 0f : move == 1 ? -6f : 6f, 2f));
        AttackPose(2f);
        switch (move)
        {
            case 0:
                CurrentAttack = "rooks";
                yield return Rooks(Half ? 5 : 3);
                yield return Crack();
                CurrentAttack = "pawns";
                yield return Pawns(Half ? 6 : 5);
                break;
            case 1:
                CurrentAttack = "knights";
                if (Half) StartCoroutine(Rooks(2));
                yield return Knights(2);
                yield return Crack();
                CurrentAttack = "lanes";
                yield return Lanes(Half ? LaneBeats + 1 : LaneBeats - 1);
                break;
            default:
                CurrentAttack = "pawns";
                StartCoroutine(Rooks(Half ? 4 : 2));
                yield return Pawns(4);
                yield return Crack();
                CurrentAttack = "knights";
                yield return Knights(2);
                break;
        }
        while (running > 0) yield return null;
        yield return Crack();
        CurrentAttack = "king";
        yield return King();
    }

    // ---------- Düşen kareler ----------

    // Yakındaki kareler çatlar, sonra düşer. Kalan tahta hep tek parça kalır, oyuncunun bastığı kare seçilmez
    private IEnumerator Crack()
    {
        var picked = new List<Vector2Int>();
        Vector2Int mine = CellOf(PlayerPos);
        int want = Mathf.Min(Half ? CrackCells + 3 : CrackCells, MaxHoles - holes.Count);
        for (int tries = 0; tries < 80 && picked.Count < want; tries++)
        {
            // Bazen öncekinin yanından: düşenler tek tek nokta gibi durmasın
            Vector2Int c = picked.Count > 0 && Random.value < 0.6f
                ? picked[Random.Range(0, picked.Count)] + Near[Random.Range(0, 4)]
                : mine + new Vector2Int(Random.Range(-7, 8), Random.Range(-4, 5));
            if (c.x < 0 || c.y < 0 || c.x >= Board.x || c.y >= Board.y) continue;
            if (holes.ContainsKey(c) || picked.Contains(c) || (c - mine).sqrMagnitude < 2) continue;
            picked.Add(c);
            if (!OnePiece(picked)) picked.RemoveAt(picked.Count - 1);
        }
        if (picked.Count == 0) yield break;

        Color blue = ColorType.ToColor();
        var root = MakeTiles(picked, blue, out var tiles);
        var cracks = new List<SpriteRenderer>();
        foreach (var c in picked)
        {
            var sr = MakePiece("CoreCrack", Cells("CoreTile", 32)[(c.x + c.y) % 2], Color.clear, 2);
            sr.transform.position = CellCenter(c);
            sr.transform.rotation = Quaternion.Euler(0f, 0f, 90f * Random.Range(0, 4));
            boardFx.Add(sr.gameObject);
            cracks.Add(sr);
        }
        Sfx.Warn(0.45f);
        for (float t = 0f; t < CrackWarn; t += Time.deltaTime)
        {
            float k = t / CrackWarn;
            foreach (var s in tiles) s.color = Fade(blue, 0.1f + 0.28f * k);
            for (int i = 0; i < cracks.Count; i++)
            {
                cracks[i].color = new Color(1f, 1f, 1f, Mathf.Clamp01(k * 3f));
                cracks[i].transform.position = CellCenter(picked[i]) + Vector2.right * (k > 0.6f ? Mathf.Sin(t * 60f + i) * 0.06f : 0f);
            }
            yield return null;
        }
        RemoveFx(root);
        foreach (var s in cracks) Drop(s);
        foreach (var c in picked) Dig(c);
        ShapeHoles();
        CameraShake.Shake(0.15f, 0.2f);
        Sfx.Play(Sfx.Lib?.explosion, 0.4f);
    }

    static readonly Vector2Int[] Near = { Vector2Int.up, Vector2Int.right, Vector2Int.down, Vector2Int.left };

    // Düşen kareler çıkınca kalanlar birbirine bağlı mı
    private bool OnePiece(List<Vector2Int> falling)
    {
        bool Solid(Vector2Int c) => c.x >= 0 && c.y >= 0 && c.x < Board.x && c.y < Board.y && !holes.ContainsKey(c) && !falling.Contains(c);
        var seen = new HashSet<Vector2Int>();
        var open = new Stack<Vector2Int>();
        var start = CellOf(PlayerPos);
        open.Push(start);
        seen.Add(start);
        while (open.Count > 0)
        {
            var c = open.Pop();
            foreach (var n in Near)
                if (Solid(c + n) && seen.Add(c + n)) open.Push(c + n);
        }
        return seen.Count >= Board.x * Board.y - holes.Count - falling.Count;
    }

    private void Dig(Vector2Int c)
    {
        var h = new Hole { art = MakePiece("CoreHole", Cells("CoreTile", 32)[2], Color.white, 0) };
        var go = h.art.gameObject;
        go.transform.position = CellCenter(c);
        go.layer = LayerMask.NameToLayer("Pit"); // oyuncu yürüyemez, mermiler geçer
        var box = go.AddComponent<BoxCollider2D>();
        box.size = Vector2.one * (Cell - 0.1f);
        box.excludeLayers = ~LayerMask.GetMask("Player"); // boss üstünden süzülür
        h.wall = box;
        boardFx.Add(go);
        holes[c] = h;
        ArenaFx.Instance?.Sparks(CellCenter(c), 4, ColorType.ToColor(), 3f, 0.3f, 0.14f);
    }

    // Sağlam komşuya bakan kenarlar çizilir (CoreTile kareleri)
    private void ShapeHoles()
    {
        foreach (var (c, h) in holes)
        {
            int mask = 0;
            for (int i = 0; i < 4; i++) if (!holes.ContainsKey(c + Near[i])) mask |= 1 << i;
            h.art.sprite = Cells("CoreTile", 32)[2 + mask];
        }
    }

    // Tahta yenilenir: kareler yerine oturur
    private void FillHoles()
    {
        foreach (var (c, h) in holes)
        {
            if (h.art != null) RemoveFx(h.art.gameObject);
            ArenaFx.Instance?.Sparks(CellCenter(c), 3, Color.white, 2f, 0.25f, 0.12f);
        }
        holes.Clear();
    }

    private void StopBoard() => holes.Clear(); // nesneleri ClearLines siler

    // Atılarak boşluğun üstünden geçilir
    private void UpdateBoard()
    {
        if (holes.Count == 0) return;
        if (dasher == null && target != null) dasher = target.GetComponent<PlayerController>();
        bool solid = dasher == null || !dasher.IsDashing;
        foreach (var h in holes.Values) if (h.wall != null) h.wall.enabled = solid;
    }

    // ---------- Piyonlar ----------

    private sealed class Pawn
    {
        public SpriteRenderer art;
        public CoreTarget body;
        public Vector2Int at;
    }

    // Hepsi birlikte, her vuruşta bir kare iner; sonraki kareleri yanar. Son sıraya varan vezir olur
    private IEnumerator Pawns(int count)
    {
        Color blue = ColorType.ToColor();
        var row = new List<Pawn>();
        Vector2Int mine = CellOf(PlayerPos);
        int first = Mathf.Clamp(mine.x - (count - 1), 0, Board.x - 1 - (count - 1) * 2);
        for (int i = 0; i < count; i++)
        {
            var p = new Pawn { art = Piece(2), at = new Vector2Int(first + i * 2, Board.y - 1 - i % 2) };
            p.body = CoreTarget.On(p.art, gameObject.layer, 0.85f, PawnHealth);
            row.Add(p);
        }
        // Son sıra: vezire dönüşecekleri yer
        var line = Row(Color.white, Cell);
        float y = CellCenter(Vector2Int.zero).y;
        ArenaFx.PlaceLine(line, new Vector2(-arenaHalf.x, y), new Vector2(arenaHalf.x, y), Cell - 0.15f);
        for (float t = 0f; t < 0.4f; t += Time.deltaTime)
        {
            foreach (var p in row) if (p.art != null) PlacePiece(p.art, CellCenter(p.at), 7f * Mathf.Pow(1f - t / 0.4f, 2f));
            yield return null;
        }

        while (row.Count > 0)
        {
            var next = new List<Vector2Int>();
            foreach (var p in row) next.Add(p.at + Vector2Int.down);
            var root = MakeTiles(next, blue, out var tiles);
            for (float t = 0f; t < PawnBeat + PawnStep; t += Time.deltaTime)
            {
                line.color = new Color(1f, 0.8f, 0.35f, 0.1f + 0.05f * Mathf.Sin(Time.time * 5f));
                float k = Mathf.Clamp01((t - PawnBeat) / PawnStep);
                for (int i = 0; i < row.Count; i++)
                {
                    var p = row[i];
                    if (p.art == null) continue;
                    if (p.body.Down)
                    {
                        StartCoroutine(Break(p.art, p.art.transform.position, blue));
                        p.art = null;
                        if (i < tiles.Count) tiles[i].color = Color.clear;
                        continue;
                    }
                    if (i < tiles.Count) tiles[i].color = Fade(blue, 0.12f + 0.25f * t / PawnBeat);
                    Vector2 at = Vector2.Lerp(CellCenter(p.at), CellCenter(next[i]), k);
                    PlacePiece(p.art, at, 0.6f * Mathf.Sin(k * Mathf.PI));
                    if (Vector2.Distance(PlayerPos, at) < 0.95f) HurtPlayer(PlayerHealth.ExplosionHp, at);
                }
                yield return null;
            }
            RemoveFx(root);
            Sfx.Play(Sfx.Lib?.hit, 0.25f);
            for (int i = row.Count - 1; i >= 0; i--)
            {
                var p = row[i];
                if (p.art == null) { row.RemoveAt(i); continue; }
                p.at = next[i];
                PlacePiece(p.art, CellCenter(p.at), 0f);
                if (p.at.y > 0) continue;
                row.RemoveAt(i);
                StartCoroutine(Run(Queen(p), null));
            }
        }
        Drop(line);
        while (running > 0) yield return null;
    }

    // Vezir: sekiz yöne iki kez vurur, sonra dağılır
    private IEnumerator Queen(Pawn p)
    {
        Color c = ColorType.ToColor();
        p.body.Close();
        p.art.sprite = Cells("CoreChess", 48)[3];
        ArenaFx.Instance?.Ring(CellCenter(p.at), Color.white, 1f, 5f, 0.35f);
        CameraShake.Shake(0.12f, 0.2f);
        for (int shot = 0; shot < 2; shot++)
        {
            var cells = new List<Vector2Int> { p.at };
            for (int dx = -1; dx <= 1; dx++)
                for (int dy = 0; dy <= 1; dy++)
                    if (dx != 0 || dy != 0)
                        for (var q = p.at + new Vector2Int(dx, dy); q.x >= 0 && q.x < Board.x && q.y < Board.y; q += new Vector2Int(dx, dy)) cells.Add(q);
            yield return Burn(cells, QueenWarn, c, 0.8f);
            yield return new WaitForSeconds(0.25f);
        }
        yield return Break(p.art, CellCenter(p.at), c);
    }

    // ---------- Şah ----------

    // Kare kare kaçar; bu sırada kaleler iner. Düşerse tahta yenilenir ve boss açık kalır, kaçarsa boss ancak kısa açılır
    private IEnumerator King()
    {
        Color blue = ColorType.ToColor(), gold = new Color(1f, 0.8f, 0.35f);
        Vector2Int mine = CellOf(PlayerPos), at = mine;
        float best = float.MaxValue;
        for (int x = 1; x < Board.x - 1; x++)
            for (int y = 1; y < Board.y - 1; y++)
            {
                var c = new Vector2Int(x, y);
                float s = Mathf.Abs(Vector2Int.Distance(c, mine) - 4f) + Random.value;
                if (KingMay(c) && s < best) { best = s; at = c; }
            }
        var art = Piece(4);
        var king = CoreTarget.On(art, gameObject.layer, 1f, KingHealth);
        var glow = Marker(false, gold, 1.5f);
        Sfx.Play(Sfx.Lib?.tubeFull, 0.6f);
        float rook = 0.8f, beat = 0f;
        bool row = true;
        Vector2 from = CellCenter(at), to = from;
        for (float t = 0f; t < KingTime && !king.Down; t += Time.deltaTime)
        {
            beat += Time.deltaTime;
            if (beat >= KingBeat && t > 0.5f)
            {
                beat = 0f;
                Vector2Int step = KingStep(at);
                from = CellCenter(at);
                to = CellCenter(step);
                at = step;
            }
            float k = Mathf.Clamp01(beat / KingHop), drop = 7f * Mathf.Pow(1f - Mathf.Clamp01(t / 0.35f), 2f);
            Vector2 p = Vector2.Lerp(from, to, k);
            PlacePiece(art, p, drop + 0.7f * Mathf.Sin(k * Mathf.PI));
            // Süresi azalınca yanıp söner
            glow.transform.position = p;
            glow.color = Fade(gold, t > KingTime - 2f && Mathf.FloorToInt(t * 8f) % 2 == 0 ? 0.1f : 0.32f);
            rook -= Time.deltaTime;
            if (rook <= 0f)
            {
                rook = Half ? 1.15f : 1.6f;
                StartCoroutine(Run(Rook(row), null));
                row = !row;
            }
            yield return null;
        }
        Drop(glow);
        Vector2 end = art.transform.position;
        yield return Break(art, end, gold);
        if (!king.Down)
        {
            yield return Open(KingGone);
            yield break;
        }
        ArenaFx.Instance?.Ring(end, gold, 1f, 9f, 0.45f);
        CameraShake.Shake(0.3f, 0.3f);
        Sfx.Play(Sfx.Lib?.piecePlace, 0.8f);
        FillHoles();
        CurrentAttack = "yourturn";
        yield return Open(KingOpen);
    }

    private bool KingMay(Vector2Int c) =>
        c.x > 0 && c.y > 0 && c.x < Board.x - 1 && c.y < Board.y - 1 && !holes.ContainsKey(c) && Vector2.Distance(CellCenter(c), body.position) > 3.4f;

    // Oyuncudan kaçar ama ekranın dışına çıkmaz
    private Vector2Int KingStep(Vector2Int at)
    {
        Vector2Int best = at;
        float score = float.MaxValue;
        for (int x = -1; x <= 1; x++)
            for (int y = -1; y <= 1; y++)
            {
                var c = at + new Vector2Int(x, y);
                if (c == at || !KingMay(c)) continue;
                float s = Mathf.Abs(Vector2.Distance(CellCenter(c), PlayerPos) - 8f) + Random.Range(0f, 2f);
                if (s < score) { score = s; best = c; }
            }
        return best;
    }
}
