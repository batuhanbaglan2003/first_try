using UnityEngine;

// Çıkış kapısının ne zaman ve nerede açılacağı (GDD 9.3):
// 2. dakikada ve sonra her 2 dakikada bir, oyuncudan 8-14 birim uzakta, 15 sn açık.
public class ExitSchedule : MonoBehaviour
{
    [SerializeField] private ExitPortal portal;
    [SerializeField] private RunTracker tracker;
    [SerializeField] private Transform player;
    [SerializeField] private float firstOpen = 120f;
    [SerializeField] private float interval = 120f;
    [SerializeField] private float openTime = 15f;
    [SerializeField] private Vector2 distance = new Vector2(8f, 14f);
    [SerializeField] private Vector2 arenaHalfSize = new Vector2(32f, 20f);

    // Kapı yeni açılınca (HUD duyurusu için).
    public event System.Action Opened;

    private float nextOpen;
    private int wallMask;

    private void Awake()
    {
        nextOpen = firstOpen;
        wallMask = LayerMask.GetMask("Wall");
        portal.gameObject.SetActive(false);
    }

    private void Update()
    {
        if (tracker.Ended || portal.IsOpen || tracker.Elapsed < nextOpen) return;

        // Uygun yer bulunamazsa bir sonraki karede yeniden dener.
        if (!TryPickPoint(out Vector2 point)) return;
        portal.Open(point, openTime, player, tracker);
        nextOpen += interval;
        Sfx.Play(Sfx.Lib?.exitOpen);
        Opened?.Invoke();
    }

    private bool TryPickPoint(out Vector2 point)
    {
        Vector2 origin = player.position;
        Vector2 limit = arenaHalfSize - new Vector2(2f, 2f);
        for (int i = 0; i < 30; i++)
        {
            Vector2 p = origin + Random.insideUnitCircle.normalized * Random.Range(distance.x, distance.y);
            p.x = Mathf.Clamp(p.x, -limit.x, limit.x);
            p.y = Mathf.Clamp(p.y, -limit.y, limit.y);
            if (Vector2.Distance(p, origin) < distance.x - 2f) continue; // köşede kenara sıkışınca çok yaklaşmasın
            if (Physics2D.OverlapCircle(p, 1.2f, wallMask)) continue;
            point = p;
            return true;
        }
        point = default;
        return false;
    }
}
