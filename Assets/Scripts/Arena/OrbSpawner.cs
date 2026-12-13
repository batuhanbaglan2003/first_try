using UnityEngine;
using UnityEngine.Pool;

// Bir düşman ölünce, onun renginde ve tipine göre 1 ya da 2 orb düşürür (GDD 10).
public class OrbSpawner : MonoBehaviour
{
    [SerializeField] private Orb orbPrefab;
    [SerializeField] private Transform player;
    [SerializeField] private RunTracker tracker;
    [SerializeField] private float scatterSpeed = 3f;

    private ObjectPool<Orb> pool;

    private void Awake()
    {
        pool = new ObjectPool<Orb>(
            createFunc: () => Instantiate(orbPrefab),
            actionOnGet: o => o.gameObject.SetActive(true),
            actionOnRelease: o => o.gameObject.SetActive(false),
            actionOnDestroy: o => { if (o != null) Destroy(o.gameObject); },
            collectionCheck: true, defaultCapacity: 64, maxSize: 512);
    }

    private void OnEnable() => Enemy.Died += OnEnemyDied;
    private void OnDisable() => Enemy.Died -= OnEnemyDied;

    private void OnEnemyDied(Enemy enemy)
    {
        int count = enemy.Data.orbCount;
        for (int i = 0; i < count; i++)
        {
            Vector2 scatter = count > 1 ? Random.insideUnitCircle.normalized * scatterSpeed : Vector2.zero;
            Orb orb = pool.Get();
            orb.Init(enemy.transform.position, scatter, enemy.ColorType, player, Collect);
        }
    }

    private void Collect(Orb orb)
    {
        tracker.Add(orb.ColorType);
        Sfx.Play(Sfx.Lib?.orbPickup, 0.4f);
        pool.Release(orb);
    }
}
