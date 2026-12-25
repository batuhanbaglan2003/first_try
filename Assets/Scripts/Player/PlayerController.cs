using UnityEngine;
using UnityEngine.InputSystem;

// Oyuncunun WASD ile hareketi ve atılması (GDD 5). Fizik Rigidbody2D üzerinden yapılır,
// böylece duvarlardan geçilmez.
[RequireComponent(typeof(Rigidbody2D))]
public class PlayerController : MonoBehaviour
{
    [SerializeField] private InputActionAsset inputActions;
    [SerializeField] private float moveSpeed = 5f; // GDD 5: 5 birim/sn

    [Header("Atılma (GDD 5)")]
    [SerializeField] private float dashDistance = 3.5f;
    [SerializeField] private float dashTime = 0.15f;
    [SerializeField] private float dashCooldown = 0.9f;
    [SerializeField] private float ghostInterval = 0.03f; // arkada kalan izlerin sıklığı

    // Hız yükseltmesi (GDD 7.3). PlayerLoadout ayarlar.
    public float SpeedMultiplier { get; set; } = 1f;

    // Atılma yükseltmesi (GDD 7.3): bekleme süresinden düşülen saniye. PlayerLoadout ayarlar.
    public float DashCooldownReduction { get; set; }
    private float DashCooldown => Mathf.Max(0.2f, dashCooldown - DashCooldownReduction);

    // Atılırken hasar alınmaz (PlayerHealth bakar).
    public bool IsDashing => dashTimer > 0f;
    // 0: yeni atıldı, 1: tekrar atılabilir (HUD çubuğu için)
    public float DashReady => 1f - Mathf.Clamp01(cooldownTimer / DashCooldown);

    private Rigidbody2D body;
    private Collider2D hitbox;
    private SpriteRenderer sprite;
    private Camera cam;
    private InputAction moveAction;
    private Vector2 moveInput;
    private Vector2 dashDir;
    private float dashTimer;
    private float cooldownTimer;
    private float ghostTimer;
    private bool dashQueued;
    private int passThroughMask; // atılırken içinden geçilenler

    private void Awake()
    {
        body = GetComponent<Rigidbody2D>();
        hitbox = GetComponent<Collider2D>();
        sprite = GetComponent<SpriteRenderer>();
        cam = Camera.main;
        moveAction = inputActions.FindAction("Player/Move", throwIfNotFound: true);
        passThroughMask = LayerMask.GetMask("Enemy", "EnemyBullet");
    }

    private void OnEnable() => moveAction.Enable();
    private void OnDisable()
    {
        moveAction.Disable();
        EndDash();
        if (body != null) body.linearVelocity = Vector2.zero; // kapatılınca kaymaya devam etmesin
    }

    private void Update()
    {
        moveInput = moveAction.ReadValue<Vector2>();
        if (GamePause.IsPaused) return;

        cooldownTimer -= Time.deltaTime;
        bool pressed = (Keyboard.current != null && Keyboard.current.spaceKey.wasPressedThisFrame)
                    || (Mouse.current != null && Mouse.current.rightButton.wasPressedThisFrame);
        if (pressed && cooldownTimer <= 0f && dashTimer <= 0f) dashQueued = true;

        if (dashTimer > 0f)
        {
            ghostTimer -= Time.deltaTime;
            if (ghostTimer <= 0f)
            {
                ghostTimer = ghostInterval;
                DashGhost.Spawn(sprite, transform.position);
            }
        }
    }

    // Pompalı gibi silahların geri tepmesi: hareket hızına eklenen, hızla sönen itme
    private Vector2 recoil;
    public void Recoil(Vector2 velocity) => recoil += velocity;

    private void FixedUpdate()
    {
        if (dashQueued)
        {
            dashQueued = false;
            StartDash();
        }

        if (dashTimer > 0f)
        {
            dashTimer -= Time.fixedDeltaTime;
            body.linearVelocity = dashDir * (dashDistance / dashTime);
            if (dashTimer <= 0f) EndDash();
            return;
        }

        // Çaprazda daha hızlı gitmesin diye uzunluğu en fazla 1 yapıyoruz.
        body.linearVelocity = Vector2.ClampMagnitude(moveInput, 1f) * moveSpeed * SpeedMultiplier + recoil + ArenaPieces.PushAt(body.position) + FinalBoss.Flow;
        recoil = Vector2.MoveTowards(recoil, Vector2.zero, 60f * Time.fixedDeltaTime);
    }

    private void StartDash()
    {
        // Hareket tuşuna basılıyorsa o yöne, yoksa nişan yönüne
        dashDir = moveInput;
        if (dashDir.sqrMagnitude < 0.01f && cam != null && Mouse.current != null)
            dashDir = (Vector2)(cam.ScreenToWorldPoint(CrtEffect.CorrectScreenPoint(Mouse.current.position.ReadValue())) - transform.position);
        if (dashDir.sqrMagnitude < 0.0001f) dashDir = Vector2.right;
        dashDir.Normalize();

        dashTimer = dashTime;
        cooldownTimer = DashCooldown;
        ghostTimer = 0f;
        hitbox.excludeLayers = passThroughMask; // düşmanların ve mermilerin içinden geçer
        Sfx.Play(Sfx.Lib?.dash, 0.6f);
    }

    private void EndDash()
    {
        dashTimer = 0f;
        if (hitbox != null) hitbox.excludeLayers = 0;
    }
}
