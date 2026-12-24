using UnityEngine;
using UnityEngine.Rendering.Universal;

// Sıradaki yeri gösteren hafif ışık ve küçük ok. Hedef görünmüyorsa ok çocuğun yanında yolu gösterir.
// Oyuncu oyalanırsa ikisi de belirginleşir.
public class HomeTarget : MonoBehaviour
{
    [SerializeField] private SpriteRenderer arrow; // sağa bakan ok
    [SerializeField] private Light2D glow;
    [SerializeField] private Transform child;
    [SerializeField] private Camera cam;

    private const float LostTime = 12f, FadeTime = 2f, SoftAlpha = 0.75f, SoftLight = 0.5f, Edge = 0.07f;

    private Vector2 at;
    private float age;
    private bool on, reached;

    // at: hedefin üstü. reached: "E" görünüyor, oka gerek yok
    public void Show(Vector2 to, bool isReached)
    {
        if (!on || (to - at).sqrMagnitude > 0.01f) age = 0f;
        on = true;
        at = to;
        reached = isReached;
    }

    public void Hide() => on = false;

    private void LateUpdate()
    {
        arrow.enabled = on && !reached;
        glow.enabled = on;
        if (!on) return;
        age += Time.deltaTime;
        float strong = Mathf.Clamp01((age - LostTime) / FadeTime), beat = 0.5f + 0.5f * Mathf.Sin(Time.time * (4f + 3f * strong));
        glow.transform.position = at + Vector2.down * 0.6f;
        glow.intensity = Mathf.Lerp(SoftLight, 1.1f, strong) * (0.75f + 0.25f * beat);
        arrow.color = new Color(1f, 1f, 1f, Mathf.Lerp(SoftAlpha, 1f, strong));

        Vector3 v = cam.WorldToViewportPoint(at);
        Vector2 place = at + Vector2.up * (0.3f + (0.12f + 0.12f * strong) * beat);
        float angle = -90f;
        if (v.x < Edge || v.x > 1f - Edge || v.y < Edge || v.y > 1f - Edge)
        {
            Vector2 middle = (Vector2)child.position + Vector2.up * 0.75f, way = at - middle;
            // Dört ana yönden en yakını: piksel ok eğri durmasın
            Vector2 d = Mathf.Abs(way.x) > Mathf.Abs(way.y) ? new Vector2(Mathf.Sign(way.x), 0f) : new Vector2(0f, Mathf.Sign(way.y));
            place = middle + d * (1.3f + 0.12f * beat);
            angle = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg;
        }
        arrow.transform.SetPositionAndRotation(new Vector3(Mathf.Round(place.x * 16f) / 16f, Mathf.Round(place.y * 16f) / 16f, 0f), Quaternion.Euler(0f, 0f, angle));
    }
}
