using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Tilemaps;

// Düşmanların duvara takılmaması için yol haritası (GDD 9.1).
// Duvar tilemap'inin her hücresine oyuncuya olan yol uzunluğunu yazar (Dijkstra, 8 yön, köşe kesmeden).
// Duvara bitişik hücreler biraz pahalıdır: düşmanlar köşeleri sıyırmadan, biraz açıktan döner.
// Harita 0,25 sn'de bir ya da oyuncu başka hücreye geçince yenilenir; arena düzeni değişse de kendini toparlar.
public static class FlowField
{
    const float RebuildEvery = 0.25f;
    const float WallSideCost = 1.5f;
    static readonly Vector2Int[] Dirs =
    {
        new Vector2Int(1, 0), new Vector2Int(-1, 0), new Vector2Int(0, 1), new Vector2Int(0, -1),
        new Vector2Int(1, 1), new Vector2Int(1, -1), new Vector2Int(-1, 1), new Vector2Int(-1, -1),
    };

    static Tilemap walls;
    public static readonly HashSet<Vector2Int> ExtraBlocked = new HashSet<Vector2Int>();
    static BoundsInt bounds;
    static bool[] blocked;
    static bool[] nearWall;
    static float[] dist;
    static Vector2Int targetCell = new Vector2Int(int.MinValue, 0);
    static float builtAt = -1f;
    static int builtFrame = -1;

    // pos'tan oyuncuya giden yolun yönü (yoksa sıfır)
    public static Vector2 Direction(Vector2 pos, Vector2 target)
    {
        if (!Ensure(target)) return Vector2.zero;
        Vector2Int c = Cell(pos);
        int i = Index(c);
        if (i < 0) return Vector2.zero;

        float best = dist[i];
        Vector2Int bestCell = c;
        foreach (var d in Dirs)
        {
            Vector2Int n = c + d;
            int j = Index(n);
            if (j < 0 || blocked[j]) continue;
            if (d.x != 0 && d.y != 0 && (IsBlocked(c + new Vector2Int(d.x, 0)) || IsBlocked(c + new Vector2Int(0, d.y)))) continue;
            if (dist[j] < best) { best = dist[j]; bestCell = n; }
        }
        if (bestCell == c) return Vector2.zero;
        Vector2 to = (Vector2)walls.GetCellCenterWorld((Vector3Int)bestCell) - pos;
        return to.sqrMagnitude > 0.0001f ? to.normalized : Vector2.zero;
    }

    static bool Ensure(Vector2 target)
    {
        if (walls == null)
        {
            walls = null;
            int wallLayer = LayerMask.NameToLayer("Wall");
            foreach (var t in Object.FindObjectsByType<Tilemap>(FindObjectsSortMode.None))
                if (t.gameObject.layer == wallLayer) { walls = t; break; }
            if (walls == null) return false;
            builtAt = -1f;
        }
        if (builtFrame == Time.frameCount) return dist != null;
        Vector2Int tc = Cell(target);
        if (dist == null || tc != targetCell || Time.time - builtAt > RebuildEvery)
        {
            Build(tc);
            builtFrame = Time.frameCount;
        }
        return dist != null;
    }

    static Vector2Int Cell(Vector2 p) => (Vector2Int)walls.WorldToCell(p);

    static int Index(Vector2Int c)
    {
        int x = c.x - bounds.xMin, y = c.y - bounds.yMin;
        if (x < 0 || y < 0 || x >= bounds.size.x || y >= bounds.size.y) return -1;
        return y * bounds.size.x + x;
    }

    static bool IsBlocked(Vector2Int c)
    {
        int i = Index(c);
        return i < 0 || blocked[i];
    }

    static readonly List<(float d, int i)> heap = new List<(float, int)>();

    static void Build(Vector2Int target)
    {
        walls.CompressBounds();
        bounds = walls.cellBounds;
        int n = bounds.size.x * bounds.size.y;
        if (blocked == null || blocked.Length != n)
        {
            blocked = new bool[n];
            nearWall = new bool[n];
            dist = new float[n];
        }
        TileBase[] tiles = walls.GetTilesBlock(bounds);
        for (int i = 0; i < n; i++) blocked[i] = tiles[i] != null;
        // Harita parçalarının engelleri (renk bariyeri): yön bulmada duvar sayılır
        foreach (var c in ExtraBlocked)
        {
            int i = Index(c);
            if (i >= 0) blocked[i] = true;
        }
        // Çukurlar da geçilmez (GDD 9.1)
        var pitMap = ArenaLayout.Instance != null ? ArenaLayout.Instance.PitMap : null;
        if (pitMap != null)
        {
            TileBase[] pt = pitMap.GetTilesBlock(bounds);
            for (int i = 0; i < n && i < pt.Length; i++) if (pt[i] != null) blocked[i] = true;
        }
        for (int y = 0; y < bounds.size.y; y++)
            for (int x = 0; x < bounds.size.x; x++)
            {
                int i = y * bounds.size.x + x;
                bool near = false;
                if (!blocked[i])
                    foreach (var d in Dirs)
                        if (IsBlocked(new Vector2Int(bounds.xMin + x + d.x, bounds.yMin + y + d.y))) { near = true; break; }
                nearWall[i] = near;
                dist[i] = float.MaxValue;
            }

        targetCell = target;
        builtAt = Time.time;
        int start = Index(target);
        if (start < 0 || blocked[start]) return;

        heap.Clear();
        dist[start] = 0f;
        Push(0f, start);
        while (heap.Count > 0)
        {
            var (d0, i0) = Pop();
            if (d0 > dist[i0]) continue;
            Vector2Int c = new Vector2Int(i0 % bounds.size.x + bounds.xMin, i0 / bounds.size.x + bounds.yMin);
            foreach (var d in Dirs)
            {
                Vector2Int nc = c + d;
                int j = Index(nc);
                if (j < 0 || blocked[j]) continue;
                bool diag = d.x != 0 && d.y != 0;
                if (diag && (IsBlocked(c + new Vector2Int(d.x, 0)) || IsBlocked(c + new Vector2Int(0, d.y)))) continue;
                float nd = d0 + (diag ? 1.414f : 1f) + (nearWall[j] ? WallSideCost : 0f);
                if (nd < dist[j]) { dist[j] = nd; Push(nd, j); }
            }
        }
    }

    // Küçük ikili yığın (öncelik kuyruğu)
    static void Push(float d, int i)
    {
        heap.Add((d, i));
        int k = heap.Count - 1;
        while (k > 0)
        {
            int p = (k - 1) / 2;
            if (heap[p].d <= heap[k].d) break;
            (heap[p], heap[k]) = (heap[k], heap[p]);
            k = p;
        }
    }

    static (float, int) Pop()
    {
        var top = heap[0];
        int last = heap.Count - 1;
        heap[0] = heap[last];
        heap.RemoveAt(last);
        int k = 0;
        while (true)
        {
            int l = 2 * k + 1, r = l + 1, m = k;
            if (l < heap.Count && heap[l].d < heap[m].d) m = l;
            if (r < heap.Count && heap[r].d < heap[m].d) m = r;
            if (m == k) break;
            (heap[m], heap[k]) = (heap[k], heap[m]);
            k = m;
        }
        return top;
    }
}
