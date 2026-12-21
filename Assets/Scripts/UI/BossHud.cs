using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Boss can barı (GDD 11.2, 11.4; 0.67 E paketi seçenek 3): üst ortada, solda boss'un ikonu çerçevede,
// sağında üstte boss'un adı, altında beyaz çerçeveli bar. HUD'da oyunun dört rengi yok (oyuncunun can barı gibi beyaz).
// Çekirdek'te 4 parça, araları ince çentikle ayrılır: biten aşamalar boş, sıradakiler dolu, o anki aşama kalan canı kadar;
// ilk aşama en sağda, bar bütün olarak sağdan sola azalır. Renk boss'unda tek parça. Aşama değişirken parça yanıp söner.
public class BossHud : MonoBehaviour
{
    const float BarW = 168f, SegmentH = 4f, Gap = 2f, IconBox = 20f, IconGap = 4f;
    static readonly Color FillColor = new Color32(0xE6, 0xE6, 0xE6, 0xFF);
    static readonly Color EmptyColor = new Color32(0x1C, 0x1F, 0x2E, 0xFF);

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
        float totalW = IconBox + IconGap + BarW + 4;
        root = Ui.Rect(transform, "BossBar", new Vector2(0.5f, 1f), new Vector2(0, -4), new Vector2(totalW, IconBox));
        // 0.70: TV'siz modda şerit yok: bar kavisin içine iner, arkasında küçük kutu
        var tube = TubeLayout.On(gameObject);
        tube.Move(root, new Vector2(0, -4));
        tube.Plate(root, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(totalW + 10, IconBox + 6));

        // İkon: beyaz çerçeve, koyu iç, boss'un çizimi (beyaz, oranı korunur)
        var box = Ui.Rect(root, "IconFrame", new Vector2(0f, 0.5f), Vector2.zero, new Vector2(IconBox, IconBox));
        Ui.Image(box, null, Ui.White);
        var inner = Ui.Rect(box, "Inner", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(IconBox - 2, IconBox - 2));
        Ui.Image(inner, null, Ui.Dark);
        var sr = boss.GetComponentInChildren<SpriteRenderer>();
        if (sr != null && sr.sprite != null)
        {
            var icon = Ui.Image(Ui.Rect(inner, "Icon", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(IconBox - 4, IconBox - 4)), sr.sprite, Ui.White);
            icon.preserveAspect = true;
        }

        // Ad: barın üstünde, sola yaslı
        var right = Ui.Rect(root, "Bar", new Vector2(1f, 0.5f), Vector2.zero, new Vector2(BarW + 4, IconBox));
        Ui.Text(Ui.Rect(right, "Name", new Vector2(0f, 1f), new Vector2(1, 3), new Vector2(BarW, 12)),
            boss.DisplayName, 9, TextAlignmentOptions.Left).fontStyle = FontStyles.Bold;

        // Bar: beyaz çerçeve, koyu iç, parçalar
        var frame = Ui.Rect(right, "Frame", new Vector2(0.5f, 0f), new Vector2(0, 1), new Vector2(BarW + 4, SegmentH + 4));
        Ui.Image(frame, null, Ui.White);
        var well = Ui.Rect(frame, "Well", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(BarW + 2, SegmentH + 2));
        Ui.Image(well, null, Ui.Dark);
        for (int i = 0; i < n; i++)
        {
            int pos = n - 1 - i;
            var slot = Ui.Rect(well, "Segment" + i, new Vector2(0f, 0.5f), new Vector2(1 + pos * (segmentW + Gap), 0), new Vector2(segmentW, SegmentH));
            Ui.Image(slot, null, EmptyColor);
            fills[i] = Ui.Rect(slot, "Fill", new Vector2(0f, 0.5f), Vector2.zero, new Vector2(segmentW, SegmentH));
            fillImages[i] = Ui.Image(fills[i], null, FillColor);
            // Aşama çentiği: parçalar arasında barı aşan ince beyaz çizgi
            if (pos > 0)
                Ui.Image(Ui.Rect(frame, "Notch" + i, new Vector2(0f, 0.5f), new Vector2(2 + pos * (segmentW + Gap) - Gap / 2f - 0.5f, 0), new Vector2(1, SegmentH + 8)), null, Ui.White);
        }
        // 0.68: Tek aşamalı renk boss'unda %50 öfke eşiğini dolgunun üstünde göster.
        if (n == 1)
            Ui.Image(Ui.Rect(frame, "RageMark", new Vector2(0f, 0.5f), new Vector2((BarW + 4f) / 2f - 0.5f, 0), new Vector2(1, SegmentH + 8)), null, Ui.White);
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
            Color c = FillColor;
            if (i == boss.Phase && boss.Transitioning)
                c = Mathf.FloorToInt(Time.time * 12f) % 2 == 0 ? Color.white : new Color(0.45f, 0.47f, 0.55f);
            fillImages[i].color = c;
        }
    }
}
