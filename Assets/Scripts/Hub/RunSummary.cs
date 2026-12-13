using System.Collections;
using UnityEngine;

// Tur özeti (GDD 10): odaya dönünce bu turun orb'ları portaldan tüplere akar,
// tüp sayıları geldikçe artar ve ortada "+X XP" yazar.
public class RunSummary : MonoBehaviour
{
    [SerializeField] private Tube[] tubes;
    [SerializeField] private Transform source;      // orb'ların çıktığı yer (portal)
    [SerializeField] private SpriteRenderer orbPrefab;
    [SerializeField] private HubHud hud;
    [SerializeField] private int maxVisualOrbs = 30; // renk başına en fazla bu kadar orb uçar
    [SerializeField] private float flightTime = 0.7f;
    [SerializeField] private float stagger = 0.05f;

    private IEnumerator Start()
    {
        var state = GameState.Instance;
        if (!state.HasRunResult) yield break;

        hud.ShowGain(state.LastRunXp, 3.5f, state.LastRunEscaped ? "Kaçtın: bütün orb'lar senin" : "Öldün: orb'ların yarısı kaldı");
        yield return new WaitForSeconds(0.4f);

        int flying = 0;
        foreach (var tube in tubes)
        {
            int added = state.GetLastRunAdded(tube.Color);
            if (added <= 0) continue;

            // Çok orb varsa her uçan orb birkaç tanesini taşır.
            int visual = Mathf.Min(added, maxVisualOrbs);
            for (int i = 0; i < visual; i++)
            {
                int amount = added / visual + (i < added % visual ? 1 : 0);
                flying++;
                StartCoroutine(Fly(tube, amount, () => flying--));
                yield return new WaitForSeconds(stagger);
            }
        }

        while (flying > 0) yield return null;
        state.ConsumeRunResult();
    }

    private IEnumerator Fly(Tube tube, int amount, System.Action done)
    {
        var orb = Instantiate(orbPrefab, source.position, Quaternion.identity);
        orb.color = tube.Color.ToColor();

        Vector3 start = source.position + (Vector3)(Random.insideUnitCircle * 0.5f);
        Vector3 end = tube.Mouth;
        // Yay çizerek uçsun diye ortada yukarı kalkan bir kontrol noktası
        Vector3 control = (start + end) / 2f + Vector3.up * 2f + (Vector3)(Random.insideUnitCircle * 0.8f);

        for (float t = 0f; t < 1f; t += Time.deltaTime / flightTime)
        {
            float e = t * t * (3f - 2f * t);
            orb.transform.position = Vector3.Lerp(Vector3.Lerp(start, control, e), Vector3.Lerp(control, end, e), e);
            yield return null;
        }

        Destroy(orb.gameObject);
        tube.AddShown(amount);
        Sfx.Play(Sfx.Lib?.tubeFlow, 0.3f);
        done();
    }
}
