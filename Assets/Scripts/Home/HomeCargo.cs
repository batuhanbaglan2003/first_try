using System;
using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;

// Açılış (GDD 1.1), gerçek ev: kargo aracı gelir, kurye paketi kapıya bırakıp gider. Çocuk çıkar, paketi alır,
// odasına taşır, kaseti konsola takar. Adım kayda yazılır, yarıda kalan açılış kaldığı yerden sürer.
[DefaultExecutionOrder(100)] // HomeRoom ışığı kurduktan sonra
public class HomeCargo : MonoBehaviour
{
    // Kayıttaki adımlar
    public const int Delivery = 0, Carry = 1, Placed = 2, Done = 3;

    [SerializeField] private HomeChild child;
    [SerializeField] private HomeCamera cam;
    [SerializeField] private HomeHouse house;
    [SerializeField] private SpriteRenderer van, courier, door, ring;
    [SerializeField] private Sprite[] vanFrames;     // 0-4 tekerlek, 5 şoförsüz
    [SerializeField] private Sprite[] courierFrames; // yandan paketli 0-1, arkadan paketli 2-6, arkadan 7-11, önden 12-15, yandan 16-17
    [SerializeField] private Sprite[] doorFrames, ringFrames;
    [SerializeField] private HomeParcel parcel, drop; // kapının önündeki paket, TV'nin yanındaki yeri
    [SerializeField] private SpriteRenderer shelfBox; // sehpanın solu: kutu yok ya da kapalı; gizlenince odanın açık kutusu görünür
    [SerializeField] private Sprite noBox, closedBox;
    [SerializeField] private GameObject emptyConsole;
    [SerializeField] private GameObject gameScreen, tvLight; // TV'nin görüntüsü (açılış bitmişse) ve ışığı
    [SerializeField] private HomePull pull;
    [SerializeField] private Vector2 yard;            // ev önü tuvalinin sol üst köşesi (dünya)
    [SerializeField] private Vector2 hallStart;

    private const int YardRoom = 2, HallRoom = 1;
    private const float VanStop = 236f, FastRate = 3f;

    public static HomeCargo Current { get; private set; }
    private static bool busy;
    public static bool Busy => busy || HomePull.Playing;
    public static int Step => GameState.Instance.Data.introStep;
    public static bool Playing => Current != null && Step < Done;
    public static bool Waiting => Current != null && Step < Placed;  // kaset daha takılmadı
    public static bool Carrying => Current != null && Step == Carry;

    private SpriteRenderer kid;

    private static bool Fast => Keyboard.current != null && (Keyboard.current.eKey.isPressed || Keyboard.current.spaceKey.isPressed);
    private static float Delta => Time.deltaTime * (Fast ? FastRate : 1f);

    // Tuval pikseli → dünya
    private Vector3 At(float x, float y) => new Vector3(yard.x + Mathf.Round(x) / 16f, yard.y - Mathf.Round(y) / 16f, 0f);

    private void Awake()
    {
        Current = this;
        busy = Step == Delivery;
        kid = child.GetComponent<SpriteRenderer>();
    }

    private void OnDestroy()
    {
        if (Current != this) return;
        Current = null;
        busy = false;
    }

    private void Start()
    {
        van.gameObject.SetActive(false);
        courier.gameObject.SetActive(false);
        ring.gameObject.SetActive(false);
        door.enabled = false;
        parcel.Picture.enabled = false;
        drop.Picture.enabled = false;
        parcel.Used += Take;
        drop.Used += () => StartCoroutine(Drop());
        bool inserted = Step >= Placed;
        emptyConsole.SetActive(!inserted);
        ShowScreen(inserted);
        shelfBox.enabled = !inserted;
        shelfBox.sprite = noBox;
        if (Step == Carry)
        {
            child.Carrying = true;
            house.Enter(HallRoom, hallStart);
        }
        else if (Step == Delivery) StartCoroutine(Deliver());
    }

    // Duraklatma menüsünden: doğruca öbür boyuta
    public void Skip()
    {
        StopAllCoroutines();
        GameState.Instance.SetIntroStep(Done);
        SceneLoader.LoadHome();
    }

    // Çocuk mindere oturdu
    public void Enter() => StartCoroutine(pull.Play());

    private void ShowScreen(bool on)
    {
        gameScreen.SetActive(on && Step >= Done);
        tvLight.SetActive(on);
        pull.Snow(on && Step < Done);
    }

    private void Take()
    {
        Sfx.Play(Sfx.Lib?.uiClick);
        parcel.Picture.enabled = false;
        child.Carrying = true;
        GameState.Instance.SetIntroStep(Carry);
    }

    // Paket TV'nin yanına konur, açılır; kaset konsola girer, ekran yanar
    private IEnumerator Drop()
    {
        busy = true;
        child.Carrying = false;
        child.Face(HomeChild.Up);
        shelfBox.sprite = closedBox;
        Sfx.Play(Sfx.Lib?.uiClick);
        yield return Wait(0.7f);
        shelfBox.enabled = false;
        Sfx.Play(Sfx.Lib?.exitOpen, 0.4f);
        yield return Wait(0.8f);
        emptyConsole.SetActive(false);
        Sfx.Play(Sfx.Lib?.uiClick);
        yield return Wait(0.5f);
        for (int i = 0; i < 2; i++)
        {
            ShowScreen(true);
            yield return Wait(0.12f);
            ShowScreen(false);
            yield return Wait(0.2f);
        }
        ShowScreen(true);
        GameState.Instance.SetIntroStep(Placed);
        yield return Wait(0.2f);
        busy = false;
    }

    private IEnumerator Deliver()
    {
        house.Enter(YardRoom, At(200f, 146f));
        kid.enabled = false;
        // Gökten aşağı iner
        cam.Wide(At(200f, 0f), 0.01f);
        yield return Wait(1.4f);
        cam.Wide(At(200f, 270f), 2.6f);
        yield return Wait(1.6f);

        van.gameObject.SetActive(true);
        yield return Drive(420f, VanStop, 2.6f, k => 1f - (1f - k) * (1f - k));
        yield return Wait(0.6f);

        // Kurye aracın arkasından çıkar, paketi kapıya bırakır
        van.sprite = vanFrames[5];
        courier.gameObject.SetActive(true);
        courier.flipX = true;
        yield return Walk(new Vector2(256f, 227f), new Vector2(202f, 227f), 1.1f, 0, 2);
        courier.flipX = false;
        yield return Walk(new Vector2(202f, 225f), new Vector2(204f, 162f), 1.6f, 2, 4);
        courier.sprite = courierFrames[6];
        yield return Wait(0.35f);
        parcel.Picture.enabled = true;
        Sfx.Play(Sfx.Lib?.uiClick);
        courier.sprite = courierFrames[11];
        yield return Wait(0.45f);

        // Zile basar
        yield return Walk(new Vector2(204f, 162f), new Vector2(186f, 162f), 0.4f, 7, 4);
        courier.sprite = courierFrames[11];
        yield return Wait(0.25f);
        ring.gameObject.SetActive(true);
        for (int i = 0; i < 8; i++)
        {
            ring.sprite = ringFrames[i % ringFrames.Length];
            yield return Wait(0.1f);
        }
        ring.gameObject.SetActive(false);
        yield return Wait(0.3f);
        yield return Walk(new Vector2(186f, 164f), new Vector2(200f, 225f), 1.5f, 12, 4);
        yield return Walk(new Vector2(200f, 227f), new Vector2(256f, 227f), 1.1f, 16, 2);
        courier.gameObject.SetActive(false);
        van.sprite = vanFrames[0];
        yield return Wait(0.5f);
        yield return Drive(VanStop, -130f, 2.4f, k => k * k);
        van.gameObject.SetActive(false);
        yield return Wait(0.5f);

        // Kapı açılır, çocuk çıkar
        Sfx.Play(Sfx.Lib?.exitOpen, 0.5f);
        door.enabled = true;
        foreach (var frame in doorFrames)
        {
            door.sprite = frame;
            yield return Wait(0.1f);
        }
        child.Warp(At(200f, 146f));
        child.Face(HomeChild.Down);
        kid.enabled = true;
        yield return Wait(0.25f);
        child.Script = Vector2.down * 0.5f;
        while (child.transform.position.y > At(0f, 160f).y) yield return null;
        child.Script = Vector2.zero;
        cam.Release(1f);
        while (cam.Moving) yield return null;
        busy = false;
    }

    private IEnumerator Wait(float time)
    {
        for (float t = 0f; t < time; t += Delta) yield return null;
    }

    // x: aracın burnu
    private IEnumerator Drive(float from, float to, float time, Func<float, float> ease)
    {
        for (float t = 0f; t < time; t += Delta)
        {
            float x = Mathf.Lerp(from, to, ease(t / time));
            van.sprite = vanFrames[(int)Mathf.Repeat(-x / 4f, 5f)];
            Place(van, x + 52f, 259f);
            yield return null;
        }
        Place(van, to + 52f, 259f);
    }

    private IEnumerator Walk(Vector2 from, Vector2 to, float time, int first, int count)
    {
        float length = Vector2.Distance(from, to);
        for (float t = 0f; t < time; t += Delta)
        {
            float k = t / time;
            courier.sprite = courierFrames[first + (int)(length * k / 6f) % count];
            Vector2 p = Vector2.Lerp(from, to, k);
            Place(courier, p.x, p.y + 3f);
            yield return null;
        }
        Place(courier, to.x, to.y + 3f);
    }

    private void Place(SpriteRenderer sr, float x, float y)
    {
        sr.transform.position = At(x, y);
        sr.sortingOrder = HomeRoom.Order(sr.transform.position.y);
    }
}
