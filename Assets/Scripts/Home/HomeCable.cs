using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Bir renk kablosunun bir odadaki parçası (5d). Kaset alınınca renk odasındaki kablo TV'ye doğru geri çekilir;
// koridordaki ve çocuğun odasındaki yolu gösterir, kaset takılınca parlar, sonraki gelişte yoktur.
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
        gone = pull != null ? GameState.Instance.HasCassette(color) : GameState.Instance.IsInserted(color);
        Show(!gone);
        SetLights(gone ? dim : 1f);
        if (pull != null) GameState.Instance.Changed += Refresh;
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
        if (gone) { StartCoroutine(PullBack()); return; }
        Show(true);
        SetLights(1f);
    }

    // Kaset takıldı: kablo bir an kendi ışığıyla parlar
    public void Flare() => StartCoroutine(FlareUp());

    private IEnumerator FlareUp()
    {
        const float time = 1.8f;
        Sfx.Play(Sfx.Lib?.cable);
        var cable = parts[0].GetComponent<SpriteRenderer>();
        var lit = new GameObject("Flare").AddComponent<SpriteRenderer>();
        lit.transform.SetParent(cable.transform, false);
        lit.sprite = cable.sprite;
        lit.sortingOrder = cable.sortingOrder;
        lit.sharedMaterial = parts[1].GetComponent<SpriteRenderer>().sharedMaterial; // akan sinyalin ışıksız malzemesi
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            float k = 1f - t / time;
            lit.color = new Color(1f, 1f, 1f, Mathf.Min(1f, k * 1.6f));
            SetLights(1f + 2.5f * k);
            yield return null;
        }
        SetLights(1f);
        Destroy(lit.gameObject);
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
        Sfx.Play(Sfx.Lib?.cable, 0.7f);
        for (int i = 0; i < pullFrames.Length; i++)
        {
            pull.sprite = pullFrames[i];
            SetLights(Mathf.Lerp(1f, dim, (i + 1f) / pullFrames.Length));
            yield return new WaitForSeconds(FrameTime);
        }
        pull.enabled = false;
    }
}
