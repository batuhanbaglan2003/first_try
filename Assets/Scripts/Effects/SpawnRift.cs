using UnityEngine;

// Düşman ekranın içinde çıkmak zorunda kalırsa yerde açılan yarık (GDD 9.2).
// Halka büyür ve titreşir, düşmanın renginde parçacıklar ortaya toplanır.
public class SpawnRift : MonoBehaviour
{
    [SerializeField] private SpriteRenderer ring;
    [SerializeField] private ParticleSystem gather;

    private Color color;
    private float duration;
    private float time;

    public void Play(Color c, float seconds)
    {
        color = c;
        duration = Mathf.Max(seconds, 0.01f);
        time = 0f;

        var main = gather.main;
        main.startColor = c;
        gather.Play();
        Refresh();
    }

    private void Update()
    {
        time += Time.deltaTime;
        Refresh();
    }

    private void Refresh()
    {
        float k = Mathf.Clamp01(time / duration);
        float grow = 1f - (1f - k) * (1f - k); // hızlı başlar, yavaşlayarak büyür
        ring.transform.localScale = Vector3.one * Mathf.Lerp(0.3f, 1.6f, grow);

        Color c = color;
        c.a = Mathf.Lerp(0.25f, 0.8f, k) * (0.75f + 0.25f * Mathf.Sin(time * 25f));
        ring.color = c;
    }
}
