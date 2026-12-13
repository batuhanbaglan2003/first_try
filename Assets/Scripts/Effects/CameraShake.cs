using UnityEngine;

// Kısa ekran sarsıntısı (GDD 18, arayüz ve cila). Kameraya takılır.
// Kamera sabit olduğu için başlangıç konumunun etrafında titrer.
public class CameraShake : MonoBehaviour
{
    public static CameraShake Instance { get; private set; }

    private Vector3 origin;
    private float strength;
    private float timer;
    private float duration;

    private void Awake()
    {
        Instance = this;
        origin = transform.localPosition;
    }

    private void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }

    public static void Shake(float amount, float time)
    {
        if (Instance == null) return;
        // Daha güçlü sarsıntı zayıfını ezer, zayıfı güçlüyü kesmez.
        if (amount >= Instance.strength * (Instance.timer / Mathf.Max(Instance.duration, 0.001f)))
        {
            Instance.strength = amount;
            Instance.duration = time;
            Instance.timer = time;
        }
    }

    private void LateUpdate()
    {
        if (timer <= 0f)
        {
            transform.localPosition = origin;
            return;
        }
        timer -= Time.unscaledDeltaTime;
        float k = Mathf.Clamp01(timer / duration);
        Vector2 offset = Random.insideUnitCircle * strength * k;
        transform.localPosition = origin + (Vector3)offset;
    }
}
