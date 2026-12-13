using System.Collections;
using UnityEngine;
using UnityEngine.Pool;

// Arenanın kenarlarından düşman çıkarır (GDD 9.2).
// Prototipte sadece Koşucu var. Diğer tipler 3. aşamada eklenecek.
public class WaveSpawner : MonoBehaviour
{
    [SerializeField] private Enemy runnerPrefab;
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

    private ObjectPool<Enemy> pool;
    private float elapsed;
    private float spawnTimer;
    private int pending; // işareti görünen ama henüz çıkmamış düşmanlar

    private void Awake()
    {
        pool = new ObjectPool<Enemy>(
            createFunc: () => Instantiate(runnerPrefab),
            actionOnGet: e => e.gameObject.SetActive(true),
            actionOnRelease: e => e.gameObject.SetActive(false),
            actionOnDestroy: e => { if (e != null) Destroy(e.gameObject); },
            collectionCheck: true, defaultCapacity: 32, maxSize: 128);
    }

    private void Update()
    {
        if (player == null) return;

        elapsed += Time.deltaTime;
        spawnTimer -= Time.deltaTime;
        if (spawnTimer > 0f) return;

        spawnTimer = CurrentInterval();
        if (pool.CountActive + pending < maxEnemies && TryPickSpawnPoint(out Vector2 point))
            StartCoroutine(SpawnWithMarker(point, EnemyColorExtensions.Random()));
    }

    private float CurrentInterval()
    {
        int steps = Mathf.FloorToInt(elapsed / rampEvery);
        return startInterval / Mathf.Pow(rampFactor, steps);
    }

    private IEnumerator SpawnWithMarker(Vector2 point, EnemyColor color)
    {
        pending++;
        var marker = Instantiate(markerPrefab, point, Quaternion.identity);
        Color c = color.ToColor();
        c.a = 0.5f;
        marker.color = c;

        yield return new WaitForSeconds(markerTime);

        Destroy(marker.gameObject);
        pending--;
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
