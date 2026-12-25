using System.Collections;
using UnityEngine;

// Pilotun arenadaki öğreticisi (GDD 1.1): yalnız yeni kayıtta, ilk turda, 1. dalgadan önce.
// Ateş, orb, "kırmızıya kırmızı" ve atılma; her adım oyuncu yapınca geçer, o sırada hasar alınmaz.
// 1. dalgadan sonra kapı açılınca çıkışı da anlatır. RoundManager.Start çağırır.
public class ArenaGuide : MonoBehaviour
{
    [SerializeField] private GuideTalk talk;
    [SerializeField] private GuideWalker body;
    [SerializeField] private WaveSpawner spawner;
    [SerializeField] private OrbSpawner orbs;
    [SerializeField] private RunTracker tracker;
    [SerializeField] private PlayerController player;

    private const int RunnerType = 0, ShooterType = 1; // WaveSpawner.enemies sırası
    public const int GiftWeapon = 1;                    // Üçlü Atış: ilk kırmızı silah, oyuncuda kalır
    private const float SlowEnemy = 0.6f, RepeatTime = 9f, FarDistance = 7f, NearDistance = 4f;

    public static ArenaGuide Current { get; private set; }

    // Alıştırma gerekiyor mu: öğretici TV adımını geçmemiş ve hiç raund oynanmamış
    public bool Wanted { get; private set; }
    public bool Teaching { get; private set; }

    private PlayerHealth health;
    private WeaponController weapons;
    private int wallMask, matched;
    private bool skipped, dashed, following;
    private string line = "";
    private float sinceLine;

    private Vector2 Kid => player.transform.position;
    private bool Going => !skipped && !tracker.Ended;
    private bool Clear => spawner.Remaining == 0;
    private int Ammo => tracker.Get(EnemyColor.Red);

    private void Awake()
    {
        Current = this;
        health = player.GetComponent<PlayerHealth>();
        weapons = player.GetComponent<WeaponController>();
        wallMask = LayerMask.GetMask("Wall", "Pit");
        var state = GameState.Instance;
        Wanted = !state.ArcadeRun && state.Mission < 0 && state.Data.guideStep <= HomeGuide.Tv && state.Data.bestRound == 0;
    }

    private void OnDestroy() { if (Current == this) Current = null; }
    private void OnEnable() => Enemy.Hit += OnHit;
    private void OnDisable() => Enemy.Hit -= OnHit;
    private void OnHit(Enemy e) { if (e.LastHitMatched) matched++; }

    private void Start()
    {
        talk.Follow(body.transform, player.transform);
        body.Renderer.enabled = false;
        StartCoroutine(ExitLesson());
        StartCoroutine(Shouts());
    }

    // Duraklatma menüsünden: evdeki öğretici de biter
    public void Skip()
    {
        skipped = true;
        GameState.Instance.GiveWeapon(GiftWeapon);
        GameState.Instance.SetGuideStep(HomeGuide.Done);
    }

    private void Update()
    {
        if (!Teaching) return;
        if (player.IsDashing) dashed = true;
        Follow();
        sinceLine += Time.deltaTime;
        if (line.Length > 0 && sinceLine >= RepeatTime) { sinceLine = 0f; talk.ShowBalloon(line); }
    }

    // ---- 1. dalgadan önce
    public IEnumerator Lesson()
    {
        Teaching = true;
        health.Invulnerable = true;
        Appear(FreeSpot(Kid, 3f));
        yield return Pause(0.8f);
        talk.ShowBalloon(TalkLine.K("Neredeyiz biz?", "Where are we?", TalkLine.Mood.Scared));
        yield return Pause(1.8f);

        // Ateş
        Say(Loc.T("Geliyorlar!\nSol tıkla ateş et!", "They're coming!\nLeft click to shoot!"));
        yield return Pause(0.6f);
        Spawn(RunnerType, 3);
        while (Going && !Clear) yield return null;

        // Orb: hepsi söndüyse yeni düşman gelir
        Say(Loc.T("Işıklarını düşürdüler.\nAl, sönmeden!", "They dropped their lights.\nGrab them before they fade!"));
        for (float t = 0f; Going && (t < 2.2f || Ammo == 0 || orbs.OnGround > 0 || !Clear); t += Time.deltaTime)
        {
            if (Ammo == 0 && orbs.OnGround == 0 && Clear) Spawn(RunnerType, 1);
            yield return null;
        }

        // Kırmızıya kırmızı
        if (Going) GameState.Instance.GiveWeapon(GiftWeapon);
        bool taught = false;
        matched = 0;
        while (Going && (matched < 2 || !Clear))
        {
            bool red = weapons.Weapon.colored;
            string want = red ? Loc.T("Kırmızı olana\nkırmızıyla vur!", "Hit the red ones\nwith red!")
                : Ammo > 0 ? Loc.T("Bunu al. Bende\nişe yaramadı. 2'ye bas.", "Take this. It never\nworked for me. Press 2.")
                : Loc.T("Işığın bitti.\nBiraz daha topla.", "You're out of light.\nGrab some more.");
            if (want != line && (matched < 2 || !taught)) Say(want);
            if (red) taught = true;
            if (matched < 2 && Clear && (red || (Ammo == 0 && orbs.OnGround == 0))) Spawn(RunnerType, 2);
            yield return null;
        }

        // Atılma
        dashed = false;
        Say(Loc.T("Kaç! Boşluğa bas!", "Move! Press Space!"));
        while (Going && !dashed)
        {
            if (Clear) Spawn(ShooterType, 1);
            yield return null;
        }
        line = "";
        while (Going && !Clear) yield return null;

        if (Going)
        {
            foreach (var said in new[] { TalkLine.K("Bitti mi?", "Is it over?"), TalkLine.P("...Hayır.", "...No.") })
            {
                talk.ShowBalloon(said);
                while (Going && talk.Typing) yield return null;
                yield return Pause(1.1f);
            }
        }
        line = "";
        talk.Hide();
        health.Invulnerable = false;
        Teaching = false;
        Vanish();
    }

    // ---- Kapı ilk kez açılınca: haber verir, kapının yanında bekler, kapanınca gider
    private IEnumerator ExitLesson()
    {
        while (ExitPortal.Current == null) yield return null;
        if (skipped || GameState.Instance.Data.guideStep >= HomeGuide.Done || RoundManager.Current.WavesCleared != 1) yield break;
        Vector2 spot = FreeSpot(ExitPortal.Current.transform.position, 1.9f);
        Appear(FreeSpot(Kid, 2f));
        talk.ShowBalloon(Loc.T("Kapı! Çıkarsan\nışıklar sende kalır.", "A way out! Leave now\nand you keep the lights."));
        while (ExitPortal.Current != null && !tracker.Ended)
        {
            if (talk.BalloonOpen) { Follow(); yield return null; continue; } // önce oyuncunun yanında söyler, sonra kapıya koşar
            if (body.WalkTo(spot)) body.Stand(talk.Mouth, true, ExitPortal.Current.transform.position.x < spot.x);
            yield return null;
        }
        if (tracker.Ended) yield break;
        talk.Hide();
        Vanish();
    }

    // ---- Tur boyunca televizyonun başından seslenir (docs/SENARYO.md): her söz ilk seferde, sonra seyrek
    private const int ToldShouts = 22; // kayıttaki ilk bit
    private const float ShoutGap = 25f, ShoutHold = 2.2f, ShoutAgain = 0.3f, CalmTime = 75f;
    private readonly bool[] shouted = new bool[10];
    private static int ShoutBit(int i) => i < 6 ? ToldShouts + i : 53 + i - 6;
    private float shoutWait;

    private static TalkLine Shouted(int i) => i switch
    {
        0 => TalkLine.P("Bu öbürlerine benzemiyor!", "This one's not like the others!", TalkLine.Mood.Scared),
        1 => TalkLine.P("Çekil oradan! Çekil!", "Get out of there! Go!", TalkLine.Mood.Scared),
        2 => TalkLine.P("...Nasıl yapıyorsun bunu?", "...How are you doing that?", TalkLine.Mood.Smile),
        3 => TalkLine.P("Kalıyor musun? Tamam. Tamam.", "You're staying? Okay. Okay.", TalkLine.Mood.Away),
        4 => TalkLine.P("Göremiyorum seni! Hâlâ orada mısın?", "I can't see you! Are you still there?", TalkLine.Mood.Scared),
        6 => TalkLine.P("Hepsi gitti!", "They're all gone!", TalkLine.Mood.Smile),
        7 => TalkLine.P("Kalkanın gitti, dikkat!", "Your shield's down, careful!", TalkLine.Mood.Scared),
        8 => TalkLine.P("Işıklar yerde kaldı!", "You're leaving the lights behind!"),
        9 => TalkLine.P("Bu sonuncusu. Sonra o geliyor.", "This is the last one. Then it's him.", TalkLine.Mood.Scared),
        _ => TalkLine.P("Buraya kimse gelmemişti.", "No one's ever made it this far.", TalkLine.Mood.Scared),
    };

    private void Shout(int i)
    {
        var state = GameState.Instance;
        bool first = !state.HasTold(ShoutBit(i));
        if (shoutWait > 0f || talk.BoxOpen || talk.BalloonOpen || shouted[i]) return;
        shouted[i] = true; // turda bir kez
        if (!first && Random.value > ShoutAgain) return;
        if (first) state.MarkTold(ShoutBit(i));
        shoutWait = ShoutGap;
        talk.ShowTip(Shouted(i), ShoutHold);
    }

    private IEnumerator Shouts()
    {
        var state = GameState.Instance;
        while (RoundManager.Current == null || RoundManager.Current.Round <= 0) yield return null;
        var rounds = RoundManager.Current;
        bool counts = state.Mission < 0 && !tracker.Arcade;
        int far = RoundManager.WaveOf(state.Data.bestRound);
        const int ManyKills = 8, ManyOrbs = 25;
        const float KillWindow = 0.5f, LeftTime = 5f;
        float calm = 0f, stayed = 0f, left = 0f, window = 0f;
        int alive = 0, shields = health.Shields;
        bool door = false;
        void Hurt() => calm = 0f;
        health.Hurt += Hurt;
        while (!tracker.Ended)
        {
            yield return null;
            shoutWait -= Time.deltaTime;
            if (door && ExitPortal.Current == null) stayed = 1.5f; // kapı kapandı, tur sürüyor
            door = ExitPortal.Current != null;
            if (body.Renderer.enabled) continue; // arenada yanındayken bağırmaz
            if (stayed > 0f && (stayed -= Time.deltaTime) <= 0f) Shout(3);
            bool broke = health.Shields < shields;
            shields = health.Shields;
            window += Time.deltaTime;
            int now = Enemy.Active.Count;
            bool many = alive - now >= ManyKills;
            if (many || window > KillWindow || now > alive) { alive = now; window = 0f; }
            left = orbs.OnGround > ManyOrbs ? left + Time.deltaTime : 0f;
            if (rounds.InBreak) continue;
            calm += Time.deltaTime;
            if (health.HealthRatio < 0.25f) Shout(1);
            else if (rounds.Special == SpecialRound.Blackout) Shout(4);
            else if (spawner.Guardian != null) Shout(0);
            else if (counts && far > 1 && rounds.Wave > far) Shout(5);
            else if (broke) Shout(7);
            else if (state.Mission >= 0 && !tracker.Arcade && rounds.WavesCleared == RoundManager.MissionWaves - 1) Shout(9);
            else if (many) Shout(6);
            else if (left > LeftTime) Shout(8);
            else if (calm > CalmTime) Shout(2);
        }
        health.Hurt -= Hurt;
    }

    // ---- Ortak
    private void Say(string text)
    {
        line = text;
        sinceLine = 0f;
        talk.ShowBalloon(text);
    }

    private IEnumerator Pause(float time)
    {
        for (float t = 0f; t < time && Going; t += Time.deltaTime) yield return null;
    }

    private void Spawn(int type, int count)
    {
        for (int i = 0; i < count; i++) spawner.SpawnLesson(type, EnemyColor.Red, SlowEnemy);
    }

    // Oyuncu uzaklaşırsa peşinden gelir, yanındaysa durur
    private void Follow()
    {
        float gap = Vector2.Distance(Kid, body.Position);
        if (!following && gap > FarDistance) following = true;
        else if (following && gap < NearDistance) { following = false; body.Stop(); }
        if (!following) { body.Stand(talk.Mouth); return; }
        if (body.WalkTo(goal)) goal = FreeSpot(Kid, 3f);
        else if (Vector2.Distance(goal, Kid) > NearDistance) goal = FreeSpot(Kid, 3f);
    }
    private Vector2 goal;

    // Verilen yerin sağında ya da solunda, arada duvar olmayan boş bir nokta
    private Vector2 FreeSpot(Vector2 at, float distance)
    {
        for (float d = distance; d > 0.9f; d -= 0.5f)
            foreach (var side in new[] { new Vector2(1f, 0.25f), new Vector2(-1f, 0.25f), Vector2.up, Vector2.down })
            {
                Vector2 p = at + side * d;
                if (Physics2D.OverlapCircle(p, 0.45f, wallMask) == null && Physics2D.Linecast(at, p, wallMask).collider == null) return p;
            }
        return at;
    }

    private void Appear(Vector2 at)
    {
        body.PlaceAt(0, at);
        goal = at;
        body.Renderer.enabled = true;
        body.Stand(0);
        CrtEffect.Glitch(0.25f);
        Sfx.Play(Sfx.Lib?.dash, 0.6f);
    }

    private void Vanish()
    {
        body.Stop();
        body.Renderer.enabled = false;
        CrtEffect.Glitch(0.25f);
        Sfx.Play(Sfx.Lib?.dash, 0.6f);
    }
}
