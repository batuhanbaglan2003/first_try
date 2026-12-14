using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

// Ekran dışındaki düşmanlar için ekran kenarında, düşmanın renginde ok (GDD 9.2, 13).
// En yakın 12 düşman gösterilir. Yakın olanın oku daha belirgindir.
// Açık çıkış kapısı ekran dışındaysa onun için de büyük mor bir ok çıkar (GDD 9.3).
public class OffscreenArrows : MonoBehaviour
{
    const int MaxArrows = 12;
    const float EdgeInset = 7f;      // ok, ekran kenarından bu kadar içeride durur (arayüz birimi)
    const float FadeDistance = 20f;  // ekran kenarından bu kadar uzaktaki düşmanın oku en soluk hâlindedir

    private RectTransform root;
    private readonly Image[] arrows = new Image[MaxArrows];
    private Image exitArrow;
    static readonly Color ExitColor = new Color32(0xB5, 0x8C, 0xFF, 0xFF);
    private readonly List<(float dist, Enemy enemy)> offscreen = new List<(float, Enemy)>();
    private Transform cam;
    private Vector2 viewHalf;

    public void Build(RectTransform parent, Sprite sprite, Vector2 viewHalfSize)
    {
        root = Ui.Stretch(parent, "OffscreenArrows");
        viewHalf = viewHalfSize;
        for (int i = 0; i < MaxArrows; i++)
        {
            arrows[i] = Ui.Image(Ui.Rect(root, "Arrow" + i, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(8, 8)), sprite, Color.white);
            arrows[i].enabled = false;
        }
        exitArrow = Ui.Image(Ui.Rect(root, "ExitArrow", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(16, 16)), sprite, ExitColor);
        exitArrow.enabled = false;
    }

    // Dünyadaki bir noktaya giden çizginin ekran kenarını kestiği yere oku koyar.
    private void Place(Image img, Vector2 d, Vector2 half)
    {
        float t = Mathf.Min(viewHalf.x / Mathf.Max(Mathf.Abs(d.x), 0.001f), viewHalf.y / Mathf.Max(Mathf.Abs(d.y), 0.001f));
        Vector2 edge = d * t;
        Vector2 pos = new Vector2(edge.x / viewHalf.x * half.x, edge.y / viewHalf.y * half.y);
        // HUD'un üstüne binmesin: üst şerit, sağ alttaki kartlar, sol alttaki atılma göstergesi
        pos.y = Mathf.Min(pos.y, half.y - 36f);
        if (pos.x > half.x - 250f) pos.y = Mathf.Max(pos.y, -half.y + 86f);
        if (pos.x < -half.x + 48f) pos.y = Mathf.Max(pos.y, -half.y + 48f);
        img.rectTransform.anchoredPosition = pos;
        img.rectTransform.localRotation = Quaternion.Euler(0, 0, Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg);
    }

    private void LateUpdate()
    {
        if (root == null) return;
        if (cam == null && Camera.main != null) cam = Camera.main.transform;
        if (cam == null) return;

        Vector2 center = cam.position;

        // Ekran dışındakileri topla, yakından uzağa sırala
        offscreen.Clear();
        foreach (var e in Enemy.Active)
        {
            Vector2 d = (Vector2)e.transform.position - center;
            float outX = Mathf.Abs(d.x) - viewHalf.x, outY = Mathf.Abs(d.y) - viewHalf.y;
            if (outX <= 0f && outY <= 0f) continue;
            offscreen.Add((Mathf.Max(outX, outY), e));
        }
        offscreen.Sort((a, b) => a.dist.CompareTo(b.dist));

        Vector2 half = root.rect.size * 0.5f - new Vector2(EdgeInset, EdgeInset);
        for (int i = 0; i < MaxArrows; i++)
        {
            var img = arrows[i];
            if (i >= offscreen.Count)
            {
                img.enabled = false;
                continue;
            }

            var (dist, enemy) = offscreen[i];
            Place(img, (Vector2)enemy.transform.position - center, half);

            Color c = enemy.ColorType.ToColor();
            c.a = Mathf.Lerp(1f, 0.35f, dist / FadeDistance);
            img.color = c;
            img.enabled = true;
        }

        var portal = ExitPortal.Current;
        bool show = false;
        if (portal != null)
        {
            Vector2 d = (Vector2)portal.transform.position - center;
            show = Mathf.Abs(d.x) > viewHalf.x || Mathf.Abs(d.y) > viewHalf.y;
            if (show) Place(exitArrow, d, half - new Vector2(4f, 4f));
        }
        exitArrow.enabled = show;
    }
}
