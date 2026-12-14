using UnityEngine;

/// <summary>
/// Oyuncu çizimini (Player.aseprite) yöne ve duruma göre oynatır; atkı elindeki silahın rengini alır (GDD 14.1).
/// Kare sırası Aseprite etiketleriyle aynıdır: bekleme 0-5, yürüme 6-17, atılma 18-20 (her grupta aşağı, yukarı, yan).
/// </summary>
public class PlayerSprite : MonoBehaviour
{
    private const int Down = 0, Up = 1, Side = 2;
    private const float IdleFrameTime = 0.4f, WalkFrameTime = 0.12f, MoveThreshold = 0.25f;

    [SerializeField] private Sprite[] bodyFrames;  // 21 kare
    [SerializeField] private Sprite[] scarfFrames; // 21 kare, beyaz çizili
    [SerializeField] private SpriteRenderer body;
    [SerializeField] private SpriteRenderer scarf;

    private PlayerController controller;
    private WeaponController weapons;
    private Rigidbody2D rb;
    private Transform gunPivot;
    private SpriteRenderer gun;
    private int dir = Down;
    private bool flip;
    private float timer;
    private int lastState = -1;

    private void Awake()
    {
        controller = GetComponent<PlayerController>();
        weapons = GetComponent<WeaponController>();
        rb = GetComponent<Rigidbody2D>();
        gunPivot = transform.Find("GunPivot");
        gun = gunPivot != null ? gunPivot.GetComponentInChildren<SpriteRenderer>(true) : null;
    }

    private void Update()
    {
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
        if (state == 2) frame = 18 + dir;
        else if (state == 1) frame = 6 + dir * 4 + (int)(timer / WalkFrameTime) % 4;
        else frame = dir * 2 + (int)(timer / IdleFrameTime) % 2;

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
