using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Açılış (GDD 1.1), içeri çekilme: çocuk mindere oturur, ekranda dört renk uyanır, odaya taşar, çocuğa dolanır ve
// onu televizyonun içine çeker. Ev müziği renkler uyanınca bozulur, çocuk yakalanınca susar, yerine pullIn melodisi çalar. Kareler hazır çizimdir (cekilme_oyun.py). Sonra öbür evde uyanır (HomeGuide).
public class HomePull : MonoBehaviour
{
    [SerializeField] private HomeChild child;
    [SerializeField] private HomeCamera cam;
    [SerializeField] private SpriteRenderer screen, back, kid, front; // ekran, çocuğun arkası, çocukla minder, önü
    [SerializeField] private SpriteRenderer rug; // minder kalkınca altındaki gölgesiz halı
    [SerializeField] private Sprite[] snows, swirls, closes, backs, kids, fronts;
    [SerializeField] private Light2D fan, tvLight, globalLight;       // odaya vuran dört renk
    [SerializeField] private GameObject cushion, padFloor, padCable;
    [SerializeField] private Vector2 look;

    private const float Fps = 13.33f, WakeTime = 2f, FastRate = 3f, FanLight = 4f, FanDim = 0.3f;
    private const int DragStart = 48, FlyStart = 72;

    public static bool Playing { get; private set; }
    // Çekilerek gelindi: öbür evde önce uyanış oynar
    public static bool Arrived { get; set; }

    private bool snowing;
    private float swirlTime, globalIntensity;

    // Yalnız boşluk hızlandırır (SceneSkip): mindere E ile oturulduğu için E sahneyi yanlışlıkla hızlandırıyordu
    private static float Rate => SceneSkip.On ? FastRate : 1f;
    private static float Delta => Time.deltaTime * Rate;

    private void Awake()
    {
        Playing = false;
        Arrived = false;
        globalIntensity = globalLight.intensity;
        screen.enabled = back.enabled = kid.enabled = front.enabled = rug.enabled = false;
        fan.gameObject.SetActive(false);
    }

    private void OnDestroy() => Playing = false;

    // Kaset takılınca ekran karıncalanır, çocuk oturana kadar sürer
    public void Snow(bool on)
    {
        snowing = on;
        screen.enabled = on;
        screen.color = Color.white;
    }

    private void Update()
    {
        if (snowing) screen.sprite = snows[(int)(Time.time * 18f) % snows.Length];
    }

    // Çocuk mindere oturmuştur
    public IEnumerator Play()
    {
        Playing = true;
        yield return Wait(0.45f);
        SetPad(true);
        cam.Wide(look, 0.9f);
        yield return Wait(1.3f);

        // Ekranda dört renk uyanır
        snowing = false;
        fan.gameObject.SetActive(true);
        Sfx.Play(Sfx.Lib?.tubeFlow, 0.5f);
        float dying = WakeTime + DragStart / Fps; // müziğin bitme süresi
        for (float t = 0f; t < WakeTime; t += Delta)
        {
            Glow(0.3f * t / WakeTime);
            Swirl(Mathf.Lerp(1.6f, 3.3f, t / WakeTime));
            AudioManager.Instance?.WindDown(t / dying);
            yield return null;
        }

        // Renkler taşar, dolanır; minderle sürükler; çocuk camdan girer
        int count = backs.Length;
        back.enabled = front.enabled = true;
        int last = -1;
        for (float t = 0f; t < count / Fps; t += Delta)
        {
            int i = Mathf.Min(count - 1, (int)(t * Fps));
            Glow(Mathf.Lerp(0.3f, 1f, t / 2.5f));
            if (i < DragStart) AudioManager.Instance?.WindDown((WakeTime + t) / dying);
            AudioManager.Instance?.TuneRate(Time.timeScale * Rate);
            Swirl(i < DragStart ? 3.3f : i < FlyStart ? 4.6f : 6f);
            if (i != last)
            {
                if (last < DragStart && i >= DragStart) Grab();
                back.sprite = backs[i];
                front.sprite = fronts[i];
                if (i >= DragStart) kid.sprite = kids[i - DragStart];
                last = i;
            }
            yield return null;
        }
        back.enabled = front.enabled = false;
        kid.sprite = kids[^1]; // yalnız minder

        // Ekran bir çizgiye toplanıp söner, oda sessiz kalır (minder yerde)
        tvLight.gameObject.SetActive(false);
        screen.color = Color.white;
        for (float t = 0f; t < 0.6f; t += Delta)
        {
            Glow(1f - t / 0.35f);
            screen.sprite = closes[Mathf.Min(closes.Length - 1, (int)(t * 12f))];
            yield return null;
        }
        screen.enabled = false;
        yield return Wait(1.6f); // boş oda, tam sessizlik
        yield return Break();
        Arrived = true;
        GameState.Instance.SetIntroStep(HomeCargo.Done);
        SceneLoader.LoadHome();
    }

    // Yayın bozulur: oda dalgalanır, renkleri ayrılır, görüntü yukarı kayar ve karıncalanmada kaybolur.
    // Öbür evde aynı karıncalanmadan çıkılır (HomeGuide.WakeScene)
    private static IEnumerator Break()
    {
        const float time = 2.2f;
        yield return ScreenWave.Take();
        var glass = CrtEffect.Instance != null ? CrtEffect.Instance.gameObject : null; // gerçek evde kapalı (HomeRoom)
        float roll = 0f, sound = 0f, burst = 0f;
        for (float t = 0f; t < time; t += Delta)
        {
            float k = t / time;
            if (k > 0.5f) roll += Delta * (k - 0.5f) * 4f;
            if (k > 0.3f && glass != null && !glass.activeSelf) // oda bir televizyon görüntüsüne döner
            {
                glass.SetActive(true);
                burst = 0.15f;
            }
            burst -= Delta;
            ScreenWave.Set(k, roll);
            TvFeel.Static(burst > 0f ? 0.85f : Mathf.Max((k - 0.45f) / 0.55f, Mathf.PerlinNoise(t * 5f, 3f) > 0.6f ? 0.3f : 0.05f));
            if ((sound -= Delta) <= 0f) { sound = 0.4f; Sfx.Play(Sfx.Lib?.tvStatic, 0.3f + 0.7f * k); }
            yield return null;
        }
        TvFeel.Static(1f);
        yield return Wait(0.4f);
    }

    // Işıklar çocuğu minderiyle kaldırır: bundan sonra ikisi de hazır karelerdedir
    private void Grab()
    {
        SetPad(false);
        child.GetComponent<SpriteRenderer>().enabled = false;
        cushion.GetComponent<SpriteRenderer>().enabled = false;
        kid.enabled = rug.enabled = true;
        AudioManager.Instance?.PlayTune(Sfx.Lib?.pullIn);
    }

    private void SetPad(bool held)
    {
        padFloor.SetActive(!held);
        padCable.SetActive(held);
    }

    private void Glow(float k)
    {
        k = Mathf.Clamp01(k);
        fan.intensity = FanLight * k;
        globalLight.intensity = globalIntensity * (1f - FanDim * k);
    }

    // speed: saniyede kaç kare
    private void Swirl(float speed)
    {
        swirlTime += Delta * speed * 3f;
        screen.sprite = swirls[(int)swirlTime % swirls.Length];
    }

    private static IEnumerator Wait(float time)
    {
        for (float t = 0f; t < time; t += Delta) yield return null;
    }
}
