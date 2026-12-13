using TMPro;
using UnityEngine;

// Odanın yazıları (GDD 13): sol üst köşede renk cüzdanı, turdan dönünce ortada her renk için "+X" ve tur notu,
// altta yakındaki nesnenin ipucu (örn. "E basılı tut: tüpe yükle").
public class HubHud : MonoBehaviour
{
    private TextMeshProUGUI walletText;
    private TextMeshProUGUI gainText;
    private TextMeshProUGUI noteText;
    private CanvasGroup gainGroup; // renkli yazılar renk etiketi taşıdığı için grup halinde söndürülür
    private float gainTimer;
    private readonly int[] shownWallet = { -1, -1, -1, -1 };
    private readonly int[] pending = new int[4]; // tur özetinde henüz cüzdana uçmamış orb'lar
    private TextMeshProUGUI hintText;
    private RectTransform hintBox;
    private RectTransform walletBox;
    private TextMeshProUGUI bestText;

    private static object hintOwner;
    private static string hint = "";

    public static void SetHint(object owner, string text) { hintOwner = owner; hint = text; }
    public static void ClearHint(object owner) { if (hintOwner == owner) { hintOwner = null; hint = ""; } }

    private void Awake()
    {
        var root = (RectTransform)transform;
        // Sol üstte koyu kutu içinde cüzdan ve en iyi rekor (GDD 13)
        walletBox = Ui.Rect(root, "WalletBox", new Vector2(0, 1), new Vector2(12, -10), new Vector2(170, 32));
        Ui.Border(Ui.Image(walletBox, null, new Color(0.08f, 0.09f, 0.14f, 0.9f)), Ui.Mid);
        bestText = Ui.Text(Ui.Rect(walletBox, "Best", new Vector2(0, 0), new Vector2(6, 2), new Vector2(160, 12)),
            BestText(), 9, TextAlignmentOptions.Left, new Color(0.72f, 0.74f, 0.82f));
        walletText = Ui.Text(Ui.Rect(walletBox, "Wallet", new Vector2(0, 1), new Vector2(6, -2), new Vector2(160, 18)),
            "", 13, TextAlignmentOptions.Left);
        walletText.fontStyle = FontStyles.Bold;
        walletText.textWrappingMode = TextWrappingModes.NoWrap;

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
        return r <= 0 ? "En iyi: henüz yok" : $"En iyi: {RoundManager.WaveOf(r)}. dalga, {r}. raund";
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
        walletText.ForceMeshUpdate();
        var info = walletText.textInfo;
        int i = (int)color;
        if (i < info.wordCount)
        {
            var w = info.wordInfo[i];
            var a = info.characterInfo[w.firstCharacterIndex];
            var b = info.characterInfo[w.lastCharacterIndex];
            Vector3 local = (a.bottomLeft + b.topRight) / 2f;
            return walletText.rectTransform.TransformPoint(local); // kaplama tuval: dünya noktası = ekran noktası
        }
        return walletText.rectTransform.position;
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

    private void Update()
    {
        bool hidden = HubPanels.AnyOpen; // stand ekranı kendi cüzdanını gösterir
        walletBox.gameObject.SetActive(!hidden);
        walletText.enabled = !hidden;

        var s = GameState.Instance.Data;
        bool changed = false;
        for (int i = 0; i < 4; i++)
        {
            int v = s.wallet[i] - pending[i];
            if (v != shownWallet[i]) { shownWallet[i] = v; changed = true; }
        }
        if (changed)
        {
            string t = "";
            for (int i = 0; i < 4; i++)
                t += $"<color=#{ColorUtility.ToHtmlStringRGB(((EnemyColor)i).ToColor())}>{shownWallet[i]}</color>  ";
            walletText.text = t.TrimEnd();
        }

        hintText.text = hidden ? "" : hint;
        hintBox.gameObject.SetActive(!hidden && hint.Length > 0);

        if (gainTimer > 0f) gainTimer -= Time.deltaTime;
        gainGroup.alpha = hidden ? 0f : Mathf.Clamp01(gainTimer); // son saniyede söner
    }
}
