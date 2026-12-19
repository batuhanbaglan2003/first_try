using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Renk serisi göstergesi (GDD 0.51, 10.1): eski kombonun yerinde, üst ortada tek yazı ("x4 KOMBO").
// Yazı son öldürülen düşmanın renginde, sayı o rengin serisi. Her öldürmede kısa büyür; basamak atlayınca
// daha büyük parlar (o rengin orb sayacını ArenaHud parlatır). Son öldürmeden 2,5 sn sonra söner (seri sürer),
// hasarla sıfırlanınca titreyip kaybolur.
// Boss sahnesinde (renk serisi yok) boss'a vuruş kombosu: isabet 1 artırır ama en fazla 0,25 sn'de bir (Alev gibi
// seri vuran silahlar sayıyı uçurmasın), 1,5 sn vurulmazsa ya da hasar alınca
// sıfırlanır; yazı boss'un o anki renginde, 25/50/100'de büyük parlar. Sadece görsel (GDD 0.54).
// 0.67 (E paketi, test notu 4 ve 15): yazı çizilmiş CRT neon harflerle (ComboFont) eski yazı boyunda. Kombo büyüdükçe
// yazı (eski yazı boyunda) ritimle atar, ritim hızlanır (renk serisi basamağı ya da boss'ta 25/50/100): oyun hızlanmış gibi hissettirir, sadece görsel.
public class StreakView : MonoBehaviour
{
    const float GlyphStep = 13f, WordGap = 4f, GlyphScale = 1f; // çizimde rakam 12x16, kelime 56x14 piksel (kırpılmış)
    static readonly float[] BeatHz = { 0f, 2f, 3f, 4.5f };                    // basamağa göre atış hızı
    const float BeatAmount = 0.07f;
    // 0.67 (test notu): basamak yükseldikçe yazı kalıcı büyür ve arkasında neon parıltı yanar
    static readonly float[] TierScale = { 1f, 1.1f, 1.2f, 1.3f }; // eski yazı boyundan başlar, az büyür
    static readonly float[] GlowAlpha = { 0f, 0.3f, 0.45f, 0.65f };
    static readonly Vector2[] GlowOffsets = { new Vector2(1, 0), new Vector2(-1, 0), new Vector2(0, 1), new Vector2(0, -1),
                                              new Vector2(1, 1), new Vector2(-1, 1), new Vector2(1, -1), new Vector2(-1, -1) };
    private RectTransform glowRoot;
    private readonly List<Image> glows = new List<Image>(); // her harfin 8 kaydırılmış kopyası (harfin arkasında)
    private int glowLevel;
    private Sprite[] font;
    private RectTransform glyphRoot;
    private readonly List<Image> glyphs = new List<Image>();
    private string shownText;
    private bool Drawn => font != null && font.Length >= 13;

    static readonly int[] BossMilestones = { 25, 50, 100 };
    const float BossGap = 1.5f, BossCount = 0.25f, BossPopTime = 0.08f, BossPopScale = 1.2f;
    private float bossCountTimer;
    private bool bossMode;
    private int bossHits;
    private float bossGap;
    private PlayerHealth player;

    const int ShowFrom = 5; // 0.67: tek tük öldürmede kombo çıkmasın (önceden 2)
    const float ShowTime = 2.5f, FadeTime = 0.5f;
    const float PopTime = 0.15f, PopScale = 1.5f;
    const float TierPopTime = 0.35f, TierPopScale = 2.1f;
    const float BreakTime = 0.45f;

    private TextMeshProUGUI text;
    private Vector2 pos;
    private ColorStreak streak;
    private EnemyColor color;
    private float showTimer, pop, popTime = PopTime, popScale = PopScale, breakTimer;

    public void Build(RectTransform parent, Sprite[] comboFont = null)
    {
        font = comboFont;
        var rt = Ui.Rect(parent, "Combo", new Vector2(0.5f, 1f), new Vector2(0, -62), new Vector2(200, 16));
        pos = rt.anchoredPosition;
        text = Ui.Text(rt, "", 12, TextAlignmentOptions.Center);
        text.fontStyle = FontStyles.Bold;
        text.textWrappingMode = TextWrappingModes.NoWrap;
        text.enabled = false;
        if (Drawn)
        {
            // Yazı bileşeni görünmez kalır (açık/kapalı ve konum onun üzerinden yönetilir); harfler onun çocuğu
            text.alpha = 0f;
            glyphRoot = Ui.Rect(rt, "Glyphs", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(200, 16));
            glyphRoot.localScale = Vector3.one * GlyphScale;
            glowRoot = Ui.Rect(glyphRoot, "Glow", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(200, 16)); // ilk çocuk: harflerin arkasında
        }
    }

    // 0.67: "x24" + KOMBO/COMBO, çizilmiş harflerle. Her kare 64x16, harf ortada; harfler 13 piksel arayla dizilir.
    private void SetGlyphs(int count, Color c)
    {
        string digits = count.ToString();
        if (digits != shownText)
        {
            shownText = digits;
            int n = digits.Length + 1;
            Sprite word = font[Loc.En ? 12 : 11];
            float wordW = word.rect.width;
            float total = n * GlyphStep + WordGap + wordW;
            float x = -total / 2f;
            int need = n + 1;
            while (glyphs.Count < need)
            {
                var img = Ui.Image(Ui.Rect(glyphRoot, "Glyph", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(64, 16)), null, Color.white);
                glyphs.Add(img);
            }
            while (glows.Count < glyphs.Count * GlowOffsets.Length)
            {
                var img = Ui.Image(Ui.Rect(glowRoot, "GlyphGlow", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(64, 16)), null, Color.clear);
                glows.Add(img);
            }
            for (int i = 0; i < glyphs.Count; i++) glyphs[i].enabled = i < need;
            for (int i = 0; i < n; i++)
            {
                int frame = i == 0 ? 0 : 1 + (digits[i - 1] - '0');
                glyphs[i].sprite = font[frame];
                glyphs[i].rectTransform.sizeDelta = font[frame].rect.size; // kutu harf boyunda: esnemesin
                glyphs[i].rectTransform.anchoredPosition = new Vector2(x + GlyphStep * (i + 0.5f), 0f);
            }
            glyphs[n].sprite = word;
            glyphs[n].rectTransform.sizeDelta = word.rect.size;
            glyphs[n].rectTransform.anchoredPosition = new Vector2(x + n * GlyphStep + WordGap + wordW / 2f, 0f);
        }
        // Parıltı: her harfin arkasında 8 yöne 1 piksel kaydırılmış soluk kopyası, ritimle hafifçe nabız atar
        for (int i = 0; i < glyphs.Count; i++)
            for (int j = 0; j < GlowOffsets.Length; j++)
            {
                var gl = glows[i * GlowOffsets.Length + j];
                gl.enabled = glyphs[i].enabled && glowLevel > 0;
                if (!gl.enabled) continue;
                if (gl.sprite != glyphs[i].sprite)
                {
                    gl.sprite = glyphs[i].sprite;
                    gl.rectTransform.sizeDelta = glyphs[i].rectTransform.sizeDelta;
                }
                gl.rectTransform.anchoredPosition = glyphs[i].rectTransform.anchoredPosition + GlowOffsets[j];
            }
        if (glowLevel > 0)
        {
            float pulse = 0.75f + 0.25f * Mathf.Sin(Time.time * BeatHz[glowLevel] * Mathf.PI * 2f);
            Color gc = Color.Lerp(c, Color.white, 0.25f);
            gc.a = c.a * GlowAlpha[glowLevel] * pulse;
            foreach (var gl in glows) if (gl.enabled) gl.color = gc;
        }
        foreach (var g in glyphs) if (g.enabled) g.color = c;
        text.color = Color.clear; // asıl yazı görünmez kalır
    }

    // Kombonun ritim basamağı: normal turda o rengin seri basamağı, boss'ta 25/50/100
    private int BeatLevel(int count)
    {
        if (bossMode) { int l = 0; foreach (int m in BossMilestones) if (count >= m) l++; return l; }
        return streak != null ? ColorStreak.LevelOf(count) : 0;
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
            if (Drawn) { foreach (var g in glyphs) if (g.enabled) g.color = c; foreach (var gl in glows) gl.enabled = false; text.color = Color.clear; } // kırılırken son sayı kalır, parıltı söner
            if (breakTimer <= 0f) { text.rectTransform.anchoredPosition = pos; text.enabled = false; }
            return;
        }

        int count = bossMode ? bossHits : streak.Count(color);
        showTimer -= Time.deltaTime;
        if (count < ShowFrom || showTimer <= 0f) { text.enabled = false; return; }

        text.text = "x" + count + Loc.T(" KOMBO", " COMBO");
        pop = Mathf.Max(0f, pop - Time.deltaTime);
        float p = popTime > 0f ? pop / popTime : 0f;
        // 0.67: kombo büyüdükçe ritimle atar (sadece görsel)
        int level = Mathf.Min(BeatLevel(count), BeatHz.Length - 1);
        float beat = level > 0 ? 1f + BeatAmount * Mathf.Max(0f, Mathf.Sin(Time.time * BeatHz[level] * Mathf.PI * 2f)) : 1f;
        glowLevel = level;
        text.rectTransform.localScale = Vector3.one * Mathf.Lerp(1f, popScale, p) * beat * TierScale[level]; // basamakla kalıcı büyür
        if (popTime == TierPopTime) c = Color.Lerp(c, Color.white, p); // basamak: beyaza parlar
        c.a = Mathf.Clamp01(showTimer / FadeTime); // son yarım saniyede söner
        text.color = c;
        if (Drawn) SetGlyphs(count, c);
        if (pop <= 0f && !bossMode) { popTime = PopTime; popScale = PopScale; }
    }

    // Harfler yazının çocuğu ama yazı bileşeni kapanınca kendiliğinden gizlenmez: yazıyla birlikte aç/kapa
    private void LateUpdate()
    {
        if (glyphRoot != null && glyphRoot.gameObject.activeSelf != text.enabled) glyphRoot.gameObject.SetActive(text.enabled);
    }
}
