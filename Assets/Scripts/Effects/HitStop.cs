using UnityEngine;

// Vuruş hissi için çok kısa duraklama (GDD 13.1). Düşman ölünce ve oyuncu hasar alınca çağrılır.
// Duraklatma menüsüyle çakışmasın: menü açıksa hiçbir şey yapmaz, menü açılırsa zamanı geri açmaz.
public class HitStop : MonoBehaviour
{
    const float MinGap = 0.15f; // arka arkaya ölümlerde en fazla bu sıklıkla durur

    private static HitStop instance;
    private float timer;
    private float lastStop = -1f;

    public static void Freeze(float duration, bool ignoreGap = false)
    {
        if (GamePause.IsPaused || duration <= 0f) return;
        if (instance == null) instance = new GameObject("HitStop").AddComponent<HitStop>();

        float now = Time.unscaledTime;
        if (!ignoreGap && now - instance.lastStop < MinGap) return;
        instance.lastStop = now;
        instance.timer = Mathf.Max(instance.timer, duration);
        Time.timeScale = 0f;
    }

    private void Update()
    {
        if (timer <= 0f) return;
        timer -= Time.unscaledDeltaTime;
        if (timer <= 0f && !GamePause.IsPaused) Time.timeScale = 1f;
    }

    // Duraklama sırasında sahne değişirse zaman durmuş kalmasın.
    private void OnDestroy()
    {
        if (instance == this) instance = null;
        if (timer > 0f && !GamePause.IsPaused) Time.timeScale = 1f;
    }
}
