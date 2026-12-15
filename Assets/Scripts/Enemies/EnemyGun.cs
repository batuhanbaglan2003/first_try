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

    private void Awake()
    {
        enemy = GetComponent<Enemy>();
        body = GetComponent<SpriteRenderer>();
        if (enemy != null) enemy.Fired += OnFired;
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
        t.localPosition = -(Vector3)(dir * recoil);
        gun.flipY = dir.x < 0f;              // sola bakarken gölgesi altta kalsın
        gun.color = body.color;
        gun.enabled = body.enabled;
    }
}
