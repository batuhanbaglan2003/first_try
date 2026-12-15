using UnityEngine;

// Daralan arena özel raundu (GDD 0.43): arenanın kenarından içeri parlayan bir sınır kapanır, alan ~%60'ına iner,
// raund bitince geri açılır. Önce 1,5 sn yanıp söner (uyarı). Sınırın dışında kalan oyuncu hasar alır ve içeri itilir;
// düşmanlar içeri itilir, hasar almaz. Duvar blokları yerinde kalır: sınır sadece görsel çizgi ve itme alanıdır.
public class ArenaShrink : MonoBehaviour
{
    static readonly Vector2 Full = new Vector2(32f, 20f); // arena iç alanının yarısı
    const float TargetScale = 0.775f;  // her kenar: 0,775² ≈ alan %60
    const float WarnTime = 1.5f, CloseTime = 4f, OpenTime = 1f;
    const float HurtEvery = 0.6f, PushEvery = 0.1f, EnemyPushEvery = 0.45f, LineWidth = 0.15f;

    enum State { Off, Warn, Closing, Closed, Opening }

    static ArenaShrink instance;
    private State state;
    private float timer, hurtTimer, pushTimer, enemyPushTimer;
    private Vector2 half = Full, openFrom;
    private readonly SpriteRenderer[] lines = new SpriteRenderer[4];
    private PlayerHealth playerHealth;
    private PlayerController playerController;

    // Sınır etkinse (uyarı dahil) ve şu anki yarı boyutu. WaveSpawner yeni düşmanları bunun içinde çıkarır.
    public static bool Active => instance != null && instance.state != State.Off;
    public static Vector2 Half => instance != null && instance.state != State.Off ? instance.half : Full;

    private void Awake() => instance = this;
    private void OnDestroy() { if (instance == this) instance = null; }

    public void Begin()
    {
        if (playerHealth == null) playerHealth = FindAnyObjectByType<PlayerHealth>();
        if (playerHealth != null && playerController == null) playerHealth.TryGetComponent(out playerController);
        state = State.Warn;
        timer = 0f;
        half = Full;
        hurtTimer = pushTimer = enemyPushTimer = 0f;
    }

    // Raund bitti (ya da tur bitti): sınır geri açılır
    public void End()
    {
        if (state == State.Off || state == State.Opening) return;
        if (state == State.Warn) { Hide(); return; }
        state = State.Opening;
        timer = 0f;
        openFrom = half;
    }

    private void Update()
    {
        if (state == State.Off) return;
        timer += Time.deltaTime;
        float alpha = 0.85f;
        switch (state)
        {
            case State.Warn:
                alpha = Mathf.FloorToInt(timer * 10f) % 2 == 0 ? 0.9f : 0.25f;
                if (timer >= WarnTime) { state = State.Closing; timer = 0f; }
                break;
            case State.Closing:
            {
                float k = Mathf.Clamp01(timer / CloseTime);
                half = Vector2.Lerp(Full, Full * TargetScale, k * k * (3f - 2f * k));
                if (k >= 1f) state = State.Closed;
                break;
            }
            case State.Closed:
                alpha = 0.75f + 0.15f * Mathf.Sin(timer * 6f);
                break;
            case State.Opening:
            {
                float k = Mathf.Clamp01(timer / OpenTime);
                half = Vector2.Lerp(openFrom, Full, k);
                alpha = 0.85f * (1f - k);
                if (k >= 1f) { Hide(); return; }
                break;
            }
        }
        DrawLines(alpha);
        if (state == State.Closing || state == State.Closed) Push();
    }

    // Sınırın dışındakiler içeri itilir; oyuncu ayrıca hasar alır
    private void Push()
    {
        pushTimer -= Time.deltaTime;
        hurtTimer -= Time.deltaTime;
        enemyPushTimer -= Time.deltaTime;
        // Düşmanlar seyrek itilir (arada kendi yollarını bulsunlar). Yön: ortaya giden yol haritası,
        // böylece sınırdaki bir bloğun arkasına sıkışmazlar; yol yoksa düz içeri.
        if (enemyPushTimer <= 0f)
        {
            enemyPushTimer = EnemyPushEvery;
            foreach (var e in Enemy.Active)
                if (e.IsAlive && Outside(e.transform.position, 0.4f, out Vector2 dir))
                {
                    Vector2 path = FlowField.Direction(e.transform.position, Vector2.zero);
                    e.Knock(path != Vector2.zero ? path : dir, 1f);
                }
        }
        if (pushTimer > 0f) return;
        pushTimer = PushEvery;

        if (playerHealth != null && Outside(playerHealth.transform.position, 0.3f, out Vector2 inward))
        {
            if (playerController != null) playerController.Recoil(inward * 6f);
            if (hurtTimer <= 0f)
            {
                hurtTimer = HurtEvery;
                playerHealth.TakeHit(PlayerHealth.ContactHp, inward);
            }
        }
    }

    private bool Outside(Vector2 p, float margin, out Vector2 inward)
    {
        Vector2 clamped = new Vector2(Mathf.Clamp(p.x, -half.x + margin, half.x - margin), Mathf.Clamp(p.y, -half.y + margin, half.y - margin));
        inward = clamped - p;
        if (inward.sqrMagnitude < 0.0001f) return false;
        inward.Normalize();
        return true;
    }

    private void DrawLines(float alpha)
    {
        var fx = ArenaFx.Instance;
        if (fx == null) return;
        Color c = new Color(1f, 1f, 1f, alpha);
        for (int i = 0; i < 4; i++)
        {
            if (lines[i] == null) lines[i] = fx.MakeLine(c, LineWidth, 20);
            lines[i].gameObject.SetActive(true);
            lines[i].color = c;
        }
        float x = half.x, y = half.y;
        ArenaFx.PlaceLine(lines[0], new Vector2(-x, y), new Vector2(x, y), LineWidth);
        ArenaFx.PlaceLine(lines[1], new Vector2(-x, -y), new Vector2(x, -y), LineWidth);
        ArenaFx.PlaceLine(lines[2], new Vector2(-x, -y), new Vector2(-x, y), LineWidth);
        ArenaFx.PlaceLine(lines[3], new Vector2(x, -y), new Vector2(x, y), LineWidth);
    }

    private void Hide()
    {
        state = State.Off;
        half = Full;
        foreach (var l in lines) if (l != null) l.gameObject.SetActive(false);
    }
}
