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
    [SerializeField] private Vector2 viewHalfSize = new Vector2(15f, 8.4375f); // ekranda görünen dünya alanının yarısı

    // Kalp barı: her kalp bir parça
    const float SegmentW = 12f, SegmentH = 7f, SegmentGap = 2f;

    private RectTransform barRoot;
    private RectTransform barFrame;
    private readonly List<Image> segments = new List<Image>();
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
    private TextMeshProUGUI exitText;
    private int shownExitSeconds = -1;

    private readonly List<Image> shieldIcons = new List<Image>();
    private RectTransform shieldRoot;
    private RectTransform guardianRoot;
    private RectTransform guardianFill;
    private Image guardianFillImage;
    const float GuardianBarW = 160f;
    private TextMeshProUGUI roundText;
    private TextMeshProUGUI remainingText;
    private float roundFlash;
    private string shownRound = "";
    private int shownRemaining = -1;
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
        var strip = Ui.Rect(root, "TopStrip", new Vector2(0.5f, 1f), Vector2.zero, new Vector2(2000, 32));
        Ui.Image(strip, null, new Color(0.02f, 0.025f, 0.045f, 0.72f));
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
            Ui.Text(Ui.Rect(root, "Arcade", new Vector2(1, 1), new Vector2(-8, -8), new Vector2(160, 14)),
                "ARCADE · " + GameState.Instance.ArcadeRecordText(), 10, TextAlignmentOptions.TopRight, SoftText);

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

    // ---------- Kalp barı ----------

    private void BuildHeartBar(RectTransform root)
    {
        barRoot = Ui.Rect(root, "HeartBar", new Vector2(0, 1), new Vector2(10, -8), new Vector2(200, 16));
        var heart = Ui.Rect(barRoot, "Heart", new Vector2(0, 0.5f), Vector2.zero, new Vector2(16, 16));
        Ui.Image(heart, heartSprite, Ui.White).preserveAspect = true;

        barFrame = Ui.Rect(barRoot, "Frame", new Vector2(0, 0.5f), new Vector2(18, 0), new Vector2(10, SegmentH + 4));
        Ui.Image(barFrame, null, Ui.Dark);
        heart.SetAsLastSibling(); // kalp barın üstünde dursun
    }

    // En fazla kalp değişirse parçaları yeniden kurar, sonra dolu/boş boyar.
    private void RefreshHearts()
    {
        int max = player.MaxHearts;
        if (segments.Count != max)
        {
            foreach (var s in segments) Destroy(s.gameObject);
            segments.Clear();
            float width = 4 + max * SegmentW + (max - 1) * SegmentGap + 2;
            barFrame.sizeDelta = new Vector2(width, SegmentH + 4);
            // Kalkanlar kalp barının hemen sağında, aynı satırda
            if (shieldRoot != null) shieldRoot.anchoredPosition = new Vector2(10 + 18 + width + 6, -11.5f);
            for (int i = 0; i < max; i++)
            {
                var seg = Ui.Rect(barFrame, "Segment" + i, new Vector2(0, 0.5f),
                    new Vector2(4 + i * (SegmentW + SegmentGap), 0), new Vector2(SegmentW, SegmentH));
                segments.Add(Ui.Image(seg, null, Ui.White));
            }
        }
        for (int i = 0; i < segments.Count; i++)
            segments[i].color = i < player.Hearts ? Ui.White : new Color(0.08f, 0.09f, 0.13f);
    }

    // ---------- Atılma dairesi ----------

    // Sol altta daire içinde atılma ikonu: Space'e basınca boşalır, saat yönünde dolar, dolunca kısa parlar.
    private void BuildDashGauge(RectTransform root)
    {
        mover = player.GetComponent<PlayerController>();
        dashRoot = Ui.Rect(root, "Dash", new Vector2(0, 0), new Vector2(10, 8), new Vector2(26, 26));
        Ui.Image(dashRoot, dashDisc, new Color(0.06f, 0.07f, 0.11f, 0.9f));
        var fill = Ui.Rect(dashRoot, "Fill", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(22, 22));
        dashFillImage = Ui.Image(fill, dashDisc, Ui.Mid);
        dashFillImage.type = Image.Type.Filled;
        dashFillImage.fillMethod = Image.FillMethod.Radial360;
        dashFillImage.fillOrigin = (int)Image.Origin360.Top;
        dashFillImage.fillClockwise = true;
        Ui.Image(Ui.Rect(dashRoot, "Icon", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(10, 10)), dashIcon, Ui.White);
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
        dashFillImage.color = dashPulse > 0f ? Ui.White : ready ? new Color(0.45f, 0.75f, 1f) : new Color(0.25f, 0.3f, 0.45f);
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
            exitText.text = "ÇIKIŞ AÇIK  " + s;
        }
        exitText.enabled = true;
    }

    // ---------- Dalga ve raund ----------

    // Üst ortada küçük "DALGA 2 · RAUND 3/5", altında kalan düşman. Ortada büyük duyuru yazısı (GDD 13).
    private void BuildRoundCounter(RectTransform root)
    {
        roundText = Ui.Text(Ui.Rect(root, "Round", new Vector2(0.5f, 1f), new Vector2(0, -2), new Vector2(220, 14)),
            "", 12, TextAlignmentOptions.Center);
        roundText.fontStyle = FontStyles.Bold;
        remainingText = Ui.Text(Ui.Rect(root, "Remaining", new Vector2(0.5f, 1f), new Vector2(0, -19), new Vector2(220, 12)),
            "", 9, TextAlignmentOptions.Center, SoftText);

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
            guardianRoot = Ui.Rect(root, "GuardianBar", new Vector2(0.5f, 1f), new Vector2(0, -38), new Vector2(GuardianBarW + 2, 12));
            Ui.Text(Ui.Rect(guardianRoot, "Label", new Vector2(0.5f, 1f), new Vector2(0, 2), new Vector2(120, 10)),
                "BEKÇİ", 9, TextAlignmentOptions.Center);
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
        string r = $"DALGA {rounds.Wave} · RAUND {rounds.RoundInWave}/{RoundManager.RoundsPerWave}";
        if (r != shownRound) { shownRound = r; roundText.text = r; }

        if (roundFlash > 0f) roundFlash -= Time.deltaTime;
        roundText.color = roundFlash > 0f ? ExitColor : Ui.White;

        int left = rounds.InBreak || spawner == null ? -2 : spawner.Remaining;
        if (left != shownRemaining)
        {
            shownRemaining = left;
            remainingText.text = left < 0 ? "" : $"{left} düşman";
        }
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
        orbs = new WalletView(root, orbSprite, new Vector2(1, 1), new Vector2(-6, -8), 46f, 11f);
    }
}
