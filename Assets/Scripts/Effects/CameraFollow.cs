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
            Vector3 mouse = cam.ScreenToWorldPoint(CrtEffect.CorrectScreenPoint(Mouse.current.position.ReadValue()));
            Vector2 offset = Vector2.ClampMagnitude((mouse - target.position) * lookAhead, maxLookAhead);
            goal += (Vector3)offset;
        }

        transform.position = Vector3.SmoothDamp(transform.position, Clamp(goal), ref velocity, smoothTime);
    }

    // Görüş alanı arenanın dışına taşmasın. 0.69: TV'li CRT modunda görünen alan ekranın yalnızca bir kısmı (alt panel kasanın
    // içinde): hedef o alanın ortasında tutulur, sınırlar da o alana göre hesaplanır.
    private Vector3 Clamp(Vector3 p)
    {
        Rect o = CrtEffect.Opening;
        Vector2 view = viewHalfSize * 2f;
        p.x -= (o.center.x - 0.5f) * view.x;
        p.y -= (o.center.y - 0.5f) * view.y;
        float Lim(float v, float b, float lo, float hi, float size)
        {
            float min = -b + (0.5f - lo) * size, max = b - (hi - 0.5f) * size;
            return min > max ? (min + max) * 0.5f : Mathf.Clamp(v, min, max);
        }
        return new Vector3(Lim(p.x, boundsHalfSize.x, o.xMin, o.xMax, view.x), Lim(p.y, boundsHalfSize.y, o.yMin, o.yMax, view.y), -10f);
    }
}
