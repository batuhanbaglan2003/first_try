using UnityEngine;

// Bir silahın değerleri (GDD 6). Denge ayarı kodu değiştirmeden bu varlıktan yapılır.
[CreateAssetMenu(menuName = "Dört Tüp/Silah", fileName = "NewWeapon")]
public class WeaponData : ScriptableObject
{
    public string displayName = "Tek Atış";
    public float damage = 10f;
    [Tooltip("İki atış arası süre (sn)")]
    public float fireInterval = 0.35f;
    public float bulletSpeed = 14f;

    [Header("Atış şekli")]
    [Tooltip("Bir atışta çıkan mermi sayısı")]
    public int projectiles = 1;
    [Tooltip("Mermiler arası açı (derece), yelpaze için")]
    public float spreadAngle = 0f;
    [Tooltip("Her mermiye eklenen ± rastgele sapma (derece)")]
    public float randomSpread = 0f;
    [Tooltip("Bir merminin vurabileceği düşman sayısı")]
    public int maxHits = 1;
    [Tooltip("Mermi boyutu (piksel)")]
    public Vector2 bulletSize = new Vector2(6f, 3f);

    [Header("Görünüm ve ses")]
    [Tooltip("Silah kartındaki ikon. Boşsa yer tutucu çizilir.")]
    public Sprite icon;
    public AudioClip fireSound; // GDD 15: her silahın kendi atış sesi
}
