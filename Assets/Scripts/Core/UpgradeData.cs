using System;
using UnityEngine;

// Silah ağacı ve yükseltmelerin maliyet ve etkileri (GDD 7).
// Denge ayarı kod değiştirmeden bu varlıktan yapılır.
[CreateAssetMenu(menuName = "Dört Tüp/Yükseltmeler", fileName = "Upgrades")]
public class UpgradeData : ScriptableObject
{
    [Serializable]
    public class WeaponNode
    {
        public WeaponData weapon;
        public int unlockCost; // 0: baştan açık
    }

    [Tooltip("Ağaç sırası: her silah bir öncekini gerektirir (GDD 7.1)")]
    public WeaponNode[] weapons;

    [Header("Silah geliştirmeleri (her silah için ayrı, GDD 7.2)")]
    public int[] damageCosts = { 40, 80 };
    public float damagePerLevel = 0.25f;   // seviye başına +%25 hasar
    public int[] rateCosts = { 40, 80 };
    public float ratePerLevel = 0.15f;     // seviye başına atış aralığı -%15

    [Header("Ek yükseltmeler (GDD 7.3)")]
    public int baseHearts = 3;
    public int[] heartCosts = { 50, 100, 150, 200, 250 }; // seviye başına +1 kalp, en fazla 8
    public int[] speedCosts = { 60, 120, 180 };
    public float speedPerLevel = 0.1f;     // seviye başına +%10 hız

    // Bir sonraki seviyenin maliyeti. Son seviyedeyse -1.
    public static int NextCost(int[] costs, int level) => level < costs.Length ? costs[level] : -1;

    public float DamageMultiplier(int level) => 1f + damagePerLevel * level;
    public float IntervalMultiplier(int level) => 1f - ratePerLevel * level;
    public float SpeedMultiplier(int level) => 1f + speedPerLevel * level;
}
