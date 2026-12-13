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

    [Header("Müzik")]
    public AudioClip hubMusic;
    public AudioClip arenaMusic;
    public AudioClip bossMusic;
}
