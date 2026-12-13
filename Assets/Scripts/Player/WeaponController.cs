using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Pool;

// Silahı fareye çevirir, sol tık basılıyken ateş eder.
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
            cooldown = weapon.fireInterval;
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

    private void Fire()
    {
        Bullet bullet = pool.Get();
        bullet.Launch(muzzle.position, gunPivot.right, weapon.bulletSpeed, weapon.damage, pool.Release);
    }
}
