using UnityEngine;
using UnityEngine.UI;

// Boss patlarken ekranı beyaza boğan parlama (GDD 11.2).
public class EndScreen : MonoBehaviour
{
    private Image flash;
    private float flashTimer;

    private void Start() => flash = Ui.Image(Ui.Stretch(transform, "Flash"), null, new Color(1f, 1f, 1f, 0f));

    // Yavaşça söner
    public void Flash() => flashTimer = 1f;

    private void Update()
    {
        if (flashTimer <= 0f) return;
        flashTimer -= Time.unscaledDeltaTime;
        flash.color = new Color(1f, 1f, 1f, Mathf.Clamp01(flashTimer));
    }
}
