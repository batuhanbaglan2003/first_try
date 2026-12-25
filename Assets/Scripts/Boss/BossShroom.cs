using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Yeşil renk boss'u: Mantar canavarı (GDD 11.4, boss yenileme). Eski bir platform oyununun virüsle bozulmuş mantar canavarı.
// Zıplama (havadayken vurulamaz; gölgesi oyuncuyu izler, son 0,5 sn kilitlenir, iner ve çevresine asit havuzları saçar),
// spor topları (yavaş süzülür, patlayınca küçük havuz), sarmaşık duvarı (arenayı bölen, dokunana hasar veren şerit).
// Öfke: zıplama üç kez art arda, her inişte havuz.
public class BossShroom : FinalBoss
{
    // 0.68: zıplama sıkılaşması (JumpShadow 1.2→1.1, LandRadius 2→2.3, gölge hızı 9→11.5; inişte 10'lu / öfke 12'li yavaş spor halkası)
    const float JumpRise = 0.35f, JumpShadow = 1.1f, JumpLock = 0.5f, LandRadius = 2.3f, JumpShadowSpeed = 11.5f;
    const int LandPools = 4, JumpRing = 10, JumpRingRage = 12;
    const float JumpRingSpeed = 4.5f;
    // 0.68: spor topları artışı (SporeBalls 5→7, öfkede 9; SporeSpeed 3→4; SporeFuse 2→1.6)
    const int SporeBalls = 7, SporeBallsRage = 9;
    const float SporeSpeed = 4f, SporeFuse = 1.6f, SporePool = 1f, SporePoolTime = 3f;
    // 0.68: sarmaşık duvarı güçlendirme (VineWarn 0.8→0.7, VineLife 4→5)
    const float VineWarn = 0.7f, VineLife = 5f, VineLength = 9f, VineWidth = 0.5f, VineTick = 0.5f;
    const float AcidSpawnFrameTime = 0.085f, AcidIdleFrameTime = 0.18f;
    const float SporeIdleFrameTime = 0.12f, SporePopFrameTime = 0.07f;
    const float VineWarnFrameTime = 0.11f, VineIdleFrameTime = 0.18f;

    [SerializeField] private Sprite[] acidPoolSpawnFrames; // FxAcidPool (48x48, spawn: 3 kare, 85 ms)
    [SerializeField] private Sprite[] acidPoolIdleFrames;  // FxAcidPool (48x48, idle: 2 kare, 180 ms)
    [SerializeField] private Sprite[] sporeBallIdleFrames; // FxSporeBall (16x16, idle: 2 kare, 120 ms)
    [SerializeField] private Sprite[] sporeBallPopFrames;  // FxSporeBall (16x16, pop: 3 kare, 70 ms)
    [SerializeField] private Sprite[] vineWallWarnFrames;  // FxVineWall (16x16, warn: 2 kare, 110 ms)
    [SerializeField] private Sprite[] vineWallIdleFrames;  // FxVineWall (16x16, idle: 2 kare, 180 ms)

    private readonly List<GameObject> marks = new List<GameObject>();
    private readonly List<GameObject> activeFx = new List<GameObject>();

    public override string DisplayName => Loc.T("MANTAR", "THE SHROOM");
    protected override BulletArt Shot => BulletArt.Spore;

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
        // 0.68: tempo artışı (Hover 1.4f*Pace, 1.6, 4f → 0.8f*Pace, 2.1, 4.5f)
        yield return Hover(0.8f * Pace, 2.1f, 4.5f, 0.5f);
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
            // 0.68: gölge takip hızı 9 → 11.5 (oyuncuyu daha sıkı izler)
            if (t < follow - JumpLock) spot = Clamp(Vector2.MoveTowards(spot, PlayerPos, JumpShadowSpeed * Time.deltaTime));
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
            SpawnAcidPool(p, PoolRadius, PoolDelay, PoolTime, c);
        }
        // 0.68: inişte asit havuzlarına ek 10'lu (öfkede 12'li) yavaş spor halkası
        int ringCount = Rage ? JumpRingRage : JumpRing;
        for (int k = 0; k < ringCount; k++)
            Shoot(off + k * 360f / ringCount, JumpRingSpeed);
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
        // 0.68: spor topu sayısı 5 → 7 (öfkede 9), çevre topları eşit açıyla dağılır
        int count = Rage ? SporeBallsRage : SporeBalls;
        for (int i = 0; i < count; i++)
        {
            Vector2 aim = i == 0 ? Predict(1.2f) : PlayerPos + (Vector2)(Quaternion.Euler(0f, 0f, off + (i - 1) * 360f / (count - 1)) * Vector2.right) * 3f;
            StartCoroutine(SporeBall(Clamp(aim), c));
        }
        Sfx.Play(Sfx.Lib?.dashWarning, 0.5f);
        yield return new WaitForSeconds(0.6f);
    }

    private IEnumerator SporeBall(Vector2 aim, Color c)
    {
        var fx = ArenaFx.Instance;
        if (fx == null) yield break;
        bool hasIdle = sporeBallIdleFrames != null && sporeBallIdleFrames.Length > 0;
        bool hasPop = sporeBallPopFrames != null && sporeBallPopFrames.Length > 0;
        Color ballColor = Color.Lerp(c, Color.white, 0.3f);
        SpriteRenderer ball;
        if (hasIdle)
        {
            var go = new GameObject("FxSporeBall");
            ball = go.AddComponent<SpriteRenderer>();
            ball.sortingOrder = 6;
            if (sprite != null && sprite.sharedMaterial != null) ball.sharedMaterial = sprite.sharedMaterial;
            ball.color = ballColor;
            if (sporeBallIdleFrames[0] != null) ball.sprite = sporeBallIdleFrames[0];
        }
        else ball = fx.MakeMarker(false, ballColor, 0.35f, 6);
        activeFx.Add(ball.gameObject);
        Vector2 pos = body.position;
        for (float t = 0f; t < SporeFuse; t += Time.deltaTime)
        {
            if (ball == null) yield break;
            pos = Vector2.MoveTowards(pos, aim, SporeSpeed * Time.deltaTime);
            ball.transform.position = pos;
            if (hasIdle)
            {
                // 16x16 (16 PPU = 1 birim), topun kendisi 0,7 birim
                ball.transform.localScale = Vector3.one * (1f + 0.15f * Mathf.Sin(t * 12f));
                int fi = Mathf.FloorToInt(t / SporeIdleFrameTime) % sporeBallIdleFrames.Length;
                if (sporeBallIdleFrames[fi] != null) ball.sprite = sporeBallIdleFrames[fi];
            }
            else ball.transform.localScale = Vector3.one * (0.7f + 0.15f * Mathf.Sin(t * 12f));
            if (Vector2.Distance(pos, PlayerPos) < 1f) break;
            yield return null;
        }
        SpawnAcidPool(pos, SporePool, 0.1f, SporePoolTime, c);
        // 0.68: öfkede patlayan topun 1.5 birim yanında 2 küçük havuz daha bırakır
        if (Rage)
        {
            float sideAng = Random.Range(0f, 360f) * Mathf.Deg2Rad;
            Vector2 sideDir = new Vector2(Mathf.Cos(sideAng), Mathf.Sin(sideAng));
            SpawnAcidPool(Clamp(pos + sideDir * 1.5f), SporePool * 0.75f, 0.1f, SporePoolTime, c);
            SpawnAcidPool(Clamp(pos - sideDir * 1.5f), SporePool * 0.75f, 0.1f, SporePoolTime, c);
        }
        if (hasPop && ball != null)
        {
            Sfx.Play(Sfx.Lib?.explosion, 0.6f);
            ball.transform.position = pos;
            ball.transform.localScale = Vector3.one * 1.25f;
            ball.color = c;
            for (int i = 0; i < sporeBallPopFrames.Length; i++)
            {
                if (ball == null) yield break;
                if (sporeBallPopFrames[i] != null) ball.sprite = sporeBallPopFrames[i];
                yield return new WaitForSeconds(SporePopFrameTime);
            }
            if (ball != null) { activeFx.Remove(ball.gameObject); Destroy(ball.gameObject); }
        }
        else
        {
            if (ball != null) { activeFx.Remove(ball.gameObject); Destroy(ball.gameObject); }
            fx.Explosion(pos, 0.8f, c, 0f);
        }
    }

    private void SpawnAcidPool(Vector2 position, float radius, float delay, float duration, Color color)
    {
        bool hasPoolArt = (acidPoolSpawnFrames != null && acidPoolSpawnFrames.Length > 0)
            || (acidPoolIdleFrames != null && acidPoolIdleFrames.Length > 0);
        if (hasPoolArt) StartCoroutine(AcidPoolFxRoutine(position, radius, delay, duration, color));
        else ArenaFx.Instance?.AcidPool(position, radius, delay, duration, color, playerHealth);
    }

    // 32x32 (16 PPU = 2 birim) asit havuzu: uyarı halkası, sonra spawn ve idle kareleri
    private IEnumerator AcidPoolFxRoutine(Vector2 position, float radius, float delay, float duration, Color color)
    {
        var fx = ArenaFx.Instance;
        var ring = fx != null ? fx.MakeMarker(true, color, radius, 1) : null;
        if (ring != null) { ring.transform.position = position; activeFx.Add(ring.gameObject); }

        var go = new GameObject("FxAcidPool");
        go.transform.position = position;
        go.transform.localScale = Vector3.one * (radius * 2f / 3f); // çizim 48x48 = 3 birim çap
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sortingOrder = 1;
        if (sprite != null && sprite.sharedMaterial != null) sr.sharedMaterial = sprite.sharedMaterial;
        activeFx.Add(go);

        bool hasSpawn = acidPoolSpawnFrames != null && acidPoolSpawnFrames.Length > 0;
        bool hasIdle = acidPoolIdleFrames != null && acidPoolIdleFrames.Length > 0;
        Sprite first = hasSpawn ? acidPoolSpawnFrames[0] : acidPoolIdleFrames[0];
        if (first != null) sr.sprite = first;

        for (float t = 0f; t < delay; t += Time.deltaTime)
        {
            if (go == null) yield break;
            sr.color = new Color(color.r, color.g, color.b, 0.12f);
            if (ring != null) ring.color = new Color(color.r, color.g, color.b, Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.9f : 0.3f);
            yield return null;
        }
        if (ring != null) { activeFx.Remove(ring.gameObject); Destroy(ring.gameObject); }

        float spawnDur = hasSpawn ? acidPoolSpawnFrames.Length * AcidSpawnFrameTime : 0f;
        float tick = 0f;
        for (float t = 0f; t < duration; t += Time.deltaTime)
        {
            if (go == null) yield break;
            float fade = Mathf.Clamp01((duration - t) / 0.5f);
            if (hasSpawn && t < spawnDur)
            {
                int fi = Mathf.Min(acidPoolSpawnFrames.Length - 1, Mathf.FloorToInt(t / AcidSpawnFrameTime));
                if (acidPoolSpawnFrames[fi] != null) sr.sprite = acidPoolSpawnFrames[fi];
            }
            else if (hasIdle)
            {
                int fi = Mathf.FloorToInt((t - spawnDur) / AcidIdleFrameTime) % acidPoolIdleFrames.Length;
                if (acidPoolIdleFrames[fi] != null) sr.sprite = acidPoolIdleFrames[fi];
            }
            sr.color = new Color(color.r, color.g, color.b, 0.85f * fade);
            tick -= Time.deltaTime;
            if (tick <= 0f && playerHealth != null && fade > 0.5f)
            {
                Vector2 d = (Vector2)playerHealth.transform.position - position;
                if (d.magnitude < radius)
                {
                    tick = 0.5f;
                    playerHealth.TakeHit(PlayerHealth.AcidHp, d);
                }
            }
            yield return null;
        }
        activeFx.Remove(go);
        if (go != null) Destroy(go);
    }

    // ----- Sarmaşık duvarı -----
    // 0.68: 2 şerit → 3 şerit (mevcut 2 + arenayı boydan boya kesen kaçış duvarı); öfkede gidiş yönüne dik 4. şerit
    private IEnumerator Vines()
    {
        PoseAs("roots", 1.5f);
        yield return Warn(0.4f);
        Vector2 fwd = PlayerVel.sqrMagnitude > 1f ? PlayerVel.normalized : -ToPlayer.normalized;
        Vector2 a = PlayerPos + fwd * 3f;
        Vector2 mid = (PlayerPos + body.position) / 2f;
        Vector2 toBoss = ToPlayer.sqrMagnitude > 0.01f ? ToPlayer.normalized : Vector2.right;

        // 3. şerit: oyuncunun boss'tan uzaklaşma (kaçış) yönünü arenayı boydan boya keserek kapatır
        Vector2 cutPoint = Clamp(PlayerPos + toBoss * 3f);
        Vector2 spanA, spanB;
        if (Mathf.Abs(toBoss.x) >= Mathf.Abs(toBoss.y))
        {
            spanA = Clamp(new Vector2(cutPoint.x, -arenaHalf.y));
            spanB = Clamp(new Vector2(cutPoint.x, arenaHalf.y));
        }
        else
        {
            spanA = Clamp(new Vector2(-arenaHalf.x, cutPoint.y));
            spanB = Clamp(new Vector2(arenaHalf.x, cutPoint.y));
        }

        StartCoroutine(Vine(Clamp(a - Vector2.Perpendicular(fwd) * VineLength / 2f), Clamp(a + Vector2.Perpendicular(fwd) * VineLength / 2f)));
        StartCoroutine(Vine(Clamp(mid - Vector2.Perpendicular(toBoss) * VineLength / 2f), Clamp(mid + Vector2.Perpendicular(toBoss) * VineLength / 2f)));
        StartCoroutine(Vine(spanA, spanB));

        // Öfkede 4. şerit: oyuncunun o anki gidiş yönüne dik (arkasını kapatan) ek şerit
        if (Rage)
        {
            Vector2 back = PlayerPos - fwd * 2.5f;
            StartCoroutine(Vine(Clamp(back - Vector2.Perpendicular(fwd) * VineLength / 2f), Clamp(back + Vector2.Perpendicular(fwd) * VineLength / 2f)));
        }
        yield return new WaitForSeconds(VineWarn + 0.3f);
    }

    private IEnumerator Vine(Vector2 from, Vector2 to)
    {
        Color c = ColorType.ToColor();
        bool hasWarn = vineWallWarnFrames != null && vineWallWarnFrames.Length > 0;
        bool hasIdle = vineWallIdleFrames != null && vineWallIdleFrames.Length > 0;
        if (hasWarn || hasIdle)
        {
            // FxVineWall 16x16 (16 PPU = 1 birim) dikey çizilmiştir; her parça -90° dönerek from->to yönünde döşenir
            Vector2 d = to - from;
            float len = d.magnitude;
            if (len < 0.01f) yield break;
            var root = new GameObject("FxVineWall");
            root.transform.position = from;
            root.transform.rotation = Quaternion.Euler(0f, 0f, AngleOf(d));
            activeFx.Add(root);

            int count = Mathf.Max(1, Mathf.CeilToInt(len));
            var tiles = new SpriteRenderer[count];
            Material mat = sprite != null ? sprite.sharedMaterial : null;
            for (int k = 0; k < count; k++)
            {
                var seg = new GameObject("Seg");
                seg.transform.SetParent(root.transform, false);
                float segLen = k == count - 1 ? Mathf.Max(0.01f, len - (count - 1)) : 1f;
                seg.transform.localPosition = new Vector3(k + segLen * 0.5f, 0f, 0f);
                seg.transform.localRotation = Quaternion.Euler(0f, 0f, -90f);
                seg.transform.localScale = new Vector3(1f, segLen, 1f);
                var sr = seg.AddComponent<SpriteRenderer>();
                sr.sortingOrder = 7;
                if (mat != null) sr.sharedMaterial = mat;
                tiles[k] = sr;
            }

            Sprite[] wf = hasWarn ? vineWallWarnFrames : vineWallIdleFrames;
            for (float t = 0f; t < VineWarn; t += Time.deltaTime)
            {
                if (root == null) yield break;
                Color lc = c; lc.a = Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.85f : 0.3f;
                Sprite frame = wf[Mathf.FloorToInt(t / VineWarnFrameTime) % wf.Length];
                for (int k = 0; k < count; k++)
                {
                    if (frame != null) tiles[k].sprite = frame;
                    tiles[k].color = lc;
                }
                yield return null;
            }

            Sprite[] idf = hasIdle ? vineWallIdleFrames : vineWallWarnFrames;
            float tick = 0f;
            for (float t = 0f; t < VineLife; t += Time.deltaTime)
            {
                if (root == null) yield break;
                float fade = Mathf.Clamp01((VineLife - t) / 0.4f);
                float pulse = 1f + 0.1f * Mathf.Sin(t * 9f);
                Color vc = new Color(c.r * 0.8f, c.g * 0.8f, c.b * 0.8f, 0.85f * fade);
                Sprite frame = idf[Mathf.FloorToInt(t / VineIdleFrameTime) % idf.Length];
                for (int k = 0; k < count; k++)
                {
                    float segLen = k == count - 1 ? Mathf.Max(0.01f, len - (count - 1)) : 1f;
                    tiles[k].transform.localScale = new Vector3(pulse, segLen, 1f);
                    if (frame != null) tiles[k].sprite = frame;
                    tiles[k].color = vc;
                }
                tick -= Time.deltaTime;
                if (tick <= 0f && playerHealth != null && DistanceToSegment(PlayerPos, from, to) < VineWidth / 2f + 0.3f)
                {
                    tick = VineTick;
                    playerHealth.TakeHit(PlayerHealth.AcidHp, PlayerPos - (from + to) / 2f);
                }
                yield return null;
            }
            activeFx.Remove(root);
            if (root != null) Destroy(root);
            yield break;
        }

        var line = AddLine(c, 0.08f);
        if (line == null) yield break;
        for (float t = 0f; t < VineWarn; t += Time.deltaTime)
        {
            ArenaFx.PlaceLine(line, from, to, 0.08f);
            Color lc = c; lc.a = Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.85f : 0.3f;
            line.color = lc;
            yield return null;
        }
        float tick2 = 0f;
        for (float t = 0f; t < VineLife; t += Time.deltaTime)
        {
            float fade = Mathf.Clamp01((VineLife - t) / 0.4f);
            float w = VineWidth * (1f + 0.1f * Mathf.Sin(t * 9f));
            ArenaFx.PlaceLine(line, from, to, w);
            line.color = new Color(c.r * 0.8f, c.g * 0.8f, c.b * 0.8f, 0.85f * fade);
            tick2 -= Time.deltaTime;
            if (tick2 <= 0f && playerHealth != null && DistanceToSegment(PlayerPos, from, to) < VineWidth / 2f + 0.3f)
            {
                tick2 = VineTick;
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

    private void ClearActiveFx()
    {
        foreach (var g in activeFx) if (g != null) Destroy(g);
        activeFx.Clear();
    }

    protected override void OnHalt()
    {
        ClearMarks();
        ClearActiveFx();
        transform.localScale = BaseSize;
        sprite.color = ColorType.ToColor();
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        ClearMarks();
        ClearActiveFx();
    }
}
