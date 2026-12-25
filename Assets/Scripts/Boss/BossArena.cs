using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Boss arenasının akışı (GDD 11.1, 11.2, 11.4). Sahnede beş boss durur (4 renk boss'u + Çekirdek);
// kapıda seçilen (GameState.PendingBoss) açılır, diğerleri kapanır. Duvarlar boss'un rengine döner.
// Renk boss'u yenilince o rengin tüpü mühürlenir ve odaya dönülür.
// Açılış yazısı, Çekirdek'in aşama duyuruları,
// Vezir'in piyonları, yenilince beyaz patlama ve son sahne (HomeFarewell), oyuncu ölünce odaya dönüş.
// Burada tur (RunTracker) yoktur: renkli silahların mermisi sınırsızdır ve orb düşmez.
public class BossArena : MonoBehaviour
{
    [SerializeField] private FinalBoss[] bosses = new FinalBoss[5]; // kırmızı, mavi, sarı, yeşil, Çekirdek
    [SerializeField] private PlayerHealth player;
    [SerializeField] private QueenPawn pawnPrefab; // Vezir'in öfkede çağırdığı piyon
    [SerializeField] private ArenaHud hud;
    [SerializeField] private EndScreen endScreen;
    [SerializeField] private GuideTalk talk; // pilotun dövüşten önceki ipucu
    [SerializeField] private Vector2 arenaHalfSize = new Vector2(18f, 11f); // 36x22 tile (GDD 11.1)
    [SerializeField] private Vector2 bossStart = new Vector2(0f, 1f);
    [SerializeField] private float introTime = 2f;
    [SerializeField] private int maxMinions = 8;

    public static BossArena Current { get; private set; }

    private FinalBoss boss;
    private BossSpeech speech;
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
        int pick = Mathf.Clamp(GameState.Instance.PendingBoss, 0, bosses.Length - 1);
        for (int i = 0; i < bosses.Length; i++)
            if (bosses[i] != null) bosses[i].gameObject.SetActive(i == pick);
        boss = bosses[pick];
        if (!boss.Solo) boss.StartPhase = GameState.Instance.CoreReached;
        boss.PhaseStarted += OnPhaseStarted;
        boss.Spawn(bossStart, boss.StartColor, player.transform, _ => OnBossDefeated());
        if (AudioManager.Instance != null && Sfx.Lib != null) AudioManager.Instance.PlayMusic(Theme(Sfx.Lib));
        WallNeon.Instance?.SetRoom(boss.Solo ? pick : (int)boss.StartColor); // boss'un kendi odası; Çekirdek kasetleri oynatır, oda renkle değişir
        WallNeon.Instance?.SetColor(boss.StartColor, withFlash: false); // duvarlar baştan boss'un renginde
        bool ownFace = !boss.Solo && boss.StartPhase == OwnFace;
        if (ownFace) OwnRoom();
        yield return null; // HUD kendini Start'ta kurar
        player.RefillShields(); // kalkanlar dolu başlar (yükleme sırası yüzünden boş kalıyordu)
        if (boss.Solo)
        {
            string hex = ColorUtility.ToHtmlStringRGB(boss.StartColor.ToColor());
            string rule = FinalBoss.PlayerHasColor(boss.StartColor)
                ? RuleText(boss.StartColor)
                : Loc.T("Bu renkte silahın yok: Tek Atış vurur", "No weapon of this color: Single Shot hurts it");
            hud.Announce($"<color=#{hex}>{boss.DisplayName}</color>", rule);
        }
        else if (ownFace) hud.Announce(boss.DisplayName, AnyWeapon);
        else hud.Announce(boss.DisplayName, Loc.T("Dört rengini de kır", "Break all four of its colors"));
        if (boss.Solo && !GameState.Instance.IsSealed(boss.StartColor)) talk.ShowTip(Tip(boss.StartColor));
        yield return new WaitForSeconds(introTime);
        if (over) yield break;
        boss.Begin(arenaHalfSize);
        speech = gameObject.AddComponent<BossSpeech>();
        speech.Begin(boss, pick, talk, player.transform);
    }

    // Her boss'un kendi müziği (GDD 15)
    private AudioClip Theme(SoundLibrary lib) => boss switch
    {
        BossBrawler => lib.bossBrawlerMusic,
        BossRacer => lib.bossRacerMusic,
        BossShroom => lib.bossShroomMusic,
        BossQueen => lib.bossQueenMusic,
        _ => lib.bossCoreMusic,
    };

    // Boss'un huyu ve kaçış yolu (docs/SENARYO.md 10). Yenilmiş boss'ta söylenmez
    private static TalkLine Tip(EnemyColor color) => color switch
    {
        EnemyColor.Red => TalkLine.P("Koşmaya başlarsa yana kaç!", "If it starts running, get out of the way!", TalkLine.Mood.Scared),
        EnemyColor.Blue => TalkLine.P("Yer yanıp sönüyor. Orada durma!", "The floor's flashing. Don't stand there!", TalkLine.Mood.Scared),
        EnemyColor.Yellow => TalkLine.P("Arkasında bıraktığı şeye basma!", "Don't step in what it leaves behind!", TalkLine.Mood.Scared),
        _ => TalkLine.P("Gölge... Gölge üstünde, kaç!", "The shadow... It's on you, run!", TalkLine.Mood.Scared),
    };

    // Her aşamada ortada rengin adı yazar (GDD 11.2)
    private void OnPhaseStarted(EnemyColor color)
    {
        if (!boss.Solo && boss.Phase == OwnFace) // Çekirdek'in kendi yüzü: renksiz, bütün silahlar vurur
        {
            GameState.Instance.CoreReached = boss.Phase;
            OwnRoom();
            if (AudioManager.Instance != null && Sfx.Lib != null) AudioManager.Instance.PlayMusic(Theme(Sfx.Lib)); // geri sararken susmuştu
            if (boss.StartPhase != OwnFace) hud.Announce(boss.DisplayName, AnyWeapon); // buradan başladıysa açılışta yazdı
            return;
        }
        WallNeon.Instance?.SetColor(color, withFlash: true); // duvarlar boss'un rengine döner
        if (!boss.Solo)
        {
            WallNeon.Instance?.SetRoom((int)color);
            GameState.Instance.CoreReached = boss.Phase;
        }
        if (boss.Solo) return; // renk boss'unun adı açılışta yazdı
        string hex = ColorUtility.ToHtmlStringRGB(color.ToColor());
        hud.Announce($"<color=#{hex}>{ColorName(color)}</color>", RuleText(color));
    }

    const int OwnFace = 4; // Çekirdek'in son aşaması, kendi odasının sırası da bu
    private static string AnyWeapon => Loc.T("Her silah vurur", "Every weapon hurts it");

    private static void OwnRoom()
    {
        WallNeon.Instance?.SetRoom(OwnFace);
        WallNeon.Instance?.SetPlain();
    }

    // Bu renkteki silah ve temel silah vurur (turda o renkte silah yoksa diğerleri %50)
    private static string RuleText(EnemyColor color) => FinalBoss.PlayerHasColor(color)
        ? (Loc.En ? $"{ColorName(color)} weapons and Single Shot hurt it" : $"{ColorName(color)} silah ve Tek Atış vurur")
        : Loc.T("Bu renkte silahın yok: her şey %50 vurur", "No weapon of this color: everything deals 50%");

    public static string ColorName(EnemyColor c) => c switch
    {
        EnemyColor.Red => Loc.T("KIRMIZI", "RED"),
        EnemyColor.Blue => Loc.T("MAVİ", "BLUE"),
        EnemyColor.Yellow => Loc.T("SARI", "YELLOW"),
        _ => Loc.T("YEŞİL", "GREEN"),
    };

    // Vezir'in piyonu (boss yenileme): minyon sınırına tabi
    public QueenPawn SpawnPawn(Vector2 position, Vector2 facing, EnemyColor color)
    {
        if (over || pawnPrefab == null) return null;
        minions.RemoveAll(m => m == null);
        if (minions.Count >= maxMinions) return null;
        QueenPawn p = Instantiate(pawnPrefab);
        minions.Add(p);
        p.Spawn(position, color, player.transform, m =>
        {
            minions.Remove(m);
            Destroy(m.gameObject);
        }, emerge: true);
        p.SetFacing(facing);
        return p;
    }

    // Duraklatma menüsünden "Odaya dön" (GDD 13): ceza yok, boss açık kalır
    public void QuitToHub()
    {
        if (over) return;
        over = true;
        boss.Halt();
        SceneLoader.LoadHome();
    }

    // Yenilirse (GDD 11.2): odaya dönülür, tüpler dolu ve kapı açık kalır
    private void OnPlayerDied()
    {
        if (over) return;
        over = true;
        boss.Halt();
        if (speech != null) speech.Won();
        StartCoroutine(ReturnAfterDeath());
    }

    // Ölünce (GDD 11.2): "Tekrar dene" ya da "Odaya dön" seçimi; 3 sn seçilmezse odaya dönülür
    const float ChoiceTime = 3f;

    private IEnumerator ReturnAfterDeath()
    {
        yield return new WaitForSeconds(PlayerSprite.DeathTime); // önce ölüm animasyonu görünür

        var canvas = hud.transform.parent;
        var panel = Ui.Rect(canvas, "DeathChoice", new Vector2(0.5f, 0.5f), new Vector2(0, -20), new Vector2(220, 90));
        Ui.Monitor(panel, raycast: true);
        Ui.Text(Ui.Rect(panel, "Title", new Vector2(0.5f, 1f), new Vector2(0, -10), new Vector2(200, 18)),
            Loc.En ? $"{boss.DisplayName} won" : $"{boss.DisplayName} kazandı", 12, TMPro.TextAlignmentOptions.Center).fontStyle = TMPro.FontStyles.Bold;

        bool chosen = false;
        Ui.Button(panel, "Retry", new Vector2(0.5f, 0f), new Vector2(-52, 14), new Vector2(96, 24),
            Loc.T("Tekrar dene", "Retry"), 11, () => { chosen = true; SceneLoader.LoadBoss(); });
        var back = Ui.Button(panel, "Back", new Vector2(0.5f, 0f), new Vector2(52, 14), new Vector2(96, 24),
            "", 11, () => { chosen = true; BackToHub(); });
        var backLabel = back.GetComponentInChildren<TMPro.TextMeshProUGUI>();

        for (float t = ChoiceTime; t > 0f && !chosen; t -= Time.deltaTime)
        {
            backLabel.text = Loc.T("Odaya dön", "Back to room") + $" ({Mathf.CeilToInt(t)})";
            yield return null;
        }
        if (!chosen) BackToHub();
    }

    private void BackToHub()
    {
        GameState.Instance.HubNote = boss.Solo || GameState.Instance.Rematch
            ? (Loc.En ? $"{boss.DisplayName} won." : $"{boss.DisplayName} kazandı.")
            : Loc.T("Kapı hâlâ açık.", "The door is still open.");
        GameState.Instance.Died = true;
        if (boss.Solo && GameState.Instance.Mission >= 0 && !GameState.Instance.IsSealed(boss.StartColor)) GameState.Instance.FailedAt = 3;
        SceneLoader.LoadHome();
    }

    // Yenilince (GDD 11.2): beyaz bir patlama, sonra odaya dönüş
    private void OnBossDefeated()
    {
        if (over) return;
        over = true;
        if (AudioManager.Instance != null) AudioManager.Instance.FadeMusic(0f);
        player.Invulnerable = true; // ortalıkta kalan mermi ve mayınlar vurmasın
        StartCoroutine(Victory());
    }

    private IEnumerator Victory()
    {
        Vector2 center = boss.transform.position;
        foreach (var m in minions)
            if (m != null) Destroy(m.gameObject);
        minions.Clear();
        boss.Halt(); // son sözünü olduğu yerde söyler
        if (speech != null) yield return speech.Lost();
        boss.gameObject.SetActive(false);
        var fx = ArenaFx.Instance;

        // Renk boss'u kendi oyununa göre yıkılır ve yerde kalır (BossFall); tüp mühürlenir, odaya dönülür
        if (boss.Solo)
        {
            fx?.Explosion(center, 2.5f, Color.white, 0f);
            CameraShake.Shake(0.35f, 0.3f);
            endScreen.Flash();
            BossFall.Play(boss.BodySprite, (int)boss.StartColor, boss.StartColor.ToColor(), -1f);
            GameState.Instance.SealTube(boss.StartColor);
            yield return new WaitForSeconds(4.2f);
            SceneLoader.LoadHome();
            yield break;
        }

        // Çekirdek: gövde etrafında küçük patlamalar, ardından büyük beyaz patlama, sonra son sahne
        for (int i = 0; i < 5; i++)
        {
            Vector2 p = center + Random.insideUnitCircle * 1.5f;
            fx?.Explosion(p, 1f, ((EnemyColor)(i % 4)).ToColor(), 0.2f);
            yield return new WaitForSeconds(0.12f);
        }
        fx?.Explosion(center, 5f, Color.white, 0f);
        CameraShake.Shake(0.6f, 0.6f);
        endScreen.Flash();

        GameState.Instance.CoreReached = 0;
        // Yeniden savaş: bitiş sahnesi oynamaz, doğruca eve
        if (GameState.Instance.Rematch)
        {
            yield return new WaitForSeconds(2.5f);
            SceneLoader.LoadHome();
            yield break;
        }

        GameState.Instance.DefeatBoss();
        yield return new WaitForSeconds(1.7f);
        ScreenFade.To(HomeEnding.Sunlight, 1f, 1.2f); // son sahne (HomeFarewell) bu ışığın içinden açılır
        yield return new WaitForSeconds(1.3f);
        GameState.Instance.Ending = true;
        SceneLoader.LoadHome();
    }
}
