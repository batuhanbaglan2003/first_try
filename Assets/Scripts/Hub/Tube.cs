using TMPro;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Odadaki renk tüpü (GDD 10, 12). Doluluğu GameState'ten okur, dolgu şeridini ona göre boyar.
// Tur özetinde orb'lar geldikçe doluluk sayı sayı artar (RunSummary). Dolan tüp parlar.
public class Tube : MonoBehaviour
{
    [SerializeField] private EnemyColor color;
    [SerializeField] private SpriteRenderer fill;   // alttan yukarı uzayan dolgu
    [SerializeField] private float innerHeight = 2.6f;
    [SerializeField] private RectTransform uiLayer; // "doluluk / 150" yazısının konduğu arayüz katmanı
    [SerializeField] private Light2D glow;          // hafif parıltı, dolunca güçlenir
    [SerializeField] private BossDoor door;

    public EnemyColor Color => color;
    public Vector3 Mouth => transform.position + Vector3.up * 1.4f; // orb'ların girdiği üst ağız

    private int shown;
    private TextMeshProUGUI label;
    private Camera cam;

    private void Start()
    {
        var state = GameState.Instance;
        shown = state.GetTube(color);
        // Tur özeti gösterilecekse bu turun orb'ları henüz akmamış gibi başlar.
        if (state.HasRunResult) shown -= state.GetLastRunAdded(color);

        // Yazı arayüzde durur: pikselli kamerayla küçülüp bulanıklaşmasın. Konumu tüpü izler.
        cam = Camera.main;
        if (uiLayer != null)
            label = Ui.Text(Ui.Rect(uiLayer, "TubeLabel_" + color, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(60, 12)),
                "", 9, TextAlignmentOptions.Center, color.ToColor());

        fill.color = color.ToColor();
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
        var t = fill.transform;
        t.localScale = new Vector3(t.localScale.x, innerHeight * ratio, 1);
        t.localPosition = new Vector3(0, -innerHeight / 2f + innerHeight * ratio / 2f, 0);
        fill.enabled = shown > 0;

        if (label != null) label.text = shown + " / " + GameState.TubeTarget;
        if (door != null) door.SetOpen(shown >= GameState.TubeTarget);
    }

    private void LateUpdate()
    {
        if (label == null || cam == null) return;
        label.enabled = !WeaponTreeUI.IsOpen;
        Vector2 screen = cam.WorldToScreenPoint(transform.position + Vector3.up * 1.85f);
        RectTransformUtility.ScreenPointToLocalPointInRectangle(uiLayer, screen, null, out Vector2 local);
        label.rectTransform.anchoredPosition = local;
    }

    private void Update()
    {
        if (glow == null) return;
        bool full = shown >= GameState.TubeTarget;
        // Doluluğa göre hafif ışık, dolunca nabız gibi atan güçlü ışık.
        glow.intensity = full ? 1.2f + 0.4f * Mathf.Sin(Time.time * 4f)
                              : 0.15f + 0.6f * shown / GameState.TubeTarget;
        glow.enabled = shown > 0;
    }
}
