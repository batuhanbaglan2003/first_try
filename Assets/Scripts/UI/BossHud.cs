using UnityEngine;
using UnityEngine.UI;

// Boss can barı (GDD 11.2, 11.4): üst ortada, her boss'un kendi biçiminde ve kendi renginde. Çizimler hazırdır
// (Resources/BossBars.png, boss_bar_oyun.py): satır boss'un barı, sütunlar boş / yeni giden can / dolu / eşik haritası.
// Eşik haritası her pikselin hangi canda dolduğunu söyler; piyonlar ve yavru mantarlar da canla birlikte böyle söner.
// Çekirdek'te dört tüp vardır, sırası gelen rengin satırı kullanılır; son aşamada tüpler boştur, canla birlikte ortadaki yüzü çatlar. Ad yazmaz: açılışta ortada yazıyor.
// TV'siz modda boss barın altına girerse bar saydamlaşır.
public class BossHud : MonoBehaviour
{
    private const int W = 240, H = 52, Core = 4;
    // Üstte barın kapladığı yer (tuval birimi): TV'li modda şeridin boyu; kamera arenayı bunun altında tutar
    public const float Band = 42f;
    private const float LossDelay = 0.35f, LossSpeed = 0.55f;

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
        // Çizimin dolu yeri bandın tam ortasına gelir (başlar ve bayraklar yüzünden satırların ortası farklı)
        RectInt drawn = Drawn(row);
        var at = new Vector2(Mathf.Round(W / 2f - drawn.center.x), Mathf.Round(drawn.center.y - Band / 2f));
        root = Ui.Rect(transform, "BossBar", new Vector2(0.5f, 1f), at, new Vector2(W, H));
        TubeLayout.On(gameObject).Move(root, new Vector2(0f, -6f)); // TV'siz modda camın kavisine iner
        image = PixelCanvas.Image(Ui.Stretch(root, "Bar"));
    }

    // Satırın dolu pikselleri (y yukarıdan aşağı)
    private RectInt Drawn(int r)
    {
        int x0 = W, x1 = 0, y0 = H, y1 = 0;
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++)
            {
                if (atlas[(atlasHeight - 1 - r * H - y) * atlasWidth + W * 2 + x].a == 0) continue;
                x0 = Mathf.Min(x0, x);
                x1 = Mathf.Max(x1, x + 1);
                y0 = Mathf.Min(y0, y);
                y1 = Mathf.Max(y1, y + 1);
            }
        return new RectInt(x0, y0, x1 - x0, y1 - y0);
    }

    private bool Covers(FinalBoss boss)
    {
        if (CrtEffect.Style == 1 || Camera.main == null) return false;
        Vector2 top = Camera.main.WorldToViewportPoint(boss.transform.position + Vector3.up * 1.4f);
        return top.y > 1f - (Band + 8f) / 360f && Mathf.Abs(top.x - 0.5f) < 0.23f;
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
        if (boss.Rewound >= 0f && boss is BossCore { Colorless: true }) // parçalar durdurdu: kendi yüzü
        {
            Draw(Core + 4, 100, 100);
            return;
        }
        if (boss.Rewound >= 0f) // Çekirdek geri sarıyor: tüpler sondan başa dolar, baştan sona boşalır
        {
            int full = Mathf.Min(3, Mathf.FloorToInt(boss.Rewound)), part = Mathf.FloorToInt((boss.Rewound - full) * 100f);
            Draw(Core + 3 - full, part, part);
            image.color = Color.white;
            return;
        }
        Draw(row == Core ? Core + Mathf.Clamp(phase, 0, 4) : row, now > 0f ? Mathf.Max(1, Mathf.FloorToInt(now * 100f)) : 0, Mathf.FloorToInt(loss * 100f));
        Color tint = boss.Transitioning && Mathf.FloorToInt(Time.time * 12f) % 2 == 0 ? new Color(0.5f, 0.52f, 0.6f) : Color.white;
        tint.a = Mathf.MoveTowards(image.color.a, Covers(boss) ? 0.35f : 1f, Time.deltaTime * 4f);
        image.color = tint;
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
