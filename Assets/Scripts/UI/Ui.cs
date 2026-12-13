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
        var img = Image(rt, null, Mid, raycast: true);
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
