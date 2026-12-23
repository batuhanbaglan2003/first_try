using TMPro;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Odadaki renk tüpü (GDD 10, 12). Doluluğu GameState'ten okur, dolgu şeridini ona göre boyar.
// Oyuncu önünde E basılı tutunca orb yüklenir (TubeLoader), doluluk sayı sayı artar. Dolan tüp parlar
// ve boss kapısının üstündeki kendi ışığını yakar (BossDoor kendisi bakar).
public class Tube : MonoBehaviour
{
    [SerializeField] private EnemyColor color;
    [SerializeField] private SpriteRenderer fill;   // alttan yukarı uzayan dolgu
    [SerializeField] private float innerHeight = 2.6f;
    [SerializeField] private RectTransform uiLayer; // doluluk yazısının konduğu arayüz katmanı
    [SerializeField] private Light2D glow;          // hafif parıltı, dolunca güçlenir
    [SerializeField] private HomeDoor door;         // evde tüp yoktur, kapının kendisi dolar (5d); o zaman fill boştur
    [SerializeField] private float mouthHeight = 1.4f, labelHeight = 1.85f;

    public EnemyColor Color => color;
    public bool IsDoor => door != null;
    public Vector3 Mouth => transform.position + Vector3.up * mouthHeight; // orb'ların girdiği üst ağız

    private int shown;
    public float ShownRatio => Mathf.Clamp01((float)shown / GameState.TubeTarget); // kablo bunu izler
    // Sayı sadece oyuncu tüpün önündeyken görünür (TubeLoader açar), dolgu zaten anlatıyor
    public bool ShowCount { get; set; }
    private TextMeshProUGUI label;
    private Camera cam;

    private void Start()
    {
        var state = GameState.Instance;
        shown = state.GetTube(color);

        // Yazı arayüzde durur: pikselli kamerayla küçülüp bulanıklaşmasın. Konumu tüpü izler.
        cam = Camera.main;
        if (uiLayer != null)
            label = Ui.Text(Ui.Rect(uiLayer, "TubeLabel_" + color, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(60, 12)),
                "", 9, TextAlignmentOptions.Center, color.ToColor());

        if (fill != null) fill.color = color.ToColor();
        if (glow != null) glow.color = color.ToColor();
        Refresh();
    }

    public void AddShown(int amount)
    {
        bool wasFull = shown >= GameState.TubeTarget;
        shown = Mathf.Min(GameState.TubeTarget, shown + amount);
        Refresh();
        if (!wasFull && shown >= GameState.TubeTarget) Sfx.Play(Sfx.Lib?.tubeFull);
    }

    private void Refresh()
    {
        float ratio = (float)shown / GameState.TubeTarget;
        if (door != null) door.SetLevel(ratio);
        if (fill != null)
        {
            var t = fill.transform;
            t.localScale = new Vector3(t.localScale.x, innerHeight * ratio, 1);
            t.localPosition = new Vector3(0, -innerHeight / 2f + innerHeight * ratio / 2f, 0);
            fill.enabled = shown > 0;
        }

        if (label != null) label.text = shown.ToString(); // tüpler yakın: "/1500" sığmaz
    }

    private void LateUpdate()
    {
        if (label == null || cam == null) return;
        label.enabled = ShowCount && !HubPanels.AnyOpen;
        Vector2 screen = cam.WorldToScreenPoint(transform.position + Vector3.up * labelHeight);
        RectTransformUtility.ScreenPointToLocalPointInRectangle(uiLayer, screen, uiLayer.GetComponentInParent<Canvas>().rootCanvas.worldCamera, out Vector2 local); // 0.69: tuval kameraya bağlı olabilir (CRT bombesi)
        label.rectTransform.anchoredPosition = local;
    }

    private void Update()
    {
        if (glow == null) return;
        bool full = shown >= GameState.TubeTarget;
        bool sealedTube = full && GameState.Instance.IsSealed(color);
        // Doluluğa göre hafif ışık, dolunca nabız gibi atan güçlü ışık (boss'u bekliyor).
        // Boss'u yenilip mühürlenince sabit, parlak yanar.
        glow.intensity = sealedTube ? 1.5f
                       : full ? 1.2f + 0.4f * Mathf.Sin(Time.time * 4f)
                              : 0.15f + 0.6f * shown / GameState.TubeTarget;
        if (door != null && GameState.Instance.HasCassette(color)) glow.intensity = 0.35f; // kaseti alınmış oda: ışığı söner
        if (fill != null) fill.color = sealedTube ? UnityEngine.Color.Lerp(color.ToColor(), UnityEngine.Color.white, 0.3f) : color.ToColor();
        glow.enabled = shown > 0;
    }
}
