using UnityEngine;
using UnityEngine.InputSystem;

// Arenada kamerayı oyuncunun peşinden götürür (GDD 9.1).
// Kamera bu nesnenin çocuğudur: takip bu nesneyi, sarsıntı çocuğu oynatır.
public class CameraFollow : MonoBehaviour
{
    [SerializeField] private Transform target;
    [SerializeField] private Camera cam;
    [SerializeField] private float smoothTime = 0.12f;   // gecikme: küçüldükçe daha sıkı takip
    [SerializeField] private float lookAhead = 0.2f;      // fareye doğru kayma oranı
    [SerializeField] private float maxLookAhead = 2.5f;   // en fazla kaç birim kayar
    [SerializeField] private Vector2 boundsHalfSize = new Vector2(33f, 21f); // duvarlar dahil arena
    [SerializeField] private Vector2 viewHalfSize = new Vector2(15f, 8.4375f); // 480x270 piksel / 16 / 2

    private Vector3 velocity;

    private void Start()
    {
        if (target != null) transform.position = Clamp(target.position);
    }

    private void LateUpdate()
    {
        if (target == null || cam == null || GamePause.IsPaused) return;

        Vector3 goal = target.position;

        // Nişan alınan yöne doğru biraz kay: önündeki alanı daha çok gör
        if (Mouse.current != null)
        {
            Vector3 mouse = cam.ScreenToWorldPoint(Mouse.current.position.ReadValue());
            Vector2 offset = Vector2.ClampMagnitude((mouse - target.position) * lookAhead, maxLookAhead);
            goal += (Vector3)offset;
        }

        transform.position = Vector3.SmoothDamp(transform.position, Clamp(goal), ref velocity, smoothTime);
    }

    // Görüş alanı arenanın dışına taşmasın
    private Vector3 Clamp(Vector3 p)
    {
        float limX = Mathf.Max(0f, boundsHalfSize.x - viewHalfSize.x);
        float limY = Mathf.Max(0f, boundsHalfSize.y - viewHalfSize.y);
        return new Vector3(Mathf.Clamp(p.x, -limX, limX), Mathf.Clamp(p.y, -limY, limY), -10f);
    }
}
