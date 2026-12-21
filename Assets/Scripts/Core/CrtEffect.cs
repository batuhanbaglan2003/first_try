using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

// Tüplü televizyon görünümü (GDD 14.7): tarama çizgileri, hafif bombe, kenarlarda vinyet ve renk kayması,
// parlak renklerde hafif ışıma ve kumlanma (derinlik), camdan hafif yansıma, %1 titreme. Çerçeve yok: görüntü ekranı doldurur. Hep açık, kapatma ayarı yok (GDD 13).
// Oyun açılınca kendiliğinden kurulur, sahneler arasında yaşar.
public class CrtEffect : MonoBehaviour
{
    public static CrtEffect Instance { get; private set; }
    public static bool Enabled => true;

    private Volume volume;
    private Canvas canvas;
    private RawImage scanlines;
    private Image flicker;

    // Hasar bozulması (GDD 13.1): renk kanalları kayar, yatay satırlar yırtılır, parazit, kırmızı parlama
    const float BaseCa = 0.18f; // 0.69: kenardaki yazılar okunmuyordu (0,3)
    private float BaseLens = 0.12f; // 0.69: stile göre değişir (CRT örnekleri)
    private ChromaticAberration ca;
    private LensDistortion lens;
    private RectTransform tearRoot;
    private readonly RawImage[] tears = new RawImage[7];
    private Image hurtTint;
    private Texture2D tearNoiseColor, tearNoiseGrey;
    private float glitchTimer, glitchTime, glitchStrength, tearTimer;

    // strength 0-1: mermi ~0,4, temas ~0,6, patlama ve boss ~1
    public static void Glitch(float strength)
    {
        var c = Instance;
        if (c == null) return;
        strength = Mathf.Clamp01(strength);
        c.glitchStrength = Mathf.Max(c.glitchTimer > 0f ? c.glitchStrength : 0f, strength);
        c.glitchTime = c.glitchTimer = Mathf.Lerp(0.15f, 0.28f, strength);
        c.tearTimer = 0f;
        TvFeel.Hurt(strength);
    }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Create()
    {
        if (Instance != null) return;
        var go = new GameObject("CrtEffect");
        DontDestroyOnLoad(go);
        go.AddComponent<CrtEffect>();
    }

    private void Awake()
    {
        Instance = this;
        BuildVolume();
        BuildOverlay();
        SceneManager.sceneLoaded += OnSceneLoaded;
        Apply();
        SetStyle(PlayerPrefs.GetInt("crt_style", 0) == 1 ? 1 : 0); // 0.69: son seçilen mod (oyun kaydından ayrı anahtar)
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

        lens = profile.Add<LensDistortion>(true);
        lens.intensity.Override(BaseLens); // hafif dışa bombe (tüp camı)
        lens.scale.Override(1f);

        ca = profile.Add<ChromaticAberration>(true);
        ca.intensity.Override(BaseCa);   // kenarlarda kırmızı-mavi kayması, ortada yok

        var vig = vignette = profile.Add<Vignette>(true);
        vig.intensity.Override(0.35f);
        vig.smoothness.Override(0.5f);
        vig.rounded.Override(false);

        // Derinlik: parlak renkler (mermiler, orb'lar, yazılar) fosfor gibi hafifçe ışır
        var bloom = profile.Add<Bloom>(true);
        bloom.threshold.Override(0.75f);
        bloom.intensity.Override(0.6f);
        bloom.scatter.Override(0.6f);

        // 0.69: kullanıcı: "oyuna renk katmalıyız, karartmamalıyız": biraz daha parlak ve doygun
        var adjust = profile.Add<ColorAdjustments>(true);
        adjust.postExposure.Override(0.25f);
        adjust.saturation.Override(18f);
        adjust.contrast.Override(6f);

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
        lines.SetPixels(new[] { new Color(0, 0, 0, 0.13f), new Color(0, 0, 0, 0f) }); // 0.69: ekran kararıyordu (0,22)
        lines.Apply();
        scanlines = Stretch(cgo.transform, "Scanlines").gameObject.AddComponent<RawImage>();
        scanlines.texture = lines;
        scanlines.raycastTarget = false;

        // Cam: arayüzü de kaplayan yumuşak kenar kararması ve sol üstte hafif yansıma
        var glass = Stretch(cgo.transform, "Glass").gameObject.AddComponent<RawImage>();
        glass.texture = MakeGlassTexture(320, 180);
        glass.raycastTarget = false;

        // 0.69: TV çerçevesi (stil 2): yuvarlak köşeli ekran ağzı, koyu plastik kasa, içe doğru gölge
        bezel = Stretch(cgo.transform, "Bezel").gameObject.AddComponent<RawImage>();
        bezel.raycastTarget = false;

        // Titreme: tam ekran, saydamlığı her kare %0-1 arası
        flicker = Stretch(cgo.transform, "Flicker").gameObject.AddComponent<Image>();
        flicker.color = new Color(0, 0, 0, 0);
        flicker.raycastTarget = false;

        BuildGlitch();
        TvFeel.Create(transform);
    }

    // Bozulma katmanı CRT kapalıyken de çalışır (kendi tuvali)
    private void BuildGlitch()
    {
        var gcanvas = new GameObject("GlitchOverlay").AddComponent<Canvas>();
        gcanvas.transform.SetParent(transform, false);
        gcanvas.renderMode = RenderMode.ScreenSpaceOverlay;
        gcanvas.sortingOrder = 999;
        tearRoot = Stretch(gcanvas.transform, "Tears");

        hurtTint = Stretch(tearRoot, "HurtTint").gameObject.AddComponent<Image>();
        hurtTint.color = new Color(1f, 0f, 0.1f, 0f);
        hurtTint.raycastTarget = false;

        // Parazit dokusu: renkli kumlanma, piksel piksel
        var noise = new Texture2D(64, 8, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Repeat };
        var px = new Color[64 * 8];
        for (int i = 0; i < px.Length; i++)
        {
            float r = Random.value;
            px[i] = r < 0.33f ? new Color(1f, 0.2f, 0.3f, Random.Range(0.3f, 0.9f))
                  : r < 0.66f ? new Color(0.2f, 0.9f, 1f, Random.Range(0.3f, 0.9f))
                  : new Color(1f, 1f, 1f, Random.Range(0f, 0.7f));
        }
        noise.SetPixels(px);
        noise.Apply();
        // TV'li mod için aynı parazitin gri hâli
        tearNoiseColor = noise;
        tearNoiseGrey = new Texture2D(64, 8, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Repeat };
        for (int i = 0; i < px.Length; i++) { float g = px[i].grayscale * 0.8f + 0.2f; px[i] = new Color(g, g, g, px[i].a); }
        tearNoiseGrey.SetPixels(px);
        tearNoiseGrey.Apply();
        for (int i = 0; i < tears.Length; i++)
        {
            var rt = new GameObject("Tear" + i, typeof(RectTransform)).GetComponent<RectTransform>();
            rt.SetParent(tearRoot, false);
            rt.anchorMin = new Vector2(0f, 0f);
            rt.anchorMax = new Vector2(1f, 0f);
            rt.pivot = new Vector2(0.5f, 0.5f);
            tears[i] = rt.gameObject.AddComponent<RawImage>();
            tears[i].texture = noise;
            tears[i].raycastTarget = false;
            tears[i].enabled = false;
        }
    }

    private void UpdateGlitch()
    {
        if (glitchTimer <= 0f) return;
        glitchTimer -= Time.unscaledDeltaTime; // hitstop sırasında da oynasın
        float k = Mathf.Clamp01(glitchTimer / Mathf.Max(glitchTime, 0.001f)) * glitchStrength;
        bool on = glitchTimer > 0f;

        if (ca != null) ca.intensity.value = Mathf.Lerp(BaseCa, 1f, k);
        if (lens != null) lens.intensity.value = BaseLens + (on ? Random.Range(-0.12f, 0.12f) * k : 0f);
        // TV'li modda kırmızı yerine gri karıncalanma (TvFeel); renkli yırtıklar da gri
        hurtTint.color = new Color(1f, 0f, 0.1f, TvFeel.Active ? 0f : 0.16f * k);

        // Yırtık satırlar: her 0,03 sn'de yeni yer, boy ve kayma
        tearTimer -= Time.unscaledDeltaTime;
        if (tearTimer <= 0f || !on)
        {
            tearTimer = 0.03f;
            float h = Screen.height;
            int count = on ? Mathf.CeilToInt(tears.Length * k) : 0;
            for (int i = 0; i < tears.Length; i++)
            {
                bool show = i < count;
                tears[i].enabled = show;
                if (!show) continue;
                var rt = tears[i].rectTransform;
                float bandH = Random.Range(2f, 14f) * h / 360f;
                rt.sizeDelta = new Vector2(0f, bandH);
                rt.anchoredPosition = new Vector2(Random.Range(-40f, 40f) * k, Random.Range(0f, h));
                tears[i].texture = TvFeel.Active ? tearNoiseGrey : tearNoiseColor;
                tears[i].uvRect = new Rect(Random.value, Random.value, Screen.width / 6f / 64f, 1f);
                tears[i].color = TvFeel.Active ? new Color(0.75f, 0.75f, 0.78f, Random.Range(0.2f, 0.45f) * k) : new Color(1f, 1f, 1f, Random.Range(0.25f, 0.6f) * k);
            }
        }
        if (!on)
        {
            if (ca != null) ca.intensity.value = BaseCa;
            if (lens != null) lens.intensity.value = BaseLens;
            hurtTint.color = new Color(1f, 0f, 0.1f, 0f);
        }
    }

    // 0.69: CRT ekran bombesi (kullanıcının örneği): bütün görüntü, arayüz dahil, dışa bombeli; bombenin dışı siyah,
    // köşeler yuvarlak. İki mod: 0 TV'siz (ekran neredeyse kenara kadar), 1 TV'li (ekranın çevresinde plastik kasa). F8 ile değişir.
    public static int Style { get; private set; }
    const float CurveLens = 0.3f;              // bombe gücü
    private Vector4 distParams1, distParams2;   // URP'nin kendi hesabının kopyası (fare düzeltmesi ve maske için)
    private Vignette vignette;
    private RawImage bezel;
    private int maskW, maskH, maskStyle = -1;
    private float canvasScan;
    static readonly bool CurveUi = false;

    // 0.69: TV'li mod (kullanıcı seçimi: arayüz kasanın alt panelinde). Ekran ağzı (0-1, sol-alt-sağ-üst):
    static readonly Rect TvOpening = new Rect(0.03f, 0.17f, 0.94f, 0.795f);
    static readonly Rect TvPanel = new Rect(0.03f, 0.02f, 0.94f, 0.13f);   // arayüzün oturduğu koyu şerit
    // Görünen alan (0-1). TV'sizde bütün ekran. Kamera takibi oyuncuyu bunun ortasında tutar.
    public static Rect Opening => Style == 1 ? TvOpening : new Rect(0f, 0f, 1f, 1f);
    // Arayüzün sığdığı alan: TV'de ekran ağzı, TV'sizde bombenin köşelerde kestiği yerin içi
    private static Rect bareUiRect = new Rect(0f, 0f, 1f, 1f);
    private static Rect tvUiRect = TvOpening;
    public static Rect UiRect => Style == 1 ? tvUiRect : bareUiRect;

    // Bir dikdörtgenin içinde, bombenin görüntü dışına düşürdüğü yerleri (kavisli kenar, köşeler) dışarıda bırakan en büyük
    // dikdörtgen: önce kenar ortalarından pay, sonra dört köşe de görüntünün içine girene kadar ikisi birlikte büyür.
    // Kullanıcı (21 Aralık): üst şerit ekranın tepesinde, kendi boyunda kalsın; köşedeki yazılar (kalp, ARCADE) yalnızca
    // yanlardan içeri alınır. Şeridin yazı satırında (tepeden ~%5 aşağı) ve alttaki satırda görüntünün başladığı yer + pay.
    private Rect SideInset(Rect area, float pad)
    {
        bool Inside(Vector2 q)
        {
            Vector2 src = DistortUV(q);
            return src.x >= 0f && src.x <= 1f && src.y >= 0f && src.y <= 1f;
        }
        float row = area.height * 0.06f;
        float mx = 0f;
        for (int i = 0; i < 250; i++)
        {
            if (Inside(new Vector2(area.xMin + mx, area.yMax - row)) && Inside(new Vector2(area.xMax - mx, area.yMax - row)) &&
                Inside(new Vector2(area.xMin + mx, area.yMin + row)) && Inside(new Vector2(area.xMax - mx, area.yMin + row))) break;
            mx += 0.002f;
        }
        mx += pad;
        return Rect.MinMaxRect(area.xMin + mx, area.yMin, area.xMax - mx, area.yMax);
    }

    private Rect FitUiRect(Rect area, float pad)
    {
        bool Inside(Vector2 q)
        {
            Vector2 s = DistortUV(q);
            return s.x >= 0f && s.x <= 1f && s.y >= 0f && s.y <= 1f;
        }
        float mx = 0f, my = 0f;
        for (int i = 0; i < 200 && !(Inside(new Vector2(area.xMin + mx, area.center.y)) && Inside(new Vector2(area.xMax - mx, area.center.y))); i++) mx += 0.002f;
        for (int i = 0; i < 200 && !(Inside(new Vector2(area.center.x, area.yMin + my)) && Inside(new Vector2(area.center.x, area.yMax - my))); i++) my += 0.002f;
        for (int i = 0; i < 200; i++)
        {
            if (Inside(new Vector2(area.xMin + mx, area.yMin + my)) && Inside(new Vector2(area.xMax - mx, area.yMin + my)) &&
                Inside(new Vector2(area.xMin + mx, area.yMax - my)) && Inside(new Vector2(area.xMax - mx, area.yMax - my))) break;
            mx += 0.002f; my += 0.002f * Screen.width / Mathf.Max(1f, Screen.height); // köşede iki yönde eşit piksel
        }
        mx += pad; my += pad * Screen.width / Mathf.Max(1f, Screen.height);
        return Rect.MinMaxRect(area.xMin + mx, area.yMin + my, area.xMax - mx, area.yMax - my);
    }
    // 0.69: TV'siz modda gerçek tüp bombesi (kullanıcının örneği): kenarlar kavisli, dışı siyah; görüntü merkezde neredeyse aynı boy
    // Görev O: kullanıcının örneği gibi: görüntü neredeyse tam ekran, kavis hafif, siyah yalnızca ince kenar (0,45/0,93 çok güçlüydü)
    const float BareLens = 0.3f, BareScale = 0.98f;
    // En-boy düzeltmesi: URP uzaklığı 0-1 ekran koordinatında ölçer; 16:9'da yanlar üst-alttan iki kat kavisli çıkıyordu.
    // Yatay çarpan küçültülünce üst-alt ve yan kavisleri yaklaşık eşitlenir (hesap: Görev O notu).
    const float AxisX = 0.88f;

    private void SetStyle(int style)
    {
        Style = style;
        BaseLens = style == 1 ? CurveLens : BareLens;
        Rect o = Opening;
        if (lens != null && style == 0)
        {
            lens.intensity.value = BareLens;
            lens.center.value = new Vector2(0.5f, 0.5f);
            lens.scale.value = BareScale;
            lens.xMultiplier.value = AxisX;
            lens.yMultiplier.value = 1f;
            CalcDistortion();
            bareUiRect = SideInset(new Rect(0f, 0f, 1f, 1f), 0.01f);
        }
        if (lens != null && style == 1)
        {
            lens.intensity.value = CurveLens;
            lens.xMultiplier.value = AxisX;
            lens.yMultiplier.value = 1f;
            // Bombe merkezi ekran ağzının ortası (URP: merkez = 0,5 + (değer*2 - 1))
            lens.center.value = new Vector2(0.5f, 0.5f + (o.center.y - 0.5f) * 0.5f);
            // Ağzın kenar ortaları görüntünün kenarını geçmesin (siyah bant yok), köşeler yuvarlak kesilir
            float lo = 0.3f, hi = 3f;
            for (int i = 0; i < 24; i++)
            {
                lens.scale.value = (lo + hi) * 0.5f;
                CalcDistortion();
                bool outside = false;
                foreach (var q in new[] { new Vector2(o.xMin, o.center.y), new Vector2(o.xMax, o.center.y), new Vector2(o.center.x, o.yMin), new Vector2(o.center.x, o.yMax) })
                {
                    Vector2 src = DistortUV(q);
                    if (src.x < 0f || src.x > 1f || src.y < 0f || src.y > 1f) outside = true;
                }
                if (outside) lo = lens.scale.value; else hi = lens.scale.value;
            }
            lens.scale.value = hi;
            CalcDistortion();
            // Görev O: "ARCADE" sağ üst köşede kesiliyordu: arayüz ağzın kavisli köşelerinin de içine sığar
            tvUiRect = SideInset(TvOpening, 0.012f);
        }
        if (vignette != null)
        {
            // Önceki deneme "karanlık mod" gibiydi: kenar kararması hafif kalsın, bombe maskesi işi görür
            vignette.intensity.value = 0f; // kullanıcı: karartma yok
            vignette.rounded.value = false;
            vignette.smoothness.value = 0.5f;
            vignette.center.value = o.center;
        }
        CalcDistortion();
        RebuildMask();
        LayoutUi();
    }

    // URP UberPostProcessPass.CalcLensDistortionParams ile aynı
    private void CalcDistortion()
    {
        float inten = lens.intensity.value, scale = lens.scale.value;
        float amount = 1.6f * Mathf.Max(Mathf.Abs(inten * 100f), 1f);
        float theta = Mathf.Deg2Rad * Mathf.Min(160f, amount);
        float sigma = 2f * Mathf.Tan(theta * 0.5f);
        Vector2 center = lens.center.value * 2f - Vector2.one;
        distParams1 = new Vector4(center.x, center.y, Mathf.Max(lens.xMultiplier.value, 1e-4f), Mathf.Max(lens.yMultiplier.value, 1e-4f));
        distParams2 = new Vector4(inten >= 0f ? theta : 1f / theta, sigma, 1f / scale, inten * 100f);
    }

    // Ekrandaki noktanın (0-1) görüntüde hangi noktadan geldiği (UberPost.shader DistortUV)
    private Vector2 DistortUV(Vector2 uv)
    {
        uv = (uv - new Vector2(0.5f, 0.5f)) * distParams2.z + new Vector2(0.5f, 0.5f);
        Vector2 ruv = Vector2.Scale(new Vector2(distParams1.z, distParams1.w), uv - new Vector2(0.5f, 0.5f) - new Vector2(distParams1.x, distParams1.y));
        float ru = ruv.magnitude;
        if (distParams2.w > 0f)
        {
            float wu = ru * distParams2.x;
            ru = Mathf.Tan(wu) / (ru * distParams2.y + 1e-5f);
        }
        else ru = 1f / Mathf.Max(ru, 1e-5f) * distParams2.x * Mathf.Atan(ru * distParams2.y);
        return uv + ruv * (ru - 1f);
    }

    // Fare: imlecin altında görünen şeye nişan alınsın diye ekran noktası bombe öncesi noktaya çevrilir
    public static Vector2 CorrectScreenPoint(Vector2 screen)
    {
        var c = Instance;
        if (c == null || c.lens == null) return screen;
        Vector2 uv = c.DistortUV(new Vector2(screen.x / Screen.width, screen.y / Screen.height));
        return new Vector2(uv.x * Screen.width, uv.y * Screen.height);
    }

    // Bombe maskesi. TV'siz: görüntü dışı siyah (yalnızca köşeler). TV'li: ağzın dışı antrasit plastik kasa
    // (kullanıcı seçimi: taslak B'ye benzer; docs/mockups/M/tv_kasasi.png), altta arayüz paneli; siyah yok.
    private void RebuildMask()
    {
        if (bezel == null) return;
        int h = Style == 1 ? 360 : 270; // TV'de arayüz pikseliyle bire bir (kasa ayrıntıları keskin)
        int w = Mathf.Max(1, Mathf.RoundToInt(h * (float)Screen.width / Mathf.Max(1, Screen.height)));
        if (w == maskW && h == maskH && maskStyle == Style && bezel.texture != null) return;
        maskW = w; maskH = h; maskStyle = Style;
        Rect o = Opening;
        var tex = new Texture2D(w, h, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = Style == 1 ? FilterMode.Point : FilterMode.Bilinear };
        var px = new Color32[w * h];
        var depth = new float[w * h]; // ekran ağzına uzaklık (içeride pozitif)
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                Vector2 uv = new Vector2((x + 0.5f) / w, (y + 0.5f) / h);
                Vector2 src = DistortUV(uv);
                float inImg = Mathf.Min(Mathf.Min(src.x, 1f - src.x) * w, Mathf.Min(src.y, 1f - src.y) * h);
                float inOpen = Mathf.Min(Mathf.Min(uv.x - o.xMin, o.xMax - uv.x) * w, Mathf.Min(uv.y - o.yMin, o.yMax - uv.y) * h);
                float inside = Mathf.Min(inImg, inOpen);
                depth[y * w + x] = inside;
                if (inside > 0f)
                {
                    // Camın kasaya gömülme gölgesi: üst ve solda biraz daha koyu
                    float k = Style == 1 ? 4f : 3f;
                    float a = Mathf.Clamp01(1f - inside / k);
                    px[y * w + x] = new Color(0f, 0f, 0f, a * a * (Style == 1 ? 0.7f : 0.5f));
                }
                else px[y * w + x] = Style == 1 ? new Color32(34, 36, 44, 255) : new Color32(0, 0, 0, 255);
            }
        if (Style == 1 && !ApplyBezelArt(px, w, h)) DrawTvBody(px, depth, w, h);
        tex.SetPixels32(px);
        tex.Apply();
        if (bezel.texture != null) Destroy(bezel.texture);
        bezel.texture = tex;
    }

    // 0.69: kullanıcının seçtiği B1 kasası (Tools/aseprite/crt_bezel_b1.py, Assets/Resources/CrtBezelB1.png, 640x360).
    // Dokunun saydam yeri ekran ağzı; ağzın kenarında camın gömülme gölgesi. Doku yoksa kodla çizilen kasa kullanılır.
    private static bool ApplyBezelArt(Color32[] px, int w, int h)
    {
        var art = Resources.Load<Texture2D>("CrtBezelB1");
        if (art == null || !art.isReadable) return false;
        var src = art.GetPixels32();
        int aw = art.width, ah = art.height;
        var dist = new float[w * h];
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                var c = src[Mathf.Min(ah - 1, y * ah / h) * aw + Mathf.Min(aw - 1, x * aw / w)];
                int i = y * w + x;
                if (c.a > 127) { px[i] = c; dist[i] = 0f; }
                else dist[i] = 99f;
            }
        // Ağız kenarına uzaklık (iki geçişli yaklaşık mesafe), gölge için
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                int i = y * w + x;
                if (x > 0) dist[i] = Mathf.Min(dist[i], dist[i - 1] + 1f);
                if (y > 0) dist[i] = Mathf.Min(dist[i], dist[i - w] + 1f);
            }
        for (int y = h - 1; y >= 0; y--)
            for (int x = w - 1; x >= 0; x--)
            {
                int i = y * w + x;
                if (x < w - 1) dist[i] = Mathf.Min(dist[i], dist[i + 1] + 1f);
                if (y < h - 1) dist[i] = Mathf.Min(dist[i], dist[i + w] + 1f);
            }
        for (int i = 0; i < px.Length; i++)
        {
            if (dist[i] <= 0f) continue;
            float a = Mathf.Clamp01(1f - (dist[i] - 1f) / 5f);
            px[i] = new Color(0f, 0f, 0f, a * a * 0.7f);
        }
        return true;
    }

    // Antrasit kasa ayrıntıları (koordinatlar sol üstten, arayüz pikseli). Yalnızca kasa piksellerine çizer.
    private static void DrawTvBody(Color32[] px, float[] depth, int w, int h)
    {
        Color32 hi = new(54, 58, 70, 255), mid = new(43, 46, 56, 255), lo = new(23, 25, 32, 255), groove = new(17, 18, 24, 255);
        Color32 panelBg = new(15, 16, 22, 255), rimDark = new(14, 15, 21, 255), rimMid = new(26, 28, 36, 255), rimOuter = new(20, 22, 29, 255);
        void Put(int x, int y, Color32 c)
        {
            if (x < 0 || x >= w || y < 0 || y >= h) return;
            int i = (h - 1 - y) * w + x;
            if (depth[i] > 0f) return; // ekranın içine çizme
            px[i] = c;
        }
        void Box(int x0, int y0, int bw, int bh, Color32 c) { for (int y = y0; y < y0 + bh; y++) for (int x = x0; x < x0 + bw; x++) Put(x, y, c); }
        void Bevel(int x0, int y0, int bw, int bh, Color32 top, Color32 bottom)
        {
            Box(x0, y0, bw, 1, top); Box(x0, y0, 1, bh, top);
            Box(x0, y0 + bh - 1, bw, 1, bottom); Box(x0 + bw - 1, y0, 1, bh, bottom);
        }
        void Screw(int cx, int cy)
        {
            Box(cx - 3, cy - 2, 7, 5, new Color32(16, 17, 23, 255)); Box(cx - 2, cy - 3, 5, 7, new Color32(16, 17, 23, 255));
            Box(cx - 2, cy - 2, 5, 5, new Color32(70, 74, 88, 255));
            Put(cx - 1, cy - 1, new Color32(118, 124, 142, 255));
            Box(cx - 1, cy, 3, 1, new Color32(26, 28, 36, 255)); Box(cx, cy - 1, 1, 3, new Color32(26, 28, 36, 255));
        }

        // Dış pahlı kenar ve kalıp dikişi
        Box(0, 0, w, 2, hi); Box(0, 0, 2, h, mid); Box(0, h - 2, w, 2, lo); Box(w - 2, 0, 2, h, lo);
        Bevel(3, 3, w - 6, h - 6, groove, groove);
        Bevel(4, 4, w - 8, h - 8, mid, lo);

        // Ekran ağzının çevresinde kademeli gömme yuvası (ışık sol üstten)
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                int i = (h - 1 - y) * w + x;
                float d = depth[i];
                if (d > 0f || d < -4.5f) continue;
                px[i] = d > -1.5f ? rimDark : d > -2.5f ? rimMid : d > -3.5f ? rimOuter : groove;
            }

        // Üstte ve yanlarda havalandırma olukları
        int cx0 = w / 2;
        for (int x = cx0 - 210; x < cx0 - 80; x += 8) { Box(x, 2, 5, 2, groove); Box(x, 4, 5, 1, hi); }
        for (int x = cx0 + 80; x < cx0 + 210; x += 8) { Box(x, 2, 5, 2, groove); Box(x, 4, 5, 1, hi); }
        for (int y = 60; y < 140; y += 6)
        {
            Box(6, y, 7, 2, groove); Box(6, y + 2, 7, 1, mid);
            Box(w - 13, y, 7, 2, groove); Box(w - 13, y + 2, 7, 1, mid);
        }

        // Ekran ile alt panel arasındaki gövde birleşim oluğu
        int panelTop = Mathf.RoundToInt((1f - TvPanel.yMax) * h), panelBottom = Mathf.RoundToInt((1f - TvPanel.yMin) * h);
        int px0 = Mathf.RoundToInt(TvPanel.xMin * w), px1 = Mathf.RoundToInt(TvPanel.xMax * w);
        int openBottom = Mathf.RoundToInt((1f - TvOpening.yMin) * h);
        int seam = (openBottom + panelTop) / 2;
        Box(5, seam, w - 10, 1, groove); Box(5, seam + 1, w - 10, 1, hi);

        // Köşe vidaları
        Screw(9, 8); Screw(w - 10, 8); Screw(9, h - 12); Screw(w - 10, h - 12);

        // Alt panel: gömülü koyu yuva, üstünde ince gölge
        Box(px0 - 2, panelTop - 2, px1 - px0 + 4, panelBottom - panelTop + 4, groove);
        Bevel(px0 - 1, panelTop - 1, px1 - px0 + 2, panelBottom - panelTop + 2, lo, hi);
        Box(px0, panelTop, px1 - px0, panelBottom - panelTop, panelBg);
        Box(px0, panelTop, px1 - px0, 2, new Color32(10, 11, 16, 255));

        // Sağ altta güç düğmesi ve yeşil güç ışığı (panelin sağında, kasada)
        int lx = w - 14, ly = panelTop + 4;
        Box(lx, ly, 9, 10, groove); Box(lx + 1, ly + 1, 7, 8, mid); Box(lx + 2, ly + 2, 5, 1, hi);
        Box(lx + 1, ly + 14, 7, 7, new Color32(16, 30, 22, 255)); Box(lx + 2, ly + 15, 5, 5, new Color32(42, 130, 70, 255));
        Box(lx + 3, ly + 16, 3, 3, new Color32(92, 224, 122, 255)); Put(lx + 3, ly + 16, new Color32(200, 255, 214, 255));
    }

    // ---- 0.69: TV'li modda arayüz yerleşimi ----
    // Tuvallerin bütün çocukları ekran ağzına sığan "TvInset" kabına alınır; kayıtlı parçalar (can, atılma, cüzdan, kartlar)
    // kasanın alt paneline ("TvPanel") taşınır. TV'siz moda dönünce hepsi eski yerine döner.
    private class PanelItem
    {
        public RectTransform rt, parent;
        public Vector2 aMin, aMax, pivot, pos, tvAnchor, tvPos;
        public int sibling;
        public bool moved;
    }
    private static readonly System.Collections.Generic.List<PanelItem> panelItems = new();

    // Arayüz kurulurken çağrılır: tvAnchor panel içindeki tutma noktası (0-1), tvPos oradan uzaklık (arayüz pikseli)
    public static void RegisterPanelItem(RectTransform rt, Vector2 tvAnchor, Vector2 tvPos)
    {
        if (rt == null) return;
        panelItems.RemoveAll(p => p.rt == null || p.rt == rt);
        panelItems.Add(new PanelItem { rt = rt, tvAnchor = tvAnchor, tvPos = tvPos });
        if (Instance != null) Instance.canvasScan = 0f; // hemen yerleşsin
    }

    private void LayoutUi(bool force = true)
    {
        bool tv = Style == 1;
        panelItems.RemoveAll(p => p.rt == null);
        // 0.69: TV'li modda normal arayüzün can, atılma, cüzdan ve kart parçaları gizlenir; yerine kasanın paneli (TvPanelHud)
        foreach (var p in panelItems)
        {
            if (!p.rt.TryGetComponent(out CanvasGroup g)) g = p.rt.gameObject.AddComponent<CanvasGroup>();
            g.alpha = tv ? 0f : 1f;
            g.blocksRaycasts = !tv;
        }
        foreach (var cv in FindObjectsByType<Canvas>(FindObjectsInactive.Include))
        {
            if (!cv.isRootCanvas || cv.renderMode == RenderMode.WorldSpace || cv.transform.IsChildOf(transform)) continue;
            var root = (RectTransform)cv.transform;
            // İki modda da arayüz görünen alana sığar
            var inset = root.Find("TvInset") as RectTransform;
            if (inset == null)
            {
                inset = Stretch(root, "TvInset");
                inset.SetAsFirstSibling();
            }
            Rect ur = UiRect;
            inset.anchorMin = ur.min;
            inset.anchorMax = ur.max;
            for (int i = root.childCount - 1; i >= 0; i--)
            {
                var ch = root.GetChild(i);
                if (ch == inset || ch.name == "TvPanel") continue;
                ch.SetParent(inset, false);
                ch.SetAsFirstSibling();
            }
            // Panel yalnızca arena ya da Hub arayüzünün tuvalinde
            var panel = root.Find("TvPanel") as RectTransform;
            bool owner = root.GetComponentInChildren<ArenaHud>(true) != null || root.GetComponentInChildren<HubHud>(true) != null;
            if (!tv || !owner)
            {
                if (panel != null) Destroy(panel.gameObject);
                continue;
            }
            if (panel != null) { FitPanelContent(panel); continue; }
            panel = Stretch(root, "TvPanel");
            panel.anchorMin = TvPanel.min;
            panel.anchorMax = TvPanel.max;
            // Kasa katmanı (CRT tuvali, sıra 1000) bütün arayüzün üstünde: panel kendi sırasıyla onun da üstüne çıkar
            var pc = panel.gameObject.AddComponent<Canvas>();
            pc.overrideSorting = true;
            pc.sortingOrder = 1001;
            panel.gameObject.AddComponent<GraphicRaycaster>();
            // Panel çizimi 602x47 arayüz pikseline göre: tuvalin ölçeğine uyması için sabit boyutlu iç kap
            var content = Ui.Rect(panel, "Content", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(602f, 47f));
            content.gameObject.AddComponent<TvPanelHud>().Build(root.GetComponentInChildren<ArenaHud>(true) != null);
            FitPanelContent(panel);
        }
    }

    // Ekran 16:9 değilse panel kasadaki yuvadan taşıyordu: iç kap yuvaya sığacak kadar ölçeklenir
    private static void FitPanelContent(RectTransform panel)
    {
        var content = panel.Find("Content") as RectTransform;
        if (content == null) return;
        Vector2 size = panel.rect.size;
        if (size.x <= 0f || size.y <= 0f) return;
        float k = Mathf.Min(size.x / 602f, size.y / 47f);
        content.localScale = new Vector3(k, k, 1f);
    }

    // Arayüz de bombelensin: kaplama tuvaller kameraya bağlanır (son işlem yalnızca kameranın çizdiğine uygulanır).
    // Sıra korunur; dünyanın üstünde kalsın diye sıra numarasına 20000 eklenir.
    private void AttachCanvases()
    {
        // 0.69: kapalı: kameraya bağlanan arayüzde yazılar bozuldu (üstteki cüzdan okunmuyordu). Arayüz düz kalır.
        if (!CurveUi) return;
        var cam = Camera.main;
        if (cam == null) return;
        foreach (var cv in FindObjectsByType<Canvas>(FindObjectsInactive.Exclude))
        {
            if (!cv.isRootCanvas || cv.renderMode != RenderMode.ScreenSpaceOverlay) continue;
            if (cv.transform.IsChildOf(transform)) continue; // CRT'nin kendi katmanları düz kalır
            int order = cv.sortingOrder;
            cv.renderMode = RenderMode.ScreenSpaceCamera;
            cv.worldCamera = cam;
            cv.planeDistance = 1f;
            cv.sortingOrder = Mathf.Clamp(order + 20000, -32768, 32767);
        }
    }

    // Duraklatma menüsü ve F8: modu değiştirir ve hatırlar
    public static void ToggleStyle()
    {
        if (Instance == null) return;
        Instance.SetStyle((Style + 1) % 2);
        PlayerPrefs.SetInt("crt_style", Style);
    }

    private void Update()
    {
        if (UnityEngine.InputSystem.Keyboard.current != null && UnityEngine.InputSystem.Keyboard.current.f8Key.wasPressedThisFrame)
        {
            ToggleStyle();
        }
        canvasScan -= Time.unscaledDeltaTime;
        if (canvasScan <= 0f)
        {
            canvasScan = 0.25f;
            AttachCanvases();
            RebuildMask(); // çözünürlük değiştiyse
            LayoutUi(false); // sonradan kurulan arayüz parçaları da yerine
        }
        UpdateGlitch();
        if (!canvas.enabled) return;
        // Her tarama çizgisi 2 ekran pikseli koyu, 2 pikseli açık (1080p'de 270 çizgi: arena pikseli başına bir)
        scanlines.uvRect = new Rect(0, 0, 1, Screen.height / 4f);
        scanlines.enabled = Style == 0; // kullanıcı: TV'li modda normal moddaki siyah çizgiler olmasın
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
                shade = 0f; // 0.69: kullanıcı: karartma yok (0,6 → 0)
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
