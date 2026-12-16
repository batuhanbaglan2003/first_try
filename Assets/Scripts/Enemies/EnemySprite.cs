using UnityEngine;

// Düşmanın Aseprite çizimini oynatır (GDD 14.5): önce döngü kareleri (yürüme ya da bekleme),
// ardından özel hareket kareleri (ateş, şişme, atılma; Enemy.ActionProgress'e göre).
// Çizim sağa bakar: oyuncu soldaysa aynalanır; atılma gibi hızlı harekette gittiği yöne bakar.
// Renk Enemy'den gelir (beyaz çizim boyanır).
[RequireComponent(typeof(SpriteRenderer))]
public class EnemySprite : MonoBehaviour
{
    [SerializeField] private Sprite[] frames;
    [SerializeField] private Sprite[] guardianFrames;
    [SerializeField] private Sprite normalGun;
    [SerializeField] private Sprite guardianGun;
    [SerializeField] private SpriteRenderer gunRenderer;
    [SerializeField] private int loopCount = 1;
    [SerializeField] private float loopTime = 0.2f;
    [SerializeField] private int actionCount;
    [SerializeField] private int directions = 1;  // 3: yan, ön (aşağı), arka (yukarı) kare takımları sırayla (0.34)
    [SerializeField] private bool rotateToFacing; // yukarıdan çizilmiş araç (Atılan): aynalanmaz, gittiği/baktığı yöne döner (0.33)
    const float TurnSpeed = 540f;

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
        if (enemy == null) return;
        bool useGuardian = enemy.IsGuardian && guardianFrames != null && guardianFrames.Length > 0;
        var activeFrames = useGuardian ? guardianFrames : frames;
        if (activeFrames == null || activeFrames.Length == 0) return;

        if (gunRenderer != null && guardianGun != null && normalGun != null)
        {
            var wantGun = useGuardian ? guardianGun : normalGun;
            if (gunRenderer.sprite != wantGun) gunRenderer.sprite = wantGun;
        }

        float progress = enemy.ActionProgress;
        int f;
        if (progress >= 0f && actionCount > 0)
            f = loopCount + Mathf.Min(actionCount - 1, Mathf.FloorToInt(progress * actionCount));
        else
        {
            timer += Time.deltaTime;
            f = Mathf.FloorToInt(timer / loopTime) % Mathf.Max(1, loopCount);
        }
        // Yön: oyuncuya göre (atılma gibi hızlı harekette gittiği yöne). Dikey ağır basarsa ön ya da arka çizim
        Vector2 look = Vector2.zero;
        if (progress >= 0f && body != null && body.linearVelocity.sqrMagnitude > 1f) look = body.linearVelocity;
        else if (enemy.Target != null) look = (Vector2)enemy.Target.position - (Vector2)transform.position;
        int activeDirs = useGuardian ? 1 : directions;
        int dir = 0;
        if (activeDirs >= 3 && Mathf.Abs(look.y) > Mathf.Abs(look.x) * 1.2f) dir = look.y < 0f ? 1 : 2;
        f += dir * (loopCount + actionCount);
        if (f < activeFrames.Length && activeFrames[f] != null) sr.sprite = activeFrames[f];

        if (rotateToFacing)
        {
            Vector2 face = Vector2.zero;
            if (body != null && body.linearVelocity.sqrMagnitude > 4f) face = body.linearVelocity;
            else if (enemy.Target != null) face = (Vector2)enemy.Target.position - (Vector2)transform.position;
            if (face.sqrMagnitude > 0.01f && body != null)
            {
                float want = Mathf.Atan2(face.y, face.x) * Mathf.Rad2Deg;
                body.rotation = Mathf.MoveTowardsAngle(body.rotation, want, TurnSpeed * Time.deltaTime);
            }
            sr.flipX = false;
            return;
        }

        if (dir != 0) { sr.flipX = false; return; }   // ön ve arka çizim simetrik
        float x = 0f;
        if (progress >= 0f && body != null && Mathf.Abs(body.linearVelocity.x) > 1f) x = body.linearVelocity.x;
        else if (enemy.Target != null) x = enemy.Target.position.x - transform.position.x;
        if (Mathf.Abs(x) > 0.05f) sr.flipX = x < 0f;
    }
}
