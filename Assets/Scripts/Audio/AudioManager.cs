using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.SceneManagement;

// Efekt ve müzik çalar. Her sahnede bir tane durur, ilk gelen kalır ve sahneler arasında taşınır.
// Ses seviyesi duraklatma menüsünden ayarlanır ve PlayerPrefs'te saklanır.
public class AudioManager : MonoBehaviour
{
    // 0.72: müzik ve efekt ayrı ayarlanır. Ayarlanmamışsa eski tek ses ayarından başlar.
    const string OldVolumeKey = "dorttup_volume", MusicKey = "dorttup_music", EffectsKey = "dorttup_effects";
    public static float MusicVolume => PlayerPrefs.GetFloat(MusicKey, PlayerPrefs.GetFloat(OldVolumeKey, 0.8f));
    public static float EffectsVolume => PlayerPrefs.GetFloat(EffectsKey, PlayerPrefs.GetFloat(OldVolumeKey, 0.8f));

    [SerializeField] private SoundLibrary library;

    public static AudioManager Instance { get; private set; }
    public SoundLibrary Library => library;

    private AudioSource sfx;
    private AudioSource lowSfx; // aynı sesin kalın hâli (örn. büyük orb toplama)
    private AudioSource music, intro; // giriş bir kez çalar, bitince müzik döner

    private void Awake()
    {
        if (Instance != null)
        {
            Destroy(gameObject);
            return;
        }
        Instance = this;
        DontDestroyOnLoad(gameObject);

        sfx = gameObject.AddComponent<AudioSource>();
        lowSfx = gameObject.AddComponent<AudioSource>();
        lowSfx.pitch = 0.7f;
        music = gameObject.AddComponent<AudioSource>();
        music.loop = true;
        intro = gameObject.AddComponent<AudioSource>();
        AudioListener.volume = 1f;
        ApplyVolumes();

        SceneManager.activeSceneChanged += OnSceneChanged;
        PlayMusicFor(SceneManager.GetActiveScene().name);
    }

    private void OnDestroy()
    {
        if (Instance != this) return;
        Instance = null;
        SceneManager.activeSceneChanged -= OnSceneChanged; // yok olduktan sonra çağrılmasın
    }

    private void OnSceneChanged(Scene _, Scene scene) => PlayMusicFor(scene.name);

    // Aynı ses çok kısa arayla yeniden çalınmaz: bir anda on düşman ölünce sesler üst üste binip patlamasın
    const float Gap = 0.04f;
    private readonly System.Collections.Generic.Dictionary<AudioClip, float> lastPlayed = new();
    private bool Ready(AudioClip clip)
    {
        if (clip == null) return false;
        float now = Time.unscaledTime;
        if (lastPlayed.TryGetValue(clip, out float last) && now - last < Gap) return false;
        lastPlayed[clip] = now;
        return true;
    }

    public void PlaySfx(AudioClip clip, float volume = 1f)
    {
        if (Ready(clip)) sfx.PlayOneShot(clip, volume);
    }

    // Her seferinde biraz farklı perde (isabet ve atış sesleri tekdüze olmasın)
    private AudioSource[] varied;
    private int variedNext;
    public void PlaySfxVaried(AudioClip clip, float volume = 1f, float spread = 0.13f)
    {
        if (!Ready(clip)) return;
        if (varied == null)
        {
            varied = new AudioSource[10];
            for (int i = 0; i < varied.Length; i++) varied[i] = gameObject.AddComponent<AudioSource>();
            ApplyVolumes();
        }
        var src = varied[variedNext];
        variedNext = (variedNext + 1) % varied.Length;
        src.pitch = Random.Range(1f - spread, 1f + spread);
        src.PlayOneShot(clip, volume);
    }

    public void PlaySfxLow(AudioClip clip, float volume = 1f)
    {
        if (Ready(clip)) lowSfx.PlayOneShot(clip, volume);
    }

    private void PlayMusicFor(string sceneName)
    {
        if (library == null) return;
        if (sceneName == SceneLoader.Boss) FadeMusic(0f); // hangi boss olduğunu BossArena bilir
        else if (sceneName == SceneLoader.Arena) NextArenaMusic(1);
        else PlayMusic(library.homeMusic, HomeLevel);
    }

    // Arena müzikleri dosya adına göre sakinden serte dizilidir, dalga ilerledikçe sertleri çalar (RoundManager.NextMap).
    // Uygun olanların en uzun süredir çalmayanlarından biri seçilir: aynı müzik art arda gelmez
    private readonly List<AudioClip> arenaRest = new List<AudioClip>(); // başta en uzun süredir çalmayan
    public void NextArenaMusic(int wave)
    {
        if (library == null || library.arenaSongs.Length == 0) return;
        if (arenaRest.Count == 0) arenaRest.AddRange(library.arenaSongs.OrderBy(_ => Random.value));
        int from = wave <= 1 ? 0 : wave <= 3 ? 3 : wave <= 5 ? 5 : 3, to = wave <= 1 ? 3 : wave <= 3 ? 6 : 8; // 6. dalgadan sonra beşi birden, uzun turda sıkmasın
        var fit = arenaRest.FindAll(s => { int i = System.Array.IndexOf(library.arenaSongs, s); return i >= from && i < to; });
        if (fit.Count == 0) fit = arenaRest;
        var song = fit[Random.Range(0, (fit.Count + 1) / 2)];
        arenaRest.Remove(song);
        arenaRest.Add(song);
        PlayMusic(song);
    }

    // Müzik efektlerin altında kalır; ev müziği zaten kısık bestelendiği için oranı daha yüksek
    const float MusicLevel = 0.4f, HomeLevel = 0.6f, FadeTime = 0.6f;
    private AudioClip nextClip;      // eskisi kısılınca başlayacak müzik
    private float musicLevel;        // çalan müziğin tam düzeyi
    private float nextLevel;
    private float fade, fadeTarget = 1f;

    // Eskisi kısılır, yenisi baştan başlar. Aynı müzik kısılmadan çalıyorsa kesilmez
    public void PlayMusic(AudioClip clip, float level = MusicLevel)
    {
        if (music.clip == clip && music.isPlaying && nextClip == null && fadeTarget == 1f) return;
        nextClip = clip;
        nextLevel = level;
        fadeTarget = 0f;
    }

    // Uyarı sesi duyulsun: müzik kısa süre geri çekilir
    const float DuckLevel = 0.4f, DuckTime = 0.35f, DuckIn = 0.05f, DuckOut = 0.5f;
    private float duck = 1f, duckUntil;
    public void Duck() => duckUntil = Time.unscaledTime + DuckTime;

    private void ApplyMusicVolume() => music.volume = intro.volume = MusicVolume * musicLevel * fade * duck;

    // Çalan müziği kısar: 0 susturur. Sonraki PlayMusic yeniden açar
    public void FadeMusic(float target)
    {
        nextClip = null;
        fadeTarget = target;
    }

    private void Update()
    {
        float duckTarget = Time.unscaledTime < duckUntil ? DuckLevel : 1f;
        if (fade != fadeTarget || duck != duckTarget)
        {
            fade = Mathf.MoveTowards(fade, fadeTarget, Time.unscaledDeltaTime / FadeTime);
            duck = Mathf.MoveTowards(duck, duckTarget, Time.unscaledDeltaTime / (duckTarget < duck ? DuckIn : DuckOut));
            ApplyMusicVolume();
        }
        if (fade > 0f || nextClip == null) return;
        music.Stop();
        intro.Stop();
        music.clip = nextClip;
        intro.clip = library.IntroOf(nextClip);
        musicLevel = nextLevel;
        nextClip = null;
        if (intro.clip == null) music.Play();
        else // ikisi aynı ses saatine kurulur, aralarında boşluk olmaz
        {
            double at = AudioSettings.dspTime + 0.1;
            intro.PlayScheduled(at);
            music.PlayScheduled(at + intro.clip.samples / (double)intro.clip.frequency);
        }
        fade = 0.2f;
        fadeTarget = 1f;
    }

    public static void SetMusicVolume(float v) => Save(MusicKey, v);
    public static void SetEffectsVolume(float v) => Save(EffectsKey, v);

    private static void Save(string key, float v)
    {
        PlayerPrefs.SetFloat(key, Mathf.Clamp01(v));
        PlayerPrefs.Save();
        if (Instance != null) Instance.ApplyVolumes();
    }

    private void ApplyVolumes()
    {
        float fx = EffectsVolume;
        ApplyMusicVolume();
        sfx.volume = lowSfx.volume = fx;
        if (varied != null) foreach (var s in varied) s.volume = fx;
    }
}

// Kısa yol: Sfx.Play(Sfx.Lib?.hit). Sahnede AudioManager yoksa sessizce geçer.
public static class Sfx
{
    public static SoundLibrary Lib => AudioManager.Instance != null ? AudioManager.Instance.Library : null;

    public static void Play(AudioClip clip, float volume = 1f)
    {
        if (AudioManager.Instance != null) AudioManager.Instance.PlaySfx(clip, volume);
    }

    // Düşmanın saldıracağını haber veren ses; müziği kısa süre kısar
    public static void Warn(float volume)
    {
        if (AudioManager.Instance == null) return;
        AudioManager.Instance.PlaySfx(Lib?.dashWarning, volume);
        AudioManager.Instance.Duck();
    }

    public static void PlayVaried(AudioClip clip, float volume = 1f, float spread = 0.13f)
    {
        if (AudioManager.Instance != null) AudioManager.Instance.PlaySfxVaried(clip, volume, spread);
    }

    // Daha kalın (düşük perdeli) çalar: aynı ses dosyasından tok bir ses
    public static void PlayLow(AudioClip clip, float volume = 1f)
    {
        if (AudioManager.Instance != null) AudioManager.Instance.PlaySfxLow(clip, volume);
    }
}
