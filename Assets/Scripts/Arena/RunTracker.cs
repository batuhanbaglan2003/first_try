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

    // GEÇİCİ: gerçek HUD gelene kadar sağ üstte renkli sayılar.
    private void OnGUI()
    {
        var style = new GUIStyle(GUI.skin.label) { fontSize = 28, alignment = TextAnchor.UpperRight };
        const float w = 90f;
        for (int i = 0; i < 4; i++)
        {
            var color = (EnemyColor)i;
            style.normal.textColor = color.ToColor();
            float x = Screen.width - 20 - (4 - i) * w;
            GUI.Label(new Rect(x, 12, w, 40), "● " + counts[i], style);
        }
    }
}
