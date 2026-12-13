using UnityEngine;
using UnityEngine.InputSystem;

// Oyuncunun WASD ile hareketi. Fizik Rigidbody2D üzerinden yapılır,
// böylece duvarlardan geçilmez.
[RequireComponent(typeof(Rigidbody2D))]
public class PlayerController : MonoBehaviour
{
    [SerializeField] private InputActionAsset inputActions;
    [SerializeField] private float moveSpeed = 5f; // GDD 5: 5 birim/sn

    private Rigidbody2D body;
    private InputAction moveAction;
    private Vector2 moveInput;

    private void Awake()
    {
        body = GetComponent<Rigidbody2D>();
        moveAction = inputActions.FindAction("Player/Move", throwIfNotFound: true);
    }

    private void OnEnable() => moveAction.Enable();
    private void OnDisable() => moveAction.Disable();

    private void Update()
    {
        moveInput = moveAction.ReadValue<Vector2>();
    }

    private void FixedUpdate()
    {
        // Çaprazda daha hızlı gitmesin diye uzunluğu en fazla 1 yapıyoruz.
        body.linearVelocity = Vector2.ClampMagnitude(moveInput, 1f) * moveSpeed;
    }
}
