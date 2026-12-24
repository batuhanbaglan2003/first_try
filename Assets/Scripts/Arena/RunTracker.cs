using System.Collections;
using UnityEngine;

// Eldeki orb'ları renk renk sayar (GDD 10). Renkli silahlar buradan mermi harcar (GDD 6.1).
// Tur, oyuncu ölünce ya da çıkış kapısından kaçınca biter (GDD 4, 9.3):
// sayıları GameState'e aktarır ve eve döner.
public class RunTracker : MonoBehaviour
{
    [SerializeField] private PlayerHealth player;
    [SerializeField] private float returnDelay = 1f;
    [SerializeField] private float pullTime = 0.4f; // oyuncunun kapıya çekilme süresi

    private readonly int[] counts = new int[4];

    // Sahnedeki tur (arenada). Odada yoktur: orada renkli silahlar mermi harcamaz.
    public static RunTracker Current { get; private set; }

    // Eldeki orb sayısı değişince (HUD ve silah kartları için)
    public event System.Action<EnemyColor> CountChanged;

    // Arcade turu (GDD 11.3): renkli mermi sınırsız, orb sayılmaz, cüzdana bir şey gitmez.
    public bool Arcade { get; private set; }

    private void Awake()
    {
        Current = this;
        Arcade = GameState.Instance.ArcadeRun;
    }
    private void OnDestroy() { if (Current == this) Current = null; }

    // Turun geçen süresi (HUD'da altta gösterilir). Tur bitince durur.
    public float Elapsed { get; private set; }
    public bool Ended { get; private set; }

    private void Update()
    {
        if (!Ended) Elapsed += Time.deltaTime;
    }

    private void OnEnable() => player.Died += OnDied;
    private void OnDisable() => player.Died -= OnDied;

    private void OnDied()
    {
        if (Ended) return;
        Ended = true;
        GameState.Instance.Died = true;
        if (Arcade) GameState.Instance.EndArcade(RoundReached);
        else GameState.Instance.AddRunResult(this, escaped: false, RoundReached, WavesCleared);
        StartCoroutine(DeathThenHub());
    }

    // Önce ölüm animasyonu görünür, sonra yayın kopar ("SİNYAL YOK"), sonra odaya dönülür
    private IEnumerator DeathThenHub()
    {
        yield return new WaitForSeconds(PlayerSprite.DeathTime);
        TvFeel.SignalLost();
        yield return ReturnToHub(returnDelay + 0.3f);
    }

    // Duraklatma menüsünden "Odaya dön" (GDD 13): arcade'de rekor yazılır;
    // normal turda ölüm sayılır (eldeki orb'ların %30'u eve gider)
    public void QuitToHub()
    {
        if (Ended) return;
        Ended = true;
        if (Arcade) GameState.Instance.EndArcade(RoundReached);
        else GameState.Instance.AddRunResult(this, escaped: false, RoundReached, WavesCleared);
        SceneLoader.LoadHome();
    }

    // Çıkış kapısı çağırır: oyuncu kapıya çekilir, bütün orb'lar korunur.
    public void Escape(ExitPortal portal)
    {
        if (Ended || player.IsDead || Arcade) return;
        Ended = true;
        player.BeginEscape();
        GameState.Instance.AddRunResult(this, escaped: true, RoundReached, WavesCleared);
        Sfx.Play(Sfx.Lib?.exitEnter);
        StartCoroutine(PullIntoPortal(portal.transform.position));
    }

    // Renk görevinin dalgaları bitti (GDD 12.0): orb'ların hepsi cüzdana gider, ekran karıncalanır, boss'un odası açılır
    public void FinishMission()
    {
        if (Ended || player.IsDead) return;
        Ended = true;
        player.Invulnerable = true;
        GameState.Instance.AddRunResult(this, escaped: true, RoundReached, WavesCleared);
        GameState.Instance.PendingBoss = GameState.Instance.Mission;
        StartCoroutine(SwitchToBoss());
    }

    // Yeniden oynanan kasetin üç dalgası bitti: ekran karıncalanır, eve dönülür
    public void FinishReplay()
    {
        if (Ended || player.IsDead) return;
        Ended = true;
        player.Invulnerable = true;
        GameState.Instance.EndArcade(RoundReached);
        StartCoroutine(SwitchToHome());
    }

    private IEnumerator SwitchToHome()
    {
        TvFeel.SwitchChannel();
        Sfx.Play(Sfx.Lib?.portalEnter);
        yield return new WaitForSeconds(0.9f);
        SceneLoader.LoadHome();
    }

    private IEnumerator SwitchToBoss()
    {
        TvFeel.SwitchChannel();
        Sfx.Play(Sfx.Lib?.portalEnter);
        yield return new WaitForSeconds(0.9f);
        SceneLoader.LoadBoss();
    }

    private IEnumerator PullIntoPortal(Vector3 center)
    {
        Transform t = player.transform;
        Vector3 start = t.position;
        Vector3 scale = t.localScale;
        for (float k = 0f; k < 1f; k += Time.deltaTime / pullTime)
        {
            float e = k * k;
            t.position = Vector3.Lerp(start, center, e);
            t.localScale = scale * (1f - e);
            t.Rotate(0, 0, 720f * Time.deltaTime);
            yield return null;
        }
        player.gameObject.SetActive(false);
        yield return ReturnToHub(returnDelay);
    }

    private IEnumerator ReturnToHub(float delay)
    {
        yield return new WaitForSeconds(delay);
        SceneLoader.LoadHome();
    }

    private static int RoundReached => RoundManager.Current != null ? RoundManager.Current.Round : 0;
    private static int WavesCleared => RoundManager.Current != null ? RoundManager.Current.WavesCleared : 0;

    public int Get(EnemyColor color) => counts[(int)color];

    public int Total
    {
        get
        {
            int sum = 0;
            foreach (int c in counts) sum += c;
            return sum;
        }
    }

    // amount: toplanan orb'un değeri (GDD 9.3) ya da dalga bonusu
    public void Add(EnemyColor color, int amount = 1)
    {
        if (Ended || amount <= 0 || Arcade) return; // tur bittikten sonra toplanan orb sayılmaz
        counts[(int)color] += amount;
        CountChanged?.Invoke(color);
    }

    // Renkli silah 1 birim orb değeri harcar ("1 orb = N atış"). Yoksa false.
    public bool TrySpend(EnemyColor color)
    {
        if (Ended || counts[(int)color] <= 0) return false;
        counts[(int)color]--;
        CountChanged?.Invoke(color);
        return true;
    }
}
