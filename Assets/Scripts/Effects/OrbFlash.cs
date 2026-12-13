using UnityEngine;
using UnityEngine.Rendering.Universal;

// Büyük orb toplanınca çıkan kısa ışık patlaması (GDD 13.1): büyüyen, sönen bir daire ve ışık.
public class OrbFlash : MonoBehaviour
{
    [SerializeField] private SpriteRenderer sprite;
    [SerializeField] private Light2D glow;
    [SerializeField] private float duration = 0.25f;
    [SerializeField] private float maxScale = 1.6f;
    [SerializeField] private float lightIntensity = 2.5f;

    private float age;
    private float size;
    private Color color;
    private System.Action<OrbFlash> release;

    public void Play(Vector2 position, Color c, float sizeMultiplier, System.Action<OrbFlash> onDone)
    {
        transform.position = position;
        color = c;
        size = sizeMultiplier;
        release = onDone;
        age = 0f;
        if (glow != null) glow.color = c;
        Refresh();
    }

    private void Update()
    {
        age += Time.deltaTime;
        if (age >= duration)
        {
            release?.Invoke(this);
            return;
        }
        Refresh();
    }

    private void Refresh()
    {
        float k = Mathf.Clamp01(age / duration);
        float e = 1f - (1f - k) * (1f - k);
        transform.localScale = Vector3.one * Mathf.Lerp(0.3f, maxScale, e) * size;
        Color c = Color.Lerp(Color.white, color, k);
        c.a = 1f - k;
        sprite.color = c;
        if (glow != null) glow.intensity = lightIntensity * (1f - k) * size;
    }
}
