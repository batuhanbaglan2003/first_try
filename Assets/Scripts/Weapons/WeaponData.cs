using UnityEngine;

// Silahın atış biçimi: mermi, sürekli ışın (Lazer), yere bırakılan mayın ya da anında giden ark (Şimşek, GDD 0.42)
public enum WeaponKind { Bullet, Beam, Mine, Arc }

// Silahın isabet ve öldürme imzası (WeaponFx, GDD 0.41-0.42). Sayı olarak kaydedilir: yeni değerler sona eklenir.
public enum WeaponFeel { None, Triple, Shotgun, Flame, Sniper, Laser, Ice, Basic, Rapid, Lightning, Boomerang, Bomb, Mine, Rocket, Charge, Disc, Orb, Sticky }

// Bir silahın değerleri (GDD 6.3). Denge ayarı kodu değiştirmeden bu varlıktan yapılır.
[CreateAssetMenu(menuName = "Dört Tüp/Silah", fileName = "NewWeapon")]
public class WeaponData : ScriptableObject
{
    public string displayName = "Tek Atış";
    [TextArea] public string description = "";
    // İngilizce (GDD 13: oyun dili). Türkçe ad Editor'de anahtar olarak da kullanılır.
    public string displayNameEn = "";
    [TextArea] public string descriptionEn = "";
    public string Name => Loc.En && !string.IsNullOrEmpty(displayNameEn) ? displayNameEn : displayName;
    public string Desc => Loc.En && !string.IsNullOrEmpty(descriptionEn) ? descriptionEn : description;
    public WeaponKind kind = WeaponKind.Bullet;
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
    [Tooltip("Merminin ömrü (sn). 0: varsayılan 1,5 sn")]
    public float lifetime = 0f;
    [Tooltip("Mermi ömrü boyunca büyüyüp söner (Alev)")]
    public bool fadeOut;

    [Header("His (atış ve isabet)")]
    [Tooltip("Her atışta ekran sarsıntısı (0: yok)")]
    public float fireShake = 0f;
    [Tooltip("Oyuncuyu nişanın tersine iten hız (birim/sn, kısa sürede söner)")]
    public float playerRecoil = 0f;
    [Tooltip("Silah çiziminin geri tepme mesafesi (birim)")]
    public float gunKick = 0.15f;
    [Tooltip("Kameranın nişanın tersine itilmesi (birim, hemen geri döner)")]
    public float cameraKick = 0f;
    [Tooltip("Atışta çok kısa donma, sn (0: yok; Sniper)")]
    public float fireFreeze = 0f;
    [Tooltip("Mermi hızına rastgele fark (0,15: ±%15), saçmalar küme halinde gitsin")]
    public float speedJitter = 0f;
    [Tooltip("Düşmanı geri itme çarpanı (1: normal)")]
    public float knockback = 1f;
    [Tooltip("İsabette kısa donma, sn (0: yok)")]
    public float hitStop = 0f;
    [Tooltip("Namlu parlamasının büyüklüğü")]
    public float flashScale = 1f;
    [Tooltip("İsabet ve öldürme efekti (WeaponFx)")]
    public WeaponFeel feel = WeaponFeel.None;

    [Header("Özel etkiler")]
    [Tooltip("Vurduğu düşmanı yavaşlatır: hız çarpanı (0,5 = yarı hız). 1: yok")]
    public float slowFactor = 1f;
    public float slowTime = 0f;
    [Tooltip("İsabetten sonra kaç yakın düşmana sıçrar (Şimşek)")]
    public int chainCount = 0;
    public float chainRange = 4f;
    [Tooltip("Ark menzili, birim (Şimşek). Duvarda durur.")]
    public float arcRange = 10f;
    [Tooltip("0'dan büyükse bu kadar gidip oyuncuya geri döner (Bumerang)")]
    public float returnDistance = 0f;
    [Tooltip("Bumerang: dönüşte gidişte vurduğu düşmana değerse hasar çarpanı (tok vuruş, GDD 0.45)")]
    public float returnHitDamage = 1f;
    [Tooltip("0.69: Bumerang dönüş noktasında bu kadar asılı kalıp döner ve etrafını öğütür (sn, 0: yok)")]
    public float hoverTime = 0f;
    [Tooltip("0.69: yakın mesafe hasar çarpanı (Pompalı). closeRange içinde tam, 2 katı mesafede 1'e iner")]
    public float closeRangeBonus = 1f;
    public float closeRange = 0f;
    [Tooltip("0.69: isabette hedefin en yüksek canının bu oranı kadar ek hasar (Sniper; ileride de öldürücü). Bekçi ve boss'ta dörtte biri")]
    public float maxHealthDamage = 0f;
    [Tooltip("0'dan büyükse en yakın düşmana bu hızla döner, derece/sn (Güdümlü Roket)")]
    public float homingTurn = 0f;
    [Tooltip("Mayın: aynı anda en fazla bu kadar")]
    public int maxMines = 6;
    [Tooltip("Buz Tüfeği: çarptığı yerde bu yarıçapta buz birikintisi (0: yok)")]
    public float icePatchRadius = 0f;
    public float icePatchTime = 3f;
    [Tooltip("Birikintinin üstündeki düşmanın hızı (0,4: %60 yavaş)")]
    public float icePatchSlow = 0.4f;

    [Header("Yeni silahlar (GDD 6.3)")]
    [Tooltip("0'dan büyükse basılı tutunca bu sürede dolar, bırakınca atar (Dolan Top)")]
    public float chargeTime = 0f;
    [Tooltip("Hiç dolmadan bırakılan atışın hasar oranı")]
    public float chargeMinDamage = 0.25f;
    [Tooltip("Duvardan kaç kez seker (Seken Disk)")]
    public int bounces = 0;
    [Tooltip("Her sekişte hasara eklenen oran")]
    public float bounceBonus = 0f;
    [Tooltip("0'dan büyükse giderken bu yarıçaptaki düşmanları çarpar (Elektrik Küresi)")]
    public float zapRange = 0f;
    public float zapInterval = 0.2f;
    public int zapTargets = 3;
    [Tooltip("0'dan büyükse çarptığına yapışır, bu kadar sonra patlar (Yapışkan Bomba)")]
    public float stickTime = 0f;

    [Header("Renk ve mermi (GDD 6.1)")]
    [Tooltip("Renkli silah kendi rengindeki orb'ları mermi olarak harcar. Temel silahta kapalı.")]
    public bool colored;
    public EnemyColor color;
    [Tooltip("1 orb'un kaç atış ettiği")]
    public int shotsPerOrb = 1;
    [Tooltip("0.67: bir atış paketinin kaç orb harcadığı (Bomba, Mayın: 2 orb = 1 atış)")]
    public int orbsPerShot = 1;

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
    [Tooltip("Oyuncunun elindeki silah çizimi, namlu sağa bakar (Weapons.aseprite). Boşsa beyaz kutu.")]
    public Sprite heldSprite;
    [Tooltip("0.67: ateş edince oynayan kareler (Weapons.aseprite fire_/pump_ etiketi). Boşsa sadece geri tepme.")]
    public Sprite[] fireFrames;
    public float fireFrameTime = 0.06f;
    [Tooltip("Dolan Top: silahın penceresi boştan doluya")]
    public Sprite[] chargeFrames;
    public Sprite RestSprite => chargeFrames != null && chargeFrames.Length > 0 ? chargeFrames[0] : heldSprite; // eldeki duruşu
    [Tooltip("Merminin piksel çizimi, sağa bakar. Boşsa beyaz kare bulletSize'a göre uzatılır.")]
    public Sprite bulletSprite;
    [Tooltip("Merminin kare animasyonu (I paketi: Bullet*.aseprite). Boşsa bulletSprite tek kare.")]
    public Sprite[] bulletFrames;
    public float bulletFrameTime = 0.06f;
    [Tooltip("İsabet/patlama kareleri (I paketi: Hit*.aseprite). Boşsa eski parçacık efekti.")]
    public Sprite[] hitFrames;
    public float hitFrameTime = 0.05f;
    public AudioClip fireSound; // GDD 15: her silahın kendi atış sesi
}
