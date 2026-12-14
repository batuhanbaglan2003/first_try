using System.Collections.Generic;
using UnityEngine;

// Kayıttaki seviyeleri oyuncuya uygular (GDD 7): kalp, hız, orb çekimi, atılma beklemesi,
// temel silah ve tura götürülen 2 renkli silah ile geliştirmeleri.
// Odada satın alma yapılınca hemen yeniden uygular.
public class PlayerLoadout : MonoBehaviour
{
    [SerializeField] private UpgradeData upgrades;

    private void Start() => Apply();

    private void OnEnable() => GameState.Instance.Changed += Apply;

    private void OnDisable()
    {
        // Oyun kapanırken GameState önce yok olmuş olabilir, yenisini yaratmayalım.
        if (GameState.HasInstance) GameState.Instance.Changed -= Apply;
    }

    public void Apply()
    {
        if (this == null) return; // yok olmuş sahnedeki oyuncu
        SaveData s = GameState.Instance.Data;

        if (TryGetComponent(out PlayerHealth health))
        {
            health.SetMaxHealth(PlayerHealth.MaxHealthFor(upgrades, s.heartLevel));
            health.SetShieldLevel(s.shieldLevel, upgrades.shieldRegenTime);
        }

        if (TryGetComponent(out PlayerController controller))
        {
            controller.SpeedMultiplier = upgrades.SpeedMultiplier(s.speedLevel);
            controller.DashCooldownReduction = upgrades.DashReduction(s.dashLevel);
        }

        Orb.RadiusBonus = upgrades.MagnetBonus(s.magnetLevel);

        // Temel silah ve renk sırasıyla (kırmızı, mavi, sarı, yeşil) tura götürülen silahlar (GDD 6.1, 7.4)
        if (TryGetComponent(out WeaponController weapon))
        {
            var slots = new List<WeaponController.Slot> { MakeSlot(s, 0) };
            foreach (int i in s.loadout)
                if (i > 0 && i < upgrades.weapons.Length && s.unlockedWeapons[i]) slots.Add(MakeSlot(s, i));
            weapon.SetSlots(slots, s.selectedWeapon);
        }
    }

    private WeaponController.Slot MakeSlot(SaveData s, int i)
    {
        WeaponData w = upgrades.weapons[i].weapon;
        return new WeaponController.Slot
        {
            weaponIndex = i,
            weapon = w,
            damageMultiplier = upgrades.DamageMultiplier(s.damageLevels[i]),
            intervalMultiplier = upgrades.IntervalMultiplier(s.rateLevels[i]),
            shotsPerOrb = Mathf.Max(1, Mathf.RoundToInt(w.shotsPerOrb * upgrades.EfficiencyMultiplier(s.efficiencyLevels[i]))),
        };
    }
}
