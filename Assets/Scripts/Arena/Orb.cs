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
    [SerializeField] private SpriteRenderer ring;   // büyük orb'un ince halkası (değer 10 ve üstü)
    [SerializeField] private Transform orbiter;     // dev orb'un etrafında dönen parça (değer 25)
    [SerializeField] private float orbiterSpeed = 240f;

    public EnemyColor ColorType { get; private set; }
    public int Value { get; private set; } = 1; // dalgaya göre 1, 3, 10, 25 (GDD 9.3)

    // Çekim yükseltmesi (GDD 7.3): bütün orb'ların çekim yarıçapına eklenir. PlayerLoadout ayarlar.
    public static float RadiusBonus { get; set; }

    // Raund arası gibi durumlarda orb'u uzaktan da oyuncuya çeker.
    public void Attract()
    {
        if (attracted) return;
        attracted = true;
        speed = startSpeed;
    }

    private SpriteRenderer sprite;
    private Light2D glow; // hafif parıltı (GDD 14.1), varsa
    private Transform player;
    private Action<Orb> onCollect;
    private bool attracted;
    private float speed;
    private Vector2 scatterVelocity;
    private float scatterTimer;
    private Vector3 baseScale;
    private float baseGlow;

    private void Awake()
    {
        sprite = GetComponent<SpriteRenderer>();
        glow = GetComponentInChildren<Light2D>();
        baseScale = transform.localScale;
        if (glow != null) baseGlow = glow.intensity;
    }

    // scatter: düşerken etrafa saçılma hızı (birden çok orb üst üste binmesin diye)
    // value: orb'un değeri. Büyük değerli orb daha iri ve daha parlak görünür.
    public void Init(Vector2 position, Vector2 scatter, EnemyColor color, int value, Transform target, Action<Orb> collect)
    {
        transform.position = position;
        ColorType = color;
        Value = value;
        float size = value >= 25 ? 1.75f : value >= 10 ? 1.5f : value >= 3 ? 1.25f : 1f; // 8, 10, 12, 14 piksel
        transform.localScale = baseScale * size;
        if (glow != null) glow.intensity = baseGlow * (value >= 25 ? 2.5f : value >= 10 ? 2f : value >= 3 ? 1.4f : 1f);
        // GDD 9.3: büyük orb'da ince halka, dev orb'da dönen halka
        if (ring != null)
        {
            ring.gameObject.SetActive(value >= 10);
            Color rc = color.ToColor();
            rc.a = 0.7f;
            ring.color = rc;
        }
        if (orbiter != null)
        {
            orbiter.gameObject.SetActive(value >= 25);
            var os = orbiter.GetComponentInChildren<SpriteRenderer>();
            if (os != null) os.color = Color.Lerp(color.ToColor(), Color.white, 0.5f);
        }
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
        if (orbiter != null && orbiter.gameObject.activeSelf)
            orbiter.Rotate(0f, 0f, orbiterSpeed * Time.deltaTime);
        if (ring != null && ring.gameObject.activeSelf)
        {
            float pulse = 1f + 0.08f * Mathf.Sin(Time.time * 6f);
            ring.transform.localScale = Vector3.one * 1.7f * pulse;
        }

        if (scatterTimer > 0f)
        {
            scatterTimer -= Time.deltaTime;
            transform.position += (Vector3)(scatterVelocity * Time.deltaTime);
        }

        if (player == null || !player.gameObject.activeInHierarchy) return;

        Vector2 toPlayer = player.position - transform.position;
        float distance = toPlayer.magnitude;

        if (!attracted && distance <= attractRadius + RadiusBonus)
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
