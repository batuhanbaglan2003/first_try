using System.Collections;
using UnityEngine;

// Arenadaki ortak efektler: patlama, çizgi (şimşek, atılma uyarısı), yer işareti (ışınlanma) ve düşman mayını.
// Düşman prefab'ları sahnedeki nesnelere bağlanamadığı için Instance üzerinden ulaşılır.
public class ArenaFx : MonoBehaviour
{
    [SerializeField] private SpriteRenderer explosionPrefab; // kısa süre görünen daire
    [SerializeField] private ParticleSystem particlesPrefab;
    [SerializeField] private Sprite squareSprite;
    [SerializeField] private Sprite ringSprite;
    [SerializeField] private Sprite shardSprite; // Patlayan bekçinin parçası (GuardianShard)
    [SerializeField] private Sprite circleSprite;
    [SerializeField] private Sprite auraSprite; // geniş ince halka (Renk Kalkancısı)
    [SerializeField] private Sprite mineSprite; // düşman mayını 8x8, boşsa küçültülmüş daire
    [SerializeField] private Sprite healthPackSprite; // Pickups.aseprite kare 0
    [SerializeField] private Sprite shieldPackSprite; // Pickups.aseprite kare 1
    // 0.67 kalkan çizimleri (E paketi): ShielderShield, ColorWardenAura, EnemyShieldBubble
    [SerializeField] private Sprite[] shielderIdle, shielderHit, shielderBreak, wardenAura, bubbleIdle, bubblePop;

    public static ArenaFx Instance { get; private set; }

    private Material material;
    private int playerMask;

    private void Awake()
    {
        Instance = this;
        material = explosionPrefab != null ? explosionPrefab.sharedMaterial : null;
        playerMask = LayerMask.GetMask("Player");
        Enemy.RingSprite = ringSprite;
        Enemy.RingMaterial = material;
        Enemy.AuraSprite = auraSprite;
        Enemy.ShielderIdle = shielderIdle; Enemy.ShielderHit = shielderHit; Enemy.ShielderBreak = shielderBreak;
        Enemy.WardenAuraFrames = wardenAura; Enemy.BubbleIdle = bubbleIdle; Enemy.BubblePop = bubblePop;
        Bullet.GlowSprite = circleSprite;
        Bullet.GlowMaterial = material;
        Pickup.HealthArt = healthPackSprite;
        Pickup.ShieldArt = shieldPackSprite;
        Enemy.Died += DropPickups;
        Enemy.Died += DeathBurst;
        Enemy.Damaged += HitSparks;
        // Silaha özel isabet ve öldürme efektleri (GDD 0.41)
        if (!TryGetComponent<WeaponFx>(out _)) gameObject.AddComponent<WeaponFx>();
    }

    private void OnDestroy()
    {
        Enemy.Died -= DropPickups;
        Enemy.Died -= DeathBurst;
        Enemy.Damaged -= HitSparks;
        if (Instance == this) Instance = null;
    }

    // ---------- Vuruş hissi (GDD 6): isabette kıvılcım, ölümde parça patlaması ----------

    struct Spark { public SpriteRenderer sr; public Vector2 vel; public float life, max, spin, drag, alpha; public bool grow; public Vector3 scale0, scale1; }
    private readonly System.Collections.Generic.List<Spark> sparks = new System.Collections.Generic.List<Spark>();
    private readonly System.Collections.Generic.Stack<SpriteRenderer> sparkPool = new System.Collections.Generic.Stack<SpriteRenderer>();

    private void HitSparks(Enemy e, float amount, bool colorBonus)
    {
        if (e == null) return;
        Sparks(e.transform.position, 4, colorBonus ? e.ColorType.ToColor() : Color.white, 5f, 0.16f, 0.09f);
    }

    private void DeathBurst(Enemy e)
    {
        if (e == null) return;
        Color c = e.ColorType.ToColor();
        // Ölüm çizimi (16 Aralık): alev, yıldırım ve buz kendi ölüm efektini oynatır
        var w = e.LastHitWeapon;
        bool weaponDeath = !e.IsGuardian && (e.IsSlowed || w != null && (w.feel == WeaponFeel.Flame || w.feel == WeaponFeel.Lightning || w.feel == WeaponFeel.Ice));
        var es = e.GetComponent<EnemySprite>();
        if (!weaponDeath && es != null && es.DeathFrames is { Length: > 0 } df && e.BodySprite != null)
        {
            // Yeni çizilen ölümler (asker, nişancı, dalıcı, patlayan, bölünen, kalkanlı) okunacak kadar yavaş oynar, son kare yerde kalır.
            // Yavru da Runner sınıfıdır ama 12 piksellik eski çizimini kullanır.
            bool redrawn = !e.IsGuardian && (e is Shooter or Dasher or Exploder or Splitter or Shielder || e is Runner && df[0] != null && df[0].rect.width > 12f);
            StartCoroutine(FramesRoutine(df, e.BodySprite, c, e.IsGuardian ? 0.09f : redrawn ? 0.12f : 0.07f, redrawn ? 0.35f : 0f, e is Dasher && redrawn ? 2 : -1));
        }
        Sparks(e.transform.position, e.IsGuardian ? 24 : 10, c, e.IsGuardian ? 9f : 7f, 0.35f, 0.14f);
        Sparks(e.transform.position, 4, Color.white, 4f, 0.2f, 0.1f);
        TypeDeath(e, c);
    }

    // 0.69 (Paket 9): her düşman türü kendine göre ölür; ortak kıvılcımın üstüne türün imzası eklenir
    private void TypeDeath(Enemy e, Color c)
    {
        Vector2 p = e.transform.position;
        float big = e.IsGuardian ? 1.8f : 1f;
        Vector2 vel = e.TryGetComponent(out Rigidbody2D rb) ? rb.linearVelocity : Vector2.zero;
        Vector2 RandDir() { float a = Random.Range(0f, Mathf.PI * 2f); return new Vector2(Mathf.Cos(a), Mathf.Sin(a)); }
        switch (e)
        {
            case Dasher:
                // Hızla giderken kopar: parçalar gidiş yönünde savrulur, arkada uzun iz
                Vector2 d = vel.sqrMagnitude > 1f ? vel.normalized : RandDir();
                SparksDir(p, d, 40f, (int)(12 * big), c, 14f, 0.35f, 0.12f);
                Line(p - d * 1.6f * big, p, c, 0.12f * big, 0.18f);
                for (int i = 0; i < 3; i++) Chunk(p, (d * 9f + RandDir() * 3f) * big, c, 0.22f * big, 0.5f);
                break;
            case Shielder:
                // Kalkan kırılır: ağır beyaz levhalar dönerek düşer, kıvılcım az
                for (int i = 0; i < 5; i++) Chunk(p, RandDir() * Random.Range(3f, 6f) * big, Color.white, 0.3f * big, 0.7f, 300f, 3f);
                Ring(p, Color.white, 0.4f * big, 1.6f * big, 0.18f);
                break;
            case Splitter:
                // Hücre gibi ikiye ayrılır: iki büyük parça zıt yönlere
                Vector2 s = RandDir();
                Chunk(p, s * 7f * big, c, 0.45f * big, 0.45f, 200f, 6f);
                Chunk(p, -s * 7f * big, c, 0.45f * big, 0.45f, 200f, 6f);
                break;
            case Prism:
                // Cam gibi dağılır: dört oyun rengi kırık parça
                for (int i = 0; i < 8; i++) Chunk(p, RandDir() * Random.Range(5f, 10f) * big, ((EnemyColor)(i % 4)).ToColor(), 0.16f * big, 0.45f, 900f, 6f);
                break;
            case Summoner:
            case Blinker:
                // İçine çöker: halka küçülür, sonra küçük bir parlama
                Ring(p, c, 2.2f * big, 0.2f, 0.22f);
                Sparks(p, (int)(6 * big), Color.white, 2.5f, 0.3f, 0.12f);
                break;
            case Shooter:
            case Orbiter:
                // Mekanik: ağır parçalar ve duman
                for (int i = 0; i < 3; i++) Chunk(p, RandDir() * Random.Range(4f, 7f) * big, c, 0.25f * big, 0.6f, 600f, 4f);
                Puff(p, Vector2.up * 0.8f, new Color(0.5f, 0.5f, 0.55f), 0.5f * big, 1.6f * big, 0.5f, 0.45f);
                break;
            case Miner:
                // Kazıcı: toprak parçaları yere saçılır, iz kalır
                for (int i = 0; i < 6; i++) Chunk(p, RandDir() * Random.Range(2f, 5f) * big, new Color(0.55f, 0.55f, 0.6f), 0.14f * big, 0.8f, 200f, 7f);
                Scorch(p, 0.9f * big, 2f);
                break;
            case Chameleon:
                // Renk renk söner: kendi rengi ve bir başka renk iç içe halka
                Ring(p, c, 0.3f, 1.8f * big, 0.25f);
                Ring(p, ((EnemyColor)(((int)e.ColorType + 1) % 4)).ToColor(), 0.2f, 1.2f * big, 0.2f);
                break;
            case Swarm:
            case Runner:
                // Küçük ve hızlı: ufak bir patlama halkası
                Ring(p, c, 0.2f, 1.1f * big, 0.14f);
                break;
            default:
                Ring(p, c, 0.3f, 1.4f * big, 0.16f);
                break;
        }
    }

    // Ölüm kareleri: düşmanın yerinde, kendi renginde bir kez oynar, son karede söner
    private IEnumerator FramesRoutine(Sprite[] frames, SpriteRenderer source, Color color, float frameTime, float lastFrameTime = 0f, int uprightFrom = -1)
    {
        var go = new GameObject("Death");
        go.transform.position = source.transform.position;
        go.transform.localScale = source.transform.lossyScale;
        go.transform.rotation = source.transform.rotation;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.flipX = source.flipX;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = source.sortingOrder;
        sr.color = color;
        for (int i = 0; i < frames.Length; i++)
        {
            if (frames[i] != null) sr.sprite = frames[i];
            // Gittiği yöne dönük düşman (Dalıcı): yere düşen parçaları düz durur
            if (i == uprightFrom)
            {
                sr.flipX = go.transform.right.x < 0f;
                go.transform.rotation = Quaternion.identity;
            }
            if (i == frames.Length - 1) { Color c = color; c.a = 0.6f; sr.color = c; }
            yield return new WaitForSeconds(i == frames.Length - 1 && lastFrameTime > 0f ? lastFrameTime : frameTime);
        }
        Destroy(go);
    }

    // İsabet/patlama sprite kareleri (0.68, I paketi Hit*.aseprite): konumda bir kez oynar, son karede söner.
    public void PlayFrames(Vector2 pos, Sprite[] frames, Color color, float frameTime, float scale = 1f)
    {
        if (frames == null || frames.Length == 0) return;
        StartCoroutine(FramesAt(pos, frames, color, frameTime, scale));
    }

    private IEnumerator FramesAt(Vector2 pos, Sprite[] frames, Color color, float frameTime, float scale)
    {
        var go = new GameObject("HitFx");
        go.transform.position = pos;
        go.transform.localScale = Vector3.one * scale;
        var sr = go.AddComponent<SpriteRenderer>();
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = 12;
        sr.color = color;
        for (int i = 0; i < frames.Length; i++)
        {
            if (frames[i] != null) sr.sprite = frames[i];
            if (i == frames.Length - 1) { Color c = color; c.a = 0.6f; sr.color = c; }
            yield return new WaitForSeconds(frameTime);
        }
        Destroy(go);
    }

    // Küçük kareler dışarı fırlar, yavaşlayıp söner
    public void Sparks(Vector2 pos, int count, Color color, float speed, float life, float size)
    {
        if (squareSprite == null) return;
        for (int i = 0; i < count; i++)
        {
            SpriteRenderer sr;
            if (sparkPool.Count > 0) sr = sparkPool.Pop();
            else
            {
                var go = new GameObject("Spark");
                go.transform.SetParent(transform, false);
                sr = go.AddComponent<SpriteRenderer>();
                sr.sprite = squareSprite;
                if (material != null) sr.sharedMaterial = material;
                sr.sortingOrder = 12;
            }
            sr.gameObject.SetActive(true);
            sr.sprite = squareSprite; // havuzdan halka ya da daire olarak dönmüş olabilir
            sr.sortingOrder = 12;
            sr.transform.rotation = Quaternion.identity;
            sr.transform.position = pos;
            sr.transform.localScale = Vector3.one * size * Random.Range(0.7f, 1.3f);
            sr.color = color;
            float a = Random.Range(0f, Mathf.PI * 2f);
            float v = speed * Random.Range(0.5f, 1.1f);
            float l = life * Random.Range(0.7f, 1.2f);
            sparks.Add(new Spark { sr = sr, vel = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * v, life = l, max = l, drag = 8f, alpha = 1f });
        }
    }

    // Kıvılcımlar dir yönünde, ±spreadDeg/2 açılı bir koni içinde fırlar (Pompalı, Sniper, Alev)
    public void SparksDir(Vector2 pos, Vector2 dir, float spreadDeg, int count, Color color, float speed, float life, float size)
    {
        if (dir.sqrMagnitude < 0.0001f) { Sparks(pos, count, color, speed, life, size); return; }
        float baseA = Mathf.Atan2(dir.y, dir.x);
        float half = spreadDeg * 0.5f * Mathf.Deg2Rad;
        for (int i = 0; i < count; i++)
        {
            float a = baseA + Random.Range(-half, half);
            float v = speed * Random.Range(0.5f, 1.1f);
            float l = life * Random.Range(0.7f, 1.2f);
            AddSpark(pos, new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * v, color, size * Random.Range(0.7f, 1.3f), l, 0f, 8f, 1f, 12);
        }
    }

    // Öldürmede savrulan büyük parça: döner, yavaşlar, söner. vel sıfırsa yerde kalan iz (kor).
    public void Chunk(Vector2 pos, Vector2 vel, Color color, float size, float life, float spin = 540f, float drag = 5f, int order = 12, float alpha = 1f)
    {
        AddSpark(pos, vel, color, size, life, spin * (Random.value < 0.5f ? -1f : 1f), drag, alpha, order);
    }

    // Bekçi parçası: çizimi varsa o (kendi boyunda), yoksa kare parça
    public void Shard(Vector2 pos, Vector2 vel, Color color, float life)
    {
        if (shardSprite == null) { Chunk(pos, vel, color, 0.3f, life, 720f, 5f); return; }
        AddFx(shardSprite, pos, Random.Range(0f, 360f), vel, color, Vector3.one, Vector3.one, life, 720f * (Random.value < 0.5f ? -1f : 1f), 5f, 1f, 12);
    }

    private void AddSpark(Vector2 pos, Vector2 vel, Color color, float size, float life, float spin, float drag, float alpha, int order)
        => AddFx(squareSprite, pos, 0f, vel, color, Vector3.one * size, Vector3.one * size, life, spin, drag, alpha, order);

    // Havuzdan bir parça: sprite'ı, dönüşü ve ömrü boyunca scale0'dan scale1'e büyümesi verilir. Her atışta yeni GameObject yok.
    private void AddFx(Sprite sprite, Vector2 pos, float angleDeg, Vector2 vel, Color color, Vector3 scale0, Vector3 scale1,
        float life, float spin, float drag, float alpha, int order)
    {
        if (sprite == null || life <= 0f) return;
        SpriteRenderer sr;
        if (sparkPool.Count > 0) sr = sparkPool.Pop();
        else
        {
            var go = new GameObject("Spark");
            go.transform.SetParent(transform, false);
            sr = go.AddComponent<SpriteRenderer>();
            if (material != null) sr.sharedMaterial = material;
        }
        sr.sprite = sprite;
        sr.sortingOrder = order;
        sr.gameObject.SetActive(true);
        sr.transform.position = pos;
        sr.transform.rotation = Quaternion.Euler(0f, 0f, angleDeg);
        sr.transform.localScale = scale0;
        color.a = alpha;
        sr.color = color;
        sparks.Add(new Spark { sr = sr, vel = vel, life = life, max = life, spin = spin, drag = drag, alpha = alpha,
            grow = scale0 != scale1, scale0 = scale0, scale1 = scale1 });
    }

    // ---------- Parça 2 efektleri (GDD 0.42): çizgi, zikzak, halka, duman, yanık, kömürleşme ----------

    // İki nokta arası sönen çizgi (havuzlu)
    public void Line(Vector2 from, Vector2 to, Color color, float width, float life, int order = 12)
    {
        Vector2 d = to - from;
        float len = d.magnitude;
        if (len < 0.001f) return;
        Vector3 sc = new Vector3(len, width, 1f);
        AddFx(squareSprite, (from + to) * 0.5f, Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg, Vector2.zero, color, sc, sc, life, 0f, 0f, color.a, order);
    }

    // Şimşek: uçları sabit, ara noktaları yana kırılan zikzak. Altında aynı yoldan kalın, soluk hale.
    private readonly System.Collections.Generic.List<Vector2> zigzag = new System.Collections.Generic.List<Vector2>();
    public void Zigzag(Vector2 from, Vector2 to, Color core, Color halo, float width, float life, float jitter = 0.3f)
    {
        Vector2 d = to - from;
        float len = d.magnitude;
        if (len < 0.001f) return;
        Vector2 perp = new Vector2(-d.y, d.x) / len;
        int n = Mathf.Clamp(Mathf.CeilToInt(len / 0.6f), 1, 24);
        zigzag.Clear();
        zigzag.Add(from);
        for (int i = 1; i < n; i++)
            zigzag.Add(from + d * (i / (float)n) + perp * Random.Range(-jitter, jitter));
        zigzag.Add(to);
        Color h = halo;
        h.a *= 0.35f;
        for (int i = 0; i < zigzag.Count - 1; i++)
        {
            Line(zigzag[i], zigzag[i + 1], h, width * 2.5f, life, 11);
            Line(zigzag[i], zigzag[i + 1], core, width, life, 12);
        }
    }

    // Büyüyerek sönen halka (şok dalgası, mayının kurulma tıkı). Boyutlar çap (birim).
    public void Ring(Vector2 pos, Color color, float fromSize, float toSize, float life, int order = 11)
        => AddFx(ringSprite, pos, 0f, Vector2.zero, color, Vector3.one * fromSize, Vector3.one * toSize, life, 0f, 0f, 1f, order);

    // Büyüyerek sönen daire (roket dumanı)
    public void Puff(Vector2 pos, Vector2 vel, Color color, float fromSize, float toSize, float life, float alpha = 0.6f)
        => AddFx(circleSprite, pos, 0f, vel, color, Vector3.one * fromSize, Vector3.one * toSize, life, 0f, 3f, alpha, 10);

    // Yerde yavaşça sönen yanık izi (düşmanların altında)
    public void Scorch(Vector2 pos, float size, float life)
        => AddFx(circleSprite, pos, 0f, Vector2.zero, new Color32(0x1A, 0x1A, 0x1A, 0xFF), Vector3.one * size, Vector3.one * size, life, 0f, 0f, 0.55f, 1);

    // Güçlü Koşucu'nun izi (GDD 0.44): yerde kısa süre kalan, değen oyuncuya hasar veren leke
    struct HazardSpot { public Vector2 pos; public float radius, until; }
    private readonly System.Collections.Generic.List<HazardSpot> hazards = new System.Collections.Generic.List<HazardSpot>();
    private PlayerHealth hazardTarget;
    private float hazardTick;

    public void Hazard(Vector2 pos, float radius, float life, Color color)
    {
        AddFx(circleSprite, pos, 0f, Vector2.zero, color, Vector3.one * radius * 2f, Vector3.one * radius * 1.2f, life, 0f, 0f, 0.6f, 2);
        hazards.Add(new HazardSpot { pos = pos, radius = radius, until = Time.time + life });
    }

    private void UpdateHazards()
    {
        if (hazards.Count == 0) return;
        float now = Time.time;
        hazards.RemoveAll(h => h.until <= now);
        hazardTick -= Time.deltaTime;
        if (hazardTick > 0f || hazards.Count == 0) return;
        hazardTick = 0.1f;
        if (hazardTarget == null) hazardTarget = FindAnyObjectByType<PlayerHealth>();
        if (hazardTarget == null) return;
        Vector2 p = hazardTarget.transform.position;
        foreach (var h in hazards)
        {
            Vector2 d = p - h.pos;
            if (d.sqrMagnitude < (h.radius + 0.25f) * (h.radius + 0.25f))
            {
                hazardTarget.TakeHit(PlayerHealth.SmallContactHp, d);
                break;
            }
        }
    }

    // Şimşek öldürmesi: çizimin kopyası titreyerek kömür rengine döner, sonra koyu parçalara ayrılır
    static readonly Color CharColor = new Color32(0x26, 0x26, 0x26, 0xFF);
    public void Char(SpriteRenderer source, float duration)
    {
        if (source == null || source.sprite == null) return;
        StartCoroutine(CharRoutine(source.sprite, source.flipX, source.transform.position, source.transform.lossyScale, duration));
    }

    private IEnumerator CharRoutine(Sprite s, bool flip, Vector3 pos, Vector3 scale, float duration)
    {
        var go = new GameObject("Char");
        go.transform.position = pos;
        go.transform.localScale = scale;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = s;
        sr.flipX = flip;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = 11;
        for (float t = 0f; t < duration; t += Time.deltaTime)
        {
            float k = t / duration;
            // Elektrikle titrer: beyaz ve kömür arasında yanıp söner, gittikçe kömürde kalır
            bool flash = Mathf.FloorToInt(t * 30f) % 2 == 0 && k < 0.6f;
            sr.color = flash ? Color.white : Color.Lerp(Color.white, CharColor, Mathf.Min(1f, k * 1.6f));
            go.transform.position = pos + (Vector3)(Random.insideUnitCircle * 0.04f * (1f - k));
            yield return null;
        }
        Destroy(go);
        Vector2 p = pos;
        for (int i = 0; i < 6; i++)
            AddSpark(p + Random.insideUnitCircle * 0.2f, Random.insideUnitCircle.normalized * Random.Range(2f, 4.5f), CharColor, Random.Range(0.12f, 0.22f), 0.5f, 360f, 5f, 1f, 12);
        Sparks(p, 4, Color.white, 4f, 0.15f, 0.07f);
    }

    // Alev: düşmanın çiziminin kopyası yerinde küçülüp söner (yanarak erime)
    public void Melt(SpriteRenderer source, Color tint, float duration)
    {
        if (source == null || source.sprite == null) return;
        StartCoroutine(MeltRoutine(source.sprite, source.flipX, source.transform.position, source.transform.lossyScale, tint, duration));
    }

    private IEnumerator MeltRoutine(Sprite s, bool flip, Vector3 pos, Vector3 scale, Color tint, float duration)
    {
        var go = new GameObject("Melt");
        go.transform.position = pos;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = s;
        sr.flipX = flip;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = 11;
        for (float t = 0f; t < duration; t += Time.deltaTime)
        {
            float k = t / duration;
            // Aşağı doğru erir: genişler, boyu kısalır, tabana yapışık kalır
            go.transform.localScale = new Vector3(scale.x * (1f + 0.3f * k), scale.y * (1f - k), 1f);
            go.transform.position = pos - new Vector3(0f, s.bounds.extents.y * scale.y * k, 0f);
            Color c = Color.Lerp(Color.white, tint, k);
            c.a = 1f - k * k;
            sr.color = c;
            yield return null;
        }
        Destroy(go);
    }

    private void Update()
    {
        UpdateHazards();
        float dt = Time.deltaTime;
        for (int i = sparks.Count - 1; i >= 0; i--)
        {
            var s = sparks[i];
            s.life -= dt;
            if (s.life <= 0f || s.sr == null)
            {
                if (s.sr != null) { s.sr.gameObject.SetActive(false); sparkPool.Push(s.sr); }
                sparks.RemoveAt(i);
                continue;
            }
            s.sr.transform.position += (Vector3)(s.vel * dt);
            if (s.grow) s.sr.transform.localScale = Vector3.Lerp(s.scale0, s.scale1, 1f - s.life / s.max);
            s.vel *= Mathf.Max(0f, 1f - s.drag * dt);
            if (s.spin != 0f) s.sr.transform.Rotate(0f, 0f, s.spin * dt);
            Color c = s.sr.color;
            c.a = s.alpha * s.life / s.max;
            s.sr.color = c;
            sparks[i] = s;
        }
    }

    // Düşmanlardan düşenler (GDD 5, 0.67): can paketleri azaltıldı
    public const float HealthDropChance = 0.015f; // 0.67: normal düşman can paketi ihtimali 0,03 → 0,015
    private void DropPickups(Enemy e)
    {
        if (e == null) return;
        Vector2 p = e.transform.position;
        if (e is MiniBoss)
        {
            // 0.67: ara boss sadece kalkan paketi bırakır (can paketi kaldırıldı)
            Pickup.Spawn(Pickup.Kind.Shield, p, squareSprite, ringSprite, material);
        }
        else if (e.IsGuardian && RoundManager.Current != null && RoundManager.Current.Special == SpecialRound.GuardianRaid)
        {
            // 0.67: baskın Bekçisi %50 ihtimalle tek paket bırakır (can ya da kalkan yarı yarıya)
            if (Random.value < 0.5f)
                Pickup.Spawn(Random.value < 0.5f ? Pickup.Kind.Health : Pickup.Kind.Shield, p, squareSprite, ringSprite, material);
        }
        else if (e.IsGuardian)
        {
            // 0.67: dalga sonu Bekçisi her zaman kalkan, %50 ihtimalle can paketi bırakır
            if (Random.value < 0.5f)
                Pickup.Spawn(Pickup.Kind.Health, p + new Vector2(-0.5f, 0f), squareSprite, ringSprite, material);
            Pickup.Spawn(Pickup.Kind.Shield, p + new Vector2(0.5f, 0f), squareSprite, ringSprite, material);
        }
        else if (Random.value < HealthDropChanceNow())
            Pickup.Spawn(Pickup.Kind.Health, p, squareSprite, ringSprite, material);
    }

    // 0.69: can azaldıkça can paketi ihtimali artar: %60 can ve üstü %1,5, %20 ve altı %6 (4 kat), arası doğrusal
    const float LowHealthDropChance = 0.06f;
    private PlayerHealth playerHealth;
    private float HealthDropChanceNow()
    {
        if (playerHealth == null) playerHealth = FindAnyObjectByType<PlayerHealth>();
        if (playerHealth == null) return HealthDropChance;
        float k = Mathf.InverseLerp(0.6f, 0.2f, playerHealth.HealthRatio);
        return Mathf.Lerp(HealthDropChance, LowHealthDropChance, k);
    }

    // Patlama görüntüsü ve sesi (hasar vermez)
    public void Explosion(Vector2 center, float radius, Color color, float shake = 0.2f)
    {
        if (explosionPrefab != null)
        {
            var fx = Instantiate(explosionPrefab, center, Quaternion.identity);
            fx.transform.localScale = Vector3.one * radius * 2f;
            Color c = color;
            c.a = 0.85f; // çizimli patlama karelerinin içi zaten seyrek
            fx.color = c;
            Destroy(fx.gameObject, 0.15f);
        }
        if (particlesPrefab != null)
        {
            var ps = Instantiate(particlesPrefab, center, Quaternion.identity);
            var main = ps.main;
            main.startColor = color;
            ps.Play();
        }
        Sfx.Play(Sfx.Lib?.explosion, 0.6f);
        if (shake > 0f) CameraShake.Shake(0.2f, shake);
    }

    // Yerde daire ya da halka işaret (boss uyarıları). Sahibi yönetir (Destroy, konum, boyut, renk).
    public SpriteRenderer MakeMarker(bool ring, Color color, float radius, int order = 1)
    {
        var go = new GameObject(ring ? "MarkerRing" : "MarkerDisc");
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = ring ? ringSprite : circleSprite;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = order;
        sr.color = color;
        go.transform.localScale = Vector3.one * radius * 2f;
        return sr;
    }

    // Hazard'ları hemen siler (boss durunca). Görüntüleri kendi ömrüyle söner.
    public void ClearHazards() => hazards.Clear();

    // İki nokta arası ince çizgi. Sahibi yönetir (Destroy ya da yeniden konumlama).
    public SpriteRenderer MakeLine(Color color, float width, int order = 8)
    {
        var go = new GameObject("Line");
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = squareSprite;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = order;
        sr.color = color;
        go.transform.localScale = new Vector3(0f, width, 1f);
        return sr;
    }

    public static void PlaceLine(SpriteRenderer line, Vector2 from, Vector2 to, float width)
    {
        Vector2 d = to - from;
        line.transform.position = (from + to) / 2f;
        line.transform.rotation = Quaternion.Euler(0, 0, Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg);
        line.transform.localScale = new Vector3(d.magnitude, width, 1f);
    }

    // Kısa süre görünen çizgi (Şimşek sıçraması)
    public void Flash(Vector2 from, Vector2 to, Color color, float width = 0.12f, float duration = 0.08f)
    {
        var line = MakeLine(color, width, 12);
        PlaceLine(line, from, to, width);
        Destroy(line.gameObject, duration);
    }

    // Buz Tüfeği: yerde buz birikintisi. Üstündeki düşmanlar yavaşlar, son yarım saniyede söner.
    public void IcePatch(Vector2 position, float radius, float duration, float slowFactor)
    {
        StartCoroutine(IcePatchRoutine(position, radius, duration, slowFactor));
    }

    private IEnumerator IcePatchRoutine(Vector2 position, float radius, float duration, float slowFactor)
    {
        var go = new GameObject("IcePatch");
        go.transform.position = position;
        go.transform.localScale = Vector3.one * radius * 2f;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = circleSprite;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = 1; // düşmanların altında
        var edge = new GameObject("Edge").AddComponent<SpriteRenderer>();
        edge.transform.SetParent(go.transform, false);
        edge.sprite = ringSprite;
        if (material != null) edge.sharedMaterial = material;
        edge.sortingOrder = 1;
        Color ice = new Color(0.6f, 0.85f, 1f);
        int mask = LayerMask.GetMask("Enemy");
        float tick = 0f;
        for (float t = 0f; t < duration; t += Time.deltaTime)
        {
            float appear = Mathf.Clamp01(t / 0.1f), fade = Mathf.Clamp01((duration - t) / 0.5f);
            go.transform.localScale = Vector3.one * radius * 2f * Mathf.Lerp(0.6f, 1f, appear);
            sr.color = new Color(ice.r, ice.g, ice.b, 0.28f * fade);
            edge.color = new Color(ice.r, ice.g, ice.b, 0.7f * fade);
            tick -= Time.deltaTime;
            if (tick <= 0f)
            {
                tick = 0.1f;
                foreach (var hit in Physics2D.OverlapCircleAll(position, radius, mask))
                    if (hit.TryGetComponent(out Enemy e)) e.ApplySlow(slowFactor, 0.25f);
            }
            yield return null;
        }
        Destroy(go);
    }

    // Spor'un asit havuzu (GDD 11.4): önce düşeceği yerde yanıp sönen halka, sonra içinde duran oyuncuya
    // yarım saniyede bir hasar veren yeşil havuz
    public void AcidPool(Vector2 position, float radius, float delay, float duration, Color color, PlayerHealth player)
    {
        StartCoroutine(AcidPoolRoutine(position, radius, delay, duration, color, player));
    }

    private IEnumerator AcidPoolRoutine(Vector2 position, float radius, float delay, float duration, Color color, PlayerHealth player)
    {
        var go = new GameObject("AcidPool");
        go.transform.position = position;
        go.transform.localScale = Vector3.one * radius * 2f;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = circleSprite;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = 1;
        var edge = new GameObject("Edge").AddComponent<SpriteRenderer>();
        edge.transform.SetParent(go.transform, false);
        edge.sprite = ringSprite;
        if (material != null) edge.sharedMaterial = material;
        edge.sortingOrder = 1;

        for (float t = 0f; t < delay; t += Time.deltaTime)
        {
            sr.color = new Color(color.r, color.g, color.b, 0.08f);
            edge.color = new Color(color.r, color.g, color.b, Mathf.FloorToInt(t * 14f) % 2 == 0 ? 0.9f : 0.3f);
            yield return null;
        }
        float tick = 0f;
        for (float t = 0f; t < duration; t += Time.deltaTime)
        {
            float fade = Mathf.Clamp01((duration - t) / 0.5f);
            float bubble = 0.05f * Mathf.Sin(t * 6f);
            sr.color = new Color(color.r, color.g, color.b, (0.16f + bubble * 0.6f) * fade);
            edge.color = new Color(color.r, color.g, color.b, 0.75f * fade);
            tick -= Time.deltaTime;
            if (tick <= 0f && player != null && fade > 0.5f)
            {
                Vector2 d = (Vector2)player.transform.position - position;
                if (d.magnitude < radius)
                {
                    tick = 0.5f;
                    player.TakeHit(PlayerHealth.AcidHp, d);
                }
            }
            yield return null;
        }
        Destroy(go);
    }

    // Yerde yanıp sönen halka (Işınlanan'ın varacağı yer)
    public void Mark(Vector2 position, Color color, float duration, float size = 1.2f)
    {
        StartCoroutine(MarkRoutine(position, color, duration, size));
    }

    private IEnumerator MarkRoutine(Vector2 position, Color color, float duration, float size)
    {
        var go = new GameObject("Mark");
        go.transform.position = position;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = ringSprite;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = 2;
        for (float t = 0f; t < duration; t += Time.deltaTime)
        {
            float k = t / duration;
            go.transform.localScale = Vector3.one * size * Mathf.Lerp(1.4f, 0.8f, k);
            Color c = color;
            c.a = Mathf.FloorToInt(t * 12f) % 2 == 0 ? 0.9f : 0.4f;
            sr.color = c;
            yield return null;
        }
        Destroy(go);
    }

    // Düşman mayını (Mayıncı ve Patlayan Bekçisi): yanıp sönerek uyarır, sonra patlar, oyuncuya vurur.
    public void DropMine(Vector2 position, Color color, float armTime = 2f, float radius = 1.5f, int damage = 1)
    {
        StartCoroutine(MineRoutine(position, color, armTime, radius, damage));
    }

    private IEnumerator MineRoutine(Vector2 position, Color color, float armTime, float radius, int damage)
    {
        var go = new GameObject("EnemyMine");
        go.transform.position = position;
        bool drawn = mineSprite != null;
        go.transform.localScale = Vector3.one * (drawn ? 1f : 0.5f); // 8x8 piksel
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = drawn ? mineSprite : circleSprite;
        if (material != null) sr.sharedMaterial = material;
        sr.sortingOrder = 3;

        // Patlama alanı soluk bir halkayla gösterilir (uyarısız hasar yok, GDD 8)
        var area = new GameObject("Area");
        area.transform.SetParent(go.transform, false);
        area.transform.localScale = Vector3.one * radius * 2f / go.transform.localScale.x;
        var asr = area.AddComponent<SpriteRenderer>();
        asr.sprite = ringSprite;
        if (material != null) asr.sharedMaterial = material;
        asr.sortingOrder = 1;
        Color ac = color;
        ac.a = 0.25f;
        asr.color = ac;

        for (float t = 0f; t < armTime; t += Time.deltaTime)
        {
            // Sona doğru hızlanan yanıp sönme
            float rate = Mathf.Lerp(3f, 14f, t / armTime);
            sr.color = Mathf.FloorToInt(t * rate) % 2 == 0 ? color : Color.white;
            yield return null;
        }

        foreach (var hit in Physics2D.OverlapCircleAll(position, radius, playerMask))
            if (hit.TryGetComponent(out PlayerHealth p)) p.TakeHit(damage * PlayerHealth.MineHp, (Vector2)hit.transform.position - position);
        Explosion(position, radius, color, 0.12f);
        Destroy(go);
    }
}
