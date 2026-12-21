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
    private AudioSource music;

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

    public void PlaySfx(AudioClip clip, float volume = 1f)
    {
        if (clip != null) sfx.PlayOneShot(clip, volume);
    }

    // Her seferinde biraz farklı perde (isabet sesleri tekdüze olmasın)
    private AudioSource[] varied;
    private int variedNext;
    public void PlaySfxVaried(AudioClip clip, float volume = 1f)
    {
        if (clip == null) return;
        if (varied == null)
        {
            varied = new AudioSource[4];
            for (int i = 0; i < varied.Length; i++) varied[i] = gameObject.AddComponent<AudioSource>();
            ApplyVolumes();
        }
        var src = varied[variedNext];
        variedNext = (variedNext + 1) % varied.Length;
        src.pitch = Random.Range(0.88f, 1.14f);
        src.PlayOneShot(clip, volume);
    }

    public void PlaySfxLow(AudioClip clip, float volume = 1f)
    {
        if (clip != null) lowSfx.PlayOneShot(clip, volume);
    }

    private void PlayMusicFor(string sceneName)
    {
        if (library == null) return;
        AudioClip clip = sceneName == SceneLoader.Arena ? library.arenaMusic
                       : sceneName == SceneLoader.Boss ? library.bossMusic : library.hubMusic;
        if (music.clip == clip && music.isPlaying) return;
        music.clip = clip;
        if (clip != null) music.Play(); else music.Stop();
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
        music.volume = MusicVolume;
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

    public static void PlayVaried(AudioClip clip, float volume = 1f)
    {
        if (AudioManager.Instance != null) AudioManager.Instance.PlaySfxVaried(clip, volume);
    }

    // Daha kalın (düşük perdeli) çalar: aynı ses dosyasından tok bir ses
    public static void PlayLow(AudioClip clip, float volume = 1f)
    {
        if (AudioManager.Instance != null) AudioManager.Instance.PlaySfxLow(clip, volume);
    }
}
