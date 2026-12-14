using TMPro;
using UnityEngine;

// Odanın sağındaki arcade masası (GDD 11.3): final boss yenilene kadar kilitli.
// Açıkken E ile arcade turu başlar. Üstünde rekor yazar.
public class ArcadeTable : Interactable
{
    [SerializeField] private RectTransform uiLayer; // yazının konduğu arayüz katmanı
    [SerializeField] private SpriteRenderer screen;  // masanın ekranı: kilitliyken sönük
    [SerializeField] private GameObject lockIcon;

    private TextMeshProUGUI label;
    private Camera cam;

    private static bool Unlocked => GameState.Instance.Data.bossDefeated;

    private void Start()
    {
        cam = Camera.main;
        if (uiLayer != null)
            label = Ui.Text(Ui.Rect(uiLayer, "ArcadeLabel", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(170, 22)),
                "", 9, TextAlignmentOptions.Center, new Color(0.72f, 0.74f, 0.82f));
        Refresh();
        GameState.Instance.Changed += Refresh;
    }

    private void OnDestroy()
    {
        if (GameState.HasInstance) GameState.Instance.Changed -= Refresh;
    }

    private void Refresh()
    {
        bool open = Unlocked;
        if (label != null) label.text = ""; // yazı yok (GDD 12): rekor üst şeritte
        if (screen != null) screen.color = open ? new Color32(0x8A, 0xE6, 0xFF, 0xFF) : new Color32(0x2A, 0x2E, 0x40, 0xFF);
        if (lockIcon != null) lockIcon.SetActive(!open);
    }

    private void LateUpdate()
    {
        if (label == null || cam == null) return;
        label.enabled = !HubPanels.AnyOpen;
        Vector2 pos = cam.WorldToScreenPoint(transform.position + Vector3.up * 2.35f);
        RectTransformUtility.ScreenPointToLocalPointInRectangle(uiLayer, pos, null, out Vector2 local);
        label.rectTransform.anchoredPosition = local;
    }

    protected override void Interact()
    {
        if (!Unlocked) return;
        Sfx.Play(Sfx.Lib?.portalEnter);
        GameState.Instance.StartArcade();
    }

    protected override void NearChanged(bool near)
    {
        if (near) HubHud.SetHint(this, Unlocked ? Loc.T("E: arcade (sınırsız mermi)", "E: arcade (unlimited ammo)") + " · " + GameState.Instance.ArcadeRecordText() : Loc.T("Kilitli: önce Çekirdek'i yen", "Locked: defeat the Core first"));
        else HubHud.ClearHint(this);
    }
}
