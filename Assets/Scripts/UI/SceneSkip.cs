using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

// Ara sahneyi geçme: boşluk basılı tutulur, sahne mavi "ileri sar" ekranının arkasında hızla sonuna kadar oynar.
// Sahne gerçekten oynadığı için oyunun durumu bozulmaz: kapı, parça, kaset, konuşma hepsi olması gereken yerde kalır.
// Kendiliğinden kurulur, sahne değişince de yaşar.
public class SceneSkip : MonoBehaviour
{
    private const float HoldTime = 0.7f, HintTime = 3.5f, ShortScene = 1f, Speed = 30f, Settle = 0.25f, MinCover = 0.6f, MaxTime = 15f, HintWidth = 100f;
    static readonly Color Blue = new Color32(0x26, 0x2E, 0x86, 0xFF);

    // Sarılıyor: sahneler tuş beklemez, ses çıkmaz
    public static bool On { get; private set; }

    private float playing, held, quiet, since;
    private bool released = true; // önceki sahneden basılı kalan tuş sayılmasın
    private RectTransform hint, bar;
    private CanvasGroup cover;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Create()
    {
        On = false;
        DontDestroyOnLoad(new GameObject("SceneSkip").AddComponent<SceneSkip>().gameObject);
    }

    private static bool Playing => HomeEnding.Playing || HomePull.Playing
        || (!RunSummary.Busy && !HubPanels.AnyOpen && (HomeCargo.Busy || HomeReturn.Busy || HomeGuide.Busy));

    private void Awake()
    {
        var canvas = gameObject.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.sortingOrder = 999;
        var scaler = gameObject.AddComponent<CanvasScaler>();
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(640f, 360f);
        scaler.matchWidthOrHeight = 1f;

        var screen = Ui.Stretch(transform, "Cover");
        screen.offsetMin = Vector2.one * -40f; // camın kavisinden sahne sızmasın
        screen.offsetMax = Vector2.one * 40f;
        cover = screen.gameObject.AddComponent<CanvasGroup>();
        cover.blocksRaycasts = false;
        cover.alpha = 0f;
        Ui.Image(screen, null, Blue);
        for (int i = 0; i < 2; i++) // ileri sar simgesi
            for (int k = 0; k < 10; k++)
                Ui.Image(Ui.Rect(screen, "Mark", new Vector2(0.5f, 0.5f), new Vector2(-15f + i * 22f + k * 2f, 0f), new Vector2(2f, 38f - k * 4f)), null, Ui.White);
    }

    private void BuildHint()
    {
        hint = Ui.Rect(transform, "Hint", new Vector2(1f, 0f), new Vector2(-10f, 10f), new Vector2(HintWidth, 18f));
        Ui.Image(hint, null, new Color(Blue.r, Blue.g, Blue.b, 0.92f));
        bar = Ui.Rect(hint, "Bar", new Vector2(0f, 0f), Vector2.zero, new Vector2(0f, 2f));
        Ui.Image(bar, null, Ui.White);
        var text = Ui.Text(Ui.Stretch(hint, "Text"), "", 9, TextAlignmentOptions.Center);
        text.textWrappingMode = TextWrappingModes.NoWrap;
    }

    private void Update()
    {
        float dt = Time.unscaledDeltaTime;
        if (On) { Wind(dt); return; }
        cover.alpha = Mathf.MoveTowards(cover.alpha, 0f, dt / 0.25f);

        bool key = Keyboard.current != null && Keyboard.current.spaceKey.isPressed;
        if (!Playing || GamePause.IsPaused)
        {
            if (!Playing) playing = 0f;
            held = 0f;
            released = !key;
            if (hint != null) hint.gameObject.SetActive(false);
            return;
        }
        playing += dt;
        if (!key) released = true;
        held = key && released ? held + dt : 0f;
        ShowHint((playing > ShortScene && playing < ShortScene + HintTime) || held > 0.12f);
        if (held < HoldTime) return;

        On = true;
        held = quiet = since = 0f;
        hint.gameObject.SetActive(false);
        cover.alpha = 1f;
        if (HomeEnding.Playing) HomeEnding.Finish();
        else Time.timeScale = Speed;
    }

    private void Wind(float dt)
    {
        since += dt;
        quiet = Playing ? 0f : quiet + dt;
        if (GamePause.IsPaused || (since < MaxTime && (quiet < Settle || since < MinCover))) return;
        On = released = false;
        playing = 0f;
        Time.timeScale = 1f;
    }

    private void ShowHint(bool on)
    {
        if (hint == null) BuildHint();
        if (on && !hint.gameObject.activeSelf) hint.GetComponentInChildren<TextMeshProUGUI>().text = Loc.T("Boşluğu tut: Geç", "Hold Space: Skip");
        hint.gameObject.SetActive(on);
        bar.sizeDelta = new Vector2(HintWidth * Mathf.Clamp01(held / HoldTime), 2f);
    }
}
