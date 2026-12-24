using TMPro;
using UnityEngine;

// Odanın yazıları (GDD 13): renk cüzdanı (ikonlu), boss'tan dönünce ortada kısa bir not,
// altta yakındaki nesnenin ipucu (örn. "E basılı tut: orb ver").
public class HubHud : MonoBehaviour
{
    [SerializeField] private Sprite orbIcon;
    [SerializeField] private Sprite[] orbIcons;

    private WalletView wallet;
    private TextMeshProUGUI noteText;
    private CanvasGroup noteGroup;
    private float noteTimer;
    private readonly int[] pending = new int[4]; // tur özetinde henüz cüzdana uçmamış orb'lar
    private TextMeshProUGUI hintText;
    private RectTransform hintBox;

    private static object hintOwner;
    private static string hint = "";

    public static void SetHint(object owner, string text) { hintOwner = owner; hint = text; }
    public static void ClearHint(object owner) { if (hintOwner == owner) { hintOwner = null; hint = ""; } }

    private void Awake()
    {
        var root = (RectTransform)transform;
        // Evde üst şerit yok: TV'li modda cüzdan alt panelde, TV'siz modda kendi kutusunda durur. Şerit yalnız arenada (ArenaHud).
        var tube = TubeLayout.On(gameObject);
        wallet = new WalletView(root, orbIcon, new Vector2(0.5f, 1), new Vector2(0, -7), 60f, 13f, 9f, orbIcons);
        CrtEffect.RegisterPanelItem(wallet.Root, new Vector2(0.5f, 0.5f), Vector2.zero); // 0.69: TV'li modda alt panelde
        tube.Move(wallet.Root, new Vector2(8, -2));
        tube.Plate(wallet.Root, new Vector2(0, 0.5f), new Vector2(-10, 0), new Vector2(238, 24));

        var box = Ui.Rect(root, "NoteGroup", new Vector2(0.5f, 0.5f), new Vector2(0, -50), new Vector2(300, 56));
        noteGroup = box.gameObject.AddComponent<CanvasGroup>();
        noteText = Ui.Text(Ui.Rect(box, "Note", new Vector2(0.5f, 0f), Vector2.zero, new Vector2(300, 30)),
            "", 12, TextAlignmentOptions.Center);
        noteGroup.alpha = 0f;

        hintBox = Ui.Rect(root, "HintBox", new Vector2(0.5f, 0f), new Vector2(0, 6), new Vector2(200, 18));
        Ui.Border(Ui.Image(hintBox, null, new Color(0.08f, 0.09f, 0.14f, 0.9f)), Ui.Mid);
        tube.Move(hintBox, new Vector2(0, 2));
        hintText = Ui.Text(Ui.Stretch(hintBox, "Hint"), "", 12, TextAlignmentOptions.Center);
        hint = "";
        hintOwner = null;
    }

    // Boss'tan dönünce ortada bir not (örn. "Çekirdek kazandı..."). TV'deki tur sonucu bitince gösterilir.
    private void Start()
    {
        var state = GameState.Instance;
        if (string.IsNullOrEmpty(state.HubNote)) return;
        noteText.text = state.HubNote;
        noteTimer = 4f;
        state.HubNote = "";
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
    // 0.69: TV'li CRT panelindeki sayaçlar için gösterilen cüzdan değeri
    public int WalletShown(int i) => GameState.Instance.Data.wallet[i] - pending[i];

    public Vector2 WalletScreenPoint(EnemyColor color)
    {
        if (TvPanelHud.Instance != null) return CrtEffect.CorrectScreenPoint(TvPanelHud.Instance.CounterScreenPoint(color)); // 0.69: TV'li modda orb'lar panele uçar
        // Kaplama tuval: dünya noktası = ekran noktası. Sayının sol başı (ikonun hemen yanı).
        var t = wallet.Text((int)color).rectTransform;
        // 0.69: tuval kameraya bağlıysa (CRT bombesi) dünya noktası ekran noktasına çevrilir
        Vector3 p = t.TransformPoint(new Vector3(t.rect.xMin + 6f, t.rect.center.y, 0f));
        var cv = t.GetComponentInParent<Canvas>().rootCanvas;
        return cv.renderMode == RenderMode.ScreenSpaceOverlay ? CrtEffect.CorrectScreenPoint(p) : RectTransformUtility.WorldToScreenPoint(cv.worldCamera, p);
    }

    private void Update()
    {
        bool hidden = HubPanels.AnyOpen || HomeSeat.IsSeated || HomeEnding.Playing; // TV başında ekran açık kalsın; stand ekranı kendi cüzdanını gösterir
        wallet.SetVisible(!hidden);

        var s = GameState.Instance.Data;
        for (int i = 0; i < 4; i++) wallet.Set(i, s.wallet[i] - pending[i]);

        hintText.text = hidden ? "" : hint;
        hintBox.gameObject.SetActive(!hidden && hint.Length > 0);

        if (noteTimer > 0f && !RunSummary.Busy) noteTimer -= Time.deltaTime;
        noteGroup.alpha = hidden || RunSummary.Busy ? 0f : Mathf.Clamp01(noteTimer); // son saniyede söner
    }
}
