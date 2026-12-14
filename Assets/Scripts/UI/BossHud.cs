using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Boss can barı (GDD 11.2, 11.4): üst ortada, boss'un adı ve aşama renklerine bölünmüş bar.
// Çekirdek'te 4 parça: biten aşamalar boş, sıradakiler dolu, o anki aşama kalan canı kadar; ilk aşama (kırmızı) en sağda,
// bar bütün olarak sağdan sola azalır. Renk boss'unda tek parça. Aşama değişirken parça beyaz yanıp söner.
public class BossHud : MonoBehaviour
{
    const float BarW = 198f, SegmentH = 4f, Gap = 2f;

    private RectTransform[] fills;
    private Image[] fillImages;
    private float segmentW;
    private RectTransform root;
    private FinalBoss built;

    // Boss, arenanın Start'ında seçilip doğar: bar ilk görüldüğünde kurulur
    private void Build(FinalBoss boss)
    {
        if (root != null) Destroy(root.gameObject);
        built = boss;
        int n = boss.PhaseTotal;
        segmentW = (BarW - (n - 1) * Gap) / n;
        fills = new RectTransform[n];
        fillImages = new Image[n];
        // Üst şeridin içinde: ad üstte, bar altta (şeridin çizgisine binmez)
        root = Ui.Rect(transform, "BossBar", new Vector2(0.5f, 1f), new Vector2(0, -3), new Vector2(BarW + 4, 23));
        Ui.Text(Ui.Rect(root, "Name", new Vector2(0.5f, 1f), Vector2.zero, new Vector2(200, 14)),
            boss.DisplayName, 12, TextAlignmentOptions.Center).fontStyle = FontStyles.Bold;

        var frame = Ui.Rect(root, "Frame", new Vector2(0.5f, 0f), Vector2.zero, new Vector2(BarW + 4, SegmentH + 4));
        Ui.Image(frame, null, Ui.Dark);
        for (int i = 0; i < n; i++)
        {
            Color c = boss.PhaseColor(i).ToColor();
            int pos = n - 1 - i;
            var slot = Ui.Rect(frame, "Segment" + i, new Vector2(0f, 0.5f), new Vector2(2 + pos * (segmentW + Gap), 0), new Vector2(segmentW, SegmentH));
            Ui.Image(slot, null, Color.Lerp(Color.black, c, 0.2f)); // boş parça: rengin koyusu
            fills[i] = Ui.Rect(slot, "Fill", new Vector2(0f, 0.5f), Vector2.zero, new Vector2(segmentW, SegmentH));
            fillImages[i] = Ui.Image(fills[i], null, c);
        }
    }

    private void Update()
    {
        var boss = FinalBoss.Current;
        if (boss != null && boss != built) Build(boss);
        if (root == null) return;
        root.gameObject.SetActive(boss != null);
        if (boss == null) return;

        for (int i = 0; i < fills.Length; i++)
        {
            float k = i < boss.Phase ? 0f : i > boss.Phase ? 1f : boss.HealthRatio;
            fills[i].sizeDelta = new Vector2(segmentW * k, SegmentH);
            Color c = boss.PhaseColor(i).ToColor();
            if (i == boss.Phase && boss.Transitioning)
                c = Mathf.FloorToInt(Time.time * 12f) % 2 == 0 ? Color.white : c;
            fillImages[i].color = c;
        }
    }
}
