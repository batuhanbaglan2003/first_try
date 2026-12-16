using TMPro;
using UnityEngine;

// Renk serisi göstergesi (GDD 0.51, 10.1): eski kombonun yerinde, üst ortada tek yazı ("x4 KOMBO").
// Yazı son öldürülen düşmanın renginde, sayı o rengin serisi. Her öldürmede kısa büyür; basamak atlayınca
// daha büyük parlar (o rengin orb sayacını ArenaHud parlatır). Son öldürmeden 2,5 sn sonra söner (seri sürer),
// hasarla sıfırlanınca titreyip kaybolur.
// Boss sahnesinde (renk serisi yok) boss'a vuruş kombosu: isabet 1 artırır ama en fazla 0,25 sn'de bir (Alev gibi
// seri vuran silahlar sayıyı uçurmasın), 1,5 sn vurulmazsa ya da hasar alınca
// sıfırlanır; yazı boss'un o anki renginde, 25/50/100'de büyük parlar. Sadece görsel (GDD 0.54).
public class StreakView : MonoBehaviour
{
    static readonly int[] BossMilestones = { 25, 50, 100 };
    const float BossGap = 1.5f, BossCount = 0.25f, BossPopTime = 0.08f, BossPopScale = 1.2f;
    private float bossCountTimer;
    private bool bossMode;
    private int bossHits;
    private float bossGap;
    private PlayerHealth player;

    const int ShowFrom = 2;
    const float ShowTime = 2.5f, FadeTime = 0.5f;
    const float PopTime = 0.15f, PopScale = 1.5f;
    const float TierPopTime = 0.35f, TierPopScale = 2.1f;
    const float BreakTime = 0.45f;

    private TextMeshProUGUI text;
    private Vector2 pos;
    private ColorStreak streak;
    private EnemyColor color;
    private float showTimer, pop, popTime = PopTime, popScale = PopScale, breakTimer;

    public void Build(RectTransform parent)
    {
        var rt = Ui.Rect(parent, "Combo", new Vector2(0.5f, 1f), new Vector2(0, -62), new Vector2(200, 16));
        pos = rt.anchoredPosition;
        text = Ui.Text(rt, "", 12, TextAlignmentOptions.Center);
        text.fontStyle = FontStyles.Bold;
        text.textWrappingMode = TextWrappingModes.NoWrap;
        text.enabled = false;
    }

    private void Start()
    {
        streak = ColorStreak.Instance;
        if (streak == null)
        {
            // Boss sahnesi: boss'a vuruş kombosu
            bossMode = true;
            Enemy.Damaged += OnBossDamaged;
            player = FindAnyObjectByType<PlayerHealth>();
            if (player != null) player.Hurt += OnBroken;
            return;
        }
        // ColorStreak Died'a daha önce abone: buraya gelince sayı zaten güncel
        Enemy.Died += OnKill;
        streak.LevelChanged += OnLevel;
        streak.Broken += OnBroken;
    }

    private void OnDestroy()
    {
        Enemy.Died -= OnKill;
        Enemy.Damaged -= OnBossDamaged;
        if (player != null) player.Hurt -= OnBroken;
        if (streak == null) return;
        streak.LevelChanged -= OnLevel;
        streak.Broken -= OnBroken;
    }

    private void OnKill(Enemy e)
    {
        color = e.ColorType;
        breakTimer = 0f;
        text.rectTransform.anchoredPosition = pos;
        if (streak.Count(color) < ShowFrom) return;
        showTimer = ShowTime;
        if (pop <= 0f || popTime == PopTime) { pop = PopTime; popTime = PopTime; popScale = PopScale; }
        text.enabled = true;
    }

    private void OnBossDamaged(Enemy e, float amount, bool colorBonus)
    {
        if (!(e is FinalBoss)) return;
        color = e.ColorType;
        bossGap = BossGap; // her isabet komboyu canlı tutar
        if (Time.time < bossCountTimer) return; // ama sayı en fazla 0,25 sn'de bir artar
        bossCountTimer = Time.time + BossCount;
        bossHits++;
        breakTimer = 0f;
        text.rectTransform.anchoredPosition = pos;
        if (System.Array.IndexOf(BossMilestones, bossHits) >= 0)
        {
            pop = TierPopTime; popTime = TierPopTime; popScale = TierPopScale;
        }
        else if (pop <= 0f || popTime != TierPopTime) { pop = BossPopTime; popTime = BossPopTime; popScale = BossPopScale; }
        if (bossHits >= ShowFrom) { showTimer = ShowTime; text.enabled = true; }
    }

    private readonly int[] prevLevel = new int[4];
    private void OnLevel(EnemyColor c, int level)
    {
        // Sadece yükselişte büyük parlama (sönmede değil). ColorStreak.OnKill içinden, bizim OnKill'den önce gelir.
        bool up = level > prevLevel[(int)c];
        prevLevel[(int)c] = level;
        if (up) { pop = TierPopTime; popTime = TierPopTime; popScale = TierPopScale; }
    }

    private void OnBroken()
    {
        bossHits = 0;
        bossGap = 0f;
        System.Array.Clear(prevLevel, 0, 4);
        if (text.enabled) breakTimer = BreakTime;
    }

    private void Update()
    {
        if (bossMode && bossHits > 0)
        {
            bossGap -= Time.deltaTime;
            if (bossGap <= 0f) { bossHits = 0; showTimer = 0f; } // vuruş arası uzadı: kombo biter
        }
        if ((streak == null && !bossMode) || !text.enabled) return;
        Color c = color.ToColor();
        if (breakTimer > 0f)
        {
            // Kırılma: yerinde titrer, solar, sonra kaybolur
            breakTimer -= Time.deltaTime;
            float k = Mathf.Clamp01(breakTimer / BreakTime);
            text.rectTransform.anchoredPosition = pos + Random.insideUnitCircle * 2f * k;
            c.a = k;
            text.color = c;
            if (breakTimer <= 0f) { text.rectTransform.anchoredPosition = pos; text.enabled = false; }
            return;
        }

        int count = bossMode ? bossHits : streak.Count(color);
        showTimer -= Time.deltaTime;
        if (count < ShowFrom || showTimer <= 0f) { text.enabled = false; return; }

        text.text = "x" + count + Loc.T(" KOMBO", " COMBO");
        pop = Mathf.Max(0f, pop - Time.deltaTime);
        float p = popTime > 0f ? pop / popTime : 0f;
        text.rectTransform.localScale = Vector3.one * Mathf.Lerp(1f, popScale, p);
        if (popTime == TierPopTime) c = Color.Lerp(c, Color.white, p); // basamak: beyaza parlar
        c.a = Mathf.Clamp01(showTimer / FadeTime); // son yarım saniyede söner
        text.color = c;
        if (pop <= 0f && !bossMode) { popTime = PopTime; popScale = PopScale; }
    }
}
