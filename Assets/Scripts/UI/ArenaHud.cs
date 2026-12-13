using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Arena HUD'u (GDD 13): sol üstte kalp barı ve atılma çubuğu, sağ üstte bu turun orb'ları,
// üst ortada çıkış kapısı yazısı ve kombo, altta geçen süre, sağ altta silah kartları,
// ekran kenarında ekran dışındaki düşmanların ve kapının okları, düşmanların üstünde hasar sayıları.
// Parçalar açılışta koddan kurulur.
public class ArenaHud : MonoBehaviour
{
    [SerializeField] private PlayerHealth player;
    [SerializeField] private RunTracker tracker;
    [SerializeField] private WeaponController weapons;
    [SerializeField] private Sprite heartSprite;
    [SerializeField] private Sprite orbSprite;
    [SerializeField] private Sprite cardSprite;
    [SerializeField] private Sprite arrowSprite;
    [SerializeField] private Vector2 viewHalfSize = new Vector2(15f, 8.4375f); // ekranda görünen dünya alanının yarısı

    // Kalp barı: her kalp bir parça
    const float SegmentW = 12f, SegmentH = 7f, SegmentGap = 2f;

    private RectTransform barRoot;
    private RectTransform barFrame;
    private readonly List<Image> segments = new List<Image>();
    private readonly TextMeshProUGUI[] orbTexts = new TextMeshProUGUI[4];
    private readonly int[] shownOrbs = { -1, -1, -1, -1 };
    private TextMeshProUGUI timerText;
    private int shownSeconds = -1;
    private WeaponCards cards;
    private PlayerController mover;
    private RectTransform dashFill;
    private Image dashFillImage;
    private TextMeshProUGUI exitText;
    private int shownExitSeconds = -1;

    const float DashBarW = 30f, DashBarH = 3f;
    static readonly Color ExitColor = new Color32(0xB5, 0x8C, 0xFF, 0xFF);

    private void Start()
    {
        var root = (RectTransform)transform;
        // Oklar en altta: HUD parçaları üstlerinde kalsın
        gameObject.AddComponent<OffscreenArrows>().Build(root, arrowSprite, viewHalfSize);
        gameObject.AddComponent<DamageNumbers>().Build(root, viewHalfSize);
        BuildHeartBar(root);
        BuildDashBar(root);
        BuildOrbCounters(root);

        exitText = Ui.Text(Ui.Rect(root, "Exit", new Vector2(0.5f, 1f), new Vector2(0, -8), new Vector2(200, 16)),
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

    private void OnDestroy()
    {
        if (player != null) player.HealthChanged -= RefreshHearts;
    }

    private void Update()
    {
        for (int i = 0; i < 4; i++)
        {
            int n = tracker.Get((EnemyColor)i);
            if (n != shownOrbs[i])
            {
                shownOrbs[i] = n;
                orbTexts[i].text = n.ToString();
            }
        }

        RefreshDash();
        RefreshExit();

        int seconds = Mathf.FloorToInt(tracker.Elapsed);
        if (seconds != shownSeconds)
        {
            shownSeconds = seconds;
            timerText.text = $"{seconds / 60}:{seconds % 60:00}";
        }
    }

    // ---------- Kalp barı ----------

    private void BuildHeartBar(RectTransform root)
    {
        barRoot = Ui.Rect(root, "HeartBar", new Vector2(0, 1), new Vector2(8, -8), new Vector2(200, 16));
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

    // ---------- Atılma çubuğu ----------

    // Kalp barının altında ince çubuk: dolunca tekrar atılabilir.
    private void BuildDashBar(RectTransform root)
    {
        mover = player.GetComponent<PlayerController>();
        var frame = Ui.Rect(root, "DashBar", new Vector2(0, 1), new Vector2(26, -26), new Vector2(DashBarW + 2, DashBarH + 2));
        Ui.Image(frame, null, Ui.Dark);
        dashFill = Ui.Rect(frame, "Fill", new Vector2(0, 0.5f), new Vector2(1, 0), new Vector2(DashBarW, DashBarH));
        dashFillImage = Ui.Image(dashFill, null, Ui.White);
    }

    private void RefreshDash()
    {
        if (mover == null) return;
        float k = mover.DashReady;
        dashFill.sizeDelta = new Vector2(DashBarW * k, DashBarH);
        dashFillImage.color = k >= 1f ? Ui.White : Ui.Mid;
    }

    // ---------- Çıkış kapısı ----------

    private void RefreshExit()
    {
        var portal = ExitPortal.Current;
        if (portal == null || tracker.Ended)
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

    // ---------- Orb sayaçları ----------

    private void BuildOrbCounters(RectTransform root)
    {
        const float groupW = 38f;
        var group = Ui.Rect(root, "Orbs", new Vector2(1, 1), new Vector2(-8, -8), new Vector2(groupW * 4, 16));
        for (int i = 0; i < 4; i++)
        {
            var color = ((EnemyColor)i).ToColor();
            var item = Ui.Rect(group, "Orb" + i, new Vector2(0, 0.5f), new Vector2(i * groupW, 0), new Vector2(groupW, 16));
            Ui.Image(Ui.Rect(item, "Icon", new Vector2(0, 0.5f), Vector2.zero, new Vector2(8, 8)), orbSprite, color);
            orbTexts[i] = Ui.Text(Ui.Rect(item, "Count", new Vector2(0, 0.5f), new Vector2(11, 0), new Vector2(26, 16)),
                "0", 11, TextAlignmentOptions.Left, color);
        }
    }
}
