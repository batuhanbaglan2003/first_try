using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Pool;

// Bir düşman ölünce, onun renginde ve tipine göre 1 ya da 2 orb düşürür (GDD 10).
// Orb'un değeri dalgayla büyür (GDD 9.3): 1, 3, 10, 25.
public class OrbSpawner : MonoBehaviour
{
    [SerializeField] private Orb orbPrefab;
    [SerializeField] private Transform player;
    [SerializeField] private RunTracker tracker;
    [SerializeField] private float scatterSpeed = 3f;
    [SerializeField] private OrbFlash flashPrefab; // büyük orb toplanınca (GDD 13.1)

    private ObjectPool<Orb> pool;
    private readonly List<Orb> active = new List<Orb>();
    private ObjectPool<OrbFlash> flashes;
    public int OnGround => active.Count;

    private void Awake()
    {
        pool = new ObjectPool<Orb>(
            createFunc: () => Instantiate(orbPrefab),
            actionOnGet: o => { o.gameObject.SetActive(true); active.Add(o); },
            actionOnRelease: o => { o.gameObject.SetActive(false); active.Remove(o); },
            actionOnDestroy: o => { if (o != null) Destroy(o.gameObject); },
            collectionCheck: true, defaultCapacity: 64, maxSize: 512);
        if (flashPrefab != null)
            flashes = new ObjectPool<OrbFlash>(
                createFunc: () => Instantiate(flashPrefab),
                actionOnGet: f => f.gameObject.SetActive(true),
                actionOnRelease: f => f.gameObject.SetActive(false),
                actionOnDestroy: f => { if (f != null) Destroy(f.gameObject); },
                collectionCheck: true, defaultCapacity: 8, maxSize: 32);
    }

    private void OnEnable() => Enemy.Died += OnEnemyDied;
    private void OnDisable() => Enemy.Died -= OnEnemyDied;

    private void OnEnemyDied(Enemy enemy)
    {
        if (tracker.Arcade) return; // arcade'de orb düşmez (GDD 11.3)
        // Bekçi 20 orb saçar (GDD 8.1). Sürü 3 tanede 1 orb düşürür.
        // Bekçi baskınında her Bekçi 8 orb; özel raundda düşmanlar 1,5 kat orb düşürür (GDD 0.43)
        var special = RoundManager.Current != null ? RoundManager.Current.Special : SpecialRound.None;
        // Ara boss 12 orb (GDD 9.4)
        int count = enemy is MiniBoss ? 12 : enemy.IsGuardian ? (special == SpecialRound.GuardianRaid ? 8 : 20)
                  : Random.value <= enemy.Data.orbChance ? enemy.Data.orbCount : 0;
        // Güçlü tür daha çok orb düşürür (GDD 0.44)
        float mult = (special != SpecialRound.None ? RoundManager.SpecialOrbBonus : 1f) * (enemy.IsElite ? enemy.Data.eliteOrbs : 1f)
                   * ColorStreak.Multiplier(enemy.ColorType) // renk serisi (GDD 0.49)
                   * (RoundManager.Current != null && RoundManager.Current.Rule == WaveRule.Fast ? RoundManager.FastOrbBonus : 1f); // hızlı dalga (0.58)
        if (!enemy.IsGuardian && count > 0 && mult != 1f)
        {
            float extra = count * mult;
            count = Mathf.FloorToInt(extra) + (Random.value < extra - Mathf.Floor(extra) ? 1 : 0);
        }
        int value = RoundManager.Current != null ? RoundManager.Current.OrbValue : 1;
        for (int i = 0; i < count; i++)
        {
            Vector2 scatter = count > 1 ? Random.insideUnitCircle.normalized * scatterSpeed * (enemy.IsGuardian ? 2f : 1f) : Vector2.zero;
            Orb orb = pool.Get();
            orb.Init(enemy.transform.position, scatter, enemy.ColorType, value, player, Collect, pool.Release);
        }
    }

    // Yerdeki bütün orb'lar oyuncuya uçar (GDD 9.2). 0.67: raund arasında artık çağrılmıyor, orb'u oyuncu toplar.
    public void AttractAll()
    {
        foreach (var orb in active) orb.Attract();
    }

    private void Collect(Orb orb)
    {
        tracker.Add(orb.ColorType, orb.Value);
        // Büyük orb'lar ışık patlaması ve daha tok ses çıkarır (GDD 13.1)
        if (orb.Value >= 10)
        {
            Sfx.PlayLow(Sfx.Lib?.orbPickup, 0.6f);
            if (flashes != null)
                flashes.Get().Play(orb.transform.position, orb.ColorType.ToColor(), orb.Value >= 25 ? 1.3f : 1f, flashes.Release);
        }
        else Sfx.Play(Sfx.Lib?.orbPickup, 0.4f);
        pool.Release(orb);
    }
}
