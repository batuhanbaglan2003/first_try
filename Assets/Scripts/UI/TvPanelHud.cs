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

        // Sol: can (kalp + 10 bölmeli LED bar + sayı), altında atılma (>> + 8 bölmeli dolum)
        var left = Module(4, 3, 200, 41, "Health");
        Heart(left, 8, 26, new Color32(0xFF, 0x4D, 0x5E, 0xFF));
        hpSeg = new Image[10];
        for (int i = 0; i < 10; i++) hpSeg[i] = Fill(left, 20 + i * 13, 24, 11, 8, Ui.White);
        hpText = Label(left, 154, 22, 42, "", Ui.White);
        Label(left, 5, 6, 16, ">>", Grey);
        dashSeg = new Image[8];
        for (int i = 0; i < 8; i++) dashSeg[i] = Fill(left, 22 + i * 11, 9, 9, 4, Ui.White);

        // Orta: 2x2 renk sayaçları
        var mid = Module(210, 3, 182, 41, "Counters");
        for (int i = 0; i < 4; i++)
        {
            float cx = 6 + (i % 2) * 90, cy = i < 2 ? 22 : 4;
            var cell = Box(mid, "Cell" + i, cx, cy, 82, 15);
            Ui.Image(cell, null, Off);
            var col = ((EnemyColor)i).ToColor();
            Fill(cell, 0, 0, 2, 15, col);
            var ic = Box(cell, "Icon", 6, 3, 9, 9);
            if (icons[i] != null) Ui.Image(ic, icons[i], col).preserveAspect = true; else Ui.Image(ic, null, col);
            counts[i] = Label(cell, 20, 2, 58, "0", col);
            countPos[i] = cell;
        }

        // Sağ: silah yuvaları sıra hâlinde
        var right = Module(398, 3, 200, 41, "Weapons");
        slotRoot = Box(right, "Slots", 0, 0, 200, 41);
    }

    private void RebuildSlots()
    {
        foreach (Transform c in slotRoot) Destroy(c.gameObject);
        int n = weapons != null ? weapons.Slots.Count : 0;
        slotFrame = new Image[n]; slotBack = new Image[n]; slotAmmo = new TextMeshProUGUI[n];
        float w = 36f, gap = 3f, start = (200f - (n * w + (n - 1) * gap)) * 0.5f;
        for (int i = 0; i < n; i++)
        {
            var slot = weapons.Slots[i];
            var s = Box(slotRoot, "Slot" + i, start + i * (w + gap), 3, w, 35);
            slotFrame[i] = Ui.Image(s, null, Frame);
            var back = Ui.Stretch(s, "Back");
            back.offsetMin = new Vector2(1, 1); back.offsetMax = new Vector2(-1, -1);
            slotBack[i] = Ui.Image(back, null, Off);
            Label(s, 2, 22, 10, (i + 1).ToString(), Grey);
            var ic = Box(s, "Icon", 10, 11, 16, 16);
            if (slot.weapon.icon != null) Ui.Image(ic, slot.weapon.icon, slot.weapon.DisplayColor).preserveAspect = true;
            else Ui.Image(ic, null, slot.weapon.DisplayColor);
            slotAmmo[i] = Label(s, 0, 0, w, "", slot.weapon.DisplayColor, TextAlignmentOptions.Center);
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
        if (health != null)
        {
            float k = health.HealthRatio;
            int lit = Mathf.CeilToInt(k * hpSeg.Length - 0.001f);
            bool low = k <= 0.3f && Mathf.Repeat(Time.unscaledTime, 0.6f) < 0.3f;
            for (int i = 0; i < hpSeg.Length; i++)
                hpSeg[i].color = i < lit ? (low ? (Color)new Color32(0xFF, 0x4D, 0x5E, 0xFF) : Ui.White) : Off;
            hpText.text = health.Health.ToString();
        }
        if (mover != null)
        {
            float d = mover.DashReady;
            int lit = Mathf.FloorToInt(d * dashSeg.Length + 0.001f);
            for (int i = 0; i < dashSeg.Length; i++) dashSeg[i].color = i < lit ? (d >= 1f ? Ui.White : Grey) : Off;
        }
        for (int i = 0; i < 4; i++)
            if (run != null) counts[i].text = run.Get((EnemyColor)i).ToString();

        if (weapons == null) return;
        if (weapons.Slots.Count != slotsBuiltFor) RebuildSlots();
        int cur = weapons.CurrentIndex;
        for (int i = 0; i < slotsBuiltFor; i++)
        {
            var slot = weapons.Slots[i];
            bool sel = i == cur;
            slotFrame[i].color = sel ? Ui.White : Frame;
            slotBack[i].color = sel ? (Color)new Color32(0x2E, 0x32, 0x48, 0xFF) : Off;
            if (slot.weapon.colored && run != null)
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
        // Ses barları hafifçe oynar (süs)
        if (volBars != null)
        {
            int lit = 5 + Mathf.RoundToInt(Mathf.PerlinNoise(Time.unscaledTime * 1.5f, 0f) * 3f);
            for (int i = 0; i < volBars.Length; i++) volBars[i].color = i < lit ? Ui.White : Off;
        }
    }
}
