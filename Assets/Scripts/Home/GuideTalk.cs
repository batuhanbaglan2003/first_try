using TMPro;
using UnityEngine;
using UnityEngine.UI;

// Pilotun ve çocuğun sözleri (GDD 1.1): ara sahnede altta küçük bir televizyon (yüz bir camda, yazı ötekinde, adı kasaya bantlı;
// pilot solda, çocuk sağda), oynarken konuşanın üstünde küçük balon. Boss'ların balonu kendi biçimindedir (TalkFrame).
// Yazı harf harf gelir, noktalamada duraksar; yüz cümlenin ifadesini taşır, korkulu yazı titrer. Kutuyu tuş ilerletir (HomeGuide), balon kendiliğinden söner.
public class GuideTalk : MonoBehaviour
{
    [SerializeField] private Sprite[] faces;    // pilot: ifade başına ağız kapalı, aralık, açık (TalkLine.Mood)
    [SerializeField] private Sprite[] kidFaces; // çocuk: aynı sıra

    private const float CharsPerSecond = 30f, SlowRate = 0.55f, DotPause = 0.3f, StopPause = 0.42f, CommaPause = 0.16f, HoldTime = 3.2f, TipTime = 5f;
    private const int BoxWidth = 300;
    private const float BossSide = 48f;
    private const float Zoom = 4f / 3f; // 1080p'de yazının pikseli tam 4 ekran pikseli
    static readonly Color Light = new Color32(0xF0, 0xEB, 0xDC, 0xFF);

    private RectTransform layer, box, balloon, tail, pic, mark, glass;
    private TalkFrame frame, bubble, tip2;
    private TextMeshProUGUI nameText;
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

    // Boss'un balonu (0-3 renk boss'u, 4 Çekirdek; -1: evdeki balon) ve rengi
    public int Boss { get; set; } = -1;
    public Color BossColor { get; set; }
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
        box = Ui.Rect(layer, "Box", new Vector2(0.5f, 0f), new Vector2(0f, 4f), new Vector2(BoxWidth, TalkFrame.BoxHeight));
        box.localScale = Vector3.one * Zoom;
        frame = new TalkFrame(box);
        pic = Ui.At(box, "Face", 0f, 0f, 30f, 28f);
        face = Ui.Image(pic, faces[0], Color.white);
        glass = Ui.At(box, "Glass", 0f, 0f, 36f, 34f); // yüzün üstünden geçen ekran çizgileri
        TalkFrame.Glass(glass);
        boxText = Label(box, Vector2.zero, Vector2.zero, TextAlignmentOptions.TopLeft);
        nameText = Label(box, Vector2.zero, Vector2.zero, TextAlignmentOptions.Center);
        nameText.color = PixelCanvas.Hex(0x3A3440);
        nameText.textWrappingMode = TextWrappingModes.NoWrap;
        mark = Ui.At(box, "Arrow", 0f, 0f, 7f, 4f);
        for (int i = 0; i < 4; i++) Ui.Image(Ui.Rect(mark, "Row" + i, new Vector2(0.5f, 1f), new Vector2(0f, -i), new Vector2(7f - i * 2f, 1f)), null, Light);
        arrow = mark.gameObject;

        balloon = Ui.Rect(layer, "Balloon", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(100f, 18f));
        balloon.localScale = Vector3.one * Zoom;
        balloon.pivot = new Vector2(0f, 0f);
        bubble = new TalkFrame(balloon);
        tail = Ui.Rect(balloon, "Tail", new Vector2(0f, 0f), Vector2.zero, new Vector2(13f, 6f));
        tail.pivot = new Vector2(0.5f, 1f);
        tip2 = new TalkFrame(tail);
        balloonText = Label(balloon, new Vector2(6f, 1f), new Vector2(-6f, -1f), TextAlignmentOptions.Left);
        balloonText.textWrappingMode = TextWrappingModes.NoWrap;
        Hide();
    }

    private void OnDestroy()
    {
        frame?.Release();
        bubble?.Release();
        tip2?.Release();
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

    // Pilotun kasadaki adı: tanışana kadar bilinmez, sonra numarası, çocuk ad takınca Bulut
    private static bool toldNumber;
    public static bool Unnamed { get; set; } // ad takma konuşması başladı, adı daha söylenmedi
    private static string PilotName
    {
        get
        {
            var state = GameState.Instance;
            bool named = !Unnamed && System.Array.IndexOf(state.Data.sealedTubes, true) >= 0;
            return named ? Loc.T("Bulut", "Cloud") : toldNumber || state.Data.guideStep != HomeGuide.Meet ? "4812" : "???";
        }
    }

    public void ShowBox(TalkLine line) => Open(line, BoxWidth);

    private void Open(TalkLine line, int width)
    {
        Hide();
        this.line = line;
        kid = line.Kid;
        if (!kid && line.Text.StartsWith("4812")) toldNumber = true;
        if (line.Text.Contains(Loc.T("Bulut", "Cloud"))) Unnamed = false;
        nameText.text = kid ? Loc.T("Sen", "You") : PilotName;
        // Çocuğun yüzü sağda, yazısı solda
        int tape = Mathf.CeilToInt(nameText.GetPreferredValues(nameText.text, 1000f, 100f).x) + 10;
        frame.Television(width, tape, kid);
        box.sizeDelta = new Vector2(width, TalkFrame.BoxHeight);
        box.anchoredPosition = new Vector2(0f, box.anchoredPosition.y);
        int faceX = TalkFrame.FaceX(width, kid), textX = TalkFrame.TextX(kid), textW = TalkFrame.TextWidth(width), top = TalkFrame.Top;
        pic.anchoredPosition = new Vector2(faceX + 6f, -top - 11f);
        glass.anchoredPosition = new Vector2(faceX + 3f, -top - 8f);
        Put(boxText, textX + 11f, top + 10f, textW - 24f, 34f);
        Put(nameText, TalkFrame.TapeX(width, tape, kid), top - 7f, tape, 13f);
        mark.anchoredPosition = new Vector2(textX + textW - 15f, -top - 36f);
        boxText.text = line.Text;
        Begin(box, boxText);
    }

    private static void Put(TextMeshProUGUI label, float x, float y, float w, float h)
    {
        var rt = label.rectTransform;
        rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0f, 1f);
        rt.anchoredPosition = new Vector2(x, -y);
        rt.sizeDelta = new Vector2(w, h);
    }

    // Oynarken televizyonun başından seslenir: kutu yazısı kadar geniştir, tuş beklemez, kendiliğinden kapanır
    public void ShowTip(TalkLine line, float hold = TipTime)
    {
        float wide = boxText.GetPreferredValues(line.Text, 10000f, 100f).x + TalkFrame.Around;
        Open(line, Mathf.Clamp(Mathf.CeilToInt(wide * 0.5f) * 2, 130, BoxWidth));
        tipTime = hold;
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
        int rows = text.Split('\n').Length, wide = Mathf.CeilToInt(balloonText.GetPreferredValues(text, 10000f, 1000f).x) + 14;
        balloon.sizeDelta = Boss < 0 ? bubble.Bubble(wide, 5 + 12 * rows) : bubble.BossBubble(Boss, BossColor, wide, 8 + 12 * rows);
        balloonText.alignment = Boss < 0 ? TextAlignmentOptions.Left : TextAlignmentOptions.Center;
        if (Boss < 0) tip2.Tail(); else tip2.BossTail(BossColor);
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
        float top = layer.rect.height * 0.5f - size.y - (HomeHouse.Current != null ? 8f : BossArena.Current != null ? 82f : 42f); // arenada üst göstergelerin, boss'ta can barının altında
        if (Boss >= 0 && at.y + 5f > top) // yukarıdaki boss'un üstüne binmez, yanında durur
            x = Mathf.Clamp(at.x <= 0f ? at.x + BossSide : at.x - BossSide - size.x, -half, half - size.x);
        tail.gameObject.SetActive(at.y + 5f <= top); // konuşan ekranın üstünde kalınca uç onu göstermez
        balloon.anchoredPosition = new Vector2(Mathf.Round(x), Mathf.Round(Mathf.Min(at.y + 5f, top)));
        tail.anchoredPosition = new Vector2(Mathf.Clamp(Mathf.Round((at.x - x) / Zoom), 7f, balloon.sizeDelta.x - 7f), Boss < 0 ? 1f : TalkFrame.TailOverlap);
    }
}
