using System;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

// Arayüz parçalarını koddan kurmak için küçük yardımcılar.
// Bütün ekranlar 640x360 referans çözünürlükte tasarlanır (GDD 14.1), CanvasScaler büyütür.
public static class Ui
{
    public static readonly Color White = new Color32(0xF2, 0xF2, 0xF2, 0xFF);
    public static readonly Color Panel = new Color32(0x14, 0x16, 0x22, 0xFF);
    public static readonly Color Dark = new Color32(0x2A, 0x2E, 0x45, 0xFF);
    public static readonly Color Mid = new Color32(0x3A, 0x3F, 0x5C, 0xFF);
    public static readonly Color Dim = new Color(0f, 0f, 0f, 0.6f);
    public static readonly Color Soft = new Color(0.72f, 0.74f, 0.82f);
    public static readonly Color RowFill = new Color32(0x16, 0x19, 0x27, 0xFF); // duvar gibi koyu gövde

    // Duvar stili kutu: koyu gövde, ince renkli kenar
    public static Image Box(RectTransform rt, Color edge, bool raycast = false)
    {
        var img = Image(rt, null, RowFill, raycast);
        Border(img, edge);
        return img;
    }

    // Üst şerit: opak koyu bant ve altında ince çizgi. İçindekiler bandın dikey ortasına hizalanır.
    public const float StripH = 30f;
    public static RectTransform TopStrip(Transform parent)
    {
        var strip = Rect(parent, "TopStrip", new Vector2(0.5f, 1f), Vector2.zero, new Vector2(4000, StripH));
        Image(strip, null, new Color(0.02f, 0.025f, 0.04f, 0.94f));
        Image(Rect(strip, "Line", new Vector2(0.5f, 0f), Vector2.zero, new Vector2(4000, 1)), null, Mid);
        return strip;
    }

    // anchor ve pivot aynı noktada: (0,1) sol üst, (1,0) sağ alt, (0.5,0.5) orta...
    public static RectTransform Rect(Transform parent, string name, Vector2 anchor, Vector2 pos, Vector2 size)
    {
        var go = new GameObject(name, typeof(RectTransform));
        var rt = (RectTransform)go.transform;
        rt.SetParent(parent, false);
        rt.anchorMin = rt.anchorMax = rt.pivot = anchor;
        rt.anchoredPosition = pos;
        rt.sizeDelta = size;
        return rt;
    }

    public static RectTransform Stretch(Transform parent, string name)
    {
        var go = new GameObject(name, typeof(RectTransform));
        var rt = (RectTransform)go.transform;
        rt.SetParent(parent, false);
        rt.anchorMin = Vector2.zero;
        rt.anchorMax = Vector2.one;
        rt.offsetMin = rt.offsetMax = Vector2.zero;
        return rt;
    }

    public static Image Image(RectTransform rt, Sprite sprite, Color color, bool raycast = false)
    {
        var img = rt.gameObject.AddComponent<Image>();
        img.sprite = sprite;
        img.color = color;
        img.raycastTarget = raycast;
        return img;
    }

    // m5x7 piksel fontu 16'nın katlarında keskin durur: küçük yazılar 16, başlıklar 32
    public static float PixelSize(float size) => size < 15f ? 16f : 32f;

    public static TextMeshProUGUI Text(RectTransform rt, string text, float size, TextAlignmentOptions align, Color? color = null)
    {
        var t = rt.gameObject.AddComponent<TextMeshProUGUI>();
        t.text = text;
        t.fontSize = PixelSize(size);
        t.alignment = align;
        t.color = color ?? White;
        t.raycastTarget = false;
        t.textWrappingMode = TextWrappingModes.Normal;
        return t;
    }

    public static Button Button(Transform parent, string name, Vector2 anchor, Vector2 pos, Vector2 size,
                                string label, float fontSize, Action onClick, string tooltip = null, Action<string> showTooltip = null)
    {
        var rt = Rect(parent, name, anchor, pos, size);
        var img = Image(rt, null, new Color32(0x22, 0x26, 0x3A, 0xFF), raycast: true);
        Border(img, Mid);
        var button = rt.gameObject.AddComponent<Button>();
        button.targetGraphic = img;
        var colors = button.colors;
        colors.normalColor = Color.white;
        colors.highlightedColor = new Color(1.35f, 1.35f, 1.35f);
        colors.pressedColor = new Color(0.8f, 0.8f, 0.8f);
        colors.disabledColor = new Color(0.45f, 0.45f, 0.5f, 0.6f);
        colors.colorMultiplier = 1.5f;
        button.colors = colors;
        button.onClick.AddListener(() =>
        {
            Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
            onClick?.Invoke();
        });

        var text = Text(Stretch(rt, "Label"), label, fontSize, TextAlignmentOptions.Center);
        text.textWrappingMode = TextWrappingModes.NoWrap;

        if (tooltip != null && showTooltip != null)
        {
            var hover = rt.gameObject.AddComponent<Hover>();
            hover.Enter = () => showTooltip(tooltip);
            hover.Exit = () => showTooltip("");
        }
        return button;
    }

    // İnce çerçeve (açılabilir düğüm, silah kartı)
    public static void Border(Graphic g, Color color, float width = 1f)
    {
        var o = g.gameObject.AddComponent<Outline>();
        o.effectColor = color;
        o.effectDistance = new Vector2(width, -width);
        o.useGraphicAlpha = false;
    }
}

// Fare üzerine gelince / çıkınca haber verir (ağaçtaki açıklama satırı için).
public class Hover : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler
{
    public Action Enter;
    public Action Exit;

    public void OnPointerEnter(PointerEventData e) => Enter?.Invoke();
    public void OnPointerExit(PointerEventData e) => Exit?.Invoke();
    private void OnDisable() => Exit?.Invoke();
}

// Dört renkli orb sayacı: her renkte küçük orb ikonu ve sayı, sabit aralıkla (oda, standlar, arena).
// Sayı büyüse de yerler kaymaz.
public class WalletView
{
    public readonly RectTransform Root;
    private readonly TextMeshProUGUI[] texts = new TextMeshProUGUI[4];
    private readonly int[] shown = { int.MinValue, int.MinValue, int.MinValue, int.MinValue };

    public WalletView(RectTransform parent, Sprite icon, Vector2 anchor, Vector2 pos, float slotW = 50f, float fontSize = 12f, float iconSize = 8f, Sprite[] icons = null)
    {
        Root = Ui.Rect(parent, "Wallet", anchor, pos, new Vector2(slotW * 4, 16));
        for (int i = 0; i < 4; i++)
        {
            var color = ((EnemyColor)i).ToColor();
            var slot = Ui.Rect(Root, "Color" + i, new Vector2(0, 0.5f), new Vector2(i * slotW, 0), new Vector2(slotW, 16));
            var ic = icons != null && icons.Length == 4 && icons[i] != null ? icons[i] : icon;   // renk başına şekil (0.36)
            float sz = ic != icon ? iconSize + 1f : iconSize;
            Ui.Image(Ui.Rect(slot, "Icon", new Vector2(0, 0.5f), Vector2.zero, new Vector2(sz, sz)), ic, color).preserveAspect = true;
            texts[i] = Ui.Text(Ui.Rect(slot, "Count", new Vector2(0, 0.5f), new Vector2(iconSize + 4, 1), new Vector2(slotW - iconSize - 4, 16)),
                "0", fontSize, TextAlignmentOptions.Left, color);
            texts[i].textWrappingMode = TextWrappingModes.NoWrap;
        }
    }

    public void Set(int i, int value)
    {
        if (shown[i] == value) return;
        shown[i] = value;
        texts[i].text = value.ToString();
    }

    public void SetAll(int[] values)
    {
        for (int i = 0; i < 4; i++) Set(i, values[i]);
    }

    public TextMeshProUGUI Text(int i) => texts[i];
    public void SetVisible(bool v) { if (Root.gameObject.activeSelf != v) Root.gameObject.SetActive(v); }
}
