using System;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

// Gelişim menüsü (GDD 7.3): kitaplığın rafı. Her gelişim rafta bir eşya: can ilk yardım kutusu, hız ayakkabı,
// çekim mıknatıs, atılma kaykay, kalkan oyuncak kalkan. Üstüne gelince seçilir, tıklayınca alınır (klavyede yön ve E).
// Esc ile kapatma PauseMenu'de. Zemin MenuRaf.aseprite (menu_oyun.py), buradaki yerler oradaki piksellerdir.
public class UpgradeStandUI : MonoBehaviour
{
    [SerializeField] private UpgradeData upgrades;
    [SerializeField] private Sprite[] orbIcons;
    [SerializeField] private Sprite back, glow;
    [SerializeField] private Sprite[] items; // Can, Hız, Çekim, Atılma, Kalkan

    public static bool IsOpen { get; private set; }

    static readonly Color Cream = new Color32(0xFF, 0xF1, 0xD0, 0xFF), Ink = new Color32(0x2C, 0x24, 0x30, 0xFF);
    static readonly Color Faded = new Color32(0x9A, 0x8C, 0x78, 0xFF), PipOff = new Color32(0xB8, 0xAA, 0x88, 0xFF);
    static readonly Color Soft = new Color32(0xB8, 0xA8, 0x90, 0xFF), Mark = new Color32(0xB8, 0x43, 0x4A, 0xFF);
    const float Step = 90f, HopTime = 0.35f;

    private class Entry
    {
        public string name, now, next, what;
        public Color color;
        public int level, max;
        public Price price;
        public Action<SaveData> apply;
    }

    private RectTransform root, content, light_;
    private readonly RectTransform[] pieces = new RectTransform[5];
    private readonly Vector2[] home = new Vector2[5];
    private WalletView wallet;
    private Entry[] entries;
    private int selected, openedFrame, hop = -1;
    private float hopTimer;

    private void Start()
    {
        root = Ui.Stretch(transform, "UpgradeStand");
        Ui.Image(root, null, Ui.Dim, raycast: true);
        var panel = Ui.Rect(root, "Panel", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(480, 270));
        Ui.Image(panel, back, Color.white);
        light_ = Ui.Canvas(panel, "Light", glow);
        for (int i = 0; i < 5; i++)
        {
            pieces[i] = Ui.Canvas(panel, "Item" + i, items[i]);
            home[i] = pieces[i].anchoredPosition;
        }
        content = Ui.Stretch(panel, "Content");
        wallet = new WalletView(panel, null, new Vector2(0, 1), new Vector2(328, -232), 33f, 12f, 8f, orbIcons);
        Ui.CloseCross(panel, Close);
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
        openedFrame = Time.frameCount;
        root.gameObject.SetActive(true);
        Refresh();
    }

    public void Close()
    {
        IsOpen = false;
        root.gameObject.SetActive(false);
    }

    private void Update()
    {
        if (!IsOpen) return;
        if (hop >= 0) // alınan eşya rafta zıplar
        {
            hopTimer += Time.unscaledDeltaTime;
            float t = Mathf.Clamp01(hopTimer / HopTime);
            pieces[hop].anchoredPosition = home[hop] + Vector2.up * Mathf.Round(Mathf.Sin(t * Mathf.PI) * 9f);
            if (t >= 1f) hop = -1;
        }
        var k = Keyboard.current;
        if (k == null || Time.frameCount == openedFrame || GamePause.IsPaused) return;
        int dx = (k.dKey.wasPressedThisFrame || k.rightArrowKey.wasPressedThisFrame ? 1 : 0) - (k.aKey.wasPressedThisFrame || k.leftArrowKey.wasPressedThisFrame ? 1 : 0);
        if (dx != 0) Select(Mathf.Clamp(selected + dx, 0, 4));
        else if (k.enterKey.wasPressedThisFrame && !k.altKey.isPressed || k.eKey.wasPressedThisFrame) Buy(selected);
    }

    private void Select(int i)
    {
        if (i == selected) return;
        Sfx.Play(Sfx.Lib?.uiClick, 0.4f);
        selected = i;
        Refresh();
    }

    private void Buy(int i)
    {
        var e = entries[i];
        if (e.level >= e.max || !GameState.Instance.CanAfford(e.price)) return;
        if (hop >= 0) pieces[hop].anchoredPosition = home[hop];
        hop = i;
        hopTimer = 0f;
        Sfx.Play(Sfx.Lib?.weaponUnlock, 0.6f);
        GameState.Instance.TryPurchase(e.price, e.apply);
    }

    private Entry[] Entries(SaveData s)
    {
        int h = s.heartLevel, sp = s.speedLevel, m = s.magnetLevel, d = s.dashLevel, sh = s.shieldLevel;
        return new[]
        {
            new Entry { name = Loc.T("Can", "Health"), color = EnemyColor.Red.ToColor(), now = $"{PlayerHealth.MaxHealthFor(upgrades, h)}", next = $"{PlayerHealth.MaxHealthFor(upgrades, h + 1)}",
                what = Loc.T("Arenadaki canın", "Your health in the arena"), level = h, max = upgrades.heartCosts.Length, price = UpgradeData.LevelPrice(upgrades.heartCosts, h, UpgradeData.HeartColor), apply = x => x.heartLevel++ },
            new Entry { name = Loc.T("Hız", "Speed"), color = EnemyColor.Green.ToColor(), now = Pct(sp * upgrades.speedPerLevel), next = Pct((sp + 1) * upgrades.speedPerLevel),
                what = Loc.T("Yürüme hızın", "Your walking speed"), level = sp, max = upgrades.speedCosts.Length, price = UpgradeData.LevelPrice(upgrades.speedCosts, sp, UpgradeData.SpeedColor), apply = x => x.speedLevel++ },
            new Entry { name = Loc.T("Çekim", "Magnet"), color = EnemyColor.Yellow.ToColor(), now = $"+{m * upgrades.magnetPerLevel:0.0}", next = $"+{(m + 1) * upgrades.magnetPerLevel:0.0}",
                what = Loc.T("Orb'ları uzaktan çeker", "Pulls orbs from afar"), level = m, max = upgrades.magnetCosts.Length, price = UpgradeData.LevelPrice(upgrades.magnetCosts, m, UpgradeData.MagnetColor), apply = x => x.magnetLevel++ },
            new Entry { name = Loc.T("Atılma", "Dash"), color = EnemyColor.Blue.ToColor(), now = $"-{d * upgrades.dashPerLevel:0.00}", next = $"-{(d + 1) * upgrades.dashPerLevel:0.00} " + Loc.T("sn", "s"),
                what = Loc.T("Atılma daha çabuk dolar", "Dash recharges faster"), level = d, max = upgrades.dashCosts.Length, price = UpgradeData.LevelPrice(upgrades.dashCosts, d, UpgradeData.DashColor), apply = x => x.dashLevel++ },
            new Entry { name = Loc.T("Kalkan", "Shield"), color = new Color32(0xC8, 0xCC, 0xD8, 0xFF), now = Shield(sh), next = Shield(sh + 1),
                what = Loc.T("Bir vuruşu emer", "Absorbs one hit"), level = sh, max = upgrades.shieldCosts.Length, price = UpgradeData.EachColorPrice(upgrades.shieldCosts, sh), apply = x => x.shieldLevel++ },
        };
    }

    private static string Pct(float v) => Loc.En ? $"+{Mathf.RoundToInt(v * 100)}%" : $"+%{Mathf.RoundToInt(v * 100)}";

    private static string Shield(int level) => level switch
    {
        0 => Loc.T("yok", "none"),
        1 => "1",
        2 => Loc.T("1, yenilenir", "1, regrows"),
        _ => Loc.T("2, yenilenir", "2, regrows"),
    };

    private void Refresh()
    {
        if (!IsOpen) return;
        foreach (Transform child in content) Destroy(child.gameObject);
        SaveData s = GameState.Instance.Data;
        wallet.SetAll(s.wallet);
        entries = Entries(s);
        light_.anchoredPosition = Ui.CanvasHome(glow) + Vector2.right * selected * Step;
        for (int i = 0; i < 5; i++) Card(i);

        // Alttaki kutu: seçilinin şimdiki ve sonraki değeri
        var e = entries[selected];
        Ui.Line(content, "Name", 28, 226, 80, e.name, TextAlignmentOptions.Left, e.color);
        Ui.Line(content, "What", 110, 226, 192, e.what, TextAlignmentOptions.Right, Soft);
        Ui.Line(content, "Value", 28, 242, 270, e.level >= e.max ? e.now : $"{e.now}  >  {e.next}", TextAlignmentOptions.Left, Cream);
    }

    private void Card(int i)
    {
        var e = entries[i];
        var card = Ui.At(content, "Card" + i, 18 + i * Step, 46, 84, 152); // eşya ve kâğıdı birlikte tıklanır
        var hit = Ui.Image(card, null, Color.clear, raycast: true);
        if (i == selected)
        {
            Ui.Image(Ui.At(card, "Bright", 2, 88, 80, 62), null, new Color(1f, 0.97f, 0.84f, 0.55f));
            foreach (var (x, y) in new[] { (0, 0), (1, 0), (0, 1), (1, 1) })
            {
                Ui.Image(Ui.At(card, "Mark", x * 74, 86 + y * 64, 10, 2), null, Mark);
                Ui.Image(Ui.At(card, "Mark", x * 82, 86 + y * 56, 2, 10), null, Mark);
            }
        }
        Ui.Line(card, "Name", 2, 92, 80, e.name, TextAlignmentOptions.Center, Color.Lerp(e.color, Ink, 0.5f));
        float pip = e.max > 8 ? 5f : 7f; // on kutu kâğıda sığsın
        Ui.Pips(card, 42 - (int)(e.max * (pip + 2) - 2) / 2, 109, e.level, e.max, e.color, PipOff, pip);
        if (e.level < e.max)
        {
            int first = -1, kinds = 0;
            for (int c = 0; c < 4; c++) if (e.price[c] > 0) { kinds++; if (first < 0) first = c; }
            string n = e.price[Mathf.Max(0, first)].ToString();
            bool can = GameState.Instance.CanAfford(e.price);
            float left = Mathf.Round(42 - (kinds * 9f + 2f + n.Length * 6f) / 2f);
            for (int c = 0, k = 0; c < 4; c++)
                if (e.price[c] > 0) Ui.Image(Ui.At(card, "Orb", left + k++ * 9f, 130, 9, 9), orbIcons[c], Color.white).preserveAspect = true;
            Ui.Line(card, "Price", left + kinds * 9f + 2f, 129, 50, n, TextAlignmentOptions.Left, can ? Ink : Faded);
        }
        var b = card.gameObject.AddComponent<Button>();
        b.targetGraphic = hit;
        b.transition = Selectable.Transition.None;
        b.navigation = new Navigation { mode = Navigation.Mode.None };
        b.onClick.AddListener(() => { Select(i); Buy(i); });
        card.gameObject.AddComponent<Hover>().Enter = () => { if (selected != i) Select(i); };
    }
}
