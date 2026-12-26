using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;
using static TalkLine;
using static TalkLine.Mood;

// Rehber pilot (GDD 1.1, sözler docs/SENARYO.md): yeni kayıtta çocuk önce evi tek başına gezer, sonra pilot TV'den fırlar
// ve evi adım adım öğretir. Öğretici bitince evde kalır, arada laf atar; kaset, parça ve dış kapıda da konuşulur.
// Adım kayda yazılır (SaveData.guideStep), yarıda kalan öğretici kaldığı yerden sürer.
public class HomeGuide : MonoBehaviour
{
    [SerializeField] private HomeChild child;
    [SerializeField] private HomeCamera cam;
    [SerializeField] private GuideTalk talk;
    [SerializeField] private GuideWalker body;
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
    [SerializeField] private SpriteRenderer arrow; // gürültüden sonra çocuğun yanında yolu gösterir
    [SerializeField] private Vector2 exitFront, photoSpot, cableSpot, windowSpot, shelfSpot, bedSpot; // keşifte çocuğun söz söylediği yerler

    [SerializeField] private SpriteRenderer sleeper; // ölünce yataktaki çocuk: 0-1 uyur, 2 gözü açık, 3 doğrulmuş, 4 göz kırpar, 5 yana bakar
    [SerializeField] private Sprite[] sleeps;
    [SerializeField] private Vector2 bedLook;

    // Kayıttaki adımlar
    public const int Meet = 0, ExitDoor = 1, Tv = 2, Chest = 3, ColorDoor = 4, Farewell = 5, Done = 6;
    private const float RepeatTime = 13f, QuipDistance = 2.2f, QuipTime = 28f, FastRate = 3f;

    public static HomeGuide Current { get; private set; }
    // Ara sahne oynarken çocuk yürümez, eşyalar tepki vermez
    public static bool Busy { get; private set; }
    // Pilot gelmeden önce: çocuk yürür, oyuncaklar çalışır, işe yarayan eşyalar (TV, sandık...) daha tepki vermez
    public static bool Exploring { get; private set; }
    public bool Teaching => GameState.Instance.Data.guideStep < Done;

    private float sinceLine;
    private string line = "";
    private int quip = -1;
    private bool pointing; // çocuğun yanındaki ok odadaki televizyonu gösteriyor
    private bool won; // boss yenilip eve dönüldü
    private int wonColor = -1, failed;  // yenilen boss'un rengi; görevde nerede kalındı (GameState.FailedAt)
    private float away;                 // son oynayıştan bu yana gün
    private bool touring;               // kapı dersinden sonra disket ve TV de gösterilecek
    private bool died, returned; // ölünerek dönüldü; turdan yeni dönüldü (oyun kapanıp açılmadı)
    private int fullTubes;
    private static int pausedFrame;

    private Transform Kid => child.transform;
    private static bool Fast => SceneSkip.On || (Keyboard.current != null && Keyboard.current.eKey.isPressed); // boşluk basılı tutulunca sahne geçilir (SceneSkip)
    private static bool Pressed => SceneSkip.On || Time.frameCount > pausedFrame + 1 && !GamePause.IsPaused && ((Keyboard.current != null && (Keyboard.current.eKey.wasPressedThisFrame || Keyboard.current.spaceKey.wasPressedThisFrame))
        || (Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame));

    private void Awake()
    {
        Current = this;
        var state = GameState.Instance;
        died = state.Died && state.Data.guideStep != Meet;
        state.Died = false;
        returned = state.HasRunResult;
        fullTubes = FullTubes;
        Busy = died || state.Data.guideStep == Meet;
        Exploring = false;
        won = state.JustWon >= 0; // HomeReturn.Start sıfırlamadan önce
        wonColor = state.JustWon;
        failed = died ? state.FailedAt : 0;
        away = state.DaysAway;
        state.FailedAt = 0;
        state.DaysAway = 0f;
    }

    private void OnDestroy()
    {
        if (Current != this) return;
        Current = null;
        Busy = Exploring = false;
    }

    private void Start()
    {
        talk.Follow(body.transform, Kid);
        ShowSnow(false);
        body.Renderer.enabled = false;
        foreach (var h in hands) h.gameObject.SetActive(false);
        lying.gameObject.SetActive(false);
        sleeper.gameObject.SetActive(died);
        if (died)
        {
            child.Warp(bedSpot);
            child.GetComponent<SpriteRenderer>().enabled = false;
        }
        if (!HomeEnding.Playing && GameState.Instance.HasTold(ToldTour)) Glints();
        if (!HomeEnding.Playing) StartCoroutine(Run()); // son sahnede pilotu HomeFarewell oynatır
    }

    // Duraklatma menüsünden: öğretici biter, pilot evde kalır
    public void Skip()
    {
        StopAllCoroutines();
        talk.Hide();
        ShowSnow(false);
        ScreenWave.Hide();
        TvFeel.Static(0f);
        GameState.Instance.DoorGift = 0;
        gameScreen.SetActive(true);
        lying.gameObject.SetActive(false);
        sleeper.gameObject.SetActive(false);
        talk.Follow(body.transform, Kid);
        child.GetComponent<SpriteRenderer>().enabled = true;
        foreach (var h in hands) h.gameObject.SetActive(false);
        body.transform.rotation = Quaternion.identity;
        body.transform.localScale = Vector3.one;
        if (Busy) cam.Release(0.4f);
        Busy = Exploring = false;
        GameState.Instance.GiveWeapon(ArenaGuide.GiftWeapon);
        GameState.Instance.SetGuideStep(Done);
        StartCoroutine(Hang(false));
    }

    private IEnumerator Run()
    {
        var state = GameState.Instance;
        if (HomePull.Arrived && state.Data.guideStep == Meet) yield return WakeScene();
        if (HomePull.Arrived) AudioManager.Instance?.ReturnHomeMusic(1f); // uyanış oynamadıysa
        HomePull.Arrived = false;
        TvFeel.Static(0f); // geçiş yarıda atlandıysa
        yield return null;
        if (died)
        {
            Appear(state.Data.guideStep < Done ? tvSpot : homeSpot);
            yield return WakeInBed();
        }
        while (HomeReturn.Busy) yield return null;
        if (state.Data.guideStep == Meet)
        {
            yield return Explore();
            yield return MeetScene();
        }
        else
        {
            bool played = state.Data.bestRound > 0;
            if (state.Data.guideStep <= Tv && played) state.SetGuideStep(Chest);
            if (state.Data.guideStep < Done) Appear(tvSpot);
        }
        if (state.Data.guideStep == ExitDoor) yield return ExitStep();
        if (state.Data.guideStep == Tv) yield return TvStep();
        if (state.Data.guideStep == Chest) yield return ChestStep();
        if (state.Data.guideStep == ColorDoor && !state.HasTold(ToldShelf)) yield return ShelfStep();
        if (state.Data.guideStep == ColorDoor) yield return ColorDoorStep();
        if (state.Data.guideStep == Farewell) yield return FarewellStep();
        if (touring) yield return TourStep();
        yield return Hang(body.Renderer.enabled);
    }

    private void Appear(Vector2 at)
    {
        body.PlaceAt(HomeHouse.Current.Room, at);
        body.Renderer.enabled = true;
        body.Stand(0);
    }

    // ---- Ölünce: TV'deki sonuç bitene kadar uyur, sıçrayıp doğrulur, bir şey söyleyip kalkar (sözler SENARYO 7 ve 8)
    private static int lastWake = -1;

    private static TalkLine[][] WakeLines => new[]
    {
        new[] { K("Ne oldu ya?", "What happened?", Scared) },
        new[] { K("Yine mi yatak...", "The bed again...", Sad) },
        new[] { K("Az kalmıştı!", "I was so close!", Angry) },
        new[] { K("Kolum... Kolum yerinde.", "My arm... Still there.", Scared) },
        new[] { K("Tamam. Tamam. Buradayım.", "Okay. Okay. I'm here.", Scared) },
        new[] { K("Bir daha.", "Again.", Angry) },
        new[] { K("Rüya mıydı? ... Hayır.", "Was that a dream? ... No.", Sad) },
        new[] { P("Bu sefer uzun sürdü.", "That took longer this time."), K("Ne uzun sürdü?", "What did?"), P("Uyanman.", "You waking up.") },
        new[] { P("Uyurken konuşuyorsun.", "You talk in your sleep."), K("Ne diyorum?", "What do I say?"), P("...Boş ver.", "...Never mind.") },
    };

    private IEnumerator WakeInBed()
    {
        bool first = GameState.Instance.Data.guideStep <= Chest;
        void Sleep(int frame) { sleeper.sprite = sleeps[frame]; body.Stand(talk.Mouth); }
        while (RunSummary.Busy || HomeReturn.Busy) { Sleep((int)(Time.time / 0.9f) % 2); yield return null; }
        cam.Look(bedLook, 0.6f);
        foreach (var (frame, time) in new[] { (1, .7f), (2, .3f), (0, .25f), (2, .35f) }) for (float t = 0f; t < time; t += Step) { Sleep(frame); yield return null; }
        sleeper.sprite = sleeps[3];
        CrtEffect.Glitch(0.2f);
        var head = new GameObject("SleepHead").transform; // balon yataktaki başın üstünde dursun
        head.position = bedSpot + new Vector2(-4.7f, 0.1f);
        talk.Follow(body.transform, head);
        TalkLine[] said;
        if (first) said = new[] { K("Hayır! ... Ha?", "No! ... Huh?", Scared).Shaking() };
        else
        {
            int n = WakeLines.Length, pick = lastWake < 0 ? Random.Range(0, n) : (lastWake + Random.Range(1, n)) % n;
            lastWake = pick;
            said = WakeLines[pick];
        }
        talk.ShowBalloon(said[0]);
        foreach (var (frame, time) in new[] { (3, .6f), (5, .4f), (3, .3f), (4, .12f), (3, .4f) }) for (float t = 0f; t < time; t += Step) { Sleep(frame); yield return null; }
        while (talk.Typing) { Sleep(3); yield return null; }
        for (float t = 0f; t < 0.6f; t += Step) { Sleep(3); yield return null; }
        talk.Follow(body.transform, Kid);
        Destroy(head.gameObject);
        sleeper.gameObject.SetActive(false);
        child.GetComponent<SpriteRenderer>().enabled = true;
        child.Face(HomeChild.Down);
        if (first) yield break; // sahne sürer (ChestStep)
        cam.Release(0.5f);
        Busy = false;
        while (talk.BalloonOpen && said.Length > 1) { body.Stand(talk.Mouth); yield return null; }
        for (int i = 1; i < said.Length; i++) yield return Remark(said[i]);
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
        // Yayın düzelir: karıncalanma çekilir, görüntü dalgalanarak yerine oturur
        yield return Wait(0.4f);
        TvFeel.Static(0f);
        yield return null;
        yield return ScreenWave.Take();
        const float clear = 1.3f;
        for (float t = 0f; t < clear; t += Step)
        {
            float k = 1f - t / clear;
            ScreenWave.Set(k * k, 0f);
            TvFeel.Static(Mathf.Max(k * 1.4f - 0.4f, Mathf.PerlinNoise(t * 5f, 7f) > 0.6f ? 0.3f * k : 0f));
            yield return null;
        }
        ScreenWave.Hide();
        TvFeel.Static(0f);
        yield return Wait(1.5f);
        AudioManager.Instance?.ReturnHomeMusic(5f); // gözlerini açarken ev müziği yavaşça geri gelir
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

    // ---- Keşif: çocuk evi tek başına gezer, gördüklerine şaşırır. Dış kapıyı deneyince (ya da oyalanınca) TV gürültü yapar
    private const float LostTime = 40f, NoiseEvery = 8f, NearScreen = 5.2f;

    private IEnumerator Explore()
    {
        var house = HomeHouse.Current;
        gameScreen.SetActive(false);
        cam.Release(0.5f);
        Busy = false;
        Exploring = true;
        bool At(int room, Vector2 spot, float range) => house.Room == room && Vector2.Distance(Kid.position, spot) < range;
        float idle = 0f;
        var left = new List<(System.Func<bool> here, TalkLine line)>
        {
            (() => true, K("Ne oldu bana?", "What just happened?", Scared)),
            (() => idle > 2.5f, K("Odamdayım... galiba.", "I'm in my room... I think.", Scared)),
            (() => At(0, cableSpot, 2f), K("Bunlar nereye gidiyor?", "Where do these go?")),
            (() => At(0, windowSpot, 1.5f), K("Az önce akşam değil miydi?", "Wasn't the sun still up?")),
            (() => At(0, shelfSpot, 1.6f), K("Hepsi yerinde. Hepsi.", "It's all here. Every single one.")),
            (() => At(0, bedSpot, 1.5f), K("Uyuyor muyum ben?", "Am I asleep?")),
            (() => house.Room == 1, K("Anne? ... Anne!", "Mom? ... Mom!", Scared)),
            (() => At(1, photoSpot, 1.6f), K("Bu kim? Bizde böyle biri yok.", "Who is that? That's not one of us.")),
            (() => Enumerable.Range(0, 4).Any(c => At(1, house.ColorDoorFront(c), 1.3f)), K("Açılmıyor.", "It won't open.")),
        };
        while (idle < LostTime)
        {
            yield return null;
            idle += Time.deltaTime;
            if (talk.BalloonOpen || house.Passing) continue;
            if (At(1, exitFront, 1.7f))
            {
                yield return KidSays(K("Hadi ama... Açıl!", "Come on... Open!", Scared).Shaking());
                yield return KidSays(K("Bu bizim kapımız değil.", "This isn't our door.", Scared));
                break;
            }
            int i = left.FindIndex(x => x.here());
            if (i < 0) continue;
            talk.ShowBalloon(left[i].line);
            left.RemoveAt(i);
            idle = 0f;
        }

        // Gürültü: çocuk televizyonun önüne gelene kadar arada yinelenir
        bool Near() => At(0, childBack, NearScreen) && !house.Passing && Physics2D.Linecast(Kid.position, childBack, LayerMask.GetMask("Wall")).collider == null;
        pointing = true;
        for (float t = NoiseEvery; !Near(); t += Time.deltaTime)
        {
            if (t >= NoiseEvery && !house.Passing)
            {
                t = 0f;
                yield return Noise();
                talk.ShowBalloon(K("Kim var orada?", "Who's there?", Scared));
            }
            yield return null;
        }
        talk.Hide();
        Exploring = pointing = false;
    }

    // Ok çocuğun çevresinde döner, gidilecek kapıyı (odadaysa televizyonu) gösterir
    private void LateUpdate()
    {
        var house = HomeHouse.Current;
        bool on = pointing && Exploring && house != null && !house.Passing;
        if (arrow.enabled != on) arrow.enabled = on;
        if (!on) return;
        Vector2 middle = (Vector2)Kid.position + Vector2.up * 0.6f, to = (house.Room == 0 ? childBack : house.DoorFront(house.Room, 0)) - middle;
        arrow.transform.SetPositionAndRotation(middle + to.normalized * (1.5f + 0.1f * Mathf.Sin(Time.time * 6f)), Quaternion.Euler(0f, 0f, Mathf.Atan2(to.y, to.x) * Mathf.Rad2Deg));
    }

    private IEnumerator KidSays(TalkLine line)
    {
        talk.ShowBalloon(line);
        while (talk.BalloonOpen) yield return null;
    }

    private IEnumerator Noise()
    {
        CrtEffect.Glitch(0.35f);
        for (int i = 0; i < 3; i++)
        {
            ShowSnow(true);
            Sfx.Play(Sfx.Lib?.tvStatic, 0.8f);
            for (float t = 0f; t < 0.16f; t += Time.deltaTime) yield return null;
            ShowSnow(false);
            for (float t = 0f; t < 0.14f; t += Time.deltaTime) yield return null;
        }
    }

    // ---- Tanışma: TV karıncalanır, pilot camdan fırlayıp yüzüstü düşer
    private IEnumerator MeetScene()
    {
        Busy = true;
        cam.Look(look, 0.6f);
        child.Face(HomeChild.Up);
        yield return Wait(0.7f);
        for (int i = 0; i < 2; i++)
        {
            ShowSnow(true);
            Sfx.Play(Sfx.Lib?.tvStatic, 0.7f);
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
        Sfx.Play(Sfx.Lib?.glassTap);
        yield return Wait(0.4f);
        hands[1].gameObject.SetActive(true);
        Sfx.Play(Sfx.Lib?.glassTap);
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
        Sfx.Play(Sfx.Lib?.bodyFall);
        for (int i = 0; i < 4; i++) HomePuff.Spawn(transform.parent, dust, body.Renderer.sharedMaterial, landing + new Vector2(i < 2 ? -0.9f : 0.9f, 0.2f), new Vector2(i < 2 ? -1.4f : 1.4f, 0.4f + i % 2 * 0.7f));
        yield return Wait(0.35f);
        ShowSnow(false);
        yield return Wait(0.8f);
        body.Show(GuideWalker.Jump);
        yield return Wait(0.3f);
        for (int i = 0; i < 6; i++) { body.Show(GuideWalker.FrontWalk + i % 2 * 2); yield return Wait(0.09f); }
        yield return Wait(0.9f);
        yield return Say(
            K("...", "...", Scared),
            P("Ah... Sırtım.", "Ow... My back.", Sad),
            K("Sen... televizyondan çıktın.", "You... came out of the TV.", Scared).Slowly(),
            P("Evet. Bir dakika.", "Yeah. Hold on."));
        yield return Wait(0.8f);
        yield return Say(P("...Sen beni görüyorsun.", "...You can see me.", Scared).Slowly());
        for (float t = 0f; t < 0.25f; t += Step) { body.WalkTo(landing + Vector2.left * 1.5f); yield return null; }
        body.Stop();
        body.Stand(0);
        child.Script = Vector2.left; // geri çekilir
        yield return Wait(0.22f);
        child.Script = Vector2.zero;
        yield return null;
        child.Face(HomeChild.Side);
        yield return Say(
            K("Yaklaşma!", "Stay back!", Scared).Shaking(),
            P("Tamam! Tamam. Buradayım, kıpırdamıyorum.", "Okay! Okay. I'm staying right here.", Scared),
            K("Annem nerede?", "Where's my mom?", Scared),
            P("Bilmiyorum. Burada senden başka kimseyi görmedim.", "I don't know. I haven't seen anyone here but you.", Sad),
            K("Burası benim evim!", "This is my house!", Angry),
            P("Öyle mi? Hep boştu.", "Is it? It's always been empty."),
            K("...Hep mi?", "...Always?", Scared));
        yield return Wait(0.5f);
        yield return Say(
            P("Çok oldu. Saymayı bıraktım.", "It's been a while. I stopped counting.", Away).Slowly(),
            K("Sen kimsin?", "Who are you?"),
            P("4812.", "4812."),
            K("O bir sayı.", "That's a number."),
            P("...Başka bir şey demediler ki.", "...It's the only thing anyone ever called me.", Sad),
            K("Ben eve gitmek istiyorum.", "I want to go home.", Sad),
            P("Dışarıda bir kapı var. Büyük olan. Onu denedin mi?", "There's a door out there. The big one. Did you try it?"),
            K("Açılmıyor.", "It won't open."),
            P("Bana da açılmadı. Gel, bir şey göstereceğim.", "Didn't open for me either. Come here, I want to show you something."));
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

    // ---- Dış kapı: dört boş yuva görünür
    private IEnumerator ExitStep()
    {
        SetLine(Loc.T("Bu taraftan!", "This way!"));
        while (!Lead(1, exitSpot) || Vector2.Distance(Kid.position, exitSpot) > 4f) yield return null;
        yield return SceneBegin(exitLook);
        yield return Say(
            P("Şuraya bak. Dört boşluk.", "Look at this. Four empty spots."),
            K("Bir şey mi takılıyor buraya?", "Is something supposed to go in there?"),
            P("Bence öyle. Hiç dolu görmedim.", "I think so. I've never seen them filled."),
            K("Arkasında ne var?", "What's behind it?"),
            P("Bilmiyorum.", "I don't know.", Away),
            K("Bizim evse sokak vardır.", "If this is my house, it's the street."),
            P("...Umarım öyledir.", "...I hope you're right.", Sad));
        yield return Knock();
        yield return Say(
            K("Bunu duydun mu?", "Did you hear that?", Scared),
            P("Hayır. Gidelim buradan.", "No. Let's go.", Scared));
        SceneEnd();
        GameState.Instance.SetGuideStep(Tv);
    }

    // Dış kapının arkasından bir şey vurur: ikisi de susar
    private IEnumerator Knock()
    {
        for (int i = 0; i < 2; i++)
        {
            Sfx.Play(Sfx.Lib?.knock);
            for (int k = 0; k < 4; k++) HomePuff.Spawn(transform.parent, dust, body.Renderer.sharedMaterial, exitLook + new Vector2(-0.9f + k * 0.6f, 1.2f), new Vector2(0f, -0.5f));
            yield return cam.Knock();
            yield return Wait(0.35f);
        }
        yield return Wait(1f);
    }

    // ---- TV: oyuncu mindere oturup ilk tura girene kadar
    private IEnumerator TvStep()
    {
        SetLine(Loc.T("Odana dönelim.", "Back to your room."));
        while (!Lead(0, tvSpot) || HomeSeat.IsSeated || Vector2.Distance(Kid.position, tvSpot) > 6f) yield return null;
        yield return SceneBegin(look);
        yield return Say(
            P("Ben buradan çıktım. Demek ki girilebiliyor da.", "I came out of here. So there must be a way in."),
            K("İçinde ne var?", "What's in there?"),
            P("Bana iyi davranmayan şeyler.", "Things that weren't very nice to me.", Away),
            K("O zaman neden gireyim?", "Then why would I go in?", Scared),
            P("Çünkü onlarda renkli ışıklar var. Kapılar da o renklerde.", "Because they carry colored lights. And the doors are the same colors."),
            K("Emin misin?", "Are you sure?"),
            P("Hayır. Ama başka bir fikrim yok.", "No. But it's the only idea I've got.", Sad));
        yield return Wait(0.7f);
        yield return Say(
            K("...Sen de geliyorsun.", "...You're coming with me.", Angry),
            P("Ben mi? ... Tamam. Geliyorum.", "Me? ... Okay. I'm coming.", Scared));
        SceneEnd();
        SetLine(Loc.T("Mindere otur.\nGri kaseti seç.", "Sit on the cushion.\nPick the gray tape."));
        while (true) { PointAt(0, tvSpot, true); yield return null; }
    }

    // ---- Sandık: silahların yeri
    private IEnumerator ChestStep()
    {
        var state = GameState.Instance;
        while (state.HasRunResult || HubPanels.AnyOpen) { body.Stand(0); yield return null; } // orb'lar cüzdana uçsun
        if (returned)
        {
            yield return SceneBegin(null);
            if (died) yield return Say(
                P("Buradasın. İyisin.", "You're here. You're okay.", Scared),
                K("Ben... vuruldum.", "I... got hit.", Scared).Slowly(),
                P("Evet. Ben de gördüm. Sonra buradaydın.", "Yeah. I saw it. Then you were here."),
                K("Işıklar?", "The lights?"),
                P("Çoğu orada kaldı.", "Most of them are still in there.", Sad));
            else yield return Say(
                K("Ellerim titriyor.", "My hands won't stop shaking.", Scared).Shaking(),
                P("Otur biraz. Geçer.", "Sit down for a bit. It passes."),
                K("Sen nereye kayboldun?", "Where did you go?", Angry),
                P("...Saklandım. Özür dilerim.", "...I hid. I'm sorry.", Sad));
            yield return Say(P("Silahını sandığa koydum. Başkaları da var orada.", "I put your weapon in the chest. There are others in there."));
            SceneEnd();
        }
        state.GiveWeapon(ArenaGuide.GiftWeapon); // öğreticisi yarıda kalmış eski kayıt
        SetLine(Loc.T("Sandığa bir bak.", "Look in the chest."));
        while (!WeaponTreeUI.IsOpen) { PointAt(0, chestSpot, false); yield return null; }
        line = "";
        while (HubPanels.AnyOpen) yield return null;
        state.SetGuideStep(ColorDoor);
    }

    // ---- Evi gezdirme: kitaplık (gelişimler), veda, sonra disket ve TV. Gösterilen eşya ilk kullanılana kadar parıldar
    private const int ToldShelf = 46, ToldTour = 47, UsedShelf = 48, UsedDisk = 49, UsedTv = 50;

    private IEnumerator ShelfStep()
    {
        var state = GameState.Instance;
        while (state.HasRunResult || HubPanels.AnyOpen) { body.Stand(0); yield return null; }
        SetLine(Loc.T("Kitaplığa da bak.", "The shelf, too."));
        Vector2 spot = FreeNear(shelfSpot + Vector2.right * 1.6f);
        while (!Lead(0, spot) || Vector2.Distance(Kid.position, spot) > 3.5f)
        {
            if (UpgradeStandUI.IsOpen) break;
            yield return null;
        }
        while (HubPanels.AnyOpen) yield return null;
        yield return SceneBegin(null);
        yield return Say(
            P("Işıkları buraya verince daha dayanıklı oluyorsun.", "Give the lights to this shelf and you get tougher."),
            K("Bunlar benim kitaplarım.", "Those are my books."),
            P("Ben de okuyacaktım. Sayfalar boş.", "I tried to read one. The pages are blank.", Away));
        SceneEnd();
        state.MarkTold(ToldShelf);
    }

    // Yol engelliyse en yakın boş yer
    private static Vector2 FreeNear(Vector2 want)
    {
        int wall = LayerMask.GetMask("Wall", "Pit");
        for (float r = 0f; r < 3f; r += 0.4f)
            for (int a = 0; a < 8; a++)
            {
                Vector2 p = want + (Vector2)(Quaternion.Euler(0f, 0f, -90f + a * 45f) * Vector3.right * r);
                if (Physics2D.OverlapCircle(p, 0.35f, wall) == null) return p;
            }
        return want;
    }

    // Vedadan sonra odaya birlikte dönülür. Oyuncu beklemez: oturur, panel açar ya da oyalanırsa pilot susar
    private IEnumerator TourStep()
    {
        touring = false;
        var desk = FindAnyObjectByType<ExitDesk>();
        if (desk != null)
        {
            var at = desk.GetComponent<SpriteRenderer>().bounds;
            Vector2 spot = FreeNear(new Vector2(at.center.x - 1.5f, at.min.y - 0.6f));
            for (float t = 0f; t < 40f && !HomeSeat.IsSeated && !ExitScreen.IsOpen; t += Time.deltaTime)
            {
                bool there = Lead(0, spot);
                if (there && Vector2.Distance(Kid.position, spot) < 5f)
                {
                    yield return Remark(P("Bırakmak istersen disketi al. Kaldığın yer durur.", "If you want to stop, take the disk. It keeps your place."));
                    break;
                }
                yield return null;
            }
        }
        for (float t = 0f; t < 12f && !HomeSeat.IsSeated && HomeHouse.Current.Room == 0 && body.Room == 0 && !Lead(0, tvSpot); t += Time.deltaTime) yield return null;
        if (!HomeSeat.IsSeated && body.Room == 0) yield return Remark(P("Hazır olunca televizyona otur. Ben buradayım.", "Sit at the TV when you're ready. I'll be here."));
    }

    private static void Glints()
    {
        void On<T>(float delay, int bit, System.Func<bool> open) where T : Component
        {
            var item = FindAnyObjectByType<T>();
            if (item == null || GameState.Instance.HasTold(bit)) return;
            HomeSparkle.On(item, delay, () =>
            {
                if (!open()) return false;
                GameState.Instance.MarkTold(bit);
                return true;
            });
        }
        On<UpgradeStand>(0.5f, UsedShelf, () => UpgradeStandUI.IsOpen);
        On<ExitDesk>(1.3f, UsedDisk, () => ExitScreen.IsOpen);
        On<HomeSeat>(2.1f, UsedTv, () => HomeSeat.IsSeated);
    }

    // ---- Renkli kapı: ilk orb'ları pilot verir, oyuncunun topladığı gitmez
    private const int LessonOrbs = 20;
    private static int GivenOrbs => GameState.Instance.Data.tubes.Sum();

    private IEnumerator ColorDoorStep()
    {
        var state = GameState.Instance;
        while (state.HasRunResult) { body.Stand(0); yield return null; }
        if (GivenOrbs == 0)
        {
            state.DoorGift = LessonOrbs;
            SetLine(Loc.T("Bir de şu kapılara\nbakalım mı?", "Want to take a look\nat those doors?"));
            Vector2 spot = HomeHouse.Current.ColorDoorFront((int)EnemyColor.Blue) + new Vector2(1.6f, 0f); // en yakın kapı
            bool there = false;
            while (GivenOrbs == 0)
            {
                PointAt(1, spot, true);
                if (!there && body.Room == 1 && !body.Moving && Vector2.Distance(Kid.position, body.Position) < 4f)
                {
                    there = true;
                    SetLine(Loc.T("Bende birkaç tane var.\nSen dene.", "I've got a few on me.\nYou try."));
                }
                yield return null;
            }
            int given;
            do // elini çekene kadar
            {
                given = GivenOrbs;
                for (float t = 0f; t < 0.7f; t += Time.deltaTime) { body.Stand(talk.Mouth, true, true); yield return null; }
            }
            while (given != GivenOrbs);
            state.DoorGift = 0;
            yield return Remark(K("Işığı içine aldı.", "It took the light."));
            yield return Remark(P("Bende hiç böyle olmamıştı.", "It never did that for me."));
            yield return Remark(K("Dolarsa açılır mı?", "Will it open if it's full?"));
            yield return Remark(P("Öğrenelim.", "Let's find out."));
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
        yield return Say(
            K("Sen ne yapacaksın?", "What are you going to do?"),
            P("Odanda beklesem olur mu? Televizyonun yanında.", "Can I wait in your room? By the TV.", Away),
            K("...Bir şeye dokunma.", "...Don't touch anything."),
            P("Dokunmam.", "I won't.", Smile));
        SceneEnd();
        GameState.Instance.MarkTold(ToldTour);
        Glints();
        touring = true;
        GameState.Instance.SetGuideStep(Done);
    }

    // ---- Sonrası: çocuğun odasında durur, yanına gelince arada bir laf atar
    private static TalkLine[][] Quips => Sealed == 0 ? new[]
    {
        new[] { P("Ayıcığın adı ne?", "What's the bear's name?"), K("Söylemem.", "Not telling.") },
        new[] { P("Burada hiç sabah olmuyor.", "It never turns morning here.") },
        new[] { K("Hiç uyumuyor musun?", "Don't you ever sleep?"), P("Uyumayı denedim. Kapanıyorum, o kadar.", "I tried. I just sort of switch off.") },
        new[] { P("Telefon çaldı demin. Açmadım.", "The phone rang earlier. I didn't pick up.") },
        new[] { P("Ellerimi cebime koymak isterdim. Cebim yok.", "I'd put my hands in my pockets. I don't have any.") },
    }
    : new[]
    {
        new[] { P("Bulut. ... Yok bir şey, kendi kendime söylüyorum.", "Cloud. ... Nothing, just trying it out.") },
        new[] { K("Senin oyunun nasıldı?", "What was your game like?"), P("Uçuyordum. Yani, uçacaktım.", "I flew. Well, I was going to.") },
        new[] { K("Seni oynayan oldu mu?", "Did anyone ever play you?"), P("Bir kişi. Çok kısa.", "One person. Not for long.") },
        new[] { P("Annen seni aramış mıdır?", "Think your mom's looking for you?"), K("...Arar.", "...She would be.") },
        new[] { K("Korkuyor musun?", "Are you scared?"), P("Sen yokken, evet.", "When you're gone, yeah.") },
    };

    // Uzun sohbetler: kaç parça varken söylendiği ve sözleri; her biri bir kez (kayıttaki bitler ToldChats'ten başlar)
    private const int ToldChats = 7;
    private static (int pieces, TalkLine[] lines)[] Chats => new[]
    {
        (0, new[] { P("Buradaki saatlerin hepsi aynı yerde duruyor.", "Every clock in here is stuck on the same time."), K("Belki pilleri bitmiştir.", "Maybe the batteries died."), P("Hepsinin mi?", "All of them?", Away) }),
        (0, new[] { K("Sen acıkmaz mısın?", "Don't you get hungry?"), P("Acıkmak nasıl bir şey?", "What does that feel like?"), K("...Boş ver. Ben acıktım galiba.", "...Never mind. I think I am.", Sad) }),
        (0, new[] { P("Bu düğme ne işe yarıyor?", "What does this switch do?"), K("Işığı açıyor.", "It turns on the light."), P("Bir daha yapsana.", "Do it again.", Smile) }),
        (0, new[] { K("Oradayken beni görüyor musun?", "Can you see me when I'm in there?"), P("Televizyondan. Sana bağırıyorum.", "On the TV. I yell at it."), K("Duyuyorum.", "I can hear you."), P("...Duyuyor musun?", "...You can?", Smile) }),
        (1, new[] { P("Bana bir daha söylesene.", "Say it again.", Away), K("Neyi?", "Say what?"), P("Adımı.", "My name."), K("Bulut.", "Cloud.", Smile) }),
        (1, new[] { K("Senin oyununda ne vardı?", "What was in your game?"), P("Bir tepe. Bir de gökyüzü. Tepenin arkasını yapmamışlar.", "A hill. And the sky. They never made what's behind the hill.", Away) }),
        (1, new[] { K("Annem şimdi kapıyı çalıp duruyordur.", "My mom's probably knocking on the door right now.", Sad), P("Hangi kapıyı?", "Which door?"), K("...Benimkini.", "...Mine.", Sad) }),
        (2, new[] { P("Eskiden sen gidince sayardım.", "I used to count when you left.", Away), K("Neyi?", "Count what?"), P("Dönene kadar geçen zamanı. Artık saymıyorum.", "How long until you came back. I stopped."), K("Neden?", "Why?"), P("Dönüyorsun çünkü.", "Because you come back.", Smile) }),
        (2, new[] { K("Onlarla dövüşmek hoşuma gitmiyor.", "I don't like fighting them.", Sad), P("Bence onların da gitmiyor.", "I don't think they like it either.", Sad) }),
        (2, new[] { K("Koridordaki fotoğraf...", "That photo in the hallway..."), P("Kablo takılmış ayağına, dikkat et.", "Careful, there's a cable on your foot.", Away), K("Takılmamış.", "No there isn't.", Angry), P("...Pardon.", "...Sorry.", Sad) }),
        (3, new[] { P("Kapı açılınca ilk ne yapacaksın?", "What's the first thing you'll do when it opens?"), K("Yemek yiyeceğim.", "Eat."), P("Sonra?", "And then?"), K("Sana da ayıracağım.", "Save you some.", Smile) }),
        (3, new[] { K("Dışarıda yağmur yağar bazen.", "It rains sometimes, out there."), P("Bulutlardan, değil mi?", "From clouds, right?"), K("Evet.", "Yeah."), P("...İyiymiş.", "...That's nice.", Smile) }),
        (3, new[] { P("Bugün kapının önünden geçtim. Durmadım.", "I walked past the door today. I didn't stop.", Away), K("Ben de duramıyorum orada.", "I can't stand there either.", Scared) }),
        (4, new[] { K("Hazır mısın?", "You ready?"), P("Sen?", "Are you?"), K("Hayır.", "No.", Scared), P("Ben de.", "Me neither.", Sad) }),
        (4, new[] { P("Ne olursa olsun, dönüp arkana bakma.", "Whatever happens, don't look back.", Sad), K("Bakarım.", "I will.", Angry), P("...Biliyorum.", "...I know.", Sad) }),
        // Buradan sonrası ikinci bit alanında (ChatBit); yenisi hep sona eklenir
        (0, new[] { P("Mutfakta bir ışık var. Dolabın içinde.", "There's a light in the kitchen. Inside the cabinet."), K("Buzdolabı o.", "That's the fridge."), P("Kapatınca da yanıyor mu?", "Does it stay on when you close it?"), K("...Bilmiyorum.", "...I don't know.") }),
        (0, new[] { K("Bu yatakta mı uyuyorsun?", "Do you sleep in that bed?"), P("Hayır. O senin.", "No. It's yours.") }),
        (1, new[] { P("Pencereden baktım. Karşı evde ışık yanıyor.", "I looked out the window. There's a light on across the street."), K("Kim var orada?", "Who's there?"), P("Hep aynı ışık. Hiç sönmüyor.", "Always the same light. It never goes off.", Away) }),
        (2, new[] { K("Televizyondan nasıl görünüyorum?", "What do I look like on the TV?"), P("Küçük.", "Small."), K("...", "...", Angry), P("Ama hep ayakta.", "Always standing, though.", Smile) }),
        (3, new[] { P("Sen gidince kim konuşacak benimle?", "Who's going to talk to me when you leave?", Sad), K("Daha gitmedim.", "I haven't left yet."), P("Doğru.", "Right.", Smile) }),
        (4, new[] { K("Ayıcığın adı Fındık.", "The bear's name is Hazel."), P("...Söylemem demiştin.", "...You said you wouldn't tell."), K("Söyledim işte.", "Well, I told you.", Smile) }),
    };
    private static int ChatBit(int i) => i < 15 ? ToldChats + i : 36 + i - 15;

    // Renk görevinden dönünce, parça konuşmasından sonra (EnemyColor sırası)
    private const int ToldQuest = 32;
    private static TalkLine[] AfterQuest(int color) => color switch
    {
        0 => new[] { P("Kalabalık sustu mu?", "Did the crowd go quiet?"), K("Kimse yoktu ki. Tribünler boştu.", "There wasn't one. The seats were empty.", Sad), P("...O hâlâ duyuyordu demek.", "...So he could still hear them.", Sad) },
        1 => new[] { K("Taşların hepsini tek başına dizmiş.", "She set up all the pieces by herself."), P("Her gece mi?", "Every night?"), K("Bilmiyorum. Hiç tozlanmamışlardı.", "I don't know. There was no dust on them.", Sad) },
        2 => new[] { P("Bu gece motor sesi yok.", "No engine tonight.", Away), K("Çizgiyi arıyordu.", "He was looking for the line."), P("Bulsa durur muydu sence?", "Think he'd have stopped if he found it?"), K("Durdu zaten.", "He did stop.") },
        _ => new[] { K("Ona kaç kişi basmıştır?", "How many people stepped on him?", Sad), P("Herkes. Oyun öyle başlıyor.", "Everyone. That's how the game starts.", Away), K("Ben bir daha basmam.", "I won't do it again.", Angry) },
    };

    // Görev yarıda kalınca (GameState.FailedAt)
    private static TalkLine[] FailTalk(int at) => at switch
    {
        1 => new[] { P("Kapıları öğrendin en azından.", "At least you know the way in now."), K("Bir tanesini.", "One of them.", Angry), P("Bir tane yeter.", "One's enough.") },
        2 => new[] { P("Az kalmıştı. Gördüm.", "That was close. I saw."), K("Söyleme.", "Don't say it.", Angry), P("Söylemiyorum.", "I'm not saying it.") },
        _ => new[] { K("Çok güçlü.", "It's too strong.", Sad), P("Vurmadan önce bir an duruyor. Televizyondan belli oluyor.", "It stops for a second before it hits. You can tell from the TV.") },
    };

    // Bir şey ilk kez yapılınca: eve girişte sayılır, artınca söylenir
    private const int ToldWeapon = 42, ToldUpgrade = 43, ToldHalf = 44, ToldArcade = 45;
    private const float LongAway = 3f; // gün
    private static int Weapons => GameState.Instance.Data.unlockedWeapons.Count(u => u);
    private static int Upgrades { get { var d = GameState.Instance.Data; return d.heartLevel + d.speedLevel + d.magnetLevel + d.dashLevel + d.shieldLevel; } }
    private static int HalfTubes => GameState.Instance.Data.tubes.Count(t => t >= GameState.TubeTarget / 2);
    private int hadWeapons, hadUpgrades, hadHalf;

    private void CountFirsts() => (hadWeapons, hadUpgrades, hadHalf) = (Weapons, Upgrades, HalfTubes);

    private TalkLine[] FirstTalk()
    {
        var state = GameState.Instance;
        bool Once(bool now, int bit)
        {
            if (!now || state.HasTold(bit)) return false;
            state.MarkTold(bit);
            return true;
        }
        bool weapon = Weapons > hadWeapons, upgrade = Upgrades > hadUpgrades;
        (hadWeapons, hadUpgrades) = (Weapons, Upgrades);
        if (Once(weapon, ToldWeapon)) return new[] { P("O hiç oradan çıkmamıştı.", "No one's ever taken that one out.") };
        if (Once(upgrade, ToldUpgrade)) return new[] { P("Fark ettin mi?", "Feel it?"), K("Biraz.", "A little."), P("Ben buradan fark ettim.", "I can see it from here.", Smile) };
        if (Once(state.Data.arcadeBestRound > 0, ToldArcade)) return new[] { K("Bunun sonu yok mu?", "Doesn't this one end?"), P("Üstünde yazmıyordu.", "It didn't say on the front.") };
        if (away < LongAway) return null;
        away = 0f;
        return new[] { P("Geldin.", "You came back.", Smile), K("Ne kadar oldu?", "How long was it?"), P("Saatler duruyor, bilemedim.", "The clocks don't move. I couldn't tell.", Away) };
    }

    // Kapı yarıya gelince pilot çocuğun yanında belirir
    private IEnumerator HalfTalk()
    {
        GameState.Instance.MarkTold(ToldHalf);
        body.PlaceAt(1, (Vector2)Kid.position + Vector2.right * 1.7f);
        CrtEffect.Glitch(0.25f);
        Sfx.Play(Sfx.Lib?.dash, 0.6f);
        yield return Remark(P("Yarısı doldu. Geçen gün boştu burası.", "It's half full. It was empty the other day."));
    }

    private static TalkLine[] NextChat()
    {
        var state = GameState.Instance;
        if (state.Data.bossDefeated) return null;
        var all = Chats;
        for (int i = 0; i < all.Length; i++)
        {
            if (all[i].pieces != Sealed || state.HasTold(ChatBit(i))) continue;
            state.MarkTold(ChatBit(i));
            return all[i].lines;
        }
        return null;
    }

    // Kaçarak dönünce arada bir (SENARYO 9)
    private static int lastEscape;

    private static TalkLine[] EscapeTalk()
    {
        var state = GameState.Instance;
        if (Enumerable.Range(0, 4).Sum(c => state.GetLastRunKept((EnemyColor)c)) < 60) return new[] { P("Azı da az değildir.", "A little still counts.") };
        if (state.LastRunWavesCleared >= 5) return new[] { K("Sonu yok bunun.", "It never ends."), P("Ben de sonunu görmedim.", "I never saw the end of it either.") };
        return ++lastEscape % 2 == 1 ? new[] { P("Kapıdan her geçişinde nefesimi tutuyorum.", "I hold my breath every time you go for that exit.") }
            : new[] { K("Oradakiler beni tanıyor gibi.", "It's like they know me in there."), P("Bana hiç öyle bakmadılar.", "They never looked at me like that.") };
    }

    // Renk kaseti bulununca (EnemyColor sırası)
    private static TalkLine[] Hero(int color) => color switch
    {
        0 => new[] { K("Üstünde eldiven var.", "There's a glove on it."), P("...Onu hatırlıyorum. Kalabalık bağırırdı adını.", "...I remember him. The crowd used to shout his name.", Sad) },
        1 => new[] { K("Bu taç ne?", "What's with the crown?"), P("Tek başına kalmış biri.", "Someone who got left alone.", Sad) },
        2 => new[] { K("Bir araba.", "It's a car."), P("Bazen geceleri motorunu duyuyorum.", "Some nights I can hear the engine.", Away) },
        _ => new[] { K("Mantar mı bu?", "Is that a mushroom?"), P("Gülme. Sakın gülme.", "Don't laugh. Whatever you do, don't laugh.", Scared) },
    };

    // Boss yenilip dönülünce, kaçıncı parça olduğuna göre. İlkinde çocuk pilota ad takar
    private static TalkLine[] AfterWin(int pieces) => pieces switch
    {
        1 => new[]
        {
            K("Sonunda durdu. Bana baktı.", "It just stopped at the end. It looked at me."), P("Kızgın mıydı?", "Was it angry?"),
            K("Hayır. Yorgundu.", "No. It was tired.", Sad),
            P("Bu parça... Kapıdaki boşluğa benziyor.", "That piece... It looks like the gap in the door."),
            K("Kutunda ne var senin? Kasetinin üstünde?", "What's on your box? On your tape?"), P("Ben varım. Arkamda da bir bulut.", "Me. And a cloud behind me."),
            K("O zaman adın Bulut.", "Then your name's Cloud.", Smile), P("...", "...", Scared), P("Bulut. ... Olur.", "Cloud. ... Yeah. Okay.", Smile).Slowly(),
        },
        2 => new[]
        {
            K("Bulut, fotoğraftaki kim?", "Cloud, who's that in the photo?"), P("Hangi fotoğraf?", "What photo?", Away),
            K("Hangisi olduğunu biliyorsun.", "You know which one.", Angry), P("...Başka zaman. Olur mu?", "...Some other time. All right?", Sad),
        },
        3 => new[]
        {
            P("Sana bir şey söyledim, doğru değildi.", "I told you something that wasn't true.", Away), K("Neyi?", "What?"),
            P("Kapıdaki sesi ben de duydum.", "At the door. I heard it too.", Sad), K("Biliyorum. Elin titriyordu.", "I know. Your hand was shaking."),
        },
        _ => new[]
        {
            P("Bu sonuncusu.", "That's the last one."), K("Sen de geleceksin, değil mi?", "You're coming too, right?"),
            P("Önce açılsın da.", "Let's get it open first.", Away), K("Bulut.", "Cloud.", Sad), P("...Gelmeyi çok isterim.", "...I'd really like to.", Sad).Slowly(),
        },
    };

    private static int Sealed => Enumerable.Range(0, 4).Count(c => GameState.Instance.IsSealed((EnemyColor)c));
    private static int FullTubes => Enumerable.Range(0, 4).Count(c => GameState.Instance.IsTubeFull((EnemyColor)c));

    private const int ToldExit = 4, ToldOpened = 5;

    // Odada sırası gelen konuşma; yoksa null
    private TalkLine[] NextTalk()
    {
        var state = GameState.Instance;
        if (won)
        {
            won = false;
            GuideTalk.Unnamed = Sealed == 1;
            return AfterWin(Sealed);
        }
        if (wonColor >= 0)
        {
            int color = wonColor;
            wonColor = -1;
            if (!state.HasTold(ToldQuest + color))
            {
                state.MarkTold(ToldQuest + color);
                return AfterQuest(color);
            }
        }
        for (int c = 0; c < 4; c++)
        {
            if (!state.HasCassette((EnemyColor)c) || state.IsSealed((EnemyColor)c) || state.HasTold(c)) continue;
            state.MarkTold(c);
            return Hero(c);
        }
        return null;
    }

    private static bool Free => !HomeReturn.Busy && !HomeHouse.Current.Passing && !HubPanels.AnyOpen && !HomeSeat.IsSeated && !GameState.Instance.HasRunResult;
    private static bool DoorReady => !GameState.Instance.Data.bossDefeated && !GameState.Instance.HasTold(ToldExit) && Enumerable.Range(0, 4).All(c => GameState.Instance.IsPiecePlaced((EnemyColor)c));

    // Dört parça da takılınca pilot dış kapının yanında belirir
    private IEnumerator ExitTalk()
    {
        GameState.Instance.MarkTold(ToldExit);
        body.PlaceAt(1, exitSpot);
        CrtEffect.Glitch(0.25f);
        Sfx.Play(Sfx.Lib?.dash, 0.6f);
        yield return SceneBegin(exitLook);
        yield return Knock();
        yield return Say(
            K("Arkasında sokak yok, değil mi?", "It's not the street back there, is it?", Scared),
            P("Hayır.", "No.", Sad),
            K("Sen biliyordun.", "You knew.", Angry),
            P("Tahmin ediyordum. Söylersem gitmezsin sandım.", "I had a feeling. I thought if I told you, you wouldn't go.", Sad),
            K("Yine de gideceğim.", "I'm still going.", Angry),
            P("Biliyorum. Ben buradayım.", "I know. I'll be right here."));
        SceneEnd();
    }

    // Renkli kapı ilk kez dolunca pilot çocuğun yanında belirir
    private IEnumerator OpenedTalk()
    {
        GameState.Instance.MarkTold(ToldOpened);
        body.PlaceAt(1, (Vector2)Kid.position + Vector2.right * 1.7f);
        CrtEffect.Glitch(0.25f);
        Sfx.Play(Sfx.Lib?.dash, 0.6f);
        yield return Remark(K("Açıldı...", "It opened...", Scared));
        yield return Remark(P("Açıldı.", "It opened."));
    }

    private IEnumerator Hang(bool walkBack)
    {
        line = "";
        var house = HomeHouse.Current;
        if (!walkBack) body.PlaceAt(0, homeSpot);
        body.Renderer.enabled = true;
        float wait = 1.5f;
        CountFirsts();
        if (failed > 0 && Random.value > 0.6f) failed = 0;
        bool escaped = returned && !died && GameState.Instance.LastRunEscaped && Random.value < 0.45f;
        while (true)
        {
            yield return null;
            if (body.Room != 0) // kendi odasına yürüyerek döner; çocuk başka odaya geçtiyse orada belirir
            {
                if (house.Passing) continue;
                if (house.Room != body.Room || body.WalkTo(house.DoorFront(body.Room, 0))) body.PlaceAt(0, homeSpot);
                continue;
            }
            if (body.WalkTo(homeSpot)) body.Stand(talk.Mouth);
            wait -= Time.deltaTime;
            if (!Free) continue;
            if (house.Room == 1 && DoorReady) { yield return ExitTalk(); continue; }
            if (house.Room == 1 && FullTubes > fullTubes)
            {
                fullTubes = FullTubes;
                if (!GameState.Instance.HasTold(ToldOpened)) yield return OpenedTalk();
                continue;
            }
            if (house.Room == 1 && HalfTubes > hadHalf)
            {
                hadHalf = HalfTubes;
                if (!GameState.Instance.HasTold(ToldHalf)) yield return HalfTalk();
                continue;
            }
            if (house.Room != 0) continue;
            var next = NextTalk();
            if (next != null)
            {
                yield return SceneBegin(null);
                yield return Say(next);
                SceneEnd();
                wait = QuipTime;
                escaped = false;
                continue;
            }
            var firsts = wait > QuipTime - 2f ? null : FirstTalk(); // az önce konuştuysa bekler
            if (firsts == null && failed > 0) { firsts = FailTalk(failed); failed = 0; }
            if (firsts != null)
            {
                foreach (var l in firsts) yield return Remark(l);
                wait = QuipTime;
                escaped = false;
                continue;
            }
            if (escaped)
            {
                escaped = false;
                foreach (var l in EscapeTalk()) yield return Remark(l);
                wait = QuipTime;
                continue;
            }
            if (wait > 0f || body.Moving || Vector2.Distance(Kid.position, body.Position) > QuipDistance) continue;
            var said = NextChat();
            if (said == null)
            {
                var all = Quips;
                quip = (quip + (quip < 0 ? Random.Range(1, all.Length + 1) : 1)) % all.Length;
                said = all[quip];
            }
            foreach (var l in said) yield return Remark(l);
            wait = QuipTime;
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
    private IEnumerator Say(params TalkLine[] lines)
    {
        foreach (var l in lines) yield return SayOne(l);
    }

    private IEnumerator SayOne(TalkLine text)
    {
        talk.ShowBox(text);
        yield return null;
        while (true)
        {
            if (!text.Kid && text.Face == Away) body.Show(GuideWalker.SideIdle + (int)(Time.time / 0.55f) % 2, Kid.position.x > body.Position.x); // çocuktan öteye bakar
            else body.Stand(talk.Mouth);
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
    private IEnumerator Remark(TalkLine text)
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
