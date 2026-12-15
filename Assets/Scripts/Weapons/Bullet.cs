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
    private bool isMine;
    private float speed;
    private readonly HashSet<Collider2D> hitOnce = new HashSet<Collider2D>(); // Bumerang: gidişte ve dönüşte birer kez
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
        isMine = false;
        homingTarget = null;
        hitOnce.Clear();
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
    const float GlowSize = 1.6f, GlowAlpha = 0.22f;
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
            if (isMine && sprite != null)
            {
                // Mayın yanıp söner
                Color c = sprite.color;
                c.a = Mathf.FloorToInt(Time.time * 4f) % 2 == 0 ? 1f : 0.5f;
                sprite.color = c;
            }
            if (weapon.returnDistance > 0f) UpdateBoomerang();
            if (weapon.homingTurn > 0f) UpdateHoming();
            UpdateTrail();
        }

        if (timer > 0f) return;
        if (explosionRadius > 0f && !isMine) Explode();
        else Despawn();
    }

    // Silaha özel iz (GDD 0.41): Sniper ince beyaz çizgi, Buz Tüfeği seyrek buz kristalleri
    private Vector2 trailFrom;
    private void UpdateTrail()
    {
        var fx = ArenaFx.Instance;
        Vector2 now = body.position;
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
        transform.Rotate(0, 0, 900f * Time.deltaTime);
        if (!returning && Vector2.Distance(body.position, origin) >= weapon.returnDistance) StartReturn();
        if (!returning || owner == null) return;
        Vector2 toOwner = (Vector2)owner.position - body.position;
        if (toOwner.magnitude < 0.5f) { Despawn(); return; }
        body.linearVelocity = toOwner.normalized * speed * 1.2f;
    }

    private void StartReturn()
    {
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
            if (weapon != null && weapon.returnDistance > 0f && !hitOnce.Add(other)) return;
            Hit(target, body.linearVelocity);
            if (weapon != null && weapon.chainCount > 0 && target is Enemy first) Chain(first);
            // Delici mermi (Sniper, Alev, Bumerang) birkaç düşmandan geçer.
            if (--hitsLeft <= 0) Despawn();
        }
        else if (other.gameObject.layer == wallLayer)
        {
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

    // Şimşek: isabetten sonra en yakın düşmanlara sırayla sıçrar
    private void Chain(Enemy first)
    {
        var hit = new HashSet<Enemy> { first };
        Enemy from = first;
        for (int i = 0; i < weapon.chainCount; i++)
        {
            Enemy next = Nearest(from.transform.position, weapon.chainRange, hit);
            if (next == null) break;
            hit.Add(next);
            Vector2 dir = next.transform.position - from.transform.position;
            ArenaFx.Instance?.Flash(from.transform.position, next.transform.position, Color.Lerp(color.ToColor(), Color.white, 0.4f));
            ApplyHit(next, Damage, colored, color, dir, weapon, ShotId, 0);
            from = next;
        }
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

    private void Explode()
    {
        if (!active) return;
        Vector2 center = body.position;
        int hits = 0;
        foreach (var col in Physics2D.OverlapCircleAll(center, explosionRadius, targetMask))
            if (col.TryGetComponent(out IDamageable target))
            {
                Hit(target, (Vector2)col.transform.position - center);
                hits++;
            }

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
