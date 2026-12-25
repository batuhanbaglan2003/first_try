using System.Collections;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

// Son sahne (SENARYO 12), gerçek ev: annesi içeri çağırır, gece olur. Kutunun dibinden tozlu bir kaset daha çıkar;
// binlerce oyunun arasında adı yazmayan 4812'de Bulut bekler. Bitince öbür boyutun evine dönülür. Başı HomeFarewell'de.
[DefaultExecutionOrder(200)] // HomeRoom ve HomeCargo'dan sonra
public class HomeEnding : MonoBehaviour
{
    [SerializeField] private HomeChild child;
    [SerializeField] private HomeCamera cam;
    [SerializeField] private HomeHouse house;
    [SerializeField] private HomeRoom room;
    [SerializeField] private GuideTalk talk;
    [SerializeField] private Light2D globalLight, tvLight, doorLight, tapeLight;
    [SerializeField] private SpriteRenderer door, tape, console, view, glass, thumb, far; // far: ekranın uzaktan hâli
    [SerializeField] private SpriteRenderer yardSky; // ev önünün ışıksız çizilen göğü ve pencereleri
    [SerializeField] private Sprite openDoor, bigTape, smallTape, greyTape, list;
    [SerializeField] private Sprite[] views; // pilot: arkadan 0-1, yandan 2, önden 3-5, el sallar 6-7
    [SerializeField] private Sprite[] fars, snows, dust;
    [SerializeField] private GameObject emptyConsole;
    [SerializeField] private Vector2 yard;   // ev önü tuvalinin sol üst köşesi (dünya)
    [SerializeField] private Vector2 roomStart, box, overHead, consoleSlot, consoleFront, seatFront, seat, screenCenter, look;

    static readonly Color Dusk = new Color(0.30f, 0.33f, 0.50f), DuskSky = new Color(0.46f, 0.50f, 0.74f), Night = new Color32(0x16, 0x1E, 0x38, 0xFF), ListLight = new Color32(0x9A, 0xB0, 0xF0, 0xFF), SkyLight = new Color32(0xC8, 0xC4, 0xD8, 0xFF);
    public static readonly Color Sunlight = new Color32(0xFF, 0xE8, 0xC4, 0xFF);

    private const int YardRoom = 2, Last = 4812, Rows = 5, Chosen = 3;
    private const float FastRate = 3f, ScrollTime = 11f, CloseHeight = 2.5f, FarSize = 2f;

    public static bool Playing => GameState.HasInstance && GameState.Instance.Ending;

    private SpriteRenderer kid;
    private Collider2D feet;
    private readonly TextMeshPro[] rows = new TextMeshPro[Rows];
    private int first, count; // ekranda dönen kareler
    private float frameTime;

    private static bool Fast => SceneSkip.On || (Keyboard.current != null && Keyboard.current.eKey.isPressed); // boşluk basılı tutulunca sahne geçilir (SceneSkip)
    private static float Step => Time.deltaTime * (Fast ? FastRate : 1f);
    private static bool Pressed => SceneSkip.On || !GamePause.IsPaused && ((Keyboard.current != null && (Keyboard.current.eKey.wasPressedThisFrame || Keyboard.current.spaceKey.wasPressedThisFrame))
        || (Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame));

    public static IEnumerator Wait(float time)
    {
        for (float t = 0f; t < time; t += Step) yield return null;
    }

    // Bitince ya da duraklatma menüsünden geçilince
    public static void Finish()
    {
        GameState.Instance.Ending = false;
        ScreenWave.Hide();
        ScreenFade.To(Night, 0f, 1.2f);
        SceneLoader.LoadHome();
    }

    // Tuval pikseli → dünya
    private Vector3 At(float x, float y) => new Vector3(yard.x + x / 16f, yard.y - y / 16f, 0f);

    private void Start()
    {
        tape.enabled = console.enabled = far.enabled = tapeLight.enabled = false;
        ShowScreen(null);
        if (!Playing) return;
        kid = child.GetComponent<SpriteRenderer>();
        feet = child.GetComponent<Collider2D>();
        StartCoroutine(Play());
    }

    private IEnumerator Play()
    {
        yield return Yard();
        yield return Bedroom();
        yield return Television();
        ScreenFade.To(Night, 1f, 2.4f);
        yield return Wait(2.8f);
        Finish();
    }

    // ---- Evin önü: kapı açık, içeriden annesi seslenir
    private IEnumerator Yard()
    {
        house.Enter(YardRoom, At(200f, 172f));
        door.enabled = doorLight.enabled = true;
        door.sprite = openDoor;
        child.Face(HomeChild.Down);
        var mother = new GameObject("Mother").transform; // balon kapının içinden çıkar
        mother.position = At(204f, 124f);
        talk.Follow(mother, child.transform);
        ScreenFade.To(Sunlight, 0f, 1.6f);
        yield return Wait(2.2f);
        child.Face(HomeChild.Side);
        yield return Wait(0.8f);
        child.Face(HomeChild.Side, true);
        yield return Wait(0.8f);
        talk.Voice = Sfx.Lib?.talkMother;
        talk.ShowBalloon(TalkLine.P("Yemek hazır!", "Dinner's ready!"));
        yield return Wait(0.5f);
        child.Face(HomeChild.Up);
        yield return Wait(2f);
        talk.Voice = null;
        talk.ShowBalloon(TalkLine.K("...Anne!", "...Mom!"));
        yield return Wait(1.7f);
        feet.enabled = false;
        child.Script = Vector2.up;
        while (child.transform.position.y < At(0f, 139f).y) yield return null;
        child.Script = Vector2.zero;
        kid.enabled = false;
        talk.Hide();
        yield return Wait(1f);

        // Işık ağır ağır geceye döner
        const float time = 3.2f;
        Color from = globalLight.color;
        for (float t = 0f; t < time; t += Step)
        {
            float k = Mathf.SmoothStep(0f, 1f, t / time);
            globalLight.color = Color.Lerp(from, Dusk, k);
            yardSky.color = Color.Lerp(Color.white, DuskSky, k);
            yield return null;
        }
    }

    // ---- Odası, gece: kabloları yok. Kutunun dibinden baskısı kaymış, tozlu bir kaset çıkar
    private IEnumerator Bedroom()
    {
        yield return ScreenWave.Take(); // ev önünün görüntüsü odanın üstünde erir
        house.Enter(0, roomStart);
        room.Night();
        emptyConsole.SetActive(false);
        tvLight.gameObject.SetActive(false);
        kid.enabled = feet.enabled = true;
        child.Face(HomeChild.Up);
        const float melt = 1.8f;
        for (float t = 0f; t < melt; t += Step)
        {
            ScreenWave.Fade(1f - t / melt);
            yield return null;
        }
        ScreenWave.Hide();
        yield return Wait(1f);

        tape.sprite = bigTape;
        tape.enabled = tapeLight.enabled = true;
        Sfx.Play(Sfx.Lib?.boxOpen);
        yield return Fly(box, box + Vector2.up * 0.9f, 0.9f, dusty: true);
        yield return Fly(box + Vector2.up * 0.9f, overHead, 0.7f, dusty: true);
        child.Face(HomeChild.Down);
        for (int i = 0; i < 7; i++) Dust(overHead + Random.insideUnitCircle * 0.9f);
        yield return Wait(2.6f);

        // Konsola takar; içindeki kutusuna döner
        tape.sprite = smallTape;
        yield return Walk(consoleFront);
        child.Face(HomeChild.Up);
        Vector2 above = consoleSlot + Vector2.up * 0.6f, held = tape.transform.position;
        emptyConsole.SetActive(true);
        tape.sprite = greyTape;
        Sfx.Play(Sfx.Lib?.tapeOut);
        yield return Fly(consoleSlot, above, 0.25f);
        yield return Fly(above, box, 0.75f, 2.1f);
        tape.sprite = smallTape;
        yield return Fly(held, above, 0.35f);
        yield return Wait(0.1f);
        yield return Fly(above, consoleSlot, 0.12f);
        tape.enabled = tapeLight.enabled = false;
        console.enabled = true;
        Sfx.Play(Sfx.Lib?.tapeIn);
        yield return Wait(0.5f);

        Sfx.Play(Sfx.Lib?.tvOn);
        for (int i = 0; i < 2; i++)
        {
            ShowScreen(list, ListLight);
            yield return Wait(0.1f);
            ShowScreen(null);
            yield return Wait(0.18f);
        }
        ShowScreen(list, ListLight);
        yield return Wait(0.6f);
        yield return Walk(seatFront);
        child.Sit(seat);
        yield return Wait(0.9f);
    }

    // ---- Televizyon: uzun liste, 4812, tepe ve Bulut
    private IEnumerator Television()
    {
        for (int i = 0; i < Rows; i++) rows[i] = NewRow(i);
        ShowRows(1);
        cam.Focus(screenCenter, CloseHeight, 2f);
        yield return Wait(2.4f);
        int shown = 1;
        float tick = 0f;
        for (float t = 0f; t < ScrollTime; t += Step)
        {
            float u = t / ScrollTime;
            int n = 1 + Mathf.FloorToInt((Last - 1) * u * u * u * (u * (u * 6f - 15f) + 10f) + 0.5f);
            tick += Time.deltaTime;
            if (n != shown)
            {
                ShowRows(shown = n);
                if (tick > 0.06f) { tick = 0f; Sfx.Play(Sfx.Lib?.uiClick, 0.2f); }
            }
            yield return null;
        }
        ShowRows(Last);
        yield return Wait(1.8f);

        Sfx.Play(Sfx.Lib?.uiClick);
        foreach (var r in rows) r.gameObject.SetActive(false);
        thumb.enabled = false;
        for (float t = 0f; t < 0.45f; t += Step)
        {
            view.sprite = snows[(int)(Time.time * 18f) % snows.Length];
            yield return null;
        }
        ShowScreen(views[0], SkyLight);
        Loop(0, 2, 0.6f);
        yield return Wait(2.8f);
        Loop(2, 1, 1f);
        yield return Wait(0.25f);
        Loop(3, 2, 0.6f);
        yield return Wait(1.3f);

        talk.ShowBox(TalkLine.K("Buldum seni, Bulut.", "Found you, Cloud.", TalkLine.Mood.Smile));
        yield return null;
        while (true)
        {
            if (Pressed)
            {
                if (!talk.Typing) break;
                talk.FinishTyping();
            }
            yield return null;
        }
        talk.Hide();
        yield return Wait(0.5f);
        Loop(6, 2, 0.28f);
        yield return Wait(2.4f);

        // Kamera geri çekilir: çocuk minderde, küçük ekranda Bulut hâlâ el sallar
        cam.Look(look, 3.4f);
        yield return Wait(8.5f);
    }

    private void Loop(int from, int frames, float time)
    {
        first = from;
        count = frames;
        frameTime = time;
    }

    private void LateUpdate()
    {
        if (count == 0) return;
        int f = (int)(Time.time / frameTime) % count;
        view.sprite = views[first + f];
        bool away = Camera.main.orthographicSize > FarSize; // uzaktan ekranın küçük çizimi görünür
        far.enabled = away;
        view.enabled = glass.enabled = !away;
        if (away) far.sprite = fars[f % fars.Length];
    }

    private void ShowScreen(Sprite picture, Color light = default)
    {
        bool on = picture != null;
        view.enabled = glass.enabled = on;
        thumb.enabled = on && picture == list;
        view.sprite = picture;
        if (!Playing) return;
        tvLight.gameObject.SetActive(on);
        if (!on) return;
        tvLight.color = light;
        tvLight.intensity = 2.4f;
        tvLight.pointLightOuterRadius = 10f;
    }

    // ---- Liste: beş satır, seçili olan hep aynı yerde
    private TextMeshPro NewRow(int i)
    {
        var t = new GameObject("Row" + i).AddComponent<TextMeshPro>();
        t.transform.SetParent(view.transform, false);
        t.rectTransform.sizeDelta = new Vector2(1.5f, 0.25f);
        t.rectTransform.pivot = new Vector2(0f, 0.5f);
        t.transform.localPosition = new Vector3((17f - 63f) / 64f, (50f - (17f + i * 16f)) / 64f, 0f);
        t.fontSize = 2.5f; // harfin pikseli ekranın pikseli kadar
        t.alignment = TextAlignmentOptions.Left;
        t.textWrappingMode = TextWrappingModes.NoWrap;
        t.renderer.sortingOrder = view.sortingOrder + 2;
        t.color = i == Chosen ? new Color32(0x1A, 0x22, 0x42, 0xFF) : new Color32(0x8A, 0x96, 0xBE, (byte)(i == 0 || i == Rows - 1 ? 0x8C : 0xFF));
        return t;
    }

    private void ShowRows(int selected)
    {
        for (int i = 0; i < Rows; i++)
        {
            int n = selected + i - Chosen;
            rows[i].text = n < 1 ? "" : $"{n:0000} {Name(n)}";
        }
        thumb.transform.localPosition = new Vector3(0f, -Mathf.Round(75f * selected / Last) / 64f, 0f);
    }

    // Çakma kasetlerin listesi: birkaç oyun, hep aynı adlar
    private static string Name(int n)
    {
        if (n == Last) return "";
        if (n == Last - 3) return Loc.T("Yıldız", "Star");
        if (n == Last - 2 || n == Last - 1) return Loc.T("Yıldız 2", "Star 2");
        if (n == Last + 1) return "Tank 2";
        string[] names = Loc.En ? new[] { "Star", "Tank", "Car", "Football", "Castle", "Rocket", "Fish", "Snow", "Forest", "Ball", "Plane" }
            : new[] { "Yıldız", "Tank", "Araba", "Futbol", "Kale", "Roket", "Balık", "Kar", "Orman", "Top", "Uçak" };
        int pick = n * 7 / 3 % names.Length, part = n * 5 / 7 % 4;
        return part == 0 ? names[pick] : names[pick] + " " + (part + 1);
    }

    // ---- Ortak
    private IEnumerator Walk(Vector2 to)
    {
        for (float t = 0f; t < 4f; t += Time.deltaTime)
        {
            Vector2 d = to - (Vector2)child.transform.position;
            if (d.magnitude < 0.12f) break;
            child.Script = d.normalized * 0.7f;
            if (tape.enabled) SetTape((Vector2)child.transform.position + Vector2.up * 1.95f);
            yield return null;
        }
        child.Script = Vector2.zero;
    }

    private IEnumerator Fly(Vector2 from, Vector2 to, float time, float arc = 0f, bool dusty = false)
    {
        float puff = 0f;
        for (float t = 0f; t < time; t += Step)
        {
            float k = Mathf.SmoothStep(0f, 1f, t / time);
            SetTape(Vector2.Lerp(from, to, k) + Vector2.up * (arc * 4f * k * (1f - k)));
            if (dusty && (puff += Step) > 0.16f) { puff = 0f; Dust((Vector2)tape.transform.position + new Vector2(Random.Range(-0.8f, 0.8f), -0.6f)); }
            yield return null;
        }
        SetTape(to);
    }

    private void SetTape(Vector2 at)
    {
        tape.transform.position = new Vector3(Mathf.Round(at.x * 16f) / 16f, Mathf.Round(at.y * 16f) / 16f, 0f);
        tapeLight.transform.position = tape.transform.position;
    }

    private void Dust(Vector2 at) => HomePuff.Spawn(transform, dust, tape.sharedMaterial, at, new Vector2(Random.Range(-0.3f, 0.3f), -0.35f), 1.2f);
}
