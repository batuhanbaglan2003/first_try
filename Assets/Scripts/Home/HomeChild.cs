using UnityEngine;
using UnityEngine.InputSystem;

// Çocuğun evdeki hâli (5d): silahı yok. Gerçek evde yalnız yürür, öbür boyutta hızlıdır ve atılır. Pivotu ayağındadır,
// eşyaların önünden ya da arkasından geçtiği ayağının yerinden anlaşılır (HomeRoom.Order).
[RequireComponent(typeof(Rigidbody2D), typeof(SpriteRenderer))]
public class HomeChild : MonoBehaviour
{
    public const int Down = 0, Up = 1, Side = 2;
    private const float IdleFrameTime = 0.5f, WalkStep = 0.42f, SitFrameTime = 0.7f; // WalkStep: bir karede alınan yol
    private const float DashDistance = 3.5f, DashTime = 0.15f, DashCooldown = 0.5f, GhostInterval = 0.03f;

    [SerializeField] private InputActionAsset inputActions;
    [SerializeField] private float moveSpeed = 5.5f;
    [SerializeField] private bool canDash; // öbür boyut
    [SerializeField] private Sprite[] frames;    // PlayerHome: bekleme 0-5, taşıma 18-35
    [SerializeField] private Sprite[] walk;      // HomeWalk: yan 0-5, aşağı 6-9, yukarı 10-13
    [SerializeField] private Sprite[] sitFrames; // HomeSit: 2 kare

    private Rigidbody2D body;
    private Collider2D feet;
    private SpriteRenderer sprite;
    private InputAction moveAction;
    private Vector2 input;
    private int dir = Down;
    private bool moving, sitting;
    private float timer, walked, dashTimer, cooldownTimer, ghostTimer;
    private Vector2 dashDir;
    private bool dashQueued;

    private void Awake()
    {
        body = GetComponent<Rigidbody2D>();
        feet = GetComponent<Collider2D>();
        sprite = GetComponent<SpriteRenderer>();
        moveAction = inputActions.FindAction("Player/Move", throwIfNotFound: true);
    }

    private void OnEnable() => moveAction.Enable();
    private void OnDisable()
    {
        moveAction.Disable();
        StopDash();
    }

    private void StopDash()
    {
        dashTimer = 0f;
        dashQueued = false;
    }

    public Vector2 MoveInput => input;

    // Ara sahnede kendiliğinden yürüyüş; sıfırsa durur
    public Vector2 Script { get; set; }
    // Paketi kucağında taşır (açılış)
    public bool Carrying { get; set; }
    public int Dir => dir;

    private int lastFoot;

    // Başka odaya geçirir; tuş basılıysa yürümeye devam eder
    public void Warp(Vector2 to)
    {
        StopDash();
        transform.position = to;
        body.position = to;
    }

    // Ara sahnede baktığı yön
    public void Face(int to, bool left = false)
    {
        dir = to;
        sprite.flipX = left;
    }

    // Mindere oturur: yeri sabitlenir, yürüyemez
    public void Sit(Vector2 seat)
    {
        sitting = true;
        Sfx.Play(Sfx.Lib?.cushion);
        timer = 0f;
        StopDash();
        body.linearVelocity = Vector2.zero;
        body.simulated = false;
        transform.position = seat;
    }

    // Kalkar ve minderin önünde ayakta durur
    public void Stand(Vector2 at)
    {
        sitting = false;
        timer = 0f;
        dir = Up;
        transform.position = at;
        body.position = at;
        body.simulated = true;
    }

    private void Update()
    {
        bool frozen = sitting || HomeReturn.Busy || RunSummary.Busy || HomeGuide.Busy || HomeCargo.Busy || HubPanels.AnyOpen || GamePause.IsPaused;
        input = frozen ? Script : Vector2.ClampMagnitude(moveAction.ReadValue<Vector2>(), 1f);
        bool nowMoving = input.sqrMagnitude > 0.01f;
        if (nowMoving != moving) { moving = nowMoving; timer = 0f; }
        timer += Time.deltaTime;
        walked = moving ? walked + input.magnitude * moveSpeed * Time.deltaTime : 0f;
        if (canDash) UpdateDash(frozen);

        if (sitting) sprite.sprite = sitFrames[(int)(timer / SitFrameTime) % sitFrames.Length];
        else
        {
            if (moving)
            {
                if (Mathf.Abs(input.x) >= Mathf.Abs(input.y) * 0.9f) { dir = Side; sprite.flipX = input.x < 0f; }
                else { dir = input.y > 0f ? Up : Down; sprite.flipX = false; }
            }
            int step = (int)(walked / WalkStep);
            // Ayak yere değdikçe: yandan altı karede iki, önden dört karede iki adım
            int foot = step / (dir == Side && !Carrying ? 3 : 2);
            if (moving && foot != lastFoot && walked > 0f && foot > 0) Sfx.PlayVaried(Sfx.Lib?.step, 0.6f, 0.08f);
            lastFoot = foot;
            if (Carrying) sprite.sprite = frames[moving ? 24 + dir * 4 + step % 4 : 18 + dir * 2 + (int)(timer / IdleFrameTime) % 2];
            else sprite.sprite = !moving ? frames[dir * 2 + (int)(timer / IdleFrameTime) % 2]
                : walk[dir == Side ? step % 6 : (dir == Down ? 6 : 10) + step % 4];
        }
        if (sitting) sprite.flipX = false;
        sprite.sortingOrder = HomeRoom.Order(transform.position.y);
    }

    // Boşluk ya da sağ tık: gidilen yöne, duruyorsa baktığı yöne atılır
    private void UpdateDash(bool frozen)
    {
        cooldownTimer -= Time.deltaTime;
        if (frozen) { StopDash(); return; }
        bool pressed = (Keyboard.current != null && Keyboard.current.spaceKey.wasPressedThisFrame)
                    || (Mouse.current != null && Mouse.current.rightButton.wasPressedThisFrame);
        if (pressed && cooldownTimer <= 0f && dashTimer <= 0f) dashQueued = true;
        if (dashTimer <= 0f) return;
        ghostTimer -= Time.deltaTime;
        if (ghostTimer > 0f) return;
        ghostTimer = GhostInterval;
        DashGhost.Spawn(sprite, transform.position);
    }

    private void FixedUpdate()
    {
        if (sitting) return;
        if (dashQueued)
        {
            dashQueued = false;
            dashDir = input.sqrMagnitude > 0.01f ? input.normalized
                : dir == Side ? (sprite.flipX ? Vector2.left : Vector2.right) : dir == Up ? Vector2.up : Vector2.down;
            dashTimer = DashTime;
            cooldownTimer = DashCooldown;
            ghostTimer = 0f;
            Sfx.Play(Sfx.Lib?.dash, 0.6f);
        }
        if (dashTimer > 0f)
        {
            dashTimer -= Time.fixedDeltaTime;
            body.linearVelocity = dashDir * (DashDistance / DashTime);
        }
        else body.linearVelocity = input * moveSpeed;
    }
}
