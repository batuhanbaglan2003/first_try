using UnityEngine;

/// <summary>
/// Oyuncu çizimini (Player.aseprite) yöne ve duruma göre oynatır; atkı elindeki silahın rengini alır (GDD 14.1).
/// Kare sırası Aseprite etiketleriyle aynıdır: bekleme 0-5, yürüme 6-17, atılma 18-20 (her grupta aşağı, yukarı, yan).
/// </summary>
public class PlayerSprite : MonoBehaviour
{
    private const int Down = 0, Up = 1, Side = 2;
    private const float IdleFrameTime = 0.4f, WalkFrameTime = 0.12f, MoveThreshold = 0.25f;

    [SerializeField] private Sprite[] bodyFrames;  // 21 kare (yeni hareketlerle 33: vurulma 21-23, ateş 24-29, atılmanın ikinci karesi 30-32)
    [SerializeField] private Sprite[] scarfFrames; // 21 kare, beyaz çizili
    [SerializeField] private Sprite[] deathBodyFrames;  // 6 kare (PlayerDeath.aseprite)
    [SerializeField] private Sprite[] deathScarfFrames; // 6 kare, beyaz çizili
    [SerializeField] private SpriteRenderer body;
    [SerializeField] private SpriteRenderer scarf;

    private static readonly float[] DeathFrameTimes = { 0.25f, 0.32f, 0.16f, 0.16f, 0.18f, 0.5f };
    // Ölüm animasyonunun süresi: yayın bundan sonra kopar (RunTracker, BossArena)
    public const float DeathTime = 1.57f;

    private PlayerController controller;
    private WeaponController weapons;
    private Rigidbody2D rb;
    private Transform gunPivot;
    private SpriteRenderer gun;
    private int dir = Down;
    private bool flip;
    private float timer;
    private int lastState = -1;
    private bool playingDeath;
    private float hurtTime = -10f;
    private PlayerHealth health;
    const float HurtShow = 0.3f, ShootShow = 0.15f, ShootFrameTime = 0.07f, DashFrameTime = 0.06f;
    private float deathTimer;

    public bool HasDeathAnim => deathBodyFrames != null && deathBodyFrames.Length > 0;

    public void PlayDeath()
    {
        if (!HasDeathAnim) return;
        playingDeath = true;
        deathTimer = 0f;
        if (gun != null) gun.enabled = false;
        if (body != null) body.sortingOrder += 20; // kalabalığın altında kalmasın
        if (scarf != null)
            scarf.color = weapons != null && weapons.Weapon != null ? weapons.Weapon.DisplayColor : Color.white;
        ApplyDeathFrame(0);
    }

    private void ApplyDeathFrame(int idx)
    {
        if (idx >= deathBodyFrames.Length)
        {
            if (body != null) body.enabled = false;
            if (scarf != null) scarf.enabled = false;
            return;
        }
        if (body != null)
        {
            body.enabled = deathBodyFrames[idx] != null;
            body.sprite = deathBodyFrames[idx];
            body.flipX = flip;
        }
        if (scarf != null)
        {
            Sprite s = deathScarfFrames != null && idx < deathScarfFrames.Length ? deathScarfFrames[idx] : null;
            scarf.enabled = s != null;
            scarf.sprite = s;
            scarf.flipX = flip;
            if (body != null) scarf.sortingOrder = body.sortingOrder + 1;
        }
    }

    private void Awake()
    {
        controller = GetComponent<PlayerController>();
        weapons = GetComponent<WeaponController>();
        rb = GetComponent<Rigidbody2D>();
        gunPivot = transform.Find("GunPivot");
        gun = gunPivot != null ? gunPivot.GetComponentInChildren<SpriteRenderer>(true) : null;
        health = GetComponent<PlayerHealth>();
    }

    private void OnEnable() { if (health != null) health.Hurt += OnHurt; }
    private void OnDisable() { if (health != null) health.Hurt -= OnHurt; }
    private void OnHurt() => hurtTime = Time.time;

    private void Update()
    {
        if (playingDeath)
        {
            deathTimer += Time.unscaledDeltaTime;
            float acc = 0f;
            int idx = deathBodyFrames.Length - 1; // son kare (yerdeki atkı) sahne değişene kadar kalır
            for (int i = 0; i < deathBodyFrames.Length; i++)
            {
                acc += i < DeathFrameTimes.Length ? DeathFrameTimes[i] : 0.15f;
                if (deathTimer < acc) { idx = i; break; }
            }
            ApplyDeathFrame(idx);
            return;
        }

        if (bodyFrames == null || bodyFrames.Length < 21) return;

        Vector2 vel = rb != null ? rb.linearVelocity : Vector2.zero;
        bool moving = vel.sqrMagnitude > MoveThreshold * MoveThreshold;

        // Bakış yönü: silah açıksa fareye, değilse yürüdüğü yöne
        Vector2 look;
        if (gunPivot != null && gunPivot.gameObject.activeInHierarchy && weapons != null && weapons.enabled)
        {
            float a = gunPivot.eulerAngles.z * Mathf.Deg2Rad;
            look = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
        }
        else look = moving ? vel : Vector2.zero;
        if (look.sqrMagnitude > 0.0001f)
        {
            if (Mathf.Abs(look.x) >= Mathf.Abs(look.y) * 0.9f) { dir = Side; flip = look.x < 0f; }
            else { dir = look.y > 0f ? Up : Down; flip = false; }
        }

        int state = controller != null && controller.IsDashing ? 2 : moving ? 1 : 0;
        if (state != lastState) { timer = 0f; lastState = state; }
        timer += Time.deltaTime;

        int frame;
        if (state == 2) frame = (bodyFrames.Length >= 33 && (int)(timer / DashFrameTime) % 2 == 1 ? 30 : 18) + dir;
        else if (state == 1) frame = 6 + dir * 4 + (int)(timer / WalkFrameTime) % 4;
        else frame = dir * 2 + (int)(timer / IdleFrameTime) % 2;
        // Yeni hareketler: vurulma (her durumda) ve dururken ateş etme
        if (bodyFrames.Length >= 30 && state != 2)
        {
            if (Time.time - hurtTime < HurtShow) frame = 21 + dir;
            else if (state == 0 && weapons != null && Time.time - weapons.LastFireTime < ShootShow)
                frame = 24 + dir * 2 + (int)((Time.time - weapons.LastFireTime) / ShootFrameTime) % 2;
        }

        body.sprite = bodyFrames[frame];
        body.flipX = flip;
        if (scarf != null)
        {
            scarf.sprite = scarfFrames != null && frame < scarfFrames.Length ? scarfFrames[frame] : null;
            scarf.flipX = flip;
            scarf.color = weapons != null && weapons.Weapon != null ? weapons.Weapon.DisplayColor : Color.white;
            scarf.sortingOrder = body.sortingOrder + 1;
        }
        // Yukarı bakarken silah sırtın arkasında kalır
        if (gun != null) gun.sortingOrder = dir == Up ? body.sortingOrder - 1 : body.sortingOrder + 2;
    }
}
