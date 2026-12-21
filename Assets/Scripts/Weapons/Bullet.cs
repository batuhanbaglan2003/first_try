using System;
using System.Collections.Generic;
using UnityEngine;

// Mermi (oyuncunun ve düşmanların). Havuzdan alınır, süresi dolunca ya da duvara çarpınca havuza döner.
// Renkli silahın mermisi kendi rengindeki düşmana fazla vurur (GDD 6.1).
// Oyuncu silahlarının özel etkileri (GDD 6.3): patlama (Bomba Atar, Güdümlü Roket, Mayın), yavaşlatma (Buz),
// sıçrama (Şimşek), gidip dönme (Bumerang), hedefe dönme (Güdümlü Roket), yerde bekleme (Mayın), sönme (Alev).
[RequireComponent(typeof(Rigidbody2D))]
public class Bullet : MonoBehaviour
{
    [SerializeField] private float lifetime = 1.5f; // GDD 6
    [SerializeField] private string targetLayerName = "Enemy"; // kime hasar verir

    private Rigidbody2D body;
    private SpriteRenderer sprite;
    private Action<Bullet> release;
    private float timer;
    private float life;
    private bool active;
    private int wallLayer;
    private int pitLayer;
    private int targetLayer;
    private int targetMask;
    private int hitsLeft;
    private Vector3 baseScale;

    // Renk ve patlama (oyuncu mermisi için, Launch'tan sonra SetPayload ile verilir)
    private bool colored;
    private EnemyColor color;
    private float explosionRadius;
    private Action<Vector2, float, Color, int> onExplode; // patlama görüntüsü (son sayı: vurduğu düşman sayısı)

    // Özel etkiler (Configure ile)
    private WeaponData weapon;
    private Transform owner;     // Bumerang'ın döneceği oyuncu
    private Vector2 origin;
    private bool returning;
    private float hoverTimer, hoverTick; // 0.69: Bumerang dönüş noktasında asılı kalma
    // 0.69: avcı mayın: yakına gelen düşmana zıplar, patlayınca yakındaki mayınları zincirler
    private Enemy mineTarget;
    private float mineArm, mineScan, chainTimer;
    const float MineArmTime = 0.3f, MineHuntRange = 3f, MineHopSpeed = 14f, MineChainRange = 2.8f, MineChainDelay = 0.09f;
    private bool isMine;
    private float speed;
    private readonly HashSet<Collider2D> hitOnce = new HashSet<Collider2D>(); // Bumerang: gidişte ve dönüşte birer kez
    private readonly Dictionary<Collider2D, int> outbound = new Dictionary<Collider2D, int>(); // Bumerang: gidişte vurdukları ve canlanma sayıları (dönüşte tok vuruş)
    private float homingRetarget;
    private Transform homingTarget;

    public float Damage { get; private set; }
    // Uçmakta olan oyuncu mermileri (düşmanların mermiden kaçması için)
    public static readonly List<Bullet> LivePlayer = new List<Bullet>();
    public Vector2 Velocity => body.linearVelocity;
    public int Serial { get; private set; } // havuzdan her çıkışta artar (mayın sınırı için)
    public int ShotId; // aynı atıştaki mermiler aynı kimliği taşır (WeaponController verir)
    private int hitCount; // delme sırası (WeaponFx: Sniper patlaması)
    public bool IsActive => active;

    private void Awake()
    {
        body = GetComponent<Rigidbody2D>();
        sprite = GetComponent<SpriteRenderer>();
        wallLayer = LayerMask.NameToLayer("Wall");
        pitLayer = LayerMask.NameToLayer("Pit");
        targetLayer = LayerMask.NameToLayer(targetLayerName);
        targetMask = 1 << targetLayer;
    }

    public void Launch(Vector2 position, Vector2 direction, float speed, float damage, Action<Bullet> releaseToPool, int maxHits = 1)
    {
        float angle = Mathf.Atan2(direction.y, direction.x) * Mathf.Rad2Deg;
        transform.SetPositionAndRotation(position, Quaternion.Euler(0, 0, angle));
        body.position = position;
        body.linearVelocity = direction.normalized * speed;
        this.speed = speed;

        Damage = damage;
        release = releaseToPool;
        timer = life = lifetime;
        hitsLeft = Mathf.Max(1, maxHits);
        hitCount = 0;
        ShotId = 0;
        trailFrom = Vector2.zero;
        trailTick = 0f;
        bulletAnim = 0f;
        active = true;
        Serial++;
        if (targetLayerName == "Enemy" && !LivePlayer.Contains(this)) LivePlayer.Add(this);
        origin = position;
        baseScale = transform.localScale;

        colored = false;
        explosionRadius = 0f;
        onExplode = null;
        weapon = null;
        owner = null;
        returning = false;
        hoverTimer = 0f;
        isMine = false;
        mineTarget = null;
        mineArm = MineArmTime;
        mineScan = 0f;
        chainTimer = 0f;
        homingTarget = null;
        hitOnce.Clear();
        outbound.Clear();
    }

    // Renk bariyeri için: renkli oyuncu mermisi silahın rengi, düşman mermisi çiziminin rengi
    public bool IsColor(EnemyColor c)
    {
        if (colored) return color == c;
        if (sprite == null) return false;
        Color a = sprite.color, b = c.ToColor();
        return Mathf.Abs(a.r - b.r) + Mathf.Abs(a.g - b.g) + Mathf.Abs(a.b - b.b) < 0.15f;
    }

    // Silahın rengi ve patlaması. fuse: patlayan merminin ömrü.
    public void SetPayload(bool isColored, EnemyColor bulletColor, float radius, float fuse, Action<Vector2, float, Color, int> explodeFx)
    {
        colored = isColored;
        color = bulletColor;
        explosionRadius = radius;
        onExplode = explodeFx;
        if (radius > 0f) timer = life = fuse;
    }

    // Silahın özel etkileri (oyuncu mermisi). SetPayload'dan sonra çağrılır.
    public void Configure(WeaponData w, Transform player)
    {
        weapon = w;
        owner = player;
        isMine = w.kind == WeaponKind.Mine;
        if (w.lifetime > 0f) timer = life = w.lifetime;
        if (w.returnDistance > 0f) hitsLeft = int.MaxValue; // Bumerang her şeyi deler
    }

    // Neon hale (GDD 14): merminin arkasında ışıksız, rengiyle aynı, soluk ve iri bir daire. Karanlıkta mermiler seçilsin.
    public static Sprite GlowSprite;
    public static Material GlowMaterial;
    const float GlowSize = 1.3f, GlowAlpha = 0.16f; // 0.69: mermi çizimleri büyüdü; büyük yuvarlak hale çizimi yutuyordu (1,6 / 0,22)
    private SpriteRenderer glow;

    private void SyncGlow()
    {
        if (sprite == null || GlowSprite == null || sprite.sprite == null) return;
        if (glow == null)
        {
            var go = new GameObject("Glow");
            go.transform.SetParent(transform, false);
            glow = go.AddComponent<SpriteRenderer>();
            glow.sprite = GlowSprite;
            if (GlowMaterial != null) glow.sharedMaterial = GlowMaterial;
            glow.sortingLayerID = sprite.sortingLayerID;
            glow.sortingOrder = sprite.sortingOrder - 1;
        }
        // Hale, merminin dönmesinden bağımsız yuvarlak kalsın
        float size = Mathf.Max(sprite.bounds.size.x, sprite.bounds.size.y) * GlowSize;
        Vector3 ls = transform.lossyScale;
        glow.transform.localScale = new Vector3(size / Mathf.Max(0.0001f, ls.x), size / Mathf.Max(0.0001f, ls.y), 1f);
        glow.transform.rotation = Quaternion.identity;
        Color c = sprite.color;
        Color.RGBToHSV(c, out float h, out float s, out float v);
        Color n = s < 0.15f ? Color.white : Color.HSVToRGB(h, Mathf.Max(s, 0.75f), 1f);
        n.a = GlowAlpha * c.a;
        glow.color = n;
    }

    private void LateUpdate()
    {
        if (active) SyncGlow();
    }

    private void Update()
    {
        timer -= Time.deltaTime;
        AnimateBullet();

        if (weapon != null)
        {
            if (weapon.fadeOut && sprite != null)
            {
                // Alev: büyür ve söner
                float k = 1f - Mathf.Clamp01(timer / life);
                transform.localScale = baseScale * Mathf.Lerp(1f, 2.2f, k);
                Color c = sprite.color;
                c.a = 1f - k * k;
                sprite.color = c;
            }
            if (weapon.feel == WeaponFeel.Bomb && sprite != null)
            {
                // Bomba fitili: silah rengi ile beyaz arasında yanıp söner, patlamaya yaklaştıkça hızlanır (GDD 0.42)
                float rate = Mathf.Lerp(5f, 18f, 1f - Mathf.Clamp01(timer / life));
                Color c = Mathf.FloorToInt((life - timer) * rate) % 2 == 0 ? weapon.DisplayColor : Color.white;
                c.a = sprite.color.a;
                sprite.color = c;
            }
            if (isMine && sprite != null)
            {
                // Mayın yanıp söner; avlanırken hızlı
                Color c = sprite.color;
                c.a = Mathf.FloorToInt(Time.time * (mineTarget != null ? 16f : 4f)) % 2 == 0 ? 1f : 0.5f;
                sprite.color = c;
            }
            if (isMine && UpdateHunterMine()) return;
            if (weapon.returnDistance > 0f) UpdateBoomerang();
            if (weapon.homingTurn > 0f) UpdateHoming();
            UpdateTrail();
        }

        if (timer > 0f) return;
        if (explosionRadius > 0f && !isMine) Explode();
        else Despawn();
    }

    // 0.68: mermi kare animasyonu (I paketi Bullet*.aseprite). Silahın bulletFrames'i dolarsa kareleri sırayla gösterir.
    private void AnimateBullet()
    {
        if (weapon == null || sprite == null || weapon.bulletFrames == null || weapon.bulletFrames.Length < 2) return;
        bulletAnim += Time.deltaTime;
        int f = Mathf.FloorToInt(bulletAnim / Mathf.Max(0.01f, weapon.bulletFrameTime));
        f %= weapon.bulletFrames.Length;
        if (weapon.bulletFrames[f] != null) sprite.sprite = weapon.bulletFrames[f];
    }

    // Silaha özel iz (GDD 0.41-0.42): Sniper ince beyaz çizgi, Buz Tüfeği seyrek buz kristalleri,
    // Bumerang dönen iz, Bomba fitil kıvılcımı, Roket duman izi
    private static readonly Color Smoke = new Color(0.62f, 0.62f, 0.62f);
    private Vector2 trailFrom;
    private float trailTick; // Bumerang ve Roket izi kare hızından bağımsız: sabit aralıkla
    private float bulletAnim; // 0.68: mermi kare animasyonu zamanı (I paketi çok kareli mermiler)
    private void UpdateTrail()
    {
        var fx = ArenaFx.Instance;
        Vector2 now = body.position;
        trailTick -= Time.deltaTime;
        if (fx != null && trailTick <= 0f)
        {
            trailTick = 1f / 60f;
            Vector2 back = body.linearVelocity.sqrMagnitude > 0.01f ? -body.linearVelocity.normalized : Vector2.zero;
            switch (weapon.feel)
            {
                case WeaponFeel.Boomerang:
                    fx.Chunk(now, Vector2.zero, weapon.DisplayColor, 0.3f, 0.15f, 900f, 0f, 9, 0.45f);
                    break;
                case WeaponFeel.Bomb:
                    if (UnityEngine.Random.value < 0.5f)
                        fx.Sparks(now + back * 0.2f, 1, Color.white, 2.5f, 0.12f, 0.05f);
                    break;
                case WeaponFeel.Rocket:
                    if (UnityEngine.Random.value < 0.8f)
                        fx.Puff(now + back * 0.3f, back * 0.6f + UnityEngine.Random.insideUnitCircle * 0.3f, Smoke, 0.15f, 0.5f, 0.45f, 0.5f);
                    break;
            }
        }
        if (fx != null && trailFrom != Vector2.zero)
        {
            if (weapon.feel == WeaponFeel.Sniper)
            {
                Vector2 d = now - trailFrom;
                int steps = Mathf.Min(8, Mathf.CeilToInt(d.magnitude / 0.12f));
                for (int i = 0; i < steps; i++)
                    fx.Chunk(trailFrom + d * (i / (float)steps), Vector2.zero, Color.white, 0.06f, 0.12f, 0f, 0f, 9, 0.8f);
            }
            else if (weapon.feel == WeaponFeel.Ice && UnityEngine.Random.value < 0.35f)
                fx.Chunk(now, UnityEngine.Random.insideUnitCircle * 0.6f, new Color32(0xD8, 0xEC, 0xFF, 0xFF), 0.07f, 0.3f, 360f, 2f, 9);
        }
        trailFrom = now;
    }

    private void UpdateBoomerang()
    {
        // 0.69: asılı kalırken daha hızlı döner ve etrafındaki düşmanları sık aralıkla vurur
        transform.Rotate(0, 0, (hoverTimer > 0f ? 1600f : 900f) * Time.deltaTime);
        if (hoverTimer > 0f)
        {
            body.linearVelocity = Vector2.zero;
            hoverTimer -= Time.deltaTime;
            hoverTick -= Time.deltaTime;
            if (hoverTick <= 0f)
            {
                hoverTick = HoverTickTime;
                float r = Mathf.Max(0.6f, sprite != null ? sprite.bounds.extents.x * 1.6f : 0.6f);
                foreach (var col in Physics2D.OverlapCircleAll(body.position, r, targetMask))
                    if (col.TryGetComponent(out IDamageable t)) Hit(t, (col.transform.position - transform.position).normalized);
            }
            if (hoverTimer <= 0f) StartReturn();
            return;
        }
        if (!returning && Vector2.Distance(body.position, origin) >= weapon.returnDistance)
        {
            if (weapon.hoverTime > 0f) { hoverTimer = weapon.hoverTime; hoverTick = 0f; }
            else StartReturn();
        }
        if (!returning || owner == null) return;
        Vector2 toOwner = (Vector2)owner.position - body.position;
        if (toOwner.magnitude < 0.5f)
        {
            if (WeaponFx.Instance != null) WeaponFx.Instance.BoomerangCatch(owner.position, weapon);
            Despawn();
            return;
        }
        body.linearVelocity = toOwner.normalized * speed * 1.2f;
    }

    const float HoverTickTime = 0.1f;

    private void StartReturn()
    {
        hoverTimer = 0f;
        returning = true;
        hitOnce.Clear(); // dönüşte aynı düşmana yeniden vurabilir
        timer = Mathf.Max(timer, 2f);
    }

    private void UpdateHoming()
    {
        homingRetarget -= Time.deltaTime;
        if (homingRetarget <= 0f || homingTarget == null || !homingTarget.gameObject.activeInHierarchy)
        {
            homingRetarget = 0.15f;
            homingTarget = Nearest(body.position, 9f, null)?.transform;
        }
        if (homingTarget == null) return;
        Vector2 v = body.linearVelocity;
        Vector2 want = ((Vector2)homingTarget.position - body.position).normalized * v.magnitude;
        float maxRad = weapon.homingTurn * Mathf.Deg2Rad * Time.deltaTime;
        Vector2 nv = Vector3.RotateTowards(v, want, maxRad, 0f);
        body.linearVelocity = nv;
        transform.rotation = Quaternion.Euler(0, 0, Mathf.Atan2(nv.y, nv.x) * Mathf.Rad2Deg);
    }

    private void OnTriggerEnter2D(Collider2D other)
    {
        if (!active) return;

        if (other.gameObject.layer == targetLayer && other.TryGetComponent(out IDamageable target))
        {
            if (explosionRadius > 0f)
            {
                Explode();
                return;
            }
            bool boomerang = weapon != null && weapon.returnDistance > 0f;
            if (boomerang && !hitOnce.Add(other)) return;
            // Bumerang dönüşte gidişte vurduğu düşmana değerse tok vuruş (GDD 0.42)
            // Havuzdan aynı collider'la yeniden çıkan başka bir düşman sayılmaz (SpawnSerial)
            int serial = target is Enemy te ? te.SpawnSerial : 0;
            bool second = boomerang && returning && outbound.TryGetValue(other, out int was) && was == serial;
            if (boomerang && !returning) outbound[other] = serial;
            if (second) Damage *= weapon.returnHitDamage;
            float baseDamage = Damage;
            Damage = baseDamage * RangeBonus() + MaxHealthBonus(target); // 0.69: Pompalı yakın, Sniper can oranlı
            Hit(target, body.linearVelocity);
            Damage = baseDamage;
            if (second) Damage /= weapon.returnHitDamage;
            if (second && target is Enemy be && WeaponFx.Instance != null) WeaponFx.Instance.BoomerangDouble(be, body.linearVelocity);
            if (weapon != null && weapon.chainCount > 0 && target is Enemy first) Chain(first, weapon, Damage, ShotId);
            // Delici mermi (Sniper, Alev, Bumerang) birkaç düşmandan geçer.
            if (--hitsLeft <= 0) Despawn();
        }
        else if (other.gameObject.layer == wallLayer || other.gameObject.layer == pitLayer)
        {
            // Renk bariyerinin katı gövdesi de "Pit" katmanında: bariyer kararını Wall katmanındaki tetikleyicisi verir
            if (other.gameObject.layer == pitLayer && other.GetComponentInParent<ColorBarrier>() != null) return;
            // Renk bariyeri (GDD 9.1): kendi rengindeki mermiyi geçirir
            if (other.TryGetComponent(out ColorBarrier barrier) && barrier.Lets(this)) return;
            // 0.67: çukur da duvar gibi mermiyi durdurur
            if (weapon != null && weapon.returnDistance > 0f)
            {
                if (!returning) StartReturn(); // Bumerang duvara çarpınca döner, dönüşte duvardan geçer
                return;
            }
            if (isMine) return;
            DropIce();
            if (explosionRadius > 0f) Explode();
            else Despawn();
        }
    }

    // 0.69: Pompalı: closeRange içinde tam bonus, iki katı mesafede bonus biter
    private float RangeBonus()
    {
        if (weapon == null || weapon.closeRange <= 0f || weapon.closeRangeBonus <= 1f) return 1f;
        float d = Vector2.Distance(body.position, origin);
        float k = 1f - Mathf.Clamp01((d - weapon.closeRange) / weapon.closeRange);
        return Mathf.Lerp(1f, weapon.closeRangeBonus, k);
    }

    // 0.69: Sniper: hedefin en yüksek canının bir oranı kadar ek hasar; Bekçi ve ara boss'ta dörtte biri, renk boss'unda yok
    private float MaxHealthBonus(IDamageable target)
    {
        if (weapon == null || weapon.maxHealthDamage <= 0f || !(target is Enemy e) || e is FinalBoss) return 0f; // boss canı sabit 9000: dışarıda
        bool tough = e.IsGuardian || e is MiniBoss;
        return e.MaxHealth * weapon.maxHealthDamage * (tough ? 0.25f : 1f);
    }

    // Renk bonusu: renkli mermi kendi rengindeki düşmana 1,5 kat vurur
    private void Hit(IDamageable target, Vector2 direction)
    {
        // Alev: düşmanı itmez (knockback 0), alevin içinde kalır
        Enemy.NoKnockback = weapon != null && weapon.knockback <= 0f;
        ApplyHit(target, Damage, colored, color, direction, weapon, ShotId, hitCount++);
        Enemy.NoKnockback = false;
        if (weapon == null) return;
        if (weapon.slowFactor < 1f && target is Enemy e) e.ApplySlow(weapon.slowFactor, weapon.slowTime);
        DropIce();
        if (weapon.knockback > 1f && target is Enemy k) k.Knock(direction, weapon.knockback);
        if (weapon.hitStop > 0f) HitStop.Freeze(weapon.hitStop);
    }

    // Buz Tüfeği: çarptığı yerde buz birikintisi (düşmana ya da duvara)
    private void DropIce()
    {
        if (weapon == null || weapon.icePatchRadius <= 0f || ArenaFx.Instance == null) return;
        ArenaFx.Instance.IcePatch(body.position, weapon.icePatchRadius, weapon.icePatchTime, weapon.icePatchSlow);
    }

    // Lazer ve sıçrama da kullanır
    public static void ApplyHit(IDamageable target, float damage, bool colored, EnemyColor color, Vector2 direction)
        => ApplyHit(target, damage, colored, color, direction, null, 0, 0);

    // weapon/shotId/pierceIndex: düşmana kimin vurduğunu yazar (WeaponFx efektleri)
    public static void ApplyHit(IDamageable target, float damage, bool colored, EnemyColor color, Vector2 direction,
        WeaponData weapon, int shotId, int pierceIndex)
    {
        Enemy.HitContext = new Enemy.HitInfo { weapon = weapon, shot = shotId, pierce = pierceIndex };
        ApplyHitCore(target, damage, colored, color, direction);
        Enemy.HitContext = default;
    }

    private static void ApplyHitCore(IDamageable target, float damage, bool colored, EnemyColor color, Vector2 direction)
    {
        if (colored && target is Enemy enemy && enemy.ColorType == color)
            enemy.TakeDamage(damage * Enemy.ColorBonus, direction, true);
        else
        {
            // Boss'lar temel silahtan tam hasar alır (GDD 11): kim vurduğunu bilsinler
            Enemy.BaseWeaponHit = !colored;
            target.TakeDamage(damage, direction);
            Enemy.BaseWeaponHit = false;
        }
    }

    // Şimşek: isabetten sonra en yakın düşmanlara sırayla sıçrar. Sıçramalar da zikzak çizgi (GDD 0.42).
    private static readonly HashSet<Enemy> chainHit = new HashSet<Enemy>();
    public static void Chain(Enemy first, WeaponData w, float damage, int shotId)
    {
        chainHit.Clear();
        chainHit.Add(first);
        Vector2 from = first.transform.position;
        var fx = ArenaFx.Instance;
        for (int i = 0; i < w.chainCount; i++)
        {
            Enemy next = Nearest(from, w.chainRange, chainHit);
            if (next == null) break;
            chainHit.Add(next);
            Vector2 to = next.transform.position;
            if (fx != null) fx.Zigzag(from, to, Color.white, w.DisplayColor, 0.06f, 0.1f, 0.25f);
            ApplyHit(next, damage, w.colored, w.color, to - from, w, shotId, i + 1);
            from = to;
        }
        chainHit.Clear();
    }

    private static Enemy Nearest(Vector2 point, float range, HashSet<Enemy> skip)
    {
        Enemy best = null;
        float bestD = range * range;
        foreach (var e in Enemy.Active)
        {
            if (!e.IsAlive || (skip != null && skip.Contains(e))) continue;
            float d = ((Vector2)e.transform.position - point).sqrMagnitude;
            if (d < bestD) { bestD = d; best = e; }
        }
        return best;
    }

    // 0.69: avcı mayın. true dönerse mayın bu karede patladı.
    private bool UpdateHunterMine()
    {
        if (chainTimer > 0f)
        {
            chainTimer -= Time.deltaTime;
            if (chainTimer <= 0f) { Explode(); return true; }
        }
        if (mineArm > 0f) { mineArm -= Time.deltaTime; return false; }
        if (mineTarget != null && !mineTarget.IsAlive) mineTarget = null;
        if (mineTarget == null)
        {
            body.linearVelocity = Vector2.zero;
            mineScan -= Time.deltaTime;
            if (mineScan > 0f) return false;
            mineScan = 0.1f;
            mineTarget = Nearest(body.position, MineHuntRange, null);
            if (mineTarget == null) return false;
        }
        Vector2 to = (Vector2)mineTarget.transform.position - body.position;
        if (to.magnitude < 0.45f) { Explode(); return true; }
        body.linearVelocity = to.normalized * MineHopSpeed;
        // Zıplama hissi: giderken şişip iner
        transform.localScale = baseScale * (1f + 0.35f * Mathf.Abs(Mathf.Sin(Time.time * 18f)));
        return false;
    }

    private void Explode()
    {
        if (!active) return;
        // 0.69: patlayan mayın yakındaki mayınları sırayla patlatır (zincir)
        if (isMine)
            foreach (var b in LivePlayer)
                if (b != this && b.active && b.isMine && b.chainTimer <= 0f
                    && Vector2.Distance(b.body.position, body.position) < MineChainRange)
                    b.chainTimer = MineChainDelay;
        Vector2 center = body.position;
        int hits = 0;
        foreach (var col in Physics2D.OverlapCircleAll(center, explosionRadius, targetMask))
            if (col.TryGetComponent(out IDamageable target))
            {
                Hit(target, (Vector2)col.transform.position - center);
                hits++;
            }
        // Silaha göre patlama imzası: şok dalgası, dışarı savurma, yanık izi (GDD 0.42)
        if (WeaponFx.Instance != null) WeaponFx.Instance.Explosion(center, explosionRadius, colored ? color.ToColor() : Color.white, hits, weapon);

        onExplode?.Invoke(center, explosionRadius, colored ? color.ToColor() : Color.white, hits);
        Despawn();
    }

    // Ömrü değiştirir (final boss'un mermileri bütün arenayı geçsin). Launch'tan sonra çağrılır.
    public void SetLifetime(float seconds) => timer = life = seconds;

    // Mayın sınırı aşılınca en eskisi sessizce kalkar
    public void Remove() => Despawn();

    // Havuz ya da sahne silinince statik listede ölü mermi kalmasın (düşmanlar listeyi okur)
    private void OnDestroy() => LivePlayer.Remove(this);

    private void Despawn()
    {
        // Aynı karede iki kez havuza dönmesin.
        if (!active) return;
        active = false;
        LivePlayer.Remove(this);
        transform.localScale = baseScale;
        if (sprite != null) { Color c = sprite.color; c.a = 1f; sprite.color = c; }
        release(this);
    }
}
