using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Pool;

// Silahı fareye çevirir, sol tık basılıyken ateş eder (GDD 6).
public class WeaponController : MonoBehaviour
{
    [SerializeField] private InputActionAsset inputActions;
    [SerializeField] private WeaponData weapon;
    [SerializeField] private Bullet bulletPrefab;
    [SerializeField] private Transform gunPivot; // fareye dönen nokta
    [SerializeField] private Transform muzzle;   // merminin çıktığı uç

    private Camera cam;
    private InputAction attackAction;
    private ObjectPool<Bullet> pool;
    private float cooldown;
    private float damageMultiplier = 1f;   // silah geliştirmeleri (GDD 7.2)
    private float intervalMultiplier = 1f;

    private void Awake()
    {
        cam = Camera.main;
        attackAction = inputActions.FindAction("Player/Attack", throwIfNotFound: true);
        pool = new ObjectPool<Bullet>(
            createFunc: () => Instantiate(bulletPrefab),
            actionOnGet: b => b.gameObject.SetActive(true),
            actionOnRelease: b => b.gameObject.SetActive(false),
            // Play modundan çıkarken Unity mermileri önce kendisi yok eder,
            // havuz sonra temizlenir. O yüzden yok olmuş mermiyi atlıyoruz.
            actionOnDestroy: b => { if (b != null) Destroy(b.gameObject); },
            collectionCheck: true, defaultCapacity: 32, maxSize: 256);
    }

    private void OnEnable() => attackAction.Enable();
    private void OnDisable() => attackAction.Disable();

    private void Update()
    {
        Aim();

        cooldown -= Time.deltaTime;
        if (attackAction.IsPressed() && cooldown <= 0f)
        {
            Fire();
            cooldown = weapon.fireInterval * intervalMultiplier;
        }
    }

    private void Aim()
    {
        if (Mouse.current == null) return;

        Vector3 mouseWorld = cam.ScreenToWorldPoint(Mouse.current.position.ReadValue());
        Vector2 dir = mouseWorld - gunPivot.position;
        if (dir.sqrMagnitude < 0.0001f) return;

        float angle = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg;
        gunPivot.rotation = Quaternion.Euler(0, 0, angle);
        // Sola nişan alınca silah ters dönmesin diye dikeyde çeviriyoruz.
        gunPivot.localScale = new Vector3(1, dir.x < 0 ? -1 : 1, 1);
    }

    public WeaponData Weapon => weapon;

    // Silah ağacından seçilen silahı ve geliştirme çarpanlarını takar.
    public void SetWeapon(WeaponData data, float damageMult = 1f, float intervalMult = 1f)
    {
        weapon = data;
        damageMultiplier = damageMult;
        intervalMultiplier = intervalMult;
        cooldown = 0f;
    }

    private void Fire()
    {
        float baseAngle = gunPivot.eulerAngles.z;
        int n = Mathf.Max(1, weapon.projectiles);
        Vector3 size = new Vector3(weapon.bulletSize.x / 16f, weapon.bulletSize.y / 16f, 1f);

        for (int i = 0; i < n; i++)
        {
            // Yelpaze ortadan iki yana açılır, üstüne rastgele sapma eklenir.
            float angle = baseAngle + (i - (n - 1) / 2f) * weapon.spreadAngle
                        + Random.Range(-weapon.randomSpread, weapon.randomSpread);
            Vector2 dir = new Vector2(Mathf.Cos(angle * Mathf.Deg2Rad), Mathf.Sin(angle * Mathf.Deg2Rad));

            Bullet bullet = pool.Get();
            bullet.transform.localScale = size;
            bullet.Launch(muzzle.position, dir, weapon.bulletSpeed, weapon.damage * damageMultiplier, pool.Release, weapon.maxHits);
        }
    }
}
