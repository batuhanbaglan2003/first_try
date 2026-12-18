using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Silah standı ekranı (GDD 7.1, 7.2, 7.4, 13): solda üstte temel silah, altında 4 renk sekmesi;
// seçili sekmede sadece o rengin 3 silahı büyük ikon kartları olarak durur. Altta tura götürülenler
// arenadaki silah kartlarıyla aynı görünümde. Sağda seçili silahın ayrıntısı: açma, tura götürme, geliştirmeler.
// Sekmeler tıklanarak ya da Q / E ile değişir.
// Bütün fiyatlar renkli orb'la, cüzdandan ödenir. Esc ile kapatma PauseMenu'de.
public class WeaponTreeUI : MonoBehaviour
{
    [SerializeField] private UpgradeData upgrades;
    [SerializeField] private PlayerController player; // ekran açıkken oyuncu yürümesin
    [SerializeField] private Sprite orbIcon;
    [SerializeField] private Sprite[] orbIcons;
    [SerializeField] private Sprite cardSprite; // arenadaki silah kartının çerçevesi

    public static bool IsOpen { get; private set; }

    static readonly Color LockedFill = new Color32(0x10, 0x11, 0x18, 0xFF);
    static readonly Color OwnedFill = new Color32(0x1C, 0x20, 0x33, 0xFF);
    static readonly Color LoadoutFill = new Color32(0x34, 0x3A, 0x58, 0xFF);
    static readonly Color LockedText = new Color(0.45f, 0.45f, 0.5f);
    static readonly Color SoftText = new Color(0.8f, 0.82f, 0.9f);

    const float TileW = 76f, TileGap = 4f, GridX = 12f, GridY = -44f;
    const float CardW = 98f, CardH = 136f, CardGap = 8f;      // sekmedeki büyük silah kartları
    const float SmallCardW = 44f, SmallCardH = 48f, SmallGap = 8f; // üstteki tura götürülenler (arena kartı gibi)
    const float TabsY = GridY, CardsY = TabsY - 28f, LoadoutY = CardsY - CardH - 16f;
    const float DetailX = 344f, DetailW = 244f, DetailH = 256f;

    // Izgaradaki yerler: [sıra, renk sütunu] -> silah sırası (SaveData ile aynı)
    static readonly int[,] Grid = { { 1, 2, 3, 4 }, { 5, 6, 7, 8 }, { 9, 10, 11, 12 } };

    private RectTransform root;
    private RectTransform content;
    private WalletView wallet;
    private TextMeshProUGUI tooltip;
    private int selected = 1;
    private int tab;            // açık renk sekmesi
    private int openedFrame;    // stand E ile açıldığı karede E sekme değiştirmesin

    private void Start()
    {
        root = Ui.Stretch(transform, "WeaponTree");
        Ui.Image(root, null, Ui.Dim, raycast: true);

        var panel = Ui.Rect(root, "Panel", new Vector2(0.5f, 0.5f), new Vector2(0, (Ui.BezelBottom - Ui.BezelSide) / 2f), new Vector2(600, 340));
        panel.localScale = Vector3.one * 0.92f; // CRT kasası ve alt düğmeler 640x360 ekrana ferah sığsın
        Ui.Monitor(panel);

        Ui.Text(Ui.Rect(panel, "Title", new Vector2(0, 1), new Vector2(12, -6), new Vector2(250, 24)),
            Loc.T("Silah Standı", "Weapon Stand"), 17, TextAlignmentOptions.Left).fontStyle = FontStyles.Bold;
        wallet = new WalletView(panel, orbIcon, new Vector2(1, 1), new Vector2(-12, -10), 50f, 12f, 8f, orbIcons);

        tooltip = Ui.Text(Ui.Rect(panel, "Tooltip", new Vector2(0, 0), new Vector2(12, 12), new Vector2(320, 16)),
            "", 10, TextAlignmentOptions.Left, SoftText);
        // Kapat: ayrıntı panelinin altında, ortasında (köşeye sıkışmasın)
        Ui.Button(panel, "Close", new Vector2(0, 0), new Vector2(DetailX + DetailW / 2f - 50f, 12), new Vector2(100, 22), Loc.T("Kapat (Esc)", "Close (Esc)"), 10, Close);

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
        tab = upgrades.weapons[selected].weapon.colored ? (int)upgrades.weapons[selected].weapon.color : 0;
        openedFrame = Time.frameCount;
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

        // Altta tura götürülenler: temel silah + 4 renk, arenadaki gibi 1-5 numaralı kartlar
        BuildLoadoutStrip(s, LoadoutY);

        // Renk sekmeleri
        for (int c = 0; c < 4; c++) BuildTab(c, new Vector2(GridX + c * (TileW + TileGap), TabsY));

        // Seçili rengin 3 silahı: büyük ikon kartları
        for (int row = 0; row < 3; row++)
        {
            int i = Grid[row, tab];
            if (i >= count) continue;
            var rt = Ui.Rect(content, "Weapon" + i, new Vector2(0, 1),
                new Vector2(GridX + row * (CardW + CardGap), CardsY - (i == selected ? 0 : 3)), new Vector2(CardW, CardH));
            BuildCard(s, i, rt);
        }

        BuildDetail(s, selected);
    }

    private static string ColorName(EnemyColor c) => c switch
    {
        EnemyColor.Red => Loc.T("Kırmızı", "Red"),
        EnemyColor.Blue => Loc.T("Mavi", "Blue"),
        EnemyColor.Yellow => Loc.T("Sarı", "Yellow"),
        _ => Loc.T("Yeşil", "Green"),
    };


    private void Update()
    {
        if (!IsOpen || Time.frameCount == openedFrame || GamePause.IsPaused) return;
        var kb = UnityEngine.InputSystem.Keyboard.current;
        if (kb == null) return;
        if (kb.qKey.wasPressedThisFrame) SelectTab((tab + 3) % 4);
        else if (kb.eKey.wasPressedThisFrame) SelectTab((tab + 1) % 4);
    }

    // Sekme değişince o rengin turadaki silahı (yoksa ilki) seçilir
    private void SelectTab(int c)
    {
        Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
        tab = c;
        int w = GameState.Instance.Data.loadout[c];
        selected = w > 0 ? w : Grid[0, c];
        Refresh();
    }

    private void BuildTab(int c, Vector2 pos)
    {
        var color = (EnemyColor)c;
        bool on = c == tab;
        var rt = Ui.Rect(content, "Tab" + c, new Vector2(0, 1), pos, new Vector2(TileW, 20));
        var img = Ui.Image(rt, null, on ? Color.Lerp(Ui.Panel, color.ToColor(), 0.35f) : LockedFill, raycast: true);
        Ui.Border(img, on ? color.ToColor() : Color.Lerp(Ui.Mid, color.ToColor(), 0.35f), on ? 2f : 1f);
        Ui.Text(Ui.Stretch(rt, "Name"), ColorName(color), 10, TextAlignmentOptions.Center,
            on ? Ui.White : color.ToColor());
        var button = rt.gameObject.AddComponent<Button>();
        button.targetGraphic = img;
        button.onClick.AddListener(() => SelectTab(c));
    }

    // Büyük silah kartı: çerçeve (arena kartıyla aynı), ortada ikon, altında ad ve durum. Tıklayınca ayrıntı sağda açılır.
    private void BuildCard(SaveData s, int i, RectTransform rt)
    {
        var node = upgrades.weapons[i];
        WeaponData w = node.weapon;
        bool owned = s.unlockedWeapons[i];
        bool inLoadout = GameState.Instance.InLoadout(i);
        bool sel = i == selected;

        // Arenadaki duvarlar gibi: koyu gövde, silahın renginde ince kenar; seçili kart beyaz kalın kenar
        var bg = Ui.Image(rt, null, !owned ? LockedFill : inLoadout ? LoadoutFill : OwnedFill, raycast: true);
        Ui.Border(bg, sel ? Ui.White : owned ? w.DisplayColor : Ui.Mid, sel ? 2f : 1f);
        if (inLoadout) Ui.Image(Ui.Rect(rt, "Equipped", new Vector2(0.5f, 1), new Vector2(0, -6), new Vector2(CardW - 16, 3)), null, w.DisplayColor);

        var iconArea = Ui.Rect(rt, "Icon", new Vector2(0.5f, 0.5f), new Vector2(0, 18), new Vector2(40, 40));
        if (w.icon != null)
        {
            var ic = Ui.Image(iconArea, w.icon, owned ? Ui.White : new Color(1f, 1f, 1f, 0.25f));
            ic.preserveAspect = true;
        }
        // Ad: ikonun altında tek satır (uzun adlar iki satıra bölünür, durum yazısına binmez)
        var name = Ui.Text(Ui.Rect(rt, "Name", new Vector2(0.5f, 0), new Vector2(0, 24), new Vector2(CardW - 6, 24)),
            w.Name, 9, TextAlignmentOptions.Center, owned ? w.DisplayColor : LockedText);
        name.fontStyle = FontStyles.Bold;
        string status = inLoadout ? Loc.T("TURADA", "EQUIPPED")
                      : owned ? Loc.T("Açık", "Unlocked")
                      : Price.Of(w.color, node.unlockCost).ToRichText();
        Ui.Text(Ui.Rect(rt, "Status", new Vector2(0.5f, 0), new Vector2(0, 8), new Vector2(CardW - 6, 14)),
            status, 9, TextAlignmentOptions.Center, inLoadout ? Ui.White : owned ? SoftText : LockedText).textWrappingMode = TextWrappingModes.NoWrap;

        var button = rt.gameObject.AddComponent<Button>();
        button.targetGraphic = bg;
        int index = i;
        button.onClick.AddListener(() =>
        {
            Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
            selected = index;
            Refresh();
        });
    }

    // Temel silahın tek satırı: ad ve durum. Tıklayınca ayrıntı sağda açılır.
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

    // Altta: tura götürülenler. 1: temel silah, 2-5: renkler. Arenadaki kartlar gibi: koyu gövde, renkli kenar, ikon,
    // köşede tuş numarası. Tıklayınca o silah seçilir (renkliyse sekmesi açılır).
    private void BuildLoadoutStrip(SaveData s, float y)
    {
        for (int slot = 0; slot < 5; slot++)
        {
            int w = slot == 0 ? 0 : s.loadout[slot - 1];
            Color col = slot == 0 ? Ui.White : ((EnemyColor)(slot - 1)).ToColor();
            var card = Ui.Rect(content, "Loadout" + slot, new Vector2(0, 1), new Vector2(GridX + slot * (SmallCardW + SmallGap), y), new Vector2(SmallCardW, SmallCardH));
            bool sel = w >= 0 && w == selected;
            var img = Ui.Image(card, null, w >= 0 ? LoadoutFill : LockedFill, raycast: true);
            Ui.Border(img, sel ? Ui.White : w >= 0 ? col : Ui.Mid, sel ? 2f : 1f);
            Ui.Text(Ui.Rect(card, "Key", new Vector2(0, 1), new Vector2(4, -2), new Vector2(12, 10)), (slot + 1).ToString(), 9, TextAlignmentOptions.TopLeft, SoftText);
            var icon = w >= 0 ? upgrades.weapons[w].weapon.icon : null;
            if (icon != null)
                Ui.Image(Ui.Rect(card, "Icon", new Vector2(0.5f, 0.5f), new Vector2(0, -3), new Vector2(20, 20)), icon, Ui.White).preserveAspect = true;
            else Ui.Text(Ui.Stretch(card, "Empty"), "-", 12, TextAlignmentOptions.Center, LockedText);
            if (w < 0) continue;
            var button = card.gameObject.AddComponent<Button>();
            button.targetGraphic = img;
            int cc = slot - 1;
            button.onClick.AddListener(() => { Sfx.Play(Sfx.Lib?.uiClick, 0.6f); if (cc >= 0) tab = cc; selected = w; Refresh(); });
        }
        Ui.Text(Ui.Rect(content, "LoadoutHead", new Vector2(0, 1), new Vector2(GridX + 5 * (SmallCardW + SmallGap) + 2, y - 14), new Vector2(64, 24)),
            Loc.T("Tura\ngötürdüklerin", "Your\nloadout"), 9, TextAlignmentOptions.TopLeft, SoftText);
    }

    private string WeaponStats(WeaponData w, SaveData s, int i)
    {
        float dmg = w.damage * upgrades.DamageMultiplier(s.damageLevels[i]);
        float interval = w.fireInterval * upgrades.IntervalMultiplier(s.rateLevels[i]);
        string shots = w.projectiles > 1 ? $"{w.projectiles} x " : "";
        string rate = w.kind == WeaponKind.Beam ? (Loc.En ? $"Damage {dmg:0.#} / {interval:0.##} s (beam)" : $"Hasar {dmg:0.#} / {interval:0.##} sn (sürekli)") : (Loc.En ? $"Damage {shots}{dmg:0.#} · every {interval:0.##} s" : $"Hasar {shots}{dmg:0.#} · aralık {interval:0.##} sn");
        string ammo = w.colored
            ? $"{Mathf.Max(1, w.orbsPerShot)} orb = {Mathf.Max(1, Mathf.RoundToInt(w.shotsPerOrb * upgrades.EfficiencyMultiplier(s.efficiencyLevels[i])))} " + Loc.T("atış", "shots")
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
