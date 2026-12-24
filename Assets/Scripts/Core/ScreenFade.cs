using UnityEngine;
using UnityEngine.UI;

// Ekranı bir ışık rengine boğar ya da açar; sahne değişirken sürer (son sahne, HomeFarewell → HomeEnding). Kararma için değil.
public class ScreenFade : MonoBehaviour
{
    private static ScreenFade current;

    private Image image;
    private float target, speed;

    public static void To(Color color, float alpha, float time)
    {
        if (current == null)
        {
            if (alpha <= 0f) return;
            var go = new GameObject("ScreenFade");
            DontDestroyOnLoad(go);
            var canvas = go.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 997; // bozulan yayının (ScreenWave) altında
            current = go.AddComponent<ScreenFade>();
            current.image = Ui.Image(Ui.Stretch(go.transform, "Light"), null, new Color(color.r, color.g, color.b, 0f));
        }
        color.a = current.image.color.a;
        current.image.color = color;
        current.target = alpha;
        current.speed = 1f / Mathf.Max(0.01f, time);
    }

    private void Update()
    {
        if (GamePause.IsPaused) { image.enabled = false; return; } // duraklatma menüsünü örtmesin
        image.enabled = true;
        var c = image.color;
        c.a = Mathf.MoveTowards(c.a, target, speed * Mathf.Min(0.05f, Time.deltaTime));
        image.color = c;
        if (c.a <= 0f && target <= 0f) Destroy(gameObject);
    }
}
