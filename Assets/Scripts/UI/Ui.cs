using System;
using System.Collections.Generic;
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

    // Menü kaplaması (GDD 0.39, ui_gen.py): CRT monitör kasası, taramalı ekran, ekran üstü düğmeler.
    // UiSkin sahne açılırken doldurur; boşsa eski düz renkli görünüm kullanılır.
    public static Sprite BezelSprite, ScreenSprite, ButtonSprite, ButtonOnSprite, ButtonDownSprite;
    static readonly Vector4 BezelBorder = new Vector4(30, 13, 30, 7); // sol, alt, sağ, üst
    static readonly Vector4 ButtonBorder = new Vector4(3, 3, 3, 3);
    public const float BezelSide = 6f, BezelBottom = 12f; // kasa panelin dışına taşar
    static readonly Dictionary<Sprite, Sprite> slicedCache = new Dictionary<Sprite, Sprite>();

    // Aseprite içe aktarıcısı kenar bilgisi vermez: aynı pikselleri kenarlı yeni bir sprite olarak sararız
    public static Sprite Sliced(Sprite s, Vector4 border)
    {
        if (s == null) return null;
        if (slicedCache.TryGetValue(s, out var c) && c != null) return c;
        c = Sprite.Create(s.texture, s.textureRect, new Vector2(0.5f, 0.5f), s.pixelsPerUnit, 0, SpriteMeshType.FullRect, border);
        c.name = s.name + "_Sliced";
        slicedCache[s] = c;
        return c;
    }

    // Sprite'ın bir pikseli arayüzde bir birim olsun (kenarlar ve döşeme keskin kalır)
    static void PixelScale(Image img)
    {
        if (img.sprite == null) return;
        var canvas = img.canvas;
        float refPpu = canvas != null ? canvas.referencePixelsPerUnit : 100f;
        img.pixelsPerUnitMultiplier = refPpu / img.sprite.pixelsPerUnit;
    }

    // Paneli monitöre çevirir: kendisi taramalı ekran, dışında plastik kasa
    public static Image Monitor(RectTransform panel, bool raycast = false)
    {
        var img = panel.GetComponent<Image>();
        if (img == null) img = Image(panel, null, Panel, raycast);
        img.raycastTarget = raycast;
        if (ScreenSprite == null || BezelSprite == null)
        {
            img.color = Panel;
            Border(img, Mid);
            return img;
        }
        img.sprite = Sliced(ScreenSprite, Vector4.zero);
        img.type = UnityEngine.UI.Image.Type.Tiled;
        img.color = Color.white;
        PixelScale(img);

        var bezel = Stretch(panel, "Bezel");
        bezel.offsetMin = new Vector2(-BezelSide, -BezelBottom);
        bezel.offsetMax = new Vector2(BezelSide, BezelSide);
        bezel.SetAsFirstSibling();
        var b = Image(bezel, Sliced(BezelSprite, BezelBorder), Color.white);
        b.type = UnityEngine.UI.Image.Type.Sliced;
        PixelScale(b);
        return img;
    }

    // Duvar stili kutu: koyu gövde, ince renkli kenar
    public static Image Box(RectTransform rt, Color edge, bool raycast = false)
    {
        var img = Image(rt, null, RowFill, raycast);
        Border(img, edge);
        return img;
    }

    // Üst şerit: opak koyu bant ve altında ince çizgi. İçindekiler bandın dikey ortasına hizalanır.
    public const float StripH = 30f;
    public static readonly Color StripColor = new Color(0.02f, 0.025f, 0.04f, 1f);
    public static RectTransform TopStrip(Transform parent)
    {
        var strip = Rect(parent, "TopStrip", new Vector2(0.5f, 1f), Vector2.zero, new Vector2(4000, StripH));
        // Tam opak: parlak duvar çizgileri yazının içinden geçmesin. Üst parça camın tepesine kadar örter (arada parlak çizgi kalıyordu).
        Image(strip, null, StripColor);
        Image(Rect(strip, "Over", new Vector2(0.5f, 1f), new Vector2(0, 40), new Vector2(4000, 41)), null, StripColor);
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
        var button = rt.gameObject.AddComponent<Button>();
        button.targetGraphic = img;
        bool skinned = ButtonSprite != null && ButtonOnSprite != null;
        if (skinned)
        {
            // Ekran üstü düğme: koyu kutu, fare üstündeyken beyaz şerit (yazı koyulaşır), basılıyken açık gri
            img.sprite = Sliced(ButtonSprite, ButtonBorder);
            img.type = UnityEngine.UI.Image.Type.Sliced;
            img.color = Color.white;
            PixelScale(img);
            button.transition = Selectable.Transition.SpriteSwap;
            button.spriteState = new SpriteState
            {
                highlightedSprite = Sliced(ButtonOnSprite, ButtonBorder),
                pressedSprite = Sliced(ButtonDownSprite != null ? ButtonDownSprite : ButtonOnSprite, ButtonBorder),
            };
        }
        else
        {
            Border(img, Mid);
            var colors = button.colors;
            colors.normalColor = Color.white;
            colors.highlightedColor = new Color(1.35f, 1.35f, 1.35f);
            colors.pressedColor = new Color(0.8f, 0.8f, 0.8f);
            colors.disabledColor = new Color(0.45f, 0.45f, 0.5f, 0.6f);
            colors.colorMultiplier = 1.5f;
            button.colors = colors;
        }
        button.onClick.AddListener(() =>
        {
            Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
            onClick?.Invoke();
        });

        var text = Text(Stretch(rt, "Label"), label, fontSize, TextAlignmentOptions.Center);
        text.textWrappingMode = TextWrappingModes.NoWrap;
        if (skinned)
        {
            var look = rt.gameObject.AddComponent<OsdButton>();
            look.button = button;
            look.image = img;
            look.label = text;
        }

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

// Ekran üstü düğmenin yazısı: fare üstündeyken koyu (beyaz şeritte okunsun), kapalıyken sönük
public class OsdButton : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler
{
    public Button button;
    public Image image;
    public TextMeshProUGUI label;
    static readonly Color Dark = new Color32(0x14, 0x16, 0x1F, 0xFF);
    static readonly Color Off = new Color(0.45f, 0.46f, 0.52f);
    bool over;

    public void OnPointerEnter(PointerEventData e) => over = true;
    public void OnPointerExit(PointerEventData e) => over = false;
    private void OnDisable() => over = false;

    private void LateUpdate()
    {
        bool on = button.IsInteractable();
        label.color = !on ? Off : over ? Dark : Ui.White;
        image.color = on ? Color.white : new Color(1f, 1f, 1f, 0.55f);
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
