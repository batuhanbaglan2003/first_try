using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Çekirdek'in yeşil aşaması (GDD 11.2): platform kasedi. Asit yükselir, yalnız adalar güvenlidir.
// Adalar akıntıyla yana sürüklenir ve oyuncuyu taşır; kenarda erir, öbür yandan çıkar. Boss oyuncunun adasına zıplar, indiği ada batar.
// Kendiliğinden sersemlemez: çatlak adaya indirilirse ada kırılır, asite düşer ve uzun süre açık kalır.
// Oyuncunun adasında mantar şişer ve patlar (vurulursa söner): bir yerde beklenmez.
public partial class BossCore
{
    const int IslandCols = 4, IslandRows = 2;
    const float IslandGapX = 7.6f, IslandGapY = 8f, IslandRadius = 2.7f;
    const float FloodWarn = 2.6f, DrainTime = 0.8f, AcidTick = 0.5f, SinkDelay = 1f, SinkTime = 0.5f, RiseTime = 0.6f;
    const float LeapRise = 0.35f, LeapFollow = 0.75f, LeapLock = 0.5f, LandRadius = 2.6f, FallOpen = 4f, DrainOpen = 2f;
    const float Drift0 = 0.8f, DriftHalf = 1.25f, DriftWrap = IslandCols * IslandGapX / 2f, DriftFade = 1.8f; // akıntı (birim/sn), adanın sardığı kenar
    const float MushTime = 2.7f, MushRadius = 2.4f, MushHealth = 220f;
    const int Leaps = 6, LandRing = 8, SpitVolleys = 3, MushRing = 10;

    private sealed class Island
    {
        public SpriteRenderer art;
        public Vector2 at;
        public bool up, sinking; // up: üstünde durulur
        public float sunkAt, shown, shake; // shown: ne kadar çıktığı (0-1)
        public float Edge => Mathf.Clamp01((DriftWrap - Mathf.Abs(at.x)) / DriftFade); // akıntının ucunda erir
        public bool Solid => up && Edge > 0.3f;
        public SpriteRenderer cracks; // yalnız çatlak adada
        public bool mushroom;
    }

    private readonly List<Island> islands = new List<Island>();
    private SpriteRenderer acid;
    private float acidAlpha, acidGoal, acidTick;
    private bool flooded, fell;
    private float current; // akıntının hızı, işareti yönü

    private IEnumerator GreenRound()
    {
        CurrentAttack = "flood";
        yield return Flood();
        CurrentAttack = "leap";
        int leaps = Half ? Leaps + 1 : Leaps;
        for (int i = 0; i < leaps; i++)
        {
            yield return Leap();
            if (fell)
            {
                CurrentAttack = "fell";
                yield return Open(FallOpen);
                CurrentAttack = "leap";
                CrackIsland();
            }
            else yield return new WaitForSeconds(0.45f);
            var under = IslandAt(PlayerPos, IslandRadius + 0.2f);
            if (under != null && i < leaps - 1) StartCoroutine(Mushroom(under));
        }
        CurrentAttack = "drain";
        yield return Drain();
        yield return Open(DrainOpen);
        yield return Glide(Home);
        CurrentAttack = "spit";
        yield return Spit();
    }

    // ---------- Asit ve adalar ----------

    private IEnumerator Flood()
    {
        acid = MakePiece("CoreAcid", Cells("BossAcid", 64)[0], Color.clear, 0);
        acid.drawMode = SpriteDrawMode.Tiled;
        acid.size = arenaHalf * 2f;
        boardFx.Add(acid.gameObject);
        acidAlpha = 0f;
        acidGoal = 0.16f;
        islands.Clear();
        current = 0f;
        for (int x = 0; x < IslandCols; x++)
            for (int y = 0; y < IslandRows; y++)
            {
                var i = new Island();
                i.at = new Vector2((x - (IslandCols - 1) / 2f) * IslandGapX, (y - (IslandRows - 1) / 2f) * IslandGapY - 1f)
                    + new Vector2(Random.Range(-0.5f, 0.5f), Random.Range(-0.6f, 0.6f));
                i.art = MakePiece("CoreIsland", Cells("BossIsland", 96)[0], Color.clear, 1);
                i.art.transform.position = i.at;
                i.art.transform.rotation = Quaternion.Euler(0f, 0f, 90f * Random.Range(0, 4));
                boardFx.Add(i.art.gameObject);
                islands.Add(i);
                StartCoroutine(Rise(i));
            }
        AttackPose(FloodWarn);
        Sfx.Warn(0.6f);
        yield return new WaitForSeconds(FloodWarn);
        acidGoal = 0.6f;
        acidTick = 0.5f;
        flooded = true;
        current = (Half ? DriftHalf : Drift0) * (Random.value < 0.5f ? 1f : -1f);
        CrackIsland();
        CameraShake.Shake(0.12f, 0.4f);
    }

    private IEnumerator Drain()
    {
        flooded = false;
        Flow = Vector2.zero;
        acidGoal = 0f;
        foreach (var i in islands) if (i.up && !i.sinking) StartCoroutine(Sink(i, 0f));
        yield return new WaitForSeconds(DrainTime);
        if (acid != null) RemoveFx(acid.gameObject);
        acid = null;
        foreach (var i in islands) RemoveFx(i.art.gameObject);
        islands.Clear();
    }

    // Nesneleri ClearLines siler
    private void StopAcid()
    {
        flooded = fell = false;
        acid = null;
        islands.Clear();
    }

    private void UpdateAcid()
    {
        if (acid == null) return;
        acidAlpha = Mathf.MoveTowards(acidAlpha, acidGoal, Time.deltaTime * (acidGoal > 0.2f ? 1.6f : acidGoal > 0f ? 0.1f : 0.9f));
        acid.sprite = Cells("BossAcid", 64)[Mathf.FloorToInt(Time.time * 4f) % 4];
        acid.color = Fade(ColorType.ToColor(), acidAlpha);
        foreach (var i in islands) Place(i);
        Flow = flooded && IslandAt(PlayerPos, IslandRadius + 0.2f) != null ? Vector2.right * current : Vector2.zero;
        acidTick -= Time.deltaTime;
        if (!flooded || acidTick > 0f || IslandAt(PlayerPos, IslandRadius + 0.2f) != null) return;
        acidTick = AcidTick;
        HurtPlayer(PlayerHealth.AcidHp, PlayerPos + Vector2.down);
    }

    private Island IslandAt(Vector2 p, float within)
    {
        Island best = null;
        foreach (var i in islands)
        {
            float d = Vector2.Distance(p, i.at);
            if (i.Solid && d < within) { within = d; best = i; }
        }
        return best;
    }

    private static bool Beside(Island a, Island b) => a != b && Vector2.Distance(a.at, b.at) < 9.8f;

    // Akıntı taşır, uçta öbür yana geçer
    private void Place(Island i)
    {
        if (i.art == null) return;
        if (flooded)
        {
            i.at.x += current * Time.deltaTime;
            if (Mathf.Abs(i.at.x) > DriftWrap) i.at.x -= Mathf.Sign(i.at.x) * DriftWrap * 2f;
        }
        float k = i.shown * i.Edge;
        i.art.transform.position = i.at + Vector2.right * i.shake;
        i.art.color = new Color(0.62f, 0.68f, 0.62f, k);
        i.art.transform.localScale = Vector3.one * Mathf.Lerp(0.75f, 1f, k);
        if (i.cracks != null) i.cracks.color = new Color(1f, 1f, 1f, k * (0.8f + 0.2f * Mathf.Sin(Time.time * 5f)));
    }

    // ---------- Çatlak ada ----------

    // Oyuncudan uzakta, akıntının daha uzun süre taşıyacağı bir ada
    private void CrackIsland()
    {
        Island best = null;
        float score = float.MinValue;
        var mine = IslandAt(PlayerPos, 4f);
        foreach (var i in islands)
        {
            if (i == mine || !i.Solid || i.sinking || i.cracks != null) continue;
            float s = -i.at.x * Mathf.Sign(current) + Random.Range(0f, 4f);
            if (s > score) { score = s; best = i; }
        }
        if (best == null) return;
        best.cracks = MakePiece("CoreIslandCrack", Cells("CoreCrack", 96)[0], Color.clear, 2);
        best.cracks.transform.SetParent(best.art.transform, false);
        ArenaFx.Instance?.Ring(best.at, new Color(1f, 0.8f, 0.35f), 1f, 6f, 0.4f);
    }

    // Boss üstüne indi: ada dağılır, boss asite gömülür
    private void Shatter(Island i)
    {
        fell = true;
        i.up = i.sinking = false;
        i.shown = 0f;
        i.sunkAt = Time.time;
        Destroy(i.cracks.gameObject);
        i.cracks = null;
        Color c = ColorType.ToColor();
        var fx = ArenaFx.Instance;
        if (fx != null)
        {
            for (int k = 0; k < 12; k++) fx.Chunk(i.at, Rotate(Vector2.right * Random.Range(4f, 9f), k * 30f), new Color(0.42f, 0.44f, 0.4f), Random.Range(0.25f, 0.5f), 0.6f);
            fx.Sparks(i.at, 18, c, 8f, 0.5f, 0.2f);
            fx.Ring(i.at, c, 1.5f, 10f, 0.5f);
        }
        Teleport(body.position + Vector2.down * 0.9f);
        CameraShake.Shake(0.4f, 0.4f);
        Sfx.Play(Sfx.Lib?.explosion, 0.8f);
    }

    // ---------- Mantar ----------

    // Adayla birlikte sürüklenir, şişer, adanın üstünü patlatır ve mermi halkası saçar
    private IEnumerator Mushroom(Island i)
    {
        if (i.mushroom || i.sinking) yield break;
        i.mushroom = true;
        Color c = ColorType.ToColor();
        var art = MakePiece("CoreMushroom", Cells("CoreMushroom", 48)[0], Color.white, 4);
        boardFx.Add(art.gameObject);
        var ring = Marker(true, c, MushRadius);
        var body = CoreTarget.On(art, gameObject.layer, 0.9f, MushHealth);
        Vector2 off = Random.insideUnitCircle * 0.8f;
        bool burst = true;
        for (float t = 0f; t < MushTime; t += Time.deltaTime)
        {
            if (art == null) yield break;
            if (body.Down || !i.up || i.art == null || i.Edge <= 0.3f) { burst = false; break; }
            float k = t / MushTime;
            art.sprite = Cells("CoreMushroom", 48)[Mathf.Min(2, Mathf.FloorToInt(k * 3f))];
            float puff = 1f + 0.08f * Mathf.Sin(t * Mathf.Lerp(6f, 28f, k));
            art.transform.localScale = new Vector3(puff, 2f - puff, 1f);
            art.transform.position = i.at + off + Vector2.up * 0.6f;
            ring.transform.position = i.at + off;
            ring.color = Fade(Color.Lerp(c, Color.white, k), 0.25f + 0.65f * k);
            yield return null;
        }
        i.mushroom = false;
        Vector2 at = i.at + off;
        Drop(art);
        Drop(ring);
        if (!burst)
        {
            ArenaFx.Instance?.Sparks(at, 8, c, 4f, 0.3f, 0.14f);
            yield break;
        }
        Impact(at, MushRadius, c);
        float a = Random.Range(0f, 360f);
        for (int k = 0; k < MushRing; k++) ShootFrom(at, a + k * 360f / MushRing, 4.5f);
    }

    private IEnumerator Rise(Island i)
    {
        i.sinking = false;
        i.up = true;
        for (float t = 0f; t < RiseTime; t += Time.deltaTime)
        {
            i.shown = t / RiseTime;
            yield return null;
        }
        i.shown = 1f;
    }

    // Ada titrer, sonra batar. Komşusu kalmadıysa en önce batan komşu geri çıkar: kaçacak yer hep olsun
    private IEnumerator Sink(Island i, float delay)
    {
        i.sinking = true;
        if (delay > 0f && !islands.Exists(o => Beside(i, o) && o.Solid && !o.sinking))
        {
            Island back = null;
            foreach (var o in islands)
                if (Beside(i, o) && !o.up && (back == null || o.sunkAt < back.sunkAt)) back = o;
            if (back != null) StartCoroutine(Rise(back));
        }
        for (float t = 0f; t < delay; t += Time.deltaTime)
        {
            if (i.art == null) yield break; // asit çekildi, adalar silindi
            i.shake = Mathf.Sin(t * 50f) * 0.1f;
            yield return null;
        }
        i.shake = 0f;
        for (float t = 0f; t < SinkTime; t += Time.deltaTime)
        {
            i.shown = 1f - t / SinkTime;
            if (t > SinkTime * 0.6f) i.up = false;
            yield return null;
        }
        i.up = i.sinking = false;
        i.sunkAt = Time.time;
        i.shown = 0f;
    }

    // ---------- Zıplama ----------

    private IEnumerator Leap()
    {
        Color c = ColorType.ToColor();
        moveVelocity = Vector2.zero;
        Airborne = true;
        fell = false;
        Sfx.Play(Sfx.Lib?.dash, 0.6f);
        for (float t = 0f; t < LeapRise; t += Time.deltaTime)
        {
            float k = t / LeapRise;
            Teleport(body.position + Vector2.up * 14f * Time.deltaTime);
            sprite.color = Fade(c, 1f - k);
            yield return null;
        }
        sprite.color = Fade(c, 0f);

        var shadow = Marker(false, Color.black, 1f);
        var ring = Marker(true, c, 1f);
        float follow = Half ? LeapFollow * 0.75f : LeapFollow, total = follow + LeapLock;
        Vector2 spot = PlayerPos;
        for (float t = 0f; t < total; t += Time.deltaTime)
        {
            if (t < follow)
            {
                spot.x = Mathf.Clamp(PlayerPos.x, -arenaHalf.x + 2.6f, arenaHalf.x - 2.6f);
                spot.y = Mathf.Clamp(PlayerPos.y, -arenaHalf.y + 2f, arenaHalf.y - 5f);
            }
            float r = Mathf.Lerp(0.6f, LandRadius, t / total);
            shadow.transform.position = ring.transform.position = spot;
            shadow.transform.localScale = ring.transform.localScale = Vector3.one * r * 2f;
            shadow.color = new Color(0f, 0f, 0f, 0.5f);
            ring.color = Fade(Color.Lerp(c, Color.white, 0.8f), t > follow && Mathf.FloorToInt(t * 14f) % 2 == 0 ? 1f : 0.75f);
            // Son anda yukarıdan iner
            float fall = Mathf.InverseLerp(total - 0.14f, total, t);
            Teleport(spot + Vector2.up * (1.8f + 9f * (1f - fall)));
            sprite.color = Fade(c, fall);
            yield return null;
        }
        Drop(shadow);
        Drop(ring);
        Teleport(spot + Vector2.up * 1.8f); // sarkan kabloları yere değer
        sprite.color = c;
        Impact(spot, LandRadius, c, PlayerHealth.BossContactHp);
        CameraShake.Shake(0.25f, 0.3f);
        Airborne = false;
        float a = Random.Range(0f, 360f);
        int n = Half ? LandRing + 4 : LandRing;
        for (int k = 0; k < n; k++) ShootFrom(spot, a + k * 360f / n, 4.5f);
        var island = IslandAt(spot, 3.4f);
        if (island == null || island.sinking) yield break;
        if (island.cracks != null) Shatter(island);
        else StartCoroutine(Sink(island, SinkDelay));
    }

    private void Teleport(Vector2 p)
    {
        body.position = p;
        transform.position = p;
    }

    // ---------- Tükürük ----------
    // Asit çekiliyken: gittiğin yere ve yanlarına asit havuzu, ardından beşli yelpaze
    private IEnumerator Spit()
    {
        Color c = ColorType.ToColor();
        for (int i = 0; i < SpitVolleys; i++)
        {
            yield return Warn(0.45f);
            Vector2 aim = Predict(0.6f);
            Vector2 side = Vector2.Perpendicular((aim - body.position).normalized) * 3.4f;
            foreach (var p in new[] { aim, aim + side, aim - side })
                if (Mathf.Abs(p.x) < arenaHalf.x - 1f && Mathf.Abs(p.y) < arenaHalf.y - 1f)
                    ArenaFx.Instance?.AcidPool(p, PoolRadius, PoolDelay, 3.5f, c, playerHealth);
            float mid = AngleToPlayer;
            for (int k = -2; k <= 2; k++) Shoot(mid + k * 13f, 6f);
            yield return new WaitForSeconds(0.55f);
        }
        yield return new WaitForSeconds(0.8f);
    }
}
