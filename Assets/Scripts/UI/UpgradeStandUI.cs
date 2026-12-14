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
    const float PanelW = 520f, PanelH = 282f, RowH = 38f;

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

        // Her satır: ne işe yaradığı ve şu anki değer -> bir sonraki seviyedeki değer
        int row = 0, h = s.heartLevel, sp = s.speedLevel, m = s.magnetLevel, d = s.dashLevel, sh = s.shieldLevel;
        Row(row++, "Can", "Arenadaki kalp sayın",
            Values("Kalp", upgrades.baseHearts + h, upgrades.baseHearts + h + 1, h, upgrades.heartCosts.Length, v => v.ToString()),
            h, upgrades.heartCosts.Length, UpgradeData.LevelPrice(upgrades.heartCosts, h, UpgradeData.HeartColor), x => x.heartLevel++);
        Row(row++, "Hız", "Yürüme hızın",
            Values("Hız", sp, sp + 1, sp, upgrades.speedCosts.Length, v => v == 0 ? "normal" : $"+%{Mathf.RoundToInt(v * upgrades.speedPerLevel * 100)}"),
            sp, upgrades.speedCosts.Length, UpgradeData.LevelPrice(upgrades.speedCosts, sp, UpgradeData.SpeedColor), x => x.speedLevel++);
        Row(row++, "Çekim", "Orb'ları ne kadar uzaktan kendine çektiğin",
            Values("Mesafe", m, m + 1, m, upgrades.magnetCosts.Length, v => v == 0 ? "normal" : $"+{v * upgrades.magnetPerLevel:0.0} birim"),
            m, upgrades.magnetCosts.Length, UpgradeData.LevelPrice(upgrades.magnetCosts, m, UpgradeData.MagnetColor), x => x.magnetLevel++);
        Row(row++, "Atılma", "Space ile atıldıktan sonra bekleme süresi",
            Values("Bekleme", d, d + 1, d, upgrades.dashCosts.Length, v => v == 0 ? "normal" : $"-{v * upgrades.dashPerLevel:0.00} sn"),
            d, upgrades.dashCosts.Length, UpgradeData.LevelPrice(upgrades.dashCosts, d, UpgradeData.DashColor), x => x.dashLevel++);
        Row(row++, "Kalkan", "Bir düşman vuruşunu emen kalkan",
            sh >= upgrades.shieldCosts.Length ? ShieldText(sh) + " (en yüksek)" : $"{ShieldText(sh)} → {ShieldText(sh + 1)}",
            sh, upgrades.shieldCosts.Length, UpgradeData.EachColorPrice(upgrades.shieldCosts, sh), x => x.shieldLevel++);
    }

    // "Kalp: 7 → 8" ya da son seviyede "Kalp: 8 (en yüksek)"
    private static string Values(string label, int now, int next, int level, int max, Func<int, string> fmt) =>
        level >= max ? $"{label}: {fmt(now)} (en yüksek)" : $"{label}: {fmt(now)} → {fmt(next)}";

    private static string ShieldText(int level) => level switch
    {
        0 => "yok",
        1 => "raund başında 1",
        2 => "1, 15 sn'de yenilenir",
        _ => "2, 15 sn'de yenilenir",
    };

    private void Row(int row, string name, string what, string values, int level, int max, Price price, Action<SaveData> apply)
    {
        var r = Ui.Rect(content, name, new Vector2(0, 1), new Vector2(12, -38 - row * (RowH + 3)), new Vector2(PanelW - 24, RowH));
        Ui.Image(r, null, new Color32(0x1C, 0x20, 0x33, 0xFF));

        Ui.Text(Ui.Rect(r, "Name", new Vector2(0, 0.5f), new Vector2(8, 7), new Vector2(90, 14)),
            name, 11, TextAlignmentOptions.Left).fontStyle = FontStyles.Bold;
        // Seviye kutucukları ve "2/3"
        for (int i = 0; i < max; i++)
            Ui.Image(Ui.Rect(r, "Pip" + i, new Vector2(0, 0.5f), new Vector2(8 + i * 9, -8), new Vector2(7, 5)),
                null, i < level ? Ui.White : Ui.Dark);
        Ui.Text(Ui.Rect(r, "Level", new Vector2(0, 0.5f), new Vector2(12 + max * 9, -8), new Vector2(30, 12)),
            $"{level}/{max}", 9, TextAlignmentOptions.Left, SoftText);

        // Ne işe yaradığı (soluk) ve değerler (beyaz)
        Ui.Text(Ui.Rect(r, "What", new Vector2(0, 0.5f), new Vector2(100, 7), new Vector2(260, 14)),
            what, 9, TextAlignmentOptions.Left, SoftText).textWrappingMode = TextWrappingModes.NoWrap;
        Ui.Text(Ui.Rect(r, "Values", new Vector2(0, 0.5f), new Vector2(100, -7), new Vector2(260, 14)),
            values, 9, TextAlignmentOptions.Left, Ui.White).textWrappingMode = TextWrappingModes.NoWrap;

        string label = price.Valid ? "Al · " + price.ToRichText() : "TAM";
        var b = Ui.Button(r, "Buy", new Vector2(1, 0.5f), new Vector2(-6, 0), new Vector2(112, 24), label, 10,
            () => GameState.Instance.TryPurchase(price, apply), price.Valid ? $"{name}: {values}" : null, SetTooltip);
        b.interactable = price.Valid && GameState.Instance.CanAfford(price);
    }

    private void SetTooltip(string text)
    {
        if (tooltip != null) tooltip.text = text;
    }
}
