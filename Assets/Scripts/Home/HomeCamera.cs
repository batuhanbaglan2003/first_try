using UnityEngine;

// Evde kamera: çocuğu izler, oda dışına taşmaz; TV'ye oturunca ekrana yaklaşır.
[RequireComponent(typeof(Camera))]
public class HomeCamera : MonoBehaviour
{
    [SerializeField] private Transform target;
    [SerializeField] private float viewHeight = 11f; // görünen yükseklik (birim), tam piksele yuvarlanır
    [SerializeField] private float lookUp = 2f;      // çocuğun üst tarafı daha çok görünsün (TV orada)
    [SerializeField] private float smoothTime = 0.18f;
    [SerializeField] private Vector2 roomHalfSize = new Vector2(10.375f, 7.5f);

    private Camera cam;
    private Vector3 velocity, focusFrom, focusTo;
    private float sizeFrom, sizeTo, focusTime, focusTimer;
    private bool focused;

    private bool placed;
    private Vector2 roomCenter;

    // Görünen alan: TV camı açıkken ekranın ağzı, kapalıyken bütün ekran
    private static Rect View => CrtEffect.Instance != null && CrtEffect.Instance.isActiveAndEnabled ? CrtEffect.Opening : new Rect(0f, 0f, 1f, 1f);

    // Verilen yer görünen alanın ortasına gelsin
    private Vector3 Centered(Vector2 p, float size)
    {
        Rect o = View;
        return new Vector3(p.x - (o.center.x - 0.5f) * size * 2f * cam.aspect, p.y - (o.center.y - 0.5f) * size * 2f, -10f);
    }

    // Başka odaya geçince kamera orada, çocuğun üstünde başlar
    public void SetRoom(Vector2 center, Vector2 halfSize)
    {
        roomCenter = center;
        roomHalfSize = halfSize;
        velocity = Vector3.zero;
        placed = false;
    }

    public bool Moving => focusTimer < focusTime;

    // Bir çizim pikseli ekranda tam sayı kadar piksel kaplasın
    private float FollowSize
    {
        get
        {
            int zoom = Mathf.Max(1, Mathf.RoundToInt(Screen.height / (viewHeight * 16f)));
            return Screen.height / (32f * zoom);
        }
    }

    private void Awake() => cam = GetComponent<Camera>();

    // Verilen yere yaklaşır; height: ekranda görünecek yükseklik (birim)
    public void Focus(Vector2 point, float height, float time)
    {
        focused = true;
        float size = height * 0.5f / View.height;
        Begin(Centered(point, size), size, time);
    }

    // Yakınlığı değiştirmeden odanın verilen yerine bakar
    public void Look(Vector2 point, float time)
    {
        focused = true;
        Begin(Clamp(point - Vector2.up * lookUp), FollowSize, time);
    }

    // Odayı enine sığdırarak gösterir (ara sahne); yakınlık yine tam sayıdır
    public void Wide(Vector2 point, float time) => Wide(point, time, roomHalfSize.x * 2f);
    // width: ekrana sığacak en (birim); uzun sokakta yalnız evin önü
    public void Wide(Vector2 point, float time, float width)
    {
        focused = true;
        int zoom = Mathf.Max(1, Mathf.CeilToInt(Screen.width / (width * 16f)));
        float size = Screen.height / (32f * zoom);
        Begin(Clamp(point - Vector2.up * lookUp, size), size, time);
    }

    public void Release(float time)
    {
        Begin(Clamp(target.position), FollowSize, time);
        focused = false;
    }

    // Kapının arkasından gelen vuruş: ara sahnede bakılan yer kısaca sarsılır
    public System.Collections.IEnumerator Knock()
    {
        while (Moving) yield return null;
        Vector3 home = transform.position;
        for (int i = 0; i < 6; i++)
        {
            transform.position = home + new Vector3(0f, (i % 2 == 0 ? 2f : -1f) / 16f, 0f);
            for (float t = 0f; t < 0.045f; t += Time.deltaTime) yield return null;
        }
        transform.position = home;
    }

    private void Begin(Vector3 to, float size, float time)
    {
        focusFrom = transform.position;
        sizeFrom = cam.orthographicSize;
        focusTo = to;
        sizeTo = size;
        focusTime = time;
        focusTimer = 0f;
        velocity = Vector3.zero;
    }

    private void LateUpdate()
    {
        if (Moving)
        {
            focusTimer += Time.deltaTime;
            float t = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(focusTimer / focusTime));
            // Boy oransal değişir: yaklaşma baştan sona aynı hızda hissedilir
            float size = sizeFrom * Mathf.Pow(sizeTo / sizeFrom, t);
            float k = Mathf.Approximately(sizeFrom, sizeTo) ? t : (sizeFrom - size) / (sizeFrom - sizeTo);
            cam.orthographicSize = size;
            transform.position = Vector3.Lerp(focusFrom, focusTo, k);
            return;
        }
        if (focused) return;
        cam.orthographicSize = FollowSize;
        if (!placed)
        {
            placed = true;
            transform.position = Clamp(target.position);
            return;
        }
        transform.position = Vector3.SmoothDamp(transform.position, Clamp(target.position), ref velocity, smoothTime);
    }

    private Vector3 Clamp(Vector3 p) => Clamp(p, FollowSize);
    private Vector3 Clamp(Vector3 p, float size)
    {
        float h = size * View.height, w = size * cam.aspect * View.width;
        float x = Mathf.Max(0f, roomHalfSize.x - w), y = Mathf.Max(0f, roomHalfSize.y - h);
        return Centered(new Vector2(Mathf.Clamp(p.x, roomCenter.x - x, roomCenter.x + x),
            Mathf.Clamp(p.y + lookUp, roomCenter.y - y, roomCenter.y + y)), size);
    }
}
