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
            "Gelişim Standı", 17, TextAlignmentOptions.Left).fontStyle = FontStyles.Bold;
        wallet = new WalletView(panel, orbIcon, new Vector2(1, 1), new Vector2(-12, -10), 50f, 12f);

        tooltip = Ui.Text(Ui.Rect(panel, "Tooltip", new Vector2(0, 0), new Vector2(12, 10), new Vector2(300, 16)),
            "", 10, TextAlignmentOptions.Left, SoftText);
        Ui.Button(panel, "Close", new Vector2(1, 0), new Vector2(-12, 8), new Vector2(90, 20), "Kapat (Esc)", 10, Close);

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
        Row(row++, "Can", EnemyColor.Red.ToColor(), $"{hpNow} can", $"{hpNext}", "Arenadaki toplam canın",
            h, upgrades.heartCosts.Length, UpgradeData.LevelPrice(upgrades.heartCosts, h, UpgradeData.HeartColor), x => x.heartLevel++);
        Row(row++, "Hız", EnemyColor.Green.ToColor(), Pct(sp * upgrades.speedPerLevel), Pct((sp + 1) * upgrades.speedPerLevel), "Yürüme hızın",
            sp, upgrades.speedCosts.Length, UpgradeData.LevelPrice(upgrades.speedCosts, sp, UpgradeData.SpeedColor), x => x.speedLevel++);
        Row(row++, "Çekim", EnemyColor.Yellow.ToColor(), $"+{m * upgrades.magnetPerLevel:0.0} birim", $"+{(m + 1) * upgrades.magnetPerLevel:0.0}",
            "Orb'ları ne kadar uzaktan kendine çektiğin",
            m, upgrades.magnetCosts.Length, UpgradeData.LevelPrice(upgrades.magnetCosts, m, UpgradeData.MagnetColor), x => x.magnetLevel++);
        Row(row++, "Atılma", EnemyColor.Blue.ToColor(), $"-{d * upgrades.dashPerLevel:0.00} sn", $"-{(d + 1) * upgrades.dashPerLevel:0.00}",
            "Space ile atıldıktan sonraki bekleme süresi",
            d, upgrades.dashCosts.Length, UpgradeData.LevelPrice(upgrades.dashCosts, d, UpgradeData.DashColor), x => x.dashLevel++);
        Row(row++, "Kalkan", Ui.White, ShieldText(sh), ShieldText(sh + 1), "Bir düşman vuruşunu emen kalkan (her renkten ödenir)",
            sh, upgrades.shieldCosts.Length, UpgradeData.EachColorPrice(upgrades.shieldCosts, sh), x => x.shieldLevel++);
    }

    private static string Pct(float v) => v <= 0f ? "normal" : $"+%{Mathf.RoundToInt(v * 100)}";

    private static string ShieldText(int level) => level switch
    {
        0 => "yok",
        1 => "1 kalkan",
        2 => "1 · yenilenir",
        _ => "2 · yenilenir",
    };

    private void Row(int row, string name, Color accent, string value, string next, string what, int level, int max, Price price, Action<SaveData> apply)
    {
        float w = PanelW - 24;
        var r = Ui.Rect(content, name, new Vector2(0, 1), new Vector2(12, -40 - row * (RowH + 6)), new Vector2(w, RowH));
        var img = Ui.Box(r, accent, raycast: true);

        Ui.Text(Ui.Rect(r, "Name", new Vector2(0, 0.5f), new Vector2(12, 1), new Vector2(90, 16)),
            name, 12, TextAlignmentOptions.Left, accent).fontStyle = FontStyles.Bold;

        // Büyük değer ve (varsa) bir sonraki seviyedeki değer
        bool maxed = level >= max;
        Ui.Text(Ui.Rect(r, "Value", new Vector2(0, 0.5f), new Vector2(110, 1), new Vector2(240, 20)),
            maxed ? value : $"{value}  <color=#8C90A8>→ {next}</color>", 15, TextAlignmentOptions.Left, Ui.White).textWrappingMode = TextWrappingModes.NoWrap;

        // Seviye: satırın altında ince dolum çizgisi
        var track = Ui.Rect(r, "Level", new Vector2(0, 0), new Vector2(12, 4), new Vector2(w - 24, 2));
        Ui.Image(track, null, Ui.Dark);
        Ui.Image(Ui.Rect(track, "Fill", new Vector2(0, 0.5f), Vector2.zero, new Vector2((w - 24) * level / Mathf.Max(1, max), 2)), null, accent);

        string label = maxed ? "TAM" : price.ToRichText();
        bool affordable = !maxed && GameState.Instance.CanAfford(price);
        Ui.Text(Ui.Rect(r, "Price", new Vector2(1, 0.5f), new Vector2(-12, 1), new Vector2(130, 16)),
            label, 12, TextAlignmentOptions.Right, maxed ? Ui.Soft : affordable ? Ui.White : new Color(0.5f, 0.5f, 0.56f));

        var b = r.gameObject.AddComponent<Button>();
        b.targetGraphic = img;
        var colors = b.colors;
        colors.highlightedColor = new Color(1.6f, 1.6f, 1.8f);
        colors.disabledColor = Color.white;
        colors.colorMultiplier = 2f;
        b.colors = colors;
        b.interactable = affordable;
        b.onClick.AddListener(() =>
        {
            Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
            GameState.Instance.TryPurchase(price, apply);
        });
        var hover = r.gameObject.AddComponent<Hover>();
        string tip = maxed ? $"{what} · son seviyede" : affordable ? $"{what} · tıkla: satın al" : $"{what} · orb yetmiyor";
        hover.Enter = () => SetTooltip(tip);
        hover.Exit = () => SetTooltip("");
    }

    private void SetTooltip(string text)
    {
        if (tooltip != null) tooltip.text = text;
    }
}
