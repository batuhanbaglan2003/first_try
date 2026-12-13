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

        if (TryGetComponent(out WeaponController weapon))
        {
            int w = Mathf.Clamp(s.selectedWeapon, 0, upgrades.weapons.Length - 1);
            weapon.SetWeapon(upgrades.weapons[w].weapon,
                upgrades.DamageMultiplier(s.damageLevels[w]),
                upgrades.IntervalMultiplier(s.rateLevels[w]));
        }
    }
}
