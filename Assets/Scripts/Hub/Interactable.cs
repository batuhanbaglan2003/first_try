using UnityEngine;
using UnityEngine.InputSystem;

// Odada E ile etkileşilen nesnelerin ortak kısmı (GDD 12):
// oyuncu nesneye 1 birim yaklaşınca üstünde "E" belirir, E'ye basınca Interact çalışır.
// E basılı tutulunca WhileHeld her karede, bırakınca HoldEnded bir kez çalışır (tüpe yükleme için).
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
    private bool holding;

    protected Transform Player => player;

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
            EndHold();
            return;
        }

        // Mesafe nesnenin merkezine değil kenarına göre ölçülür.
        Vector3 closest = sprite.bounds.ClosestPoint(player.position);
        SetNear(Vector2.Distance(closest, player.position) <= range && CanReach());

        // WasPressedThisFrame, eylemdeki "Hold" ayarına bakmaz: E'ye basınca hemen çalışır.
        if (playerNear && interactAction.WasPressedThisFrame())
            Interact();

        if (playerNear && interactAction.IsPressed())
        {
            holding = true;
            WhileHeld(Time.deltaTime);
        }
        else EndHold();
    }

    protected abstract void Interact();
    protected virtual void WhileHeld(float deltaTime) { }
    protected virtual void HoldEnded() { }
    protected virtual void NearChanged(bool near) { }
    // Ek koşul: örn. yan yana tüplerde sadece önünde durulan tüp
    protected virtual bool CanReach() => true;

    private void EndHold()
    {
        if (!holding) return;
        holding = false;
        HoldEnded();
    }

    private void SetNear(bool near)
    {
        if (playerNear != near) NearChanged(near);
        playerNear = near;
        if (prompt != null && prompt.activeSelf != near) prompt.SetActive(near);
    }
}
