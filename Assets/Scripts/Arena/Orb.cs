using System;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Düşmanın düşürdüğü renkli orb (GDD 10).
// Oyuncu çekim yarıçapına girince ona doğru hızlanarak uçar ve toplanır.
public class Orb : MonoBehaviour
{
    [SerializeField] private float attractRadius = 1.5f; // GDD 5
    [SerializeField] private float startSpeed = 3f;
    [SerializeField] private float acceleration = 40f;
    [SerializeField] private float maxSpeed = 18f;
    [SerializeField] private float collectDistance = 0.3f;
    [SerializeField] private float scatterTime = 0.2f;

    public EnemyColor ColorType { get; private set; }

    private SpriteRenderer sprite;
    private Light2D glow; // hafif parıltı (GDD 14.1), varsa
    private Transform player;
    private Action<Orb> onCollect;
    private bool attracted;
    private float speed;
    private Vector2 scatterVelocity;
    private float scatterTimer;

    private void Awake()
    {
        sprite = GetComponent<SpriteRenderer>();
        glow = GetComponentInChildren<Light2D>();
    }

    // scatter: düşerken etrafa saçılma hızı (birden çok orb üst üste binmesin diye)
    public void Init(Vector2 position, Vector2 scatter, EnemyColor color, Transform target, Action<Orb> collect)
    {
        transform.position = position;
        ColorType = color;
        sprite.color = color.ToColor();
        if (glow != null) glow.color = color.ToColor();
        player = target;
        onCollect = collect;
        attracted = false;
        speed = 0f;
        scatterVelocity = scatter;
        scatterTimer = scatter == Vector2.zero ? 0f : scatterTime;
    }

    private void Update()
    {
        if (scatterTimer > 0f)
        {
            scatterTimer -= Time.deltaTime;
            transform.position += (Vector3)(scatterVelocity * Time.deltaTime);
        }

        if (player == null || !player.gameObject.activeInHierarchy) return;

        Vector2 toPlayer = player.position - transform.position;
        float distance = toPlayer.magnitude;

        if (!attracted && distance <= attractRadius)
        {
            attracted = true;
            speed = startSpeed;
        }
        if (!attracted) return;

        speed = Mathf.Min(maxSpeed, speed + acceleration * Time.deltaTime);
        float step = speed * Time.deltaTime;
        if (distance <= collectDistance || step >= distance)
        {
            onCollect(this);
            return;
        }
        transform.position += (Vector3)(toPlayer / distance * step);
    }
}
