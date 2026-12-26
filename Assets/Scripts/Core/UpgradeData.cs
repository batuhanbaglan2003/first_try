using System;
using UnityEngine;

// Silah masasındaki silahlar ve yükseltmelerin maliyet ve etkileri (GDD 7).
// Denge ayarı kod değiştirmeden bu varlıktan yapılır. Fiyatlar renkli orb'la ödenir.
[CreateAssetMenu(menuName = "Dört Tüp/Yükseltmeler", fileName = "Upgrades")]
public class UpgradeData : ScriptableObject
{
    // Varlığın yapısı değişince kurucu (PrototypeBuilder) değerleri yeniler.
    public const int LatestVersion = 5; // 3: GDD 0.7 fiyatları, 4: 13 silah ve Kalkan, 5: daha çok ve küçük adım, en yüksek değerler ve toplam fiyat aynı (kayıt sürüm 8)
    public int dataVersion;

    [Serializable]
    public class WeaponNode
    {
        public WeaponData weapon;
        public int unlockCost; // silahın renginden. 0: baştan açık
    }

    [Tooltip("Masa sırası, kayıttaki silah sırasıyla aynı (GDD 7.1)")]
    public WeaponNode[] weapons;

    [Header("Silah geliştirmeleri (her silah için ayrı, silahın renginden, GDD 7.2)")]
    public int[] damageCosts = { 30, 70, 130, 230, 390 };
    public float damagePerLevel = 0.21f;     // seviye başına +%21, en fazla +%105
    public int[] rateCosts = { 30, 70, 130, 230, 390 };
    public float ratePerLevel = 0.072f;      // seviye başına atış aralığı -%7,2, en fazla -%36
    public int[] efficiencyCosts = { 60, 110, 180, 300 };
    public float efficiencyPerLevel = 0.25f; // seviye başına 1 orb'dan %25 daha fazla atış, en fazla iki katı
    [Tooltip("Temel silahın geliştirmeleri her renkten bu kadar")]
    public int[] baseWeaponCosts = { 10, 20, 40, 70, 115 };

    [Header("Ek yükseltmeler (GDD 7.3)")]
    public int baseHearts = 3; // eski (kalp sistemi), kullanılmıyor
    [Tooltip("Başlangıç canı ve Can gelişiminin seviye başına eklediği (GDD 5)")]
    public int baseHealth = 100;
    public int healthPerLevel = 5;
    public int[] heartCosts = { 40, 60, 100, 150, 220, 300, 400, 500, 570, 640 }; // kırmızı
    public int[] speedCosts = { 60, 120, 200, 300, 420 };  // yeşil
    public float speedPerLevel = 0.06f;
    public int[] magnetCosts = { 40, 80, 130, 210, 300 };  // sarı
    public float magnetPerLevel = 0.3f;                     // orb çekim yarıçapı +0,3 birim
    public int[] dashCosts = { 100, 200, 350 };             // mavi
    public float dashPerLevel = 0.1f;                       // atılma beklemesi -0,1 sn
    [Tooltip("Kalkan her renkten ödenir. 1: raund başında 1 kalkan, 2: kırılınca 15 sn'de yenilenir, 3: raund başında 2 kalkan")]
    public int[] shieldCosts = { 100, 400, 1200 };
    public float shieldRegenTime = 15f;

    public const EnemyColor HeartColor = EnemyColor.Red;
    public const EnemyColor SpeedColor = EnemyColor.Green;
    public const EnemyColor MagnetColor = EnemyColor.Yellow;
    public const EnemyColor DashColor = EnemyColor.Blue;

    // Bir sonraki seviyenin maliyeti. Son seviyedeyse -1.
    public static int NextCost(int[] costs, int level) => level < costs.Length ? costs[level] : -1;

    // Silah geliştirmesinin fiyatı: temel silah her renkten, renkli silah kendi renginden
    public Price WeaponUpgradePrice(int weaponIndex, int[] costs, int level)
    {
        WeaponData w = weapons[weaponIndex].weapon;
        if (!w.colored)
        {
            int c = NextCost(baseWeaponCosts, level);
            return c < 0 || level >= costs.Length ? Price.None : Price.EachColor(c);
        }
        int cost = NextCost(costs, level);
        return cost < 0 ? Price.None : Price.Of(w.color, cost);
    }

    public static Price EachColorPrice(int[] costs, int level)
    {
        int cost = NextCost(costs, level);
        return cost < 0 ? Price.None : Price.EachColor(cost);
    }

    public static Price LevelPrice(int[] costs, int level, EnemyColor color)
    {
        int cost = NextCost(costs, level);
        return cost < 0 ? Price.None : Price.Of(color, cost);
    }

    public float DamageMultiplier(int level) => 1f + damagePerLevel * level;
    public float IntervalMultiplier(int level) => 1f - ratePerLevel * level;
    public float EfficiencyMultiplier(int level) => 1f + efficiencyPerLevel * level;
    public float SpeedMultiplier(int level) => 1f + speedPerLevel * level;
    public float MagnetBonus(int level) => magnetPerLevel * level;
    public float DashReduction(int level) => dashPerLevel * level;
}
