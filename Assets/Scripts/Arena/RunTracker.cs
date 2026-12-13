using System.Collections;
using UnityEngine;

// Bu turda toplanan orb'ları renk renk sayar (GDD 10).
// Oyuncu ölünce turu bitirir: sayıları GameState'e aktarır ve Hub'a döner.
public class RunTracker : MonoBehaviour
{
    [SerializeField] private PlayerHealth player;
    [SerializeField] private float returnDelay = 1f;

    private readonly int[] counts = new int[4];
    private bool ended;

    // Turun geçen süresi (HUD'da altta gösterilir). Ölünce durur.
    public float Elapsed { get; private set; }

    private void Update()
    {
        if (!ended) Elapsed += Time.deltaTime;
    }

    private void OnEnable() => player.Died += EndRun;
    private void OnDisable() => player.Died -= EndRun;

    private void EndRun()
    {
        if (ended) return;
        ended = true;
        GameState.Instance.AddRunResult(this);
        StartCoroutine(ReturnToHub());
    }

    private IEnumerator ReturnToHub()
    {
        yield return new WaitForSeconds(returnDelay);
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
        if (ended) return; // öldükten sonra toplanan orb sayılmaz
        counts[(int)color]++;
    }
}
