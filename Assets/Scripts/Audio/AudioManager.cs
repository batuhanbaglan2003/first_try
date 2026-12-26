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
        var musicBox = new GameObject("Music"); // ayrı nesne: boğuklaştırma efektlere değmesin
        musicBox.transform.SetParent(transform, false);
        music = musicBox.AddComponent<AudioSource>();
        music.loop = true;
        intro = musicBox.AddComponent<AudioSource>();
        muffle = musicBox.AddComponent<AudioLowPassFilter>();
        muffle.cutoffFrequency = OpenHz;
        muffle.enabled = false;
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

    private void OnSceneChanged(Scene _, Scene scene)
    {
        if (tune != null) tune.Stop();
        if (HomePull.Arrived && scene.name == SceneLoader.HomeNight) return; // sessizlikte uyanır, müziği HomeGuide açar
        PlayMusicFor(scene.name);
    }

    // Aynı ses çok kısa arayla yeniden çalınmaz: bir anda on düşman ölünce sesler üst üste binip patlamasın
    const float Gap = 0.04f;
    private readonly System.Collections.Generic.Dictionary<AudioClip, float> lastPlayed = new();
    private bool Ready(AudioClip clip)
    {
        if (clip == null || SceneSkip.On) return false; // sahne ileri sarılırken sessiz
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
        PlayArenaSong(from, to);
    }

    private void PlayArenaSong(int from, int to)
    {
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
    private float fade, fadeTarget = 1f, fadeTime = FadeTime, slowIn;

    // Eskisi kısılır, yenisi baştan başlar. Aynı müzik kısılmadan çalıyorsa kesilmez
    public void PlayMusic(AudioClip clip, float level = MusicLevel)
    {
        if (music.clip == clip && music.isPlaying && nextClip == null && fadeTarget == 1f && music.pitch == 1f) return;
        slowIn = 0f;
        fadeTime = FadeTime;
        nextClip = clip;
        nextLevel = level;
        fadeTarget = 0f;
    }

    // ---- Televizyona çekilme (HomePull)
    const float DyingPitch = 0.38f;
    private AudioSource tune; // sahnenin kendi melodisi: görüntüyle birlikte hızlanır, durur
    private float wind = 1f;

    // Müzik pili biten kasetçalar gibi yavaşlar, kalınlaşır, dalgalanır. k: 0 sağlam, 1 bitmek üzere
    public void WindDown(float k)
    {
        k = Mathf.Clamp01(k);
        music.pitch = Mathf.Lerp(1f, DyingPitch, k * k * (3f - 2f * k)) + 0.05f * k * Mathf.Sin(Time.time * 7f) + 0.03f * k * Mathf.Sin(Time.time * 17f);
        wind = Mathf.Lerp(1f, 0.6f, k);
        ApplyMusicVolume();
    }

    // Müzik kesilir, yerine sahnenin melodisi çalar
    public void PlayTune(AudioClip clip)
    {
        music.Stop();
        fade = fadeTarget = 0f;
        nextClip = null;
        if (clip == null) return;
        if (tune == null) tune = gameObject.AddComponent<AudioSource>();
        tune.clip = clip;
        tune.volume = EffectsVolume;
        tune.pitch = 1f;
        tune.Play();
    }

    // rate: sahnenin hızı (duraklatılınca 0)
    public void TuneRate(float rate)
    {
        if (tune != null) tune.pitch = Mathf.Clamp(rate, 0f, 3f);
    }

    // Ev müziği sessizlikten yavaşça gelir; zaten çalıyorsa dokunmaz
    public void ReturnHomeMusic(float time)
    {
        if (library == null) return;
        PlayMusic(library.homeMusic, HomeLevel);
        if (nextClip != null) slowIn = time;
    }

    // Uyarı sesi duyulsun: müzik kısa süre geri çekilir
    const float DuckLevel = 0.4f, DuckTime = 0.35f, DuckIn = 0.05f, DuckOut = 0.5f;
    private float duck = 1f, duckUntil;
    public void Duck() => duckUntil = Time.unscaledTime + DuckTime;

    // Müzik oyuna tepki verir (GDD 15): dalga arasında kısılır ve yumuşar, Bekçi varken yükselir ve sert müziğe geçer, can azken boğuklaşır
    const float CalmLevel = 0.7f, CalmHz = 2500f, GuardLevel = 1.25f, LowHz = 900f, OpenHz = 22000f, MoodTime = 1.2f;
    const float LowHealth = 0.3f, LowHealthEnd = 0.4f; // sınırda açılıp kapanmasın
    const int HardSongs = 5; // bu sıradan sonraki arena müzikleri serttir
    private AudioLowPassFilter muffle;
    private float mood = 1f, open = 1f; // düzey ve açıklık (0 boğuk, 1 açık)
    private bool lowHealth, guardHere;
    private PlayerHealth player;

    private void UpdateMood()
    {
        var round = RoundManager.Current;
        if (player == null && (round != null || BossArena.Current != null)) player = FindAnyObjectByType<PlayerHealth>();
        lowHealth = player != null && player.HealthRatio < (lowHealth ? LowHealthEnd : LowHealth);
        bool calm = round != null && round.WaveBreak, guard = round != null && round.GuardianHere;
        if (guard && !guardHere && nextClip == null && fadeTarget == 1f && System.Array.IndexOf(library.arenaSongs, music.clip) is >= 0 and < HardSongs)
            PlayArenaSong(HardSongs, library.arenaSongs.Length);
        guardHere = guard;

        float level = calm ? CalmLevel : guard ? GuardLevel : 1f, hz = lowHealth ? LowHz : calm ? CalmHz : OpenHz;
#if UNITY_WEBGL && !UNITY_EDITOR
        if (lowHealth) level *= 0.6f; // tarayıcıda süzgeç çalışmıyor, onun yerine müzik geri çekilir
#endif
        float step = Time.unscaledDeltaTime / MoodTime, openTo = Mathf.InverseLerp(Mathf.Log(LowHz), Mathf.Log(OpenHz), Mathf.Log(hz));
        if (mood != level) { mood = Mathf.MoveTowards(mood, level, step); ApplyMusicVolume(); }
        if (open == openTo) return;
        open = Mathf.MoveTowards(open, openTo, step);
        muffle.enabled = open < 1f;
        muffle.cutoffFrequency = LowHz * Mathf.Pow(OpenHz / LowHz, open); // kulak frekansı oranla duyar
    }

    private void ApplyMusicVolume() => music.volume = intro.volume = MusicVolume * musicLevel * fade * duck * mood * wind;

    // Çalan müziği kısar: 0 susturur. Sonraki PlayMusic yeniden açar
    public void FadeMusic(float target)
    {
        nextClip = null;
        fadeTarget = target;
    }

    private void Update()
    {
        if (library != null) UpdateMood();
        float duckTarget = Time.unscaledTime < duckUntil ? DuckLevel : 1f;
        if (fade != fadeTarget || duck != duckTarget)
        {
            fade = Mathf.MoveTowards(fade, fadeTarget, Time.unscaledDeltaTime / fadeTime);
            duck = Mathf.MoveTowards(duck, duckTarget, Time.unscaledDeltaTime / (duckTarget < duck ? DuckIn : DuckOut));
            ApplyMusicVolume();
        }
        if (fade > 0f || nextClip == null) return;
        music.Stop();
        intro.Stop();
        music.clip = nextClip;
        intro.clip = library.IntroOf(nextClip);
        musicLevel = nextLevel;
        music.pitch = wind = 1f;
        nextClip = null;
        if (intro.clip == null) music.Play();
        else // ikisi aynı ses saatine kurulur, aralarında boşluk olmaz
        {
            double at = AudioSettings.dspTime + 0.1;
            intro.PlayScheduled(at);
            music.PlayScheduled(at + intro.clip.samples / (double)intro.clip.frequency);
        }
        fade = slowIn > 0f ? 0f : 0.2f;
        fadeTime = slowIn > 0f ? slowIn : FadeTime;
        slowIn = 0f;
        fadeTarget = 1f;
        ApplyMusicVolume();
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
