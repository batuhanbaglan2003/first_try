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
    // Yeni hareketler (16 Aralık): yön başına kare takımları (yan, ön, arka sırayla; yön yoksa sadece yan)
    [SerializeField] private Sprite[] hitFrames;    // vurulma (yön başına 1)
    [SerializeField] private Sprite[] warnFrames;   // saldırı hazırlığı (yön başına warnCount)
    [SerializeField] private int warnCount;
    [SerializeField] private Sprite[] specialFrames; // özel hareket (yön başına specialCount)
    [SerializeField] private int specialCount;
    [SerializeField] private Sprite[] deathFrames;  // ölüm (yan)
    [SerializeField] private Sprite[] guardianHitFrames;
    [SerializeField] private Sprite[] guardianDeathFrames;
    [SerializeField] private Sprite[] guardianWarnFrames;    // 0.68: bekçi hazırlık kareleri
    [SerializeField] private int guardianWarnCount;
    [SerializeField] private Sprite[] guardianSpecialFrames; // 0.68: bekçi özel hareket (lunge/block)
    [SerializeField] private int guardianSpecialCount;
    const float HitShow = 0.12f;

    // Ölüm kareleri (ArenaFx oynatır). Bekçiyse Bekçi'ninki.
    public Sprite[] DeathFrames => enemy != null && enemy.IsGuardian && guardianDeathFrames != null && guardianDeathFrames.Length > 0
        ? guardianDeathFrames : deathFrames;
    const float TurnSpeed = 540f;

    private Enemy enemy;
    private SpriteRenderer sr;
    private Rigidbody2D body;
    private float timer;
    private bool warnTinted;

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
        // 0.69: Bekçi çiziminde yön satırları yoksa tek yön (yoksa kare dizinin dışına taşıp donuyordu)
        int activeDirs = directions;
        if (useGuardian && activeFrames.Length < (loopCount + actionCount) * 3) activeDirs = 1;
        int dir = 0;
        if (activeDirs >= 3 && Mathf.Abs(look.y) > Mathf.Abs(look.x) * 1.2f) dir = look.y < 0f ? 1 : 2;
        f += dir * (loopCount + actionCount);
        Sprite pick = f < activeFrames.Length ? activeFrames[f] : null;
        // Vurulma ve saldırı hazırlığı kareleri (varsa) döngü karesinin yerine geçer
        var hits = useGuardian ? guardianHitFrames : hitFrames;
        if (Time.time - enemy.HitTime < HitShow && hits != null && hits.Length > 0)
            { var h = hits[Mathf.Min(dir, hits.Length - 1)]; if (h != null) pick = h; }
        else if (enemy.SpecialPose)
        {
            var special = useGuardian ? guardianSpecialFrames : specialFrames;
            int sc = useGuardian ? guardianSpecialCount : specialCount;
            if (sc > 0 && special != null)
            {
                int d = special.Length >= sc * (dir + 1) ? dir : 0;
                int k = Mathf.FloorToInt(Time.time * 10f) % sc;
                { int si = d * sc + k; if (si < special.Length && special[si] != null) pick = special[si]; }
            }
        }
        else if (progress < 0f && enemy.WarnProgress >= 0f)
        {
            var warn = useGuardian ? guardianWarnFrames : warnFrames;
            int wc = useGuardian ? guardianWarnCount : warnCount;
            if (wc > 0 && warn != null)
            {
                int d = warn.Length >= wc * (dir + 1) ? dir : 0;
                int k = Mathf.Min(wc - 1, Mathf.FloorToInt(Time.time * 12f) % wc);
                { int wi = d * wc + k; if (wi < warn.Length && warn[wi] != null) pick = warn[wi]; }
            }
        }
        if (pick != null) sr.sprite = pick;

        // 0.69 (Paket 8): saldırı hazırlığı belirgin: gövde beyaza doğru yanıp söner, saldırı yaklaştıkça hızlanır
        float wp = enemy.WarnProgress;
        bool warning = wp >= 0f && Time.time - enemy.HitTime >= HitShow;
        if (warning)
        {
            float pulse = 0.5f + 0.5f * Mathf.Sin(Time.time * Mathf.Lerp(14f, 40f, wp));
            sr.color = Color.Lerp(enemy.RestColor(), Color.white, Mathf.Lerp(0.25f, 0.7f, wp) * pulse);
            warnTinted = true;
        }
        else if (warnTinted)
        {
            sr.color = enemy.RestColor();
            warnTinted = false;
        }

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
