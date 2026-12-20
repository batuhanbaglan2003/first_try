using System;
using UnityEngine;

// Silah masasındaki silahlar ve yükseltmelerin maliyet ve etkileri (GDD 7).
// Denge ayarı kod değiştirmeden bu varlıktan yapılır. Fiyatlar renkli orb'la ödenir.
[CreateAssetMenu(menuName = "Dört Tüp/Yükseltmeler", fileName = "Upgrades")]
public class UpgradeData : ScriptableObject
{
    // Varlığın yapısı değişince kurucu (PrototypeBuilder) değerleri yeniler.
    public const int LatestVersion = 4; // 3: GDD 0.7 fiyatları, 4: 13 silah ve Kalkan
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
    public int[] damageCosts = { 50, 200, 600 };
    public float damagePerLevel = 0.35f;     // 0.68: 0,25 → 0,35, seviye başına +%35 hasar (O4)
    public int[] rateCosts = { 50, 200, 600 };
    public float ratePerLevel = 0.12f;       // seviye başına atış aralığı -%12
    public int[] efficiencyCosts = { 150, 500 };
    public float efficiencyPerLevel = 0.5f;  // seviye başına 1 orb'dan %50 daha fazla atış
    [Tooltip("Temel silahın geliştirmeleri her renkten bu kadar")]
    public int[] baseWeaponCosts = { 15, 60, 180 };

    [Header("Ek yükseltmeler (GDD 7.3)")]
    public int baseHearts = 3; // eski (kalp sistemi), kullanılmıyor
    [Tooltip("Başlangıç canı ve Can gelişiminin seviye başına eklediği (GDD 5)")]
    public int baseHealth = 100;
    public int healthPerLevel = 10;
    public int[] heartCosts = { 80, 200, 400, 800, 1500 }; // kırmızı, seviye başına +1 kalp
    public int[] speedCosts = { 100, 300, 700 };           // yeşil
    public float speedPerLevel = 0.1f;
    public int[] magnetCosts = { 60, 200, 500 };           // sarı
    public float magnetPerLevel = 0.5f;                     // orb çekim yarıçapı +0,5 birim
    public int[] dashCosts = { 150, 500 };                  // mavi
    public float dashPerLevel = 0.15f;                      // atılma beklemesi -0,15 sn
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
