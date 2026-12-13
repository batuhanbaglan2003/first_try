using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Silah masası ekranı (GDD 7, 13): silah açma, silah geliştirmeleri, tura götürülecek 2 renkli silahın seçimi
// ve ek yükseltmeler. Bütün fiyatlar renkli orb'la, cüzdandan ödenir.
// Öğeler kilitli (gri), alınabilir (beyaz çerçeve), alındı (dolu). Üzerine gelince alt satırda etki yazar.
// Esc ile kapatma PauseMenu'de (Esc'nin tek sahibi orası).
public class WeaponTreeUI : MonoBehaviour
{
    [SerializeField] private UpgradeData upgrades;
    [SerializeField] private PlayerController player; // ekran açıkken oyuncu yürümesin

    public static bool IsOpen { get; private set; }

    static readonly Color LockedFill = new Color32(0x10, 0x11, 0x18, 0xFF);
    static readonly Color OwnedFill = new Color32(0x1C, 0x20, 0x33, 0xFF);
    static readonly Color LoadoutFill = new Color32(0x34, 0x3A, 0x58, 0xFF);
    static readonly Color LockedText = new Color(0.45f, 0.45f, 0.5f);

    const float CardW = 108f, CardH = 200f, CardGap = 6f;

    private RectTransform root;
    private RectTransform content;
    private TextMeshProUGUI walletText;
    private TextMeshProUGUI tooltip;

    private void Start()
    {
        root = Ui.Stretch(transform, "WeaponTree");
        Ui.Image(root, null, Ui.Dim, raycast: true);

        var panel = Ui.Rect(root, "Panel", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(600, 330));
        Ui.Image(panel, null, Ui.Panel);
        Ui.Border(panel.GetComponent<Image>(), Ui.Mid);

        Ui.Text(Ui.Rect(panel, "Title", new Vector2(0, 1), new Vector2(12, -8), new Vector2(250, 24)),
            "Silah Masası", 17, TextAlignmentOptions.Left).fontStyle = FontStyles.Bold;
        walletText = Ui.Text(Ui.Rect(panel, "Wallet", new Vector2(1, 1), new Vector2(-12, -8), new Vector2(300, 24)),
            "", 17, TextAlignmentOptions.Right);
        walletText.fontStyle = FontStyles.Bold;
        walletText.textWrappingMode = TextWrappingModes.NoWrap;

        tooltip = Ui.Text(Ui.Rect(panel, "Tooltip", new Vector2(0, 0), new Vector2(12, 10), new Vector2(460, 16)),
            "", 10, TextAlignmentOptions.Left, new Color(0.8f, 0.82f, 0.9f));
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

    // İçerik her değişiklikte baştan kurulur: az sayıda öğe var, basit kalsın.
    private void Refresh()
    {
        if (!IsOpen) return;
        foreach (Transform child in content) Destroy(child.gameObject);
        SetTooltip("");

        SaveData s = GameState.Instance.Data;
        walletText.text = "Cüzdan  " + WalletText(s);

        for (int i = 0; i < upgrades.weapons.Length; i++)
            BuildCard(s, i, Ui.Rect(content, "Weapon" + i, new Vector2(0, 1),
                new Vector2(12 + i * (CardW + CardGap), -36), new Vector2(CardW, CardH)));

        // Ek yükseltmeler (GDD 7.3)
        float y = -246, w = 141;
        LevelButton(new Vector2(12, y), w, "Can", $"Seviye başına +1 kalp (şu an {upgrades.baseHearts + s.heartLevel})",
            s.heartLevel, upgrades.heartCosts, UpgradeData.HeartColor, d => d.heartLevel++);
        LevelButton(new Vector2(12 + (w + 6), y), w, "Hız", "Seviye başına +%10 hareket hızı",
            s.speedLevel, upgrades.speedCosts, UpgradeData.SpeedColor, d => d.speedLevel++);
        LevelButton(new Vector2(12 + 2 * (w + 6), y), w, "Çekim", "Seviye başına orb çekim yarıçapı +0,5 birim",
            s.magnetLevel, upgrades.magnetCosts, UpgradeData.MagnetColor, d => d.magnetLevel++);
        LevelButton(new Vector2(12 + 3 * (w + 6), y), w, "Atılma", "Seviye başına atılma beklemesi -0,15 sn",
            s.dashLevel, upgrades.dashCosts, UpgradeData.DashColor, d => d.dashLevel++);
    }

    private static string WalletText(SaveData s)
    {
        string t = "";
        for (int i = 0; i < 4; i++)
            t += $"<color=#{ColorUtility.ToHtmlStringRGB(((EnemyColor)i).ToColor())}>{s.wallet[i]}</color>  ";
        return t.TrimEnd();
    }

    private void BuildCard(SaveData s, int i, RectTransform card)
    {
        var node = upgrades.weapons[i];
        WeaponData w = node.weapon;
        bool owned = s.unlockedWeapons[i];
        bool inLoadout = GameState.Instance.InLoadout(i);
        Color text = owned ? Ui.White : LockedText;

        var bg = Ui.Image(card, null, !owned ? LockedFill : inLoadout ? LoadoutFill : OwnedFill);
        Ui.Border(bg, owned ? w.DisplayColor : Ui.Mid);

        Ui.Text(Ui.Rect(card, "Name", new Vector2(0, 1), new Vector2(7, -5), new Vector2(98, 18)),
            w.displayName, 12, TextAlignmentOptions.Left, owned ? w.DisplayColor : LockedText).fontStyle = FontStyles.Bold;
        Ui.Text(Ui.Rect(card, "Stats", new Vector2(0, 1), new Vector2(7, -24), new Vector2(98, 62)),
            WeaponStats(w, s, i), 9, TextAlignmentOptions.TopLeft, text);

        var middle = new Vector2(0, -92);
        if (!w.colored)
        {
            Ui.Text(Ui.Rect(card, "Always", new Vector2(0.5f, 1), middle, new Vector2(98, 22)),
                "Hep elde · tuş 1", 10, TextAlignmentOptions.Center, new Color32(0x9F, 0xE8, 0xAE, 0xFF));
        }
        else if (!owned)
        {
            var price = Price.Of(w.color, node.unlockCost);
            var b = Ui.Button(card, "Unlock", new Vector2(0.5f, 1), middle, new Vector2(98, 22),
                "Aç · " + price.ToRichText(), 10, () =>
                {
                    if (GameState.Instance.TryPurchase(price, d => d.unlockedWeapons[i] = true))
                    {
                        Sfx.Play(Sfx.Lib?.weaponUnlock);
                        // Boş yer varsa yeni silah hemen tura eklenir
                        var l = GameState.Instance.Data.loadout;
                        if (l[0] < 0 || l[1] < 0) GameState.Instance.ToggleLoadout(i);
                    }
                },
                $"{w.displayName} silahını açar", SetTooltip);
            b.interactable = GameState.Instance.CanAfford(price);
            return; // kilitli silahın geliştirmesi görünmez
        }
        else
        {
            Ui.Button(card, "Loadout", new Vector2(0.5f, 1), middle, new Vector2(98, 22),
                inLoadout ? "TURADA" : "Tura götür", 10, () => GameState.Instance.ToggleLoadout(i),
                inLoadout ? "Tıkla: turdan çıkar" : "Tura en fazla 2 renkli silah götürülür. İkisi doluysa ilk seçilen çıkar.",
                SetTooltip);
        }

        UpgradeButton(card, new Vector2(0, -120), "Hasar", "Seviye başına +%25 hasar",
            s.damageLevels[i], upgrades.damageCosts, i, d => d.damageLevels[i]++);
        UpgradeButton(card, new Vector2(0, -146), "Hız", "Seviye başına atış aralığı -%12",
            s.rateLevels[i], upgrades.rateCosts, i, d => d.rateLevels[i]++);
        if (w.colored)
            UpgradeButton(card, new Vector2(0, -172), "Verim", "Seviye başına 1 orb'dan %50 daha fazla atış",
                s.efficiencyLevels[i], upgrades.efficiencyCosts, i, d => d.efficiencyLevels[i]++);
    }

    private string WeaponStats(WeaponData w, SaveData s, int i)
    {
        float dmg = w.damage * upgrades.DamageMultiplier(s.damageLevels[i]);
        float interval = w.fireInterval * upgrades.IntervalMultiplier(s.rateLevels[i]);
        string shots = w.projectiles > 1 ? $"{w.projectiles} x " : "";
        string extra = w.maxHits > 1 ? $"\n{w.maxHits} düşmanı deler"
                     : w.explosionRadius > 0f ? $"\n{w.explosionRadius:0.#} birim patlama" : "";
        string ammo = w.colored
            ? $"\n1 orb = {Mathf.Max(1, Mathf.RoundToInt(w.shotsPerOrb * upgrades.EfficiencyMultiplier(s.efficiencyLevels[i])))} atış"
            : "\nMermi sınırsız";
        return $"Hasar {shots}{dmg:0.#}\nAralık {interval:0.##} sn{extra}{ammo}";
    }

    private void UpgradeButton(RectTransform parent, Vector2 pos, string name, string effect, int level, int[] costs, int weaponIndex, Action<SaveData> apply)
    {
        int max = upgrades.weapons[weaponIndex].weapon.colored ? costs.Length : Mathf.Min(costs.Length, upgrades.baseWeaponCosts.Length);
        Price price = level >= max ? Price.None : upgrades.WeaponUpgradePrice(weaponIndex, costs, level);
        string label = price.Valid ? $"{name} {level}/{max} · {price.ToRichText()}" : $"{name} {level}/{max} (tam)";
        string tip = !price.Valid ? $"{effect}. Son seviyede."
                   : upgrades.weapons[weaponIndex].weapon.colored ? effect : $"{effect}. Her renkten {price[0]} orb.";
        var b = Ui.Button(parent, name, new Vector2(0.5f, 1), pos, new Vector2(98, 22), label, 9,
            () => GameState.Instance.TryPurchase(price, apply), tip, SetTooltip);
        b.interactable = price.Valid && GameState.Instance.CanAfford(price);
    }

    private void LevelButton(Vector2 pos, float width, string name, string effect, int level, int[] costs, EnemyColor color, Action<SaveData> apply)
    {
        Price price = UpgradeData.LevelPrice(costs, level, color);
        string label = price.Valid ? $"{name} {level}/{costs.Length} · {price.ToRichText()}" : $"{name} {level}/{costs.Length} (tam)";
        string tip = price.Valid ? effect : $"{effect}. Son seviyede.";
        var b = Ui.Button(content, name + "Buy", new Vector2(0, 1), pos, new Vector2(width, 22), label, 10,
            () => GameState.Instance.TryPurchase(price, apply), tip, SetTooltip);
        b.interactable = price.Valid && GameState.Instance.CanAfford(price);
    }

    private void SetTooltip(string text)
    {
        if (tooltip != null) tooltip.text = text;
    }
}
