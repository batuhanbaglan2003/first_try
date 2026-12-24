using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

// 0.69 (kullanıcı önerisi, 21 Aralık): TV'li modda "bu bir televizyon" hissi.
// - Kasadaki yeşil LED arada bir kırpışır; hasar alınca kısa süre sarı yanar.
// - Hasarda gri karıncalanma: birkaç ince, yumuşak bant (0.71: göz yormasın, bütün ekranı kaplamasın).
// - Ölünce yayın kopar: ekran gri karıncalanmayla dolar, ortada "SİNYAL YOK"; sonra sahne değişir.
// 0.71: karıncalanma ve "SİNYAL YOK" iki modda da var; LED yalnızca kasada.
public class TvFeel : MonoBehaviour
{
    // Kasa çizimindeki LED (CrtBezelB1.png, 640x360, sol üstten x 629-631, y 327-329)
    static readonly Rect LedRect = new Rect(629f / 640f, 1f - 330f / 360f, 3f / 640f, 3f / 360f);
    static readonly Color LedGreen = new Color32(0x5C, 0xE0, 0x7A, 0xFF);
    static readonly Color LedAmber = new Color32(0xFF, 0xD8, 0x4D, 0xFF);
    static readonly Color LedRed = new Color32(0xFF, 0x4D, 0x5E, 0xFF);
    const int NoiseW = 213, NoiseH = 120; // 640x360'ın üçte biri: kaba, tüplü TV karı gibi

    public static TvFeel Instance { get; private set; }
    public static bool Active => CrtEffect.Style == 1;

    private Canvas canvas;
    private RawImage snow;
    private Texture2D noise;
    private Color32[] noisePx;
    private Image led;
    private TextMeshProUGUI signalText;
    private RectTransform signalBox;
    private float snowTimer, snowTime, noiseTick, ledBlinkAt, ledOffUntil, ledHurtUntil;
    private bool signalLost;
    private bool switching;      // kanal değişiyor: ekran karıncalanır, yazı çıkmaz
    private float switchFade;    // yeni sahne açılınca kar bu sürede çekilir
    const float SwitchFadeTime = 0.45f;

    public static void Create(Transform parent)
    {
        if (Instance != null) return;
        var go = new GameObject("TvFeel");
        go.transform.SetParent(parent, false);
        Instance = go.AddComponent<TvFeel>();
        Instance.Build();
    }

    // Hasar: kısa gri karıncalanma ve sarı LED
    public static void Hurt(float strength)
    {
        var t = Instance;
        if (t == null || t.signalLost) return;
        t.snowTime = t.snowTimer = Mathf.Lerp(0.18f, 0.32f, Mathf.Clamp01(strength));
        t.ledHurtUntil = Time.unscaledTime + 0.5f;
    }

    // Ölüm: yayın kopar
    public static void SignalLost()
    {
        var t = Instance;
        if (t == null) return;
        t.signalLost = true;
        t.snowTimer = 0f;
    }

    // Renk görevinde dalgalardan boss'a geçiş: kar ekranı kaplar, yeni sahnede çekilir
    public static void SwitchChannel()
    {
        if (Instance != null) Instance.switching = true;
    }

    // Elle ayarlanan karıncalanma, 0-1; sahne değişince de sürer, 0 kaldırır (öbür boyuta geçiş)
    private static float manual;
    public static void Static(float amount) => manual = Mathf.Clamp01(amount);

    private void Build()
    {
        canvas = gameObject.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.sortingOrder = 999; // kasanın (1000) altında: kar yalnızca ekran ağzında görünür, panel (1001) üstte kalır

        noise = new Texture2D(NoiseW, NoiseH, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
        noisePx = new Color32[NoiseW * NoiseH];
        snow = Stretch(transform, "Snow").gameObject.AddComponent<RawImage>();
        snow.texture = noise;
        snow.raycastTarget = false;
        snow.enabled = false;

        // "SİNYAL YOK": eski TV'lerin ekran yazısı gibi koyu kutu içinde
        signalBox = Ui.Rect(transform, "Signal", new Vector2(0.5f, 0.55f), Vector2.zero, new Vector2(200f, 40f));
        var box = signalBox.gameObject.AddComponent<Image>();
        box.color = new Color(0.03f, 0.035f, 0.05f, 0.92f);
        box.raycastTarget = false;
        signalText = Ui.Text(Ui.Stretch(signalBox, "Text"), Loc.T("SİNYAL YOK", "NO SIGNAL"), 18, TextAlignmentOptions.Center);
        signalText.raycastTarget = false;
        signalBox.gameObject.SetActive(false);
        // Arayüz tuvalleriyle aynı ölçek (640x360 referans)
        var scaler = gameObject.AddComponent<CanvasScaler>();
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(640f, 360f);
        scaler.matchWidthOrHeight = 0.5f;

        // LED üst tuvalde (kasanın üstünde)
        var ledCanvasGo = new GameObject("Led", typeof(RectTransform));
        ledCanvasGo.transform.SetParent(transform, false);
        var lc = ledCanvasGo.AddComponent<Canvas>();
        lc.overrideSorting = true;
        lc.sortingOrder = 1002;
        var lrt = (RectTransform)ledCanvasGo.transform;
        lrt.anchorMin = LedRect.min;
        lrt.anchorMax = LedRect.max;
        lrt.offsetMin = lrt.offsetMax = Vector2.zero;
        led = ledCanvasGo.AddComponent<Image>();
        led.raycastTarget = false;
        ledBlinkAt = Time.unscaledTime + Random.Range(3f, 8f);

        SceneManager.sceneLoaded += OnSceneLoaded;
    }

    private void OnDestroy()
    {
        SceneManager.sceneLoaded -= OnSceneLoaded;
        if (Instance == this) Instance = null;
    }

    private void OnSceneLoaded(Scene s, LoadSceneMode m)
    {
        signalLost = false;
        switchFade = switching ? SwitchFadeTime : 0f;
        switching = false;
        snowTimer = 0f;
        signalText.text = Loc.T("SİNYAL YOK", "NO SIGNAL");
    }

    private static RectTransform Stretch(Transform parent, string name)
    {
        var rt = new GameObject(name, typeof(RectTransform)).GetComponent<RectTransform>();
        rt.SetParent(parent, false);
        rt.anchorMin = Vector2.zero;
        rt.anchorMax = Vector2.one;
        rt.offsetMin = rt.offsetMax = Vector2.zero;
        return rt;
    }

    private void Update()
    {
        bool tv = Active;
        // LED kendi iç tuvalinde: üst tuval kapanınca o kapanmıyor (TV'siz modda sağda yeşil piksel kalıyordu)
        if (led.gameObject.activeSelf != tv) led.gameObject.SetActive(tv);
        float now = Time.unscaledTime;

        // Kar: hasarda kısa ve yarı saydam, ölümde tam
        float k = 0f;
        float held = GamePause.IsPaused ? 0f : manual; // duraklatma menüsünü örtmesin
        bool full = signalLost || switching || switchFade > 0f || held > 0f;
        if (signalLost || switching) k = 1f;
        else if (switchFade > 0f)
        {
            switchFade -= Mathf.Min(Time.unscaledDeltaTime, 0.05f); // sahne yüklenirken geçen uzun kare sayılmasın
            k = Mathf.Clamp01(switchFade / SwitchFadeTime);
        }
        else if (snowTimer > 0f)
        {
            snowTimer -= Time.unscaledDeltaTime;
            k = Mathf.Clamp01(snowTimer / Mathf.Max(0.01f, snowTime)) * 0.3f;
        }
        k = Mathf.Max(k, held);
        snow.enabled = k > 0f;
        if (snow.enabled)
        {
            noiseTick -= Time.unscaledDeltaTime;
            if (noiseTick <= 0f)
            {
                noiseTick = full ? 0.09f : 0.07f; // 0.71: yavaş titreme (0,04)
                FillNoise(full);
            }
            snow.color = new Color(1f, 1f, 1f, k);
        }
        signalBox.gameObject.SetActive(signalLost && Mathf.FloorToInt(now * 1.6f) % 4 != 3); // yazı ara ara kaybolur

        // LED: normalde yeşil, arada bir iki kez kırpışır; hasarda sarı; yayın kopunca kırmızı yanıp söner
        if (now >= ledBlinkAt)
        {
            ledOffUntil = now + (Random.value < 0.5f ? 0.07f : 0.16f);
            ledBlinkAt = now + Random.Range(3f, 9f);
        }
        Color c;
        if (signalLost) c = Mathf.FloorToInt(now * 4f) % 2 == 0 ? LedRed : LedRed * 0.35f;
        else if (now < ledHurtUntil) c = LedAmber;
        else if (now < ledOffUntil) c = LedGreen * 0.3f;
        else c = LedGreen;
        c.a = 1f;
        led.color = c;
    }

    // Gri tüplü TV karı; satırlar hafif kayar (yatay bantlar)
    private void FillNoise(bool full)
    {
        // Ölümde bütün ekran, ama tonlar birbirine yakın (siyah-beyaz çakma yok). Hasarda yalnızca üç ince bant.
        int b0 = Random.Range(0, NoiseH), b1 = Random.Range(0, NoiseH), b2 = Random.Range(0, NoiseH);
        for (int y = 0; y < NoiseH; y++)
        {
            int near = Mathf.Min(Mathf.Abs(y - b0), Mathf.Min(Mathf.Abs(y - b1), Mathf.Abs(y - b2)));
            float edge = Mathf.Clamp01(1f - near / 3f); // bandın kenarı yumuşak
            for (int x = 0; x < NoiseW; x++)
            {
                byte v = (byte)(full ? Random.Range(38, 104) + (int)(edge * 26f) : Random.Range(110, 200));
                byte al = (byte)(full ? 255 : (int)(edge * Random.Range(110, 230)));
                noisePx[y * NoiseW + x] = new Color32(v, v, (byte)Mathf.Min(255, v + 6), al);
            }
        }
        noise.SetPixels32(noisePx);
        noise.Apply(false);
    }
}
