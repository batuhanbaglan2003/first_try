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
    private RectTransform root;
    private PlayerHealth health;
    private PlayerController mover;
    private RunTracker run;
    private WeaponController weapons;
    private HubHud hub;
    private Sprite[] icons = new Sprite[4];

    private Image[] hpSeg, dashSeg;
    private TextMeshProUGUI hpText;
    private readonly TextMeshProUGUI[] counts = new TextMeshProUGUI[4];
    private readonly RectTransform[] countPos = new RectTransform[4];
    private RectTransform slotRoot;
    private int slotsBuiltFor = -1, slotsSelected = -1;
    private Image[] slotFrame, slotBack;
    private TextMeshProUGUI[] slotAmmo;
    private Image[] volBars;

    public void Build(bool arenaMode)
    {
        Instance = this;
        arena = arenaMode;
        root = (RectTransform)transform;
        // Cüzdan ikonları gizlenen normal cüzdandan alınır (üçgen, damla, elmas, kare)
        foreach (var w in root.GetComponentInParent<Canvas>().rootCanvas.GetComponentsInChildren<RectTransform>(true))
        {
            if (w.name != "Wallet") continue;
            for (int i = 0; i < 4; i++)
            {
                var ic = w.Find("Color" + i + "/Icon");
                if (ic != null && ic.TryGetComponent(out Image im)) icons[i] = im.sprite;
            }
            break;
        }
        if (arena) BuildArena(); else BuildHub();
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

    private void Heart(Transform p, float x, float y, Color c)
    {
        Fill(p, x, y + 3, 2, 3, c); Fill(p, x + 4, y + 3, 2, 3, c);
        Fill(p, x - 1, y + 2, 8, 2, c); Fill(p, x, y + 1, 6, 1, c); Fill(p, x + 1, y, 4, 1, c);
        Fill(p, x + 2, y - 1, 2, 1, c);
    }

    // ---- Arena A: üç bölmeli konsol ----
    private void BuildArena()
    {
        health = FindAnyObjectByType<PlayerHealth>();
        mover = health != null ? health.GetComponent<PlayerController>() : null;
        run = FindAnyObjectByType<RunTracker>();
        weapons = health != null ? health.GetComponent<WeaponController>() : FindAnyObjectByType<WeaponController>();

        // Görev P (kullanıcı seçimi, docs/mockups/P/tv_panel_v2.png): sol A (ibreli can göstergesi), sağ B (kanal tuşu yuvalar).
        // Atılma: TV'nin güç düğmesi; çevresindeki halka dolar, dolunca düğme yanar.
        var hp = Module(4, 3, 186, 41, "Health");
        Label(hp, 5, 27, 20, "HP", Grey);
        // Kadran: 180° yay üstünde 13 nokta (soldaki üçü kırmızı bölge), ortadan dönen ibre
        gaugeDots = new Image[13];
        for (int i = 0; i < gaugeDots.Length; i++)
        {
            float ang = Mathf.PI * (1f - i / (float)(gaugeDots.Length - 1));
            float r = i % 3 == 0 ? 27f : 26f;
            float sz = i % 3 == 0 ? 3f : 2f;
            gaugeDots[i] = Fill(hp, GaugeX + Mathf.Cos(ang) * r - sz * 0.5f, GaugeY + Mathf.Sin(ang) * r - sz * 0.5f, sz, sz, Ui.White);
        }
        needle = Fill(hp, GaugeX, GaugeY, 1, 22, Ui.White, "Needle");
        needle.rectTransform.pivot = new Vector2(0.5f, 0f);
        needle.rectTransform.anchoredPosition = new Vector2(GaugeX, GaugeY);
        Fill(hp, GaugeX - 2, GaugeY - 2, 5, 5, Grey, "Hub");
        // Sayısal gösterge: gömülü koyu cam
        var read = Box(hp, "Readout", 120, 6, 60, 22);
        Ui.Image(read, null, Frame);
        var glass = Ui.Stretch(read, "Glass");
        glass.offsetMin = new Vector2(1, 1); glass.offsetMax = new Vector2(-1, -1);
        Ui.Image(glass, null, new Color32(0x07, 0x08, 0x0C, 0xFF));
        hpText = Ui.Text(Ui.Stretch(read, "Num"), "", 18, TextAlignmentOptions.Center, Ui.White);
        hpText.textWrappingMode = TextWrappingModes.NoWrap;

        var dash = Module(194, 3, 100, 41, "Dash");
        Label(dash, 5, 27, 26, "DSH", Grey);
        rdyLed = Fill(dash, 7, 8, 4, 4, Off, "Ready");
        ring = new Image[20];
        for (int i = 0; i < ring.Length; i++)
        {
            float ang = Mathf.PI * 0.5f - i / (float)ring.Length * Mathf.PI * 2f; // tepeden saat yönünde
            ring[i] = Fill(dash, PowerX + Mathf.Cos(ang) * 14f - 1f, PowerY + Mathf.Sin(ang) * 14f - 1f, 2, 2, Off);
        }
        // Güç simgesi: tepesi açık küçük halka + dikey çizgi
        var icon = new System.Collections.Generic.List<Image>();
        for (int i = 0; i < 14; i++)
        {
            float ang = Mathf.PI * 0.5f + 0.55f + i / 13f * (Mathf.PI * 2f - 1.1f);
            icon.Add(Fill(dash, PowerX + Mathf.Cos(ang) * 6f - 1f, PowerY + Mathf.Sin(ang) * 6f - 1f, 2, 2, Off));
        }
        icon.Add(Fill(dash, PowerX - 1f, PowerY, 2, 8, Off));
        powerIcon = icon.ToArray();
        powerRoot = dash;

        // Sağ: silah yuvaları (B: dokunmatik kanal tuşları)
        var right = Module(300, 3, 298, 41, "Weapons");
        slotRoot = Box(right, "Slots", 0, 0, 298, 41);
    }

    const float GaugeX = 62f, GaugeY = 6f, PowerX = 62f, PowerY = 20f;
    private Image[] gaugeDots, ring, powerIcon;
    private Image needle, rdyLed;
    private RectTransform powerRoot;
    private Image[] slotStrip;
    private bool dashWasReady;
    private float dashFlash;

    private void RebuildSlots()
    {
        foreach (Transform c in slotRoot) Destroy(c.gameObject);
        int n = weapons != null ? weapons.Slots.Count : 0;
        bool showAmmo = run != null && !run.Arcade;
        slotFrame = new Image[n]; slotBack = new Image[n]; slotAmmo = new TextMeshProUGUI[n];
        slotStrip = new Image[n];
        float w = 54f, gap = 4f, start = (298f - (n * w + (n - 1) * gap)) * 0.5f, h = 35f;
        for (int i = 0; i < n; i++)
        {
            var slot = weapons.Slots[i];
            var s = Box(slotRoot, "Slot" + i, start + i * (w + gap), 3, w, h);
            slotFrame[i] = Ui.Image(s, null, Frame);
            var back = Ui.Stretch(s, "Back");
            back.offsetMin = new Vector2(1, 1); back.offsetMax = new Vector2(-1, -1);
            slotBack[i] = Ui.Image(back, null, Off);
            slotStrip[i] = Fill(s, 2, h - 4, w - 4, 2, Off, "Strip");   // üstte LED şerit
            Label(s, 3, h - 17, 10, (i + 1).ToString(), Grey);
            Fill(s, 6, 3, w - 12, 1, Frame, "Under");                   // altta ince çizgi
            // İkon yuvanın tam ortasında (mermi sayısı varsa biraz yukarıda)
            float iconY = (h - 20f) * 0.5f + (showAmmo ? 4f : 0f);
            var ic = Box(s, "Icon", (w - 20f) * 0.5f, iconY, 20, 20);
            if (slot.weapon.icon != null) Ui.Image(ic, slot.weapon.icon, slot.weapon.DisplayColor).preserveAspect = true;
            else Ui.Image(ic, null, slot.weapon.DisplayColor);
            slotAmmo[i] = Label(s, 0, 2, w, "", slot.weapon.DisplayColor, TextAlignmentOptions.Center);
        }
        slotsBuiltFor = n;
        slotsSelected = -1;
    }

    // ---- Hub A: büyük LED sayaçlar + yanlarda TV kontrolleri (süs) ----
    private void BuildHub()
    {
        hub = FindAnyObjectByType<HubHud>();
        var left = Module(4, 3, 110, 41, "Channel");
        var ch = Box(left, "Screen", 6, 10, 46, 22);
        Ui.Image(ch, null, new Color32(0x10, 0x18, 0x14, 0xFF));
        Label(ch, 3, 12, 20, "CH", Grey);
        Label(ch, 14, 3, 30, "04", new Color32(0x5C, 0xE0, 0x7A, 0xFF));
        Fill(left, 58, 24, 10, 8, Frame); Fill(left, 58, 12, 10, 8, Frame); // kanal tuşları
        Fill(left, 61, 27, 4, 2, Grey); Fill(left, 61, 15, 4, 2, Grey);
        var knob = Box(left, "Knob", 80, 10, 22, 22);
        Ui.Image(knob, null, Frame);
        Fill(knob, 10, 11, 2, 9, Ui.White);

        var mid = Module(120, 3, 362, 41, "Counters");
        for (int i = 0; i < 4; i++)
        {
            var cell = Box(mid, "Cell" + i, 6 + i * 89, 5, 84, 31);
            Ui.Image(cell, null, Off);
            var col = ((EnemyColor)i).ToColor();
            Fill(cell, 0, 29, 84, 2, col);
            var ic = Box(cell, "Icon", 5, 9, 10, 10);
            if (icons[i] != null) Ui.Image(ic, icons[i], col).preserveAspect = true; else Ui.Image(ic, null, col);
            var t = Ui.Text(Box(cell, "Count", 18, 3, 64, 24), "0", 24, TextAlignmentOptions.Left, col);
            t.textWrappingMode = TextWrappingModes.NoWrap;
            counts[i] = t;
            countPos[i] = cell;
        }

        var right = Module(488, 3, 110, 41, "Volume");
        Label(right, 6, 26, 30, "VOL", Grey);
        volBars = new Image[8];
        for (int i = 0; i < 8; i++) volBars[i] = Fill(right, 6 + i * 6, 6, 4, 4 + i * 2, i < 6 ? Ui.White : Off);
        Fill(right, 64, 24, 12, 10, Frame); Fill(right, 64, 8, 12, 10, Frame);
        Fill(right, 67, 28, 6, 2, Grey); Fill(right, 69, 26, 2, 6, Grey); Fill(right, 67, 12, 6, 2, Grey);
        for (int i = 0; i < 5; i++) Fill(right, 84, 8 + i * 6, 20, 2, Frame); // havalandırma yarıkları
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
        Color red = new Color32(0xFF, 0x4D, 0x5E, 0xFF);
        if (health != null)
        {
            float k = Mathf.Clamp01(health.HealthRatio);
            bool low = k <= 0.3f;
            bool blink = low && Mathf.Repeat(Time.unscaledTime, 0.6f) < 0.3f;
            int lit = Mathf.CeilToInt(k * (gaugeDots.Length - 1) + 0.001f);
            for (int i = 0; i < gaugeDots.Length; i++)
            {
                bool zone = i < 3; // kırmızı bölge
                gaugeDots[i].color = i <= lit ? (zone ? red : Ui.White) : (zone ? red * 0.45f : Off);
            }
            // İbre: boşta sol (180°), doluda sağ (0°); yumuşak ve hafif titrek (analog)
            float want = 180f * (1f - k) + Mathf.Sin(Time.unscaledTime * 23f) * 0.8f;
            needleAngle = Mathf.Lerp(needleAngle, want, 1f - Mathf.Exp(-12f * Time.unscaledDeltaTime));
            needle.rectTransform.localRotation = Quaternion.Euler(0f, 0f, needleAngle - 90f);
            needle.color = low ? red : Ui.White;
            hpText.text = health.Health.ToString();
            hpText.color = blink ? red : Ui.White;
        }
        if (mover != null)
        {
            float d = Mathf.Clamp01(mover.DashReady);
            bool ready = d >= 1f;
            if (ready && !dashWasReady) dashFlash = 0.18f; // dolunca bir kez parlar
            dashWasReady = ready;
            dashFlash = Mathf.Max(0f, dashFlash - Time.unscaledDeltaTime);
            int lit = Mathf.FloorToInt(d * ring.Length + 0.001f);
            Color ringOn = ready ? Ui.White : Grey;
            for (int i = 0; i < ring.Length; i++) ring[i].color = i < lit ? ringOn : Off;
            Color ic = dashFlash > 0f ? Ui.White : ready ? Ui.White : Off;
            foreach (var px in powerIcon) px.color = ic;
            rdyLed.color = ready ? Ui.White : Off;
            float sc = 1f + dashFlash * 0.8f;
            powerRoot.localScale = Vector3.one;
            foreach (var px in powerIcon) px.rectTransform.localScale = new Vector3(sc, sc, 1f);
        }

        if (weapons == null) return;
        if (weapons.Slots.Count != slotsBuiltFor) RebuildSlots();
        int cur = weapons.CurrentIndex;
        for (int i = 0; i < slotsBuiltFor; i++)
        {
            var slot = weapons.Slots[i];
            bool sel = i == cur;
            // Kullanıcı isteği: seçili kutu silahın rengine bürünür (çerçeve ve şerit tam, zemin koyu tonu)
            Color wc = slot.weapon.DisplayColor;
            wc.a = 1f;
            slotFrame[i].color = sel ? wc : Frame;
            slotBack[i].color = sel ? Color.Lerp(new Color32(0x12, 0x14, 0x1C, 0xFF), wc, 0.28f) : (Color)new Color32(0x12, 0x14, 0x1C, 0xFF);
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

    private float needleAngle = 0f;

    private void UpdateHub()
    {
        if (hub != null)
            for (int i = 0; i < 4; i++) counts[i].text = hub.WalletShown(i).ToString();
        // Ses barları hafifçe oynar (süs)
        if (volBars != null)
        {
            int lit = 5 + Mathf.RoundToInt(Mathf.PerlinNoise(Time.unscaledTime * 1.5f, 0f) * 3f);
            for (int i = 0; i < volBars.Length; i++) volBars[i].color = i < lit ? Ui.White : Off;
        }
    }
}
