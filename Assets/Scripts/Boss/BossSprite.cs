using UnityEngine;

// Boss'un Aseprite çizimini oynatır (GDD 14.5, aşama 4). Kareler sırayla: bekleme, saldırı, özel.
// Saldırı ve özel kareler FinalBoss.Pose'a göre seçilir; özel karelerde birden çok kare varsa
// PoseProgress'e göre ilerler (Çekirdek'in aşama değişimi), yoksa döngü olarak oynar.
// Boss'lar simetrik çizilir ve dönmez; renk FinalBoss'tan gelir (beyaz çizim boyanır).
// Etiketli çizim (yeni boss'lar, 16 Aralık): clipNames/clipStarts/clipLengths ile adlı hareketler.
// FinalBoss.NamedPose ("charge", "punch"...) o etiketi oynatır; yoksa "idle", sersemken "stun".
// 8 karelik ve FacingAngle veren hareket (Yarışçı'nın drive/boost) yöne göre kare seçer.
[RequireComponent(typeof(SpriteRenderer))]
public class BossSprite : MonoBehaviour
{
    [SerializeField] private Sprite[] frames;
    [SerializeField] private int idleCount = 2;
    [SerializeField] private int attackCount = 1;
    [SerializeField] private int specialCount;
    [SerializeField] private float idleTime = 0.4f;
    [SerializeField] private float attackTime = 0.15f;
    [SerializeField] private string[] clipNames;
    [SerializeField] private int[] clipStarts;
    [SerializeField] private int[] clipLengths;

    private FinalBoss boss;
    private SpriteRenderer sr;
    private float timer;
    private string lastPose;

    private void Awake()
    {
        boss = GetComponent<FinalBoss>();
        sr = GetComponent<SpriteRenderer>();
    }

    private int Clip(string name)
    {
        if (clipNames == null || name == null) return -1;
        for (int i = 0; i < clipNames.Length; i++) if (clipNames[i] == name) return i;
        return -1;
    }

    private void LateUpdate()
    {
        if (frames == null || frames.Length == 0 || boss == null) return;
        timer += Time.deltaTime;
        if (boss.ArtOverride != null) { sr.sprite = boss.ArtOverride; return; }
        if (clipNames != null && clipNames.Length > 0) { PlayClips(); return; }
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

    private void PlayClips()
    {
        string want = boss.NamedPose;
        if (boss.Pose == 2 && Clip("stun") >= 0) want = "stun";
        int c = Clip(want);
        if (c < 0) c = Clip(boss.IdleClip);
        if (c < 0) c = 0;
        if (clipNames[c] != lastPose) { lastPose = clipNames[c]; timer = 0f; }
        int len = Mathf.Max(1, clipLengths[c]);
        int k;
        float facing = boss.FacingAngle;
        if (len == 8 && !float.IsNaN(facing))
            k = ((Mathf.RoundToInt(Mathf.Repeat(facing, 360f) / 45f) % 8) + 8) % 8; // sağ, sağ-üst, üst ... sağ-alt
        else
            k = Mathf.FloorToInt(timer / (lastPose == boss.IdleClip ? idleTime : attackTime)) % len;
        int f = clipStarts[c] + k;
        if (f < frames.Length && frames[f] != null) sr.sprite = frames[f];
    }
}
