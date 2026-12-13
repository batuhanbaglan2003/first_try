using System.Collections;
using UnityEngine;

// Bu turda toplanan orb'ları renk renk sayar (GDD 10).
// Tur, oyuncu ölünce ya da çıkış kapısından kaçınca biter (GDD 4, 9.3):
// sayıları GameState'e aktarır ve Hub'a döner.
public class RunTracker : MonoBehaviour
{
    [SerializeField] private PlayerHealth player;
    [SerializeField] private float returnDelay = 1f;
    [SerializeField] private float pullTime = 0.4f; // oyuncunun kapıya çekilme süresi

    private readonly int[] counts = new int[4];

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
        GameState.Instance.AddRunResult(this, escaped: false);
        StartCoroutine(ReturnToHub(returnDelay));
    }

    // Çıkış kapısı çağırır: oyuncu kapıya çekilir, bütün orb'lar korunur.
    public void Escape(ExitPortal portal)
    {
        if (Ended || player.IsDead) return;
        Ended = true;
        player.BeginEscape();
        GameState.Instance.AddRunResult(this, escaped: true);
        Sfx.Play(Sfx.Lib?.exitEnter);
        StartCoroutine(PullIntoPortal(portal.transform.position));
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
        SceneLoader.LoadHub();
    }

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

    public void Add(EnemyColor color)
    {
        if (Ended) return; // tur bittikten sonra toplanan orb sayılmaz
        counts[(int)color]++;
    }
}
