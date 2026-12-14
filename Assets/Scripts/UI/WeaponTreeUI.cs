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
    [SerializeField] private Sprite orbIcon;

    public static bool IsOpen { get; private set; }

    static readonly Color LockedFill = new Color32(0x10, 0x11, 0x18, 0xFF);
    static readonly Color OwnedFill = new Color32(0x1C, 0x20, 0x33, 0xFF);
    static readonly Color LoadoutFill = new Color32(0x34, 0x3A, 0x58, 0xFF);
    static readonly Color LockedText = new Color(0.45f, 0.45f, 0.5f);
    static readonly Color SoftText = new Color(0.8f, 0.82f, 0.9f);

    const float TileW = 76f, TileH = 54f, TileGap = 4f, GridX = 12f, GridY = -44f;
    const float DetailX = 344f, DetailW = 244f, DetailH = 272f;

    // Izgaradaki yerler: [sıra, renk sütunu] -> silah sırası (SaveData ile aynı)
    static readonly int[,] Grid = { { 1, 2, 3, 4 }, { 5, 6, 7, 8 }, { 9, 10, 11, 12 } };

    private RectTransform root;
    private RectTransform content;
    private WalletView wallet;
    private TextMeshProUGUI tooltip;
    private int selected = 1;

    private void Start()
    {
        root = Ui.Stretch(transform, "WeaponTree");
        Ui.Image(root, null, Ui.Dim, raycast: true);

        var panel = Ui.Rect(root, "Panel", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(600, 348));
        Ui.Image(panel, null, Ui.Panel);
        Ui.Border(panel.GetComponent<Image>(), Ui.Mid);

        Ui.Text(Ui.Rect(panel, "Title", new Vector2(0, 1), new Vector2(12, -6), new Vector2(250, 24)),
            Loc.T("Silah Standı", "Weapon Stand"), 17, TextAlignmentOptions.Left).fontStyle = FontStyles.Bold;
        wallet = new WalletView(panel, orbIcon, new Vector2(1, 1), new Vector2(-12, -10), 50f, 12f);

        tooltip = Ui.Text(Ui.Rect(panel, "Tooltip", new Vector2(0, 0), new Vector2(12, 10), new Vector2(460, 16)),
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
        wallet.SetAll(s.wallet);
        int count = Mathf.Min(upgrades.weapons.Length, SaveData.MaxWeapons);
        if (selected < 0 || selected >= count) selected = 0;

        // Temel silah: ızgaranın üstünde tek uzun satır
        float gridW = 4 * TileW + 3 * TileGap;
        BuildTile(s, 0, Ui.Rect(content, "Weapon0", new Vector2(0, 1), new Vector2(GridX, GridY), new Vector2(gridW, 22)), true);

        // Renk sütunlarının başlıkları
        for (int c = 0; c < 4; c++)
        {
            var color = (EnemyColor)c;
            Ui.Text(Ui.Rect(content, "Head" + c, new Vector2(0, 1), new Vector2(GridX + c * (TileW + TileGap), GridY - 30), new Vector2(TileW, 12)),
                ColorName(color), 9, TextAlignmentOptions.Center, color.ToColor());
        }
        for (int row = 0; row < 3; row++)
            for (int c = 0; c < 4; c++)
            {
                int i = Grid[row, c];
                if (i >= count) continue;
                BuildTile(s, i, Ui.Rect(content, "Weapon" + i, new Vector2(0, 1),
                    new Vector2(GridX + c * (TileW + TileGap), GridY - 46 - row * (TileH + TileGap)), new Vector2(TileW, TileH)), false);
            }

        BuildLoadoutStrip(s, GridY - 46 - 3 * (TileH + TileGap) - 6);
        BuildDetail(s, selected);
    }

    private static string ColorName(EnemyColor c) => c switch
    {
        EnemyColor.Red => Loc.T("Kırmızı · yakın", "Red · close"),
        EnemyColor.Blue => Loc.T("Mavi · hassas", "Blue · precise"),
        EnemyColor.Yellow => Loc.T("Sarı · seri", "Yellow · rapid"),
        _ => Loc.T("Yeşil · alan", "Green · area"),
    };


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

        string status = !w.colored ? Loc.T("Hep elde · tuş 1", "Always equipped · key 1")
                      : inLoadout ? Loc.T("TURADA", "EQUIPPED")
                      : owned ? Loc.T("Açık", "Unlocked")
                      : Loc.T("Kilitli · ", "Locked · ") + Price.Of(w.color, node.unlockCost).ToRichText();
        if (wide)
        {
            Ui.Text(Ui.Rect(tile, "Name", new Vector2(0, 0.5f), new Vector2(6, 0), new Vector2(150, 16)),
                w.Name, 11, TextAlignmentOptions.Left, Ui.White).fontStyle = FontStyles.Bold;
            Ui.Text(Ui.Rect(tile, "Status", new Vector2(1, 0.5f), new Vector2(-6, 0), new Vector2(150, 16)),
                status, 9, TextAlignmentOptions.Right, new Color32(0x9F, 0xE8, 0xAE, 0xFF));
            return;
        }
        var name = Ui.Text(Ui.Rect(tile, "Name", new Vector2(0.5f, 1), new Vector2(0, -4), new Vector2(TileW - 6, 28)),
            w.Name, 9, TextAlignmentOptions.Top, owned ? w.DisplayColor : LockedText);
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

        var area = Ui.Rect(content, "Detail", new Vector2(0, 1), new Vector2(DetailX, GridY), new Vector2(DetailW, DetailH));
        Ui.Border(Ui.Image(area, null, OwnedFill), owned ? w.DisplayColor : Ui.Mid);

        // Ad, altında boşlukla açıklama, sonra ince çizgi ve sayılar
        Ui.Text(Ui.Rect(area, "Name", new Vector2(0, 1), new Vector2(10, -8), new Vector2(DetailW - 20, 22)),
            w.Name, 16, TextAlignmentOptions.Left, w.DisplayColor).fontStyle = FontStyles.Bold;
        Ui.Text(Ui.Rect(area, "Desc", new Vector2(0, 1), new Vector2(10, -38), new Vector2(DetailW - 20, 30)),
            w.Desc, 9, TextAlignmentOptions.TopLeft, SoftText);
        Ui.Image(Ui.Rect(area, "Line", new Vector2(0, 1), new Vector2(10, -74), new Vector2(DetailW - 20, 1)), null, Ui.Mid);
        Ui.Text(Ui.Rect(area, "Stats", new Vector2(0, 1), new Vector2(10, -82), new Vector2(DetailW - 20, 30)),
            WeaponStats(w, s, i), 9, TextAlignmentOptions.TopLeft, owned ? Ui.White : LockedText);
        Ui.Text(Ui.Rect(area, "Key", new Vector2(0, 0), new Vector2(10, 8), new Vector2(DetailW - 20, 12)),
            w.colored ? Loc.T("Arenada tuş ", "In the arena: key ") + ((int)w.color + 2) + Loc.T(" ile seçilir", "") : Loc.T("Arenada tuş 1 ile seçilir", "In the arena: key 1"),
            9, TextAlignmentOptions.BottomLeft, LockedText);

        float y = -126;
        var middle = new Vector2(0, y);
        const float bw = 200f;
        if (!w.colored)
        {
            Ui.Text(Ui.Rect(area, "Always", new Vector2(0.5f, 1), middle, new Vector2(bw, 22)),
                Loc.T("Hep elde · tuş 1", "Always equipped · key 1"), 10, TextAlignmentOptions.Center, new Color32(0x9F, 0xE8, 0xAE, 0xFF));
        }
        else if (!owned)
        {
            var price = Price.Of(w.color, node.unlockCost);
            var b = Ui.Button(area, "Unlock", new Vector2(0.5f, 1), middle, new Vector2(bw, 24),
                Loc.T("Aç · ", "Unlock · ") + price.ToRichText(), 11, () =>
                {
                    if (GameState.Instance.TryPurchase(price, d => d.unlockedWeapons[i] = true))
                    {
                        Sfx.Play(Sfx.Lib?.weaponUnlock);
                        // O renkte seçili silah yoksa yeni silah hemen tura eklenir
                        if (GameState.Instance.LoadoutOf(w.color) < 0) GameState.Instance.ToggleLoadout(i);
                    }
                },
                Loc.T($"{w.Name} silahını açar", $"Unlocks {w.Name}"), SetTooltip);
            b.interactable = GameState.Instance.CanAfford(price);
            return; // kilitli silahın geliştirmesi görünmez
        }
        else
        {
            Ui.Button(area, "Loadout", new Vector2(0.5f, 1), middle, new Vector2(bw, 24),
                inLoadout ? Loc.T("TURADA (çıkar)", "EQUIPPED (remove)") : Loc.T("Tura götür", "Equip"), 11, () => GameState.Instance.ToggleLoadout(i),
                inLoadout ? Loc.T("Tıkla: turdan çıkar, bu renk boş kalır", "Click: unequip, this color stays empty") : Loc.T("Her renkten tura bir silah götürülür. Bu renkte seçili silahın yerine geçer.", "You take one weapon of each color. Replaces the equipped weapon of this color."),
                SetTooltip);
        }

        UpgradeButton(area, new Vector2(0, y - 36), Loc.T("Hasar", "Damage"), Loc.T("Seviye başına +%25 hasar", "+25% damage per level"),
            s.damageLevels[i], upgrades.damageCosts, i, d => d.damageLevels[i]++);
        UpgradeButton(area, new Vector2(0, y - 64), Loc.T("Hız", "Rate"), Loc.T("Seviye başına atış aralığı -%12", "-12% time between shots per level"),
            s.rateLevels[i], upgrades.rateCosts, i, d => d.rateLevels[i]++);
        if (w.colored)
            UpgradeButton(area, new Vector2(0, y - 92), Loc.T("Verim", "Yield"), Loc.T("Seviye başına 1 orb'dan %50 daha fazla atış", "+50% shots per orb per level"),
                s.efficiencyLevels[i], upgrades.efficiencyCosts, i, d => d.efficiencyLevels[i]++);
    }

    // Izgaranın altında: tura götürülen 4 silah, her renk kendi kartında (GDD 7.4). Tıklayınca o silah seçilir.
    private void BuildLoadoutStrip(SaveData s, float y)
    {
        Ui.Text(Ui.Rect(content, "LoadoutHead", new Vector2(0, 1), new Vector2(GridX, y), new Vector2(200, 12)),
            Loc.T("Tura götürdüklerin", "Your loadout"), 9, TextAlignmentOptions.Left, SoftText);
        for (int c = 0; c < 4; c++)
        {
            var color = (EnemyColor)c;
            int w = s.loadout[c];
            var card = Ui.Rect(content, "Loadout" + c, new Vector2(0, 1), new Vector2(GridX + c * (TileW + TileGap), y - 14), new Vector2(TileW, 22));
            var img = Ui.Image(card, null, w > 0 ? LoadoutFill : LockedFill, raycast: true);
            Ui.Border(img, w > 0 ? color.ToColor() : Ui.Mid);
            Ui.Text(Ui.Stretch(card, "Name"), w > 0 ? upgrades.weapons[w].weapon.Name : Loc.T("boş", "empty"), 9,
                TextAlignmentOptions.Center, w > 0 ? color.ToColor() : LockedText).textWrappingMode = TextWrappingModes.NoWrap;
            if (w <= 0) continue;
            var button = card.gameObject.AddComponent<Button>();
            button.targetGraphic = img;
            button.onClick.AddListener(() => { Sfx.Play(Sfx.Lib?.uiClick, 0.6f); selected = w; Refresh(); });
        }
    }

    private string WeaponStats(WeaponData w, SaveData s, int i)
    {
        float dmg = w.damage * upgrades.DamageMultiplier(s.damageLevels[i]);
        float interval = w.fireInterval * upgrades.IntervalMultiplier(s.rateLevels[i]);
        string shots = w.projectiles > 1 ? $"{w.projectiles} x " : "";
        string rate = w.kind == WeaponKind.Beam ? (Loc.En ? $"Damage {dmg:0.#} / {interval:0.##} s (beam)" : $"Hasar {dmg:0.#} / {interval:0.##} sn (sürekli)") : (Loc.En ? $"Damage {shots}{dmg:0.#} · every {interval:0.##} s" : $"Hasar {shots}{dmg:0.#} · aralık {interval:0.##} sn");
        string ammo = w.colored
            ? $"1 orb = {Mathf.Max(1, Mathf.RoundToInt(w.shotsPerOrb * upgrades.EfficiencyMultiplier(s.efficiencyLevels[i])))} " + Loc.T("atış", "shots")
            : Loc.T("Mermi sınırsız", "Unlimited ammo");
        return $"{rate}\n{ammo}";
    }

    private void UpgradeButton(RectTransform parent, Vector2 pos, string name, string effect, int level, int[] costs, int weaponIndex, Action<SaveData> apply)
    {
        int max = upgrades.weapons[weaponIndex].weapon.colored ? costs.Length : Mathf.Min(costs.Length, upgrades.baseWeaponCosts.Length);
        Price price = level >= max ? Price.None : upgrades.WeaponUpgradePrice(weaponIndex, costs, level);
        string label = price.Valid ? $"{name} {level}/{max} · {price.ToRichText()}" : $"{name} {level}/{max} " + Loc.T("(tam)", "(max)");
        string tip = !price.Valid ? $"{effect}. " + Loc.T("Son seviyede.", "Max level.")
                   : upgrades.weapons[weaponIndex].weapon.colored ? effect : $"{effect}. " + (Loc.En ? $"{price[0]} orbs of each color." : $"Her renkten {price[0]} orb.");
        var b = Ui.Button(parent, name, new Vector2(0.5f, 1), pos, new Vector2(200, 22), label, 10,
            () => GameState.Instance.TryPurchase(price, apply), tip, SetTooltip);
        b.interactable = price.Valid && GameState.Instance.CanAfford(price);
    }

    private void SetTooltip(string text)
    {
        if (tooltip != null) tooltip.text = text;
    }
}
