using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Pilotun ve çocuğun sözleri (GDD 1.1): ara sahnede altta yüzlü kutu (pilot solda, çocuk sağda), oynarken konuşanın üstünde küçük balon.
// Yazı harf harf gelir, noktalamada duraksar; yüz cümlenin ifadesini taşır, korkulu yazı titrer. Kutuyu tuş ilerletir (HomeGuide), balon kendiliğinden söner.
public class GuideTalk : MonoBehaviour
{
    [SerializeField] private Sprite[] faces;    // pilot: ifade başına ağız kapalı, aralık, açık (TalkLine.Mood)
    [SerializeField] private Sprite[] kidFaces; // çocuk: aynı sıra

    private const float CharsPerSecond = 30f, SlowRate = 0.55f, DotPause = 0.3f, StopPause = 0.42f, CommaPause = 0.16f, HoldTime = 3.2f, TipTime = 5f, FaceRoom = 42f, BoxWidth = 272f;
    private const float Zoom = 4f / 3f; // 1080p'de yazının pikseli tam 4 ekran pikseli
    static readonly Color Ink = new Color32(0x15, 0x1A, 0x2B, 0xF8), Edge = new Color32(0x8E, 0x96, 0xB8, 0xFF), Light = new Color32(0xF0, 0xEB, 0xDC, 0xFF);

    private RectTransform layer, box, balloon, tail, pic, mark;
    private Image face;
    private TextMeshProUGUI boxText, balloonText;
    private GameObject arrow;
    private Camera cam;
    private Transform head;
    private Transform child;
    private int shown;
    private float next, hold; // sıradaki harfe kalan süre; yazı bitince geçen süre
    private TalkLine line;
    private bool kid; // konuşan çocuk mu
    private bool tip; // kendiliğinden kapanan kutu
    private float tipTime, headHeight = 2.05f;

    public AudioClip Voice { get; set; } // başka biri konuşurken (anne)
    public bool BoxOpen => box.gameObject.activeSelf;
    public bool BalloonOpen => balloon.gameObject.activeSelf;
    private TextMeshProUGUI Current => BoxOpen ? boxText : BalloonOpen ? balloonText : null;
    public bool Typing => Current != null && shown < Current.text.Length;
    // Konuşurken ağız: 0 kapalı, 1 aralık, 2 açık
    public int Mouth => kid ? 0 : Lips; // pilotun gövdesi için
    private int Lips => !Typing || next > 0.1f ? 0 : new[] { 0, 1, 2, 1 }[(int)(Time.time * 9f) % 4];

    private void Awake()
    {
        layer = (RectTransform)transform;
        box = Frame("Box", new Vector2(0.5f, 0f), new Vector2(0f, 8f), new Vector2(BoxWidth, 38f));
        pic = Ui.Rect(box, "Face", new Vector2(0f, 0.5f), new Vector2(5f, 0f), new Vector2(30f, 28f));
        face = Ui.Image(pic, faces[0], Color.white);
        boxText = Label(box, new Vector2(FaceRoom, 2f), new Vector2(-16f, -2f), TextAlignmentOptions.Left);
        mark = Ui.Rect(box, "Arrow", new Vector2(1f, 0f), new Vector2(-6f, 5f), new Vector2(5f, 3f));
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

    // Aynı anda ikinci bir konuşan (boss): kendi balonu, kendi sesi
    public GuideTalk Twin(string name, Transform speaker, Transform listener, float height)
    {
        var go = Ui.Stretch(transform.parent, name).gameObject;
        go.SetActive(false);
        go.transform.SetSiblingIndex(transform.GetSiblingIndex());
        var twin = go.AddComponent<GuideTalk>();
        twin.faces = faces;
        twin.kidFaces = kidFaces;
        twin.headHeight = height;
        go.SetActive(true);
        twin.Follow(speaker, listener);
        return twin;
    }

    public void ShowBox(TalkLine line)
    {
        Hide();
        box.sizeDelta = new Vector2(BoxWidth, box.sizeDelta.y);
        box.anchoredPosition = new Vector2(0f, box.anchoredPosition.y);
        this.line = line;
        kid = line.Kid;
        // Çocuğun yüzü sağda, yazısı solda
        var side = new Vector2(kid ? 1f : 0f, 0.5f);
        pic.anchorMin = pic.anchorMax = pic.pivot = side;
        pic.anchoredPosition = new Vector2(kid ? -5f : 5f, 0f);
        boxText.rectTransform.offsetMin = new Vector2(kid ? 10f : FaceRoom, 2f);
        boxText.rectTransform.offsetMax = new Vector2(kid ? -FaceRoom - 8f : -16f, -2f);
        mark.anchoredPosition = new Vector2(kid ? -FaceRoom + 2f : -6f, 5f);
        boxText.text = line.Text;
        Begin(box, boxText);
    }

    // Oynarken televizyonun başından seslenir: kutu yazısı kadar geniştir, tuş beklemez, kendiliğinden kapanır
    public void ShowTip(TalkLine line, float hold = TipTime)
    {
        ShowBox(line);
        tipTime = hold;
        float wide = boxText.GetPreferredValues(line.Text, 10000f, 100f).x + FaceRoom + 22f;
        box.sizeDelta = new Vector2(Mathf.Min(BoxWidth, Mathf.Ceil(wide * 0.5f) * 2f), box.sizeDelta.y);
        box.anchoredPosition += Vector2.left * 24f; // silah kartını örtmesin
        tip = true;
    }

    public void ShowBalloon(TalkLine line)
    {
        Hide();
        this.line = line;
        kid = line.Kid;
        string text = Wrap(line.Text);
        balloonText.text = text;
        balloonText.textWrappingMode = TextWrappingModes.NoWrap;
        Vector2 size = balloonText.GetPreferredValues(text);
        balloon.sizeDelta = new Vector2(Mathf.Ceil(size.x) + 13f, Mathf.Ceil(size.y) + 3f);
        Begin(balloon, balloonText);
        Place();
    }

    private void Begin(RectTransform rt, TextMeshProUGUI label)
    {
        shown = 0;
        next = hold = 0f;
        label.maxVisibleCharacters = 0;
        rt.gameObject.SetActive(true);
    }

    // Balon genişlemesin: elle bölünmemiş uzun cümle eşit satırlara ayrılır
    private static string Wrap(string text)
    {
        const int most = 28;
        int rows = Mathf.CeilToInt(text.Length / (float)most);
        if (rows < 2 || text.Contains('\n')) return text;
        var c = text.ToCharArray();
        for (int i = 1; i < rows; i++)
        {
            int middle = text.Length * i / rows, best = -1;
            for (int k = 0; k < c.Length; k++)
                if (c[k] == ' ' && (best < 0 || Mathf.Abs(k - middle) < Mathf.Abs(best - middle))) best = k;
            if (best >= 0) c[best] = '\n';
        }
        return new string(c);
    }

    // Harften sonraki bekleme: üç nokta tek tek düşer, cümle sonunda ve virgülde soluk alınır
    private static float Pause(string text, int i)
    {
        char c = text[i], after = i + 1 < text.Length ? text[i + 1] : ' ';
        if (c == '.' && (after == '.' || (i > 0 && text[i - 1] == '.'))) return DotPause;
        if (after != ' ' && after != '\n') return 0f;
        return c == '.' || c == '!' || c == '?' ? StopPause : c == ',' ? CommaPause : 0f;
    }

    private void Type(string text)
    {
        next -= Time.deltaTime;
        while (next <= 0f && shown < text.Length)
        {
            next += 1f / (CharsPerSecond * (line.Slow ? SlowRate : 1f)) + Pause(text, shown);
            if (shown % 2 == 0 && char.IsLetterOrDigit(text[shown]))
                Sfx.PlayVaried(Voice != null ? Voice : kid ? Sfx.Lib?.talkKid : Sfx.Lib?.talkPilot, 0.8f, line.Shakes ? 0.12f : 0.04f);
            shown++;
        }
    }

    // Titreyen yazı: her harf bir piksel oynar
    private static void Shake(TextMeshProUGUI label)
    {
        label.ForceMeshUpdate();
        var info = label.textInfo;
        int beat = (int)(Time.time * 16f);
        for (int i = 0; i < info.characterCount; i++)
        {
            var ch = info.characterInfo[i];
            if (!ch.isVisible) continue;
            int h = (i * 73 + beat * 151) % 7;
            var by = new Vector3(h == 1 ? 0.75f : h == 2 ? -0.75f : 0f, h == 3 ? 0.75f : h == 4 ? -0.75f : 0f);
            var v = info.meshInfo[ch.materialReferenceIndex].vertices;
            for (int k = 0; k < 4; k++) v[ch.vertexIndex + k] += by;
        }
        label.UpdateVertexData(TMP_VertexDataUpdateFlags.Vertices);
    }

    public void FinishTyping()
    {
        if (Current != null) shown = Current.text.Length;
    }

    public void Hide()
    {
        tip = false;
        box.gameObject.SetActive(false);
        balloon.gameObject.SetActive(false);
    }

    private void LateUpdate()
    {
        var label = Current;
        if (label == null) return;
        bool typing = Typing;
        Type(label.text);
        label.maxVisibleCharacters = shown;
        if (line.Shakes && Time.deltaTime > 0f) Shake(label);
        if (BoxOpen)
        {
            face.sprite = (kid ? kidFaces : faces)[(int)line.Face * 3 + Lips];
            arrow.SetActive(!tip && !typing && Time.time % 0.7f < 0.45f);
            if (tip && !typing && (hold += Time.deltaTime) > tipTime) Hide();
            return;
        }
        if (!typing) hold += Time.deltaTime;
        if (hold > HoldTime) { Hide(); return; }
        Place();
    }

    // Balon konuşanın başının üstünde, ötekinin olmadığı yana kayık durur; ekrandan taşmaz
    private void Place()
    {
        if (head == null || cam == null) return;
        Transform who = kid ? child : head, other = kid ? head : child;
        bool blocked = HubPanels.AnyOpen || HomeSeat.IsSeated || GamePause.IsPaused;
        balloon.localScale = blocked ? Vector3.zero : Vector3.one * Zoom;
        Vector2 screen = cam.WorldToScreenPoint(who.position + Vector3.up * (kid ? 1.5f : headHeight));
        RectTransformUtility.ScreenPointToLocalPointInRectangle(layer, screen, layer.GetComponentInParent<Canvas>().rootCanvas.worldCamera, out Vector2 at);
        Vector2 size = balloon.sizeDelta * Zoom;
        float half = layer.rect.width * 0.5f - 34f;
        float x = other.position.x <= who.position.x ? at.x - 12f : at.x + 12f - size.x;
        x = Mathf.Clamp(x, -half, half - size.x);
        float top = layer.rect.height * 0.5f - size.y - (HomeHouse.Current != null ? 8f : 42f); // arenada üst göstergelerin altında
        tail.gameObject.SetActive(at.y + 5f <= top); // konuşan ekranın üstünde kalınca uç onu göstermez
        balloon.anchoredPosition = new Vector2(Mathf.Round(x), Mathf.Round(Mathf.Min(at.y + 5f, top)));
        tail.anchoredPosition = new Vector2(Mathf.Clamp(Mathf.Round((at.x - x) / Zoom), 7f, balloon.sizeDelta.x - 7f), 0f);
    }
}
