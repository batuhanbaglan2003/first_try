using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Arena HUD'u (GDD 13): üstte ince koyu şerit; sol üstte kalp barı ve yanında kalkanlar, sol altta atılma dairesi, sağ üstte eldeki orb'lar (harcanınca parlar),
// üst ortada dalga ve raund sayacı, kalan düşman, çıkış kapısı yazısı ve kombo,
// ortada dalga başı ve sonu büyük yazıları, altta geçen süre, sağ altta silah kartları,
// ekran kenarında ekran dışındaki düşmanların ve kapının okları, düşmanların üstünde hasar sayıları.
// Parçalar açılışta koddan kurulur.
// Boss sahnesinde de kullanılır: orada tur (tracker), raund ve çıkarıcı yoktur, orb sayaçları gösterilmez.
public class ArenaHud : MonoBehaviour
{
    [SerializeField] private PlayerHealth player;
    [SerializeField] private RunTracker tracker;
    [SerializeField] private WeaponController weapons;
    [SerializeField] private RoundManager rounds;
    [SerializeField] private WaveSpawner spawner;
    [SerializeField] private Sprite heartSprite;
    [SerializeField] private Sprite orbSprite;
    [SerializeField] private Sprite shieldSprite; // boşsa orb ikonu kullanılır
    [SerializeField] private Sprite cardSprite;
    [SerializeField] private Sprite arrowSprite;
    [SerializeField] private Sprite dashDisc; // atılma dairesinin zemini ve dolgusu
    [SerializeField] private Sprite dashIcon;
    [SerializeField] private Sprite dashRing; // ince halka: dolum göstergesi
    [SerializeField] private Vector2 viewHalfSize = new Vector2(15f, 8.4375f); // ekranda görünen dünya alanının yarısı (480x270)

    // Kalp barı: her kalp bir parça
    const float HealthBarW = 84f;
    private Image healthFill, healthLag, healthShine;
    private static readonly Color HealthColor = new Color(1f, 0.22f, 0.32f);
    private TMPro.TextMeshProUGUI healthText;
    private float lagRatio = 1f, lagHold, healFlash;

    private RectTransform barRoot;
    private RectTransform barFrame;
    private WalletView orbs;
    private readonly int[] shownOrbs = { -1, -1, -1, -1 };
    private readonly float[] orbFlash = new float[4]; // orb harcanınca sayı kısa bir an beyaz parlar
    const float OrbFlashTime = 0.1f;
    private TextMeshProUGUI timerText;
    private int shownSeconds = -1;
    private WeaponCards cards;
    private PlayerController mover;
    private RectTransform dashRoot;
    private Image dashFillImage;
    private bool dashWasReady = true;
    private float dashPulse;
    private Image dashIconImage;
    private TextMeshProUGUI exitText;
    private int shownExitSeconds = -1;

    private readonly List<Image> shieldIcons = new List<Image>();
    private RectTransform shieldRoot;
    private RectTransform guardianRoot;
    private RectTransform guardianFill;
    private Image guardianFillImage;
    const float GuardianBarW = 160f;
    private TextMeshProUGUI roundText;
    private Image roundProgress;
    const float RoundBarW = 130f;
    private float roundFlash;
    private string shownRound = "";
    private CanvasGroup announceGroup;
    private TextMeshProUGUI announceTitle;
    private TextMeshProUGUI announceSub;
    private float announceTimer;
    const float AnnounceTime = 2f;

    static readonly Color SoftText = new Color(0.72f, 0.74f, 0.82f);
    static readonly Color ExitColor = new Color32(0xB5, 0x8C, 0xFF, 0xFF);

    private void Start()
    {
        var root = (RectTransform)transform;
        // Üst şerit: kalpler, raund yazısı ve orb'lar aynı koyu bandın içinde dursun
        Ui.TopStrip(root);
        // Oklar en altta: HUD parçaları üstlerinde kalsın
        gameObject.AddComponent<OffscreenArrows>().Build(root, arrowSprite, viewHalfSize);
        gameObject.AddComponent<DamageNumbers>().Build(root, viewHalfSize);
        BuildHeartBar(root);
        BuildDashGauge(root);
        shieldRoot = Ui.Rect(root, "Shields", new Vector2(0, 1), new Vector2(120, -11), new Vector2(60, 9));
        player.ShieldsChanged += RefreshShields;
        RefreshShields();
        if (tracker != null && !tracker.Arcade) BuildOrbCounters(root);
        else if (tracker != null) // arcade: orb sayaçlarının yerinde rekor
            Ui.Text(Ui.Rect(root, "Arcade", new Vector2(1, 1), new Vector2(-10, -7), new Vector2(300, 16)),
                "ARCADE", 10, TextAlignmentOptions.Right, SoftText).textWrappingMode = TMPro.TextWrappingModes.NoWrap;

        BuildRoundCounter(root);
        exitText = Ui.Text(Ui.Rect(root, "Exit", new Vector2(0.5f, 1f), new Vector2(0, -48), new Vector2(200, 16)),
            "", 12, TextAlignmentOptions.Center, ExitColor);
        exitText.fontStyle = FontStyles.Bold;
        exitText.enabled = false;
        gameObject.AddComponent<ComboCounter>().Build(root, player);

        timerText = Ui.Text(Ui.Rect(root, "Timer", new Vector2(0.5f, 0f), new Vector2(0, 6), new Vector2(80, 16)),
            "0:00", 12, TextAlignmentOptions.Bottom);

        cards = gameObject.AddComponent<WeaponCards>();
        cards.Build(root, weapons, cardSprite);

        player.HealthChanged += RefreshHearts;
        RefreshHearts();
    }

    private void OnEnable()
    {
        if (rounds == null) return;
        rounds.Announced += Announce;
        rounds.RoundStarted += OnRoundStarted;
    }

    private void OnDisable()
    {
        if (rounds == null) return;
        rounds.Announced -= Announce;
        rounds.RoundStarted -= OnRoundStarted;
    }

    private void OnDestroy()
    {
        if (player != null)
        {
            player.HealthChanged -= RefreshHearts;
            player.ShieldsChanged -= RefreshShields;
        }
    }

    private void Update()
    {
        for (int i = 0; i < 4 && orbs != null; i++)
        {
            int n = tracker.Get((EnemyColor)i);
            if (n != shownOrbs[i])
            {
                if (n < shownOrbs[i]) orbFlash[i] = OrbFlashTime;
                shownOrbs[i] = n;
                orbs.Set(i, n);
            }
            if (orbFlash[i] > 0f)
            {
                orbFlash[i] -= Time.deltaTime;
                orbs.Text(i).color = orbFlash[i] > 0f ? Ui.White : ((EnemyColor)i).ToColor();
            }
        }

        RefreshDash();
        AnimateHealth();
        RefreshExit();
        RefreshRound();
        RefreshAnnounce();
        RefreshGuardian();

        int seconds = Mathf.FloorToInt(tracker != null ? tracker.Elapsed : Time.timeSinceLevelLoad);
        if (seconds != shownSeconds)
        {
            shownSeconds = seconds;
            timerText.text = $"{seconds / 60}:{seconds % 60:00}";
        }
    }

    // ---------- Can barı ----------
    // Tek düz bar (GDD 5): hasar alınca beyaz "iz" kalır ve yavaşça erir, iyileşince bar kısa yeşil parlar.

    private void BuildHeartBar(RectTransform root)
    {
        barRoot = Ui.Rect(root, "HealthBar", new Vector2(0, 1), new Vector2(10, -7), new Vector2(240, 16));
        var heart = Ui.Rect(barRoot, "Heart", new Vector2(0, 0.5f), Vector2.zero, new Vector2(16, 16));
        Ui.Image(heart, heartSprite, HealthColor).preserveAspect = true;

        // Canlı kırmızı bar: koyu kırmızı zemin, neon kırmızı dolgu, üstünde ince parlak şerit
        barFrame = Ui.Rect(barRoot, "Frame", new Vector2(0, 0.5f), new Vector2(20, 0), new Vector2(HealthBarW + 4, 10));
        Ui.Box(barFrame, HealthColor * 0.7f);
        Ui.Image(Ui.Rect(barFrame, "Back", new Vector2(0, 0.5f), new Vector2(2, 0), new Vector2(HealthBarW, 6)), null, new Color(0.25f, 0.05f, 0.08f));
        healthLag = Ui.Image(Ui.Rect(barFrame, "Lag", new Vector2(0, 0.5f), new Vector2(2, 0), new Vector2(HealthBarW, 6)), null, new Color(1f, 0.92f, 0.92f));
        healthFill = Ui.Image(Ui.Rect(barFrame, "Fill", new Vector2(0, 0.5f), new Vector2(2, 0), new Vector2(HealthBarW, 6)), null, HealthColor);
        healthShine = Ui.Image(Ui.Rect(barFrame, "Shine", new Vector2(0, 0.5f), new Vector2(2, 2), new Vector2(HealthBarW, 1)), null, new Color(1f, 0.75f, 0.78f));
        healthText = Ui.Text(Ui.Rect(barRoot, "Value", new Vector2(0, 0.5f), new Vector2(20 + HealthBarW + 10, 1), new Vector2(40, 14)),
            "100", 11, TMPro.TextAlignmentOptions.Left, Ui.White);
        if (shieldRoot != null) shieldRoot.anchoredPosition = new Vector2(10 + 20 + HealthBarW + 4 + 40, -11.5f);
        heart.SetAsLastSibling();
        player.Healed += _ => healFlash = 0.5f;
        lagRatio = player.HealthRatio;
    }

    private void RefreshHearts()
    {
        float k = player.HealthRatio;
        if (k > lagRatio) lagRatio = k; // iyileşmede iz beklemez
        healthFill.rectTransform.sizeDelta = new Vector2(HealthBarW * k, 6);
        healthShine.rectTransform.sizeDelta = new Vector2(HealthBarW * k, 1);
        healthText.text = player.Health.ToString();
        if (shieldRoot != null) shieldRoot.anchoredPosition = new Vector2(10 + 20 + HealthBarW + 4 + 40, -11.5f);
    }

    private void AnimateHealth()
    {
        if (healthFill == null) return;
        float k = player.HealthRatio;
        lagHold -= Time.deltaTime;
        if (lagRatio > k)
        {
            if (lagHold <= 0f) lagRatio = Mathf.MoveTowards(lagRatio, k, Time.deltaTime * 0.5f);
        }
        else lagHold = 0.35f; // yeni hasarda iz biraz bekler
        healthLag.rectTransform.sizeDelta = new Vector2(HealthBarW * lagRatio, 6);

        if (healFlash > 0f) healFlash -= Time.deltaTime;
        Color baseColor = k <= 0.25f ? Color.Lerp(HealthColor, Ui.White, 0.5f + 0.5f * Mathf.Sin(Time.time * 10f)) : HealthColor;
        healthFill.color = healFlash > 0f ? Color.Lerp(baseColor, EnemyColor.Green.ToColor(), healFlash / 0.5f) : baseColor;
    }

    // ---------- Atılma dairesi ----------

    // Sol altta daire içinde atılma ikonu: Space'e basınca boşalır, saat yönünde dolar, dolunca kısa parlar.
    private void BuildDashGauge(RectTransform root)
    {
        mover = player.GetComponent<PlayerController>();
        // Duvar stili: koyu daire, ince halka saat yönünde dolar, beyaz ikon
        dashRoot = Ui.Rect(root, "Dash", new Vector2(0, 0), new Vector2(30, 22), new Vector2(34, 34));
        dashRoot.pivot = new Vector2(0.5f, 0.5f);
        dashRoot.anchoredPosition = new Vector2(46, 40);
        Ui.Image(dashRoot, dashDisc, Ui.RowFill);
        Ui.Image(Ui.Stretch(dashRoot, "Track"), dashRing, Ui.Dark);
        var fill = Ui.Stretch(dashRoot, "Fill");
        dashFillImage = Ui.Image(fill, dashRing, Ui.White);
        dashFillImage.type = Image.Type.Filled;
        dashFillImage.fillMethod = Image.FillMethod.Radial360;
        dashFillImage.fillOrigin = (int)Image.Origin360.Top;
        dashFillImage.fillClockwise = true;
        dashIconImage = Ui.Image(Ui.Rect(dashRoot, "Icon", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(20, 20)), dashIcon, Ui.White);
    }

    private void RefreshDash()
    {
        if (mover == null || dashFillImage == null) return;
        float k = mover.DashReady;
        bool ready = k >= 1f;
        dashFillImage.fillAmount = k;
        if (ready && !dashWasReady) dashPulse = 0.25f; // hak geri geldi
        dashWasReady = ready;
        if (dashPulse > 0f) dashPulse -= Time.deltaTime;
        // Halka ve ikon elindeki silahın renginde (temel silahta beyaz; 0.31), dolarken sönük
        Color wc = weapons != null && weapons.Slots.Count > 0 ? weapons.Slots[weapons.CurrentIndex].weapon.DisplayColor : Ui.White;
        dashFillImage.color = dashPulse > 0f ? Ui.White : ready ? wc : Color.Lerp(wc, new Color(0.3f, 0.32f, 0.4f), 0.55f);
        if (dashIconImage != null) dashIconImage.color = ready ? wc : Color.Lerp(wc, new Color(0.3f, 0.32f, 0.4f), 0.4f);
        float s = 1f + Mathf.Max(0f, dashPulse) * 0.8f;
        dashRoot.localScale = new Vector3(s, s, 1f);
    }

    // ---------- Çıkış kapısı ----------

    private void RefreshExit()
    {
        var portal = ExitPortal.Current;
        if (portal == null || tracker == null || tracker.Ended)
        {
            exitText.enabled = false;
            shownExitSeconds = -1;
            return;
        }
        int s = Mathf.CeilToInt(portal.TimeLeft);
        if (s != shownExitSeconds)
        {
            shownExitSeconds = s;
            exitText.text = Loc.T("ÇIKIŞ AÇIK  ", "EXIT OPEN  ") + s;
        }
        exitText.enabled = true;
    }

    // ---------- Dalga ve raund ----------

    // Üst ortada küçük "DALGA 2 · RAUND 3/5", altında kalan düşman. Ortada büyük duyuru yazısı (GDD 13).
    private void BuildRoundCounter(RectTransform root)
    {
        // Dalga/raund ve kalan düşman tek satırda, şeridin dikey ortasında
        roundText = Ui.Text(Ui.Rect(root, "Round", new Vector2(0.5f, 1f), new Vector2(0, -4), new Vector2(360, 14)),
            "", 12, TextAlignmentOptions.Center);
        // Raundun ilerlemesi: yazının altında ince çizgi, düşman öldükçe dolar (sayı yok)
        var track = Ui.Rect(root, "RoundProgress", new Vector2(0.5f, 1f), new Vector2(0, -21), new Vector2(RoundBarW, 2));
        Ui.Image(track, null, Ui.Dark);
        roundProgress = Ui.Image(Ui.Rect(track, "Fill", new Vector2(0, 0.5f), Vector2.zero, new Vector2(0, 2)), null, Ui.White);
        roundText.fontStyle = FontStyles.Bold;
        roundText.textWrappingMode = TMPro.TextWrappingModes.NoWrap;

        var group = Ui.Rect(root, "Announce", new Vector2(0.5f, 0.5f), new Vector2(0, 50), new Vector2(500, 60));
        announceGroup = group.gameObject.AddComponent<CanvasGroup>();
        announceGroup.alpha = 0f;
        announceTitle = Ui.Text(Ui.Rect(group, "Title", new Vector2(0.5f, 1f), Vector2.zero, new Vector2(500, 36)),
            "", 32, TextAlignmentOptions.Center);
        announceTitle.fontStyle = FontStyles.Bold;
        announceTitle.textWrappingMode = TextWrappingModes.NoWrap;
        announceSub = Ui.Text(Ui.Rect(group, "Sub", new Vector2(0.5f, 0f), Vector2.zero, new Vector2(500, 18)),
            "", 12, TextAlignmentOptions.Center, SoftText);
    }

    private void OnRoundStarted() => roundFlash = 0.3f;

    // Kalkan simgeleri: atılma çubuğunun yanında, kalkan başına bir halka (GDD 13)
    private void RefreshShields()
    {
        if (shieldRoot == null) return;
        int max = player.MaxShields;
        while (shieldIcons.Count < max)
        {
            var r = Ui.Rect(shieldRoot, "Shield" + shieldIcons.Count, new Vector2(0, 0.5f), new Vector2(shieldIcons.Count * 12, 0), new Vector2(9, 9));
            shieldIcons.Add(Ui.Image(r, shieldSprite != null ? shieldSprite : orbSprite, Ui.White));
        }
        for (int i = 0; i < shieldIcons.Count; i++)
        {
            shieldIcons[i].gameObject.SetActive(i < max);
            shieldIcons[i].color = i < player.Shields ? new Color(0.75f, 0.9f, 1f) : new Color(0.2f, 0.22f, 0.3f);
        }
    }

    // Bekçi can barı: üst ortada, kalan düşman yazısının altında (GDD 8.1)
    private void RefreshGuardian()
    {
        var g = spawner != null ? spawner.Guardian : null;
        if (guardianRoot == null)
        {
            var root = (RectTransform)transform;
            guardianRoot = Ui.Rect(root, "GuardianBar", new Vector2(0.5f, 1f), new Vector2(0, -36), new Vector2(GuardianBarW + 2, 12));
            Ui.Text(Ui.Rect(guardianRoot, "Label", new Vector2(0.5f, 1f), new Vector2(0, 2), new Vector2(120, 10)),
                Loc.T("BEKÇİ", "WARDEN"), 9, TextAlignmentOptions.Center);
            var frame = Ui.Rect(guardianRoot, "Frame", new Vector2(0.5f, 0f), Vector2.zero, new Vector2(GuardianBarW + 2, 5));
            Ui.Image(frame, null, Ui.Dark);
            guardianFill = Ui.Rect(frame, "Fill", new Vector2(0, 0.5f), new Vector2(1, 0), new Vector2(GuardianBarW, 3));
            guardianFillImage = Ui.Image(guardianFill, null, Ui.White);
        }
        guardianRoot.gameObject.SetActive(g != null);
        if (g == null) return;
        guardianFill.sizeDelta = new Vector2(GuardianBarW * g.HealthRatio, 3);
        guardianFillImage.color = g.ColorType.ToColor();
    }

    // Ortada büyük duyuru (dalga yazıları, boss'un aşama rengi)
    public void Announce(string title, string subtitle)
    {
        announceTitle.text = title;
        announceSub.text = subtitle;
        announceTimer = AnnounceTime;
    }

    private void RefreshRound()
    {
        if (rounds == null || rounds.Round <= 0) return;
        int left = rounds.InBreak || spawner == null ? -2 : spawner.Remaining;
        string r = Loc.T("DALGA", "WAVE") + $" {rounds.Wave} · " + Loc.T("RAUND", "ROUND") + $" {rounds.RoundInWave}/{RoundManager.RoundsPerWave}";
        if (r != shownRound) { shownRound = r; roundText.text = r; }
        float total = spawner != null ? Mathf.Max(1, spawner.RoundTotal) : 1f;
        float prog = left < 0 ? 1f : Mathf.Clamp01(1f - left / total);
        roundProgress.rectTransform.sizeDelta = new Vector2(RoundBarW * prog, 2);
        roundProgress.color = left < 0 ? ExitColor : Ui.White;

        if (roundFlash > 0f) roundFlash -= Time.deltaTime;
        roundText.color = roundFlash > 0f ? ExitColor : Ui.White;

    }

    // Belirir, 2 sn durur, son yarım saniyede söner. Hafifçe büyüyerek gelir.
    private void RefreshAnnounce()
    {
        if (announceTimer <= 0f) { announceGroup.alpha = 0f; return; }
        announceTimer -= Time.deltaTime;
        float age = AnnounceTime - announceTimer;
        float fadeIn = Mathf.Clamp01(age / 0.15f);
        float fadeOut = Mathf.Clamp01(announceTimer / 0.5f);
        announceGroup.alpha = Mathf.Min(fadeIn, fadeOut);
        float scale = Mathf.Lerp(1.3f, 1f, Mathf.Clamp01(age / 0.2f));
        announceGroup.transform.localScale = new Vector3(scale, scale, 1f);
    }

    // ---------- Orb sayaçları ----------

    private void BuildOrbCounters(RectTransform root)
    {
        // İkon ile sayı arasında boşluk, renkler sabit aralıklı: sayı büyüse de yerler kaymaz
        orbs = new WalletView(root, orbSprite, new Vector2(1, 1), new Vector2(-8, -7), 48f, 11f);
    }
}
