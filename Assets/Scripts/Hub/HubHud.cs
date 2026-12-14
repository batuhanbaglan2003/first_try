using TMPro;
using UnityEngine;

// Odanın yazıları (GDD 13): üst şeritte renk cüzdanı (ikonlu), portalın üstünde en iyi rekor, turdan dönünce ortada her renk için "+X" ve tur notu,
// altta yakındaki nesnenin ipucu (örn. "E basılı tut: tüpe yükle").
public class HubHud : MonoBehaviour
{
    [SerializeField] private Sprite orbIcon;
    [SerializeField] private Transform portal; // en iyi rekor portalın üstünde yazar

    private WalletView wallet;
    private Camera cam;
    private TextMeshProUGUI gainText;
    private TextMeshProUGUI noteText;
    private CanvasGroup gainGroup; // renkli yazılar renk etiketi taşıdığı için grup halinde söndürülür
    private float gainTimer;
    private readonly int[] pending = new int[4]; // tur özetinde henüz cüzdana uçmamış orb'lar
    private TextMeshProUGUI hintText;
    private RectTransform hintBox;
    private TextMeshProUGUI bestText;

    private static object hintOwner;
    private static string hint = "";

    public static void SetHint(object owner, string text) { hintOwner = owner; hint = text; }
    public static void ClearHint(object owner) { if (hintOwner == owner) { hintOwner = null; hint = ""; } }

    private void Awake()
    {
        var root = (RectTransform)transform;
        // Üst şeritte, kutusuz, ikonlu cüzdan (GDD 13)
        Ui.TopStrip(root);
        wallet = new WalletView(root, orbIcon, new Vector2(0, 1), new Vector2(14, -7), 60f, 13f, 9f);
        // En iyi rekor portalın üstünde, küçük ve soluk (arenaya oradan girilir)
        bestText = Ui.Text(Ui.Rect(root, "Best", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(200, 12)),
            BestText(), 9, TextAlignmentOptions.Center, new Color(0.62f, 0.64f, 0.74f));
        cam = Camera.main;

        var gain = Ui.Rect(root, "GainGroup", new Vector2(0.5f, 0.5f), new Vector2(0, -50), new Vector2(300, 56));
        gainGroup = gain.gameObject.AddComponent<CanvasGroup>();
        gainText = Ui.Text(Ui.Rect(gain, "Gain", new Vector2(0.5f, 1f), Vector2.zero, new Vector2(300, 24)),
            "", 18, TextAlignmentOptions.Center);
        gainText.fontStyle = FontStyles.Bold;
        gainText.textWrappingMode = TextWrappingModes.NoWrap;
        noteText = Ui.Text(Ui.Rect(gain, "Note", new Vector2(0.5f, 0f), Vector2.zero, new Vector2(300, 30)),
            "", 12, TextAlignmentOptions.Center);
        gainGroup.alpha = 0f;

        hintBox = Ui.Rect(root, "HintBox", new Vector2(0.5f, 0f), new Vector2(0, 6), new Vector2(200, 18));
        Ui.Border(Ui.Image(hintBox, null, new Color(0.08f, 0.09f, 0.14f, 0.9f)), Ui.Mid);
        hintText = Ui.Text(Ui.Stretch(hintBox, "Hint"), "", 12, TextAlignmentOptions.Center);
        hint = "";
        hintOwner = null;
    }

    // Boss'tan dönünce ortada bir not (örn. "Çekirdek kazandı..."). Tur özeti yoksa gösterilir.
    private void Start()
    {
        var state = GameState.Instance;
        if (string.IsNullOrEmpty(state.HubNote)) return;
        gainText.text = "";
        noteText.text = state.HubNote;
        gainTimer = 4f;
        state.HubNote = "";
    }

    // En iyi rekor: ulaşılan en yüksek raund ve dalgası
    private static string BestText()
    {
        int r = GameState.Instance.Data.bestRound;
        return r <= 0 ? Loc.T("En iyi: henüz yok", "Best: none yet") : Loc.T("En iyi: ", "Best: ") + GameState.WaveRoundText(r);
    }

    // Tur özeti: eve gelen orb'lar uçarken cüzdan eski hâlinden sayarak artar.
    public void SetPending(int[] amounts)
    {
        for (int i = 0; i < 4; i++) pending[i] = amounts[i];
    }

    public void Arrive(EnemyColor color, int amount)
    {
        int i = (int)color;
        pending[i] = Mathf.Max(0, pending[i] - amount);
    }

    // Cüzdanda o rengin sayısının ekrandaki yeri (orb'lar oraya uçar)
    public Vector2 WalletScreenPoint(EnemyColor color)
    {
        // Kaplama tuval: dünya noktası = ekran noktası. Sayının sol başı (ikonun hemen yanı).
        var t = wallet.Text((int)color).rectTransform;
        return t.TransformPoint(new Vector3(t.rect.xMin + 6f, t.rect.center.y, 0f));
    }

    // Tur özeti çağırır (RunSummary): eve giden orb'lar renk renk.
    public void ShowGain(int[] kept, float duration, string note = "")
    {
        string t = "";
        for (int i = 0; i < 4; i++)
            t += $"<color=#{ColorUtility.ToHtmlStringRGB(((EnemyColor)i).ToColor())}>+{kept[i]}</color>  ";
        gainText.text = t.TrimEnd();
        noteText.text = note;
        gainTimer = duration;
    }

    private void LateUpdate()
    {
        if (portal == null || cam == null) return;
        Vector2 screen = cam.WorldToScreenPoint(portal.position + Vector3.up * 2.25f);
        RectTransformUtility.ScreenPointToLocalPointInRectangle((RectTransform)transform, screen, null, out Vector2 local);
        bestText.rectTransform.anchoredPosition = local;
    }

    private void Update()
    {
        bool hidden = HubPanels.AnyOpen; // stand ekranı kendi cüzdanını gösterir
        wallet.SetVisible(!hidden);
        bestText.enabled = !hidden;

        var s = GameState.Instance.Data;
        for (int i = 0; i < 4; i++) wallet.Set(i, s.wallet[i] - pending[i]);

        hintText.text = hidden ? "" : hint;
        hintBox.gameObject.SetActive(!hidden && hint.Length > 0);

        if (gainTimer > 0f) gainTimer -= Time.deltaTime;
        gainGroup.alpha = hidden ? 0f : Mathf.Clamp01(gainTimer); // son saniyede söner
    }
}
