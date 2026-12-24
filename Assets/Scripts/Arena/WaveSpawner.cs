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
    [SerializeField] private MiniBoss miniBossPrefab; // ara boss (GDD 9.4)
    private MiniBoss miniBoss;
    // Sahnedeki ara boss (HUD can barı ve adı için). Yoksa null.
    public MiniBoss MiniBoss => miniBoss != null && miniBoss.IsAlive ? miniBoss : null;

    [Header("Raund (GDD 9.2)")]
    [SerializeField] private int baseCount = 10;         // 1. raundun düşman sayısı (GDD 0.28: ilk dalgalar daha zor)
    [SerializeField] private int countPerRound = 3;      // her raundda bu kadar fazla
    [SerializeField] private float startInterval = 0.9f; // 1. raundda 0,9 sn'de bir düşman
    [SerializeField] private float intervalFactor = 0.92f; // her raundda aralık %8 kısalır
    [SerializeField] private float minInterval = 0.32f; // 0.68: 0,25 → 0,32, 4. dalga sonrası çıkma hızı freni (O5)
    [SerializeField] private int strongerAfterRound = 3;  // bu raunddan sonra güçlenme başlar
    [SerializeField] private float healthPerRound = 0.06f; // 0,10 → 0,06 (GDD 0.45): zorluğun bir kısmı güçlü türlerde
    [SerializeField] private float speedPerRound = 0.02f;
    [SerializeField] private float newTypeShare = 0.15f;  // bir tip ilk raundunda düşmanların bu kadarı
    [SerializeField] private float runnerShare = 0.25f;   // Koşucu en az bu kadar
    [SerializeField] private float riftTime = 1f;
    [SerializeField] private float guardianHealthPerWave = 600f; // Bekçi canı: 600 x dalga (GDD 8.1; 0.67: 300 → 600, iki kat)
    const float MaxSpeedMultiplier = 1.3f; // 0.68: hız çarpanı üst sınırı (O5)
    const int CountSlowdownRound = 15;     // 0.68: 15. raunddan sonra düşman sayısı artışı yarıya iner (O5)
    const int ArcadeCapRound = 20;         // 0.68: Arcade'de 20. raunddan sonra sayı, hız ve aralık sabit (O6)
    const int GuardianSlowdownWave = 5;    // 0.68: 5. dalgadan sonra Bekçi canı artışı yarıya iner (O5)

    [Header("Raund çeşitliliği (GDD 0.43)")]
    [SerializeField] private float featuredWeight = 3f;   // öne çıkan tip diğerlerinden bu kadar sık gelir
    [SerializeField] private float invasionShare = 0.9f;  // 0.67: tip istilasında düşmanların bu kadarı o tip (0,8 → 0,9)
    const float InvasionCountFactor = 1.25f;              // 0.67: tip istilasında düşman sayısı %25 fazla
    const float InvasionEliteBonus = 0.15f, InvasionEarlyElite = 0.10f; // 0.67: tip istilasında güçlü tür +%15 (3. dalga öncesi %10)
    const int MaxColorWardens = 2;                        // 0.67: sahada aynı anda en fazla 2 Renk Kalkancısı
    const float ColorWardenWeightFactor = 0.5f;           // 0.67: Renk Kalkancısı ağırlığı yarıya indirildi
    [SerializeField] private float raidNormalShare = 0.35f; // Bekçi baskınında normal düşman sayısı
    [SerializeField] private float raidHealthShare = 0.35f; // baskın Bekçisinin canı, tek Bekçi'ye göre
    [SerializeField] private float openFieldInterval = 0.7f; // açık alanda düşmanlar daha sık çıkar

    [Header("Yer")]
    [SerializeField] private Vector2 arenaHalfSize = new Vector2(32f, 20f); // iç alanın yarısı
    [SerializeField] private Vector2 viewHalfSize = new Vector2(15f, 8.4375f); // ekranda görünen alanın yarısı (480x270)
    [SerializeField] private float offscreenMin = 4f;      // ekran kenarından en az bu kadar dışarıda (kamera kayması dahil)
    [SerializeField] private float offscreenMax = 6f;      // en fazla bu kadar dışarıda
    [SerializeField] private float hiddenMargin = 3.5f;    // nokta, ekranın bu kadar dışında değilse "görünür" sayılır
    [SerializeField] private Vector2 riftDistance = new Vector2(7f, 12f); // yarık oyuncudan bu aralıkta açılır
    [SerializeField] private float minPlayerDistance = 6f;
    [SerializeField] private int maxEnemies = 40;          // aynı anda en fazla

    public static WaveSpawner Instance { get; private set; }

    // 0.69: Uzatma. Koşunun 40. dakikasından sonra her dakika sertleşir; iyi oyuncu da 5-10 dakikada düşsün.
    // m = 40'ı geçen dakika. Kullanıcı iki kez fazla buldu, ilk hâlin dörtte birine indi. 60. dakikada (tavan): can x2, hız +%15, çıkış 1,6 kat sık, güçlü tür +%15, aynı anda +10 düşman, raund +%50.
    const float OvertimeStartSec = 40f * 60f;
    // 0.69: kullanıcı kararı: 60. dakikada (20 dk uzatma) artış durur; iyi oyuncu istediği kadar oynayabilsin
    const float OvertimeMaxMinutes = 20f;
    public static float OvertimeMinutes => RunTracker.Current == null ? 0f
        : Mathf.Clamp((RunTracker.Current.Elapsed - OvertimeStartSec) / 60f, 0f, OvertimeMaxMinutes);
    static float OvertimeHealth => 1f + 0.05f * OvertimeMinutes;
    static float OvertimeSpeed => Mathf.Min(1.15f, 1f + 0.0075f * OvertimeMinutes);
    static float OvertimeInterval => 1f / (1f + 0.03f * OvertimeMinutes);
    static float OvertimeElite => Mathf.Min(0.15f, 0.01f * OvertimeMinutes);
    int MaxEnemiesNow => maxEnemies + Mathf.Min(10, Mathf.RoundToInt(0.5f * OvertimeMinutes));

    // Sahnedeki Bekçi (HUD can barı için): yaşayan ilk Bekçi (baskında birden fazla). Yoksa null.
    public Enemy Guardian
    {
        get
        {
            // 0.69: birden fazla Bekçi varsa en son vurulanı göster (hiç vurulmadıysa ilki)
            Enemy best = null;
            foreach (var g in guardians)
                if (g != null && g.IsAlive && g.IsGuardian && (best == null || g.HitTime > best.HitTime)) best = g;
            return best;
        }
    }

    private ObjectPool<Enemy>[] pools;
    private ObjectPool<Enemy> minionPool;
    private readonly List<Enemy> guardians = new List<Enemy>();
    // Raund ağırlıkları: öne çıkan ve hiç gelmeyen tipler (GDD 0.43)
    private readonly List<int> featured = new List<int>();
    private readonly List<int> excluded = new List<int>();
    private readonly List<int> lastFeatured = new List<int>();
    private readonly List<int> mixBuf = new List<int>();
    private SpecialRound special;
    private int invasionType = -1;
    // Tek renk raundu: bütün düşmanlar bu renkte (GDD 0.57)
    public EnemyColor MonoColor { get; private set; }
    public void PickMonoColor() => MonoColor = AnyColor();
    // Renk görevinde her düşman kasetin renginde (GDD 12.0)
    private static EnemyColor AnyColor() => GameState.Instance.Mission >= 0 ? (EnemyColor)GameState.Instance.Mission : EnemyColorExtensions.Random();
    // Kuşatma raundu: düşmanlar 3 büyük grup hâlinde, oyuncunun çevresinde halka gibi çıkar (GDD 0.57)
    const int SiegeGroups = 3; const float SiegeNext = 14f;
    private int siegeGroupSize;
    private float siegeTimer;
    private int guardiansPending; // Bekçi baskınında henüz çıkmamış Bekçiler
    private Coroutine raid;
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
    private int pendingColorWardens; // 0.67: yarığı açık Renk Kalkancısı sayısı (üst sınır hesabı için)
    private Camera cam;
    private int wallMask;

    // Raundun kalan düşmanı: çıkacaklar + yarıktakiler + yaşayanlar (küçük koşucular ve Bekçi dahil)
    public int Remaining => toSpawn + pending + ActiveCount() + GuardianPending + guardiansPending;

    // Bekçi henüz çıkmadıysa raund bitmez
    public int GuardianPending { get; set; } // RoundManager'ın çıkaracağı, henüz çıkmamış Bekçi sayısı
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
        wallMask = LayerMask.GetMask("Wall", "Pit"); // düşman çukurda çıkmaz (GDD 9.1)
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
        e.Spawn(position, color, player, minionPool.Release, false, healthMultiplier * OvertimeHealth, speedMultiplier * OvertimeSpeed); // 0.69: uzatma
        return e;
    }

    // Dalganın son raundunda Bekçi çıkar (GDD 8.1): açık tiplerden birinin büyük hâli.
    public bool SpawnGuardian(int wave) => SpawnGuardian(wave, 1f, null);
    public bool SpawnGuardian(int wave, float healthScale) => SpawnGuardian(wave, healthScale, null);

    // healthScale: Bekçi baskınında daha az can. avoid: baskında aynı tip tekrar gelmesin (mümkünse)
    // Ara boss (GDD 9.4): dalganın renginde, Bekçi canının 2 katı. Bir Bekçinin yerine çıkar.
    // fromPending: RoundManager'ın beklettiği Bekçi sayısından düşer (dalga sonu); baskında Raid kendi sayar.
    public bool SpawnMiniBoss(int wave, float healthScale, bool fromPending)
    {
        if (miniBossPrefab == null || player == null) return false;
        if (!TryPickHiddenPoint(out Vector2 point) && !TryPickRiftPoint(out point)) return false;
        if (fromPending) GuardianPending = Mathf.Max(0, GuardianPending - 1);
        EnemyColor color = ArenaLayout.Instance != null ? ArenaLayout.Instance.WallColor : AnyColor();
        miniBoss = Instantiate(miniBossPrefab);
        miniBoss.Spawn(point, color, player, e => { if (e != null) Destroy(e.gameObject); }, true, 1f, speedMultiplier,
            GuardianHealthForWave(wave) * healthScale * MiniBossHealth * OvertimeHealth); // 0.69: uzatma // 0.68: 5. dalga sonrası yarı artış (O5)
        RoundManager.Current?.AnnounceMiniBoss(miniBoss);
        return true;
    }
    const float MiniBossHealth = 1f; // 0.67: Bekçi canı iki katına çıktı; üst kademenin canı aynı kaldı (600 x dalga)

    // 0.68: 5. dalgadan sonra Bekçi canı dalga başına yarı hızda artar (ör. 6. dalga: 600x5 + 300) (O5)
    private float GuardianHealthForWave(int wave)
        => wave <= GuardianSlowdownWave
            ? guardianHealthPerWave * wave
            : guardianHealthPerWave * (GuardianSlowdownWave + 0.5f * (wave - GuardianSlowdownWave));

    private bool SpawnGuardian(int wave, float healthScale, List<int> avoid)
    {
        var options = new List<int>();
        for (int i = 0; i < enemies.Length; i++)
            if (enemies[i].canBeGuardian && enemies[i].firstRound <= round) options.Add(i);
        if (avoid != null && options.Count > avoid.Count) options.RemoveAll(avoid.Contains);
        if (options.Count == 0 || player == null) return false;
        if (!TryPickHiddenPoint(out Vector2 point) && !TryPickRiftPoint(out point)) return false;

        int type = options[Random.Range(0, options.Count)];
        avoid?.Add(type);
        var pool = pools[type];
        if (avoid == null) GuardianPending = Mathf.Max(0, GuardianPending - 1);
        Enemy g = pool.Get();
        g.Spawn(point, AnyColor(), player, pool.Release, true, 1f, speedMultiplier, GuardianHealthForWave(wave) * healthScale * OvertimeHealth); // 0.68: 5. dalga sonrası yarı artış (O5); 0.69: uzatma
        guardians.Add(g);
        return true;
    }

    // RoundManager çağırır: raundun düşman sayısını, hızını ve gücünü ayarlar.
    // special: özel raund (GDD 0.43). invasion: tip istilasında o tipin sırası (PickInvasionType).
    public void BeginRound(int number, SpecialRound specialRound = SpecialRound.None, int invasion = -1)
    {
        round = number;
        special = specialRound;
        invasionType = specialRound == SpecialRound.Invasion ? invasion : -1;
        guardians.Clear();
        if (raid != null) { StopCoroutine(raid); raid = null; }
        guardiansPending = 0;

        // 0.68: Arcade'de 20. raunddan sonra sayı, hız ve aralık sabit; sadece can artar (O6)
        bool arcade = RunTracker.Current != null && RunTracker.Current.Arcade;
        int cappedRound = arcade ? Mathf.Min(number, ArcadeCapRound) : number;
        // 0.68: 15. raunddan sonra düşman sayısı artışı yarıya iner (countPerRound 3 → 1,5, yuvarlanır) (O5)
        int count = cappedRound <= CountSlowdownRound
            ? baseCount + countPerRound * (cappedRound - 1)
            : baseCount + countPerRound * (CountSlowdownRound - 1) + Mathf.RoundToInt(countPerRound * 0.5f * (cappedRound - CountSlowdownRound));
        var rule = RoundManager.Current != null ? RoundManager.Current.Rule : WaveRule.None;
        if (rule == WaveRule.Crowded) count = Mathf.RoundToInt(count * RoundManager.CrowdedCount);
        if (special == SpecialRound.GuardianRaid) count = Mathf.Max(3, Mathf.RoundToInt(count * raidNormalShare));
        if (special == SpecialRound.Invasion) count = Mathf.RoundToInt(count * InvasionCountFactor); // 0.67: tip istilasında %25 fazla düşman
        count = Mathf.RoundToInt(count * (1f + 0.025f * OvertimeMinutes)); // 0.69: uzatmada raund başına %2,5/dk fazla düşman
        RoundTotal = toSpawn = count;
        interval = Mathf.Max(minInterval, startInterval * Mathf.Pow(intervalFactor, cappedRound - 1));
        if (special == SpecialRound.OpenField) interval *= openFieldInterval;
        int steps = Mathf.Max(0, number - strongerAfterRound);
        int speedSteps = Mathf.Max(0, cappedRound - strongerAfterRound);
        healthMultiplier = 1f + healthPerRound * steps;
        speedMultiplier = 1f + speedPerRound * speedSteps;
        if (rule == WaveRule.Crowded) healthMultiplier *= RoundManager.CrowdedHealth;
        if (rule == WaveRule.Fast) speedMultiplier *= RoundManager.FastSpeed;
        speedMultiplier = Mathf.Min(speedMultiplier, MaxSpeedMultiplier); // 0.68: hız çarpanı üst sınırı 1,3 (O5)
        spawnTimer = 0.5f; // raund başında kısa bir nefes
        PickRoundMix();
        if (special == SpecialRound.OpenField) spawnSides.Clear(); // açık alan: her yönden aynı anda
        else PickSpawnSides();
        if (special == SpecialRound.GuardianRaid) raid = StartCoroutine(Raid(RoundManager.WaveOf(number)));
        if (special == SpecialRound.Siege)
        {
            siegeGroupSize = Mathf.CeilToInt(count / (float)SiegeGroups);
            siegeTimer = 1.5f;
        }
    }

    // Kuşatma: grup ölünce (ya da 14 sn sonra) sıradaki grup, ekranın hemen dışında oyuncuyu çevreleyen halkada çıkar
    private void SiegeUpdate()
    {
        siegeTimer -= Time.deltaTime;
        if (ActiveCount() + pending <= 3) siegeTimer = Mathf.Min(siegeTimer, 1.2f);
        if (siegeTimer > 0f) return;
        siegeTimer = SiegeNext;
        int n = Mathf.Min(toSpawn, siegeGroupSize, MaxEnemiesNow - ActiveCount() - pending);
        if (n <= 0) return;
        Vector2 center = player.position;
        Vector2 radius = viewHalfSize + new Vector2(1.5f, 1.5f);
        float off = Random.Range(0f, 360f);
        Sfx.Play(Sfx.Lib?.dashWarning, 0.7f);
        for (int i = 0; i < n; i++)
        {
            float a = (off + i * 360f / n + Random.Range(-6f, 6f)) * Mathf.Deg2Rad;
            Vector2 dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            Vector2 p = ClampToArena(center + new Vector2(dir.x * radius.x, dir.y * radius.y));
            // Duvardaysa oyuncuya doğru kaydır
            for (int k = 0; k < 8 && Physics2D.OverlapCircle(p, 0.5f, wallMask) != null; k++)
                p = Vector2.MoveTowards(p, center, 1f);
            if (Physics2D.OverlapCircle(p, 0.5f, wallMask) != null) continue;
            toSpawn--;
            int type = PickType();
            if (IsVisible(p, CameraCenter())) StartCoroutine(SpawnFromRift(type, p, RoundColor(), RollElite()));
            else SpawnNow(type, p, RoundColor(), false, RollElite());
        }
    }

    private EnemyColor RoundColor() => special == SpecialRound.Mono ? MonoColor : AnyColor();

    // Bekçi baskını (0.67, iki kademe): 2. dalga 4, 3. dalga 6, 4. dalga 6 Bekçi + 1 üst kademe, 5. dalga ve sonrası 8 + 2.
    // Bekçiler 2 sn sonra başlayıp 1,5 sn arayla, farklı tiplerden; üst kademeler Bekçilerden sonra, sahada aynı anda bir tane
    // (ikincisi birincisi ölünce gelir). Çukurlu düzende bir Bekçi eksik ve üst kademe yok.
    private IEnumerator Raid(int wave)
    {
        int wardens = wave <= 2 ? 4 : wave <= 4 ? 6 : 8;
        int champions = wave < 4 ? 0 : wave == 4 ? 1 : 2;
        if (ArenaLayout.Instance != null && ArenaLayout.Instance.HasPits)
        {
            wardens = Mathf.Max(2, wardens - 1);
            champions = 0;
        }
        if (champions > 0 && RoundManager.Current != null && !RoundManager.Current.ClaimRaidChampions()) champions = 0;
        guardiansPending = wardens + champions;
        var used = new List<int>();
        yield return new WaitForSeconds(2f);
        while (wardens > 0)
        {
            if (SpawnGuardian(wave, raidHealthShare, used))
            {
                wardens--;
                guardiansPending--;
                yield return new WaitForSeconds(1.5f);
            }
            else yield return null;
        }
        while (champions > 0)
        {
            if (MiniBoss == null && SpawnMiniBoss(wave, 1f, false))
            {
                champions--;
                guardiansPending--;
                yield return new WaitForSeconds(1.5f);
            }
            else yield return null;
        }
        raid = null;
    }

    // Tip istilası için açık tiplerden biri (Koşucu dahil, Renk Kalkancısı hariç). Yoksa -1.
    public int PickInvasionType(int forRound)
    {
        mixBuf.Clear();
        for (int i = 0; i < enemies.Length; i++)
            if (enemies[i].firstRound < forRound && !IsColorWarden(i)) mixBuf.Add(i); // 0.67: Renk Kalkancısı tip istilasında hiç seçilmez
        return mixBuf.Count > 0 ? mixBuf[Random.Range(0, mixBuf.Count)] : -1;
    }

    // Tipin büyük harfli adı (istila duyurusu)
    public string TypeName(int type)
    {
        if (type < 0 || type >= enemies.Length || enemies[type].prefab == null) return "";
        var (tr, en) = enemies[type].prefab switch
        {
            Runner => ("KOŞUCU", "RUNNER"),
            Shooter => ("NİŞANCI", "SHOOTER"),
            Exploder => ("PATLAYAN", "EXPLODER"),
            Dasher => ("ATILAN", "DASHER"),
            Splitter => ("BÖLÜNEN", "SPLITTER"),
            Swarm => ("SÜRÜ", "SWARM"),
            Shielder => ("KALKANLI", "SHIELDER"),
            Summoner => ("ÇAĞIRAN", "SUMMONER"),
            Chameleon => ("BUKALEMUN", "CHAMELEON"),
            Orbiter => ("YÖRÜNGECİ", "ORBITER"),
            Prism => ("PRİZMA", "PRISM"),
            ColorWarden => ("RENK KALKANCISI", "COLOR WARDEN"),
            Miner => ("MAYINCI", "MINER"),
            Blinker => ("IŞINLANAN", "BLINKER"),
            _ => ("", ""),
        };
        return Loc.T(tr, en);
    }

    // Raundun tip karışımı: açık tiplerden 2-3'ü öne çıkar, tip çoksa 1-2'si hiç gelmez.
    // Koşucu (0) taban: ne öne çıkar ne dışlanır. Art arda iki raund aynı öne çıkan kümeyi seçmez.
    private void PickRoundMix()
    {
        lastFeatured.Clear();
        lastFeatured.AddRange(featured);
        featured.Clear();
        excluded.Clear();
        mixBuf.Clear();
        for (int i = 1; i < enemies.Length; i++) if (enemies[i].firstRound < round) mixBuf.Add(i);
        if (mixBuf.Count == 0) return;
        int nf = Mathf.Min(mixBuf.Count, Random.Range(2, 4));
        for (int attempt = 0; attempt < 8; attempt++)
        {
            for (int i = mixBuf.Count - 1; i > 0; i--) { int j = Random.Range(0, i + 1); (mixBuf[i], mixBuf[j]) = (mixBuf[j], mixBuf[i]); }
            if (mixBuf.Count <= nf || !SameSet(mixBuf, nf, lastFeatured)) break;
        }
        for (int i = 0; i < nf; i++) featured.Add(mixBuf[i]);
        int rest = mixBuf.Count - nf;
        if (rest > 3)
        {
            int ne = Random.Range(1, 3);
            for (int i = 0; i < ne; i++) excluded.Add(mixBuf[nf + i]);
        }
    }

    private static bool SameSet(List<int> list, int n, List<int> other)
    {
        if (other.Count != n) return false;
        for (int i = 0; i < n; i++) if (!other.Contains(list[i])) return false;
        return true;
    }

    // Tur bitince (kaçış ya da ölüm) yeni düşman çıkmaz.
    public void Stop()
    {
        toSpawn = 0;
        guardiansPending = 0;
        if (raid != null) { StopCoroutine(raid); raid = null; }
    }

    private void Update()
    {
        if (player == null || toSpawn <= 0) return;
        if (special == SpecialRound.Siege) { SiegeUpdate(); return; }

        spawnTimer -= Time.deltaTime;
        if (spawnTimer > 0f) return;

        spawnTimer = interval * OvertimeInterval; // 0.69: uzatmada düşmanlar daha sık çıkar
        if (ActiveCount() + pending >= MaxEnemiesNow) return;

        sideTimer -= interval;
        if (sideTimer <= 0f && special != SpecialRound.OpenField) PickSpawnSides();

        int type = PickType();
        EnemyColor color = RoundColor();
        if (TryPickHiddenPoint(out Vector2 point))
        {
            // Grup (Sürü): aynı yerde 6-8 tane, hepsi raundun sayısından düşer.
            // Diğer tipler 2-3'lük paketler hâlinde çıkar, aradaki süre paket kadar uzar (toplam hız aynı)
            int group = Mathf.Min(toSpawn, Random.Range(enemies[type].groupMin, enemies[type].groupMax + 1));
            if (enemies[type].groupMax <= 1)
            {
                group = Mathf.Min(toSpawn, Random.Range(2, 4));
                spawnTimer = interval * group * OvertimeInterval;
            }
            for (int i = 0; i < Mathf.Max(1, group); i++)
            {
                toSpawn--;
                // Paket üyeleri birbirinden en az ~1,3 birim uzakta, 2,5 birimlik alana dağılır (dip dibe çıkmasınlar)
                Vector2 p = i == 0 ? point : ClampToArena(point + Random.insideUnitCircle.normalized * Random.Range(1.3f, 2.5f));
                if (i > 0 && Physics2D.OverlapCircle(p, 0.5f, wallMask) != null) p = point;
                int t = i == 0 || enemies[type].groupMax > 1 ? type : PickType(); // paket karışık tiplerden olabilir
                // Güçlü tür: grupta (Sürü) sadece ilki lider olabilir, paketlerde her biri ayrı zar atar
                bool elite = (enemies[type].groupMax <= 1 || i == 0) && RollElite();
                SpawnNow(t, p, color, false, elite);     // kimse görmüyor: hemen çıkar
            }
        }
        else if (TryPickRiftPoint(out point))
        {
            toSpawn--;
            StartCoroutine(SpawnFromRift(type, point, color, RollElite())); // ekranda: yarıktan çıkar
        }
    }

    private int ActiveCount()
    {
        int n = 0;
        foreach (var p in pools) n += p.CountActive;
        if (minionPool != null) n += minionPool.CountActive;
        if (MiniBoss != null) n++;
        return n;
    }

    // GDD 9.2: bu raundda yeni açılan tipler düşmanların %15'i, Koşucu en az %25, kalanı açık tipler arasında
    // ağırlıklı: öne çıkanlar 3 kat, dışlananlar hiç (0.43). Tip istilasında düşmanların %80'i o tip.
    private int PickType()
    {
        if (invasionType >= 0 && Random.value < invasionShare) return invasionType;
        oldTypes.Clear();
        newTypes.Clear();
        for (int i = 0; i < enemies.Length; i++)
        {
            if (ColorWardenFull(i)) continue; // 0.67: sahada 2 Renk Kalkancısı varsa başka tip seçilir
            if (enemies[i].firstRound == round) newTypes.Add(i);
            else if (enemies[i].firstRound < round) oldTypes.Add(i);
        }
        if (oldTypes.Count == 0) return newTypes.Count > 0 ? newTypes[Random.Range(0, newTypes.Count)] : 0;

        float r = Random.value;
        if (newTypes.Count > 0 && r < newTypeShare) return newTypes[Random.Range(0, newTypes.Count)];
        if (r < newTypeShare + runnerShare) return 0;
        float total = 0f;
        foreach (int t in oldTypes) total += TypeWeight(t);
        if (total <= 0f) return 0;
        float pick = Random.value * total;
        foreach (int t in oldTypes)
        {
            float w = TypeWeight(t);
            if (w > 0f && pick < w) return t; // dışlanan tip (ağırlık 0) hiç seçilmez
            pick -= w;
        }
        return oldTypes[oldTypes.Count - 1];
    }

    private bool IsColorWarden(int t) => t >= 0 && t < enemies.Length && enemies[t].prefab is ColorWarden;
    private bool ColorWardenFull(int t) => IsColorWarden(t) && pools[t].CountActive + pendingColorWardens >= MaxColorWardens;

    private float TypeWeight(int t)
    {
        float w = excluded.Contains(t) ? 0f : featured.Contains(t) ? featuredWeight : 1f;
        if (IsColorWarden(t)) w *= ColorWardenWeightFactor; // 0.67: Renk Kalkancısı ağırlığı yarıya indirildi
        return w;
    }

    private void SpawnNow(int type, Vector2 point, EnemyColor color, bool emerge, bool elite = false)
    {
        var pool = pools[type];
        Enemy enemy = pool.Get();
        enemy.Spawn(point, color, player, pool.Release, emerge, healthMultiplier * OvertimeHealth, speedMultiplier * OvertimeSpeed, 0f, elite); // 0.69: uzatma
    }

    // Güçlü tür oranı (GDD 0.44): 3. dalgada %5, her dalga +%5, en fazla %25. Arcade'de de aynı.
    public static float EliteChance(int wave) => wave < 3 ? 0f : Mathf.Min(0.25f, 0.05f * (wave - 2)); // 0.68: üst sınır %30 → %25 (O5)
    private bool RollElite()
    {
        int wave = RoundManager.WaveOf(round);
        float chance = EliteChance(wave) * (RoundManager.Current != null && RoundManager.Current.Rule == WaveRule.Elite ? RoundManager.EliteFactor : 1f);
        if (special == SpecialRound.Invasion)
            chance = wave < 3 ? InvasionEarlyElite : chance + InvasionEliteBonus; // 0.67: tip istilasında güçlü tür +%15 (3. dalga öncesi %10)
        return Random.value < chance + OvertimeElite; // 0.69: uzatma
    }

    // Pilotun alıştırması (ArenaGuide): ekranda, yarıktan çıkan yavaş düşman
    public void SpawnLesson(int type, EnemyColor color, float speed)
    {
        speedMultiplier = speed; // BeginRound yeniden ayarlar
        if (TryPickRiftPoint(out Vector2 point)) StartCoroutine(SpawnFromRift(type, point, color, false));
    }

    private IEnumerator SpawnFromRift(int type, Vector2 point, EnemyColor color, bool elite)
    {
        pending++;
        bool warden = IsColorWarden(type);
        if (warden) pendingColorWardens++; // 0.67: yarıktaki Renk Kalkancısı da üst sınıra dahil
        var rift = Instantiate(riftPrefab, point, Quaternion.identity);
        rift.Play(color.ToColor(), riftTime);

        yield return new WaitForSeconds(riftTime);

        Destroy(rift.gameObject);
        pending--;
        if (warden) pendingColorWardens--;
        SpawnNow(type, point, color, true, elite);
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

    public Vector2 ClampToArena(Vector2 p)
    {
        // Duvarın içine girmesin diye bir birim içeriden. Daralan arenada sınırın içinde (GDD 0.43)
        Vector2 half = ArenaShrink.Active ? Vector2.Min(arenaHalfSize, ArenaShrink.Half) : arenaHalfSize;
        float maxX = half.x - 1f, maxY = half.y - 1f;
        return new Vector2(Mathf.Clamp(p.x, -maxX, maxX), Mathf.Clamp(p.y, -maxY, maxY));
    }
}
