using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.UI;

// Ana menü (GDD 13): masada dört kaset. Seçilen kalkar, basılınca konsola takılır ve oyun açılır.
// Çizimler Resources/Menu*.png (menu_kaset.py), 480x270; arayüz tuvali 640x360 olduğu için kök 4/3 büyütülür.
public class MainMenu : MonoBehaviour
{
    private enum Kind { Continue, New, Settings, Exit }
    const int TapeW = 104, TapeH = 112;
    const float Gap = 112f, RowY = 66f, Lift = 8f, SlotX = 240f, ConsoleY = 186f;
    const float ReachTime = 0.26f, GripTime = 0.1f, FlyTime = 0.42f, DropTime = 0.2f, LeaveTime = 0.28f, Peek = 62f; // takılınca yuvadan görünen kısım

    private sealed class Tape
    {
        public Kind kind;
        public RectTransform rt;
        public RawImage art, shadow;
        public TextMeshProUGUI label;
        public float x, lift;
        public bool dead; // kayıt yokken "Devam et"
    }

    public static MainMenu Current { get; private set; }
    public static bool ReopenSettings { get; set; } // dil değişince sahne yeniden kurulur, ayarlar açık kalsın

    private readonly List<Tape> tapes = new List<Tape>();
    private RectTransform root, tapeLayer, ask;
    private Image led;
    private int selected;
    private bool busy;
    private PauseMenu settings;

    private static bool HasSave
    {
        get
        {
            var d = GameState.Instance.Data;
            return d.introStep > 0 || d.guideStep > 0 || d.bestRound > 0;
        }
    }

    private void Awake() => Current = this;
    private void OnDestroy() { if (Current == this) Current = null; }

    private void Start()
    {
        settings = FindAnyObjectByType<PauseMenu>();
        root = Ui.Rect(transform, "Table", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(480f, 270f));
        root.localScale = Vector3.one * (4f / 3f);
        Picture(root, "MenuTable", 0f, 0f, 480f, 270f);
        var title = Resources.Load<Texture2D>("MenuTitle");
        Picture(root, "MenuTitle", 240f - title.width / 2, 10f, title.width, title.height);
        var back = Picture(root, "MenuConsole", 0f, ConsoleY, 480f, 90f);
        back.uvRect = new Rect(0f, 0f, 0.5f, 1f);
        tapeLayer = Ui.Stretch(root, "Tapes");
        var front = Picture(root, "MenuConsole", 0f, ConsoleY, 480f, 90f);
        front.uvRect = new Rect(0.5f, 0f, 0.5f, 1f);
        led = Ui.Image(Place(root, "Led", 149f, ConsoleY + 51f, 7f, 6f), null, Color.clear);

        var kinds = new List<Kind> { Kind.Continue, Kind.New, Kind.Settings };
#if !UNITY_WEBGL || UNITY_EDITOR
        kinds.Add(Kind.Exit); // tarayıcıdaki oyun kendini kapatamaz
#endif
        for (int i = 0; i < kinds.Count; i++) AddTape(kinds[i], 240f + (i - (kinds.Count - 1) / 2f) * Gap - TapeW / 2f);
        tapes[0].dead = !HasSave;
        selected = HasSave ? 0 : 1;
        if (ReopenSettings) { selected = 2; StartCoroutine(Reopen()); }
        ReopenSettings = false;
        foreach (var t in tapes) t.lift = t == tapes[selected] ? 1f : 0f;
    }

    private IEnumerator Reopen()
    {
        yield return null; // ayar paneli kurulsun
        settings.Open();
    }

    private static RectTransform Place(Transform parent, string name, float x, float y, float w, float h)
    {
        var rt = new GameObject(name, typeof(RectTransform)).GetComponent<RectTransform>();
        rt.SetParent(parent, false);
        rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0f, 1f);
        rt.anchoredPosition = new Vector2(x, -y);
        rt.sizeDelta = new Vector2(w, h);
        return rt;
    }

    private static RawImage Picture(Transform parent, string art, float x, float y, float w, float h)
    {
        var image = Place(parent, art, x, y, w, h).gameObject.AddComponent<RawImage>();
        image.texture = Resources.Load<Texture2D>(art);
        image.raycastTarget = false;
        return image;
    }

    private void AddTape(Kind kind, float x)
    {
        var t = new Tape { kind = kind, x = x };
        var uv = new Rect((int)kind / 4f, 0f, 0.25f, 1f);
        t.shadow = Picture(tapeLayer, "MenuTapes", x, RowY, TapeW, TapeH);
        t.shadow.uvRect = uv;
        t.shadow.color = new Color(0f, 0f, 0f, 0.35f);
        t.art = Picture(tapeLayer, "MenuTapes", x, RowY, TapeW, TapeH);
        t.art.uvRect = uv;
        t.art.raycastTarget = true;
        t.rt = t.art.rectTransform;
        t.label = Ui.Text(Place(t.rt, "Label", 15f, 63f, 74f, 18f), Name(kind), 11, TextAlignmentOptions.Center, new Color32(0x2C, 0x24, 0x30, 0xFF));
        t.label.textWrappingMode = TextWrappingModes.NoWrap;
        int index = tapes.Count;
        var touch = t.art.gameObject.AddComponent<TapeTouch>();
        touch.Entered = () => { if (Ready && Time.timeSinceLevelLoad > 0.4f) Select(index); }; // sahne açılırken duran fare de "kıpırdadı" sayılıyor
        touch.Clicked = () => { if (Ready) { Select(index); Choose(); } };
        tapes.Add(t);
    }

    private static string Name(Kind kind) => kind switch
    {
        Kind.Continue => Loc.T("Devam et", "Continue"),
        Kind.New => Loc.T("Yeni oyun", "New game"),
        Kind.Settings => Loc.T("Ayarlar", "Settings"),
        _ => Loc.T("Çıkış", "Quit"),
    };

    private bool Ready => !busy && ask == null && closedFrame != Time.frameCount && !GamePause.IsPaused && PauseMenu.ClosedFrame != Time.frameCount;

    private void Select(int index)
    {
        if (index == selected || tapes[index].dead) return;
        selected = index;
        Sfx.PlayVaried(Sfx.Lib?.putDown, 0.25f);
    }

    private void Update()
    {
        var kb = Keyboard.current;
        if (kb != null && ask != null) AskKeys(kb);
        else if (kb != null && Ready)
        {
            int dx = (kb.rightArrowKey.wasPressedThisFrame || kb.dKey.wasPressedThisFrame ? 1 : 0) - (kb.leftArrowKey.wasPressedThisFrame || kb.aKey.wasPressedThisFrame ? 1 : 0);
            if (dx != 0)
            {
                int next = (selected + dx + tapes.Count) % tapes.Count;
                if (tapes[next].dead) next = (next + dx + tapes.Count) % tapes.Count;
                Select(next);
            }
            else if (kb.enterKey.wasPressedThisFrame && !kb.altKey.isPressed || kb.numpadEnterKey.wasPressedThisFrame || kb.spaceKey.wasPressedThisFrame || kb.eKey.wasPressedThisFrame) Choose();
        }

        if (busy) return;
        for (int i = 0; i < tapes.Count; i++)
        {
            var t = tapes[i];
            t.lift = Mathf.MoveTowards(t.lift, i == selected ? 1f : 0f, Time.unscaledDeltaTime * 7f);
            float up = Mathf.Round(Lift * Mathf.SmoothStep(0f, 1f, t.lift));
            Put(t, t.x, RowY - up, 6f + up);
            float b = t.dead ? 0.45f : Mathf.Lerp(0.82f, 1f, t.lift);
            t.art.color = new Color(b, b, b, 1f);
            t.label.alpha = t.dead ? 0.45f : 1f;
        }
    }

    private static void Put(Tape t, float x, float y, float height)
    {
        t.rt.anchoredPosition = new Vector2(Mathf.Round(x), -Mathf.Round(y));
        t.shadow.rectTransform.anchoredPosition = new Vector2(Mathf.Round(x + 5f), -Mathf.Round(y + height));
    }

    private void Choose()
    {
        switch (tapes[selected].kind)
        {
            case Kind.Settings:
                Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
                settings.Open();
                break;
            case Kind.New when HasSave:
                Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
                Ask();
                break;
            default:
                StartCoroutine(Insert(tapes[selected]));
                break;
        }
    }

    // Çocuğun eli uzanır, kaseti tutup yuvanın üstüne götürür, içine bastırır, ışık yanınca çekilir
    private IEnumerator Insert(Tape t)
    {
        busy = true;
        t.shadow.transform.SetAsLastSibling();
        t.rt.SetAsLastSibling();
        t.art.color = Color.white;
        Vector2 from = new Vector2(t.rt.anchoredPosition.x, -t.rt.anchoredPosition.y), over = new Vector2(SlotX - TapeW / 2f, ConsoleY + 22f - TapeH);
        var hand = new MenuHand.Set(root);
        Vector2 grip = new Vector2(TapeW - 4f, 58f), hold = from + grip;
        Vector2 far = new Vector2(hold.x + 40f + Mathf.Max(0f, (330f - hold.x) * 0.8f), 300f);
        for (float k = 0f; k < 1f; k += Time.unscaledDeltaTime / ReachTime)
        {
            float e = 1f - (1f - k) * (1f - k);
            hand.Pose(Vector2.Lerp(far, hold + new Vector2(8f, 0f), e), from, Elbow(hold.x) * e, true);
            yield return null;
        }
        hand.Pose(hold, from, Elbow(hold.x), false);
        Sfx.PlayVaried(Sfx.Lib?.putDown, 0.3f);
        yield return new WaitForSecondsRealtime(GripTime);
        float lag = 14f * Mathf.Sign(over.x - from.x);
        for (float k = 0f; k < 1f; k += Time.unscaledDeltaTime / FlyTime)
        {
            float e = Mathf.SmoothStep(0f, 1f, k);
            Vector2 p = Vector2.Lerp(from, over, e) + Vector2.down * (14f * Mathf.Sin(e * Mathf.PI));
            Put(t, p.x, p.y, 14f);
            hand.Pose(p + grip, p, Elbow(p.x + grip.x) - lag * Mathf.Sin(k * Mathf.PI), false); // dirsek geride kalır
            yield return null;
        }
        t.shadow.enabled = false;
        Sfx.Play(Sfx.Lib?.tapeIn, 0.9f);
        Vector2 inside = over + Vector2.up * (TapeH - Peek);
        float elbow = Elbow(over.x + grip.x);
        for (float k = 0f; k < 1f; k += Time.unscaledDeltaTime / DropTime) // el aşağı bastırdıkça kasetin üst ucuna kayar
        {
            Press(t, hand, over, Mathf.Lerp(over.y, inside.y + 3f, k * k), Mathf.Lerp(grip.y, 17f, k), elbow);
            yield return null;
        }
        Press(t, hand, over, inside.y + 3f, 17f, elbow);
        led.color = new Color32(0x5C, 0xF0, 0x8C, 0xFF);
        yield return new WaitForSecondsRealtime(0.07f);
        Press(t, hand, over, inside.y, 17f, elbow);
        yield return new WaitForSecondsRealtime(0.1f);
        Vector2 last = inside + new Vector2(grip.x + 14f, 18f);
        for (float k = 0f; k < 1f; k += Time.unscaledDeltaTime / LeaveTime)
        {
            hand.Pose(Vector2.Lerp(last, new Vector2(last.x + 90f, 310f), k * k), inside, elbow * (1f - k), true, true);
            yield return null;
        }
        hand.Destroy();
        if (t.kind == Kind.Exit)
        {
            GameState.Instance.SaveLoad();
#if UNITY_EDITOR
            UnityEditor.EditorApplication.ExitPlaymode();
#else
            Application.Quit();
#endif
            yield break;
        }
        TvFeel.SwitchChannel();
        Sfx.Play(Sfx.Lib?.tvOn, 0.7f);
        yield return new WaitForSecondsRealtime(0.7f);
        if (t.kind == Kind.New) GameState.Instance.ResetProgress();
        SceneLoader.LoadHome();
    }

    // Kol ekranın altından, ortanın biraz sağından gelir: el sola uzandıkça dirsek sağda kalır
    private static float Elbow(float x) => Mathf.Clamp(38f - (x - 120f) * 0.345f, -30f, 40f);

    private static void Press(Tape t, MenuHand.Set hand, Vector2 over, float y, float grip, float elbow)
    {
        Put(t, over.x, y, 0f);
        hand.Pose(new Vector2(over.x + TapeW - 4f, y + grip), new Vector2(over.x, y), elbow, false);
    }

    // ---- Kayıt varken yeni oyun: önce sorulur, "Hayır" seçili gelir
    private bool yes;
    private Image[] marks;

    private void Ask()
    {
        yes = false;
        ask = Ui.Stretch(transform, "Ask");
        Ui.Image(ask, null, new Color(0f, 0f, 0.05f, 0.45f), raycast: true);
        var panel = Ui.Rect(ask, "Panel", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(250f, 92f));
        Ui.Border(Ui.Image(panel, null, new Color32(0x26, 0x2E, 0x86, 0xF6), raycast: true), Ui.White);
        Ui.Text(Ui.Rect(panel, "Text", new Vector2(0.5f, 1f), new Vector2(0f, -12f), new Vector2(236f, 34f)),
            Loc.T("Eski kaydın silinecek.\nBaştan başlansın mı?", "Your old save will be erased.\nStart over?"), 11, TextAlignmentOptions.Center);
        marks = new Image[2];
        for (int i = 0; i < 2; i++)
        {
            bool answer = i == 1;
            var rt = Ui.Rect(panel, answer ? "Yes" : "No", new Vector2(0.5f, 0f), new Vector2(answer ? 56f : -56f, 12f), new Vector2(100f, 22f));
            marks[i] = Ui.Image(rt, null, Color.white, raycast: true);
            var text = Ui.Text(Ui.Stretch(rt, "Label"), answer ? Loc.T("Evet", "Yes") : Loc.T("Hayır", "No"), 11, TextAlignmentOptions.Center);
            text.textWrappingMode = TextWrappingModes.NoWrap;
            var touch = rt.gameObject.AddComponent<TapeTouch>();
            touch.Entered = () => { if (yes != answer) Mark(answer); };
            touch.Clicked = () => Answer(answer);
        }
        Mark(false);
    }

    private void Mark(bool on)
    {
        yes = on;
        for (int i = 0; i < 2; i++)
        {
            bool lit = (i == 1) == yes;
            marks[i].color = lit ? Ui.White : new Color(1f, 1f, 1f, 0.08f);
            marks[i].GetComponentInChildren<TextMeshProUGUI>().color = lit ? new Color32(0x16, 0x1A, 0x44, 0xFF) : (Color32)Ui.White;
        }
    }

    private void AskKeys(Keyboard kb)
    {
        if (kb.leftArrowKey.wasPressedThisFrame || kb.aKey.wasPressedThisFrame) Mark(false);
        else if (kb.rightArrowKey.wasPressedThisFrame || kb.dKey.wasPressedThisFrame) Mark(true);
        else if (kb.escapeKey.wasPressedThisFrame) Answer(false);
        else if (kb.enterKey.wasPressedThisFrame && !kb.altKey.isPressed || kb.numpadEnterKey.wasPressedThisFrame || kb.spaceKey.wasPressedThisFrame) Answer(yes);
    }

    // Soru açıkken Esc onu kapatır, ayarları açmaz (PauseMenu bakar)
    public bool Asking => ask != null || closedFrame == Time.frameCount;
    public bool Locked => busy || Asking;
    private int closedFrame = -1;

    private void Answer(bool on)
    {
        Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
        Destroy(ask.gameObject);
        ask = null;
        closedFrame = Time.frameCount;
        if (on) StartCoroutine(Insert(tapes[selected]));
    }
}

// Duran fare açılan menüde seçimi değiştirmesin diye girişe değil harekete bakılır
public class TapeTouch : MonoBehaviour, IPointerMoveHandler, IPointerClickHandler
{
    public System.Action Entered, Clicked;
    public void OnPointerMove(PointerEventData e) => Entered?.Invoke();
    public void OnPointerClick(PointerEventData e) { if (e.button == PointerEventData.InputButton.Left) Clicked?.Invoke(); }
}
