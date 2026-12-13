using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Pool;

// Arenanın kenarlarından düşman çıkarır (GDD 9.2).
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
    [SerializeField] private SpriteRenderer markerPrefab; // çıkmadan önceki işaret
    [SerializeField] private Transform player;

    [Header("Zamanlama")]
    [SerializeField] private float startInterval = 1.5f;  // 1,5 sn'de bir düşman
    [SerializeField] private float rampEvery = 30f;       // her 30 sn'de
    [SerializeField] private float rampFactor = 1.2f;     // çıkma hızı %20 artar
    [SerializeField] private float markerTime = 0.5f;

    [Header("Yer")]
    [SerializeField] private Vector2 arenaHalfSize = new Vector2(18f, 10f);
    [SerializeField] private float edgeBand = 1.5f;        // kenardan ne kadar içeride çıkabilir
    [SerializeField] private float minPlayerDistance = 6f;
    [SerializeField] private int maxEnemies = 60;

    [Header("Test (sadece Editor'de)")]
    [Tooltip("Dalga bu saniyeden başlar. Build'de her zaman 0'dan başlar.")]
    [SerializeField] private float editorStartTime = 0f;

    private ObjectPool<Enemy>[] pools;
    private readonly List<int> unlocked = new List<int>();
    private float elapsed;
    private float spawnTimer;
    private int pending; // işareti görünen ama henüz çıkmamış düşmanlar

    private void Awake()
    {
#if UNITY_EDITOR
        elapsed = editorStartTime;
#endif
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
        if (ActiveCount() + pending < maxEnemies && TryPickType(out int type) && TryPickSpawnPoint(out Vector2 point))
            StartCoroutine(SpawnWithMarker(type, point, EnemyColorExtensions.Random()));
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

    private IEnumerator SpawnWithMarker(int type, Vector2 point, EnemyColor color)
    {
        pending++;
        var marker = Instantiate(markerPrefab, point, Quaternion.identity);
        Color c = color.ToColor();
        c.a = 0.5f;
        marker.color = c;

        yield return new WaitForSeconds(markerTime);

        Destroy(marker.gameObject);
        pending--;
        var pool = pools[type];
        Enemy enemy = pool.Get();
        enemy.Spawn(point, color, player, pool.Release);
    }

    // Kenar şeridinde, oyuncudan yeterince uzak bir nokta arar.
    private bool TryPickSpawnPoint(out Vector2 point)
    {
        for (int i = 0; i < 20; i++)
        {
            point = RandomEdgePoint();
            if (Vector2.Distance(point, player.position) >= minPlayerDistance) return true;
        }
        point = default;
        return false;
    }

    private Vector2 RandomEdgePoint()
    {
        // Duvarın içine girmesin diye yarım birim içeriden
        float maxX = arenaHalfSize.x - 0.5f, maxY = arenaHalfSize.y - 0.5f;
        float inset = Random.Range(0f, edgeBand);

        switch (Random.Range(0, 4))
        {
            case 0: return new Vector2(Random.Range(-maxX, maxX), maxY - inset);  // üst
            case 1: return new Vector2(Random.Range(-maxX, maxX), -maxY + inset); // alt
            case 2: return new Vector2(-maxX + inset, Random.Range(-maxY, maxY)); // sol
            default: return new Vector2(maxX - inset, Random.Range(-maxY, maxY)); // sağ
        }
    }
}
