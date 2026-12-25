using UnityEngine;

// Pilotun gezdirdiği ama oyuncunun daha hiç kullanmadığı eşyanın üstünde arada bir küçük bir parıltı (GDD 12).
// İlk kullanışta kaybolur. HomeGuide kurar.
public class HomeSparkle : MonoBehaviour
{
    private const float Every = 2.4f, Shine = 0.7f;
    private static Sprite star;
    private SpriteRenderer sr;
    private Bounds around;
    private System.Func<bool> used;
    private float timer;

    public static void On(Component item, float delay, System.Func<bool> used)
    {
        var at = item.GetComponent<SpriteRenderer>();
        if (at == null) return;
        var g = new GameObject("Glint").AddComponent<HomeSparkle>();
        g.transform.SetParent(item.transform, true);
        g.sr = g.gameObject.AddComponent<SpriteRenderer>();
        g.sr.sprite = Star();
        g.sr.sharedMaterial = at.sharedMaterial;
        g.sr.sortingOrder = 588;
        g.sr.enabled = false;
        g.around = at.bounds;
        g.used = used;
        g.timer = -delay;
    }

    // Dört uçlu 7x7 yıldız
    private static Sprite Star()
    {
        if (star != null) return star;
        var t = new Texture2D(7, 7, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point };
        for (int x = 0; x < 7; x++)
            for (int y = 0; y < 7; y++)
            {
                int dx = Mathf.Abs(x - 3), dy = Mathf.Abs(y - 3);
                float a = dx == 0 && dy == 0 ? 1f : dx == 0 || dy == 0 ? 1f - 0.25f * (dx + dy - 1) : dx == 1 && dy == 1 ? 0.35f : 0f;
                t.SetPixel(x, y, new Color(1f, 0.96f, 0.8f, a));
            }
        t.Apply();
        return star = Sprite.Create(t, new Rect(0, 0, 7, 7), new Vector2(0.5f, 0.5f), 16f);
    }

    private void Update()
    {
        if (used()) { Destroy(gameObject); return; }
        float before = timer;
        timer += Time.deltaTime;
        if (before < 0f && timer >= 0f || timer >= Every)
        {
            timer = 0f;
            Vector2 p = new Vector2(Random.Range(0.2f, 0.8f), Random.Range(0.35f, 0.85f)) * (Vector2)around.size + (Vector2)around.min;
            transform.position = new Vector3(Mathf.Round(p.x * 16f) / 16f, Mathf.Round(p.y * 16f) / 16f, 0f);
        }
        sr.enabled = timer >= 0f && timer < Shine && !HomeGuide.Busy;
        sr.color = new Color(1f, 1f, 1f, Mathf.Sin(Mathf.Clamp01(timer / Shine) * Mathf.PI) * 0.85f);
    }
}

