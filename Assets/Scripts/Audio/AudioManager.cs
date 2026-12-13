using UnityEngine;
using UnityEngine.SceneManagement;

// Efekt ve müzik çalar. Her sahnede bir tane durur, ilk gelen kalır ve sahneler arasında taşınır.
// Ses seviyesi duraklatma menüsünden ayarlanır ve PlayerPrefs'te saklanır.
public class AudioManager : MonoBehaviour
{
    public const string VolumeKey = "dorttup_volume";

    [SerializeField] private SoundLibrary library;

    public static AudioManager Instance { get; private set; }
    public SoundLibrary Library => library;

    private AudioSource sfx;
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
        music = gameObject.AddComponent<AudioSource>();
        music.loop = true;
        AudioListener.volume = PlayerPrefs.GetFloat(VolumeKey, 0.8f);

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

    private void PlayMusicFor(string sceneName)
    {
        if (library == null) return;
        AudioClip clip = sceneName == SceneLoader.Arena ? library.arenaMusic : library.hubMusic;
        if (music.clip == clip && music.isPlaying) return;
        music.clip = clip;
        if (clip != null) music.Play(); else music.Stop();
    }

    public static void SetVolume(float v)
    {
        AudioListener.volume = v;
        PlayerPrefs.SetFloat(VolumeKey, v);
        PlayerPrefs.Save();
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
}
