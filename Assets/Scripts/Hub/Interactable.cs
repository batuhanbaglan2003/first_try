using UnityEngine;
using UnityEngine.InputSystem;

// Odada E ile etkileşilen nesnelerin ortak kısmı (GDD 12):
// oyuncu nesneye 1 birim yaklaşınca üstünde "E" belirir, E'ye basınca Interact çalışır.
[RequireComponent(typeof(SpriteRenderer))]
public abstract class Interactable : MonoBehaviour
{
    [SerializeField] private InputActionAsset inputActions;
    [SerializeField] private Transform player;
    [SerializeField] private float range = 1f;

    private SpriteRenderer sprite;
    private InputAction interactAction;
    private Camera cam;
    private bool playerNear;

    protected virtual void Awake()
    {
        sprite = GetComponent<SpriteRenderer>();
        interactAction = inputActions.FindAction("Player/Interact", throwIfNotFound: true);
        cam = Camera.main;
    }

    private void OnEnable() => interactAction.Enable();
    private void OnDisable() => interactAction.Disable();

    private void Update()
    {
        // Bir panel (silah ağacı) açıkken odadaki nesneler tepki vermez.
        if (WeaponTreeUI.IsOpen)
        {
            playerNear = false;
            return;
        }

        // Mesafe nesnenin merkezine değil kenarına göre ölçülür.
        Vector3 closest = sprite.bounds.ClosestPoint(player.position);
        playerNear = Vector2.Distance(closest, player.position) <= range;

        // WasPressedThisFrame, eylemdeki "Hold" ayarına bakmaz: E'ye basınca hemen çalışır.
        if (playerNear && interactAction.WasPressedThisFrame())
            Interact();
    }

    protected abstract void Interact();

    // GEÇİCİ: "E" işareti, çizimler gelene kadar yazıyla.
    private void OnGUI()
    {
        if (!playerNear || cam == null) return;
        Vector3 top = cam.WorldToScreenPoint(new Vector3(transform.position.x, sprite.bounds.max.y + 0.5f, 0));
        var style = new GUIStyle(GUI.skin.box) { fontSize = 24, alignment = TextAnchor.MiddleCenter };
        style.normal.textColor = Color.white;
        GUI.Label(new Rect(top.x - 20, Screen.height - top.y - 20, 40, 40), "E", style);
    }
}
