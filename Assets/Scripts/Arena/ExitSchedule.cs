using UnityEngine;

// Çıkış kapısının nerede açılacağı (GDD 9.5). Dalga bitince RoundManager açtırır:
// oyuncudan 6-10 birim uzakta, engelsiz bir yerde, dalga arası boyunca açık.
public class ExitSchedule : MonoBehaviour
{
    [SerializeField] private ExitPortal portal;
    [SerializeField] private RunTracker tracker;
    [SerializeField] private Transform player;
    [SerializeField] private Vector2 distance = new Vector2(6f, 10f);
    [SerializeField] private Vector2 arenaHalfSize = new Vector2(32f, 20f);

    public bool IsOpen => portal.IsOpen;

    private int wallMask;

    private void Awake()
    {
        wallMask = LayerMask.GetMask("Wall", "Pit");
        portal.gameObject.SetActive(false);
    }

    // Uygun yer bulunamazsa false: RoundManager bir sonraki karede yeniden dener.
    public bool TryOpen(float duration)
    {
        if (tracker.Ended || portal.IsOpen || !TryPickPoint(out Vector2 point)) return false;
        portal.Open(point, duration, player, tracker);
        Sfx.Play(Sfx.Lib?.exitOpen);
        return true;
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
