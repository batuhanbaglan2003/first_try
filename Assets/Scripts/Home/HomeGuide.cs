using System.Collections;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

// Rehber pilot (GDD 1.1): yeni kayıtta TV'den fırlar ve evi adım adım öğretir; sonra evde kalır, arada laf atar.
// Adım kayda yazılır (SaveData.guideStep), yarıda kalan öğretici kaldığı yerden sürer.
public class HomeGuide : MonoBehaviour
{
    [SerializeField] private HomeChild child;
    [SerializeField] private HomeCamera cam;
    [SerializeField] private GuideTalk talk;
    [SerializeField] private GuideWalker body;
    [SerializeField] private UpgradeData upgrades;
    [SerializeField] private SpriteRenderer snow;       // TV'de karıncalanma
    [SerializeField] private Sprite[] snows;
    [SerializeField] private Light2D snowLight;
    [SerializeField] private SpriteRenderer lying; // yerde yatan çocuk
    [SerializeField] private Sprite[] lies;        // gözü kapalı, açık
    [SerializeField] private Vector2 wakeSpot;
    [SerializeField] private GameObject gameScreen; // TV'deki oyun görüntüsü: uyanışta ekran kapalıdır
    [SerializeField] private SpriteRenderer[] hands = new SpriteRenderer[2]; // camın kenarına tutunan eldivenler
    [SerializeField] private Sprite[] dust;
    [SerializeField] private Vector2 screen, look, childBack, landing, tvSpot, chestSpot, exitSpot, exitLook, homeSpot;

    // Kayıttaki adımlar
    public const int Meet = 0, ExitDoor = 1, Tv = 2, Chest = 3, ColorDoor = 4, Farewell = 5, Done = 6;
    private const float RepeatTime = 13f, QuipDistance = 2.2f, QuipTime = 28f, FastRate = 3f;

    public static HomeGuide Current { get; private set; }
    // Ara sahne oynarken çocuk yürümez, eşyalar tepki vermez
    public static bool Busy { get; private set; }
    public bool Teaching => GameState.Instance.Data.guideStep < Done;

    private float sinceLine;
    private string line = "";
    private int quip = -1;
    private static int pausedFrame;

    private Transform Kid => child.transform;
    private static bool Fast => Keyboard.current != null && (Keyboard.current.eKey.isPressed || Keyboard.current.spaceKey.isPressed);
    private static bool Pressed => Time.frameCount > pausedFrame + 1 && !GamePause.IsPaused && ((Keyboard.current != null && (Keyboard.current.eKey.wasPressedThisFrame || Keyboard.current.spaceKey.wasPressedThisFrame))
        || (Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame));

    private void Awake()
    {
        Current = this;
        Busy = GameState.Instance.Data.guideStep == Meet;
    }

    private void OnDestroy()
    {
        if (Current != this) return;
        Current = null;
        Busy = false;
    }

    private void Start()
    {
        talk.Follow(body.transform, Kid);
        ShowSnow(false);
        body.Renderer.enabled = false;
        foreach (var h in hands) h.gameObject.SetActive(false);
        lying.gameObject.SetActive(false);
        StartCoroutine(Run());
    }

    // Duraklatma menüsünden: öğretici biter, pilot evde kalır
    public void Skip()
    {
        StopAllCoroutines();
        talk.Hide();
        ShowSnow(false);
        StaticVeil.Show(0f, null);
        gameScreen.SetActive(true);
        lying.gameObject.SetActive(false);
        child.GetComponent<SpriteRenderer>().enabled = true;
        foreach (var h in hands) h.gameObject.SetActive(false);
        body.transform.rotation = Quaternion.identity;
        body.transform.localScale = Vector3.one;
        if (Busy) cam.Release(0.4f);
        Busy = false;
        GameState.Instance.SetGuideStep(Done);
        StartCoroutine(Hang(false));
    }

    private IEnumerator Run()
    {
        var state = GameState.Instance;
        if (HomePull.Arrived && state.Data.guideStep == Meet) yield return WakeScene();
        HomePull.Arrived = false;
        yield return null;
        while (HomeReturn.Busy) yield return null;
        if (state.Data.guideStep == Meet) yield return MeetScene();
        else
        {
            bool played = state.Data.bestRound > 0;
            if (state.Data.guideStep <= Tv && played) state.SetGuideStep(Chest);
            if (state.Data.guideStep < Done) Appear(tvSpot);
        }
        if (state.Data.guideStep == ExitDoor) yield return ExitStep();
        if (state.Data.guideStep == Tv) yield return TvStep();
        if (state.Data.guideStep == Chest) yield return ChestStep();
        if (state.Data.guideStep == ColorDoor) yield return ColorDoorStep();
        if (state.Data.guideStep == Farewell) yield return FarewellStep();
        yield return Hang(body.Renderer.enabled);
    }

    private void Appear(Vector2 at)
    {
        body.PlaceAt(HomeHouse.Current.Room, at);
        body.Renderer.enabled = true;
        body.Stand(0);
    }

    // ---- Uyanış: çocuk içeri çekildikten sonra odanın kopyasında yerde yatar, gözünü açar, kalkıp bakınır
    private IEnumerator WakeScene()
    {
        Busy = true;
        gameScreen.SetActive(false);
        var kid = child.GetComponent<SpriteRenderer>();
        kid.enabled = false;
        child.Warp(wakeSpot);
        cam.Look(look, 0.01f);
        lying.gameObject.SetActive(true);
        lying.sprite = lies[0];
        foreach (float amount in new[] { 0.8f, 0.6f, 0.35f })
        {
            StaticVeil.Show(amount, snow.sharedMaterial);
            yield return Wait(0.12f);
        }
        StaticVeil.Show(0f, null);
        yield return Wait(1.5f);
        foreach (var (eyes, time) in new[] { (1, .12f), (0, .3f), (1, .5f), (0, .12f), (1, .6f) })
        {
            lying.sprite = lies[eyes];
            yield return Wait(time);
        }
        lying.gameObject.SetActive(false);
        kid.enabled = true;
        child.Face(HomeChild.Down);
        yield return Wait(0.8f);
        child.Face(HomeChild.Side);
        yield return Wait(0.7f);
        child.Face(HomeChild.Side, true);
        yield return Wait(0.7f);
    }

    // ---- Tanışma: TV karıncalanır, pilot camdan fırlayıp yüzüstü düşer
    private IEnumerator MeetScene()
    {
        Busy = true;
        cam.Look(look, 0.01f);
        child.Face(HomeChild.Down);
        yield return Wait(1.1f);
        for (int i = 0; i < 2; i++)
        {
            ShowSnow(true);
            Sfx.Play(Sfx.Lib?.tubeFlow, 0.25f);
            yield return Wait(0.16f);
            ShowSnow(false);
            yield return Wait(0.18f);
        }
        ShowSnow(true);
        gameScreen.SetActive(true);
        yield return Wait(0.3f);
        child.Face(HomeChild.Up);
        yield return Wait(0.35f);
        Vector2 from = Kid.position;
        for (float t = 0f; t < 0.8f; t += Step) { child.Warp(Pixel(Vector2.Lerp(from, childBack, t / 0.8f))); yield return null; }

        hands[0].gameObject.SetActive(true);
        Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
        yield return Wait(0.4f);
        hands[1].gameObject.SetActive(true);
        Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
        yield return Wait(0.35f);
        body.Renderer.enabled = true;
        for (float t = 0f; t < 0.45f; t += Step)
        {
            Float(screen + new Vector2(0f, -0.35f + 0.2f * t / 0.45f), Mathf.Lerp(0.5f, 0.68f, t / 0.45f), 0, GuideWalker.Idle);
            yield return null;
        }
        foreach (var h in hands) h.gameObject.SetActive(false);
        Sfx.Play(Sfx.Lib?.dash);
        child.Face(HomeChild.Side, landing.x < Kid.position.x);
        for (float t = 0f; t < 0.85f; t += Step)
        {
            float k = t / 0.85f;
            Vector2 at = Vector2.Lerp(screen, landing + Vector2.up * 0.7f, k) + Vector2.up * (2.1f * Mathf.Sin(Mathf.PI * k));
            Float(at, Mathf.Lerp(0.68f, 1f, k), (int)(k * 5f) % 4, GuideWalker.Talk + 2);
            yield return null;
        }
        ResetBody();
        body.PlaceAt(0, landing);
        body.Show(GuideWalker.Lie);
        CrtEffect.Glitch(0.5f);
        Sfx.Play(Sfx.Lib?.enemyDeath, 0.6f);
        for (int i = 0; i < 4; i++) HomePuff.Spawn(transform.parent, dust, body.Renderer.sharedMaterial, landing + new Vector2(i < 2 ? -0.9f : 0.9f, 0.2f), new Vector2(i < 2 ? -1.4f : 1.4f, 0.4f + i % 2 * 0.7f));
        yield return Wait(0.35f);
        ShowSnow(false);
        yield return Wait(0.8f);
        body.Show(GuideWalker.Jump);
        yield return Wait(0.3f);
        for (int i = 0; i < 6; i++) { body.Show(GuideWalker.FrontWalk + i % 2 * 2); yield return Wait(0.09f); }
        yield return Say(Loc.T("Geldim! Zıplayıp hallederiz.", "I'm here! We'll jump our way out."));
        yield return JumpFail();
        yield return Say(Loc.T("...Neyse. Kapıya bakalım.", "...Anyway. Let's check the door."));
        cam.Release(0.5f);
        Busy = false;
        GameState.Instance.SetGuideStep(ExitDoor);
    }

    // Havadayken: gövdesinin ortası verilen yerde, çeyrek dönüşlerle
    private void Float(Vector2 middle, float scale, int turns, int frame)
    {
        body.Show(frame);
        var rot = Quaternion.Euler(0f, 0f, -90f * turns);
        body.transform.rotation = rot;
        body.transform.localScale = Vector3.one * scale;
        body.transform.position = Pixel(middle - (Vector2)(rot * Vector3.up * (0.95f * scale)));
        body.Renderer.sortingOrder = 585;
    }

    private void ResetBody()
    {
        body.transform.rotation = Quaternion.identity;
        body.transform.localScale = Vector3.one;
    }

    // Zıplar, havada takılır, iner
    private IEnumerator JumpFail()
    {
        int j = GuideWalker.Jump;
        foreach (var (frame, time) in new[] { (j, .18f), (j + 1, .08f), (j + 2, .2f), (j + 3, .08f), (j + 4, .08f), (j + 3, .16f), (j + 2, .5f), (j + 4, .08f), (j + 5, .25f) })
        {
            body.Show(frame);
            if (frame == j + 1) Sfx.Play(Sfx.Lib?.dash, 0.7f);
            if (frame == j + 3) CrtEffect.Glitch(0.25f);
            yield return Wait(time);
        }
        for (float t = 0f; t < 0.5f; t += Step) { body.Stand(0); yield return null; }
    }

    // ---- Dış kapı: dört boş yuva görünür
    private IEnumerator ExitStep()
    {
        SetLine(Loc.T("Bu taraftan!", "This way!"));
        while (!Lead(1, exitSpot) || Vector2.Distance(Kid.position, exitSpot) > 4f) yield return null;
        yield return SceneBegin(exitLook);
        yield return Say(Loc.T("Kilitli. Dört parça lazım.", "Locked. We need four pieces."));
        yield return Say(Loc.T("Parçalar başka odada. Hep başka odada olur.", "The pieces are in another room. They always are."));
        SceneEnd();
        GameState.Instance.SetGuideStep(Tv);
    }

    // ---- TV: oyuncu mindere oturup ilk tura girene kadar
    private IEnumerator TvStep()
    {
        SetLine(Loc.T("Kablolar TV'den\ngeliyor. Gel.", "The cables come\nfrom the TV. Come."));
        while (!Lead(0, tvSpot)) yield return null;
        SetLine(Loc.T("Otur bakalım.", "Have a seat."));
        while (true) { PointAt(0, tvSpot, true); yield return null; }
    }

    // ---- Sandık: ilk renkli silah
    private bool HasColorWeapon => GameState.Instance.Data.unlockedWeapons.Skip(1).Any(w => w);
    private bool CanBuyWeapon()
    {
        for (int i = 1; i < upgrades.weapons.Length; i++)
            if (GameState.Instance.GetWallet(SaveData.ColorOf(i)) >= upgrades.weapons[i].unlockCost) return true;
        return false;
    }

    private IEnumerator ChestStep()
    {
        var state = GameState.Instance;
        while (state.HasRunResult) { body.Stand(0); yield return null; } // orb'lar cüzdana uçsun
        if (!HasColorWeapon)
        {
            yield return Remark(Loc.T("Fena değil. Ben olsam\nzıplardım.", "Not bad. I would\nhave jumped."));
            if (!CanBuyWeapon()) yield return MoreOrbs();
            SetLine(Loc.T("Sandıkta silah var.", "Weapons in the chest."));
            while (!HasColorWeapon) { PointAt(0, chestSpot, false); yield return null; }
        }
        while (HubPanels.AnyOpen) yield return null;
        state.SetGuideStep(ColorDoor);
    }

    // Orb yetmiyor: yeni bir tur gerekir, dönüşte aynı adım yeniden başlar
    private IEnumerator MoreOrbs()
    {
        SetLine(Loc.T("Biraz daha orb lazım.", "We need more orbs."));
        while (true) { PointAt(0, tvSpot, true); yield return null; }
    }

    // ---- Renkli kapı: ilk orb'lar
    private static int GivenOrbs => GameState.Instance.Data.tubes.Sum();

    private IEnumerator ColorDoorStep()
    {
        var state = GameState.Instance;
        while (state.HasRunResult) { body.Stand(0); yield return null; }
        if (GivenOrbs == 0)
        {
            var wallet = state.Data.wallet;
            int color = System.Array.IndexOf(wallet, wallet.Max());
            if (wallet[color] == 0) yield return MoreOrbs();
            SetLine(Loc.T("Kapıya orb ver, açılsın.", "Give the door orbs."));
            Vector2 spot = HomeHouse.Current.ColorDoorFront(color) + new Vector2(1.6f, 0f);
            while (GivenOrbs == 0) { PointAt(1, spot, true); yield return null; }
            int given;
            do // elini çekene kadar
            {
                given = GivenOrbs;
                for (float t = 0f; t < 0.7f; t += Time.deltaTime) { body.Stand(talk.Mouth, true, true); yield return null; }
            }
            while (given != GivenOrbs);
            yield return Remark(Loc.T("Bak, uyanıyor.", "Look, it's waking up."));
        }
        state.SetGuideStep(Farewell);
    }

    // ---- Veda
    private IEnumerator FarewellStep()
    {
        line = "";
        while (HomeHouse.Current.Passing || HubPanels.AnyOpen || HomeHouse.Current.Room != body.Room)
        {
            Lead(HomeHouse.Current.Room, body.Position);
            yield return null;
        }
        yield return SceneBegin(null);
        yield return Say(Loc.T("Gerisi sende. Ben buralardayım.", "The rest is up to you. I'll be around."));
        yield return JumpFail();
        SceneEnd();
        GameState.Instance.SetGuideStep(Done);
    }

    // ---- Sonrası: çocuğun odasında durur, yanına gelince arada bir laf atar
    private static string[] Quips => new[]
    {
        Loc.T("Kaset çalışmazsa üfle.", "If it won't start, blow on it."),
        Loc.T("Zıplamayı denedin mi?", "Have you tried jumping?"),
        Loc.T("Benim oyunum daha\nzordu. Bitiren yok.", "My game was harder.\nNobody finished it."),
        Loc.T("Dışarısı tehlikeli.\nBen gelmeyeyim.", "It's dangerous out\nthere. You go."),
        Loc.T("9999 oyundan biriyim.\nEn iyisi.", "One of 9999 games.\nThe best one."),
    };

    private IEnumerator Hang(bool walkBack)
    {
        line = "";
        var house = HomeHouse.Current;
        while (walkBack && body.Room != 0 && house.Room == body.Room && !house.Passing) // odadan yürüyerek çıkar
        {
            if (body.WalkTo(house.DoorFront(body.Room, 0))) break;
            yield return null;
        }
        if (body.Room != 0 || !walkBack)
        {
            body.PlaceAt(0, homeSpot);
            body.Renderer.enabled = true;
        }
        float wait = 1.5f;
        while (true)
        {
            if (body.WalkTo(homeSpot)) body.Stand(talk.Mouth);
            wait -= Time.deltaTime;
            bool near = house.Room == 0 && !HomeReturn.Busy && !HubPanels.AnyOpen && !HomeSeat.IsSeated && Vector2.Distance(Kid.position, body.Position) < QuipDistance;
            if (near && wait <= 0f && !body.Moving)
            {
                var all = Quips;
                quip = (quip + (quip < 0 ? Random.Range(1, all.Length + 1) : 1)) % all.Length;
                talk.ShowBalloon(all[quip]);
                wait = QuipTime;
            }
            yield return null;
        }
    }

    // ---- Ortak
    private static float Step => Time.deltaTime * (Fast ? FastRate : 1f);

    private static IEnumerator Wait(float time)
    {
        for (float t = 0f; t < time; t += Step) yield return null;
    }

    private IEnumerator SceneBegin(Vector2? at)
    {
        Busy = true;
        talk.Hide();
        if (at.HasValue) cam.Look(at.Value, 0.6f);
        for (float t = 0f; t < 0.6f; t += Step) { body.Stand(0); yield return null; }
    }

    private void SceneEnd()
    {
        cam.Release(0.5f);
        Busy = false;
    }

    // Kutudaki cümle: tuş önce yazıyı tamamlar, sonra geçer
    private IEnumerator Say(string text)
    {
        talk.ShowBox(text);
        yield return null;
        while (true)
        {
            body.Stand(talk.Mouth);
            if (Pressed)
            {
                if (!talk.Typing) break;
                talk.FinishTyping();
            }
            yield return null;
        }
        talk.Hide();
        yield return null;
    }

    // Yürürken söylenen cümle: takılırsa arada bir yinelenir
    private void SetLine(string text)
    {
        line = text;
        sinceLine = RepeatTime;
    }

    private void TickLine()
    {
        sinceLine += Time.deltaTime;
        if (line.Length == 0 || sinceLine < RepeatTime || HubPanels.AnyOpen || HomeSeat.IsSeated || HomeHouse.Current.Passing || HomeHouse.Current.Room != body.Room) return;
        sinceLine = 0f;
        talk.ShowBalloon(line);
    }

    private bool Lead(int room, Vector2 spot)
    {
        TickLine();
        return body.LeadTo(room, spot, Kid, talk.Mouth);
    }

    private void PointAt(int room, Vector2 spot, bool left)
    {
        if (Lead(room, spot)) body.Stand(talk.Mouth, true, left);
    }

    // Bir kez söylenen balon, bitene kadar bekler
    private IEnumerator Remark(string text)
    {
        line = "";
        talk.ShowBalloon(text);
        while (talk.BalloonOpen) { body.Stand(talk.Mouth); yield return null; }
    }

    private void ShowSnow(bool on)
    {
        snow.gameObject.SetActive(on);
        snowLight.gameObject.SetActive(on);
    }

    private void Update()
    {
        if (GamePause.IsPaused) pausedFrame = Time.frameCount; // menüyü kapatan tık konuşmayı geçmesin
        if (!snow.gameObject.activeSelf) return;
        snow.sprite = snows[(int)(Time.time * 18f) % snows.Length];
        snowLight.intensity = 1.1f + 0.5f * Mathf.PerlinNoise(Time.time * 14f, 0f);
    }

    private static Vector2 Pixel(Vector2 p) => new Vector2(Mathf.Round(p.x * 16f) / 16f, Mathf.Round(p.y * 16f) / 16f);
}
