using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Pool;

// Oyuncunun çevresinde, ekranın dışında düşman çıkarır (GDD 9.2).
// Ekran dışında yer yoksa (oyuncu köşede) düşman ekranda, yerde açılan bir yarıktan çıkar.
// Her düşman tipi kendi başlangıç saniyesinden sonra çıkmaya başlar.
public class WaveSpawner : MonoBehaviour
{
    [System.Serializable]
    public class SpawnEntry
    {
        public Enemy prefab;
        public float startTime; // turun kaçıncı saniyesinde eklenir
    }

    [SerializeField] private SpawnEntry[] enemies;
    [SerializeField] private SpawnRift riftPrefab; // ekranda çıkan düşmanın yarığı
    [SerializeField] private Transform player;

    [Header("Zamanlama")]
    [SerializeField] private float startInterval = 1.5f;  // 1,5 sn'de bir düşman
    [SerializeField] private float rampEvery = 30f;       // her 30 sn'de
    [SerializeField] private float rampFactor = 1.2f;     // çıkma hızı %20 artar
    [SerializeField] private float riftTime = 1f;

    [Header("Yer")]
    [SerializeField] private Vector2 arenaHalfSize = new Vector2(32f, 20f); // iç alanın yarısı
    [SerializeField] private Vector2 viewHalfSize = new Vector2(15f, 8.4375f); // ekranda görünen alanın yarısı
    [SerializeField] private float offscreenMin = 4f;      // ekran kenarından en az bu kadar dışarıda (kamera kayması dahil)
    [SerializeField] private float offscreenMax = 6f;      // en fazla bu kadar dışarıda
    [SerializeField] private float hiddenMargin = 3.5f;    // nokta, ekranın bu kadar dışında değilse "görünür" sayılır
    [SerializeField] private Vector2 riftDistance = new Vector2(7f, 12f); // yarık oyuncudan bu aralıkta açılır
    [SerializeField] private float minPlayerDistance = 6f;
    [SerializeField] private int maxEnemies = 60;

    [Header("Test (sadece Editor'de)")]
    [Tooltip("Dalga bu saniyeden başlar. Build'de her zaman 0'dan başlar.")]
    [SerializeField] private float editorStartTime = 0f;

    private ObjectPool<Enemy>[] pools;
    private readonly List<int> unlocked = new List<int>();
    private float elapsed;
    private float spawnTimer;
    private int pending; // yarığı açık ama henüz çıkmamış düşmanlar
    private Camera cam;
    private int wallMask;

    private void Awake()
    {
#if UNITY_EDITOR
        elapsed = editorStartTime;
#endif
        cam = Camera.main;
        wallMask = LayerMask.GetMask("Wall");
        pools = new ObjectPool<Enemy>[enemies.Length];
        for (int i = 0; i < enemies.Length; i++)
        {
            Enemy prefab = enemies[i].prefab;
            pools[i] = new ObjectPool<Enemy>(
                createFunc: () => Instantiate(prefab),
                actionOnGet: e => e.gameObject.SetActive(true),
                actionOnRelease: e => e.gameObject.SetActive(false),
                actionOnDestroy: e => { if (e != null) Destroy(e.gameObject); },
                collectionCheck: true, defaultCapacity: 16, maxSize: 128);
        }
    }

    private void Update()
    {
        if (player == null) return;

        elapsed += Time.deltaTime;
        spawnTimer -= Time.deltaTime;
        if (spawnTimer > 0f) return;

        spawnTimer = CurrentInterval();
        if (ActiveCount() + pending >= maxEnemies || !TryPickType(out int type)) return;

        EnemyColor color = EnemyColorExtensions.Random();
        if (TryPickHiddenPoint(out Vector2 point))
            SpawnNow(type, point, color, false);            // kimse görmüyor: hemen çıkar
        else if (TryPickRiftPoint(out point))
            StartCoroutine(SpawnFromRift(type, point, color)); // ekranda: yarıktan çıkar
    }

    private int ActiveCount()
    {
        int n = 0;
        foreach (var p in pools) n += p.CountActive;
        return n;
    }

    // Başlangıç saniyesi geçmiş tipler arasından eşit olasılıkla seçer.
    private bool TryPickType(out int type)
    {
        unlocked.Clear();
        for (int i = 0; i < enemies.Length; i++)
            if (elapsed >= enemies[i].startTime) unlocked.Add(i);

        type = unlocked.Count > 0 ? unlocked[Random.Range(0, unlocked.Count)] : -1;
        return type >= 0;
    }

    private float CurrentInterval()
    {
        int steps = Mathf.FloorToInt(elapsed / rampEvery);
        return startInterval / Mathf.Pow(rampFactor, steps);
    }

    private void SpawnNow(int type, Vector2 point, EnemyColor color, bool emerge)
    {
        var pool = pools[type];
        Enemy enemy = pool.Get();
        enemy.Spawn(point, color, player, pool.Release, emerge);
    }

    private IEnumerator SpawnFromRift(int type, Vector2 point, EnemyColor color)
    {
        pending++;
        var rift = Instantiate(riftPrefab, point, Quaternion.identity);
        rift.Play(color.ToColor(), riftTime);

        yield return new WaitForSeconds(riftTime);

        Destroy(rift.gameObject);
        pending--;
        SpawnNow(type, point, color, true);
    }

    // Ekranın dışında kalan, arenanın içinde, engelde olmayan, oyuncudan uzak bir nokta arar.
    private bool TryPickHiddenPoint(out Vector2 point)
    {
        Vector2 center = CameraCenter();
        for (int i = 0; i < 30; i++)
        {
            point = ClampToArena(center + RandomOffscreenOffset());
            if (IsVisible(point, center)) continue;          // duvara dayanıp ekrana çekildiyse olmaz
            if (Vector2.Distance(point, player.position) < minPlayerDistance) continue;
            if (Physics2D.OverlapCircle(point, 0.6f, wallMask) != null) continue;
            return true;
        }
        point = default;
        return false;
    }

    // Ekran dışında yer yoksa: oyuncudan biraz uzakta, engelde olmayan bir nokta (yarık açılır)
    private bool TryPickRiftPoint(out Vector2 point)
    {
        for (int i = 0; i < 30; i++)
        {
            point = ClampToArena((Vector2)player.position + Random.insideUnitCircle.normalized * Random.Range(riftDistance.x, riftDistance.y));
            if (Vector2.Distance(point, player.position) < minPlayerDistance) continue;
            if (Physics2D.OverlapCircle(point, 0.6f, wallMask) != null) continue;
            return true;
        }
        point = default;
        return false;
    }

    private Vector2 CameraCenter() => cam != null ? (Vector2)cam.transform.position : (Vector2)player.position;

    private bool IsVisible(Vector2 point, Vector2 center)
    {
        Vector2 d = point - center;
        return Mathf.Abs(d.x) < viewHalfSize.x + hiddenMargin && Mathf.Abs(d.y) < viewHalfSize.y + hiddenMargin;
    }

    private Vector2 RandomOffscreenOffset()
    {
        float m = Random.Range(offscreenMin, offscreenMax);
        float hx = viewHalfSize.x + m, hy = viewHalfSize.y + m;
        // Kenarlar uzunluklarıyla orantılı seçilir: uzun kenardan daha sık çıkar
        if (Random.value < hx / (hx + hy))
            return new Vector2(Random.Range(-hx, hx), Random.value < 0.5f ? hy : -hy);   // üst / alt
        return new Vector2(Random.value < 0.5f ? hx : -hx, Random.Range(-hy, hy));       // sağ / sol
    }

    private Vector2 ClampToArena(Vector2 p)
    {
        // Duvarın içine girmesin diye bir birim içeriden
        float maxX = arenaHalfSize.x - 1f, maxY = arenaHalfSize.y - 1f;
        return new Vector2(Mathf.Clamp(p.x, -maxX, maxX), Mathf.Clamp(p.y, -maxY, maxY));
    }
}
