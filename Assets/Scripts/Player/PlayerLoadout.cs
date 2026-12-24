using System.Collections.Generic;
using UnityEngine;

// Kayıttaki seviyeleri oyuncuya uygular (GDD 7): kalp, hız, orb çekimi, atılma beklemesi,
// temel silah ve tura götürülen 2 renkli silah ile geliştirmeleri.
// Odada satın alma yapılınca hemen yeniden uygular.
public class PlayerLoadout : MonoBehaviour
{
    [SerializeField] private UpgradeData upgrades;

    private int lent; // pilotun alıştırmada ödünç verdiği silah (ArenaGuide), yoksa 0

    public void Lend(int weaponIndex)
    {
        if (lent == weaponIndex) return;
        lent = weaponIndex;
        Apply();
    }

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
            int bossColor = ColorBossFight();
            if (bossColor >= 0)
            {
                // Renk boss'u (GDD 11.4): temel silah ve o rengin açık bütün silahları, tuşları sırayla 1, 2, 3...
                for (int i = 1; i < upgrades.weapons.Length && i < s.unlockedWeapons.Length; i++)
                    if (s.unlockedWeapons[i] && (int)SaveData.ColorOf(i) == bossColor) slots.Add(MakeSlot(s, i));
                for (int k = 0; k < slots.Count; k++) slots[k].key = k + 1;
            }
            else
            {
                foreach (int i in s.loadout)
                    if (i > 0 && i < upgrades.weapons.Length && s.unlockedWeapons[i]) slots.Add(MakeSlot(s, i));
                if (lent > 0 && !slots.Exists(x => x.weaponIndex == lent)) slots.Add(MakeSlot(s, lent));
            }
            weapon.SetSlots(slots, s.selectedWeapon);
        }
    }

    // Renk boss'u savaşında ya da renk görevindeyse o renk (0-3), değilse -1
    private static int ColorBossFight()
    {
        if (GameState.Instance.Mission >= 0) return GameState.Instance.Mission;
        if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().name != SceneLoader.Boss) return -1;
        int b = GameState.Instance.PendingBoss;
        return b >= 0 && b < GameState.CoreBoss ? b : -1;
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
