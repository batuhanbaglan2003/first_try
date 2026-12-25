using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Boss can barı (GDD 11.2, 11.4): üst ortada, her boss'un kendi biçiminde ve kendi renginde. Çizimler hazırdır
// (Resources/BossBars.png, boss_bar_oyun.py): satır boss'un barı, sütunlar boş / yeni giden can / dolu / eşik haritası.
// Eşik haritası her pikselin hangi canda dolduğunu söyler; piyonlar ve yavru mantarlar da canla birlikte böyle söner.
// Çekirdek'te dört tüp vardır, sırası gelen rengin satırı kullanılır.
public class BossHud : MonoBehaviour
{
    private const int W = 240, H = 52, Core = 4;
    private const float Zoom = 4f / 3f, LossDelay = 0.35f, LossSpeed = 0.55f;

    // Adın çizimdeki yeri (sol üst); Çekirdek'te ortası
    static readonly Vector2[] NameAt = { new Vector2(30, 22), new Vector2(26, 23), new Vector2(33, 24), new Vector2(80, 24), new Vector2(105, 29) };
    private const int OriginX = 12, OriginY = 6;

    private Color32[] atlas;
    private int atlasWidth, atlasHeight;
    private PixelCanvas canvas;
    private RawImage image;
    private RectTransform root;
    private FinalBoss built;
    private int row, phase, drawnRow, drawnFill, drawnLoss;
    private float loss, health, lossWait; // loss: beyaz kısmın ucu, canın ardından iner

    private void Awake()
    {
        var sheet = Resources.Load<Texture2D>("BossBars");
        atlas = sheet.GetPixels32();
        atlasWidth = sheet.width;
        atlasHeight = sheet.height;
        canvas = new PixelCanvas(W, H);
    }

    private void OnDestroy() => canvas?.Release();

    // Boss, arenanın Start'ında seçilip doğar: bar ilk görüldüğünde kurulur
    private void Build(FinalBoss boss)
    {
        if (root != null) Destroy(root.gameObject);
        built = boss;
        row = boss.Solo ? (int)boss.StartColor : Core;
        phase = drawnRow = -1;
        root = Ui.Rect(transform, "BossBar", new Vector2(0.5f, 1f), new Vector2(0f, 2f), new Vector2(W, H));
        root.localScale = Vector3.one * Zoom;
        TubeLayout.On(gameObject).Move(root, new Vector2(0f, -8f)); // TV'siz modda camın kavisine iner
        image = PixelCanvas.Image(Ui.Stretch(root, "Bar"));

        // Ad, koyu kenarlı
        bool middle = row == Core;
        Vector2 at = NameAt[row] + new Vector2(OriginX, OriginY);
        foreach (var (x, y, c) in new[] { (1, 0, PixelCanvas.Hex(0x10121E)), (-1, 0, PixelCanvas.Hex(0x10121E)), (0, 1, PixelCanvas.Hex(0x10121E)), (0, -1, PixelCanvas.Hex(0x10121E)), (0, 0, (Color32)Ui.White) })
        {
            var t = Ui.Text(Ui.At(root, "Name", at.x + x - (middle ? 60f : 0f), at.y + y, 120f, 16f), boss.DisplayName, 9,
                middle ? TextAlignmentOptions.Center : TextAlignmentOptions.Left, c);
            t.textWrappingMode = TextWrappingModes.NoWrap;
        }
    }

    private void Update()
    {
        var boss = FinalBoss.Current;
        if (boss != null && boss != built) Build(boss);
        if (root == null) return;
        root.gameObject.SetActive(boss != null);
        if (boss == null) return;

        if (phase != boss.Phase) // sıradaki renk dolu başlar
        {
            phase = boss.Phase;
            health = loss = 1f;
        }
        float now = Mathf.Clamp01(boss.HealthRatio);
        if (now < health) lossWait = LossDelay;
        health = now;
        if ((lossWait -= Time.deltaTime) <= 0f) loss = Mathf.MoveTowards(loss, now, LossSpeed * Time.deltaTime);
        loss = Mathf.Max(loss, now);
        Draw(row == Core ? Core + Mathf.Clamp(phase, 0, 3) : row, now > 0f ? Mathf.Max(1, Mathf.FloorToInt(now * 100f)) : 0, Mathf.FloorToInt(loss * 100f));
        image.color = boss.Transitioning && Mathf.FloorToInt(Time.time * 12f) % 2 == 0 ? new Color(0.5f, 0.52f, 0.6f) : Color.white;
    }

    private void Draw(int r, int fill, int lost)
    {
        if (r == drawnRow && fill == drawnFill && lost == drawnLoss) return;
        drawnRow = r;
        drawnFill = fill;
        drawnLoss = lost;
        int bottom = atlasHeight - (r + 1) * H;
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++)
            {
                int at = (bottom + y) * atlasWidth + x;
                Color32 need = atlas[at + W * 3];
                canvas.Pixels[y * W + x] = atlas[at + (fill >= need.r ? W * 2 : lost >= need.g ? W : 0)];
            }
        canvas.Show(image);
    }
}
