using System.Collections;
using UnityEngine;

// Arenadaki ortak efektler: patlama, çizgi (şimşek, atılma uyarısı), yer işareti (ışınlanma) ve düşman mayını.
// Düşman prefab'ları sahnedeki nesnelere bağlanamadığı için Instance üzerinden ulaşılır.
public class ArenaFx : MonoBehaviour
{
    [SerializeField] private SpriteRenderer explosionPrefab; // kısa süre görünen daire
    [SerializeField] private ParticleSystem particlesPrefab;
    [SerializeField] private Sprite squareSprite;
    [SerializeField] private Sprite ringSprite;
    [SerializeField] private Sprite circleSprite;
    [SerializeField] private Sprite auraSprite; // geniş ince halka (Renk Kalkancısı)
    [SerializeField] private Sprite mineSprite; // düşman mayını 8x8, boşsa küçültülmüş daire

    public static ArenaFx Instance { get; private set; }

    private Material material;
    private int playerMask;

    private void Awake()
    {
        Instance = this;
        material = explosionPrefab != null ? explosionPrefab.sharedMaterial : null;
        playerMask = LayerMask.GetMask("Player");
        Enemy.RingSprite = ringSprite;
        Enemy.RingMaterial = material;
        Enemy.AuraSprite = auraSprite;
    }

    private void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }

    // Patlama görüntüsü ve sesi (hasar vermez)
    public void Explosion(Vector2 center, float radius, Color color, float shake = 0.2f)
    {
        if (explosionPrefab != null)
        {
            var fx = Instantiate(explosionPrefab, center, Quaternion.identity);
            fx.transform.localScale = Vector3.one * radius * 2f;
            Color c = color;
            c.a = 0.85f; // çizimli patlama karelerinin içi zaten seyrek
            fx.color = c;
            Destroy(fx.gameObject, 0.15f);
        }
        if (particlesPrefab != null)
        {
            var ps = Instantiate(particlesPrefab, center, Quaternion.identity);
            var main = ps.main;
            main.startColor = color;
            ps.Play();
        }
        Sfx.Play(Sfx.Lib?.explosion, 0.6f);
        if (shake > 0f) CameraShake.Shake(0.2f, shake);
    }

    // İki nokta arası ince çizgi. Sahibi yönetir (Destroy ya da yeniden konumlama).
    public SpriteRenderer MakeLine(Color color, float width, int order = 8)
    {
        var go = new GameObject("Line");
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = squareSprite;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = order;
        sr.color = color;
        go.transform.localScale = new Vector3(0f, width, 1f);
        return sr;
    }

    public static void PlaceLine(SpriteRenderer line, Vector2 from, Vector2 to, float width)
    {
        Vector2 d = to - from;
        line.transform.position = (from + to) / 2f;
        line.transform.rotation = Quaternion.Euler(0, 0, Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg);
        line.transform.localScale = new Vector3(d.magnitude, width, 1f);
    }

    // Kısa süre görünen çizgi (Şimşek sıçraması)
    public void Flash(Vector2 from, Vector2 to, Color color, float width = 0.12f, float duration = 0.08f)
    {
        var line = MakeLine(color, width, 12);
        PlaceLine(line, from, to, width);
        Destroy(line.gameObject, duration);
    }

    // Buz Tüfeği: yerde buz birikintisi. Üstündeki düşmanlar yavaşlar, son yarım saniyede söner.
    public void IcePatch(Vector2 position, float radius, float duration, float slowFactor)
    {
        StartCoroutine(IcePatchRoutine(position, radius, duration, slowFactor));
    }

    private IEnumerator IcePatchRoutine(Vector2 position, float radius, float duration, float slowFactor)
    {
        var go = new GameObject("IcePatch");
        go.transform.position = position;
        go.transform.localScale = Vector3.one * radius * 2f;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = circleSprite;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = 1; // düşmanların altında
        var edge = new GameObject("Edge").AddComponent<SpriteRenderer>();
        edge.transform.SetParent(go.transform, false);
        edge.sprite = ringSprite;
        if (material != null) edge.sharedMaterial = material;
        edge.sortingOrder = 1;
        Color ice = new Color(0.6f, 0.85f, 1f);
        int mask = LayerMask.GetMask("Enemy");
        float tick = 0f;
        for (float t = 0f; t < duration; t += Time.deltaTime)
        {
            float appear = Mathf.Clamp01(t / 0.1f), fade = Mathf.Clamp01((duration - t) / 0.5f);
            go.transform.localScale = Vector3.one * radius * 2f * Mathf.Lerp(0.6f, 1f, appear);
            sr.color = new Color(ice.r, ice.g, ice.b, 0.28f * fade);
            edge.color = new Color(ice.r, ice.g, ice.b, 0.7f * fade);
            tick -= Time.deltaTime;
            if (tick <= 0f)
            {
                tick = 0.1f;
                foreach (var hit in Physics2D.OverlapCircleAll(position, radius, mask))
                    if (hit.TryGetComponent(out Enemy e)) e.ApplySlow(slowFactor, 0.25f);
            }
            yield return null;
        }
        Destroy(go);
    }

    // Yerde yanıp sönen halka (Işınlanan'ın varacağı yer)
    public void Mark(Vector2 position, Color color, float duration, float size = 1.2f)
    {
        StartCoroutine(MarkRoutine(position, color, duration, size));
    }

    private IEnumerator MarkRoutine(Vector2 position, Color color, float duration, float size)
    {
        var go = new GameObject("Mark");
        go.transform.position = position;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = ringSprite;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = 2;
        for (float t = 0f; t < duration; t += Time.deltaTime)
        {
            float k = t / duration;
            go.transform.localScale = Vector3.one * size * Mathf.Lerp(1.4f, 0.8f, k);
            Color c = color;
            c.a = Mathf.FloorToInt(t * 12f) % 2 == 0 ? 0.9f : 0.4f;
            sr.color = c;
            yield return null;
        }
        Destroy(go);
    }

    // Düşman mayını (Mayıncı ve Patlayan Bekçisi): yanıp sönerek uyarır, sonra patlar, oyuncuya vurur.
    public void DropMine(Vector2 position, Color color, float armTime = 2f, float radius = 1.5f, int damage = 1)
    {
        StartCoroutine(MineRoutine(position, color, armTime, radius, damage));
    }

    private IEnumerator MineRoutine(Vector2 position, Color color, float armTime, float radius, int damage)
    {
        var go = new GameObject("EnemyMine");
        go.transform.position = position;
        bool drawn = mineSprite != null;
        go.transform.localScale = Vector3.one * (drawn ? 1f : 0.5f); // 8x8 piksel
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = drawn ? mineSprite : circleSprite;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = 3;

        // Patlama alanı soluk bir halkayla gösterilir (uyarısız hasar yok, GDD 8)
        var area = new GameObject("Area");
        area.transform.SetParent(go.transform, false);
        area.transform.localScale = Vector3.one * radius * 2f / go.transform.localScale.x;
        var asr = area.AddComponent<SpriteRenderer>();
        asr.sprite = ringSprite;
        if (material != null) asr.sharedMaterial = material;
        asr.sortingOrder = 1;
        Color ac = color;
        ac.a = 0.25f;
        asr.color = ac;

        for (float t = 0f; t < armTime; t += Time.deltaTime)
        {
            // Sona doğru hızlanan yanıp sönme
            float rate = Mathf.Lerp(3f, 14f, t / armTime);
            sr.color = Mathf.FloorToInt(t * rate) % 2 == 0 ? color : Color.white;
            yield return null;
        }

        foreach (var hit in Physics2D.OverlapCircleAll(position, radius, playerMask))
            if (hit.TryGetComponent(out PlayerHealth p)) p.TakeDamage(damage, (Vector2)hit.transform.position - position);
        Explosion(position, radius, color, 0.12f);
        Destroy(go);
    }
}
