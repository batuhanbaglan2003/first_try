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
    private const int LentWeapon = 1;                  // Üçlü Atış: sandıktaki ilk kırmızı silah
    private const float SlowEnemy = 0.6f, RepeatTime = 9f, FarDistance = 7f, NearDistance = 4f;

    public static ArenaGuide Current { get; private set; }

    // Alıştırma gerekiyor mu: öğretici TV adımını geçmemiş ve hiç raund oynanmamış
    public bool Wanted { get; private set; }
    public bool Teaching { get; private set; }

    private PlayerHealth health;
    private PlayerLoadout loadout;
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
        loadout = player.GetComponent<PlayerLoadout>();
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
    }

    // Duraklatma menüsünden: evdeki öğretici de biter
    public void Skip()
    {
        skipped = true;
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

        // Ateş
        Say(Loc.T("Sol tıkla, ateş et.", "Left click to shoot."));
        yield return Pause(0.6f);
        Spawn(RunnerType, 3);
        while (Going && !Clear) yield return null;

        // Orb: hepsi söndüyse yeni düşman gelir
        Say(Loc.T("Orb'ları topla.\nHepsi lazım.", "Grab the orbs.\nWe need them all."));
        for (float t = 0f; Going && (t < 2.2f || Ammo == 0 || orbs.OnGround > 0 || !Clear); t += Time.deltaTime)
        {
            if (Ammo == 0 && orbs.OnGround == 0 && Clear) Spawn(RunnerType, 1);
            yield return null;
        }

        // Kırmızıya kırmızı
        if (Going) loadout.Lend(LentWeapon);
        bool taught = false;
        matched = 0;
        while (Going && (matched < 2 || !Clear))
        {
            bool red = weapons.Weapon.colored;
            string want = red ? Loc.T("Kırmızıya kırmızı.\nDaha çok acır.", "Red on red.\nHurts more.")
                : Ammo > 0 ? Loc.T("Kırmızı silah sende.\n2'ye bas.", "You've got a red gun.\nPress 2.")
                : Loc.T("Mermi orb'dan.\nBiraz daha topla.", "Orbs are ammo.\nGrab some more.");
            if (want != line && (matched < 2 || !taught)) Say(want);
            if (red) taught = true;
            if (matched < 2 && Clear && (red || (Ammo == 0 && orbs.OnGround == 0))) Spawn(RunnerType, 2);
            yield return null;
        }

        // Atılma
        dashed = false;
        Say(Loc.T("Sıkışırsan Boşluk: atıl.\nBen zıplardım.", "In trouble? Space to dash.\nI'd have jumped."));
        while (Going && !dashed)
        {
            if (Clear) Spawn(ShooterType, 1);
            yield return null;
        }
        line = "";
        while (Going && !Clear) yield return null;

        loadout.Lend(0);
        if (Going)
        {
            Say(Loc.T("Isındın.\nŞimdi gerçeği.", "You're warm.\nNow the real thing."));
            line = "";
            while (Going && talk.BalloonOpen) yield return null;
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
        talk.ShowBalloon(Loc.T("Kapı kapanmadan çık!\nOrb'lar sende kalsın.", "Out before it closes!\nKeep your orbs."));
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
