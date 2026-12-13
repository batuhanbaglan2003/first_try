using UnityEngine;
using UnityEngine.Pool;

// Atılırken oyuncunun arkasında kalan soluk iz (GDD 5). Kısa sürede söner.
public class DashGhost : MonoBehaviour
{
    const float Life = 0.2f;
    const float StartAlpha = 0.5f;

    private static ObjectPool<DashGhost> pool;

    private SpriteRenderer sr;
    private float timer;

    // Kaynağın o anki görüntüsünü kopyalar.
    public static void Spawn(SpriteRenderer source, Vector3 position)
    {
        if (source == null) return;
        if (pool == null)
            pool = new ObjectPool<DashGhost>(Create,
                g => g.gameObject.SetActive(true),
                g => g.gameObject.SetActive(false),
                g => { if (g != null) Destroy(g.gameObject); },
                collectionCheck: false, defaultCapacity: 16, maxSize: 32);

        var ghost = pool.Get();
        ghost.sr.sprite = source.sprite;
        ghost.sr.sharedMaterial = source.sharedMaterial;
        ghost.sr.sortingOrder = source.sortingOrder - 1;
        ghost.transform.SetPositionAndRotation(position, source.transform.rotation);
        ghost.transform.localScale = source.transform.lossyScale;
        ghost.timer = Life;
        ghost.Refresh();
    }

    private static DashGhost Create()
    {
        var go = new GameObject("DashGhost");
        var g = go.AddComponent<DashGhost>();
        g.sr = go.AddComponent<SpriteRenderer>();
        return g;
    }

    // Sahne değişince eski sahnenin izleri yok olur, havuz da sıfırlanır.
    private void OnDestroy()
    {
        if (pool != null) { pool.Clear(); pool = null; }
    }

    private void Update()
    {
        timer -= Time.deltaTime;
        if (timer <= 0f)
        {
            pool.Release(this);
            return;
        }
        Refresh();
    }

    private void Refresh()
    {
        Color c = Ui.White;
        c.a = StartAlpha * timer / Life;
        sr.color = c;
    }
}
