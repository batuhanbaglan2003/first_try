using System;
using UnityEngine;

// Renk serisi (GDD 0.50, 10.1): her renk için ayrı seri. Hangi silahla olursa olsun öldürülen düşman kendi renginin
// serisini artırır (güçlü tür 2 kat, kendi rengindeki silahla öldürmek 2 kat). Bir rengin serisi 8/20/40'ta
// o rengin orb'larını x1,25/x1,5/x2 yapar. Canından hasar alınca dördü birden sıfırlanır (kalkanın emdiği vuruş saymaz).
// Sönme ortak: herhangi bir öldürme sayacı yeniler; 5 sn hiç öldürme olmazsa hepsi bir basamak düşer.
// Ekranda düşman yokken (dalga arası, düşmanlar yoldayken) sayaç bekler.
// Arcade'de ve boss sahnesinde sayılır ve kombo yazısı çıkar ama orb düşmediği için çarpan yok
// (boss'ta RoundManager yok; ArenaHud ekler).
public class ColorStreak : MonoBehaviour
{
    public static readonly int[] Thresholds = { 0, 8, 20, 40 };
    public static readonly float[] Multipliers = { 1f, 1.25f, 1.5f, 2f };
    public const float DecayTime = 5f;

    public static ColorStreak Instance { get; private set; }

    // Bu renkteki düşmanın düşürdüğü orb çarpanı; seri yoksa 1
    public static float Multiplier(EnemyColor c) => Instance != null && Instance.enabled && !Instance.arcade ? Multipliers[Instance.levels[(int)c]] : 1f;

    private bool arcade;

    private readonly int[] counts = new int[4], levels = new int[4];
    private float timer; // ortak sönme sayacı

    public int Count(EnemyColor c) => counts[(int)c];
    public int Level(EnemyColor c) => levels[(int)c];
    // Sonraki basamağa ilerleme (0-1); son basamakta 1
    public float Progress01(EnemyColor c)
    {
        int i = (int)c, l = levels[i];
        if (l >= Thresholds.Length - 1) return 1f;
        return Mathf.Clamp01((counts[i] - Thresholds[l]) / (float)(Thresholds[l + 1] - Thresholds[l]));
    }

    public event Action<EnemyColor, int> LevelChanged; // rengin yeni basamağı (artış ya da sönme)
    public event Action Broken;                        // hasarla hepsi sıfırlandı

    private PlayerHealth player;

    private void Awake()
    {
        Instance = this;
        // Ödülsüz: arcade ya da raund yöneticisi olmayan sahne (boss)
        arcade = (GameState.Instance != null && GameState.Instance.ArcadeRun) || RoundManager.Current == null;
    }

    private void Start()
    {
        player = FindAnyObjectByType<PlayerHealth>();
        if (player != null) player.Hurt += OnHurt;
    }

    private void OnEnable() => Enemy.Died += OnKill;
    private void OnDisable() => Enemy.Died -= OnKill;

    private void OnDestroy()
    {
        if (player != null) player.Hurt -= OnHurt;
        if (Instance == this) Instance = null;
    }

    private void OnKill(Enemy e)
    {
        int i = (int)e.ColorType;
        counts[i] += (e.IsElite ? 2 : 1) * (e.LastHitMatched ? 2 : 1);
        timer = DecayTime;
        SetLevel(i, LevelOf(counts[i]));
    }

    private void OnHurt()
    {
        if (!enabled) return;
        bool had = false;
        for (int i = 0; i < 4; i++)
        {
            if (levels[i] > 0) had = true;
            counts[i] = levels[i] = 0;
        }
        timer = 0f;
        if (had) Broken?.Invoke();
    }

    private void Update()
    {
        if (timer <= 0f) return;
        if (!EnemyOnScreen()) return; // dalga arası ya da düşmanlar henüz yolda: bekle
        timer -= Time.deltaTime;
        if (timer > 0f) return;
        // Hepsi bir basamak düşer: sayı bir alt basamağın eşiğine iner, basamağı olmayan sıfırlanır
        bool any = false;
        for (int i = 0; i < 4; i++)
        {
            int level = levels[i] > 0 ? levels[i] - 1 : 0;
            counts[i] = levels[i] > 0 ? Thresholds[level] : 0;
            if (counts[i] > 0) any = true;
            SetLevel(i, level);
        }
        timer = any ? DecayTime : 0f;
    }

    private static bool EnemyOnScreen()
    {
        var cam = Camera.main;
        foreach (var e in Enemy.Active)
        {
            if (e == null || !e.IsAlive) continue;
            if (cam == null) return true;
            Vector3 v = cam.WorldToViewportPoint(e.transform.position);
            if (v.x > 0f && v.x < 1f && v.y > 0f && v.y < 1f) return true;
        }
        return false;
    }

    private void SetLevel(int i, int level)
    {
        if (level == levels[i]) return;
        levels[i] = level;
        LevelChanged?.Invoke((EnemyColor)i, level);
    }

    public static int LevelOf(int count)
    {
        int level = 0;
        for (int i = 1; i < Thresholds.Length; i++) if (count >= Thresholds[i]) level = i;
        return level;
    }
}
