using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Silah ağacı ekranı (GDD 7, 13): silah açma, silah geliştirmeleri, can ve hız.
// Düğümler kilitli (gri), açılabilir (beyaz çerçeve), açık (dolu). Üzerine gelince alt satırda etki ve maliyet yazar.
// Esc ile kapatma PauseMenu'de (Esc'nin tek sahibi orası).
public class WeaponTreeUI : MonoBehaviour
{
    [SerializeField] private UpgradeData upgrades;
    [SerializeField] private PlayerController player; // ekran açıkken oyuncu yürümesin

    public static bool IsOpen { get; private set; }

    static readonly Color LockedFill = new Color32(0x10, 0x11, 0x18, 0xFF);
    static readonly Color AvailableFill = new Color32(0x1C, 0x20, 0x33, 0xFF);
    static readonly Color OwnedFill = new Color32(0x34, 0x3A, 0x58, 0xFF);
    static readonly Color LockedText = new Color(0.45f, 0.45f, 0.5f);

    private RectTransform root;
    private RectTransform content;
    private TextMeshProUGUI xpText;
    private TextMeshProUGUI tooltip;

    private void Start()
    {
        root = Ui.Stretch(transform, "WeaponTree");
        Ui.Image(root, null, Ui.Dim, raycast: true);

        var panel = Ui.Rect(root, "Panel", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(560, 320));
        Ui.Image(panel, null, Ui.Panel);
        Ui.Border(panel.GetComponent<Image>(), Ui.Mid);

        Ui.Text(Ui.Rect(panel, "Title", new Vector2(0, 1), new Vector2(14, -10), new Vector2(250, 24)),
            "Silah Ağacı", 17, TextAlignmentOptions.Left).fontStyle = FontStyles.Bold;
        xpText = Ui.Text(Ui.Rect(panel, "Xp", new Vector2(1, 1), new Vector2(-14, -10), new Vector2(200, 24)),
            "", 17, TextAlignmentOptions.Right);
        xpText.fontStyle = FontStyles.Bold;

        tooltip = Ui.Text(Ui.Rect(panel, "Tooltip", new Vector2(0, 0), new Vector2(14, 10), new Vector2(420, 16)),
            "", 10, TextAlignmentOptions.Left, new Color(0.8f, 0.82f, 0.9f));
        Ui.Button(panel, "Close", new Vector2(1, 0), new Vector2(-14, 8), new Vector2(90, 20), "Kapat (Esc)", 10, Close);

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

    // İçerik her değişiklikte baştan kurulur: az sayıda düğüm var, basit kalsın.
    private void Refresh()
    {
        if (!IsOpen) return;
        foreach (Transform child in content) Destroy(child.gameObject);
        SetTooltip("");

        SaveData s = GameState.Instance.Data;
        xpText.text = "XP: " + s.xp;

        for (int i = 0; i < upgrades.weapons.Length; i++)
        {
            float x = 14 + i * 136;
            BuildNode(s, i, Ui.Rect(content, "Node" + i, new Vector2(0, 1), new Vector2(x, -42), new Vector2(122, 180)));
            if (i > 0)
                Ui.Text(Ui.Rect(content, "Arrow" + i, new Vector2(0, 1), new Vector2(x - 14, -120), new Vector2(14, 20)),
                    "→", 14, TextAlignmentOptions.Center);
        }

        BuildLevelRow(content, -236, $"Can: {upgrades.baseHearts + s.heartLevel} kalp", "Can", "Seviye başına +1 kalp",
            s.heartLevel, upgrades.heartCosts, d => d.heartLevel++);
        BuildLevelRow(content, -262, $"Hız: +%{Mathf.RoundToInt(upgrades.speedPerLevel * s.speedLevel * 100)}", "Hız",
            "Seviye başına +%10 hareket hızı", s.speedLevel, upgrades.speedCosts, d => d.speedLevel++);
    }

    private void BuildNode(SaveData s, int i, RectTransform node)
    {
        var data = upgrades.weapons[i];
        WeaponData w = data.weapon;
        bool owned = s.unlockedWeapons[i];
        bool canUnlock = !owned && (i == 0 || s.unlockedWeapons[i - 1]);
        Color text = owned || canUnlock ? Ui.White : LockedText;

        var bg = Ui.Image(node, null, owned ? OwnedFill : canUnlock ? AvailableFill : LockedFill);
        if (canUnlock) Ui.Border(bg, Ui.White);

        Ui.Text(Ui.Rect(node, "Name", new Vector2(0, 1), new Vector2(8, -6), new Vector2(110, 18)),
            w.displayName, 12, TextAlignmentOptions.Left, text).fontStyle = FontStyles.Bold;
        Ui.Text(Ui.Rect(node, "Stats", new Vector2(0, 1), new Vector2(8, -26), new Vector2(110, 40)),
            WeaponStats(w, s, i), 9, TextAlignmentOptions.TopLeft, text);

        if (!owned)
        {
            if (canUnlock)
            {
                var b = Ui.Button(node, "Unlock", new Vector2(0.5f, 1), new Vector2(0, -74), new Vector2(106, 22),
                    $"Aç ({data.unlockCost} XP)", 10, () =>
                    {
                        if (GameState.Instance.TryPurchase(data.unlockCost, d => d.unlockedWeapons[i] = true))
                            Sfx.Play(Sfx.Lib?.weaponUnlock);
                    },
                    $"{w.displayName} silahını açar: {data.unlockCost} XP", SetTooltip);
                b.interactable = s.xp >= data.unlockCost;
            }
            else
            {
                Ui.Text(Ui.Rect(node, "Locked", new Vector2(0, 1), new Vector2(8, -74), new Vector2(110, 30)),
                    $"Kilitli\nÖnce {upgrades.weapons[i - 1].weapon.displayName} ({data.unlockCost} XP)", 9,
                    TextAlignmentOptions.TopLeft, LockedText);
            }
            return;
        }

        Ui.Text(Ui.Rect(node, "Owned", new Vector2(0.5f, 1), new Vector2(0, -74), new Vector2(106, 22)),
            $"Açık  ·  tuş {i + 1}", 10, TextAlignmentOptions.Center, new Color32(0x9F, 0xE8, 0xAE, 0xFF));

        UpgradeButton(node, new Vector2(0, -104), "Hasar", "Seviye başına +%25 hasar",
            s.damageLevels[i], upgrades.damageCosts, d => d.damageLevels[i]++);
        UpgradeButton(node, new Vector2(0, -132), "Atış hızı", "Seviye başına atış aralığı -%15",
            s.rateLevels[i], upgrades.rateCosts, d => d.rateLevels[i]++);
    }

    private string WeaponStats(WeaponData w, SaveData s, int i)
    {
        float dmg = w.damage * upgrades.DamageMultiplier(s.damageLevels[i]);
        float interval = w.fireInterval * upgrades.IntervalMultiplier(s.rateLevels[i]);
        string shots = w.projectiles > 1 ? $"{w.projectiles} x " : "";
        string pierce = w.maxHits > 1 ? $"\n{w.maxHits} düşmanı deler" : "";
        return $"Hasar {shots}{dmg:0.#}\nAralık {interval:0.##} sn{pierce}";
    }

    private void UpgradeButton(RectTransform parent, Vector2 pos, string name, string effect, int level, int[] costs, Action<SaveData> apply)
    {
        int cost = UpgradeData.NextCost(costs, level);
        string label = cost < 0 ? $"{name} {level}/{costs.Length} (tam)" : $"{name} {level}/{costs.Length} · {cost} XP";
        string tip = cost < 0 ? $"{effect}. Son seviyede." : $"{effect}. Sonraki seviye: {cost} XP";
        var b = Ui.Button(parent, name, new Vector2(0.5f, 1), pos, new Vector2(106, 22), label, 9,
            () => GameState.Instance.TryPurchase(cost, apply), tip, SetTooltip);
        b.interactable = cost >= 0 && GameState.Instance.Xp >= cost;
    }

    private void BuildLevelRow(RectTransform parent, float y, string current, string name, string effect, int level, int[] costs, Action<SaveData> apply)
    {
        Ui.Text(Ui.Rect(parent, name + "Label", new Vector2(0, 1), new Vector2(14, y), new Vector2(110, 22)),
            current, 12, TextAlignmentOptions.Left).fontStyle = FontStyles.Bold;
        int cost = UpgradeData.NextCost(costs, level);
        string label = cost < 0 ? $"{name} {level}/{costs.Length} (tam)" : $"{name} {level}/{costs.Length} · {cost} XP";
        string tip = cost < 0 ? $"{effect}. Son seviyede." : $"{effect}. Sonraki seviye: {cost} XP";
        var b = Ui.Button(parent, name + "Buy", new Vector2(0, 1), new Vector2(128, y), new Vector2(160, 22), label, 10,
            () => GameState.Instance.TryPurchase(cost, apply), tip, SetTooltip);
        b.interactable = cost >= 0 && GameState.Instance.Xp >= cost;
    }

    private void SetTooltip(string text)
    {
        if (tooltip != null) tooltip.text = text;
    }
}
