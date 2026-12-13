using UnityEngine;

// Sahneler arasında kalan kalıcı veri (GDD 17.1): XP ve tüplerin doluluğu.
// İlk erişildiğinde kendini yaratır ve sahne değişince yok olmaz.
// Kayıt (PlayerPrefs) 3. aşamada eklenecek.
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
                DontDestroyOnLoad(go);
            }
            return instance;
        }
    }

    private readonly int[] tubes = new int[4];
    private readonly int[] lastRunOrbs = new int[4];

    public int Xp { get; private set; }
    public int LastRunXp { get; private set; }
    public bool HasRunResult { get; private set; }

    public int GetTube(EnemyColor color) => tubes[(int)color];
    public bool IsTubeFull(EnemyColor color) => tubes[(int)color] >= TubeTarget;
    public int GetLastRunOrbs(EnemyColor color) => lastRunOrbs[(int)color];

    // Ölünce çağrılır: her orb kendi tüpüne ve 1 XP olarak hesaba eklenir.
    // Dolu tüpe giden fazla orb sadece XP sayılır.
    public void AddRunResult(RunTracker run)
    {
        LastRunXp = 0;
        for (int i = 0; i < 4; i++)
        {
            int orbs = run.Get((EnemyColor)i);
            lastRunOrbs[i] = orbs;
            tubes[i] = Mathf.Min(TubeTarget, tubes[i] + orbs);
            LastRunXp += orbs;
        }
        Xp += LastRunXp;
        HasRunResult = true;
    }
}
