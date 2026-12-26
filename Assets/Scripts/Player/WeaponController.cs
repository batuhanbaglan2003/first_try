using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Pool;

// Silahı fareye çevirir, sol tık basılıyken ateş eder (GDD 6).
// Tura götürülen 3 silah arasında 1-3 tuşları ya da fare tekerleğiyle geçiş yapılır: 1 her zaman temel silah.
// Renkli silahlar kendi rengindeki orb'ları mermi olarak harcar, orb bitince temel silaha geçilir (GDD 6.1).
// Mermi dengesi: bir orb her dalgada aynı sayıda atış verir. Orb değeri büyüdükçe (1, 3, 10, 25)
// bir orb'luk mermi eldeki değerden o kadar fazla düşer (GDD 9.3).
// Lazer basılı tutulunca sürekli ışın, Mayın Bırakıcı ayağın dibine mayın bırakır, Dolan Top basılı tutunca dolar (GDD 6.3).
public class WeaponController : MonoBehaviour
{
    // Elde olan bir silah ve geliştirme çarpanları.
    public class Slot
    {
        public int weaponIndex;        // masadaki ve kayıttaki sırası
        public WeaponData weapon;
        public float damageMultiplier = 1f;
        public float intervalMultiplier = 1f;
        public float shotsPerOrb = 1f; // verim geliştirmesi dahil, küsuratlı olabilir
        public float shotFraction;     // küsurattan biriken atış (1,25 ise dört orb'da bir fazladan atış)
        public int pendingShots;       // harcanan son orb'dan kalan atış
        public int key;                // seçme tuşu (0: renge göre)
    }

    [SerializeField] private InputActionAsset inputActions;
    [SerializeField] private WeaponData weapon; // yükleme gelmeden önceki varsayılan
    [SerializeField] private Bullet bulletPrefab;
    [SerializeField] private Transform gunPivot; // fareye dönen nokta
    [SerializeField] private Transform muzzle;   // merminin çıktığı uç
    [SerializeField] private SpriteRenderer muzzleFlash; // atışta kısa parlama (GDD 13.1)
    [SerializeField] private Sprite[] flashFrames;       // parlamanın kareleri, her atışta biri seçilir
    [SerializeField] private Transform gun;      // atışta hafifçe geri teper
    [SerializeField] private SpriteRenderer gunSprite; // seçili silahın renginde
    [SerializeField] private SpriteRenderer explosionFxPrefab; // Bomba Atar patlaması
    [SerializeField] private ParticleSystem explosionParticles;

    const float FlashTime = 0.05f;
    const float RecoilDistance = 0.15f;
    const float RecoilReturn = 12f; // geri tepmeden dönüş hızı
    private float kickDistance = RecoilDistance; // son atışın silah geri tepmesi (WeaponData.gunKick)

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
    private Action<Vector2, float, Color, int> explodeFx;
    private readonly Queue<(Bullet bullet, int serial)> mines = new Queue<(Bullet, int)>();
    private SpriteRenderer beam;
    private float beamVisible;
    private SpriteRenderer arcLine; // Şimşek arkının yedek çizgisi (ArenaFx olmayan odada)
    private float arcVisible;
    private float beamHeld, beamReleased; // Lazer ısınması (LaserMath)
    private int shotCounter; // her atışa bir kimlik (Üçlü Atış: aynı atışın 3 mermisi)
    private float charge = -1f;     // Dolan Top: dolarken 0..1, değilse -1
    private float shotCharge = 1f;  // atılan topun doluluğu
    private float chargeSpark;
    private SpriteRenderer chargeBall, chargeGlow;
    private float flameShake; // Alev: sürekli hafif titreme aralığı

    // Lazerin ısınması 0..1 (görüntü ve titreme için)
    public float BeamHeat01 => LaserMath.Warmup01(beamHeld);
    private int wallMask, enemyMask;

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
        explodeFx = ShowExplosion;
        wallMask = LayerMask.GetMask("Wall", "Pit"); // 0.67: lazer ve şimşek çukurda da durur
        enemyMask = LayerMask.GetMask("Enemy");

        if (gun != null) gunRest = gun.localPosition;
        if (muzzleFlash != null) muzzleFlash.enabled = false;

        if (slots.Count == 0 && weapon != null)
            slots.Add(new Slot { weaponIndex = 0, weapon = weapon });
    }

    private void OnEnable() => attackAction.Enable();
    private void OnDisable()
    {
        attackAction.Disable();
        CancelCharge();
    }

    private void Update()
    {
        if (GamePause.IsPaused) return;

        Aim();
        HandleSwitching();
        UpdateFeedback();

        // Bekleme süresi silah değişince sıfırlanmaz: Sniper'dan hızlı silaha geçip hile yapılmasın.
        cooldown -= Time.deltaTime;
        if (beamVisible > 0f) beamVisible -= Time.deltaTime;
        if (beam != null) beam.enabled = beamVisible > 0f;
        if (arcVisible > 0f) arcVisible -= Time.deltaTime;
        if (arcLine != null) arcLine.enabled = arcVisible > 0f;
        UpdateBeamHeat();
        if (slots.Count > 0 && slots[current].weapon.chargeTime > 0f)
        {
            UpdateCharge(slots[current]);
            return;
        }
        if (attackAction.IsPressed() && cooldown <= 0f && slots.Count > 0)
        {
            Slot s = slots[current];
            if (!TryUseAmmo(s))
            {
                Select(0); // orb bitti: temel silaha geç
                return;
            }
            Fire();
            cooldown = s.weapon.fireInterval * s.intervalMultiplier;
        }
    }

    // Dolan Top: basılı tutunca namluda büyür, bırakınca gider. Mermi bırakınca harcanır; silah değişirse top söner.
    private void UpdateCharge(Slot s)
    {
        bool pressed = attackAction.IsPressed();
        if (charge < 0f)
        {
            if (!pressed || cooldown > 0f) return;
            if (!HasAmmo(s)) { Select(0); return; }
            charge = 0f;
        }
        WeaponData w = s.weapon;
        if (pressed)
        {
            float before = charge;
            charge = Mathf.Min(1f, charge + Time.deltaTime / Mathf.Max(0.05f, w.chargeTime * s.intervalMultiplier));
            ShowCharge(w, before < 1f && charge >= 1f);
            return;
        }
        shotCharge = charge;
        CancelCharge();
        if (!TryUseAmmo(s)) { Select(0); return; }
        Fire();
        cooldown = w.fireInterval * s.intervalMultiplier;
    }

    private void ShowCharge(WeaponData w, bool justFull)
    {
        if (chargeBall == null)
        {
            var proto = bulletPrefab.GetComponent<SpriteRenderer>();
            chargeBall = new GameObject("ChargeBall").AddComponent<SpriteRenderer>();
            chargeBall.sharedMaterial = proto.sharedMaterial;
            chargeBall.sortingOrder = proto.sortingOrder;
            chargeGlow = new GameObject("ChargeGlow").AddComponent<SpriteRenderer>();
            chargeGlow.sprite = Bullet.GlowSprite;
            if (Bullet.GlowMaterial != null) chargeGlow.sharedMaterial = Bullet.GlowMaterial;
            chargeGlow.sortingOrder = proto.sortingOrder - 1;
        }
        chargeBall.enabled = chargeGlow.enabled = true;
        int frame = Bullet.ChargeSize(charge) * 2 + (int)(Time.time * 12f) % 2;
        if (w.bulletFrames != null && frame < w.bulletFrames.Length) chargeBall.sprite = w.bulletFrames[frame];
        chargeBall.color = w.DisplayColor;
        Vector2 at = (Vector2)muzzle.position + AimDir * ChargeOffset(charge);
        if (charge >= 1f) at += UnityEngine.Random.insideUnitCircle * 0.03f; // dolunca titrer
        chargeBall.transform.position = chargeGlow.transform.position = at;
        chargeGlow.transform.localScale = Vector3.one * Mathf.Lerp(0.5f, 1.8f, charge);
        Color c = w.DisplayColor;
        c.a = Mathf.Lerp(0.08f, 0.16f, charge);
        chargeGlow.color = c;
        if (gunSprite != null && w.chargeFrames != null && w.chargeFrames.Length > 0)
            gunSprite.sprite = w.chargeFrames[Mathf.RoundToInt(charge * (w.chargeFrames.Length - 1))];
        var fx = ArenaFx.Instance;
        if (fx == null) return;
        chargeSpark -= Time.deltaTime;
        if (chargeSpark <= 0f)
        {
            // Çevreden topa doğru çekilen kıvılcımlar
            chargeSpark = Mathf.Lerp(0.09f, 0.04f, charge);
            Vector2 from = UnityEngine.Random.insideUnitCircle.normalized * Mathf.Lerp(0.5f, 1.1f, charge);
            fx.Chunk(at + from, -from * 5f, Color.Lerp(w.DisplayColor, Color.white, 0.5f), 0.07f, 0.18f, 0f, 0f, 9);
        }
        if (justFull) fx.Ring(at, Color.Lerp(w.DisplayColor, Color.white, 0.6f), 0.5f, 1.8f, 0.2f, 13);
    }

    // Topun namluya uzaklığı: büyüdükçe ağızdan öne kayar
    private static float ChargeOffset(float k) => Mathf.Lerp(0.1f, 0.45f, k);

    private void CancelCharge()
    {
        if (charge < 0f) return;
        charge = -1f;
        if (chargeBall != null) chargeBall.enabled = chargeGlow.enabled = false;
        if (gunSprite != null && slots.Count > 0 && Weapon.RestSprite != null) gunSprite.sprite = Weapon.RestSprite;
    }

    private Vector2 AimDir
    {
        get
        {
            float a = gunPivot.eulerAngles.z * Mathf.Deg2Rad;
            return new Vector2(Mathf.Cos(a), Mathf.Sin(a));
        }
    }

    // Lazer basılı tutuldukça ısınır; bırakınca ReleaseGrace kadar ısısını korur, sonra soğur.
    private void UpdateBeamHeat()
    {
        bool firing = slots.Count > 0 && slots[current].weapon.kind == WeaponKind.Beam
                      && attackAction.IsPressed() && HasAmmo(slots[current]);
        if (firing)
        {
            beamHeld += Time.deltaTime;
            beamReleased = 0f;
        }
        else
        {
            beamReleased += Time.deltaTime;
            if (beamReleased > LaserMath.ReleaseGrace) beamHeld = 0f;
        }
    }

    // Renkli silah için bir atışlık mermi ayırır. Odada (tur yokken) mermi harcanmaz.
    private bool TryUseAmmo(Slot s)
    {
        if (!s.weapon.colored || RunTracker.Current == null || RunTracker.Current.Arcade) return true;
        if (s.pendingShots <= 0)
        {
            // Bir paketlik mermi: o dalganın orb değeri x orbsPerShot kadar harcanır (0.67). Elde daha azı kaldıysa orantılı atış.
            var run = RunTracker.Current;
            int value = RoundManager.Current != null ? RoundManager.Current.OrbValue : 1;
            int have = run.Get(s.weapon.color);
            if (have <= 0) return false;
            int pack = value * Mathf.Max(1, s.weapon.orbsPerShot);
            int spend = Mathf.Min(pack, have);
            for (int k = 0; k < spend; k++) run.TrySpend(s.weapon.color);
            float shots = s.shotsPerOrb * spend / pack + s.shotFraction;
            int whole = Mathf.Max(1, Mathf.FloorToInt(shots + 0.001f));
            s.shotFraction = Mathf.Max(0f, shots - whole);
            s.pendingShots += whole;
        }
        s.pendingShots--;
        return true;
    }

    // Kartlar için: bu silahla şu an ateş edilebilir mi
    public bool HasAmmo(Slot s)
    {
        if (!s.weapon.colored || RunTracker.Current == null || RunTracker.Current.Arcade) return true;
        return s.pendingShots > 0 || RunTracker.Current.Get(s.weapon.color) > 0;
    }

    private void HandleSwitching()
    {
        if (slots.Count < 2) return;

        var kb = Keyboard.current;
        if (kb != null)
        {
            // Tuşlar sabit: 1 temel silah, 2 kırmızı, 3 mavi, 4 sarı, 5 yeşil (GDD 3)
            Key[] keys = { Key.Digit1, Key.Digit2, Key.Digit3, Key.Digit4, Key.Digit5 };
            for (int k = 0; k < keys.Length; k++)
                if (kb[keys[k]].wasPressedThisFrame)
                {
                    int slot = slots.FindIndex(s => KeyOf(s) == k + 1);
                    if (slot >= 0) Select(slot);
                }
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

        Vector3 mouseWorld = cam.ScreenToWorldPoint(CrtEffect.CorrectScreenPoint(Mouse.current.position.ReadValue()));
        Vector2 dir = mouseWorld - gunPivot.position;
        if (dir.sqrMagnitude < 0.0001f) return;

        float angle = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg;
        gunPivot.rotation = Quaternion.Euler(0, 0, angle);
        // Sola nişan alınca silah ters dönmesin diye dikeyde çeviriyoruz.
        gunPivot.localScale = new Vector3(1, dir.x < 0 ? -1 : 1, 1);
    }

    // Silahın tuşu: temel silah 1, renkli silahlar renklerine göre 2-5
    // Renk boss'unda silahlar sırayla 1, 2, 3... (Slot.key)
    public static int KeyOf(Slot s) => s.key > 0 ? s.key : s.weapon.colored ? (int)s.weapon.color + 2 : 1;

    // PlayerLoadout temel silahı ve tura götürülen renkli silahları verir.
    public void SetSlots(List<Slot> newSlots, int selectedWeaponIndex)
    {
        CancelCharge();
        slots.Clear();
        slots.AddRange(newSlots);
        current = Mathf.Max(0, slots.FindIndex(s => s.weaponIndex == selectedWeaponIndex));
        RefreshGunColor();
        WeaponsChanged?.Invoke();
    }

    private void Select(int index)
    {
        if (index == current || index < 0 || index >= slots.Count) return;
        CancelCharge();
        current = index;
        beamHeld = 0f; // silah değişince lazer soğur
        GameState.Instance.RememberWeapon(slots[current].weaponIndex);
        RefreshGunColor();
        WeaponsChanged?.Invoke();
    }

    private void RefreshGunColor()
    {
        if (gunSprite == null || slots.Count == 0) return;
        var w = slots[current].weapon;
        gunSprite.color = w.DisplayColor;
        if (w.RestSprite != null) gunSprite.sprite = w.RestSprite; // her silahın kendi çizimi
        fireAnim = -1f;
    }

    public float LastFireTime { get; private set; } = -10f; // oyuncu çizimi: ateş etme karesi

    private void Fire()
    {
        LastFireTime = Time.time;
        fireAnim = 0f; // 0.67: silahın ateş kareleri baştan oynar
        Slot s = slots[current];
        WeaponData w = s.weapon;
        if (w.kind == WeaponKind.Beam)
        {
            FireBeam(s);
            return;
        }
        float baseAngle = gunPivot.eulerAngles.z;
        Vector2 aimDir = new Vector2(Mathf.Cos(baseAngle * Mathf.Deg2Rad), Mathf.Sin(baseAngle * Mathf.Deg2Rad));
        bool charged = w.chargeTime > 0f;
        float power = charged ? shotCharge : 1f; // Dolan Top: hasar, boy ve tepme doluluğa göre
        int n = w.kind == WeaponKind.Arc ? 0 : Mathf.Max(1, w.projectiles);
        shotCounter++;
        Vector3 size = new Vector3(w.bulletSize.x / 16f, w.bulletSize.y / 16f, 1f);
        if (charged) size *= Mathf.Lerp(0.4f, 1f, power);
        if (w.kind == WeaponKind.Arc) FireArc(s, muzzle.position, aimDir);

        for (int i = 0; i < n; i++)
        {
            // Yelpaze ortadan iki yana açılır, üstüne rastgele sapma eklenir.
            float angle = baseAngle + (i - (n - 1) / 2f) * w.spreadAngle
                        + UnityEngine.Random.Range(-w.randomSpread, w.randomSpread);
            Vector2 dir = new Vector2(Mathf.Cos(angle * Mathf.Deg2Rad), Mathf.Sin(angle * Mathf.Deg2Rad));

            Bullet bullet = pool.Get();
            // Çizimi olan mermi kendi boyunda (1 piksel = 1 piksel), olmayan beyaz kare uzatılır
            bool hasFrames = w.bulletFrames != null && w.bulletFrames.Length > 0;
            Sprite bulletArt = hasFrames ? w.bulletFrames[0] : w.bulletSprite;
            bool drawn = bulletArt != null;
            bullet.transform.localScale = drawn ? Vector3.one : size;
            if (bullet.TryGetComponent(out SpriteRenderer bsr))
            {
                if (defaultBulletSprite == null) defaultBulletSprite = bulletPrefab.GetComponent<SpriteRenderer>().sprite;
                bsr.sprite = drawn ? bulletArt : defaultBulletSprite;
            }
            // 0.69: çarpışma kutusu çizimden ayrıldı: çizim büyüse de isabet alanı bulletSize kadar kalır
            if (bullet.TryGetComponent(out BoxCollider2D box)) box.size = drawn ? (Vector2)size : Vector2.one;
            float speed = w.bulletSpeed * (1f + UnityEngine.Random.Range(-w.speedJitter, w.speedJitter));
            bullet.Launch(w.kind == WeaponKind.Mine ? (Vector2)transform.position : (Vector2)muzzle.position + (charged ? aimDir * ChargeOffset(power) : Vector2.zero), dir, speed, w.damage * s.damageMultiplier * (charged ? Mathf.Lerp(w.chargeMinDamage, 1f, power) : 1f), pool.Release, w.maxHits);
            bullet.SetPayload(w.colored, w.color, w.explosionRadius, w.fuseTime, explodeFx);
            bullet.Configure(w, transform);
            if (charged) bullet.SetCharge(power);
            bullet.ShotId = shotCounter;
            if (bullet.TryGetComponent(out SpriteRenderer sr)) sr.color = w.DisplayColor;
            if (w.kind == WeaponKind.Mine) TrackMine(bullet, w.maxMines);
        }
        Sfx.PlayVaried(w.fireSound, 1f, 0.05f);
        if (WeaponFx.Instance != null) WeaponFx.Instance.OnFire(w, muzzle.position, aimDir, transform.position);
        if (w.feel == WeaponFeel.Flame && Time.time >= flameShake)
        {
            CameraShake.Shake(0.03f, 0.1f);
            flameShake = Time.time + 0.1f;
        }

        // His (GDD 13.1): ekran sarsıntısı, kameranın nişanın tersine itilmesi, oyuncunun geri tepmesi, kısa donma
        if (w.fireShake * power > 0f) CameraShake.Shake(w.fireShake * power, 0.12f);
        if (w.cameraKick > 0f) CameraShake.Kick(-aimDir * w.cameraKick * power);
        if (w.fireFreeze > 0f) HitStop.Freeze(w.fireFreeze);
        if (w.playerRecoil > 0f && TryGetComponent(out PlayerController pc))
            pc.Recoil(-aimDir * w.playerRecoil * power);

        flashTimer = FlashTime;
        if (muzzleFlash != null)
        {
            muzzleFlash.enabled = true;
            muzzleFlash.color = w.DisplayColor;
            muzzleFlash.transform.localScale = Vector3.one * w.flashScale;
            if (flashFrames != null && flashFrames.Length > 0)
                muzzleFlash.sprite = flashFrames[UnityEngine.Random.Range(0, flashFrames.Length)];
            else
                muzzleFlash.transform.localRotation = Quaternion.Euler(0, 0, UnityEngine.Random.Range(0f, 90f));
        }
        kickDistance = w.gunKick;
        if (gun != null) gun.localPosition = gunRest - Vector3.right * kickDistance;
    }

    // Mayın Bırakıcı: en fazla 6 mayın, fazlası olunca en eskisi kalkar
    private Sprite defaultBulletSprite;

    private void TrackMine(Bullet bullet, int max)
    {
        mines.Enqueue((bullet, bullet.Serial));
        // Patlamış ya da havuza dönmüş mayınları at
        int n = 0;
        foreach (var m in mines) if (m.bullet.IsActive && m.bullet.Serial == m.serial) n++;
        while (n > max && mines.Count > 0)
        {
            var (b, serial) = mines.Dequeue();
            if (b.IsActive && b.Serial == serial) { b.Remove(); n--; }
        }
        while (mines.Count > 0 && !(mines.Peek().bullet.IsActive && mines.Peek().bullet.Serial == mines.Peek().serial))
            mines.Dequeue();
    }

    // Lazer: namludan en fazla LaserMath.Range giden ışın (GDD 6.3, 0.41).
    // İlk 3 düşmana tam, sonrakilere yarı hasar; ısındıkça hasar %40'tan %100'e çıkar.
    private void FireBeam(Slot s)
    {
        WeaponData w = s.weapon;
        Vector2 from = muzzle.position;
        float angle = gunPivot.eulerAngles.z * Mathf.Deg2Rad;
        Vector2 dir = new Vector2(Mathf.Cos(angle), Mathf.Sin(angle));
        RaycastHit2D wall = Physics2D.Raycast(from, dir, LaserMath.Range, wallMask);
        float length = wall ? wall.distance : LaserMath.Range;

        var hits = Physics2D.CircleCastAll(from, 0.15f, dir, length, enemyMask);
        System.Array.Sort(hits, (a, b) => a.distance.CompareTo(b.distance));
        float dmg = w.damage * s.damageMultiplier * LaserMath.WarmupDamage(beamHeld);
        int n = 0;
        foreach (var hit in hits)
            if (hit.collider.TryGetComponent(out IDamageable target))
            {
                int i = n++;
                Bullet.ApplyHit(target, dmg * LaserMath.HitFactor(i), w.colored, w.color, dir, w, 0, i);
            }

        if (beam == null)
        {
            var go = new GameObject("Beam");
            beam = go.AddComponent<SpriteRenderer>();
            var proto = bulletPrefab.GetComponent<SpriteRenderer>();
            beam.sprite = proto.sprite;
            beam.sharedMaterial = proto.sharedMaterial;
            beam.sortingOrder = 9;
        }
        // Isındıkça kalınlaşır ve beyaza doğru parlar (GDD 0.41)
        float heat = BeamHeat01;
        beam.color = Color.Lerp(w.DisplayColor, Color.white, Mathf.Lerp(0.2f, 0.6f, heat));
        Vector2 end = from + dir * length;
        beam.transform.position = (from + end) / 2f;
        beam.transform.rotation = Quaternion.Euler(0, 0, angle * Mathf.Rad2Deg);
        // Kare sprite 1 birim: genişlik titrer
        float width = Mathf.Lerp(0.08f, 0.2f, heat);
        beam.transform.localScale = new Vector3(length, width * (1f + 0.25f * Mathf.Sin(Time.time * 40f)), 1f);
        var fx = ArenaFx.Instance;
        if (fx != null)
        {
            Color spark = Color.Lerp(w.DisplayColor, Color.white, 0.5f);
            for (int k = 0; k < 2; k++)
                fx.Sparks(Vector2.Lerp(from, end, UnityEngine.Random.value), 1, spark, 2f, 0.12f, 0.06f);
            fx.Sparks(end, 2 + Mathf.RoundToInt(2f * heat), Color.white, 4f, 0.1f, 0.08f + 0.05f * heat); // uçtaki çarpma
        }
        CameraShake.Shake(0.02f + 0.03f * heat, 0.1f);
        if (gun != null) gun.localPosition = gunRest + (Vector3)(UnityEngine.Random.insideUnitCircle * 0.02f * (0.5f + heat));
        beamVisible = w.fireInterval * s.intervalMultiplier + 0.03f;

        Sfx.Play(w.fireSound);
        if (muzzleFlash != null)
        {
            flashTimer = FlashTime;
            muzzleFlash.enabled = true;
            muzzleFlash.color = w.DisplayColor;
        }
    }

    // Şimşek (GDD 0.42): mermi yerine anında giden zikzak ark. En fazla arcRange gider, duvarda durur.
    // Yoldaki ilk düşmana vurur, oradan chainRange içindeki chainCount düşmana sıçrar.
    private void FireArc(Slot s, Vector2 from, Vector2 dir)
    {
        WeaponData w = s.weapon;
        float range = w.arcRange > 0f ? w.arcRange : 10f;
        RaycastHit2D wall = Physics2D.Raycast(from, dir, range, wallMask);
        float length = wall ? wall.distance : range;

        IDamageable target = null;
        Collider2D targetCol = null;
        float best = float.MaxValue;
        foreach (var hit in Physics2D.CircleCastAll(from, 0.25f, dir, length, enemyMask))
            if (hit.distance < best && hit.collider.TryGetComponent(out IDamageable d))
            {
                best = hit.distance;
                target = d;
                targetCol = hit.collider;
            }
        Vector2 end = targetCol != null ? (Vector2)targetCol.bounds.center : from + dir * length;

        Color c = w.DisplayColor;
        var fx = ArenaFx.Instance;
        if (fx != null)
        {
            fx.Zigzag(from, end, Color.white, c, 0.07f, 0.1f, 0.35f);
            if (target == null) fx.Sparks(end, 5, Color.Lerp(c, Color.white, 0.5f), 4f, 0.15f, 0.07f); // boşlukta ya da duvarda söner
        }
        else ShowArcFallback(from, end, c);

        if (target == null) return;
        float dmg = w.damage * s.damageMultiplier;
        Bullet.ApplyHit(target, dmg, w.colored, w.color, dir, w, shotCounter, 0);
        if (w.chainCount > 0 && target is Enemy e) Bullet.Chain(e, w, dmg, shotCounter);
    }

    // Odada ArenaFx yok: ark düz bir çizgi olarak kısa süre görünür
    private void ShowArcFallback(Vector2 from, Vector2 end, Color c)
    {
        if (arcLine == null)
        {
            arcLine = new GameObject("ArcLine").AddComponent<SpriteRenderer>();
            var proto = bulletPrefab.GetComponent<SpriteRenderer>();
            arcLine.sprite = proto.sprite;
            arcLine.sharedMaterial = proto.sharedMaterial;
            arcLine.sortingOrder = 9;
        }
        arcLine.color = Color.Lerp(c, Color.white, 0.5f);
        Vector2 d = end - from;
        arcLine.transform.position = (from + end) / 2f;
        arcLine.transform.rotation = Quaternion.Euler(0, 0, Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg);
        arcLine.transform.localScale = new Vector3(d.magnitude, 0.08f, 1f);
        arcVisible = 0.06f;
    }

    private void OnDestroy()
    {
        if (beam != null) Destroy(beam.gameObject);
        if (arcLine != null) Destroy(arcLine.gameObject);
        if (chargeBall != null) Destroy(chargeBall.gameObject);
        if (chargeGlow != null) Destroy(chargeGlow.gameObject);
    }

    // Bomba Atar, Güdümlü Roket ve mayın patlaması: kısa süre görünen daire ve parçacıklar.
    // Düşmana isabet ettiyse belirgin titreme ve çok kısa donma, boşlukta hafif titreme (0.33)
    private void ShowExplosion(Vector2 center, float radius, Color color, int hits)
    {
        if (explosionFxPrefab != null)
        {
            var fx = Instantiate(explosionFxPrefab, center, Quaternion.identity);
            fx.transform.localScale = Vector3.one * radius * 2f;
            Color c = color;
            c.a = 0.85f; // çizimli patlama karelerinin içi zaten seyrek
            fx.color = c;
            Destroy(fx.gameObject, hits > 0 ? 0.24f : 0.15f);
            if (hits > 0) fx.transform.localScale *= 1.15f;
        }
        if (explosionParticles != null)
        {
            var ps = Instantiate(explosionParticles, center, Quaternion.identity);
            var main = ps.main;
            main.startColor = color;
            ps.Play();
        }
        Sfx.Play(Sfx.Lib?.explosion, 0.6f);
        if (hits > 0)
        {
            CameraShake.Shake(Mathf.Min(0.32f, 0.22f + 0.03f * hits), 0.2f);
            HitStop.Freeze(0.05f);
        }
        else CameraShake.Shake(0.08f, 0.12f);
    }

    // Namlu parlamasını söndürür, silahı yerine geri getirir.
    private float fireAnim = -1f; // >= 0: ateş karelerinin geçen süresi

    // 0.67: ateş kareleri (tepme, pompa); bitince silahın normal çizimine döner
    private void AnimateGun()
    {
        if (fireAnim < 0f || gunSprite == null || slots.Count == 0) return;
        var w = slots[current].weapon;
        if (w.fireFrames == null || w.fireFrames.Length == 0) { fireAnim = -1f; return; }
        fireAnim += Time.deltaTime;
        int f = Mathf.FloorToInt(fireAnim / Mathf.Max(0.01f, w.fireFrameTime));
        if (f < w.fireFrames.Length && w.fireFrames[f] != null) gunSprite.sprite = w.fireFrames[f];
        else
        {
            fireAnim = -1f;
            if (w.RestSprite != null) gunSprite.sprite = w.RestSprite;
        }
    }

    private void UpdateFeedback()
    {
        AnimateGun();
        if (flashTimer > 0f)
        {
            flashTimer -= Time.deltaTime;
            if (flashTimer <= 0f && muzzleFlash != null) muzzleFlash.enabled = false;
        }
        if (gun != null)
            gun.localPosition = Vector3.MoveTowards(gun.localPosition, gunRest, RecoilReturn * Mathf.Max(kickDistance, RecoilDistance) * Time.deltaTime);
    }
}
