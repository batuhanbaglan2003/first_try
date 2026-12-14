using UnityEngine;

// Boss'un Aseprite çizimini oynatır (GDD 14.5, aşama 4). Kareler sırayla: bekleme, saldırı, özel.
// Saldırı ve özel kareler FinalBoss.Pose'a göre seçilir; özel karelerde birden çok kare varsa
// PoseProgress'e göre ilerler (Çekirdek'in aşama değişimi), yoksa döngü olarak oynar.
// Boss'lar simetrik çizilir ve dönmez; renk FinalBoss'tan gelir (beyaz çizim boyanır).
[RequireComponent(typeof(SpriteRenderer))]
public class BossSprite : MonoBehaviour
{
    [SerializeField] private Sprite[] frames;
    [SerializeField] private int idleCount = 2;
    [SerializeField] private int attackCount = 1;
    [SerializeField] private int specialCount;
    [SerializeField] private float idleTime = 0.4f;
    [SerializeField] private float attackTime = 0.15f;

    private FinalBoss boss;
    private SpriteRenderer sr;
    private float timer;

    private void Awake()
    {
        boss = GetComponent<FinalBoss>();
        sr = GetComponent<SpriteRenderer>();
    }

    private void LateUpdate()
    {
        if (frames == null || frames.Length == 0 || boss == null) return;
        timer += Time.deltaTime;
        int pose = boss.Pose;
        if (pose == 2 && specialCount == 0) pose = attackCount > 0 ? 1 : 0; // özel çizimi yoksa saldırı çizimi
        int f;
        if (pose == 1 && attackCount > 0)
            f = idleCount + Mathf.FloorToInt(timer / attackTime) % attackCount;
        else if (pose == 2)
            f = idleCount + attackCount + Mathf.Min(specialCount - 1, Mathf.FloorToInt(boss.PoseProgress * specialCount));
        else
            f = Mathf.FloorToInt(timer / idleTime) % Mathf.Max(1, idleCount);
        if (f < frames.Length && frames[f] != null) sr.sprite = frames[f];
    }
}
