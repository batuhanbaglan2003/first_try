using System;
using UnityEngine;

// Sahneler arasında kalan kalıcı veri (GDD 17.1). İlk erişildiğinde kendini yaratır,
// kaydı yükler ve sahne değişince yok olmaz. Odaya dönüşte ve her satın almada kaydeder (GDD 16).
public class GameState : MonoBehaviour
{
    public const int TubeTarget = 150; // GDD 10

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
                DontDestroyOnLoad(go);
            }
            return instance;
        }
    }

    // Oyun kapanırken yeni bir GameState yaratmadan var mı diye bakmak için.
    public static bool HasInstance => instance != null;

    // XP, seviye ya da seçili silah değişince haber verir (oyuncu yeniden ayarlanır).
    public event Action Changed;

    private SaveData data;
    private readonly int[] lastRunOrbs = new int[4];
    private readonly int[] lastRunAdded = new int[4]; // tüpe gerçekten eklenen (dolu tüpe giden sayılmaz)

    public SaveData Data => data; // okumak için. Değiştirmek için aşağıdaki metotlar.

    public int Xp => data.xp;
    public int LastRunXp { get; private set; }
    public bool HasRunResult { get; private set; }
    public bool LastRunEscaped { get; private set; }

    public int GetTube(EnemyColor color) => data.tubes[(int)color];
    public bool IsTubeFull(EnemyColor color) => data.tubes[(int)color] >= TubeTarget;
    public int GetLastRunOrbs(EnemyColor color) => lastRunOrbs[(int)color];
    public int GetLastRunAdded(EnemyColor color) => lastRunAdded[(int)color];

    // Tur özeti bir kez gösterildikten sonra çağrılır.
    public void ConsumeRunResult() => HasRunResult = false;

    // Tur bitince çağrılır (GDD 4, 10): kaçınca bütün orb'lar, ölünce her renkte yarısı (yukarı yuvarlanır) korunur.
    // Korunan her orb kendi tüpüne ve 1 XP olarak hesaba eklenir. Dolu tüpe giden fazla orb sadece XP sayılır.
    public void AddRunResult(RunTracker run, bool escaped)
    {
        LastRunXp = 0;
        LastRunEscaped = escaped;
        for (int i = 0; i < 4; i++)
        {
            int collected = run.Get((EnemyColor)i);
            int orbs = escaped ? collected : (collected + 1) / 2;
            lastRunOrbs[i] = orbs;
            int before = data.tubes[i];
            data.tubes[i] = Mathf.Min(TubeTarget, before + orbs);
            lastRunAdded[i] = data.tubes[i] - before;
            LastRunXp += orbs;
        }
        data.xp += LastRunXp;
        HasRunResult = true;
        Commit();
    }

    // XP yetiyorsa harcar, değişikliği uygular ve kaydeder.
    public bool TryPurchase(int cost, Action<SaveData> apply)
    {
        if (cost < 0 || data.xp < cost) return false;
        data.xp -= cost;
        apply(data);
        Commit();
        return true;
    }

    // Arenada silah değişince son kullanılanı hatırlar. Tur sonunda kayda yazılır.
    // Changed çağrılmaz: oyuncunun silahları yeniden kurulmasın.
    public void RememberWeapon(int index)
    {
        if (index < 0 || index >= data.unlockedWeapons.Length || !data.unlockedWeapons[index]) return;
        data.selectedWeapon = index;
    }

    // Kaydı siler ve sıfırdan başlar (duraklatma menüsü gelene kadar Editor menüsünden).
    public void ResetProgress()
    {
        SaveSystem.Delete();
        data = SaveSystem.Load();
        HasRunResult = false;
        LastRunXp = 0;
        Changed?.Invoke();
    }

    private void Commit()
    {
        SaveSystem.Save(data);
        Changed?.Invoke();
    }
}
