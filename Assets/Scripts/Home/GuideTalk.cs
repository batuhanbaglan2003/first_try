using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Pilotun sözleri (GDD 1.1): ara sahnede altta yüzlü kutu, oynarken başının üstünde küçük balon.
// Yazı harf harf gelir. Kutuyu tuş ilerletir (HomeGuide), balon kendiliğinden söner.
public class GuideTalk : MonoBehaviour
{
    [SerializeField] private Sprite[] faces; // ağız kapalı, aralık, açık

    private const float CharsPerSecond = 32f, HoldTime = 3.2f;
    private const float Zoom = 4f / 3f; // 1080p'de yazının pikseli tam 4 ekran pikseli
    static readonly Color Ink = new Color32(0x15, 0x1A, 0x2B, 0xF8), Edge = new Color32(0x8E, 0x96, 0xB8, 0xFF), Light = new Color32(0xF0, 0xEB, 0xDC, 0xFF);

    private RectTransform layer, box, balloon, tail;
    private Image face;
    private TextMeshProUGUI boxText, balloonText;
    private GameObject arrow;
    private Camera cam;
    private Transform head;
    private Transform child;
    private float shown, hold;

    public bool BoxOpen => box.gameObject.activeSelf;
    public bool BalloonOpen => balloon.gameObject.activeSelf;
    private TextMeshProUGUI Current => BoxOpen ? boxText : BalloonOpen ? balloonText : null;
    public bool Typing => Current != null && shown < Current.text.Length;
    // Konuşurken ağız: 0 kapalı, 1 aralık, 2 açık
    public int Mouth => !Typing ? 0 : new[] { 0, 1, 2, 1 }[(int)(Time.time * 9f) % 4];

    private void Awake()
    {
        layer = (RectTransform)transform;
        box = Frame("Box", new Vector2(0.5f, 0f), new Vector2(0f, 8f), new Vector2(272f, 38f));
        var pic = Ui.Rect(box, "Face", new Vector2(0f, 0.5f), new Vector2(5f, 0f), new Vector2(30f, 28f));
        face = Ui.Image(pic, faces[0], Color.white);
        boxText = Label(box, new Vector2(42f, 2f), new Vector2(-16f, -2f), TextAlignmentOptions.Left);
        var mark = Ui.Rect(box, "Arrow", new Vector2(1f, 0f), new Vector2(-6f, 5f), new Vector2(5f, 3f));
        for (int i = 0; i < 3; i++) Ui.Image(Ui.Rect(mark, "Row" + i, new Vector2(0.5f, 1f), new Vector2(0f, -i), new Vector2(5f - i * 2f, 1f)), null, Light);
        arrow = mark.gameObject;

        balloon = Frame("Balloon", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(100f, 18f));
        balloon.pivot = new Vector2(0f, 0f);
        balloonText = Label(balloon, new Vector2(6f, 1f), new Vector2(-6f, -1f), TextAlignmentOptions.Left);
        tail = Ui.Rect(balloon, "Tail", new Vector2(0f, 0f), Vector2.zero, new Vector2(7f, 4f));
        tail.pivot = new Vector2(0.5f, 1f);
        for (int i = 0; i < 4; i++) // kutunun alt çizgisini örterek başlar
        {
            float w = 7f - i * 2f;
            Ui.Image(Ui.Rect(tail, "Edge" + i, new Vector2(0.5f, 1f), new Vector2(0f, 1f - i), new Vector2(w, 1f)), null, Edge);
            if (w > 2f) Ui.Image(Ui.Rect(tail, "Ink" + i, new Vector2(0.5f, 1f), new Vector2(0f, 1f - i), new Vector2(w - 2f, 1f)), null, Ink);
        }
        Hide();
    }

    private RectTransform Frame(string name, Vector2 anchor, Vector2 pos, Vector2 size)
    {
        var rt = Ui.Rect(layer, name, anchor, pos, size);
        rt.localScale = Vector3.one * Zoom;
        Ui.Border(Ui.Image(rt, null, Ink), Edge);
        return rt;
    }

    private static TextMeshProUGUI Label(RectTransform parent, Vector2 min, Vector2 max, TextAlignmentOptions align)
    {
        var rt = Ui.Stretch(parent, "Text");
        rt.offsetMin = min;
        rt.offsetMax = max;
        var t = Ui.Text(rt, "", 12, align, Light);
        t.lineSpacing = -20f;
        return t;
    }

    public void Follow(Transform speaker, Transform listener)
    {
        head = speaker;
        child = listener;
        cam = Camera.main;
    }

    public void ShowBox(string text)
    {
        Hide();
        boxText.text = text;
        Begin(box, boxText);
    }

    public void ShowBalloon(string text)
    {
        Hide();
        balloonText.text = text;
        balloonText.textWrappingMode = TextWrappingModes.NoWrap;
        Vector2 size = balloonText.GetPreferredValues(text);
        balloon.sizeDelta = new Vector2(Mathf.Ceil(size.x) + 13f, Mathf.Ceil(size.y) + 3f);
        Begin(balloon, balloonText);
        Place();
    }

    private void Begin(RectTransform rt, TextMeshProUGUI label)
    {
        shown = hold = 0f;
        label.maxVisibleCharacters = 0;
        rt.gameObject.SetActive(true);
    }

    public void FinishTyping()
    {
        if (Current != null) shown = Current.text.Length;
    }

    public void Hide()
    {
        box.gameObject.SetActive(false);
        balloon.gameObject.SetActive(false);
    }

    private void LateUpdate()
    {
        var label = Current;
        if (label == null) return;
        bool typing = Typing;
        shown += CharsPerSecond * Time.deltaTime;
        label.maxVisibleCharacters = (int)shown;
        if (BoxOpen)
        {
            face.sprite = faces[Mouth];
            arrow.SetActive(!typing && Time.time % 0.7f < 0.45f);
            return;
        }
        if (!typing) hold += Time.deltaTime;
        if (hold > HoldTime) { Hide(); return; }
        Place();
    }

    // Balon pilotun başının üstünde, çocuğun olmadığı yana kayık durur; ekrandan taşmaz
    private void Place()
    {
        if (head == null || cam == null) return;
        bool blocked = HubPanels.AnyOpen || HomeSeat.IsSeated || GamePause.IsPaused;
        balloon.localScale = blocked ? Vector3.zero : Vector3.one * Zoom;
        Vector2 screen = cam.WorldToScreenPoint(head.position + Vector3.up * 2.05f);
        RectTransformUtility.ScreenPointToLocalPointInRectangle(layer, screen, layer.GetComponentInParent<Canvas>().rootCanvas.worldCamera, out Vector2 at);
        Vector2 size = balloon.sizeDelta * Zoom;
        float half = layer.rect.width * 0.5f - 34f;
        float x = child.position.x <= head.position.x ? at.x - 12f : at.x + 12f - size.x;
        x = Mathf.Clamp(x, -half, half - size.x);
        float top = layer.rect.height * 0.5f - size.y - (HomeHouse.Current != null ? 8f : 42f); // arenada üst göstergelerin altında
        balloon.anchoredPosition = new Vector2(Mathf.Round(x), Mathf.Round(Mathf.Min(at.y + 5f, top)));
        tail.anchoredPosition = new Vector2(Mathf.Clamp(Mathf.Round((at.x - x) / Zoom), 7f, balloon.sizeDelta.x - 7f), 0f);
    }
}
