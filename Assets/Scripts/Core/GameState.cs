using System;
using UnityEngine;

// Sahneler arasında kalan kalıcı veri (GDD 17.1). İlk erişildiğinde kendini yaratır,
// kaydı yükler ve sahne değişince yok olmaz. Odaya dönüşte ve her satın almada kaydeder (GDD 16).
public class GameState : MonoBehaviour
{
    public const int TubeTarget = 1500; // GDD 10

    // Ölünce eldeki orb'ların ne kadarı eve gider (GDD 4).
    public const float DeathKeepRatio = 0.3f;

    private static GameState instance;

    public static GameState Instance
    {
        get
        {
            if (instance == null)
            {
                var go = new GameObject("GameState");
                instance = go.AddComponent<GameState>();
                instance.data = SaveSystem.Load();
                long seen = instance.data.lastSeen;
                instance.DaysAway = seen > 0 ? (float)(DateTime.UtcNow - new DateTime(seen)).TotalDays : 0f;
                DontDestroyOnLoad(go);
            }
            return instance;
        }
    }

    // Oyun kapanırken yeni bir GameState yaratmadan var mı diye bakmak için.
    public static bool HasInstance => instance != null;

    // Cüzdan, seviye ya da silah seçimi değişince haber verir (oyuncu yeniden ayarlanır).
    public event Action Changed;

    private SaveData data;
    private readonly int[] lastRunKept = new int[4];  // eve giden orb (cüzdana eklenen)
    private readonly int[] lastRunHand = new int[4];  // tur biterken eldeki orb

    public SaveData Data => data; // okumak için. Değiştirmek için aşağıdaki metotlar.

    // Odaya dönünce ortada bir kez gösterilecek not (örn. boss'a yenilince). HubHud okur ve siler.
    public string HubNote { get; set; } = "";

    public bool HasRunResult { get; private set; }
    // Ölünerek eve dönülüyor: çocuk yatağında uyanır (HomeGuide okur ve siler)
    public bool Died { get; set; }
    // Renk görevinde nerede kalındı: 0 yok, 1 ilk dalga, 2 son dalga, 3 boss (HomeGuide okur ve siler)
    public int FailedAt { get; set; }
    // Oyun açılırken son oynayıştan bu yana geçen gün (HomeGuide okur ve siler)
    public float DaysAway { get; set; }

    // Son boss yenildi, son sahne oynuyor (HomeFarewell, HomeEnding). Kaydedilmez
    public bool Ending { get; set; }

    // Arcade masasından girilen tur (GDD 11.3): sınırsız mermi, orb yok, rekor ayrı. Tur bitince kapanır.
    public bool ArcadeRun { get; private set; }
    public bool LastRunEscaped { get; private set; }
    public int LastRunWavesCleared { get; private set; }

    public int GetTube(EnemyColor color) => data.tubes[(int)color];
    public int GetWallet(EnemyColor color) => data.wallet[(int)color];
    public bool IsTubeFull(EnemyColor color) => data.tubes[(int)color] >= TubeTarget;

    // Renk boss'u yenilince o renk mühürlenir (GDD 11.1). 0-3: renk boss'ları, 4: Çekirdek.
    public const int CoreBoss = 4;
    public bool IsSealed(EnemyColor color) => data.sealedTubes[(int)color];
    // Kapıdan girilecek boss (BossArena okur)
    public int PendingBoss { get; set; } = CoreBoss;
    // Oyun bittikten sonra Çekirdek'le yeniden savaş (TV'den ya da dış kapıdan): son sahne bir daha oynamaz
    public bool Rematch { get; private set; }
    public void FightCore()
    {
        PendingBoss = CoreBoss;
        Rematch = data.bossDefeated;
        SceneLoader.LoadBoss();
    }

    public void SealTube(EnemyColor color)
    {
        if (!IsSealed(color)) JustWon = (int)color;
        data.sealedTubes[(int)color] = true;
        Commit();
    }
    // İlk kez yenilen renk boss'u: eve dönünce sahnesi oynar (HomeReturn), yoksa -1
    public int JustWon { get; set; } = -1;
    // Her boss'a kaç kez yenildiği (yalnız bu oturumda): yeniden denemede sözü değişir (BossSpeech)
    public int[] BossLosses { get; } = new int[5];
    // Çekirdek'te ulaşılan renk (yalnız bu oturumda): düşünce buradan devam edilir, yenilince sıfırlanır
    public int CoreReached { get; set; }
    // Boss'un parçası dış kapıya takıldı mı
    public bool IsPiecePlaced(EnemyColor color) => data.placedPieces[(int)color];
    public void PlacePiece(EnemyColor color)
    {
        data.placedPieces[(int)color] = true;
        Commit();
    }

    // Renk kasetleri (5d): evdeki renk odasında bulunur, çocuğun odasına taşınır
    public bool HasCassette(EnemyColor color) => data.cassettes[(int)color];
    public void TakeCassette(EnemyColor color)
    {
        data.cassettes[(int)color] = true;
        Commit();
    }

    // Kucakta taşınan kaset konsola takılınca görevi açılır (HomeInsert)
    public bool IsInserted(EnemyColor color) => data.insertedCassettes[(int)color];
    public void InsertCassette(EnemyColor color)
    {
        data.insertedCassettes[(int)color] = true;
        Commit();
    }

    // Açılışın adımı (HomeCargo)
    public void SetIntroStep(int step)
    {
        data.introStep = step;
        Commit();
    }

    // Rehber pilotun öğretici adımı (HomeGuide)
    public void SetGuideStep(int step)
    {
        data.guideStep = step;
        Commit();
    }

    // Pilotun bir kez söylediği sözler (HomeGuide)
    public bool HasTold(int bit) => ((bit < 32 ? data.told : data.toldMore) & (1 << (bit & 31))) != 0;
    public void MarkTold(int bit)
    {
        if (bit < 32) data.told |= 1 << bit;
        else data.toldMore |= 1 << (bit & 31);
        Commit();
    }

    // Renk görevi (GDD 12.0): TV'ye takılan kasetin rengi (0-3), görev yoksa -1. Bütün düşmanlar o renkte,
    // yalnız o rengin silahları, üç dalga, sonra o rengin boss'u. Eve dönünce biter.
    public int Mission { get; private set; } = -1;
    public void StartMission(EnemyColor color)
    {
        Mission = (int)color;
        SceneLoader.LoadArena();
    }
    public void EndMission()
    {
        Mission = -1;
        ReplayWaves = Rematch = false;
        ArcadeRun = false;
    }

    // Bitmiş kaseti yeniden oynama (GDD 12.0): orb ve ilerleme vermez, rekor yazmaz, renkli mermi sınırsız
    public enum Replay { Boss, Waves, Arcade }
    // Yalnız görevin üç dalgası oynanıyor (false: sonsuz)
    public bool ReplayWaves { get; private set; }
    public void StartReplay(EnemyColor color, Replay mode)
    {
        if (!IsSealed(color)) return;
        Mission = (int)color;
        ReplayWaves = mode == Replay.Waves;
        ArcadeRun = mode != Replay.Boss;
        if (mode == Replay.Boss)
        {
            PendingBoss = Mission;
            SceneLoader.LoadBoss();
        }
        else SceneLoader.LoadArena();
    }
    // Son tur görevin dalgalarını bitirip boss'a mı ulaştı (tur özeti yazısı için)
    public bool LastRunMission { get; private set; }

    public int GetLastRunKept(EnemyColor color) => lastRunKept[(int)color];
    public int GetLastRunHand(EnemyColor color) => lastRunHand[(int)color];

    // Tur özeti bir kez gösterildikten sonra çağrılır.
    public void ConsumeRunResult() => HasRunResult = false;

    // Tur bitince çağrılır (GDD 4, 10): kaçınca eldeki bütün orb'lar, ölünce %30'u (yukarı yuvarlanır) cüzdana gider.
    // Tüplere bir şey akmaz: oyuncu odada elle yükler.
    // round: turun ulaştığı raund, wavesCleared: tamamlanan dalga (tur özeti ve en iyi rekor için)
    public void AddRunResult(RunTracker run, bool escaped, int round = 0, int wavesCleared = 0)
    {
        LastRunEscaped = escaped;
        LastRunWavesCleared = wavesCleared;
        LastRunMission = Mission >= 0 && escaped;
        for (int i = 0; i < 4; i++)
        {
            int inHand = run.Get((EnemyColor)i);
            int kept = escaped ? inHand : Mathf.CeilToInt(inHand * DeathKeepRatio);
            lastRunKept[i] = kept;
            lastRunHand[i] = inHand;
            data.wallet[i] += kept;
        }
        FailedAt = Mission < 0 || escaped ? 0 : wavesCleared <= 0 ? 1 : wavesCleared >= RoundManager.MissionWaves - 1 ? 2 : 0;
        if (Mission < 0) data.bestRound = Mathf.Max(data.bestRound, round); // görev 2. dalgadan başlar, rekora sayılmaz
        HasRunResult = true;
        Commit();
    }

    // Kapı dersinde pilotun verdiği orb (HomeGuide): hangi kapıya verilirse oraya gider, cüzdandan düşmez. Kaydedilmez.
    public int DoorGift { get; set; }

    // Tüpün önünde E basılı tutulunca (GDD 10): cüzdandan o tüpe en fazla amount orb aktarır.
    // Tüpe giren orb geri çıkmaz. Kaydetmez: yükleme bitince SaveLoad çağrılır.
    public int LoadTube(EnemyColor color, int amount)
    {
        int i = (int)color;
        bool gift = DoorGift > 0;
        int moved = Mathf.Min(amount, gift ? DoorGift : data.wallet[i], TubeTarget - data.tubes[i]);
        if (moved <= 0) return 0;
        if (gift) DoorGift -= moved;
        else data.wallet[i] -= moved;
        data.tubes[i] += moved;
        return moved;
    }

    public void SaveLoad() => Commit();

    // Toplam oynama süresi (GDD 16): duraklatma menüsü açıkken saymaz. Her kayıtta yazılır.
    private void Update()
    {
        if (!GamePause.IsPaused) data.playTime += Time.unscaledDeltaTime;
    }

    // Final boss yenilince (GDD 11.2). Kalıcı güç vermez, sadece arcade masasını açar.
    public void DefeatBoss()
    {
        data.bossDefeated = true;
        Commit();
    }

    public void StartArcade()
    {
        if (!data.bossDefeated) return;
        ArcadeRun = true;
        SceneLoader.LoadArena();
    }

    // Arcade turu bitince (ölünce ya da duraklatma menüsünden): rekor yazılır, odada not gösterilir.
    public void EndArcade(int round)
    {
        if (!ArcadeRun) return;
        ArcadeRun = false;
        if (Mission >= 0) return; // kaseti yeniden oynama rekora sayılmaz
        bool record = round > data.arcadeBestRound;
        if (record) data.arcadeBestRound = round;
        HubNote = "Arcade: " + WaveRoundText(round);
        Commit();
    }

    // "2. dalga, 7. raund" / "wave 2, round 7"
    public static string WaveRoundText(int round) => Loc.En ? $"wave {RoundManager.WaveOf(round)}, round {round}" : $"{RoundManager.WaveOf(round)}. dalga, {round}. raund";

    public bool CanAfford(Price price)
    {
        if (!price.Valid) return false;
        for (int i = 0; i < 4; i++)
            if (data.wallet[i] < price[i]) return false;
        return true;
    }

    // Cüzdan yetiyorsa öder, değişikliği uygular ve kaydeder. Tüpler azalmaz.
    public bool TryPurchase(Price price, Action<SaveData> apply)
    {
        if (!CanAfford(price)) return false;
        for (int i = 0; i < 4; i++) data.wallet[i] -= price[i];
        apply(data);
        Commit();
        return true;
    }

    // Standda bir renkli silahı tura ekler ya da çıkarır (GDD 7.4): her renkten bir silah.
    // O renkte başka silah seçiliyse yerine geçer; seçili silah tekrar seçilirse renk boş kalır.
    public void ToggleLoadout(int weaponIndex)
    {
        if (weaponIndex <= 0 || weaponIndex >= data.unlockedWeapons.Length || !data.unlockedWeapons[weaponIndex]) return;
        int c = (int)SaveData.ColorOf(weaponIndex);
        data.loadout[c] = data.loadout[c] == weaponIndex ? -1 : weaponIndex;
        Commit();
    }

    // Bedava silah (pilotun ilk hediyesi): açılır, o renkte seçili silah yoksa tura girer
    public void GiveWeapon(int weaponIndex)
    {
        if (data.unlockedWeapons[weaponIndex]) return;
        data.unlockedWeapons[weaponIndex] = true;
        int c = (int)SaveData.ColorOf(weaponIndex);
        if (data.loadout[c] < 0) data.loadout[c] = weaponIndex;
        Commit();
    }

    public bool InLoadout(int weaponIndex) =>
        weaponIndex > 0 && weaponIndex < SaveData.MaxWeapons && data.loadout[(int)SaveData.ColorOf(weaponIndex)] == weaponIndex;

    // O renkte tura seçili silah (-1: boş)
    public int LoadoutOf(EnemyColor color) => data.loadout[(int)color];

    // Arenada silah değişince son kullanılanı hatırlar. Tur sonunda kayda yazılır.
    // Changed çağrılmaz: oyuncunun silahları yeniden kurulmasın.
    public void RememberWeapon(int index)
    {
        if (index < 0 || index >= data.unlockedWeapons.Length || !data.unlockedWeapons[index]) return;
        data.selectedWeapon = index;
    }

    // Kaydı siler ve sıfırdan başlar (duraklatma menüsünden).
    public void ResetProgress()
    {
        SaveSystem.Delete();
        data = SaveSystem.Load();
        HasRunResult = Died = Ending = false;
        ArcadeRun = false;
        ReplayWaves = Rematch = false;
        Mission = JustWon = -1;
        CoreReached = FailedAt = 0;
        DaysAway = 0f;
        Changed?.Invoke();
    }


    private void Commit()
    {
        data.lastSeen = DateTime.UtcNow.Ticks;
        SaveSystem.Save(data);
        Changed?.Invoke();
    }
}

// Renk renk fiyat (GDD 7). Tek renkli ya da her renkten eşit olabilir.
public readonly struct Price
{
    private readonly int[] amounts;

    private Price(int[] a) => amounts = a;

    public static Price Of(EnemyColor color, int amount)
    {
        var a = new int[4];
        a[(int)color] = amount;
        return new Price(a);
    }

    public static Price EachColor(int amount) => new Price(new[] { amount, amount, amount, amount });

    // Son seviyede fiyat yoktur.
    public static readonly Price None = new Price(null);

    public bool Valid => amounts != null;
    public int this[int i] => amounts == null ? 0 : amounts[i];

    // Masa ekranı için renkli yazı: "60" kırmızı ya da her renkten eşitse "10×4"
    public string ToRichText()
    {
        if (amounts == null) return "";
        if (amounts[0] > 0 && amounts[0] == amounts[1] && amounts[1] == amounts[2] && amounts[2] == amounts[3])
            return amounts[0] + "×4";
        string s = "";
        for (int i = 0; i < 4; i++)
        {
            if (amounts[i] <= 0) continue;
            if (s.Length > 0) s += "·";
            s += $"<color=#{ColorUtility.ToHtmlStringRGB(((EnemyColor)i).ToColor())}>{amounts[i]}</color>";
        }
        return s;
    }
}
