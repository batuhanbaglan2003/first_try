using UnityEngine;

// Bir silahın değerleri (GDD 6.2). Denge ayarı kodu değiştirmeden bu varlıktan yapılır.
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

    [Header("Renk ve mermi (GDD 6.1)")]
    [Tooltip("Renkli silah kendi rengindeki orb'ları mermi olarak harcar. Temel silahta kapalı.")]
    public bool colored;
    public EnemyColor color;
    [Tooltip("1 orb'un kaç atış ettiği")]
    public int shotsPerOrb = 1;

    [Header("Patlama (Bomba Atar)")]
    [Tooltip("0'dan büyükse mermi çarpınca ya da süresi dolunca bu yarıçapta patlar")]
    public float explosionRadius = 0f;
    [Tooltip("Patlayan merminin ömrü (sn)")]
    public float fuseTime = 0.8f;

    // Kartlarda ve hasar sayılarında kullanılan renk (temel silah beyaz)
    public Color DisplayColor => colored ? color.ToColor() : new Color32(0xF2, 0xF2, 0xF2, 0xFF);

    [Header("Görünüm ve ses")]
    [Tooltip("Silah kartındaki ikon. Boşsa yer tutucu çizilir.")]
    public Sprite icon;
    public AudioClip fireSound; // GDD 15: her silahın kendi atış sesi
}
