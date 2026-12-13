using UnityEngine;

// Kayıttaki seviyeleri oyuncuya uygular: kalp sayısı, hız, seçili silah ve geliştirmeleri (GDD 7).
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
            health.SetMaxHearts(upgrades.baseHearts + s.heartLevel);

        if (TryGetComponent(out PlayerController controller))
            controller.SpeedMultiplier = upgrades.SpeedMultiplier(s.speedLevel);

        // Açık bütün silahlar ele alınır (GDD 6), son kullanılan seçili gelir.
        if (TryGetComponent(out WeaponController weapon))
        {
            var slots = new System.Collections.Generic.List<WeaponController.Slot>();
            for (int i = 0; i < upgrades.weapons.Length; i++)
            {
                if (!s.unlockedWeapons[i]) continue;
                slots.Add(new WeaponController.Slot
                {
                    treeIndex = i,
                    weapon = upgrades.weapons[i].weapon,
                    damageMultiplier = upgrades.DamageMultiplier(s.damageLevels[i]),
                    intervalMultiplier = upgrades.IntervalMultiplier(s.rateLevels[i]),
                });
            }
            weapon.SetSlots(slots, s.selectedWeapon);
        }
    }
}
