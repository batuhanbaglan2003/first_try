using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

// Bitiş ekranı (GDD 11.2): final boss yenilince ekran beyaz parlar, sonra kararır,
// "Dört Tüp tamamlandı" ve toplam oynama süresi yazar. Bir tuşa basınca odaya dönülür.
public class EndScreen : MonoBehaviour
{
    [SerializeField] private PlayerController player;
    [SerializeField] private WeaponController weapons;

    const float FadeTime = 1.2f;
    const float InputDelay = 2f; // yazılar okunmadan tuşa basılıp geçilmesin

    public static bool IsOpen { get; private set; }

    private Image flash;
    private float flashTimer;
    private CanvasGroup group;
    private TextMeshProUGUI timeText;
    private TextMeshProUGUI backText;
    private float timer;

    private void Start()
    {
        var root = Ui.Stretch(transform, "EndScreen");
        group = root.gameObject.AddComponent<CanvasGroup>();
        Ui.Image(root, null, Color.black, raycast: true);

        Ui.Text(Ui.Rect(root, "Title", new Vector2(0.5f, 0.5f), new Vector2(0, 30), new Vector2(500, 40)),
            Loc.T("Dört Tüp tamamlandı", "Four Tubes complete"), 32, TextAlignmentOptions.Center).fontStyle = FontStyles.Bold;

        // Dört renk şerit: tamamlanan tüpler
        for (int i = 0; i < 4; i++)
        {
            var bar = Ui.Rect(root, "Tube" + i, new Vector2(0.5f, 0.5f), new Vector2(-27 + i * 18, 4), new Vector2(12, 6));
            Ui.Image(bar, null, ((EnemyColor)i).ToColor());
        }

        timeText = Ui.Text(Ui.Rect(root, "Time", new Vector2(0.5f, 0.5f), new Vector2(0, -20), new Vector2(400, 20)),
            "", 16, TextAlignmentOptions.Center);
        backText = Ui.Text(Ui.Rect(root, "Back", new Vector2(0.5f, 0.5f), new Vector2(0, -70), new Vector2(400, 16)),
            Loc.T("Bir tuşa bas: odaya dön", "Press any key: back to room"), 10, TextAlignmentOptions.Center, new Color(0.72f, 0.74f, 0.82f));
        root.gameObject.SetActive(false);

        // Beyaz parlama kararan ekranın üstünde ayrı bir katman
        var flashRt = Ui.Stretch(transform, "Flash");
        flash = Ui.Image(flashRt, null, new Color(1f, 1f, 1f, 0f));
    }

    private void OnDestroy() => IsOpen = false;

    // Boss patlarken ekranı beyaza boğar, yavaşça söner
    public void Flash() => flashTimer = 1f;

    public void Open()
    {
        IsOpen = true;
        timer = 0f;
        group.alpha = 0f;
        group.gameObject.SetActive(true);
        if (player != null) player.enabled = false;
        if (weapons != null) weapons.enabled = false;
        timeText.text = Loc.T("Toplam oynama süresi: ", "Total play time: ") + FormatTime(GameState.Instance.Data.playTime);
        backText.enabled = false;
    }

    // "1 sa 05 dk" ya da "42 dk 10 sn"
    public static string FormatTime(float seconds)
    {
        int s = Mathf.FloorToInt(seconds);
        int h = s / 3600, m = s / 60 % 60;
        return h > 0 ? (Loc.En ? $"{h} h {m:00} min" : $"{h} sa {m:00} dk") : (Loc.En ? $"{m} min {s % 60:00} s" : $"{m} dk {s % 60:00} sn");
    }

    private void Update()
    {
        if (flashTimer > 0f)
        {
            flashTimer -= Time.unscaledDeltaTime;
            flash.color = new Color(1f, 1f, 1f, Mathf.Clamp01(flashTimer));
        }

        if (!IsOpen) return;
        timer += Time.unscaledDeltaTime;
        group.alpha = Mathf.Clamp01(timer / FadeTime);
        if (timer < InputDelay) return;
        backText.enabled = true;

        bool pressed = (Keyboard.current != null && Keyboard.current.anyKey.wasPressedThisFrame)
                    || (Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame);
        if (pressed)
        {
            IsOpen = false;
            SceneLoader.LoadHome();
        }
    }
}
