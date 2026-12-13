using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Silah standı ekranı (GDD 7.1, 7.2, 7.4, 13): solda 13 silahın ızgarası (üstte temel silah, altında
// her renk bir sütun, 3 sıra), sağda seçili silahın ayrıntısı: açma, tura götürme ve geliştirmeler.
// Bütün fiyatlar renkli orb'la, cüzdandan ödenir. Esc ile kapatma PauseMenu'de.
public class WeaponTreeUI : MonoBehaviour
{
    [SerializeField] private UpgradeData upgrades;
    [SerializeField] private PlayerController player; // ekran açıkken oyuncu yürümesin

    public static bool IsOpen { get; private set; }

    static readonly Color LockedFill = new Color32(0x10, 0x11, 0x18, 0xFF);
    static readonly Color OwnedFill = new Color32(0x1C, 0x20, 0x33, 0xFF);
    static readonly Color LoadoutFill = new Color32(0x34, 0x3A, 0x58, 0xFF);
    static readonly Color LockedText = new Color(0.45f, 0.45f, 0.5f);
    static readonly Color SoftText = new Color(0.8f, 0.82f, 0.9f);

    const float TileW = 76f, TileH = 54f, TileGap = 4f, GridX = 12f, GridY = -34f;
    const float DetailX = 344f, DetailW = 244f;

    // Izgaradaki yerler: [sıra, renk sütunu] -> silah sırası (SaveData ile aynı)
    static readonly int[,] Grid = { { 1, 2, 3, 4 }, { 5, 6, 7, 8 }, { 9, 10, 11, 12 } };

    private RectTransform root;
    private RectTransform content;
    private TextMeshProUGUI walletText;
    private TextMeshProUGUI tooltip;
    private int selected = 1;

    private void Start()
    {
        root = Ui.Stretch(transform, "WeaponTree");
        Ui.Image(root, null, Ui.Dim, raycast: true);

        var panel = Ui.Rect(root, "Panel", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(600, 330));
        Ui.Image(panel, null, Ui.Panel);
        Ui.Border(panel.GetComponent<Image>(), Ui.Mid);

        Ui.Text(Ui.Rect(panel, "Title", new Vector2(0, 1), new Vector2(12, -6), new Vector2(250, 24)),
            "Silah Standı", 17, TextAlignmentOptions.Left).fontStyle = FontStyles.Bold;
        walletText = Ui.Text(Ui.Rect(panel, "Wallet", new Vector2(1, 1), new Vector2(-12, -6), new Vector2(300, 24)),
            "", 17, TextAlignmentOptions.Right);
        walletText.fontStyle = FontStyles.Bold;
        walletText.textWrappingMode = TextWrappingModes.NoWrap;

        tooltip = Ui.Text(Ui.Rect(panel, "Tooltip", new Vector2(0, 0), new Vector2(12, 10), new Vector2(460, 16)),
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
        selected = 1;
        foreach (int w in GameState.Instance.Data.loadout)
            if (w > 0) { selected = w; break; }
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
        int count = Mathf.Min(upgrades.weapons.Length, SaveData.MaxWeapons);
        if (selected < 0 || selected >= count) selected = 0;

        // Temel silah: ızgaranın üstünde tek uzun satır
        float gridW = 4 * TileW + 3 * TileGap;
        BuildTile(s, 0, Ui.Rect(content, "Weapon0", new Vector2(0, 1), new Vector2(GridX, GridY), new Vector2(gridW, 22)), true);

        // Renk sütunlarının başlıkları
        for (int c = 0; c < 4; c++)
        {
            var color = (EnemyColor)c;
            Ui.Text(Ui.Rect(content, "Head" + c, new Vector2(0, 1), new Vector2(GridX + c * (TileW + TileGap), GridY - 26), new Vector2(TileW, 12)),
                ColorName(color), 9, TextAlignmentOptions.Center, color.ToColor());
        }
        for (int row = 0; row < 3; row++)
            for (int c = 0; c < 4; c++)
            {
                int i = Grid[row, c];
                if (i >= count) continue;
                BuildTile(s, i, Ui.Rect(content, "Weapon" + i, new Vector2(0, 1),
                    new Vector2(GridX + c * (TileW + TileGap), GridY - 40 - row * (TileH + TileGap)), new Vector2(TileW, TileH)), false);
            }

        BuildDetail(s, selected);
    }

    private static string ColorName(EnemyColor c) => c switch
    {
        EnemyColor.Red => "Kırmızı · yakın",
        EnemyColor.Blue => "Mavi · hassas",
        EnemyColor.Yellow => "Sarı · seri",
        _ => "Yeşil · alan",
    };

    private static string WalletText(SaveData s)
    {
        string t = "";
        for (int i = 0; i < 4; i++)
            t += $"<color=#{ColorUtility.ToHtmlStringRGB(((EnemyColor)i).ToColor())}>{s.wallet[i]}</color>  ";
        return t.TrimEnd();
    }

    // Izgaradaki küçük kart: ad ve durum (kilitli + fiyat / açık / turada). Tıklayınca ayrıntı sağda açılır.
    private void BuildTile(SaveData s, int i, RectTransform tile, bool wide)
    {
        var node = upgrades.weapons[i];
        WeaponData w = node.weapon;
        bool owned = s.unlockedWeapons[i];
        bool inLoadout = GameState.Instance.InLoadout(i);

        var img = Ui.Image(tile, null, !owned ? LockedFill : inLoadout ? LoadoutFill : OwnedFill, raycast: true);
        Ui.Border(img, i == selected ? Ui.White : owned ? w.DisplayColor : Ui.Mid, i == selected ? 2f : 1f);
        var button = tile.gameObject.AddComponent<Button>();
        button.targetGraphic = img;
        int index = i;
        button.onClick.AddListener(() =>
        {
            Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
            selected = index;
            Refresh();
        });

        string status = !w.colored ? "Hep elde · tuş 1"
                      : inLoadout ? "TURADA"
                      : owned ? "Açık"
                      : "Kilitli · " + Price.Of(w.color, node.unlockCost).ToRichText();
        if (wide)
        {
            Ui.Text(Ui.Rect(tile, "Name", new Vector2(0, 0.5f), new Vector2(6, 0), new Vector2(150, 16)),
                w.displayName, 11, TextAlignmentOptions.Left, Ui.White).fontStyle = FontStyles.Bold;
            Ui.Text(Ui.Rect(tile, "Status", new Vector2(1, 0.5f), new Vector2(-6, 0), new Vector2(150, 16)),
                status, 9, TextAlignmentOptions.Right, new Color32(0x9F, 0xE8, 0xAE, 0xFF));
            return;
        }
        var name = Ui.Text(Ui.Rect(tile, "Name", new Vector2(0.5f, 1), new Vector2(0, -4), new Vector2(TileW - 6, 28)),
            w.displayName, 9, TextAlignmentOptions.Top, owned ? w.DisplayColor : LockedText);
        name.fontStyle = FontStyles.Bold;
        Ui.Text(Ui.Rect(tile, "Status", new Vector2(0.5f, 0), new Vector2(0, 4), new Vector2(TileW - 4, 14)),
            status, 9, TextAlignmentOptions.Bottom, inLoadout ? Ui.White : owned ? SoftText : LockedText).textWrappingMode = TextWrappingModes.NoWrap;
    }

    // Sağdaki ayrıntı: ad, açıklama, değerler, açma ya da tura götürme, geliştirmeler
    private void BuildDetail(SaveData s, int i)
    {
        var node = upgrades.weapons[i];
        WeaponData w = node.weapon;
        bool owned = s.unlockedWeapons[i];
        bool inLoadout = GameState.Instance.InLoadout(i);

        var area = Ui.Rect(content, "Detail", new Vector2(0, 1), new Vector2(DetailX, GridY), new Vector2(DetailW, 262));
        Ui.Border(Ui.Image(area, null, OwnedFill), owned ? w.DisplayColor : Ui.Mid);

        Ui.Text(Ui.Rect(area, "Name", new Vector2(0, 1), new Vector2(8, -6), new Vector2(DetailW - 16, 22)),
            w.displayName, 16, TextAlignmentOptions.Left, w.DisplayColor).fontStyle = FontStyles.Bold;
        Ui.Text(Ui.Rect(area, "Desc", new Vector2(0, 1), new Vector2(8, -30), new Vector2(DetailW - 16, 30)),
            w.description, 9, TextAlignmentOptions.TopLeft, SoftText);
        Ui.Text(Ui.Rect(area, "Stats", new Vector2(0, 1), new Vector2(8, -62), new Vector2(DetailW - 16, 56)),
            WeaponStats(w, s, i), 9, TextAlignmentOptions.TopLeft, owned ? Ui.White : LockedText);

        float y = -122;
        var middle = new Vector2(0, y);
        const float bw = 200f;
        if (!w.colored)
        {
            Ui.Text(Ui.Rect(area, "Always", new Vector2(0.5f, 1), middle, new Vector2(bw, 22)),
                "Hep elde · tuş 1", 10, TextAlignmentOptions.Center, new Color32(0x9F, 0xE8, 0xAE, 0xFF));
        }
        else if (!owned)
        {
            var price = Price.Of(w.color, node.unlockCost);
            var b = Ui.Button(area, "Unlock", new Vector2(0.5f, 1), middle, new Vector2(bw, 24),
                "Aç · " + price.ToRichText(), 11, () =>
                {
                    if (GameState.Instance.TryPurchase(price, d => d.unlockedWeapons[i] = true))
                    {
                        Sfx.Play(Sfx.Lib?.weaponUnlock);
                        // O renkte seçili silah yoksa yeni silah hemen tura eklenir
                        if (GameState.Instance.LoadoutOf(w.color) < 0) GameState.Instance.ToggleLoadout(i);
                    }
                },
                $"{w.displayName} silahını açar", SetTooltip);
            b.interactable = GameState.Instance.CanAfford(price);
            BuildLoadoutLine(area, s);
            return; // kilitli silahın geliştirmesi görünmez
        }
        else
        {
            Ui.Button(area, "Loadout", new Vector2(0.5f, 1), middle, new Vector2(bw, 24),
                inLoadout ? "TURADA (çıkar)" : "Tura götür", 11, () => GameState.Instance.ToggleLoadout(i),
                inLoadout ? "Tıkla: turdan çıkar, bu renk boş kalır" : "Her renkten tura bir silah götürülür. Bu renkte seçili silahın yerine geçer.",
                SetTooltip);
        }

        UpgradeButton(area, new Vector2(0, y - 30), "Hasar", "Seviye başına +%25 hasar",
            s.damageLevels[i], upgrades.damageCosts, i, d => d.damageLevels[i]++);
        UpgradeButton(area, new Vector2(0, y - 56), "Hız", "Seviye başına atış aralığı -%12",
            s.rateLevels[i], upgrades.rateCosts, i, d => d.rateLevels[i]++);
        if (w.colored)
            UpgradeButton(area, new Vector2(0, y - 82), "Verim", "Seviye başına 1 orb'dan %50 daha fazla atış",
                s.efficiencyLevels[i], upgrades.efficiencyCosts, i, d => d.efficiencyLevels[i]++);
        BuildLoadoutLine(area, s);
    }

    private void BuildLoadoutLine(RectTransform area, SaveData s)
    {
        // Her renk kendi renginde: "Turada: Üçlü Atış · Sniper · boş · Bomba Atar"
        string t = "Turada: ";
        for (int c = 0; c < 4; c++)
        {
            int w = s.loadout[c];
            string name = w > 0 ? upgrades.weapons[w].weapon.displayName : "boş";
            if (c > 0) t += " · ";
            t += $"<color=#{ColorUtility.ToHtmlStringRGB(((EnemyColor)c).ToColor())}>{name}</color>";
        }
        Ui.Text(Ui.Rect(area, "Loadout", new Vector2(0, 0), new Vector2(8, 4), new Vector2(DetailW - 16, 24)),
            t, 9, TextAlignmentOptions.BottomLeft, SoftText);
    }

    private string WeaponStats(WeaponData w, SaveData s, int i)
    {
        float dmg = w.damage * upgrades.DamageMultiplier(s.damageLevels[i]);
        float interval = w.fireInterval * upgrades.IntervalMultiplier(s.rateLevels[i]);
        string shots = w.projectiles > 1 ? $"{w.projectiles} x " : "";
        string rate = w.kind == WeaponKind.Beam ? $"Hasar {dmg:0.#} / {interval:0.##} sn (sürekli)" : $"Hasar {shots}{dmg:0.#} · aralık {interval:0.##} sn";
        string ammo = w.colored
            ? $"1 orb = {Mathf.Max(1, Mathf.RoundToInt(w.shotsPerOrb * upgrades.EfficiencyMultiplier(s.efficiencyLevels[i])))} atış"
            : "Mermi sınırsız";
        return $"{rate}\n{ammo}";
    }

    private void UpgradeButton(RectTransform parent, Vector2 pos, string name, string effect, int level, int[] costs, int weaponIndex, Action<SaveData> apply)
    {
        int max = upgrades.weapons[weaponIndex].weapon.colored ? costs.Length : Mathf.Min(costs.Length, upgrades.baseWeaponCosts.Length);
        Price price = level >= max ? Price.None : upgrades.WeaponUpgradePrice(weaponIndex, costs, level);
        string label = price.Valid ? $"{name} {level}/{max} · {price.ToRichText()}" : $"{name} {level}/{max} (tam)";
        string tip = !price.Valid ? $"{effect}. Son seviyede."
                   : upgrades.weapons[weaponIndex].weapon.colored ? effect : $"{effect}. Her renkten {price[0]} orb.";
        var b = Ui.Button(parent, name, new Vector2(0.5f, 1), pos, new Vector2(200, 22), label, 10,
            () => GameState.Instance.TryPurchase(price, apply), tip, SetTooltip);
        b.interactable = price.Valid && GameState.Instance.CanAfford(price);
    }

    private void SetTooltip(string text)
    {
        if (tooltip != null) tooltip.text = text;
    }
}
