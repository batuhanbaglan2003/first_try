using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

// Tüplü televizyon görünümü (GDD 14.7): tarama çizgileri, hafif bombe, kenarlarda vinyet ve renk kayması,
// parlak renklerde hafif ışıma ve kumlanma (derinlik), camdan hafif yansıma, %1 titreme. Çerçeve yok: görüntü ekranı doldurur. Duraklatma menüsünden açılıp kapanır, ayar kaydedilir.
// Oyun açılınca kendiliğinden kurulur, sahneler arasında yaşar.
public class CrtEffect : MonoBehaviour
{
    const string PrefKey = "dorttup_crt";

    public static CrtEffect Instance { get; private set; }
    public static bool Enabled => PlayerPrefs.GetInt(PrefKey, 1) == 1;

    private Volume volume;
    private Canvas canvas;
    private RawImage scanlines;
    private Image flicker;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Create()
    {
        if (Instance != null) return;
        var go = new GameObject("CrtEffect");
        DontDestroyOnLoad(go);
        go.AddComponent<CrtEffect>();
    }

    public static void SetEnabled(bool on)
    {
        PlayerPrefs.SetInt(PrefKey, on ? 1 : 0);
        PlayerPrefs.Save();
        if (Instance != null) Instance.Apply();
    }

    private void Awake()
    {
        Instance = this;
        BuildVolume();
        BuildOverlay();
        SceneManager.sceneLoaded += OnSceneLoaded;
        Apply();
    }

    private void OnDestroy()
    {
        SceneManager.sceneLoaded -= OnSceneLoaded;
        if (Instance == this) Instance = null;
    }

    private void OnSceneLoaded(Scene scene, LoadSceneMode mode) => Apply();

    private void Apply()
    {
        bool on = Enabled;
        volume.enabled = on;
        canvas.enabled = on;
        // Kameranın son işleme açık olmalı (bombe, vinyet, renk kayması)
        var cam = Camera.main;
        if (cam != null && cam.TryGetComponent(out UniversalAdditionalCameraData data)) data.renderPostProcessing = on;
    }

    private void BuildVolume()
    {
        volume = gameObject.AddComponent<Volume>();
        volume.isGlobal = true;
        volume.priority = 10;
        var profile = ScriptableObject.CreateInstance<VolumeProfile>();

        var lens = profile.Add<LensDistortion>(true);
        lens.intensity.Override(0.12f);  // hafif dışa bombe (tüp camı)
        lens.scale.Override(1f);

        var ca = profile.Add<ChromaticAberration>(true);
        ca.intensity.Override(0.3f);     // kenarlarda kırmızı-mavi kayması, ortada yok

        var vig = profile.Add<Vignette>(true);
        vig.intensity.Override(0.35f);
        vig.smoothness.Override(0.5f);
        vig.rounded.Override(false);

        // Derinlik: parlak renkler (mermiler, orb'lar, yazılar) fosfor gibi hafifçe ışır
        var bloom = profile.Add<Bloom>(true);
        bloom.threshold.Override(0.75f);
        bloom.intensity.Override(0.6f);
        bloom.scatter.Override(0.6f);

        // Tüp ekranının kumlu dokusu
        var grain = profile.Add<FilmGrain>(true);
        grain.type.Override(FilmGrainLookup.Thin1);
        grain.intensity.Override(0.25f);
        grain.response.Override(0.8f);

        volume.sharedProfile = profile;
    }

    private void BuildOverlay()
    {
        var cgo = new GameObject("CrtOverlay");
        cgo.transform.SetParent(transform, false);
        canvas = cgo.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.sortingOrder = 1000; // arayüzün de üstünde: arayüz de ekranın içinde

        // Tarama çizgileri: 2 piksel yüksek doku, biri koyu biri boş, tekrarlı
        var lines = new Texture2D(1, 2, TextureFormat.RGBA32, false)
        {
            filterMode = FilterMode.Point,
            wrapMode = TextureWrapMode.Repeat,
        };
        lines.SetPixels(new[] { new Color(0, 0, 0, 0.22f), new Color(0, 0, 0, 0f) });
        lines.Apply();
        scanlines = Stretch(cgo.transform, "Scanlines").gameObject.AddComponent<RawImage>();
        scanlines.texture = lines;
        scanlines.raycastTarget = false;

        // Cam: arayüzü de kaplayan yumuşak kenar kararması ve sol üstte hafif yansıma
        var glass = Stretch(cgo.transform, "Glass").gameObject.AddComponent<RawImage>();
        glass.texture = MakeGlassTexture(320, 180);
        glass.raycastTarget = false;

        // Titreme: tam ekran, saydamlığı her kare %0-1 arası
        flicker = Stretch(cgo.transform, "Flicker").gameObject.AddComponent<Image>();
        flicker.color = new Color(0, 0, 0, 0);
        flicker.raycastTarget = false;
    }

    private void Update()
    {
        if (!canvas.enabled) return;
        // Her tarama çizgisi 2 ekran pikseli koyu, 2 pikseli açık (1080p'de 270 çizgi: arena pikseli başına bir)
        scanlines.uvRect = new Rect(0, 0, 1, Screen.height / 4f);
        flicker.color = new Color(0, 0, 0, Random.value * 0.01f);
    }

    private static RectTransform Stretch(Transform parent, string name)
    {
        var rt = new GameObject(name, typeof(RectTransform)).GetComponent<RectTransform>();
        rt.SetParent(parent, false);
        rt.anchorMin = Vector2.zero;
        rt.anchorMax = Vector2.one;
        rt.offsetMin = rt.offsetMax = Vector2.zero;
        return rt;
    }

    private static Texture2D MakeGlassTexture(int w, int h)
    {
        // Yarım hassasiyetli doku: çok düşük saydamlıkta 8 bitin basamakları (halkalar) görünmesin
        var tex = new Texture2D(w, h, TextureFormat.RGBAHalf, false) { wrapMode = TextureWrapMode.Clamp };
        var px = new Color[w * h];
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float u = (float)x / (w - 1), v = (float)y / (h - 1);
                // Kenar kararması: kenarlardan içeri yumuşakça (sert çerçeve yok), köşelerde biraz daha koyu
                float ex = Mathf.Abs(u - 0.5f) * 2f, ey = Mathf.Abs(v - 0.5f) * 2f;
                float shade = Mathf.Pow(ex, 6f) * 0.5f + Mathf.Pow(ey, 6f) * 0.5f;
                shade = Mathf.Clamp01(shade) * 0.6f;
                // Yansıma: sol üstten gelen soluk, geniş bir parlama
                float glare = Mathf.Clamp01(1f - Vector2.Distance(new Vector2(u, v), new Vector2(0.22f, 0.85f)) / 0.45f);
                glare = glare * glare * glare * 0.006f; // doğrusal renk uzayında küçük değer bile parlak görünür
                // Kararma ve yansıma ayrı katman gibi birleşir: gri geçiş çizgisi oluşmaz
                float a = shade + glare * (1f - shade);
                float white = a > 0f ? glare * (1f - shade) / a : 0f;
                px[y * w + x] = new Color(white, white, white, a);
            }
        tex.SetPixels(px);
        tex.Apply();
        return tex;
    }
}
