using System;
using System.Collections;
using UnityEngine;

// Arenanın raund ve dalga düzeni (GDD 9.2, 9.3, 9.5).
// Raund: düşmanları ölünce biter, 3 sn ara (yerdeki orb'lar oyuncuya çekilir).
// Dalga: 5 raund. Dalga bitince büyük yazı, dalga bonusu ve 12 sn açık kalan çıkış kapısı.
// Kapı kapanınca sonraki dalga başlar. Düşen orb'ların değeri dalgayla büyür.
// Özel raundlar (GDD 0.43): 2. dalgadan itibaren her dalganın 2-4. raundlarından 1-2'si adlı bir özel raund olur.

public enum SpecialRound { None, GuardianRaid, Shrink, OpenField, Invasion }

public class RoundManager : MonoBehaviour
{
    public const int RoundsPerWave = 5;

    [SerializeField] private WaveSpawner spawner;
    [SerializeField] private ExitSchedule exit;
    [SerializeField] private RunTracker tracker;
    [SerializeField] private OrbSpawner orbs;
    [SerializeField] private float roundBreak = 3f;
    [SerializeField] private float waveBreak = 12f;  // kapının açık kaldığı süre
    [SerializeField] private int bonusPerValue = 10; // dalga bonusu: her renkten 10 x orb değeri
    [SerializeField] private float guardianDelay = 4f; // son raund başladıktan sonra Bekçi gelir
    [SerializeField] private float arcadeWaveBreak = 4f; // arcade'de dalgalar arası (kapı yok)

    [Header("Test (sadece Editor'de)")]
    [Tooltip("Tur bu raunddan başlar. Build'de her zaman 1'den başlar.")]
    [SerializeField] private int editorStartRound = 1;

    public static RoundManager Current { get; private set; }

    public int Round { get; private set; }
    public int Wave => WaveOf(Round);
    public int RoundInWave => (Round - 1) % RoundsPerWave + 1;
    public int WavesCleared { get; private set; }
    public bool InBreak { get; private set; }

    // Bir düşmanın düşürdüğü orb'un değeri (GDD 9.3)
    public int OrbValue => OrbValueOf(Wave);

    // Şu anki özel raund (yoksa None). Özel raundda düşmanlar 1,5 kat orb düşürür.
    public SpecialRound Special { get; private set; }
    public const float SpecialOrbBonus = 1.5f;
    private readonly SpecialRound[] waveSpecials = new SpecialRound[RoundsPerWave + 1]; // raund sırası (1-5) → özel raund
    private int plannedWave;
    private ArenaShrink shrink;

    private string WaveTitle() => Loc.En ? $"WAVE {Wave}" : $"{Wave}. DALGA";
    private string WaveDoneTitle() => Loc.En ? $"WAVE {Wave} CLEARED" : $"{Wave}. DALGA TAMAM";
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
        shrink = GetComponent<ArenaShrink>();
        if (shrink == null) shrink = gameObject.AddComponent<ArenaShrink>();
        if (GetComponent<ColorStreak>() == null) gameObject.AddComponent<ColorStreak>(); // renk serisi (GDD 0.48)
    }
    private void OnDestroy() { if (Current == this) Current = null; }

    private IEnumerator Start()
    {
        int first = 1;
#if UNITY_EDITOR
        first = Mathf.Max(1, editorStartRound);
#endif
        Round = first;
        WavesCleared = Wave - 1;
        yield return null; // HUD olaylara abone olsun
        Announce(WaveTitle(), tracker.Arcade ? "Arcade" : "");

        while (!tracker.Ended)
        {
            InBreak = false;
            if (plannedWave != Wave) PlanWaveSpecials();
            int invasion = BeginSpecial();
            spawner.BeginRound(Round, Special, invasion);
            RoundStarted?.Invoke();
            if (RoundInWave == RoundsPerWave)
            {
                spawner.GuardianPending = true;
                StartCoroutine(SpawnGuardian());
            }
            while (!spawner.RoundCleared)
            {
                if (tracker.Ended) { spawner.Stop(); EndSpecial(); yield break; }
                yield return null;
            }
            EndSpecial();

            InBreak = true;
            orbs.AttractAll();

            if (RoundInWave < RoundsPerWave)
            {
                yield return Wait(roundBreak);
                Round++;
                continue;
            }

            // Dalga bitti: bonus, büyük yazı, çıkış kapısı. Arcade'de bonus ve kapı yok, kısa ara (GDD 11.3)
            WavesCleared = Wave;
            WaveCleared?.Invoke();
            if (tracker.Arcade)
            {
                Announce(WaveDoneTitle(), Loc.T("Can +%20", "Health +20%"));
                Sfx.Play(Sfx.Lib?.tubeFull);
                yield return Wait(arcadeWaveBreak);
                if (tracker.Ended) yield break;
                Round++;
                NextMap();
                continue;
            }
            int bonus = bonusPerValue * OrbValue;
            for (int i = 0; i < 4; i++) tracker.Add((EnemyColor)i, bonus);
            Announce(WaveDoneTitle(), Loc.En ? $"Wave bonus: +{bonus} of each color · Health +20%" : $"Dalga bonusu: her renkten +{bonus} · Can +%20");
            Sfx.Play(Sfx.Lib?.tubeFull);

            yield return new WaitForSeconds(0.6f);
            while (!tracker.Ended && !exit.TryOpen(waveBreak)) yield return null;
            while (!tracker.Ended && exit.IsOpen) yield return null;
            if (tracker.Ended) yield break;

            Round++;
            NextMap();
        }
    }

    // Dalganın özel raundları: 1. dalgada yok; sonra 1-2 tane, 2-4. raundlara, aynı tür tekrar etmez
    private void PlanWaveSpecials()
    {
        plannedWave = Wave;
        for (int i = 0; i < waveSpecials.Length; i++) waveSpecials[i] = SpecialRound.None;
        if (Wave < 2) return;
        var kinds = new System.Collections.Generic.List<SpecialRound> { SpecialRound.GuardianRaid, SpecialRound.Shrink, SpecialRound.OpenField, SpecialRound.Invasion };
        // Dalganın haritası zaten Açık alan ise "AÇIK ALAN" özel raundu bir şey değiştirmez
        if (ArenaLayout.Instance != null && ArenaLayout.Instance.Current == ArenaLayout.Kind.OpenField) kinds.Remove(SpecialRound.OpenField);
        var slots = new System.Collections.Generic.List<int> { 2, 3, 4 };
        Shuffle(kinds);
        Shuffle(slots);
        int n = UnityEngine.Random.value < 0.5f ? 1 : 2;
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
        Special = SpecialRound.None;
    }

    private string SpecialName(SpecialRound s, int invasion) => s switch
    {
        SpecialRound.GuardianRaid => Loc.T("BEKÇİ BASKINI", "WARDEN RAID"),
        SpecialRound.Shrink => Loc.T("DARALAN ARENA", "CLOSING ARENA"),
        SpecialRound.OpenField => Loc.T("AÇIK ALAN", "OPEN FIELD"),
        SpecialRound.Invasion => Loc.En ? $"{spawner.TypeName(invasion)} INVASION" : $"{spawner.TypeName(invasion)} İSTİLASI",
        _ => "",
    };

    // Her dalga yeni bir haritada (GDD 9.1)
    private void NextMap()
    {
        var layout = ArenaLayout.Instance;
        if (layout != null) layout.Change();
        string map = layout != null ? ArenaLayout.NameOf(layout.Current) : "";
        Announce(WaveTitle(), tracker.Arcade ? $"Arcade · {map}" : Loc.T("Orb değeri: ", "Orb value: ") + OrbValue + (map != "" ? " · " + map : ""));
    }

    // Dalganın son raundunda, raund başladıktan biraz sonra Bekçi çıkar (GDD 8.1)
    private IEnumerator SpawnGuardian()
    {
        yield return Wait(guardianDelay);
        while (!tracker.Ended && !spawner.SpawnGuardian(Wave)) yield return null;
        if (!tracker.Ended) Announce(Loc.T("BEKÇİ", "WARDEN"), "");
    }

    private IEnumerator Wait(float seconds)
    {
        for (float t = 0f; t < seconds && !tracker.Ended; t += Time.deltaTime) yield return null;
    }

    private void Announce(string title, string subtitle) => Announced?.Invoke(title, subtitle);
}
