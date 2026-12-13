using System;
using UnityEngine;

// Mermi (oyuncunun ve düşmanların). Havuzdan alınır, süresi dolunca ya da duvara çarpınca havuza döner.
[RequireComponent(typeof(Rigidbody2D))]
public class Bullet : MonoBehaviour
{
    [SerializeField] private float lifetime = 1.5f; // GDD 6
    [SerializeField] private string targetLayerName = "Enemy"; // kime hasar verir

    private Rigidbody2D body;
    private Action<Bullet> release;
    private float timer;
    private bool active;
    private int wallLayer;
    private int targetLayer;
    private int hitsLeft;

    public float Damage { get; private set; }

    private void Awake()
    {
        body = GetComponent<Rigidbody2D>();
        wallLayer = LayerMask.NameToLayer("Wall");
        targetLayer = LayerMask.NameToLayer(targetLayerName);
    }

    public void Launch(Vector2 position, Vector2 direction, float speed, float damage, Action<Bullet> releaseToPool, int maxHits = 1)
    {
        float angle = Mathf.Atan2(direction.y, direction.x) * Mathf.Rad2Deg;
        transform.SetPositionAndRotation(position, Quaternion.Euler(0, 0, angle));
        body.position = position;
        body.linearVelocity = direction.normalized * speed;

        Damage = damage;
        release = releaseToPool;
        timer = lifetime;
        hitsLeft = Mathf.Max(1, maxHits);
        active = true;
    }

    private void Update()
    {
        timer -= Time.deltaTime;
        if (timer <= 0f) Despawn();
    }

    private void OnTriggerEnter2D(Collider2D other)
    {
        if (!active) return;

        if (other.gameObject.layer == targetLayer && other.TryGetComponent(out IDamageable target))
        {
            target.TakeDamage(Damage, body.linearVelocity);
            // Delici mermi (Sniper) birkaç düşmandan geçer.
            if (--hitsLeft <= 0) Despawn();
        }
        else if (other.gameObject.layer == wallLayer)
        {
            Despawn();
        }
    }

    private void Despawn()
    {
        // Aynı karede iki kez havuza dönmesin.
        if (!active) return;
        active = false;
        release(this);
    }
}
