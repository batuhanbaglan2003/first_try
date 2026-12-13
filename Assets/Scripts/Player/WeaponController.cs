using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Pool;

// Silahı fareye çevirir, sol tık basılıyken ateş eder (GDD 6).
// Açık silahlar arasında 1-4 tuşları ya da fare tekerleğiyle geçiş yapılır.
public class WeaponController : MonoBehaviour
{
    // Elde olan bir silah ve geliştirme çarpanları.
    public class Slot
    {
        public int treeIndex;          // ağaçtaki sırası (0-3), 1-4 tuşlarına karşılık gelir
        public WeaponData weapon;
        public float damageMultiplier = 1f;
        public float intervalMultiplier = 1f;
    }

    [SerializeField] private InputActionAsset inputActions;
    [SerializeField] private WeaponData weapon; // yükleme gelmeden önceki varsayılan
    [SerializeField] private Bullet bulletPrefab;
    [SerializeField] private Transform gunPivot; // fareye dönen nokta
    [SerializeField] private Transform muzzle;   // merminin çıktığı uç
    [SerializeField] private SpriteRenderer muzzleFlash; // atışta kısa parlama (GDD 13.1)
    [SerializeField] private Transform gun;      // atışta hafifçe geri teper

    const float FlashTime = 0.05f;
    const float RecoilDistance = 0.15f;
    const float RecoilReturn = 12f; // geri tepmeden dönüş hızı

    // Elde olan silahlar ya da seçili silah değişince (silah kartları için).
    public event Action WeaponsChanged;

    private Camera cam;
    private InputAction attackAction;
    private ObjectPool<Bullet> pool;
    private float cooldown;
    private readonly List<Slot> slots = new List<Slot>();
    private int current;
    private float flashTimer;
    private Vector3 gunRest;

    public IReadOnlyList<Slot> Slots => slots;
    public int CurrentIndex => current;
    public WeaponData Weapon => slots.Count > 0 ? slots[current].weapon : weapon;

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

        if (gun != null) gunRest = gun.localPosition;
        if (muzzleFlash != null) muzzleFlash.enabled = false;

        if (slots.Count == 0 && weapon != null)
            slots.Add(new Slot { treeIndex = 0, weapon = weapon });
    }

    private void OnEnable() => attackAction.Enable();
    private void OnDisable() => attackAction.Disable();

    private void Update()
    {
        if (GamePause.IsPaused) return;

        Aim();
        HandleSwitching();
        UpdateFeedback();

        // Bekleme süresi silah değişince sıfırlanmaz: Sniper'dan hızlı silaha geçip hile yapılmasın.
        cooldown -= Time.deltaTime;
        if (attackAction.IsPressed() && cooldown <= 0f && slots.Count > 0)
        {
            Fire();
            Slot s = slots[current];
            cooldown = s.weapon.fireInterval * s.intervalMultiplier;
        }
    }

    private void HandleSwitching()
    {
        if (slots.Count < 2) return;

        var kb = Keyboard.current;
        if (kb != null)
        {
            Key[] keys = { Key.Digit1, Key.Digit2, Key.Digit3, Key.Digit4 };
            for (int k = 0; k < keys.Length; k++)
                if (kb[keys[k]].wasPressedThisFrame) SelectTreeIndex(k);
        }

        var mouse = Mouse.current;
        if (mouse != null)
        {
            float scroll = mouse.scroll.ReadValue().y;
            if (scroll > 0.1f) Select((current + 1) % slots.Count);
            else if (scroll < -0.1f) Select((current - 1 + slots.Count) % slots.Count);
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

    // PlayerLoadout açık silahları ve son kullanılanı verir.
    public void SetSlots(List<Slot> newSlots, int selectedTreeIndex)
    {
        slots.Clear();
        slots.AddRange(newSlots);
        current = Mathf.Max(0, slots.FindIndex(s => s.treeIndex == selectedTreeIndex));
        WeaponsChanged?.Invoke();
    }

    public void SelectTreeIndex(int treeIndex)
    {
        int i = slots.FindIndex(s => s.treeIndex == treeIndex);
        if (i >= 0) Select(i);
    }

    private void Select(int index)
    {
        if (index == current) return;
        current = index;
        GameState.Instance.RememberWeapon(slots[current].treeIndex);
        WeaponsChanged?.Invoke();
    }

    private void Fire()
    {
        Slot s = slots[current];
        WeaponData w = s.weapon;
        float baseAngle = gunPivot.eulerAngles.z;
        int n = Mathf.Max(1, w.projectiles);
        Vector3 size = new Vector3(w.bulletSize.x / 16f, w.bulletSize.y / 16f, 1f);

        for (int i = 0; i < n; i++)
        {
            // Yelpaze ortadan iki yana açılır, üstüne rastgele sapma eklenir.
            float angle = baseAngle + (i - (n - 1) / 2f) * w.spreadAngle
                        + UnityEngine.Random.Range(-w.randomSpread, w.randomSpread);
            Vector2 dir = new Vector2(Mathf.Cos(angle * Mathf.Deg2Rad), Mathf.Sin(angle * Mathf.Deg2Rad));

            Bullet bullet = pool.Get();
            bullet.transform.localScale = size;
            bullet.Launch(muzzle.position, dir, w.bulletSpeed, w.damage * s.damageMultiplier, pool.Release, w.maxHits);
        }
        Sfx.Play(w.fireSound);

        flashTimer = FlashTime;
        if (muzzleFlash != null)
        {
            muzzleFlash.enabled = true;
            muzzleFlash.transform.localRotation = Quaternion.Euler(0, 0, UnityEngine.Random.Range(0f, 90f));
        }
        if (gun != null) gun.localPosition = gunRest - Vector3.right * RecoilDistance;
    }

    // Namlu parlamasını söndürür, silahı yerine geri getirir.
    private void UpdateFeedback()
    {
        if (flashTimer > 0f)
        {
            flashTimer -= Time.deltaTime;
            if (flashTimer <= 0f && muzzleFlash != null) muzzleFlash.enabled = false;
        }
        if (gun != null)
            gun.localPosition = Vector3.MoveTowards(gun.localPosition, gunRest, RecoilReturn * RecoilDistance * Time.deltaTime);
    }
}
