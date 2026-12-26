using UnityEngine;

// Oyundaki bütün sesler tek yerde (GDD 15). Boş bırakılan ses çalınmaz.
// Silah atış sesleri her silahın kendi WeaponData'sında durur.
[CreateAssetMenu(menuName = "Dört Tüp/Ses kütüphanesi", fileName = "SoundLibrary")]
public class SoundLibrary : ScriptableObject
{
    [Header("Efektler")]
    public AudioClip hit;            // düşmana isabet
    public AudioClip enemyDeath;
    public AudioClip explosion;
    public AudioClip dashWarning;    // Atılan uyarısı
    public AudioClip orbPickup;
    public AudioClip tubeFlow;       // odada orb tüpe akarken
    public AudioClip tubeFull;
    public AudioClip weaponUnlock;
    public AudioClip portalEnter;
    public AudioClip playerHurt;
    public AudioClip playerDeath;
    public AudioClip dash;           // oyuncunun atılması
    public AudioClip exitOpen;       // arenada çıkış kapısı açılınca
    public AudioClip exitEnter;      // çıkış kapısından kaçınca
    public AudioClip uiClick;

    [Header("Ev ve hikâye")]
    public AudioClip step;
    public AudioClip doorOpen, doorClose;
    public AudioClip tapeIn, tapeOut, tapeRewind;
    public AudioClip boxOpen, boxShake, putDown;
    public AudioClip cushion;
    public AudioClip tvOn, tvStatic;
    public AudioClip pullIn;         // televizyona çekilme (HomePull), kareleriyle aynı uzunlukta
    public AudioClip cable;
    public AudioClip piecePlace;     // dış kapıya parça oturunca
    public AudioClip knock;          // dış kapının arkası
    public AudioClip bodyFall, glassTap; // pilot televizyondan çıkarken
    public AudioClip vanIn, vanOut;
    public AudioClip talkPilot, talkKid, talkMother; // harf tıkırtısı
    public AudioClip talkBrawler, talkQueen, talkRacer, talkShroom, talkCore; // boss'ların sesi (BossSpeech)

    [Header("Müzik")]
    public AudioClip homeMusic;
    public AudioClip[] intros;     // Music/Giris: müziğin bir kez çalan girişi, dosya adı müziğinkiyle aynı
    public AudioClip[] arenaSongs; // Assets/Audio/Music/Arena: dosya adındaki numara sakinden serte sıralar
    public AudioClip bossBrawlerMusic;
    public AudioClip bossRacerMusic;
    public AudioClip bossShroomMusic;
    public AudioClip bossQueenMusic;
    public AudioClip bossCoreMusic;

    public AudioClip IntroOf(AudioClip song)
    {
        foreach (var i in intros) if (i != null && song != null && i.name == song.name) return i;
        return null;
    }
}
