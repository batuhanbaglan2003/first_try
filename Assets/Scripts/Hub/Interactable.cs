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
    [SerializeField] private GameObject prompt; // nesnenin üstündeki "E" işareti

    private SpriteRenderer sprite;
    private InputAction interactAction;
    private bool playerNear;

    protected virtual void Awake()
    {
        sprite = GetComponent<SpriteRenderer>();
        interactAction = inputActions.FindAction("Player/Interact", throwIfNotFound: true);
    }

    private void OnEnable() => interactAction.Enable();
    private void OnDisable() => interactAction.Disable();

    private void Update()
    {
        // Bir panel (silah ağacı, duraklatma) açıkken odadaki nesneler tepki vermez.
        if (WeaponTreeUI.IsOpen || GamePause.IsPaused)
        {
            SetNear(false);
            return;
        }

        // Mesafe nesnenin merkezine değil kenarına göre ölçülür.
        Vector3 closest = sprite.bounds.ClosestPoint(player.position);
        SetNear(Vector2.Distance(closest, player.position) <= range);

        // WasPressedThisFrame, eylemdeki "Hold" ayarına bakmaz: E'ye basınca hemen çalışır.
        if (playerNear && interactAction.WasPressedThisFrame())
            Interact();
    }

    protected abstract void Interact();

    private void SetNear(bool near)
    {
        playerNear = near;
        if (prompt != null && prompt.activeSelf != near) prompt.SetActive(near);
    }
}
