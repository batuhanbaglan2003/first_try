using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Boss arenasının akışı (GDD 11.1, 11.2): açılış yazısı, Çekirdek'in aşama duyuruları,
// yeşil aşamanın çağırdığı Koşucular, yenilince beyaz patlama ve bitiş ekranı, oyuncu ölünce odaya dönüş.
// Burada tur (RunTracker) yoktur: renkli silahların mermisi sınırsızdır ve orb düşmez.
public class BossArena : MonoBehaviour
{
    [SerializeField] private FinalBoss boss;
    [SerializeField] private PlayerHealth player;
    [SerializeField] private Enemy runnerPrefab;   // yeşil aşamada çağrılan Koşucu
    [SerializeField] private ArenaHud hud;
    [SerializeField] private EndScreen endScreen;
    [SerializeField] private Vector2 arenaHalfSize = new Vector2(18f, 11f); // 36x22 tile (GDD 11.1)
    [SerializeField] private Vector2 bossStart = new Vector2(0f, 1f);
    [SerializeField] private float introTime = 2f;
    [SerializeField] private int maxMinions = 8;

    public static BossArena Current { get; private set; }

    private readonly List<Enemy> minions = new List<Enemy>();
    private bool over;

    private void Awake() => Current = this;

    private void OnDestroy()
    {
        if (Current == this) Current = null;
    }

    private void OnEnable() => player.Died += OnPlayerDied;
    private void OnDisable() => player.Died -= OnPlayerDied;

    private IEnumerator Start()
    {
        boss.PhaseStarted += OnPhaseStarted;
        boss.Spawn(bossStart, EnemyColor.Red, player.transform, _ => OnBossDefeated());
        yield return null; // HUD kendini Start'ta kurar
        player.RefillShields(); // kalkanlar dolu başlar (yükleme sırası yüzünden boş kalıyordu)
        hud.Announce(Loc.T("ÇEKİRDEK", "THE CORE"), Loc.T("Dört rengini de kır", "Break all four of its colors"));
        yield return new WaitForSeconds(introTime);
        if (!over) boss.Begin(arenaHalfSize);
    }

    // Her aşamada ortada rengin adı yazar (GDD 11.2)
    private void OnPhaseStarted(EnemyColor color)
    {
        WallNeon.Instance?.SetColor(color, withFlash: true); // duvarlar Çekirdek'in rengine döner
        string hex = ColorUtility.ToHtmlStringRGB(color.ToColor());
        // Sadece bu renkteki silah vurur (turda o renkte silah yoksa her şey %50)
        string sub = FinalBoss.PlayerHasColor(color)
            ? (Loc.En ? $"Only {ColorName(color)} weapons can hurt it" : $"Sadece {ColorName(color)} silah vurur")
            : Loc.T("Bu renkte silahın yok: her şey %50 vurur", "No weapon of this color: everything deals 50%");
        hud.Announce($"<color=#{hex}>{ColorName(color)}</color>", sub);
    }

    private static string ColorName(EnemyColor c) => c switch
    {
        EnemyColor.Red => Loc.T("KIRMIZI", "RED"),
        EnemyColor.Blue => Loc.T("MAVİ", "BLUE"),
        EnemyColor.Yellow => Loc.T("SARI", "YELLOW"),
        _ => Loc.T("YEŞİL", "GREEN"),
    };

    // Yeşil aşama: boss'un yanına Koşucu çıkar (en fazla maxMinions tane)
    public void SpawnMinion(Vector2 position, EnemyColor color)
    {
        if (over || runnerPrefab == null) return;
        minions.RemoveAll(m => m == null);
        if (minions.Count >= maxMinions) return;
        Enemy e = Instantiate(runnerPrefab);
        minions.Add(e);
        e.Spawn(position, color, player.transform, m =>
        {
            minions.Remove(m);
            Destroy(m.gameObject);
        }, emerge: true);
    }

    // Yenilirse (GDD 11.2): odaya dönülür, tüpler dolu ve kapı açık kalır
    private void OnPlayerDied()
    {
        if (over) return;
        over = true;
        boss.Halt();
        StartCoroutine(ReturnAfterDeath());
    }

    private IEnumerator ReturnAfterDeath()
    {
        yield return new WaitForSeconds(1.5f);
        GameState.Instance.HubNote = Loc.T("Çekirdek kazandı.\nKapı açık: güçlenip tekrar dene.", "The Core won.\nThe door stays open: get stronger and try again.");
        SceneLoader.LoadHub();
    }

    // Yenilince (GDD 11.2): beyaz bir patlama, bitiş ekranı, sonra odaya dönüş
    private void OnBossDefeated()
    {
        if (over) return;
        over = true;
        player.Invulnerable = true; // ortalıkta kalan mermi ve mayınlar vurmasın
        StartCoroutine(Victory());
    }

    private IEnumerator Victory()
    {
        Vector2 center = boss.transform.position;
        boss.gameObject.SetActive(false);

        foreach (var m in minions)
            if (m != null) Destroy(m.gameObject);
        minions.Clear();

        // Gövde etrafında küçük patlamalar, ardından büyük beyaz patlama
        var fx = ArenaFx.Instance;
        for (int i = 0; i < 5; i++)
        {
            Vector2 p = center + Random.insideUnitCircle * 1.5f;
            fx?.Explosion(p, 1f, ((EnemyColor)(i % 4)).ToColor(), 0.2f);
            yield return new WaitForSeconds(0.12f);
        }
        fx?.Explosion(center, 5f, Color.white, 0f);
        CameraShake.Shake(0.6f, 0.6f);
        endScreen.Flash();

        GameState.Instance.DefeatBoss();
        yield return new WaitForSeconds(2.5f);
        endScreen.Open();
    }
}
