using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Pool;

// Raundun düşmanlarını çıkarır (GDD 9.2, 9.4). Raundu RoundManager başlatır:
// raund r'de 10 + 3(r-1) düşman, çıkma aralığı her raundda %8 kısalır, 3. raunddan sonra düşmanlar güçlenir.
// Düşmanlar oyuncunun çevresinde, ekranın dışında çıkar. Ekran dışında yer yoksa (oyuncu köşede)
// düşman ekranda, yerde açılan bir yarıktan çıkar. Her tip kendi ilk raundundan sonra çıkmaya başlar.
public class WaveSpawner : MonoBehaviour
{
    [System.Serializable]
    public class SpawnEntry
    {
        public Enemy prefab;
        public int firstRound = 1; // bu raunddan itibaren çıkar
        [Tooltip("1'den büyükse grup halinde çıkar (Sürü: 6-8)")]
        public int groupMin = 1;
        public int groupMax = 1;
        [Tooltip("Dalga sonunda Bekçi olarak çıkabilir (GDD 8.1)")]
        public bool canBeGuardian;
    }

    [SerializeField] private SpawnEntry[] enemies; // ilk eleman Koşucu: her raundda en az %25
    [SerializeField] private Enemy minionPrefab;   // Bölünen ve Çağıran'ın küçük koşucusu
    [SerializeField] private SpawnRift riftPrefab; // ekranda çıkan düşmanın yarığı
    [SerializeField] private Transform player;

    [Header("Raund (GDD 9.2)")]
    [SerializeField] private int baseCount = 10;         // 1. raundun düşman sayısı (GDD 0.28: ilk dalgalar daha zor)
    [SerializeField] private int countPerRound = 3;      // her raundda bu kadar fazla
    [SerializeField] private float startInterval = 0.9f; // 1. raundda 0,9 sn'de bir düşman
    [SerializeField] private float intervalFactor = 0.92f; // her raundda aralık %8 kısalır
    [SerializeField] private float minInterval = 0.25f;
    [SerializeField] private int strongerAfterRound = 3;  // bu raunddan sonra güçlenme başlar
    [SerializeField] private float healthPerRound = 0.10f;
    [SerializeField] private float speedPerRound = 0.02f;
    [SerializeField] private float newTypeShare = 0.15f;  // bir tip ilk raundunda düşmanların bu kadarı
    [SerializeField] private float runnerShare = 0.25f;   // Koşucu en az bu kadar
    [SerializeField] private float riftTime = 1f;
    [SerializeField] private float guardianHealthPerWave = 300f; // Bekçi canı: 300 x dalga (GDD 8.1)

    [Header("Yer")]
    [SerializeField] private Vector2 arenaHalfSize = new Vector2(32f, 20f); // iç alanın yarısı
    [SerializeField] private Vector2 viewHalfSize = new Vector2(10f, 5.625f); // ekranda görünen alanın yarısı (320x180)
    [SerializeField] private float offscreenMin = 4f;      // ekran kenarından en az bu kadar dışarıda (kamera kayması dahil)
    [SerializeField] private float offscreenMax = 6f;      // en fazla bu kadar dışarıda
    [SerializeField] private float hiddenMargin = 3.5f;    // nokta, ekranın bu kadar dışında değilse "görünür" sayılır
    [SerializeField] private Vector2 riftDistance = new Vector2(6f, 9f); // yarık oyuncudan bu aralıkta açılır (ekranda görünsün)
    [SerializeField] private float minPlayerDistance = 6f;
    [SerializeField] private int maxEnemies = 40;          // aynı anda en fazla

    public static WaveSpawner Instance { get; private set; }

    // Sahnedeki Bekçi (HUD can barı için). Yoksa ya da öldüyse null.
    public Enemy Guardian => guardian != null && guardian.IsAlive && guardian.IsGuardian ? guardian : null;

    private ObjectPool<Enemy>[] pools;
    private ObjectPool<Enemy> minionPool;
    private Enemy guardian;
    private readonly List<int> oldTypes = new List<int>();
    private readonly List<int> newTypes = new List<int>();
    private int round;
    private int toSpawn;  // bu raundda daha çıkacak düşman
    private float interval;
    private float healthMultiplier = 1f, speedMultiplier = 1f;
    private float spawnTimer;
    // Bu raundun düşmanları 2-3 yönden küçük gruplar hâlinde gelir (GDD 9.2)
    private readonly List<float> spawnSides = new List<float>();
    private float sideTimer;
    private int pending; // yarığı açık ama henüz çıkmamış düşmanlar
    private Camera cam;
    private int wallMask;

    // Raundun kalan düşmanı: çıkacaklar + yarıktakiler + yaşayanlar (küçük koşucular ve Bekçi dahil)
    public int Remaining => toSpawn + pending + ActiveCount() + (GuardianPending ? 1 : 0);

    // Bekçi henüz çıkmadıysa raund bitmez
    public bool GuardianPending { get; set; }
    public bool RoundCleared => round > 0 && Remaining == 0;
    public int RoundTotal { get; private set; }

    private void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }

    private void Awake()
    {
        Instance = this;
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
        if (minionPrefab != null)
            minionPool = new ObjectPool<Enemy>(
                createFunc: () => Instantiate(minionPrefab),
                actionOnGet: e => e.gameObject.SetActive(true),
                actionOnRelease: e => e.gameObject.SetActive(false),
                actionOnDestroy: e => { if (e != null) Destroy(e.gameObject); },
                collectionCheck: true, defaultCapacity: 16, maxSize: 128);
    }

    // Bölünen ölünce ve Çağıran çağırınca: raundun sayısına eklenmez ama raund onlar da ölünce biter.
    public Enemy SpawnMinion(Vector2 position, EnemyColor color)
    {
        if (minionPool == null || player == null) return null;
        if (Physics2D.OverlapCircle(position, 0.3f, wallMask)) position = ClampToArena(position);
        Enemy e = minionPool.Get();
        e.Spawn(position, color, player, minionPool.Release, false, healthMultiplier, speedMultiplier);
        return e;
    }

    // Dalganın son raundunda Bekçi çıkar (GDD 8.1): açık tiplerden birinin büyük hâli.
    public bool SpawnGuardian(int wave)
    {
        var options = new List<int>();
        for (int i = 0; i < enemies.Length; i++)
            if (enemies[i].canBeGuardian && enemies[i].firstRound <= round) options.Add(i);
        if (options.Count == 0 || player == null) return false;
        if (!TryPickHiddenPoint(out Vector2 point) && !TryPickRiftPoint(out point)) return false;

        int type = options[Random.Range(0, options.Count)];
        var pool = pools[type];
        GuardianPending = false;
        guardian = pool.Get();
        guardian.Spawn(point, EnemyColorExtensions.Random(), player, pool.Release, true, 1f, speedMultiplier, guardianHealthPerWave * wave);
        return true;
    }

    // RoundManager çağırır: raundun düşman sayısını, hızını ve gücünü ayarlar.
    public void BeginRound(int number)
    {
        round = number;
        RoundTotal = toSpawn = baseCount + countPerRound * (number - 1);
        interval = Mathf.Max(minInterval, startInterval * Mathf.Pow(intervalFactor, number - 1));
        int steps = Mathf.Max(0, number - strongerAfterRound);
        healthMultiplier = 1f + healthPerRound * steps;
        speedMultiplier = 1f + speedPerRound * steps;
        spawnTimer = 0.5f; // raund başında kısa bir nefes
        PickSpawnSides();
    }

    // Tur bitince (kaçış ya da ölüm) yeni düşman çıkmaz.
    public void Stop() => toSpawn = 0;

    private void Update()
    {
        if (player == null || toSpawn <= 0) return;

        spawnTimer -= Time.deltaTime;
        if (spawnTimer > 0f) return;

        spawnTimer = interval;
        if (ActiveCount() + pending >= maxEnemies) return;

        sideTimer -= interval;
        if (sideTimer <= 0f) PickSpawnSides();

        int type = PickType();
        EnemyColor color = EnemyColorExtensions.Random();
        if (TryPickHiddenPoint(out Vector2 point))
        {
            // Grup (Sürü): aynı yerde 6-8 tane, hepsi raundun sayısından düşer.
            // Diğer tipler 2-3'lük paketler hâlinde çıkar, aradaki süre paket kadar uzar (toplam hız aynı)
            int group = Mathf.Min(toSpawn, Random.Range(enemies[type].groupMin, enemies[type].groupMax + 1));
            if (enemies[type].groupMax <= 1)
            {
                group = Mathf.Min(toSpawn, Random.Range(2, 4));
                spawnTimer = interval * group;
            }
            for (int i = 0; i < Mathf.Max(1, group); i++)
            {
                toSpawn--;
                // Paket üyeleri birbirinden en az ~1,3 birim uzakta, 2,5 birimlik alana dağılır (dip dibe çıkmasınlar)
                Vector2 p = i == 0 ? point : ClampToArena(point + Random.insideUnitCircle.normalized * Random.Range(1.3f, 2.5f));
                if (i > 0 && Physics2D.OverlapCircle(p, 0.5f, wallMask) != null) p = point;
                int t = i == 0 || enemies[type].groupMax > 1 ? type : PickType(); // paket karışık tiplerden olabilir
                SpawnNow(t, p, color, false);            // kimse görmüyor: hemen çıkar
            }
        }
        else if (TryPickRiftPoint(out point))
        {
            toSpawn--;
            StartCoroutine(SpawnFromRift(type, point, color)); // ekranda: yarıktan çıkar
        }
    }

    private int ActiveCount()
    {
        int n = 0;
        foreach (var p in pools) n += p.CountActive;
        if (minionPool != null) n += minionPool.CountActive;
        return n;
    }

    // GDD 9.2: bu raundda yeni açılan tipler düşmanların %15'i, Koşucu en az %25, kalanı açık tipler arasında eşit.
    private int PickType()
    {
        oldTypes.Clear();
        newTypes.Clear();
        for (int i = 0; i < enemies.Length; i++)
        {
            if (enemies[i].firstRound == round) newTypes.Add(i);
            else if (enemies[i].firstRound < round) oldTypes.Add(i);
        }
        if (oldTypes.Count == 0) return newTypes.Count > 0 ? newTypes[Random.Range(0, newTypes.Count)] : 0;

        float r = Random.value;
        if (newTypes.Count > 0 && r < newTypeShare) return newTypes[Random.Range(0, newTypes.Count)];
        if (r < newTypeShare + runnerShare) return 0;
        return oldTypes[Random.Range(0, oldTypes.Count)];
    }

    private void SpawnNow(int type, Vector2 point, EnemyColor color, bool emerge)
    {
        var pool = pools[type];
        Enemy enemy = pool.Get();
        enemy.Spawn(point, color, player, pool.Release, emerge, healthMultiplier, speedMultiplier);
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

    private void PickSpawnSides()
    {
        spawnSides.Clear();
        int n = Random.Range(2, 4);
        float start = Random.Range(0f, 360f);
        for (int i = 0; i < n; i++) spawnSides.Add(start + i * 360f / n + Random.Range(-30f, 30f));
        sideTimer = Random.Range(6f, 9f); // bir süre sonra yönler değişir
    }

    private Vector2 RandomOffscreenOffset()
    {
        float m0 = Random.Range(offscreenMin, offscreenMax);
        if (spawnSides.Count > 0 && Random.value < 0.85f)
        {
            // Seçili yönlerden biri (±20°): ekran dikdörtgeninin dışına izdüşür
            float a = (spawnSides[Random.Range(0, spawnSides.Count)] + Random.Range(-20f, 20f)) * Mathf.Deg2Rad;
            Vector2 d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            float kx = (viewHalfSize.x + m0) / Mathf.Max(Mathf.Abs(d.x), 0.001f);
            float ky = (viewHalfSize.y + m0) / Mathf.Max(Mathf.Abs(d.y), 0.001f);
            return d * Mathf.Min(kx, ky);
        }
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
