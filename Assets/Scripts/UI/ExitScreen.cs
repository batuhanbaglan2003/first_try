using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

// Çıkış masasının ekranı (GDD 12): oyun kaydedilir, ekran kararır, "Kaydedildi. Sekmeyi kapatabilirsin." yazar.
// Tarayıcıdaki oyun kendini kapatamaz; bir tuşa basınca odaya geri dönülür.
// Bilgisayara indirilen sürümde kaydettikten sonra oyun gerçekten kapanır.
public class ExitScreen : MonoBehaviour
{
    [SerializeField] private PlayerController player;

    const float FadeTime = 0.5f;

    public static bool IsOpen { get; private set; }
    public static int ClosedFrame { get; private set; } = -1; // Esc ile kapanınca aynı karede duraklatma açılmasın

    private CanvasGroup group;
    private float timer;

    private void Start()
    {
        var root = Ui.Stretch(transform, "ExitScreen");
        group = root.gameObject.AddComponent<CanvasGroup>();
        Ui.Image(root, null, Color.black, raycast: true);

        Ui.Text(Ui.Rect(root, "Title", new Vector2(0.5f, 0.5f), new Vector2(0, 22), new Vector2(400, 40)),
            Loc.T("Kaydedildi.", "Saved."), 32, TextAlignmentOptions.Center).fontStyle = FontStyles.Bold;
        Ui.Text(Ui.Rect(root, "Sub", new Vector2(0.5f, 0.5f), new Vector2(0, -12), new Vector2(400, 20)),
            Loc.T("Sekmeyi kapatabilirsin.", "You can close the tab now."), 16, TextAlignmentOptions.Center);
        Ui.Text(Ui.Rect(root, "Back", new Vector2(0.5f, 0.5f), new Vector2(0, -60), new Vector2(400, 16)),
            Loc.T("Bir tuşa bas: odaya dön", "Press any key: back to room"), 10, TextAlignmentOptions.Center, new Color(0.72f, 0.74f, 0.82f));

        root.gameObject.SetActive(false);
    }

    private void OnDestroy() => IsOpen = false;

    public void Open()
    {
        GameState.Instance.SaveLoad();
#if !UNITY_WEBGL && !UNITY_EDITOR
        Application.Quit(); // indirilen sürüm: kaydedip kapan
#endif
        IsOpen = true;
        timer = 0f;
        group.alpha = 0f;
        group.gameObject.SetActive(true);
        if (player != null) player.enabled = false;
        HubHud.SetHint(this, "");
    }

    private void Close()
    {
        IsOpen = false;
        ClosedFrame = Time.frameCount;
        group.gameObject.SetActive(false);
        if (player != null) player.enabled = true;
        HubHud.ClearHint(this);
    }

    private void Update()
    {
        if (!IsOpen) return;
        timer += Time.unscaledDeltaTime;
        group.alpha = Mathf.Clamp01(timer / FadeTime);
        // Kararma bitmeden basılan tuş (masadaki E) sayılmaz
        if (timer < FadeTime) return;

        bool pressed = (Keyboard.current != null && Keyboard.current.anyKey.wasPressedThisFrame)
                    || (Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame);
        if (pressed) Close();
    }
}
