using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Gelişim standı ekranı (GDD 7.3): Can, Hız, Çekim, Atılma ve Kalkan.
// Her satırda seviye, etki ve renkli fiyatlı satın alma düğmesi. Esc ile kapatma PauseMenu'de.
public class UpgradeStandUI : MonoBehaviour
{
    [SerializeField] private UpgradeData upgrades;
    [SerializeField] private PlayerController player;
    [SerializeField] private Sprite orbIcon;
    [SerializeField] private Sprite[] orbIcons;
    [SerializeField] private Sprite[] rowIcons; // Can, Hız, Çekim, Atılma, Kalkan

    public static bool IsOpen { get; private set; }

    static readonly Color SoftText = new Color(0.8f, 0.82f, 0.9f);
    const float PanelW = 480f, PanelH = 300f, RowH = 40f;

    private RectTransform root;
    private RectTransform content;
    private WalletView wallet;
    private TextMeshProUGUI tooltip;

    private void Start()
    {
        root = Ui.Stretch(transform, "UpgradeStand");
        Ui.Image(root, null, Ui.Dim, raycast: true);

        var panel = Ui.Rect(root, "Panel", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(PanelW, PanelH));
        Ui.Image(panel, null, Ui.Panel);
        Ui.Border(panel.GetComponent<Image>(), Ui.Mid);

        Ui.Text(Ui.Rect(panel, "Title", new Vector2(0, 1), new Vector2(12, -6), new Vector2(220, 24)),
            Loc.T("Gelişim Standı", "Upgrade Stand"), 17, TextAlignmentOptions.Left).fontStyle = FontStyles.Bold;
        wallet = new WalletView(panel, orbIcon, new Vector2(1, 1), new Vector2(-12, -10), 50f, 12f, 8f, orbIcons);

        tooltip = Ui.Text(Ui.Rect(panel, "Tooltip", new Vector2(0, 0), new Vector2(12, 10), new Vector2(300, 16)),
            "", 10, TextAlignmentOptions.Left, SoftText);
        Ui.Button(panel, "Close", new Vector2(1, 0), new Vector2(-12, 8), new Vector2(90, 20), Loc.T("Kapat (Esc)", "Close (Esc)"), 10, Close);

        content = Ui.Stretch(panel, "Content");
        root.gameObject.SetActive(false);
        GameState.Instance.Changed += Refresh;
    }

    private void OnDestroy()
    {
        IsOpen = false;
        if (GameState.HasInstance) GameState.Instance.Changed -= Refresh;
    }

    public void Open()
    {
        IsOpen = true;
        if (player != null) player.enabled = false;
        root.gameObject.SetActive(true);
        Refresh();
    }

    public void Close()
    {
        IsOpen = false;
        if (player != null) player.enabled = true;
        root.gameObject.SetActive(false);
    }

    private void Refresh()
    {
        if (!IsOpen) return;
        foreach (Transform child in content) Destroy(child.gameObject);
        SaveData s = GameState.Instance.Data;

        wallet.SetAll(s.wallet);

        // Her satır duvar stili bir kutu: renkli ince kenar, solda ad, ortada büyük değer, altta seviye çizgisi,
        // sağda fiyat. Satırın kendisi tıklanır, açıklama üstüne gelince altta yazar.
        int row = 0, h = s.heartLevel, sp = s.speedLevel, m = s.magnetLevel, d = s.dashLevel, sh = s.shieldLevel;
        int hpNow = PlayerHealth.MaxHealthFor(upgrades, h), hpNext = PlayerHealth.MaxHealthFor(upgrades, h + 1);
        Row(row++, Loc.T("Can", "Health"), EnemyColor.Red.ToColor(), $"{hpNow} " + Loc.T("can", "HP"), $"{hpNext}", Loc.T("Arenadaki toplam canın", "Your total health in the arena"),
            h, upgrades.heartCosts.Length, UpgradeData.LevelPrice(upgrades.heartCosts, h, UpgradeData.HeartColor), x => x.heartLevel++);
        Row(row++, Loc.T("Hız", "Speed"), EnemyColor.Green.ToColor(), Pct(sp * upgrades.speedPerLevel), Pct((sp + 1) * upgrades.speedPerLevel), Loc.T("Yürüme hızın", "Your walking speed"),
            sp, upgrades.speedCosts.Length, UpgradeData.LevelPrice(upgrades.speedCosts, sp, UpgradeData.SpeedColor), x => x.speedLevel++);
        Row(row++, Loc.T("Çekim", "Magnet"), EnemyColor.Yellow.ToColor(), $"+{m * upgrades.magnetPerLevel:0.0} " + Loc.T("birim", "units"), $"+{(m + 1) * upgrades.magnetPerLevel:0.0}",
            Loc.T("Orb'ları ne kadar uzaktan kendine çektiğin", "How far away you pull orbs in from"),
            m, upgrades.magnetCosts.Length, UpgradeData.LevelPrice(upgrades.magnetCosts, m, UpgradeData.MagnetColor), x => x.magnetLevel++);
        Row(row++, Loc.T("Atılma", "Dash"), EnemyColor.Blue.ToColor(), $"-{d * upgrades.dashPerLevel:0.00} " + Loc.T("sn", "s"), $"-{(d + 1) * upgrades.dashPerLevel:0.00}",
            Loc.T("Space ile atıldıktan sonraki bekleme süresi", "Cooldown after dashing with Space"),
            d, upgrades.dashCosts.Length, UpgradeData.LevelPrice(upgrades.dashCosts, d, UpgradeData.DashColor), x => x.dashLevel++);
        Row(row++, Loc.T("Kalkan", "Shield"), Ui.White, ShieldText(sh), ShieldText(sh + 1), Loc.T("Bir düşman vuruşunu emen kalkan (her renkten ödenir)", "A shield that absorbs one enemy hit (paid in every color)"),
            sh, upgrades.shieldCosts.Length, UpgradeData.EachColorPrice(upgrades.shieldCosts, sh), x => x.shieldLevel++);
    }

    private static string Pct(float v) => v <= 0f ? Loc.T("normal", "base") : Loc.En ? $"+{Mathf.RoundToInt(v * 100)}%" : $"+%{Mathf.RoundToInt(v * 100)}";

    private static string ShieldText(int level) => level switch
    {
        0 => Loc.T("yok", "none"),
        1 => Loc.T("1 kalkan", "1 shield"),
        2 => Loc.T("1 · yenilenir", "1 · regrows"),
        _ => Loc.T("2 · yenilenir", "2 · regrows"),
    };

    private void Row(int row, string name, Color accent, string value, string next, string what, int level, int max, Price price, Action<SaveData> apply)
    {
        float w = PanelW - 24;
        var r = Ui.Rect(content, name, new Vector2(0, 1), new Vector2(12, -40 - row * (RowH + 6)), new Vector2(w, RowH));
        var img = Ui.Box(r, accent, raycast: true);

        // Solda gelişimin ikonu (2 kat, kendi renginde), yanında adı
        if (rowIcons != null && row < rowIcons.Length && rowIcons[row] != null)
            Ui.Image(Ui.Rect(r, "Icon", new Vector2(0, 0.5f), new Vector2(12, 1), new Vector2(20, 20)), rowIcons[row], accent).preserveAspect = true;
        Ui.Text(Ui.Rect(r, "Name", new Vector2(0, 0.5f), new Vector2(40, 1), new Vector2(80, 16)),
            name, 12, TextAlignmentOptions.Left, accent).fontStyle = FontStyles.Bold;

        // Büyük değer ve (varsa) bir sonraki seviyedeki değer
        bool maxed = level >= max;
        Ui.Text(Ui.Rect(r, "Value", new Vector2(0, 0.5f), new Vector2(176, 1), new Vector2(200, 20)),
            maxed ? value : $"{value}  <color=#8C90A8>→ {next}</color>", 15, TextAlignmentOptions.Left, Ui.White).textWrappingMode = TextWrappingModes.NoWrap;

        // Seviye: satırın altında ince dolum çizgisi
        var track = Ui.Rect(r, "Level", new Vector2(0, 0), new Vector2(12, 4), new Vector2(w - 24, 2));
        Ui.Image(track, null, Ui.Dark);
        Ui.Image(Ui.Rect(track, "Fill", new Vector2(0, 0.5f), Vector2.zero, new Vector2((w - 24) * level / Mathf.Max(1, max), 2)), null, accent);

        string label = maxed ? Loc.T("TAM", "MAX") : price.ToRichText();
        bool affordable = !maxed && GameState.Instance.CanAfford(price);
        Ui.Text(Ui.Rect(r, "Price", new Vector2(1, 0.5f), new Vector2(-12, 1), new Vector2(130, 16)),
            label, 12, TextAlignmentOptions.Right, maxed ? Ui.Soft : affordable ? Ui.White : new Color(0.5f, 0.5f, 0.56f));

        var b = r.gameObject.AddComponent<Button>();
        b.targetGraphic = img;
        var colors = b.colors;
        colors.normalColor = Color.white;
        colors.highlightedColor = new Color(1.6f, 1.6f, 1.8f);
        colors.pressedColor = new Color(2f, 2f, 2.2f);
        colors.selectedColor = Color.white;
        colors.disabledColor = Color.white;
        colors.colorMultiplier = 1f;
        b.colors = colors;
        b.interactable = affordable;
        b.onClick.AddListener(() =>
        {
            Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
            GameState.Instance.TryPurchase(price, apply);
        });
        var hover = r.gameObject.AddComponent<Hover>();
        string tip = maxed ? $"{what} · " + Loc.T("son seviyede", "max level") : affordable ? $"{what} · " + Loc.T("tıkla: satın al", "click to buy") : $"{what} · " + Loc.T("orb yetmiyor", "not enough orbs");
        hover.Enter = () => SetTooltip(tip);
        hover.Exit = () => SetTooltip("");
    }

    private void SetTooltip(string text)
    {
        if (tooltip != null) tooltip.text = text;
    }
}
