using UnityEngine;

// Arenada ara ara açılan çıkış kapısı (GDD 9.3). Oyuncu üstüne gelince içine çekilir,
// tur biter ve bütün orb'lar korunur. Açılıp kapanmayı ExitSchedule yönetir.
public class ExitPortal : MonoBehaviour
{
    // Açık kapı (ekran kenarı oku ve HUD yazısı için). Kapalıyken null.
    public static ExitPortal Current { get; private set; }

    [SerializeField] private Transform visual;      // dönen halka
    [SerializeField] private ParticleSystem gather; // ortaya toplanan parçacıklar
    [SerializeField] private float enterRadius = 0.9f;
    [SerializeField] private float spinSpeed = 120f;
    [SerializeField] private float growTime = 0.3f;

    public float TimeLeft { get; private set; }
    public bool IsOpen => gameObject.activeSelf;

    private Transform player;
    private RunTracker tracker;
    private Vector3 visualScale;
    private float age;
    private bool used;

    private void Awake()
    {
        visualScale = visual.localScale;
    }

    private void OnDisable()
    {
        if (Current == this) Current = null;
    }

    public void Open(Vector2 position, float duration, Transform target, RunTracker run)
    {
        transform.position = position;
        TimeLeft = duration;
        player = target;
        tracker = run;
        age = 0f;
        used = false;
        gameObject.SetActive(true);
        Current = this;
        gather.Play();
        Refresh();
    }

    private void Update()
    {
        age += Time.deltaTime;
        visual.Rotate(0, 0, spinSpeed * Time.deltaTime);

        if (used)
        {
            Refresh();
            return;
        }

        TimeLeft -= Time.deltaTime;
        if (TimeLeft <= 0f)
        {
            gameObject.SetActive(false);
            return;
        }
        Refresh();

        if (player != null && player.gameObject.activeInHierarchy
            && Vector2.Distance(player.position, transform.position) <= enterRadius)
        {
            used = true;
            tracker.Escape(this);
        }
    }

    // Açılırken büyür, kapanırken küçülür, son 3 saniyede yanıp söner.
    private void Refresh()
    {
        float open = Mathf.Clamp01(age / growTime);
        float close = used ? 1f : Mathf.Clamp01(TimeLeft / growTime);
        float k = Mathf.Min(open, close);
        k = 1f - (1f - k) * (1f - k);
        float pulse = 1f + 0.06f * Mathf.Sin(age * 6f);
        visual.localScale = visualScale * k * pulse;

        bool blink = !used && TimeLeft < 3f && Mathf.FloorToInt(TimeLeft * 6f) % 2 == 0;
        var sr = visual.GetComponent<SpriteRenderer>();
        Color c = sr.color;
        c.a = blink ? 0.4f : 1f;
        sr.color = c;
    }
}
