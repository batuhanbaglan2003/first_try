using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Boss can barı (GDD 11.2): üst ortada, aşama renklerine bölünmüş 4 parça.
// Biten aşamalar boş, sıradakiler dolu, o anki aşama kalan canı kadar. Aşama değişirken parça beyaz yanıp söner.
public class BossHud : MonoBehaviour
{
    const float SegmentW = 48f, SegmentH = 4f, Gap = 2f;

    private readonly RectTransform[] fills = new RectTransform[4];
    private readonly Image[] fillImages = new Image[4];
    private RectTransform root;

    private void Start()
    {
        int n = FinalBoss.PhaseCount;
        float width = n * SegmentW + (n - 1) * Gap;
        // Üst şeridin içinde: ad üstte, 4 parçalı bar altta (şeridin çizgisine binmez)
        root = Ui.Rect(transform, "BossBar", new Vector2(0.5f, 1f), new Vector2(0, -3), new Vector2(width + 4, 23));
        Ui.Text(Ui.Rect(root, "Name", new Vector2(0.5f, 1f), Vector2.zero, new Vector2(200, 14)),
            Loc.T("ÇEKİRDEK", "THE CORE"), 12, TextAlignmentOptions.Center).fontStyle = FontStyles.Bold;

        var frame = Ui.Rect(root, "Frame", new Vector2(0.5f, 0f), Vector2.zero, new Vector2(width + 4, SegmentH + 4));
        Ui.Image(frame, null, Ui.Dark);
        for (int i = 0; i < n; i++)
        {
            Color c = ((EnemyColor)i).ToColor();
            // İlk aşama (kırmızı) en sağda: bar bütün olarak sağdan sola azalır
            int pos = n - 1 - i;
            var slot = Ui.Rect(frame, "Segment" + i, new Vector2(0f, 0.5f), new Vector2(2 + pos * (SegmentW + Gap), 0), new Vector2(SegmentW, SegmentH));
            Ui.Image(slot, null, Color.Lerp(Color.black, c, 0.2f)); // boş parça: rengin koyusu
            fills[i] = Ui.Rect(slot, "Fill", new Vector2(0f, 0.5f), Vector2.zero, new Vector2(SegmentW, SegmentH));
            fillImages[i] = Ui.Image(fills[i], null, c);
        }
    }

    private void Update()
    {
        if (root == null) return;
        var boss = FinalBoss.Current;
        root.gameObject.SetActive(boss != null);
        if (boss == null) return;

        for (int i = 0; i < fills.Length; i++)
        {
            float k = i < boss.Phase ? 0f : i > boss.Phase ? 1f : boss.HealthRatio;
            fills[i].sizeDelta = new Vector2(SegmentW * k, SegmentH);
            Color c = ((EnemyColor)i).ToColor();
            if (i == boss.Phase && boss.Transitioning)
                c = Mathf.FloorToInt(Time.time * 12f) % 2 == 0 ? Color.white : c;
            fillImages[i].color = c;
        }
    }
}
