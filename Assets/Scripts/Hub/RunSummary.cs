using System.Collections;
using UnityEngine;

// Tur özeti (GDD 10): odaya dönünce bu turun orb'ları portaldan üst ortadaki cüzdana uçar,
// cüzdan sayıları geldikçe artar ve ortada her renk için "+X" ile tur notu yazar.
// Tüplere bir şey akmaz: oyuncu tüplere elle yükler (TubeLoader).
public class RunSummary : MonoBehaviour
{
    [SerializeField] private Tube[] tubes; // kullanılmıyor, sahne referansı korunur
    [SerializeField] private Transform source;      // orb'ların çıktığı yer (portal)
    [SerializeField] private SpriteRenderer orbPrefab;
    [SerializeField] private HubHud hud;
    [SerializeField] private int maxVisualOrbs = 30; // renk başına en fazla bu kadar orb uçar
    [SerializeField] private float flightTime = 0.8f;
    [SerializeField] private float stagger = 0.04f;

    private IEnumerator Start()
    {
        var state = GameState.Instance;
        if (!state.HasRunResult) yield break;

        int[] kept = new int[4];
        for (int i = 0; i < 4; i++) kept[i] = state.GetLastRunKept((EnemyColor)i);
        hud.SetPending(kept);
        while (HomeReturn.Busy) yield return null; // önce kaset dolaba girsin

        string result = state.LastRunEscaped ? Loc.T("Kaçtın: bütün orb'lar senin", "You escaped: you keep every orb")
            : Loc.En ? $"You died: you keep {Mathf.RoundToInt(GameState.DeathKeepRatio * 100)}% of your orbs" : $"Öldün: orb'ların {PercentText(GameState.DeathKeepRatio)} kaldı";
        int waves = state.LastRunWavesCleared;
        string progress = waves > 0 ? (Loc.En ? $"\nWaves cleared: {waves}" : $"\n{waves} dalga tamamladın") : Loc.T("\nİlk dalga tamamlanmadı", "\nFirst wave not cleared");
        if (state.LastRunMission) { result = Loc.T("Bütün orb'lar senin", "You keep every orb"); progress = ""; }
        hud.ShowGain(kept, 3.5f, result + progress);
        yield return new WaitForSeconds(0.4f);

        var cam = Camera.main;
        int flying = 0;
        for (int c = 0; c < 4; c++)
        {
            var color = (EnemyColor)c;
            int amount = kept[c];
            if (amount <= 0) continue;

            // Çok orb varsa her uçan orb birkaç tanesini taşır.
            int visual = Mathf.Min(amount, maxVisualOrbs);
            for (int i = 0; i < visual; i++)
            {
                int part = amount / visual + (i < amount % visual ? 1 : 0);
                flying++;
                StartCoroutine(Fly(cam, color, part, () => flying--));
                yield return new WaitForSeconds(stagger);
            }
        }

        while (flying > 0) yield return null;
        hud.SetPending(new int[4]);
        state.ConsumeRunResult();
    }

    // "%50'si", "%30'u" gibi: Türkçe ek sayının okunuşuna göre değişir
    private static string PercentText(float ratio)
    {
        int p = Mathf.RoundToInt(ratio * 100);
        string suffix = (p % 100) switch
        {
            10 or 30 => "'u", 20 or 50 or 70 or 80 => "'si", 40 => "'ı", 60 => "'ı", 90 => "'ı",
            _ => "'i",
        };
        if (p == 100) suffix = "'ü";
        return "%" + p + suffix;
    }

    private IEnumerator Fly(Camera cam, EnemyColor color, int amount, System.Action done)
    {
        var orb = Instantiate(orbPrefab, source.position, Quaternion.identity);
        orb.color = color.ToColor();

        Vector3 start = source.position + (Vector3)(Random.insideUnitCircle * 0.5f);
        Vector3 control = start + Vector3.up * 2f + (Vector3)(Random.insideUnitCircle * 1.2f);

        for (float t = 0f; t < 1f; t += Time.deltaTime / flightTime)
        {
            // Hedef her karede yeniden hesaplanır: cüzdan yazısı genişleyince kayar
            Vector3 end = cam.ScreenToWorldPoint(hud.WalletScreenPoint(color));
            end.z = 0f;
            float e = t * t * (3f - 2f * t);
            orb.transform.position = Vector3.Lerp(Vector3.Lerp(start, control, e), Vector3.Lerp(control, end, e), e);
            yield return null;
        }

        Destroy(orb.gameObject);
        hud.Arrive(color, amount);
        Sfx.Play(Sfx.Lib?.orbPickup, 0.3f);
        done();
    }
}
