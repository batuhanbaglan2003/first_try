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

    public static bool IsOpen { get; private set; }

    static readonly Color SoftText = new Color(0.8f, 0.82f, 0.9f);
    const float PanelW = 500f, PanelH = 250f, RowH = 34f;

    private RectTransform root;
    private RectTransform content;
    private TextMeshProUGUI walletText;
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
        walletText = Ui.Text(Ui.Rect(panel, "Wallet", new Vector2(1, 1), new Vector2(-12, -8), new Vector2(240, 20)),
            "", 14, TextAlignmentOptions.Right);
        walletText.fontStyle = FontStyles.Bold;
        walletText.textWrappingMode = TextWrappingModes.NoWrap;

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

        string w = "";
        for (int i = 0; i < 4; i++)
            w += $"<color=#{ColorUtility.ToHtmlStringRGB(((EnemyColor)i).ToColor())}>{s.wallet[i]}</color>  ";
        walletText.text = w.TrimEnd();

        int row = 0;
        Row(row++, "Can", $"+1 kalp (şu an {upgrades.baseHearts + s.heartLevel})", s.heartLevel, upgrades.heartCosts.Length,
            UpgradeData.LevelPrice(upgrades.heartCosts, s.heartLevel, UpgradeData.HeartColor), d => d.heartLevel++);
        Row(row++, "Hız", "+%10 hareket hızı", s.speedLevel, upgrades.speedCosts.Length,
            UpgradeData.LevelPrice(upgrades.speedCosts, s.speedLevel, UpgradeData.SpeedColor), d => d.speedLevel++);
        Row(row++, "Çekim", "Orb çekim yarıçapı +0,5 birim", s.magnetLevel, upgrades.magnetCosts.Length,
            UpgradeData.LevelPrice(upgrades.magnetCosts, s.magnetLevel, UpgradeData.MagnetColor), d => d.magnetLevel++);
        Row(row++, "Atılma", "Atılma beklemesi -0,15 sn", s.dashLevel, upgrades.dashCosts.Length,
            UpgradeData.LevelPrice(upgrades.dashCosts, s.dashLevel, UpgradeData.DashColor), d => d.dashLevel++);
        Row(row++, "Kalkan", ShieldText(s.shieldLevel), s.shieldLevel, upgrades.shieldCosts.Length,
            UpgradeData.EachColorPrice(upgrades.shieldCosts, s.shieldLevel), d => d.shieldLevel++);
    }

    private static string ShieldText(int level) => level switch
    {
        0 => "Raund başında bir vuruşu emen kalkan",
        1 => "Kırılan kalkan 15 sn sonra yenilenir",
        2 => "Raund başında 2 kalkan",
        _ => "Raund başında 2 kalkan, 15 sn'de yenilenir",
    };

    private void Row(int row, string name, string effect, int level, int max, Price price, Action<SaveData> apply)
    {
        var r = Ui.Rect(content, name, new Vector2(0, 1), new Vector2(12, -36 - row * (RowH + 2)), new Vector2(PanelW - 24, RowH));
        Ui.Image(r, null, new Color32(0x1C, 0x20, 0x33, 0xFF));

        Ui.Text(Ui.Rect(r, "Name", new Vector2(0, 0.5f), new Vector2(8, 6), new Vector2(120, 14)),
            name, 11, TextAlignmentOptions.Left).fontStyle = FontStyles.Bold;
        // Seviye kutucukları
        for (int i = 0; i < max; i++)
            Ui.Image(Ui.Rect(r, "Pip" + i, new Vector2(0, 0.5f), new Vector2(8 + i * 9, -8), new Vector2(7, 5)),
                null, i < level ? Ui.White : Ui.Dark);
        Ui.Text(Ui.Rect(r, "Effect", new Vector2(0, 0.5f), new Vector2(80, 0), new Vector2(190, 28)),
            price.Valid ? effect : "Son seviyede", 9, TextAlignmentOptions.Left, SoftText);

        string label = price.Valid ? price.ToRichText() : "TAM";
        var b = Ui.Button(r, "Buy", new Vector2(1, 0.5f), new Vector2(-6, 0), new Vector2(120, 22), label, 10,
            () => GameState.Instance.TryPurchase(price, apply), price.Valid ? $"{name}: {effect}" : null, SetTooltip);
        b.interactable = price.Valid && GameState.Instance.CanAfford(price);
    }

    private void SetTooltip(string text)
    {
        if (tooltip != null) tooltip.text = text;
    }
}
