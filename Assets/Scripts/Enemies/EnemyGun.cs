using UnityEngine;

// Düşmanın ayrı çizilmiş namlusu (0.33): Nişancı ve Yörüngeci. Namlu gövdenin ortasından döner,
// düşmanın nişan noktasına (Enemy.AimPoint) bakar, ateşte geri teper. Rengi ve görünürlüğü gövdeden alır.
public class EnemyGun : MonoBehaviour
{
    [SerializeField] private SpriteRenderer gun;
    [SerializeField] private float turnSpeed = 400f; // derece/sn
    [SerializeField] private float kick = 0.15f;     // ateşte geri tepme (birim)

    private Enemy enemy;
    private SpriteRenderer body;
    private float angle;
    private float recoil;

    // Nişancı ve Yörüngeci ateşe hazırlanırken: gövde çöker, namlu geri çekilir, ağzında ışık büyür
    const float Pixel = 1f / 16f;
    const float ChargePull = 3f * Pixel, ChargeDrop = 2f * Pixel, MuzzleDistance = 11f * Pixel, OrbiterMuzzle = 9.5f * Pixel;
    private SpriteRenderer glow;
    private static Sprite[] glowSprites; // küçük, büyük

    private void Awake()
    {
        enemy = GetComponent<Enemy>();
        body = GetComponent<SpriteRenderer>();
        if (enemy != null) enemy.Fired += OnFired;
        if (enemy is Shooter or Orbiter && gun != null)
        {
            glow = new GameObject("MuzzleGlow").AddComponent<SpriteRenderer>();
            glow.transform.SetParent(gun.transform, false);
            glow.transform.localPosition = new Vector3(enemy is Orbiter ? OrbiterMuzzle : MuzzleDistance, 0f, 0f);
            glow.sharedMaterial = gun.sharedMaterial;
            glow.sortingLayerID = gun.sortingLayerID;
            glow.sortingOrder = gun.sortingOrder + 1;
            glow.enabled = false;
        }
    }

    private static Sprite Glow(int index)
    {
        if (glowSprites == null || glowSprites[0] == null) glowSprites = new[] { MakeGlow(3), MakeGlow(5) };
        return glowSprites[index];
    }

    // Köşeleri kırpılmış küçük kare
    private static Sprite MakeGlow(int size)
    {
        var tex = new Texture2D(size, size, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point };
        for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
                tex.SetPixel(x, y, (x == 0 || x == size - 1) && (y == 0 || y == size - 1) ? Color.clear : Color.white);
        tex.Apply();
        return Sprite.Create(tex, new Rect(0, 0, size, size), new Vector2(0.5f, 0.5f), 16f);
    }

    private void OnDestroy()
    {
        if (enemy != null) enemy.Fired -= OnFired;
    }

    private void OnEnable()
    {
        recoil = 0f;
        if (enemy != null && enemy.Target != null) angle = AngleTo(enemy.AimPoint);
    }

    private void OnFired() => recoil = kick;

    private float AngleTo(Vector2 point)
    {
        Vector2 d = point - (Vector2)transform.position;
        return Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg;
    }

    private void LateUpdate()
    {
        if (gun == null || enemy == null) return;
        if (enemy.Target != null) angle = Mathf.MoveTowardsAngle(angle, AngleTo(enemy.AimPoint), turnSpeed * Time.deltaTime);
        float rad = angle * Mathf.Deg2Rad;
        Vector2 dir = new Vector2(Mathf.Cos(rad), Mathf.Sin(rad));
        recoil = Mathf.MoveTowards(recoil, 0f, kick * 6f * Time.deltaTime);
        var t = gun.transform;
        t.localRotation = Quaternion.Euler(0f, 0f, angle);
        float charge = glow != null && !enemy.IsGuardian ? enemy.WarnProgress : -1f;
        bool charging = charge >= 0f && body.enabled;
        Vector2 offset = -dir * recoil;
        if (charging) offset += -dir * (ChargePull * charge) + Vector2.down * (enemy is Orbiter ? 0f : ChargeDrop); // Yörüngeci havada, çökmez
        t.localPosition = offset;
        if (glow != null)
        {
            glow.enabled = charging;
            if (charging)
            {
                glow.sprite = Glow(charge < 0.5f ? 0 : 1);
                glow.color = Color.Lerp(body.color, Color.white, 0.5f);
            }
        }
        gun.flipY = dir.x < 0f;              // sola bakarken gölgesi altta kalsın
        gun.color = body.color;
        gun.enabled = body.enabled;
    }
}
