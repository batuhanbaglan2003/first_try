using UnityEngine;

// Bombacı Bekçisinin attığı bomba (GDD 8.1): düşeceği yer halkayla görünür, yere inince fitili yanar ve patlar.
// Yerdeyken vurulursa atan Bekçiye geri uçar, ona hasar verip sersemletir.
public class GuardianBomb : MonoBehaviour, IDamageable
{
    const float FlyTime = 0.7f, FlyHeight = 3f, FuseTime = 1.5f, Radius = 1.7f;
    const float ReturnSpeed = 20f, ReturnDamage = 0.05f; // Bekçinin en yüksek canının oranı
    enum State { Fly, Ground, Return }

    private static Sprite[] frames;
    private State state;
    private Enemy owner;
    private int ownerSerial;
    private Vector2 from, to;
    private float timer;
    private Color color;
    private SpriteRenderer body, ring;
    private CircleCollider2D hitbox;
    private static int playerMask;

    public static void Throw(Enemy owner, Vector2 to)
    {
        var fx = ArenaFx.Instance;
        if (fx == null) return;
        if (frames == null || frames.Length == 0 || frames[0] == null)
        {
            // 2 kare 20x20: fitilin kıvılcımı kısa ve uzun
            var sheet = Resources.Load<Texture2D>("GuardianBomb");
            if (sheet == null) return;
            frames = new Sprite[2];
            for (int i = 0; i < 2; i++) frames[i] = Sprite.Create(sheet, new Rect(i * 20, 0, 20, 20), new Vector2(0.5f, 0.45f), 16f);
        }
        var go = new GameObject("GuardianBomb") { layer = owner.gameObject.layer };
        var b = go.AddComponent<GuardianBomb>();
        b.Begin(fx, owner, to);
    }

    private void Begin(ArenaFx fx, Enemy thrower, Vector2 target)
    {
        if (playerMask == 0) playerMask = LayerMask.GetMask("Player");
        owner = thrower;
        ownerSerial = thrower.SpawnSerial;
        color = thrower.ColorType.ToColor();
        from = thrower.transform.position;
        to = target;
        transform.position = from;
        var rb = gameObject.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Kinematic;
        hitbox = gameObject.AddComponent<CircleCollider2D>();
        hitbox.isTrigger = true;
        hitbox.radius = 0.65f;
        hitbox.enabled = false;

        body = new GameObject("Body").AddComponent<SpriteRenderer>();
        body.transform.SetParent(transform, false);
        body.sprite = frames[0];
        body.sharedMaterial = thrower.BodySprite.sharedMaterial;
        body.sortingOrder = 9;
        ring = fx.MakeMarker(true, color, Radius, 2);
        ring.transform.position = to;
    }

    private void Update()
    {
        timer += Time.deltaTime;
        body.sprite = frames[Mathf.FloorToInt(Time.time * 10f) % 2];
        body.color = color;
        switch (state)
        {
            case State.Fly:
            {
                float k = Mathf.Clamp01(timer / FlyTime);
                transform.position = Vector2.Lerp(from, to, k);
                body.transform.localPosition = Vector3.up * (4f * FlyHeight * k * (1f - k));
                body.transform.Rotate(0f, 0f, -540f * Time.deltaTime);
                Shade(0.35f + 0.35f * k);
                if (k < 1f) break;
                state = State.Ground;
                timer = 0f;
                body.transform.localPosition = Vector3.zero;
                body.transform.rotation = Quaternion.identity;
                body.sortingOrder = 4;
                hitbox.enabled = true;
                ArenaFx.Instance?.Sparks(to, 5, color, 3f, 0.2f, 0.1f);
                break;
            }
            case State.Ground:
            {
                float k = timer / FuseTime;
                bool white = Mathf.FloorToInt(timer * Mathf.Lerp(4f, 16f, k)) % 2 == 0;
                body.color = white ? Color.white : color;
                body.transform.localScale = Vector3.one * (1f + 0.2f * k);
                Shade(white ? 0.9f : 0.5f);
                if (timer >= FuseTime) Burst(true);
                break;
            }
            case State.Return:
            {
                if (owner == null || !owner.IsAlive || owner.SpawnSerial != ownerSerial || timer > 2f) { Burst(false); break; }
                Vector2 goal = owner.transform.position;
                Vector2 at = Vector2.MoveTowards(transform.position, goal, ReturnSpeed * Time.deltaTime);
                transform.position = at;
                body.color = Color.white;
                body.transform.Rotate(0f, 0f, 900f * Time.deltaTime);
                if ((goal - at).sqrMagnitude > 0.8f * 0.8f) break;
                Vector2 dir = goal - from;
                Burst(false);
                owner.Stagger(owner.MaxHealth * ReturnDamage, dir);
                break;
            }
        }
    }

    private void Shade(float alpha)
    {
        if (ring == null) return;
        Color c = color;
        c.a = alpha;
        ring.color = c;
    }

    // Oyuncunun vuruşu: bomba geri döner
    public void TakeDamage(float amount, Vector2 hitDirection)
    {
        if (state != State.Ground) return;
        state = State.Return;
        timer = 0f;
        from = transform.position;
        hitbox.enabled = false;
        body.sortingOrder = 9;
        body.transform.localScale = Vector3.one;
        if (ring != null) Destroy(ring.gameObject);
        ArenaFx.Instance?.Sparks(from, 8, Color.white, 5f, 0.25f, 0.12f);
        Sfx.Play(Sfx.Lib?.hit, 0.8f);
    }

    private void Burst(bool hurts)
    {
        Vector2 at = transform.position;
        if (hurts)
            foreach (var hit in Physics2D.OverlapCircleAll(at, Radius, playerMask))
                if (hit.TryGetComponent(out PlayerHealth p)) p.TakeHit(PlayerHealth.MineHp, (Vector2)hit.transform.position - at);
        ArenaFx.Instance?.Explosion(at, Radius, color, 0.12f);
        Destroy(gameObject);
        enabled = false;
    }

    private void OnDestroy()
    {
        if (ring != null) Destroy(ring.gameObject);
    }
}
