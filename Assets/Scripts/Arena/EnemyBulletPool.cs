using UnityEngine;
using UnityEngine.Pool;

// Arenadaki bütün düşman mermilerinin ortak havuzu.
// Düşman prefab'ları sahnedeki nesnelere bağlanamadığı için Instance üzerinden ulaşılır.
public class EnemyBulletPool : MonoBehaviour
{
    [SerializeField] private Bullet bulletPrefab;

    public static EnemyBulletPool Instance { get; private set; }

    private ObjectPool<Bullet> pool;

    private void Awake()
    {
        Instance = this;
        pool = new ObjectPool<Bullet>(
            createFunc: () => Instantiate(bulletPrefab),
            actionOnGet: b => b.gameObject.SetActive(true),
            actionOnRelease: b => b.gameObject.SetActive(false),
            actionOnDestroy: b => { if (b != null) Destroy(b.gameObject); },
            collectionCheck: true, defaultCapacity: 32, maxSize: 256);
    }

    private void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }

    public Bullet Fire(Vector2 position, Vector2 direction, float speed, float damage, Color color)
    {
        Bullet b = pool.Get();
        b.GetComponent<SpriteRenderer>().color = color;
        b.Launch(position, direction, speed, damage, pool.Release);
        return b;
    }
}
