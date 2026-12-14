using UnityEngine;

// Düşmanın Aseprite çizimini oynatır (GDD 14.5): önce döngü kareleri (yürüme ya da bekleme),
// ardından özel hareket kareleri (ateş, şişme, atılma; Enemy.ActionProgress'e göre).
// Çizim sağa bakar: oyuncu soldaysa aynalanır; atılma gibi hızlı harekette gittiği yöne bakar.
// Renk Enemy'den gelir (beyaz çizim boyanır).
[RequireComponent(typeof(SpriteRenderer))]
public class EnemySprite : MonoBehaviour
{
    [SerializeField] private Sprite[] frames;
    [SerializeField] private int loopCount = 1;
    [SerializeField] private float loopTime = 0.2f;
    [SerializeField] private int actionCount;

    private Enemy enemy;
    private SpriteRenderer sr;
    private Rigidbody2D body;
    private float timer;

    private void Awake()
    {
        enemy = GetComponent<Enemy>();
        sr = GetComponent<SpriteRenderer>();
        body = GetComponent<Rigidbody2D>();
    }

    // Havuzdan çıkan düşmanlar aynı karede adım atmasın
    private void OnEnable() => timer = Random.value * 10f;

    private void LateUpdate()
    {
        if (frames == null || frames.Length == 0 || enemy == null) return;

        float progress = enemy.ActionProgress;
        int f;
        if (progress >= 0f && actionCount > 0)
            f = loopCount + Mathf.Min(actionCount - 1, Mathf.FloorToInt(progress * actionCount));
        else
        {
            timer += Time.deltaTime;
            f = Mathf.FloorToInt(timer / loopTime) % Mathf.Max(1, loopCount);
        }
        if (f < frames.Length && frames[f] != null) sr.sprite = frames[f];

        float x = 0f;
        if (progress >= 0f && body != null && Mathf.Abs(body.linearVelocity.x) > 1f) x = body.linearVelocity.x;
        else if (enemy.Target != null) x = enemy.Target.position.x - transform.position.x;
        if (Mathf.Abs(x) > 0.05f) sr.flipX = x < 0f;
    }
}
