using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Yeşil renk boss'u: Mantar canavarı (GDD 11.4, boss yenileme). Eski bir platform oyununun virüsle bozulmuş mantar canavarı.
// Zıplama (havadayken vurulamaz; gölgesi oyuncuyu izler, son 0,5 sn kilitlenir, iner ve çevresine asit havuzları saçar),
// spor topları (yavaş süzülür, patlayınca küçük havuz), sarmaşık duvarı (arenayı bölen, dokunana hasar veren şerit).
// Öfke: zıplama üç kez art arda, her inişte havuz.
public class BossShroom : FinalBoss
{
    const float JumpRise = 0.35f, JumpShadow = 1.2f, JumpLock = 0.5f, LandRadius = 2f;
    const int LandPools = 4;
    const int SporeBalls = 5;
    const float SporeSpeed = 3f, SporeFuse = 2f, SporePool = 1f, SporePoolTime = 3f;
    const float VineWarn = 0.8f, VineLife = 4f, VineLength = 9f, VineWidth = 0.5f, VineTick = 0.5f;

    private readonly List<GameObject> marks = new List<GameObject>();

    public override string DisplayName => Loc.T("MANTAR", "THE SHROOM");

    protected override IEnumerator SoloCycle(int cycle)
    {
        int pick = cycle % 3;                // zıplama, spor, sarmaşık sırayla
        if (pick == lastAttack) pick = (pick + 1) % 3;
        lastAttack = pick;
        switch (pick)
        {
            case 0:
                CurrentAttack = "jump";
                int jumps = Rage ? 3 : 1;
                for (int i = 0; i < jumps; i++) yield return Jump(i > 0);
                break;
            case 1: CurrentAttack = "spores"; yield return Spores(); break;
            default: CurrentAttack = "vines"; yield return Vines(); break;
        }
        yield return Hover(1.4f * Pace, 1.6f, 4f, 0.5f);
    }

    // ----- Zıplama -----
    private IEnumerator Jump(bool quick)
    {
        Color c = ColorType.ToColor();
        PoseAs("crouch", quick ? 0.15f : 0.45f);
        if (!quick) yield return Warn(0.3f);
        moveVelocity = Vector2.zero;
        PoseAs("air", 10f);

        // Kalkış: büyür ve solar; havadayken vurulamaz
        Airborne = true;
        for (float t = 0f; t < JumpRise; t += Time.deltaTime)
        {
            float k = t / JumpRise;
            transform.localScale = BaseSize * (1f + 0.6f * k);
            Color sc = c; sc.a = 1f - k;
            sprite.color = sc;
            yield return null;
        }
        sprite.color = new Color(c.r, c.g, c.b, 0f);

        // Gölge oyuncuyu izler, büyür; son 0,5 sn kilitlenir
        var fx = ArenaFx.Instance;
        var shadow = fx != null ? fx.MakeMarker(false, new Color(0f, 0f, 0f, 0.45f), 0.4f, 2) : null;
        var edge = fx != null ? fx.MakeMarker(true, c, 0.4f, 2) : null;
        if (shadow != null) marks.Add(shadow.gameObject);
        if (edge != null) marks.Add(edge.gameObject);
        float follow = quick ? JumpShadow * 0.7f : JumpShadow;
        Vector2 spot = Clamp(PlayerPos);
        for (float t = 0f; t < follow; t += Time.deltaTime)
        {
            if (t < follow - JumpLock) spot = Clamp(Vector2.MoveTowards(spot, PlayerPos, 9f * Time.deltaTime));
            float r = Mathf.Lerp(0.4f, LandRadius, t / follow);
            if (shadow != null) { shadow.transform.position = spot; shadow.transform.localScale = Vector3.one * r * 2f; }
            if (edge != null)
            {
                edge.transform.position = spot;
                edge.transform.localScale = Vector3.one * r * 2f;
                bool locked = t >= follow - JumpLock;
                edge.color = new Color(c.r, c.g, c.b, locked && Mathf.FloorToInt(t * 16f) % 2 == 0 ? 1f : 0.5f);
            }
            yield return null;
        }
        ClearMarks();

        // İniş
        body.position = spot;
        transform.position = spot;
        transform.localScale = BaseSize;
        sprite.color = c;
        Airborne = false;
        PoseAs("land", 0.45f);
        CameraShake.Shake(0.3f, 0.4f);
        Sfx.Play(Sfx.Lib?.explosion, 0.7f);
        fx?.Explosion(spot, LandRadius, c, 0f);
        if (playerHealth != null && Vector2.Distance(PlayerPos, spot) < LandRadius + 0.3f)
            playerHealth.TakeHit(PlayerHealth.BossContactHp, PlayerPos - spot);
        float off = Random.Range(0f, 360f);
        for (int k = 0; k < LandPools; k++)
        {
            Vector2 p = Clamp(spot + (Vector2)(Quaternion.Euler(0f, 0f, off + k * 90f) * Vector2.right) * 3.2f);
            fx?.AcidPool(p, PoolRadius, PoolDelay, PoolTime, c, playerHealth);
        }
        yield return new WaitForSeconds(quick ? 0.2f : 0.5f * Pace);
    }

    // ----- Spor topları -----
    // 5 top oyuncunun çevresindeki noktalara yavaşça süzülür; 2 sn sonra ya da oyuncuya 1 birim yaklaşınca patlar, küçük havuz bırakır
    private IEnumerator Spores()
    {
        PoseAs("spit", 1.1f);
        yield return Warn(0.45f);
        Color c = ColorType.ToColor();
        float off = Random.Range(0f, 360f);
        for (int i = 0; i < SporeBalls; i++)
        {
            Vector2 aim = i == 0 ? Predict(1.2f) : PlayerPos + (Vector2)(Quaternion.Euler(0f, 0f, off + i * 90f) * Vector2.right) * 3f;
            StartCoroutine(SporeBall(Clamp(aim), c));
        }
        Sfx.Play(Sfx.Lib?.dashWarning, 0.5f);
        yield return new WaitForSeconds(0.6f);
    }

    private IEnumerator SporeBall(Vector2 aim, Color c)
    {
        var fx = ArenaFx.Instance;
        if (fx == null) yield break;
        var ball = fx.MakeMarker(false, Color.Lerp(c, Color.white, 0.3f), 0.35f, 6);
        marks.Add(ball.gameObject);
        Vector2 pos = body.position;
        for (float t = 0f; t < SporeFuse; t += Time.deltaTime)
        {
            if (ball == null) yield break;
            pos = Vector2.MoveTowards(pos, aim, SporeSpeed * Time.deltaTime);
            ball.transform.position = pos;
            ball.transform.localScale = Vector3.one * (0.7f + 0.15f * Mathf.Sin(t * 12f));
            if (Vector2.Distance(pos, PlayerPos) < 1f) break;
            yield return null;
        }
        if (ball != null) { marks.Remove(ball.gameObject); Destroy(ball.gameObject); }
        fx.Explosion(pos, 0.8f, c, 0f);
        fx.AcidPool(pos, SporePool, 0.1f, SporePoolTime, c, playerHealth);
    }

    // ----- Sarmaşık duvarı -----
    // İki şerit: biri oyuncunun 3 birim önünde gidişine dik, biri oyuncuyla boss arasında. Önce yanıp söner, sonra 4 sn kalır.
    private IEnumerator Vines()
    {
        PoseAs("roots", 1.5f);
        yield return Warn(0.4f);
        Vector2 fwd = PlayerVel.sqrMagnitude > 1f ? PlayerVel.normalized : -ToPlayer.normalized;
        Vector2 a = PlayerPos + fwd * 3f;
        Vector2 mid = (PlayerPos + body.position) / 2f;
        Vector2 toBoss = ToPlayer.normalized;
        var segs = new[]
        {
            (Clamp(a - Vector2.Perpendicular(fwd) * VineLength / 2f), Clamp(a + Vector2.Perpendicular(fwd) * VineLength / 2f)),
            (Clamp(mid - Vector2.Perpendicular(toBoss) * VineLength / 2f), Clamp(mid + Vector2.Perpendicular(toBoss) * VineLength / 2f)),
        };
        StartCoroutine(Vine(segs[0].Item1, segs[0].Item2));
        StartCoroutine(Vine(segs[1].Item1, segs[1].Item2));
        yield return new WaitForSeconds(VineWarn + 0.3f);
    }

    private IEnumerator Vine(Vector2 from, Vector2 to)
    {
        Color c = ColorType.ToColor();
        var line = AddLine(c, 0.08f);
        if (line == null) yield break;
        for (float t = 0f; t < VineWarn; t += Time.deltaTime)
        {
            ArenaFx.PlaceLine(line, from, to, 0.08f);
            Color lc = c; lc.a = Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.85f : 0.3f;
            line.color = lc;
            yield return null;
        }
        float tick = 0f;
        for (float t = 0f; t < VineLife; t += Time.deltaTime)
        {
            float fade = Mathf.Clamp01((VineLife - t) / 0.4f);
            float w = VineWidth * (1f + 0.1f * Mathf.Sin(t * 9f));
            ArenaFx.PlaceLine(line, from, to, w);
            line.color = new Color(c.r * 0.8f, c.g * 0.8f, c.b * 0.8f, 0.85f * fade);
            tick -= Time.deltaTime;
            if (tick <= 0f && playerHealth != null && DistanceToSegment(PlayerPos, from, to) < VineWidth / 2f + 0.3f)
            {
                tick = VineTick;
                playerHealth.TakeHit(PlayerHealth.AcidHp, PlayerPos - (from + to) / 2f);
            }
            yield return null;
        }
        RemoveLine(line);
    }

    private Vector2 Clamp(Vector2 p)
    {
        p.x = Mathf.Clamp(p.x, -arenaHalf.x + BodyRadius + 0.2f, arenaHalf.x - BodyRadius - 0.2f);
        p.y = Mathf.Clamp(p.y, -arenaHalf.y + BodyRadius + 0.2f, arenaHalf.y - BodyRadius - 0.2f);
        return p;
    }

    private void ClearMarks()
    {
        foreach (var m in marks) if (m != null) Destroy(m);
        marks.Clear();
    }

    protected override void OnHalt()
    {
        ClearMarks();
        transform.localScale = BaseSize;
        sprite.color = ColorType.ToColor();
    }
}
