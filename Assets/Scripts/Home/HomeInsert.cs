using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Bulunan renkli kaset (GDD 12.0): çocuk onu kucağında odasına taşır, konsola E ile takar. Kendi kaseti yerinden fırlayıp kutusuna uçar,
// ekran o renkte karıncalanır, kablo parlar, sonra ok minderi gösterir. Yalnız her rengin ilk seferinde; takılmadan çıkılırsa kucakta kalır.
public class HomeInsert : Interactable
{
    [SerializeField] private HomeChild child;
    [SerializeField] private HomeTarget target;
    [SerializeField] private HomeSeat seat;
    [SerializeField] private SpriteRenderer held, tape, console, screen, snow; // kucaktaki, uçan, konsola takılı kaset; TV'deki görüntü ve karıncalanma
    [SerializeField] private Sprite[] heldFrames;  // renk başına elleriyle ve düz, EnemyColor sırasıyla
    [SerializeField] private Sprite[] consoles, screens, tapes, snows, sparks;
    [SerializeField] private Sprite ownTape;
    [SerializeField] private GameObject emptyConsole;
    [SerializeField] private Light2D glow, tvLight; // kucaktaki kasetin ışığı
    [SerializeField] private HomeCable[] cables;    // bu odadakiler, EnemyColor sırasıyla
    [SerializeField] private Rect zone;             // konsolun önü (dünya)
    [SerializeField] private Vector2 consoleSlot, box, consoleTop, seatTop;

    private const float PopTime = 0.28f, FlyTime = 0.75f, SeatTime = 0.35f, StaticTime = 1.4f;

    public static bool Busy { get; private set; }
    // Bu gelişte takılan son renk: minderde o seçili gelir. Yoksa -1
    public static int Fresh { get; private set; } = -1;

    private SpriteRenderer kid;
    private bool near;

    // Alınmış ama takılmamış ilk kaset, yoksa -1
    private static int Carried
    {
        get
        {
            for (int i = 0; i < 4; i++)
                if (GameState.Instance.HasCassette((EnemyColor)i) && !GameState.Instance.IsInserted((EnemyColor)i)) return i;
            return -1;
        }
    }

    protected override Vector3 ClosestPoint(Vector3 from) => HomeToy.Closest(zone, from);
    protected override bool CanReach() => Carried >= 0 && !HomeCassette.Rising;

    protected override void Awake()
    {
        base.Awake();
        Busy = false;
        Fresh = -1;
        kid = child.GetComponent<SpriteRenderer>();
        tape.enabled = console.enabled = screen.enabled = snow.enabled = held.enabled = glow.enabled = false;
    }

    private void OnDestroy() => Busy = false;

    protected override void Interact() => StartCoroutine(Insert(Carried));

    protected override void NearChanged(bool isNear)
    {
        near = isNear;
        if (near) HubHud.SetHint(this, Loc.T("E: Tak", "E: Insert"));
        else HubHud.ClearHint(this);
    }

    private IEnumerator Insert(int c)
    {
        Busy = true;
        Color color = ((EnemyColor)c).ToColor();
        child.Face(HomeChild.Up);

        // Konsoldaki kaset fırlar, kavis çizip kutuya girer
        tape.sprite = Fresh >= 0 ? tapes[Fresh] : ownTape;
        tape.enabled = true;
        emptyConsole.SetActive(true);
        console.enabled = false;
        Sfx.Play(Sfx.Lib?.tapeOut);
        Vector2 up = consoleSlot + Vector2.up * 0.6f;
        for (float t = 0f; t < PopTime; t += Time.deltaTime)
        {
            float k = 1f - t / PopTime;
            SetAt(tape.transform, Vector2.Lerp(consoleSlot, up, 1f - k * k));
            yield return null;
        }
        Vector2 bend = new Vector2((up.x + box.x) * 0.5f, up.y + 4.2f);
        float trail = 0f;
        for (float t = 0f; t < FlyTime; t += Time.deltaTime)
        {
            float k = Mathf.SmoothStep(0f, 1f, t / FlyTime);
            Vector2 at = Vector2.Lerp(Vector2.Lerp(up, bend, k), Vector2.Lerp(bend, box, k), k);
            SetAt(tape.transform, at);
            if ((trail += Time.deltaTime) > 0.09f) { trail = 0f; Spark(at, Random.insideUnitCircle * 0.3f); }
            yield return null;
        }
        Sfx.Play(Sfx.Lib?.putDown, 0.6f);

        // Renkli kaset kucaktan konsola
        tape.sprite = tapes[c];
        Vector2 from = held.transform.position + Vector3.up * 0.6f;
        held.enabled = glow.enabled = false;
        for (float t = 0f; t < SeatTime; t += Time.deltaTime)
        {
            SetAt(tape.transform, Vector2.Lerp(from, up, Mathf.SmoothStep(0f, 1f, t / SeatTime)));
            yield return null;
        }
        yield return new WaitForSeconds(0.1f);
        for (float t = 0f; t < 0.12f; t += Time.deltaTime)
        {
            SetAt(tape.transform, Vector2.Lerp(up, consoleSlot, t / 0.12f));
            yield return null;
        }
        tape.enabled = false;
        console.sprite = consoles[c];
        console.enabled = true;
        Fresh = c;
        GameState.Instance.InsertCassette((EnemyColor)c);
        Sfx.Play(Sfx.Lib?.tapeIn);
        Sfx.Play(Sfx.Lib?.weaponUnlock, 0.5f);
        Sfx.Play(Sfx.Lib?.tvStatic);
        for (int i = 0; i < 8; i++) Spark(consoleSlot, Quaternion.Euler(0f, 0f, 20f + i * 45f) * Vector2.right * 1.6f);

        // Yayın: ekran ve oda o renge döner
        cables[c].Flare();
        screen.enabled = false;
        snow.enabled = true;
        snow.color = Color.Lerp(color, Color.white, 0.15f);
        Color light = tvLight.color, tinted = Color.Lerp(light, color, 0.35f);
        float power = tvLight.intensity;
        for (float t = 0f; t < StaticTime; t += Time.deltaTime)
        {
            snow.sprite = snows[(int)(Time.time * 18f) % snows.Length];
            tvLight.color = Color.Lerp(light, color, 0.55f);
            tvLight.intensity = power * (1.1f + 0.35f * Mathf.PerlinNoise(Time.time * 14f, 0f));
            yield return null;
        }
        snow.enabled = false;
        screen.sprite = screens[c];
        screen.enabled = true;
        tvLight.color = tinted;
        tvLight.intensity = power;
        Busy = false;
    }

    private void LateUpdate()
    {
        int c = Carried;
        bool stopped = HomeEnding.Playing || HomeSeat.IsSeated;
        if (!Busy)
        {
            held.enabled = glow.enabled = c >= 0 && !HomeCassette.Rising && kid.enabled && !stopped;
            if (held.enabled) Hold(c);
        }
        bool here = HomeHouse.Current != null && HomeHouse.Current.Room == 0 && !HomeHouse.Current.Passing;
        if (!here || stopped || HomeReturn.Busy || HomeGuide.Busy || RunSummary.Busy || HubPanels.AnyOpen) target.Hide();
        else if (c >= 0) target.Show(consoleTop, near);
        else if (Fresh >= 0) target.Show(seatTop, seat.Near);
        else target.Hide();
    }

    // Göğüs hizasında tutar; yandan önünde, arkası dönükken gövdesinin arkasında
    private void Hold(int c)
    {
        bool back = child.Dir == HomeChild.Up;
        float x = child.Dir == HomeChild.Side ? (kid.flipX ? -7f : 7f) : back ? 6f : 0f;
        held.sprite = heldFrames[c * 2 + (back ? 1 : 0)];
        held.transform.position = child.transform.position + new Vector3(x / 16f, back ? 3f / 16f : 0f, 0f);
        held.sortingOrder = kid.sortingOrder + (back ? -1 : 1);
        glow.color = ((EnemyColor)c).ToColor();
        glow.transform.position = child.transform.position + new Vector3(x / 16f, 0.5f, 0f);
    }

    private void Spark(Vector2 at, Vector2 speed) => HomePuff.Spawn(transform.parent, sparks, screen.sharedMaterial, at, speed);
    private static void SetAt(Transform t, Vector2 at) => t.position = new Vector3(Mathf.Round(at.x * 16f) / 16f, Mathf.Round(at.y * 16f) / 16f, 0f);
}
