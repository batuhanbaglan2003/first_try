using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Bir renk kablosunun bir odadaki parçası (5d). O rengin kaseti alınınca kablo TV'ye geri çekilir ve ışığı söner.
public class HomeCable : MonoBehaviour
{
    [SerializeField] private EnemyColor color;
    [SerializeField] private GameObject[] parts;       // kablo, üstünden akan sinyal
    [SerializeField] private SpriteRenderer pull;      // yalnız renk odasında: geri çekilen kablo
    [SerializeField] private Sprite[] pullFrames;
    [SerializeField] private Light2D[] lights;
    [SerializeField] private float dim;                // kaset alınınca ışıktan kalan pay

    private const float FrameTime = 0.045f;

    private float[] full;
    private bool gone;

    private void Start()
    {
        full = new float[lights.Length];
        for (int i = 0; i < full.Length; i++) full[i] = lights[i].intensity;
        gone = GameState.Instance.HasCassette(color);
        Show(!gone);
        SetLights(gone ? dim : 1f);
        GameState.Instance.Changed += Refresh;
    }

    private void OnDestroy()
    {
        if (GameState.HasInstance) GameState.Instance.Changed -= Refresh;
    }

    private void Refresh()
    {
        bool now = GameState.Instance.HasCassette(color);
        if (now == gone) return;
        gone = now;
        StopAllCoroutines();
        if (gone && pull != null) { StartCoroutine(PullBack()); return; }
        Show(!gone);
        SetLights(gone ? dim : 1f);
    }

    private void Show(bool on)
    {
        foreach (var p in parts) p.SetActive(on);
        if (pull == null) return;
        pull.enabled = on;
        pull.sprite = pullFrames[0];
    }

    private void SetLights(float k)
    {
        for (int i = 0; i < lights.Length; i++) lights[i].intensity = full[i] * k;
    }

    private IEnumerator PullBack()
    {
        foreach (var p in parts) p.SetActive(false);
        yield return new WaitForSeconds(0.35f);
        for (int i = 0; i < pullFrames.Length; i++)
        {
            pull.sprite = pullFrames[i];
            SetLights(Mathf.Lerp(1f, dim, (i + 1f) / pullFrames.Length));
            yield return new WaitForSeconds(FrameTime);
        }
        pull.enabled = false;
    }
}
