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
    [SerializeField] private Sprite orbSprite;
    [SerializeField] private Sprite[] tvSprites;      // küçük TV: normal, göz kırpma, vuruş, az can 1-2 (0.38)
    [SerializeField] private Sprite barFill, barBack;  // can dolgusu ve zemini
    [SerializeField] private Sprite[] barNoise;       // hasarda giden kısmın karlanması (2 kare)
    [SerializeField] private Sprite[] armorSprites;   // kalkan zırhı: iç, iç çatlak, dış, dış çatlak
    [SerializeField] private Sprite[] orbIcons;       // renk başına orb şekli
    [SerializeField] private Sprite[] comboFont;      // 0.67: kombo yazısı (ComboFont.aseprite: x, 0-9, KOMBO, COMBO)
    [SerializeField] private Sprite cardSprite;
    [SerializeField] private Sprite arrowSprite;
    [SerializeField] private Sprite dashDisc; // atılma dairesinin zemini ve dolgusu
    [SerializeField] private Sprite dashIcon;
    [SerializeField] private Sprite dashRing; // ince halka: dolum göstergesi
    [SerializeField] private Vector2 viewHalfSize = new Vector2(15f, 8.4375f); // ekranda görünen dünya alanının yarısı (480x270)

    // Can: küçük TV ve zırhlı beyaz bar (0.38)
    const float BarX = 30f, BarW = 84f;
    private static readonly Color LowRed = new Color32(0xFF, 0x3B, 0x4E, 0xFF), LowRedLight = new Color32(0xFF, 0x9A, 0xA4, 0xFF);
    private static readonly Color ArmorColor = new Color(0.85f, 0.93f, 1f);
    private static readonly Color SlotColor = new Color(0.24f, 0.27f, 0.38f);
    private TMPro.TextMeshProUGUI healthText;
    private Image tvImage, fillImage, noiseImage;
    private RectTransform barGroup;
    private readonly Image[] armor = new Image[2];
    private readonly float[] armorBreak = new float[2], armorFlash = new float[2];
    private int lastHealth = -1, shieldsShown = -1;
    private float lagRatio = 1f, lagHold, tvHit, jitter, blinkTimer = 3f;
    private RectTransform barRoot;
    private TubeLayout tube;
    // 0.70: TV panelindeki büyük can barı ve atılma dairesi bunların canlı kopyası (TvPanelHud)
    public RectTransform HealthBarRoot => barRoot;
    public RectTransform DashRoot => dashRoot;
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

    private RectTransform guardianRoot;
    private RectTransform guardianFill;
    private TextMeshProUGUI guardianLabel;
    private Image guardianIcon;
    private RectTransform guardianGhost;
    private Enemy guardianShown;
    private float guardianLast, guardianGhostK, guardianHold;
    const float GuardianBoxW = 152f, GuardianBarW = 118f; // kutu dalga kutusuyla aynı genişlikte
    static readonly Color GuardianGhostColor = new Color32(0x8A, 0x8F, 0xA8, 0xFF);
    private TextMeshProUGUI roundText;
    private Image roundProgress;
    const float RoundBarW = 130f;
    private float roundFlash;
    private bool roundFull;
    const float RoundFlashTime = 0.6f;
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
        tube = TubeLayout.On(gameObject);
        tube.ShowOnly(Ui.TopStrip(root, BossArena.Current != null ? BossHud.Band : Ui.StripH).gameObject, false); // 0.70: TV'siz modda şerit yok, küçük kutular var
        // Oklar en altta: HUD parçaları üstlerinde kalsın
        gameObject.AddComponent<OffscreenArrows>().Build(root, arrowSprite, viewHalfSize);
        gameObject.AddComponent<DamageNumbers>().Build(root, viewHalfSize);
        BuildHeartBar(root);
        BuildDashGauge(root);
        player.ShieldsChanged += RefreshShields;
        RefreshShields();
        if (tracker != null && !tracker.Arcade) BuildOrbCounters(root);
        else if (tracker != null && !GameState.Instance.ReplayWaves) // arcade: orb sayaçlarının yerinde rekor
        {
            var arcade = Ui.Rect(root, "Arcade", new Vector2(1, 1), new Vector2(-10, -7), new Vector2(300, 16));
            Ui.Text(arcade, "ARCADE", 10, TextAlignmentOptions.Right, SoftText).textWrappingMode = TMPro.TextWrappingModes.NoWrap;
            tube.Move(arcade, new Vector2(0, -2));
            tube.Plate(root, new Vector2(1, 1), new Vector2(-2, -5), new Vector2(54, 24));
        }

        BuildRoundCounter(root);
        exitText = Ui.Text(Ui.Rect(root, "Exit", new Vector2(0.5f, 1f), new Vector2(0, -48), new Vector2(200, 16)),
            "", 12, TextAlignmentOptions.Center, ExitColor);
        exitText.fontStyle = FontStyles.Bold;
        exitText.enabled = false;
        // Renk serisi (GDD 0.49): eski kombo sayacının yerini aldı, her rengin sayacının altında; arcade'de yok
        // Kombo her yerde: normal tur ve arcade'de renk serisi (arcade'de ödülsüz), boss'ta boss'a vuruş kombosu (StreakView)
        {
            gameObject.AddComponent<StreakView>().Build(root, comboFont);
            // Seri basamak atlayınca o rengin orb sayacı bir an parlar: ödülün nereye gittiği belli olsun
            streak = ColorStreak.Instance;
            if (streak != null)
            {
                streak.LevelChanged += OnStreakLevel;
                streak.Broken += OnStreakBroken;
            }
        }

        timerText = Ui.Text(Ui.Rect(root, "Timer", new Vector2(0.5f, 0f), new Vector2(0, 6), new Vector2(80, 16)),
            "0:00", 12, TextAlignmentOptions.Bottom);
        tube.Move(timerText.rectTransform, new Vector2(0, 2));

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

    private ColorStreak streak;
    private readonly int[] streakLevel = new int[4];
    const float StreakFlashTime = 0.45f;

    private void OnStreakLevel(EnemyColor c, int level)
    {
        int i = (int)c;
        if (level > streakLevel[i]) orbFlash[i] = StreakFlashTime;
        streakLevel[i] = level;
    }

    private void OnStreakBroken() => System.Array.Clear(streakLevel, 0, 4);

    private void OnDestroy()
    {
        if (streak != null)
        {
            streak.LevelChanged -= OnStreakLevel;
            streak.Broken -= OnStreakBroken;
        }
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
        AnimateArmor();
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
    // Sol üstte küçük TV (ekranda çocuğun yüzü) ve beyaz, tarama çizgili, 6 dilimli bar (0.38).
    // Hasarda giden kısım karlanıp söner, bar bir an sıçrar, TV parazitlenir; can %25'in altında bar kırmızı, TV karlı.
    // Kalkanlar barı saran zırh katlarıdır: vuruşta dış kat çatlayıp dağılır, dolunca kısa parlar.

    static Sprite Pick(Sprite[] arr, int i) => arr != null && i < arr.Length ? arr[i] : null;

    // Aseprite kareleri boş kenarlarından kırpılır: kareyi kendi boyunda, kanvastaki yerine (ebeveynin ortası) koy
    static void SetTrimmed(Image img, Sprite s)
    {
        if (img.sprite == s) return;
        img.sprite = s;
        if (s == null) return;
        var rt = img.rectTransform;
        rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
        rt.sizeDelta = s.rect.size;
        rt.pivot = new Vector2(s.pivot.x / s.rect.width, s.pivot.y / s.rect.height);
        rt.anchoredPosition = Vector2.zero;
    }

    static Image Filled(RectTransform rt, Sprite sprite, Color color)
    {
        var img = Ui.Image(rt, sprite, color);
        img.type = Image.Type.Filled;
        img.fillMethod = Image.FillMethod.Horizontal;
        img.fillOrigin = (int)Image.OriginHorizontal.Left;
        return img;
    }

    private void BuildHeartBar(RectTransform root)
    {
        barRoot = Ui.Rect(root, "HealthBar", new Vector2(0, 1), new Vector2(8, -4), new Vector2(240, 18));
        CrtEffect.RegisterPanelItem(barRoot, new Vector2(0f, 0.5f), new Vector2(12f, 0f)); // 0.69: TV'li modda kasanın alt panelinde
        tvImage = Ui.Image(Ui.Rect(barRoot, "TV", new Vector2(0, 0.5f), Vector2.zero, new Vector2(22, 18)), Pick(tvSprites, 0), Ui.White);

        barGroup = Ui.Rect(barRoot, "Bar", new Vector2(0, 0.5f), new Vector2(BarX - 4f, 0), new Vector2(BarW + 10f, 16));
        for (int i = 1; i >= 0; i--)   // dış kat altta
        {
            var holder = Ui.Rect(barGroup, "Armor" + i, new Vector2(0, 0.5f), Vector2.zero, new Vector2(BarW + 10f, 16));
            armor[i] = Ui.Image(Ui.Rect(holder, "Frame", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(BarW + 10f, 16)), null, ArmorColor);
            SetTrimmed(armor[i], Pick(armorSprites, i * 2));
        }
        Ui.Image(Ui.Rect(barGroup, "Back", new Vector2(0, 0.5f), new Vector2(4, 0), new Vector2(BarW + 2f, 8)), barBack, new Color(0.52f, 0.52f, 0.56f));
        noiseImage = Filled(Ui.Rect(barGroup, "Noise", new Vector2(0, 0.5f), new Vector2(5, 0), new Vector2(BarW, 6)), Pick(barNoise, 0), Ui.White);
        fillImage = Filled(Ui.Rect(barGroup, "Fill", new Vector2(0, 0.5f), new Vector2(5, 0), new Vector2(BarW, 6)), barFill, Ui.White);

        healthText = Ui.Text(Ui.Rect(barRoot, "Value", new Vector2(0, 0.5f), new Vector2(BarX + BarW + 10f, 1), new Vector2(30, 14)),
            "100", 11, TMPro.TextAlignmentOptions.Left, Ui.White);
        lagRatio = player.HealthRatio;
        tube.Move(barRoot, new Vector2(-1, -4)); // 0.71: arayüz de büküldüğü için kutular tek hizada, kenara yakın
        tube.Plate(barRoot, new Vector2(0, 0.5f), new Vector2(-5, 0), new Vector2(154, 24));
    }

    static float Px(float k) => Mathf.Round(Mathf.Clamp01(k) * BarW) / BarW;   // piksel piksel kırp

    private void RefreshHearts()
    {
        int hp = player.Health;
        if (lastHealth >= 0 && hp < lastHealth) { tvHit = 0.3f; jitter = 0.12f; lagHold = 0.3f; }
        if (player.HealthRatio > lagRatio) lagRatio = player.HealthRatio;
        lastHealth = hp;
        healthText.text = hp.ToString();
    }

    private void AnimateHealth()
    {
        if (fillImage == null) return;
        float dt = Time.unscaledDeltaTime, t = Time.unscaledTime, k = player.HealthRatio;
        bool low = k <= 0.25f;

        fillImage.fillAmount = Px(k);
        fillImage.color = low ? Color.Lerp(LowRed, LowRedLight, Mathf.FloorToInt(t * 4f) % 2 == 0 ? 0f : 0.35f) : Ui.White;
        healthText.color = low ? LowRed : Ui.White;

        // giden kısım: karlanır, kırmızı-beyaz titrer, sonra hızla erir
        lagHold -= dt;
        if (lagRatio > k && lagHold <= 0f) lagRatio = Mathf.MoveTowards(lagRatio, k, dt * 1.5f);
        noiseImage.enabled = lagRatio > k + 0.001f;
        noiseImage.fillAmount = Px(lagRatio);
        noiseImage.sprite = Pick(barNoise, Mathf.FloorToInt(t * 20f) % 2);
        noiseImage.color = Mathf.FloorToInt(t * 30f) % 2 == 0 ? Ui.White : LowRed;

        // sinyal kayması
        jitter -= dt;
        barGroup.anchoredPosition = new Vector2(BarX - 4f + (jitter > 0f ? (Mathf.FloorToInt(t * 40f) % 2 == 0 ? 2f : -1f) : 0f), 0);

        // TV: vuruşta parazit, az canda karlı, arada göz kırpar
        tvHit -= dt;
        blinkTimer -= dt;
        if (blinkTimer < -0.12f) blinkTimer = Random.Range(2.5f, 4.5f);
        int frame = tvHit > 0f ? 2 : low ? 3 + Mathf.FloorToInt(t * 8f) % 2 : blinkTimer < 0f ? 1 : 0;
        tvImage.sprite = Pick(tvSprites, frame);
        tvImage.rectTransform.anchoredPosition = new Vector2(tvHit > 0.15f ? 1f : 0f, 0);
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
        CrtEffect.RegisterPanelItem(dashRoot, new Vector2(0f, 0.5f), new Vector2(176f, 0f));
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
        track.gameObject.SetActive(rounds != null);
        if (rounds != null) // boss'ta raund yazısı yok, orada can barı durur (BossHud)
        {
            tube.Move(roundText.rectTransform, new Vector2(0, -4));
            tube.Move(track, new Vector2(0, -4));
            tube.Plate(root, new Vector2(0.5f, 1f), new Vector2(0, -5), new Vector2(152, 24));
        }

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

    private void OnRoundStarted() => roundFlash = RoundFlashTime;

    // Kalkan zırhı (0.38): kalkan başına barı saran bir kat. Boş kat sönük durur (yer gösterir),
    // kalkan gidince o kat çatlayıp parazitle dağılır, kalkan dolunca kat kısa beyaz parlar.
    private void RefreshShields()
    {
        if (armor[0] == null) return;
        int n = player.Shields;
        if (shieldsShown >= 0)
        {
            for (int i = n; i < shieldsShown && i < 2; i++) armorBreak[i] = 0.35f;
            for (int i = shieldsShown; i < n && i < 2; i++) armorFlash[i] = 0.15f;
        }
        shieldsShown = n;
        AnimateArmor();
    }

    private void AnimateArmor()
    {
        if (armor[0] == null || player == null) return;
        float dt = Time.unscaledDeltaTime;
        int max = player.MaxShields, n = player.Shields;
        for (int i = 0; i < 2; i++)
        {
            var img = armor[i];
            if (i >= max) { img.enabled = false; continue; }
            img.enabled = true;
            if (armorBreak[i] > 0f)
            {
                armorBreak[i] -= dt;
                SetTrimmed(img, Pick(armorSprites, i * 2 + 1));
                img.color = Mathf.FloorToInt(Time.unscaledTime * 30f) % 2 == 0 ? Ui.White : ArmorColor;
                img.enabled = armorBreak[i] > 0.08f || Mathf.FloorToInt(Time.unscaledTime * 30f) % 2 == 0;
                continue;
            }
            SetTrimmed(img, Pick(armorSprites, i * 2));
            if (armorFlash[i] > 0f) armorFlash[i] -= dt;
            img.color = i < n ? (armorFlash[i] > 0f ? Ui.White : ArmorColor) : new Color(SlotColor.r, SlotColor.g, SlotColor.b, 0.6f);
        }
    }

    // Bekçi can barı (GDD 8.1): dalga kutusunun altına aynı genişlikte oturur. Solda bekçinin resmi, yanında adı,
    // altında beyaz çerçeveli bar (boss barının küçüğü; HUD'da oyun rengi yok). Giden can kısa süre soluk kalır.
    private void RefreshGuardian()
    {
        // Ara boss varsa onun adı ve canı, yoksa Bekçi'ninki
        var mini = spawner != null ? spawner.MiniBoss : null;
        var g = mini != null ? mini : spawner != null ? spawner.Guardian : null;
        if (guardianRoot == null)
        {
            guardianRoot = Ui.Rect((RectTransform)transform, "GuardianBar", new Vector2(0.5f, 1f), new Vector2(0, -30), new Vector2(GuardianBoxW, 24));
            Ui.Image(guardianRoot, null, new Color(0.03f, 0.035f, 0.06f, 1f));
            Ui.Image(Ui.Rect(guardianRoot, "B", new Vector2(0.5f, 0f), Vector2.zero, new Vector2(GuardianBoxW, 1)), null, Ui.Mid);
            Ui.Image(Ui.Rect(guardianRoot, "L", new Vector2(0f, 0.5f), Vector2.zero, new Vector2(1, 24)), null, Ui.Mid);
            Ui.Image(Ui.Rect(guardianRoot, "R", new Vector2(1f, 0.5f), Vector2.zero, new Vector2(1, 24)), null, Ui.Mid);

            var box = Ui.Rect(guardianRoot, "IconFrame", new Vector2(0f, 0.5f), new Vector2(4, 0), new Vector2(18, 18));
            Ui.Image(box, null, Ui.White);
            var inner = Ui.Rect(box, "Inner", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(16, 16));
            Ui.Image(inner, null, Ui.Dark);
            guardianIcon = Ui.Image(Ui.Rect(inner, "Icon", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(15, 15)), null, Ui.White);
            guardianIcon.preserveAspect = true;

            guardianLabel = Ui.Text(Ui.Rect(guardianRoot, "Label", new Vector2(0f, 1f), new Vector2(26, -2), new Vector2(GuardianBarW, 10)),
                Loc.T("BEKÇİ", "WARDEN"), 9, TextAlignmentOptions.Left);
            var frame = Ui.Rect(guardianRoot, "Frame", new Vector2(0f, 0f), new Vector2(26, 3), new Vector2(GuardianBarW + 4, 8));
            Ui.Image(frame, null, Ui.White);
            var well = Ui.Rect(frame, "Well", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(GuardianBarW + 2, 6));
            Ui.Image(well, null, Ui.Dark);
            guardianGhost = Ui.Rect(well, "Ghost", new Vector2(0f, 0.5f), new Vector2(1, 0), new Vector2(GuardianBarW, 4));
            Ui.Image(guardianGhost, null, GuardianGhostColor);
            guardianFill = Ui.Rect(well, "Fill", new Vector2(0f, 0.5f), new Vector2(1, 0), new Vector2(GuardianBarW, 4));
            Ui.Image(guardianFill, null, Ui.White);
        }
        guardianRoot.gameObject.SetActive(g != null);
        if (g == null) { guardianShown = null; return; }
        float k = g.HealthRatio;
        if (g != guardianShown)
        {
            guardianShown = g;
            guardianLast = guardianGhostK = k;
            guardianLabel.text = mini != null ? mini.DisplayName : Loc.T("BEKÇİ", "WARDEN");
            guardianIcon.sprite = g.BodySprite != null ? g.BodySprite.sprite : null; // ilk karesi: bar boyunca aynı kalır
            guardianIcon.enabled = guardianIcon.sprite != null;
        }
        if (k < guardianLast) guardianHold = 0.25f;
        guardianLast = k;
        if (guardianHold > 0f) guardianHold -= Time.deltaTime;
        else guardianGhostK = Mathf.MoveTowards(guardianGhostK, k, Time.deltaTime * 0.6f);
        guardianGhostK = Mathf.Max(guardianGhostK, k);
        guardianFill.sizeDelta = new Vector2(Mathf.Ceil(GuardianBarW * k), 4);
        guardianGhost.sizeDelta = new Vector2(Mathf.Ceil(GuardianBarW * guardianGhostK), 4);
    }

    // Ortada büyük duyuru (dalga yazıları, boss'un aşama rengi)
    public void Announce(string title, string subtitle)
    {
        announceTitle.text = title;
        announceSub.text = subtitle;
        announceTimer = AnnounceTime;
    }

    // O anki arenanın duvar rengi (düzen yoksa eski mor)
    private static Color ArenaColor()
    {
        var layout = ArenaLayout.Instance;
        return layout != null ? Color.Lerp(ArenaLayout.Neon(layout.WallColor), Color.white, 0.15f) : ExitColor;
    }

    private static string Warmup => Loc.T("ISINMA", "WARM-UP"); // pilotun alıştırması (ArenaGuide)
    private void RefreshRound()
    {
        if (rounds != null && rounds.Round <= 0 && ArenaGuide.Current != null && ArenaGuide.Current.Teaching && shownRound != Warmup) roundText.text = shownRound = Warmup;
        if (rounds == null || rounds.Round <= 0) return;
        int left = rounds.InBreak || spawner == null ? -2 : spawner.Remaining;
        string r = Loc.T("DALGA", "WAVE") + $" {rounds.WaveShown} · " + Loc.T("RAUND", "ROUND") + $" {rounds.RoundInWave}/{rounds.RoundsInWave}";
        if (r != shownRound) { shownRound = r; roundText.text = r; }
        float total = spawner != null ? Mathf.Max(1, spawner.RoundTotal) : 1f;
        float prog = left < 0 ? 1f : Mathf.Clamp01(1f - left / total);
        roundProgress.rectTransform.sizeDelta = new Vector2(RoundBarW * prog, 2);
        // Çizgi dolunca (raund bitti) ve yeni raund başlarken o anki arenanın rengi görünür, gerisi beyaz
        Color theme = ArenaColor();
        bool full = left < 0;
        if (full && !roundFull) roundFlash = RoundFlashTime;
        roundFull = full;
        roundProgress.color = full ? theme : Ui.White;

        if (roundFlash > 0f) roundFlash -= Time.deltaTime;
        roundText.color = Color.Lerp(Ui.White, theme, Mathf.Clamp01(roundFlash / 0.3f));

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
        orbs = new WalletView(root, orbSprite, new Vector2(1, 1), new Vector2(-8, -7), 48f, 11f, 8f, orbIcons);
        CrtEffect.RegisterPanelItem(orbs.Root, new Vector2(0f, 0.5f), new Vector2(214f, 0f));
        tube.Move(orbs.Root, new Vector2(18, -2)); // sayaçlar sağa yaslansın, ortadaki kutuya değmesin
        tube.Plate(orbs.Root, new Vector2(0, 0.5f), new Vector2(-8, 0), new Vector2(188, 24));
    }
}
