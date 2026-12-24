using System.Collections.Generic;
using UnityEngine;

// Pilotun gövdesi (GDD 1.1): kareleri, eşyaların etrafından dolaşan yürüyüşü ve odalar arası geçişi.
// Ne yapacağını HomeGuide söyler. Çarpışması yoktur, çocuğun yolunu kapatmaz.
[RequireComponent(typeof(SpriteRenderer))]
public class GuideWalker : MonoBehaviour
{
    // HomePilot.aseprite kare sırası (pilot.py): kaç kare
    public const int Idle = 0, Talk = 6, SideIdle = 10, SideWalk = 12, FrontWalk = 18, BackWalk = 22, Point = 26, Jump = 30, Lie = 36;

    [SerializeField] private Sprite[] frames;
    [SerializeField] private float speed = 6.4f;
    [SerializeField] private int fixedOrder; // arenada sabit çizim sırası; evde 0: yere göre

    private const float WalkStep = 0.42f, Cell = 0.5f, Body = 0.28f;

    private readonly List<Vector2> path = new List<Vector2>();
    private Vector2 goal = new Vector2(float.NaN, 0f);
    private SpriteRenderer sr;
    private int wallMask, walls;
    private float walked;
    private bool waiting; // çocuk çok geride kaldı

    public int Room { get; private set; }
    public bool Moving { get; private set; }
    public SpriteRenderer Renderer => sr;
    public Vector2 Position => transform.position;

    private void Awake()
    {
        sr = GetComponent<SpriteRenderer>();
        wallMask = LayerMask.GetMask("Wall", "Pit");
    }

    public void PlaceAt(int room, Vector2 at)
    {
        Room = room;
        Stop();
        transform.position = at;
        Sort();
    }

    public void Show(int frame, bool flip = false)
    {
        sr.sprite = frames[frame];
        sr.flipX = flip;
        Sort();
    }

    // Ayakta durur: nefes alır, arada göz kırpar, konuşurken ağzı oynar
    public void Stand(int mouth, bool pointing = false, bool flip = false)
    {
        if (pointing) { Show(Point + 1 + mouth, flip); return; }
        float t = Time.time % 4.4f;
        Show(mouth > 0 ? (mouth == 1 ? Talk + 1 : Talk + 2) : t > 4.2f ? Idle + 4 : (int)(t / 0.55f) % 2);
    }

    private void Sort() => sr.sortingOrder = fixedOrder > 0 ? fixedOrder : HomeRoom.Order(transform.position.y);

    public void Stop()
    {
        path.Clear();
        goal = new Vector2(float.NaN, 0f);
        Moving = false;
        walked = 0f;
    }

    // Bir adım atar; vardıysa true
    public bool WalkTo(Vector2 target)
    {
        if (goal != target)
        {
            goal = target;
            FindPath(target);
        }
        while (path.Count > 0 && ((Vector2)transform.position - path[0]).sqrMagnitude < 0.0004f) path.RemoveAt(0);
        Moving = path.Count > 0;
        if (!Moving) { walked = 0f; return true; }
        Vector2 from = transform.position, to = Vector2.MoveTowards(from, path[0], speed * Time.deltaTime), d = path[0] - from;
        walked += (to - from).magnitude;
        transform.position = to;
        int step = (int)(walked / WalkStep);
        if (Mathf.Abs(d.x) >= Mathf.Abs(d.y) * 0.9f) Show(SideWalk + step % 6, d.x < 0f);
        else Show((d.y > 0f ? BackWalk : FrontWalk) + step % 4);
        return false;
    }

    // Çocuğu verilen odadaki yere götürür: önden yürür, çok geride kalırsa bekler, kapıda onu bekler.
    // Yerindeyse ve çocuk da aynı odadaysa true.
    public bool LeadTo(int room, Vector2 spot, Transform child, int mouth)
    {
        var house = HomeHouse.Current;
        if (house.Room != Room) // çocuk öbür odaya geçti: ekran karanlıkken yanında belirir
        {
            PlaceAt(house.Room, Beside(child.position));
            Stand(0);
            return false;
        }
        if (house.Passing) return false;
        Vector2 target = spot;
        if (room != Room) target = Beside(house.DoorFront(Room, room));
        float gap = Vector2.Distance(child.position, Position);
        bool ahead = Vector2.Distance(child.position, target) > Vector2.Distance(Position, target);
        waiting = gap > (waiting ? 4.5f : 6.5f) && ahead && Vector2.Distance(Position, target) > 0.1f;
        if (waiting)
        {
            Moving = false;
            Stand(mouth);
            return false;
        }
        if (!WalkTo(target)) return false;
        Stand(mouth);
        return room == Room;
    }

    // Verilen yerin yanında boş bir nokta
    private Vector2 Beside(Vector2 at)
    {
        foreach (float x in new[] { 1.7f, -1.7f, 1f, -1f })
        {
            Vector2 p = at + new Vector2(x, 0f);
            if (Free(p) && !Physics2D.CircleCast(at, 0.2f, p - at, Mathf.Abs(x), wallMask)) return p;
        }
        return at;
    }

    private bool Free(Vector2 p) => Physics2D.OverlapCircle(p, Body, wallMask) == null;
    private bool Clear(Vector2 a, Vector2 b) => !Physics2D.CircleCast(a, Body - 0.02f, b - a, Vector2.Distance(a, b), wallMask);

    // Izgarada en kısa yol, sonra gereksiz köşeleri atılır. Yol yoksa düz gider.
    private void FindPath(Vector2 target)
    {
        path.Clear();
        Vector2 start = transform.position;
        if (Clear(start, target)) { path.Add(target); return; }
        var house = HomeHouse.Current;
        // Evde bütün oda, arenada iki nokta ile çevresi aranır
        Vector2 half = house != null ? house.HalfSize(Room) : new Vector2(Mathf.Abs(target.x - start.x), Mathf.Abs(target.y - start.y)) * 0.5f + Vector2.one * 6f;
        Vector2 origin = (house != null ? house.Center(Room) : (start + target) * 0.5f) - half;
        int w = Mathf.CeilToInt(half.x * 2f / Cell), h = Mathf.CeilToInt(half.y * 2f / Cell);
        Vector2 At(int i) => origin + new Vector2((i % w + 0.5f) * Cell, (i / w + 0.5f) * Cell);
        var free = new bool[w * h];
        int a = -1, b = -1;
        for (int i = 0; i < free.Length; i++)
        {
            Vector2 p = At(i);
            free[i] = Free(p);
            if (!free[i]) continue;
            if (a < 0 || (p - start).sqrMagnitude < (At(a) - start).sqrMagnitude) a = i;
            if (b < 0 || (p - target).sqrMagnitude < (At(b) - target).sqrMagnitude) b = i;
        }
        if (a < 0) { path.Add(target); return; }
        var from = new int[w * h];
        for (int i = 0; i < from.Length; i++) from[i] = -1;
        var queue = new Queue<int>();
        from[b] = b; // hedeften geriye doğru: yol baştan sona okunur
        queue.Enqueue(b);
        while (queue.Count > 0 && from[a] < 0)
        {
            int i = queue.Dequeue(), x = i % w, y = i / w;
            for (int k = 0; k < 4; k++)
            {
                int nx = x + (k == 0 ? 1 : k == 1 ? -1 : 0), ny = y + (k == 2 ? 1 : k == 3 ? -1 : 0), n = ny * w + nx;
                if (nx < 0 || ny < 0 || nx >= w || ny >= h || !free[n] || from[n] >= 0) continue;
                from[n] = i;
                queue.Enqueue(n);
            }
        }
        if (from[a] < 0) { path.Add(target); return; }
        var points = new List<Vector2> { start };
        for (int i = a; ; i = from[i]) { points.Add(At(i)); if (i == b) break; }
        points.Add(target);
        for (int i = 0; i < points.Count - 1;)
        {
            int j = points.Count - 1;
            while (j > i + 1 && !Clear(points[i], points[j])) j--;
            path.Add(points[j]);
            i = j;
        }
    }
}
