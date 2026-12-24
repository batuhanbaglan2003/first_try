using UnityEngine;
using UnityEngine.InputSystem;

// Odada E ile etkileşilen nesnelerin ortak kısmı (GDD 12):
// oyuncu nesneye 1 birim yaklaşınca üstünde "E" belirir, E'ye basınca Interact çalışır.
// E basılı tutulunca WhileHeld her karede, bırakınca HoldEnded bir kez çalışır (tüpe yükleme için).
// Birden fazla nesne menzildeyse sadece oyuncuya en yakın olan tepki verir (yan yana standlar).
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
    private float distance = float.PositiveInfinity; // menzilde değilse sonsuz

    private static readonly System.Collections.Generic.List<Interactable> all = new System.Collections.Generic.List<Interactable>();

    protected Transform Player => player;
    public bool Near => playerNear; // "E" görünüyor

    protected virtual void Awake()
    {
        sprite = GetComponent<SpriteRenderer>();
        interactAction = inputActions.FindAction("Player/Interact", throwIfNotFound: true);
    }

    private void OnEnable()
    {
        interactAction.Enable();
        all.Add(this);
    }

    private void OnDisable()
    {
        interactAction.Disable();
        all.Remove(this);
        distance = float.PositiveInfinity;
    }

    // Menzildeki nesnelerin en yakını mı (eşitlikte ikisi de sayılır, aynı yerde iki nesne olmaz)
    private bool IsNearest()
    {
        foreach (var other in all)
            if (other != this && other.distance < distance) return false;
        return true;
    }

    private void Update()
    {
        // Bir panel (silah ağacı, duraklatma) açıkken odadaki nesneler tepki vermez.
        if (HubPanels.AnyOpen || GamePause.IsPaused || HomeReturn.Busy || RunSummary.Busy || HomeGuide.Busy || HomeCargo.Busy || (HomeGuide.Exploring && !WorksAlone))
        {
            distance = float.PositiveInfinity;
            SetNear(false);
            EndHold();
            return;
        }

        // Mesafe nesnenin merkezine değil kenarına göre ölçülür.
        Vector3 closest = ClosestPoint(player.position);
        float d = Vector2.Distance(closest, player.position);
        distance = d <= range && CanReach() ? d : float.PositiveInfinity;
        SetNear(!float.IsPositiveInfinity(distance) && IsNearest());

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

    // Nesnenin oyuncuya en yakın noktası; duvardaki eşya için yerdeki alanı verilir (HomeToy)
    protected virtual Vector3 ClosestPoint(Vector3 from) => sprite.bounds.ClosestPoint(from);
    protected abstract void Interact();
    protected virtual void WhileHeld(float deltaTime) { }
    protected virtual void HoldEnded() { }
    protected virtual void NearChanged(bool near) { }
    // Ek koşul: örn. yan yana tüplerde sadece önünde durulan tüp
    protected virtual bool CanReach() => true;
    // Pilot gelmeden önceki keşifte de çalışır mı (oyuncak, dış kapı)
    protected virtual bool WorksAlone => false;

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
