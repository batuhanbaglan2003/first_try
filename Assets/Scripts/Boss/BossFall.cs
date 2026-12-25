using UnityEngine;
using UnityEngine.Rendering.Universal;

// Yenilen boss'un yıkılışı (GDD 11.4): Dev devrilir, Vezir satranç taşı gibi yatar, Yarışçı bitiş çizgisinde durur,
// Mantar ezilir ve yenisi çıkar. Vezir'in piyonu da buradan. Çizim Resources/BossFall.png (boss_yenilme.py).
public class BossFall : MonoBehaviour
{
    public const int Pawn = 4;
    const int W = 80, H = 64, Rows = 5;
    const float FirstTime = 0.4f, FrameTime = 0.17f, FadeTime = 0.3f;

    static readonly int[] Counts = { 6, 6, 6, 6, 4 };
    static readonly int[] LandAt = { 4, 4, 4, 3, 2 };          // yere vurduğu kare
    static readonly float[] PivotY = { 25f, 25f, 36f, 25f, 13f }; // savaştaki çizimle aynı yerde dursun
    private static readonly Sprite[,] cells = new Sprite[Rows, 6];

    private SpriteRenderer sr;
    private int row, frame;
    private float timer, hold;

    // hold: son karenin yerde kalma süresi, eksi ise sahne bitene kadar
    public static void Play(SpriteRenderer source, int row, Color color, float hold)
    {
        var go = new GameObject("BossFall");
        go.transform.position = source.transform.position;
        go.transform.localScale = Vector3.one * Mathf.Abs(source.transform.lossyScale.y);
        var fall = go.AddComponent<BossFall>();
        fall.sr = go.AddComponent<SpriteRenderer>();
        fall.sr.sharedMaterial = source.sharedMaterial;
        fall.sr.sortingLayerID = source.sortingLayerID;
        fall.sr.sortingOrder = source.sortingOrder;
        fall.sr.color = color;
        fall.row = row;
        fall.hold = hold;
        fall.timer = row == Pawn ? FrameTime : FirstTime;
        fall.sr.sprite = Cell(row, 0);
        var glow = source.GetComponentInChildren<Light2D>(true); // boss'un ışığı yıkılırken de yeri aydınlatsın
        if (glow != null)
        {
            var light = Instantiate(glow, go.transform);
            light.transform.localPosition = Vector3.zero;
            light.gameObject.SetActive(true);
            light.color = color;
        }
    }

    private static Sprite Cell(int row, int i)
    {
        if (cells[row, i] != null) return cells[row, i];
        var sheet = Resources.Load<Texture2D>("BossFall");
        return cells[row, i] = Sprite.Create(sheet, new Rect(i * W, (Rows - 1 - row) * H, W, H), new Vector2(0.5f, PivotY[row] / H), 16f, 0, SpriteMeshType.FullRect);
    }

    private void Update()
    {
        timer -= Time.deltaTime;
        if (frame < Counts[row] - 1)
        {
            if (timer > 0f) return;
            frame++;
            sr.sprite = Cell(row, frame);
            timer = frame == Counts[row] - 2 ? FrameTime * 2.5f : FrameTime;
            if (frame == LandAt[row] && row != Pawn)
            {
                CameraShake.Shake(0.3f, 0.25f);
                Sfx.Play(Sfx.Lib?.bodyFall, 0.9f);
            }
            if (frame == Counts[row] - 1) timer = hold;
            return;
        }
        if (hold < 0f || timer > 0f) return;
        Color c = sr.color;
        c.a = 1f + timer / FadeTime;
        sr.color = c;
        if (c.a <= 0f) Destroy(gameObject);
    }
}
