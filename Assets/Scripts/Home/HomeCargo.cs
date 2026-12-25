using System;
using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

// Açılış (GDD 1.1), gerçek ev: farları sönük bir araç gelir, yüzünü göstermeyen kurye kutuyu bırakıp kaçar. Çocuk çıkar,
// kutuyu odasına taşır, açar, kaseti konsola takar, TV'yi açar. Adım kayda yazılır; odadaki küçük adımlar yazılmaz.
[DefaultExecutionOrder(100)] // HomeRoom ışığı kurduktan sonra
public class HomeCargo : MonoBehaviour
{
    // Kayıttaki adımlar
    public const int Delivery = 0, Carry = 1, Placed = 2, Done = 3;
    // Kutu bırakıldıktan sonra odada, kayda yazılmaz
    public const int Open = 10, Insert = 11, SwitchOn = 12;

    [SerializeField] private HomeChild child;
    [SerializeField] private HomeCamera cam;
    [SerializeField] private HomeHouse house;
    [SerializeField] private SpriteRenderer van, courier, door;
    [SerializeField] private Sprite[] vanFrames;     // 0-4 tekerlek
    [SerializeField] private Sprite[] courierFrames; // yandan kutulu 0-2, arkadan kutulu 3-6, arkadan 7-11, önden 12-15, yandan 16-17
    [SerializeField] private Sprite[] doorFrames, parcelFrames; // kutu: durur, sağa ve sola oynar, ışığı söner
    [SerializeField] private HomeParcel parcel, drop, open, insert, switchOn; // kapının önündeki kutu, sehpadaki yeri, sonra kutu, konsol ve TV düğmesi
    [SerializeField] private HomeSeat seat;
    [SerializeField] private HomeTarget target;
    [SerializeField] private Light2D parcelLight, doorLight;
    [SerializeField] private SpriteRenderer held;     // çocuğun kucağındaki kutu
    [SerializeField] private SpriteRenderer tape;     // kutudan çıkan kaset
    [SerializeField] private Vector2 boxTop, consoleTop, tvTop, seatTop;
    [SerializeField] private SpriteRenderer shelfBox; // sehpanın solu: kutu yok ya da kapalı; gizlenince odanın açık kutusu görünür
    [SerializeField] private Sprite noBox, closedBox;
    [SerializeField] private GameObject emptyConsole;
    [SerializeField] private GameObject gameScreen, tvLight; // TV'nin görüntüsü (açılış bitmişse) ve ışığı
    [SerializeField] private HomePull pull;
    [SerializeField] private Vector2 yard;            // ev önü tuvalinin sol üst köşesi (dünya)
    [SerializeField] private Vector2 hallStart;

    private const int YardRoom = 2, HallRoom = 1;
    private const float VanStop = 252f, FastRate = 3f, YardView = 25f, TwitchEvery = 2.8f, OverHead = 1.95f;

    public static HomeCargo Current { get; private set; }
    private static bool busy;
    public static bool Busy => busy || HomePull.Playing;
    public static int Step => GameState.Instance.Data.introStep;
    public static bool Playing => Current != null && Step < Done;
    public static bool Waiting => Current != null && Step < Placed;  // kaset daha takılmadı
    public static bool Carrying => Stage == Carry;
    public static int Stage => Current == null ? Done : Current.stage > 0 ? Current.stage : Step;

    private SpriteRenderer kid;
    private int stage;        // Open, Insert, SwitchOn; yoksa 0
    private bool holding;     // kaset çocuğun başının üstünde
    private float twitchTimer;

    private static bool Fast => SceneSkip.On || (Keyboard.current != null && Keyboard.current.eKey.isPressed); // boşluk basılı tutulunca sahne geçilir (SceneSkip)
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
        door.enabled = doorLight.enabled = parcelLight.enabled = false;
        tape.enabled = false;
        parcel.Picture.enabled = false;
        drop.Picture.enabled = false;
        parcel.Used += Take;
        drop.Used += Drop;
        open.Used += () => StartCoroutine(OpenBox());
        insert.Used += () => StartCoroutine(InsertTape());
        switchOn.Used += () => StartCoroutine(SwitchTv());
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
        Sfx.Play(Sfx.Lib?.putDown, 0.7f);
        parcel.Picture.enabled = parcelLight.enabled = false;
        child.Carrying = true;
        GameState.Instance.SetIntroStep(Carry);
    }

    // Kutu TV'nin yanına konur; gerisini oyuncu adım adım yapar
    private void Drop()
    {
        child.Carrying = false;
        child.Face(HomeChild.Up);
        shelfBox.sprite = closedBox;
        Sfx.Play(Sfx.Lib?.putDown);
        stage = Open;
    }

    // Kutu açılır, kaset çocuğun başının üstüne çıkar
    private IEnumerator OpenBox()
    {
        busy = true;
        child.Face(HomeChild.Up);
        shelfBox.enabled = false; // odanın açık kutusu görünür
        Sfx.Play(Sfx.Lib?.boxOpen);
        yield return Wait(0.35f);
        tape.enabled = true;
        yield return Fly(boxTop, () => Held, 0.45f);
        Sfx.Play(Sfx.Lib?.weaponUnlock, 0.5f);
        child.Face(HomeChild.Down);
        yield return Wait(0.5f);
        holding = true;
        stage = Insert;
        busy = false;
    }

    private IEnumerator InsertTape()
    {
        busy = true;
        holding = false;
        child.Face(HomeChild.Up);
        Vector2 above = consoleTop + Vector2.up * 0.6f;
        yield return Fly(tape.transform.position, () => above, 0.3f);
        yield return Wait(0.1f);
        yield return Fly(above, () => consoleTop, 0.12f);
        tape.enabled = false;
        emptyConsole.SetActive(false);
        Sfx.Play(Sfx.Lib?.tapeIn);
        yield return Wait(0.3f);
        stage = SwitchOn;
        busy = false;
    }

    private IEnumerator SwitchTv()
    {
        busy = true;
        child.Face(HomeChild.Up);
        Sfx.Play(Sfx.Lib?.tvOn);
        yield return Wait(0.2f);
        for (int i = 0; i < 2; i++)
        {
            ShowScreen(true);
            Sfx.Play(Sfx.Lib?.tvStatic, 0.6f);
            yield return Wait(0.12f);
            ShowScreen(false);
            yield return Wait(0.2f);
        }
        ShowScreen(true);
        GameState.Instance.SetIntroStep(Placed);
        stage = 0;
        yield return Wait(0.2f);
        busy = false;
    }

    private Vector2 Held => (Vector2)child.transform.position + Vector2.up * OverHead;

    private IEnumerator Fly(Vector2 from, Func<Vector2> to, float time)
    {
        for (float t = 0f; t < time; t += Delta)
        {
            SetTape(Vector2.Lerp(from, to(), Mathf.SmoothStep(0f, 1f, t / time)));
            yield return null;
        }
        SetTape(to());
    }

    private void SetTape(Vector2 at) => tape.transform.position = new Vector3(Mathf.Round(at.x * 16f) / 16f, Mathf.Round(at.y * 16f) / 16f, 0f);

    private void Update()
    {
        // Kapıda bekleyen kutu arada kıpırdar
        if (Step == Delivery && !busy && (twitchTimer += Time.deltaTime) > TwitchEvery)
        {
            twitchTimer = 0f;
            StartCoroutine(Twitch());
        }
    }

    private void LateUpdate()
    {
        held.enabled = child.Carrying && kid.enabled;
        if (held.enabled) // yandan önünde, arkası dönükken gövdenin arkasında
        {
            float side = child.Dir != HomeChild.Side ? 0f : kid.flipX ? -7f : 7f;
            held.transform.position = child.transform.position + new Vector3(side / 16f, 8f / 16f, 0f);
            held.sortingOrder = kid.sortingOrder + (child.Dir == HomeChild.Up ? -1 : 1);
        }
        if (holding) SetTape(Held + Vector2.up * (0.06f * Mathf.Sin(Time.time * 3f)));
        if (busy || Busy || !Playing || house.Passing || GamePause.IsPaused || HomeSeat.IsSeated) { target.Hide(); return; }
        switch (Stage)
        {
            case Delivery: target.Show((Vector2)parcel.transform.position + Vector2.up * 1.3f, parcel.Near); break;
            case Carry:
                if (house.Room == 0) target.Show(boxTop, drop.Near);
                else target.Show(house.DoorFront(house.Room, house.Room - 1) + Vector2.up * (house.Room == YardRoom ? 3.2f : 2.6f), false);
                break;
            case Open: target.Show(boxTop, open.Near); break;
            case Insert: target.Show(consoleTop, insert.Near); break;
            case SwitchOn: target.Show(tvTop, switchOn.Near); break;
            default: target.Show(seatTop, seat.Near); break;
        }
    }

    // Kutunun içinde bir şey var: sarsılır, kapağın aralığından ışık sızar
    private IEnumerator Twitch()
    {
        parcelLight.enabled = parcel.Picture.enabled;
        if (parcel.Picture.enabled) Sfx.Play(Sfx.Lib?.boxShake);
        foreach (int f in new[] { 1, 2, 1, 2, 3, 3 })
        {
            if (!parcel.Picture.enabled) yield break;
            parcel.Picture.sprite = parcelFrames[f];
            parcelLight.intensity = f == 3 ? 0.6f : 1.4f;
            yield return Wait(0.07f);
        }
        parcel.Picture.sprite = parcelFrames[0];
        parcelLight.enabled = false;
    }

    private IEnumerator Deliver()
    {
        house.Enter(YardRoom, At(200f, 146f));
        kid.enabled = false;
        // Gökten aşağı iner
        cam.Wide(At(200f, 0f), 0.01f, YardView);
        yield return Wait(1.4f);
        cam.Wide(At(200f, 270f), 2.6f, YardView);
        yield return Wait(1.6f);

        van.gameObject.SetActive(true);
        Sfx.Play(Sfx.Lib?.vanIn);
        yield return Drive(460f, VanStop, 2.6f, k => 1f - (1f - k) * (1f - k));
        yield return Wait(0.5f);

        // Kutuyu kendinden uzak tutarak gelir, kapıda bir an durup çevreye bakar
        courier.gameObject.SetActive(true);
        courier.flipX = true;
        yield return Walk(new Vector2(268f, 227f), new Vector2(214f, 227f), 1.2f, 0, 2);
        courier.sprite = courierFrames[2];
        yield return Wait(0.7f);
        courier.flipX = false;
        yield return Walk(new Vector2(206f, 225f), new Vector2(197f, 165f), 1.5f, 3, 4);
        parcel.Picture.enabled = true;
        Sfx.Play(Sfx.Lib?.putDown);
        courier.sprite = courierFrames[11];
        yield return Wait(0.6f);

        // Kutu kıpırdar; kurye sıçrar ve kaçar
        StartCoroutine(Twitch());
        yield return Wait(0.1f);
        yield return Walk(new Vector2(197f, 165f), new Vector2(189f, 170f), 0.16f, 7, 4);
        yield return Wait(0.35f);
        yield return Walk(new Vector2(189f, 170f), new Vector2(206f, 225f), 0.8f, 12, 4);
        yield return Walk(new Vector2(206f, 227f), new Vector2(268f, 227f), 0.55f, 16, 2);
        courier.gameObject.SetActive(false);
        yield return Wait(0.2f);
        Sfx.Play(Sfx.Lib?.vanOut);
        yield return Drive(VanStop, -200f, 1.4f, k => k * k);
        van.gameObject.SetActive(false);
        yield return Wait(0.7f);
        yield return Twitch();
        yield return Wait(0.3f);

        // Kapı açılır, çocuk çıkar
        Sfx.Play(Sfx.Lib?.doorOpen);
        door.enabled = doorLight.enabled = true;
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
