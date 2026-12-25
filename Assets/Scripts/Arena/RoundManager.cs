using System;
using System.Collections;
using UnityEngine;

// Arenanın raund ve dalga düzeni (GDD 9.2, 9.3, 9.5).
// Raund: düşmanları ölünce biter, 3 sn ara (yerdeki orb'lar oyuncuya çekilir).
// Dalga: 5 raund. Dalga bitince büyük yazı, dalga bonusu ve 12 sn açık kalan çıkış kapısı.
// Kapı kapanınca sonraki dalga başlar. Düşen orb'ların değeri dalgayla büyür.
// Özel raundlar (GDD 0.43): 2. dalgadan itibaren her dalganın 2-4. raundlarından 1-2'si adlı bir özel raund olur.

public enum SpecialRound { None, GuardianRaid, Shrink, OpenField, Invasion, Blackout, Mono, Siege, Bombard }

// Dalga kuralı (GDD 0.58): bütün dalgaya etki eder, ekranda yazmaz
public enum WaveRule { None, Fast, Elite, Crowded }

public class RoundManager : MonoBehaviour
{
    public const int RoundsPerWave = 5;
    private const int FirstTourRounds = 3;            // öğreticili ilk turun ilk dalgası kısadır
    private const float FirstTourGuardian = 0.5f;     // o dalganın Bekçi'si de hafiftir

    [SerializeField] private WaveSpawner spawner;
    [SerializeField] private ExitSchedule exit;
    [SerializeField] private RunTracker tracker;
    [SerializeField] private OrbSpawner orbs;
    [SerializeField] private float roundBreak = 3f;
    [SerializeField] private float waveBreak = 12f;  // kapının açık kaldığı süre
    [SerializeField] private int bonusPerValue = 5; // dalga bonusu: her renkten 5 x orb değeri (0.67: 10 → 5)
    [SerializeField] private float guardianDelay = 4f; // son raund başladıktan sonra Bekçi gelir
    [SerializeField] private float arcadeWaveBreak = 4f; // arcade'de dalgalar arası (kapı yok)

    [Header("Test (sadece Editor'de)")]
    [Tooltip("Tur bu raunddan başlar. Build'de her zaman 1'den başlar.")]
    [SerializeField] private int editorStartRound = 1;

    public static RoundManager Current { get; private set; }

    public int Round { get; private set; }
    public int Wave => WaveOf(Round);
    public int RoundInWave => (Round - 1) % RoundsPerWave + 1;
    private bool firstTour;
    // Şu anki dalganın raund sayısı
    public int RoundsInWave => firstTour && Wave == 1 ? FirstTourRounds : RoundsPerWave;
    private bool LastRound => RoundInWave == RoundsInWave;
    public int WavesCleared { get; private set; }

    // Renk görevi (GDD 12.0): üç dalga, 2. dalganın zorluğundan başlar, sonra o rengin boss'u.
    // Zorluk Wave'e bakar, ekranda 1'den sayan WaveShown yazar.
    public const int MissionWaves = 3;
    const int MissionFirstWave = 2;
    private bool mission;
    public int WaveShown => mission ? Wave - MissionFirstWave + 1 : Wave;
    public bool InBreak { get; private set; }
    public bool WaveBreak => InBreak && LastRound; // dalga bitti, sonraki başlamadı
    public bool GuardianHere => spawner != null && (spawner.Guardian != null || spawner.MiniBoss != null);

    // Bir düşmanın düşürdüğü orb'un değeri (GDD 9.3)
    public int OrbValue => OrbValueOf(Wave);

    // Şu anki özel raund (yoksa None). Özel raundda düşmanlar 1,5 kat orb düşürür.
    public SpecialRound Special { get; private set; }
    private Blackout blackout;
    // Dalga kuralı (GDD 0.58): 3. dalgadan itibaren %35 ihtimalle; art arda iki dalga aynı kuralı almaz. Ekranda yazmaz.
    public WaveRule Rule { get; private set; }
    const float WaveRuleChance = 0.35f;
    public const float FastSpeed = 1.2f, FastOrbBonus = 1.25f, EliteFactor = 2f, CrowdedCount = 1.3f, CrowdedHealth = 0.8f;
    private Bombardment bombs;
    public const float SpecialOrbBonus = 1.5f;
    private readonly SpecialRound[] waveSpecials = new SpecialRound[RoundsPerWave + 1]; // raund sırası (1-5) → özel raund
    private int plannedWave;
    private ArenaShrink shrink;

    private string WaveTitle() => Loc.En ? $"WAVE {WaveShown}" : $"{WaveShown}. DALGA";
    private string WaveDoneTitle() => Loc.En ? $"WAVE {WaveShown} CLEARED" : $"{WaveShown}. DALGA TAMAM";
    public static int WaveOf(int round) => (Mathf.Max(1, round) - 1) / RoundsPerWave + 1;
    public static int OrbValueOf(int wave) => wave <= 1 ? 1 : wave == 2 ? 2 : wave == 3 ? 5 : 12; // GDD 0.28: kazanç yarıya indi

    // Ekranın ortasındaki büyük yazı: başlık ve alt satır (HUD gösterir)
    public event Action<string, string> Announced;
    // Raund başlayınca (HUD sayacı parlatır)
    public event Action RoundStarted;
    // Dalga bitince (GDD 5: can %20 dolar, kalkan yenilenir)
    public event Action WaveCleared;

    private void Awake()
    {
        Current = this;
        mission = GameState.Instance.Mission >= 0;
        replayWaves = GameState.Instance.ReplayWaves;
        shrink = GetComponent<ArenaShrink>();
        if (shrink == null) shrink = gameObject.AddComponent<ArenaShrink>();
        if (GetComponent<ColorStreak>() == null) gameObject.AddComponent<ColorStreak>(); // renk serisi (GDD 0.48)
        blackout = GetComponent<Blackout>();                                                // GDD 0.57
        if (blackout == null) blackout = gameObject.AddComponent<Blackout>();
        bombs = GetComponent<Bombardment>();
        if (bombs == null) bombs = gameObject.AddComponent<Bombardment>();
    }
    private void OnDestroy() { if (Current == this) Current = null; }

    private IEnumerator Start()
    {
        int first = 1;
#if UNITY_EDITOR
        first = Mathf.Max(1, editorStartRound);
#endif
        if (mission) first += (MissionFirstWave - 1) * RoundsPerWave;
        if (ArenaGuide.Current != null && ArenaGuide.Current.Wanted)
        {
            firstTour = true;
            yield return null;
            yield return ArenaGuide.Current.Lesson(); // pilotun alıştırması, raund daha başlamadı
        }
        Round = first;
        WavesCleared = WaveShown - 1;
        yield return null; // HUD olaylara abone olsun
        Announce(WaveTitle(), tracker.Arcade && !replayWaves ? "Arcade" : "");

        while (!tracker.Ended)
        {
            InBreak = false;
            if (plannedWave != Wave) PlanWaveSpecials();
            int invasion = BeginSpecial();
            spawner.BeginRound(Round, Special, invasion);
            RoundStarted?.Invoke();
            // Bekçiler (GDD 0.56): dalga sonunda 1 (2. dalgadan itibaren 2, her biri %70 can);
            // 3. dalgadan itibaren özel olmayan raundlarda %20 ihtimalle tek Bekçi (%60 can)
            if (LastRound)
            {
                int n = Wave >= 2 ? 2 : 1;
                spawner.GuardianPending = n;
                guardianSpawn = StartCoroutine(SpawnGuardians(n, n > 1 ? WaveEndPairHealth : RoundsInWave < RoundsPerWave ? FirstTourGuardian : 1f, guardianDelay));
            }
            else if (Wave >= 3 && Special == SpecialRound.None && UnityEngine.Random.value < StrayGuardianChance)
            {
                spawner.GuardianPending = 1;
                guardianSpawn = StartCoroutine(SpawnGuardians(1, StrayGuardianHealth, StrayGuardianDelay));
            }
            while (!spawner.RoundCleared)
            {
                if (tracker.Ended) { spawner.Stop(); EndSpecial(); yield break; }
#if UNITY_EDITOR
                SkipWaveForTest();
#endif
                yield return null;
            }
            EndSpecial();

            InBreak = true;
            // 0.67: raund arasında orb'lar artık kendiliğinden gelmez; toplanmayan orb bir süre sonra söner (Orb)

            if (!LastRound)
            {
                yield return Wait(roundBreak);
                Round++;
                continue;
            }

            // Dalga bitti: bonus, büyük yazı, çıkış kapısı. Arcade'de bonus ve kapı yok, kısa ara (GDD 11.3)
            WavesCleared = WaveShown;
            skipWave = false;
            WaveCleared?.Invoke();
            int healPct = Mathf.RoundToInt(PlayerHealth.WaveHeal * 100f); // 0.67: dalga sonu can yüzdesi 0 ise arayüzde gösterilmez
            if (tracker.Arcade)
            {
                Announce(WaveDoneTitle(), healPct > 0 ? Loc.T($"Can +%{healPct}", $"Health +{healPct}%") : "");
                Sfx.Play(Sfx.Lib?.tubeFull);
                yield return Wait(arcadeWaveBreak);
                if (tracker.Ended) yield break;
                if (replayWaves && WavesCleared >= MissionWaves) { tracker.FinishReplay(); yield break; }
                Round++;
                NextMap();
                continue;
            }
            int bonus = bonusPerValue * OrbValue;
            if (mission)
            {
                // Görevde çıkış kapısı yok: kısa ara, yeni harita; son dalgadan sonra boss'un odası
                tracker.Add((EnemyColor)GameState.Instance.Mission, bonus);
                Announce(WaveDoneTitle(), Loc.En ? $"Wave bonus: +{bonus}" : $"Dalga bonusu: +{bonus}");
                Sfx.Play(Sfx.Lib?.tubeFull);
                bool last = WavesCleared >= MissionWaves;
                if (last) orbs.AttractAll(); // arena kapanıyor, yerde orb kalmasın
                yield return Wait(arcadeWaveBreak);
                if (tracker.Ended) yield break;
                if (last) { tracker.FinishMission(); yield break; }
                Round++;
                NextMap();
                continue;
            }
            for (int i = 0; i < 4; i++) tracker.Add((EnemyColor)i, bonus);
            string healNote = healPct > 0 ? (Loc.En ? $" · Health +{healPct}%" : $" · Can +%{healPct}") : "";
            Announce(WaveDoneTitle(), (Loc.En ? $"Wave bonus: +{bonus} of each color" : $"Dalga bonusu: her renkten +{bonus}") + healNote);
            Sfx.Play(Sfx.Lib?.tubeFull);

            yield return new WaitForSeconds(0.6f);
            while (!tracker.Ended && !exit.TryOpen(waveBreak)) yield return null;
            while (!tracker.Ended && exit.IsOpen) yield return null;
            if (tracker.Ended) yield break;

            Round = Wave * RoundsPerWave + 1; // kısa dalgadan sonra da 2. dalganın ilk raundu
            NextMap();
        }
    }

    private bool replayWaves; // bitmiş kasetin yalnız dalgaları (GDD 12.0)
    private Coroutine guardianSpawn;
    private bool skipWave;
#if UNITY_EDITOR
    // Test (yalnız Editor, yalnız renk görevi): K o dalgayı bitirir, boss'a gelmek için 15 raund oynamak gerekmesin
    private void SkipWaveForTest()
    {
        var k = UnityEngine.InputSystem.Keyboard.current;
        if (mission && k != null && k.kKey.wasPressedThisFrame) skipWave = true;
        if (!skipWave) return;
        spawner.Stop();
        if (guardianSpawn != null) { StopCoroutine(guardianSpawn); guardianSpawn = null; }
        spawner.GuardianPending = 0;
        foreach (var e in Enemy.Active.ToArray())
            if (e != null && e.IsAlive) e.TakeDamage(1e6f, Vector2.up);
    }
#endif

    // Dalganın özel raundları: 1. dalgada yok; sonra 1-2 tane, 2-4. raundlara, aynı tür tekrar etmez
    private void PlanWaveSpecials()
    {
        plannedWave = Wave;
        WaveRule last = Rule;
        Rule = WaveRule.None;
        // Ağır parçalı düzende (kayan blok, elektrikli zemin) dalga kuralı yok, tek özel raund; kuşatma ve bomba yağmuru gelmez (GDD 9.4)
        var lay = ArenaLayout.Instance;
        bool heavy = lay != null && ArenaPieces.IsHeavy(lay.Current, Wave);
        if (!heavy && Wave >= 3 && UnityEngine.Random.value < WaveRuleChance)
        {
            var rules = new System.Collections.Generic.List<WaveRule> { WaveRule.Fast, WaveRule.Elite, WaveRule.Crowded };
            rules.Remove(last);
            Rule = rules[UnityEngine.Random.Range(0, rules.Count)];
        }
        for (int i = 0; i < waveSpecials.Length; i++) waveSpecials[i] = SpecialRound.None;
        if (Wave < 2) return;
        var kinds = new System.Collections.Generic.List<SpecialRound> { SpecialRound.GuardianRaid, SpecialRound.Shrink, SpecialRound.OpenField, SpecialRound.Invasion };
        // Yeni özel raundlar 3. dalgadan itibaren (GDD 9.4: dalga başına en fazla 1-2 yeni şey)
        if (Wave >= 3) kinds.AddRange(new[] { SpecialRound.Blackout, SpecialRound.Mono, SpecialRound.Siege, SpecialRound.Bombard });
        if (mission) kinds.Remove(SpecialRound.Mono); // görevde herkes zaten tek renk
        // Dalganın haritası zaten Açık alan ise "AÇIK ALAN" özel raundu bir şey değiştirmez
        if (ArenaLayout.Instance != null && ArenaLayout.Instance.Current == ArenaLayout.Kind.OpenField) kinds.Remove(SpecialRound.OpenField);
        if (heavy) { kinds.Remove(SpecialRound.Siege); kinds.Remove(SpecialRound.Bombard); }
        // Elektrikli zeminde elektrik kesintisi gelmez (uyarı görünmez)
        if (lay != null && ArenaPieces.HasPiece(lay.Current, Wave) && ArenaPieces.PieceOf(lay.Current) == ArenaPieces.Piece.Electric) kinds.Remove(SpecialRound.Blackout);
        // Şekilli (çukurlu) düzende daralan arena ve açık alan gelmez (GDD 9.4)
        if (ArenaLayout.Instance != null && ArenaLayout.Instance.HasPits) { kinds.Remove(SpecialRound.Shrink); kinds.Remove(SpecialRound.OpenField); }
        var slots = new System.Collections.Generic.List<int> { 2, 3, 4 };
        Shuffle(kinds);
        Shuffle(slots);
        int n = heavy || UnityEngine.Random.value < 0.5f ? 1 : 2;
        for (int k = 0; k < n; k++) waveSpecials[slots[k]] = kinds[k];
    }

    private static void Shuffle<T>(System.Collections.Generic.List<T> list)
    {
        for (int i = list.Count - 1; i > 0; i--)
        {
            int j = UnityEngine.Random.Range(0, i + 1);
            (list[i], list[j]) = (list[j], list[i]);
        }
    }

    // Raundun özel durumunu kurar ve adını duyurur. Tip istilasında istilacı tipin sırasını döner.
    private int BeginSpecial()
    {
        Special = waveSpecials[RoundInWave];
        int invasion = -1;
        if (Special == SpecialRound.Invasion)
        {
            invasion = spawner.PickInvasionType(Round);
            if (invasion < 0) Special = SpecialRound.None;
        }
        switch (Special)
        {
            case SpecialRound.Shrink: shrink.Begin(); break;
            case SpecialRound.OpenField: ArenaLayout.Instance?.ShowOpen(); break;
            case SpecialRound.Blackout: blackout.Begin(); break;
            case SpecialRound.Mono: spawner.PickMonoColor(); break;
            case SpecialRound.Bombard: bombs.Begin(); break;
        }
        if (Special != SpecialRound.None)
        {
            Announce(SpecialName(Special, invasion), "");
            Sfx.Play(Sfx.Lib?.tubeFull);
        }
        return invasion;
    }

    // Raund bitti (ya da tur bitti): sınır açılır, açık alan dalganın düzenine döner
    private void EndSpecial()
    {
        if (Special == SpecialRound.Shrink) shrink.End();
        if (Special == SpecialRound.OpenField) ArenaLayout.Instance?.RestoreLayout();
        if (Special == SpecialRound.Blackout) blackout.End();
        if (Special == SpecialRound.Bombard) bombs.End();
        Special = SpecialRound.None;
    }

    private string SpecialName(SpecialRound s, int invasion) => s switch
    {
        SpecialRound.GuardianRaid => Loc.T("BEKÇİ BASKINI", "WARDEN RAID"),
        SpecialRound.Shrink => Loc.T("DARALAN ARENA", "CLOSING ARENA"),
        SpecialRound.OpenField => Loc.T("AÇIK ALAN", "OPEN FIELD"),
        SpecialRound.Blackout => Loc.T("ELEKTRİK KESİNTİSİ", "BLACKOUT"),
        SpecialRound.Mono => Loc.En ? $"ALL {BossArena.ColorName(spawner.MonoColor)}" : $"TEK RENK: {BossArena.ColorName(spawner.MonoColor)}",
        SpecialRound.Siege => Loc.T("KUŞATMA", "SIEGE"),
        SpecialRound.Bombard => Loc.T("BOMBA YAĞMURU", "BOMB RAIN"),
        SpecialRound.Invasion => Loc.En ? $"{spawner.TypeName(invasion)} INVASION" : $"{spawner.TypeName(invasion)} İSTİLASI",
        _ => "",
    };

    // Her dalga yeni bir haritada (GDD 9.1)
    private void NextMap()
    {
        var layout = ArenaLayout.Instance;
        if (layout != null) layout.Change(Wave);
        if (AudioManager.Instance != null) AudioManager.Instance.NextArenaMusic(Wave);
        string map = layout != null ? ArenaLayout.NameOf(layout.Current) : "";
        Announce(WaveTitle(), replayWaves ? map : tracker.Arcade ? $"Arcade · {map}" : Loc.T("Orb değeri: ", "Orb value: ") + OrbValue + (map != "" ? " · " + map : ""));
    }

    const float StrayGuardianChance = 0.2f, StrayGuardianHealth = 0.6f, StrayGuardianDelay = 6f;

    // Ara boss (GDD 9.4): 4. dalgadan itibaren; baskında %50, dalga sonunda %25 bir Bekçinin yerine; dalga başına en fazla bir
    public const float MiniBossRaidChance = 0.5f, MiniBossWaveEndChance = 0.25f;
    const int MiniBossFromWave = 4;
    private int miniBossWave = -1;
    // 0.67: çukurlu düzende baskından ara boss gelmez
    public bool TryMiniBoss(float chance, bool fromRaid = false)
    {
        if (fromRaid && ArenaLayout.Instance != null && ArenaLayout.Instance.HasPits) return false;
        if (Wave < MiniBossFromWave || miniBossWave == Wave || UnityEngine.Random.value >= chance) return false;
        miniBossWave = Wave;
        return true;
    }
    // 0.67: baskının üst kademeleri sabit (4. dalga 1, 5+ dalga 2); dalganın üst kademe hakkını baskın alır, dalga sonunda ayrıca gelmez
    public bool ClaimRaidChampions()
    {
        if (miniBossWave == Wave) return false;
        miniBossWave = Wave;
        return true;
    }
    // 0.67: üst kademe Bekçi değil, ayrı bir kategori: adının altında "ŞAMPİYON"
    public void AnnounceMiniBoss(MiniBoss m) { if (m != null) Announce(m.DisplayName, Loc.T("ŞAMPİYON", "CHAMPION")); }
    const float WaveEndPairHealth = 0.7f, PairGap = 6f;

    // Raund başladıktan biraz sonra Bekçi(ler) çıkar (GDD 8.1, 0.56); ikincisi 6 sn sonra
    private IEnumerator SpawnGuardians(int count, float healthScale, float delay)
    {
        yield return Wait(delay);
        // Dalga sonunda Bekçilerden biri ara boss olabilir (en son çıkan)
        bool mini = LastRound && TryMiniBoss(MiniBossWaveEndChance);
        for (int i = 0; i < count && !tracker.Ended; i++)
        {
            if (i > 0) yield return Wait(PairGap);
            if (mini && i == count - 1)
            {
                while (!tracker.Ended && !spawner.SpawnMiniBoss(Wave, 1f, true)) yield return null;
                continue;
            }
            while (!tracker.Ended && !spawner.SpawnGuardian(Wave, healthScale)) yield return null;
            if (!tracker.Ended && i == 0) Announce(count > 1 ? Loc.T("İKİ BEKÇİ", "TWO WARDENS") : Loc.T("BEKÇİ", "WARDEN"), "");
        }
    }

    private IEnumerator Wait(float seconds)
    {
        for (float t = 0f; t < seconds && !tracker.Ended; t += Time.deltaTime) yield return null;
    }

    private void Announce(string title, string subtitle) => Announced?.Invoke(title, subtitle);
}
