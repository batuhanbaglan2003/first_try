using TMPro;
using UnityEngine;
using UnityEngine.UI;

// 0.69: TV'li CRT modunda kasanın alt panelindeki arayüz (kullanıcı seçimi: Arena A "üç bölmeli konsol", Hub A "büyük LED sayaç +
// TV kontrolleri"; taslak docs/mockups/N/tv_panel.png). Panel 602x47 arayüz pikseli. Normal arayüzün can, atılma, cüzdan ve kart
// parçaları TV'li modda gizlenir (CrtEffect), bunlar yerine bu panel gösterilir. CrtEffect kurar ve kaldırır.
public class TvPanelHud : MonoBehaviour
{
    public static TvPanelHud Instance { get; private set; }

    static readonly Color Frame = new Color32(0x3A, 0x3F, 0x5C, 0xFF);
    static readonly Color Well = new Color32(0x0C, 0x0D, 0x13, 0xFF);
    static readonly Color Off = new Color32(0x24, 0x27, 0x36, 0xFF);
    static readonly Color Grey = new Color32(0x8A, 0x8F, 0xA8, 0xFF);

    private bool arena;
    private RectTransform source;
    private RectTransform root;
    private PlayerHealth health;
    private RunTracker run;
    private WeaponController weapons;
    private HubHud hub;
    private Sprite[] icons = new Sprite[4];

    private readonly TextMeshProUGUI[] counts = new TextMeshProUGUI[4];
    private readonly RectTransform[] countPos = new RectTransform[4];
    private RectTransform slotRoot;
    private int slotsBuiltFor = -1, slotsSelected = -1;
    private Image[] slotFrame, slotBack;
    private TextMeshProUGUI[] slotAmmo;

    public void Build(RectTransform owner, bool arenaMode)
    {
        Instance = this;
        arena = arenaMode;
        source = owner; // arayüzün tuvali (panel ayrı tuvalde)
        root = (RectTransform)transform;
        FindIcons();
        if (arena) BuildArena(); else BuildHub();
    }

    // Orb simgeleri gizlenen normal cüzdandan alınır (üçgen, damla, elmas, kare)
    private void FindIcons()
    {
        foreach (var w in source.GetComponentsInChildren<RectTransform>(true))
        {
            if (w.name != "Wallet") continue;
            for (int i = 0; i < 4; i++)
            {
                var ic = w.Find("Color" + i + "/Icon");
                if (ic != null && ic.TryGetComponent(out Image im)) icons[i] = im.sprite;
            }
            break;
        }
    }

    private void OnDestroy() { if (Instance == this) Instance = null; }

    // ---- yardımcılar: konumlar panelin sol altından, arayüz pikseli ----
    private RectTransform Box(Transform parent, string name, float x, float y, float w, float h)
    {
        var rt = Ui.Rect(parent, name, Vector2.zero, new Vector2(x, y), new Vector2(w, h));
        return rt;
    }

    private Image Fill(Transform parent, float x, float y, float w, float h, Color c, string name = "Px")
        => Ui.Image(Box(parent, name, x, y, w, h), null, c);

    // Gömülü bölme: ince açık kenar, içi koyu
    private RectTransform Module(float x, float y, float w, float h, string name)
    {
        var m = Box(root, name, x, y, w, h);
        Ui.Image(m, null, Frame);
        var well = Ui.Stretch(m, "Well");
        well.offsetMin = new Vector2(1, 1);
        well.offsetMax = new Vector2(-1, -1);
        Ui.Image(well, null, Well);
        return m;
    }

    private TextMeshProUGUI Label(Transform parent, float x, float y, float w, string s, Color c, TextAlignmentOptions a = TextAlignmentOptions.Left)
    {
        var t = Ui.Text(Box(parent, "Text", x, y, w, 12), s, 12, a, c);
        t.textWrappingMode = TextWrappingModes.NoWrap;
        return t;
    }

    // ---- Arena A: üç bölmeli konsol ----
    private void BuildArena()
    {
        health = FindAnyObjectByType<PlayerHealth>();
        run = FindAnyObjectByType<RunTracker>();
        weapons = health != null ? health.GetComponent<WeaponController>() : FindAnyObjectByType<WeaponController>();

        // Görev Q (kullanıcı seçimi, docs/mockups/Q/panel.png seçenek 3): solda TV-yüz simgesi ve iki kat büyük can barı
        // (kalkan katlarıyla), yanında koşan adamlı atılma dairesi. İkisi de TV'siz moddaki parçaların canlı kopyası (BuildMirrors).
        hud = source.GetComponentInChildren<ArenaHud>(true);
        leftModule = Module(4, 3, 290, 41, "Health");

        // Sağ: silah yuvaları (B: dokunmatik kanal tuşları)
        var right = Module(300, 3, 298, 41, "Weapons");
        slotRoot = Box(right, "Slots", 0, 0, 298, 41);
    }

    private ArenaHud hud;
    private RectTransform leftModule;
    private readonly System.Collections.Generic.List<(Image from, Image to)> mirrors = new();
    private RectTransform dashFrom, dashTo, barFrom, barTo;

    // ArenaHud parçalarını kendi Start'ında kurar; panel ondan önce açılabildiği için kopyalar hazır olunca alınır
    private void BuildMirrors()
    {
        if (dashTo != null || hud == null || hud.HealthBarRoot == null || hud.DashRoot == null) return;
        var hp = Mirror(hud.HealthBarRoot, new Vector2(5f, 0f), new Vector2(0f, 0.5f), 2f);
        barFrom = hud.HealthBarRoot.Find("Bar") as RectTransform;
        barTo = hp.Find("Bar") as RectTransform;
        dashFrom = hud.DashRoot;
        dashTo = Mirror(dashFrom, new Vector2(264f, 0f), new Vector2(0.5f, 0.5f), 1f);
    }

    private RectTransform Mirror(RectTransform source, Vector2 pos, Vector2 pivot, float scale)
    {
        // Kopya, ölçekli bir kabın içinde durur: kaynağın kendi ölçeği (dolunca büyüme) ayrıca taşınabilsin
        var holder = Ui.Rect(leftModule, source.name + "Holder", new Vector2(0f, 0.5f), pos, Vector2.zero);
        holder.localScale = new Vector3(scale, scale, 1f);
        var copy = Instantiate(source, holder, false);
        copy.name = source.name + "Mirror";
        copy.anchorMin = copy.anchorMax = new Vector2(0.5f, 0.5f);
        copy.pivot = pivot;
        copy.anchoredPosition = Vector2.zero;
        if (copy.TryGetComponent(out CanvasGroup g)) { g.alpha = 1f; g.blocksRaycasts = false; } // kaynak TV'li modda gizli
        Pair(source, copy);
        return copy;
    }

    private void Pair(Transform from, Transform to)
    {
        if (from.TryGetComponent(out Image a) && to.TryGetComponent(out Image b)) mirrors.Add((a, b));
        for (int i = 0; i < from.childCount; i++)
        {
            var c = to.GetChild(i);
            // Kutu ve küçük sayı panelde yok
            if (from.GetChild(i).name is "Plate" or "Value") { c.gameObject.SetActive(false); continue; }
            Pair(from.GetChild(i), c);
        }
    }

    // ArenaHud Update'te oynatır (karlanma, göz kırpma, kalkan kırılması, dolum); aynı karede buraya geçer
    private void LateUpdate()
    {
        if (!arena) return;
        BuildMirrors();
        foreach (var (from, to) in mirrors)
        {
            if (from == null || to == null) continue;
            to.enabled = from.enabled;
            to.sprite = from.sprite;
            to.color = from.color;
            to.fillAmount = from.fillAmount;
            RectTransform a = from.rectTransform, b = to.rectTransform;
            if (a == dashFrom) continue; // kökün yeri panelde farklı
            b.pivot = a.pivot;
            b.sizeDelta = a.sizeDelta;
            b.anchorMin = a.anchorMin;
            b.anchorMax = a.anchorMax;
            b.anchoredPosition = a.anchoredPosition;
        }
        if (barFrom != null) barTo.anchoredPosition = barFrom.anchoredPosition; // vuruşta sinyal kayması
        if (dashFrom != null && dashTo != null) dashTo.localScale = dashFrom.localScale;
    }

    private Image[] slotStrip;
    // Normal turda beş yuva sabittir (1 temel silah, 2-5 renkler): o renkte silah yoksa yuva yalnız orb'u gösterir.
    // Görevde, boss'ta ve arcade'de eldeki silahlar sırayla dizilir. -1: silahsız yuva
    private bool FixedSlots => run != null && !run.Arcade && GameState.Instance.Mission < 0;
    private int[] slotWeapon = new int[0];

    private void RebuildSlots()
    {
        foreach (Transform c in slotRoot) Destroy(c.gameObject);
        int have = weapons != null ? weapons.Slots.Count : 0;
        int n = FixedSlots ? 5 : have;
        slotWeapon = new int[n];
        for (int i = 0; i < n; i++) slotWeapon[i] = FixedSlots ? -1 : i;
        for (int k = 0; FixedSlots && k < have; k++)
        {
            var gun = weapons.Slots[k].weapon;
            slotWeapon[gun.colored ? 1 + (int)gun.color : 0] = k;
        }
        bool showAmmo = run != null && !run.Arcade;
        slotFrame = new Image[n]; slotBack = new Image[n]; slotAmmo = new TextMeshProUGUI[n];
        slotStrip = new Image[n];
        float w = 54f, gap = 4f, start = (298f - (n * w + (n - 1) * gap)) * 0.5f, h = 35f;
        for (int i = 0; i < n; i++)
        {
            var slot = slotWeapon[i] >= 0 ? weapons.Slots[slotWeapon[i]] : null;
            Color tone = slot != null ? slot.weapon.DisplayColor : ((EnemyColor)(i - 1)).ToColor();
            var s = Box(slotRoot, "Slot" + i, start + i * (w + gap), 3, w, h);
            slotFrame[i] = Ui.Image(s, null, Frame);
            var back = Ui.Stretch(s, "Back");
            back.offsetMin = new Vector2(1, 1); back.offsetMax = new Vector2(-1, -1);
            slotBack[i] = Ui.Image(back, null, Off);
            slotStrip[i] = Fill(s, 2, h - 4, w - 4, 2, Off, "Strip");   // üstte LED şerit
            if (slot != null) Label(s, 3, h - 17, 10, (i + 1).ToString(), Grey);
            if (!showAmmo) Fill(s, 6, 3, w - 12, 1, Frame, "Under");    // altta ince çizgi
            // İkon her zaman yuvanın ortasında; mermi sayısı sağ alt köşede
            float iconY = (h - 20f) * 0.5f;
            var ic = Box(s, "Icon", (w - 20f) * 0.5f, iconY, 20, 20);
            if (slot == null)
            {
                ic.sizeDelta = new Vector2(10, 10);
                ic.anchoredPosition = new Vector2(7, (h - 10f) * 0.5f - 1f);
                Ui.Image(ic, icons[i - 1], tone).preserveAspect = true;
                slotAmmo[i] = Label(s, 0, (h - 12f) * 0.5f - 1f, w - 8, "", tone, TextAlignmentOptions.Right);
                continue;
            }
            if (slot.weapon.icon != null) Ui.Image(ic, slot.weapon.icon, tone).preserveAspect = true;
            else Ui.Image(ic, null, tone);
            slotAmmo[i] = Label(s, 0, 2, w - 4, "", tone, TextAlignmentOptions.Right);
        }
        slotsBuiltFor = have;
        slotsSelected = -1;
    }

    // ---- Hub (Görev R, docs/mockups/R/panel4.png seçenek E): TV-yüz, oyun kaseti biçiminde dört orb sayacı, gerçek ses ayarı ----
    private Image face;
    private Sprite[] faceFrames;
    private float faceTimer = 3f;
    private Image[] musicBars, effectBars;

    private void BuildHub()
    {
        hub = FindAnyObjectByType<HubHud>();
        var left = Module(4, 3, 58, 41, "Face");
        // Arenadaki TV-yüz (HudTV'nin normal ve göz kırpma kareleri); odanın sahnesinde ArenaHud olmadığı için Resources'tan
        var sheet = Resources.Load<Texture2D>("HudTvFace");
        if (sheet != null)
        {
            const float fw = 22f; // kare eni; dosyada HudTV'nin beş karesi yan yana, ilk ikisi kullanılır
            faceFrames = new Sprite[2];
            for (int i = 0; i < 2; i++) faceFrames[i] = Sprite.Create(sheet, new Rect(i * fw, 0, fw, sheet.height), new Vector2(0.5f, 0.5f), 100f);
            face = Ui.Image(Box(left, "Face", 7, 3, fw * 2f, sheet.height * 2f), faceFrames[0], Color.white);
        }

        var mid = Module(68, 3, 418, 41, "Counters");
        for (int i = 0; i < 4; i++)
        {
            var cell = Cartridge(mid, 5 + i * 103, ((EnemyColor)i).ToColor());
            var col = ((EnemyColor)i).ToColor();
            var ic = Box(cell, "Icon", 11, 11, 12, 12);
            if (icons[i] != null) Ui.Image(ic, icons[i], col).preserveAspect = true; else Ui.Image(ic, null, col);
            var t = Ui.Text(Box(cell, "Count", 24, 5, 66, 24), "0", 24, TextAlignmentOptions.Right, col);
            t.textWrappingMode = TextWrappingModes.NoWrap;
            counts[i] = t;
            countPos[i] = cell;
        }

        var right = Module(492, 3, 106, 41, "Volume");
        // Nota ve hoparlör simgesi: x, y (üstten), en, boy
        Icon(right, 8, 34, new[] { 3, 0, 1, 8, 3, 0, 5, 2, 7, 0, 1, 7, 1, 7, 3, 2, 5, 6, 3, 2 });
        Icon(right, 8, 17, new[] { 0, 3, 2, 4, 2, 2, 1, 6, 3, 1, 1, 8, 4, 0, 1, 10, 6, 3, 1, 4, 8, 1, 1, 8 });
        musicBars = Bars(right, 26, 22);
        effectBars = Bars(right, 26, 4);
    }

    // Konsola takılan oyun kaseti: köşesi kırık gövde, yanlarda tutma çentikleri, renk şeritli koyu etiket, altta altın uçlar
    private RectTransform Cartridge(Transform parent, float x, Color color)
    {
        Color edge = new Color32(0x5A, 0x61, 0x86, 0xFF), body = new Color32(0x36, 0x3C, 0x58, 0xFF), notch = new Color32(0x20, 0x24, 0x3A, 0xFF);
        var c = Box(parent, "Cartridge", x, 3, 99, 35);
        Fill(c, 18, 0, 63, 5, notch, "Socket");
        for (int k = 0; k < 14; k++) Fill(c, 22 + k * 4, 0, 2, 3, new Color32(0xC9, 0xA2, 0x4A, 0xFF), "Pin");
        Fill(c, 0, 5, 99, 28, edge, "Edge");
        Fill(c, 1, 4, 97, 30, edge, "Edge");
        Fill(c, 1, 5, 97, 28, body, "Body");
        for (int k = 0; k < 3; k++)
        {
            Fill(c, 2, 10 + k * 7, 4, 2, notch, "Grip");
            Fill(c, 93, 10 + k * 7, 4, 2, notch, "Grip");
        }
        Fill(c, 8, 7, 83, 24, Well, "Label");
        Fill(c, 8, 28, 83, 3, color, "Strip");
        return c;
    }

    private void Icon(Transform parent, float x, float top, int[] r)
    {
        for (int i = 0; i < r.Length; i += 4) Fill(parent, x + r[i], top - r[i + 1] - r[i + 3], r[i + 2], r[i + 3], Grey);
    }

    private Image[] Bars(Transform parent, float x, float y)
    {
        var bars = new Image[OsdRow.Steps];
        for (int i = 0; i < bars.Length; i++) bars[i] = Fill(parent, x + i * 7, y, 5, 5 + i, Off, "Bar");
        return bars;
    }

    private static void Light(Image[] bars, float volume)
    {
        int lit = Mathf.RoundToInt(volume * bars.Length);
        for (int i = 0; i < bars.Length; i++) bars[i].color = i < lit ? Ui.White : Off;
    }

    // Hub'da orb'lar eve dönerken bu sayaçlara uçar
    public Vector2 CounterScreenPoint(EnemyColor color)
    {
        var rt = countPos[(int)color];
        if (rt == null) return Vector2.zero;
        Vector3 p = rt.TransformPoint(rt.rect.center);
        var cv = rt.GetComponentInParent<Canvas>().rootCanvas;
        return cv.renderMode == RenderMode.ScreenSpaceOverlay ? (Vector2)p : RectTransformUtility.WorldToScreenPoint(cv.worldCamera, p);
    }

    private void Update()
    {
        if (arena) UpdateArena(); else UpdateHub();
    }

    private void UpdateArena()
    {
        if (weapons == null) return;
        if (icons[0] == null) // ArenaHud cüzdanı panelden sonra kurabilir
        {
            FindIcons();
            if (icons[0] != null) slotsBuiltFor = -1;
        }
        if (weapons.Slots.Count != slotsBuiltFor) RebuildSlots();
        int cur = weapons.CurrentIndex;
        for (int i = 0; i < slotWeapon.Length; i++)
        {
            if (slotWeapon[i] < 0) // yalnız orb
            {
                var color = (EnemyColor)(i - 1);
                slotBack[i].color = new Color32(0x12, 0x14, 0x1C, 0xFF);
                slotAmmo[i].text = run.Get(color).ToString();
                slotAmmo[i].color = color.ToColor();
                continue;
            }
            var slot = weapons.Slots[slotWeapon[i]];
            bool sel = slotWeapon[i] == cur;
            // Kullanıcı isteği: seçili kutu silahın rengine bürünür (çerçeve ve şerit tam, zemin koyu tonu)
            Color wc = slot.weapon.DisplayColor;
            wc.a = 1f;
            slotFrame[i].color = sel ? wc : Frame;
            Color.RGBToHSV(wc, out _, out float sat, out _);
            float tint = sat < 0.2f ? 0.1f : 0.28f; // beyaz silahta zemin düz gri olmasın
            slotBack[i].color = sel ? Color.Lerp(new Color32(0x12, 0x14, 0x1C, 0xFF), wc, tint) : (Color)new Color32(0x12, 0x14, 0x1C, 0xFF);
            slotStrip[i].color = sel ? wc : Off;
            if (slot.weapon.colored && run != null && !run.Arcade) // arcade'de mermi sınırsız: sayı yok
            {
                int n = run.Get(slot.weapon.color);
                slotAmmo[i].text = n.ToString();
                slotAmmo[i].color = n > 0 ? slot.weapon.DisplayColor : Grey;
            }
            else slotAmmo[i].text = "";
        }
        slotsSelected = cur;
    }

    private void UpdateHub()
    {
        if (hub != null)
            for (int i = 0; i < 4; i++) counts[i].text = hub.WalletShown(i).ToString();
        Light(musicBars, AudioManager.MusicVolume);   // duraklatma menüsündeki ayar
        Light(effectBars, AudioManager.EffectsVolume);
        if (face == null) return;
        faceTimer -= Time.unscaledDeltaTime;
        if (faceTimer < -0.12f) faceTimer = Random.Range(2.5f, 4.5f);
        face.sprite = faceFrames[faceTimer < 0f ? 1 : 0]; // arada göz kırpar
    }
}
