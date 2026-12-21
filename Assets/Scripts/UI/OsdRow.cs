using System;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

// Duraklatma menüsünün bir satırı (eski TV'lerin ekran üstü menüsü): solda ad, sağda değer ya da kademeli çubuk.
// Seçili satır beyaz şerit olur, yazısı koyulaşır. Seçimi ve tuşları PauseMenu yönetir.
public class OsdRow : MonoBehaviour, IPointerEnterHandler, IPointerDownHandler, IPointerClickHandler, IDragHandler
{
    public const int Steps = 10;
    static readonly Color Ink = new Color32(0x16, 0x1A, 0x44, 0xFF);

    public Action Hovered, Pressed;   // fare üstüne geldi, satır çalıştı
    public Func<string> Value;        // "< TV >" gibi seçenek
    public Func<int> Level;           // 0-10 kademe
    public Action<int> SetLevel;

    private Image back;
    private TextMeshProUGUI label, value;
    private RectTransform barArea;
    private Image[] bars;
    private bool selected;

    public void Build(string text, float width, float height)
    {
        back = Ui.Image((RectTransform)transform, null, Color.clear, raycast: true);
        label = Text("Label", new Vector2(0f, 0.5f), 10f, width - 20f, TextAlignmentOptions.Left);
        label.text = text;
        if (Value != null) value = Text("Value", new Vector2(1f, 0.5f), -10f, 110f, TextAlignmentOptions.Right);
        if (Level != null)
        {
            barArea = Ui.Rect(transform, "Bars", new Vector2(1f, 0.5f), new Vector2(-10f, 0f), new Vector2(Steps * 9f - 3f, 14f));
            bars = new Image[Steps];
            for (int i = 0; i < Steps; i++) // odadaki VOL göstergesi gibi: sağa doğru uzayan çubuklar
                bars[i] = Ui.Image(Ui.Rect(barArea, "Bar" + i, Vector2.zero, new Vector2(i * 9f, 0f), new Vector2(6f, 5f + i)), null, Ui.White);
        }
        Refresh();
    }

    private TextMeshProUGUI Text(string name, Vector2 anchor, float x, float w, TextAlignmentOptions align)
    {
        var t = Ui.Text(Ui.Rect(transform, name, anchor, new Vector2(x, 1f), new Vector2(w, 16f)), "", 11, align);
        t.textWrappingMode = TextWrappingModes.NoWrap;
        return t;
    }

    public void Select(bool on)
    {
        selected = on;
        Refresh();
    }

    public void Refresh()
    {
        Color ink = selected ? Ink : Ui.White;
        back.color = selected ? Ui.White : Color.clear;
        label.color = ink;
        if (value != null)
        {
            value.text = "< " + Value() + " >";
            value.color = ink;
        }
        if (bars == null) return;
        int lit = Level();
        for (int i = 0; i < Steps; i++)
        {
            Color c = ink;
            if (i >= lit) c.a = 0.25f;
            bars[i].color = c;
        }
    }

    public void OnPointerEnter(PointerEventData e) => Hovered?.Invoke();

    public void OnPointerDown(PointerEventData e)
    {
        if (e.button == PointerEventData.InputButton.Left && Level != null) FromPointer(e);
    }

    // Düğme bırakılınca çalışır: basarken çalışsaydı "Devam et" silahı da ateşlerdi
    public void OnPointerClick(PointerEventData e)
    {
        if (e.button == PointerEventData.InputButton.Left) Pressed?.Invoke();
    }

    public void OnDrag(PointerEventData e)
    {
        if (Level != null) FromPointer(e);
    }

    // İmleç hangi çubuğun üstündeyse ses o kademe; en soldaki çubuğun solu sessiz. Arayüz camda büküldüğü için nokta düzeltilir.
    private void FromPointer(PointerEventData e)
    {
        var cam = GetComponentInParent<Canvas>().rootCanvas.worldCamera;
        if (!RectTransformUtility.ScreenPointToLocalPointInRectangle(barArea, CrtEffect.CorrectScreenPoint(e.position), cam, out Vector2 p)) return;
        float x = p.x - barArea.rect.xMin;
        if (x < -14f && !e.dragging) return; // ada tıklamak sesi kapatmasın
        SetLevel(Mathf.Clamp(Mathf.CeilToInt((x + 1.5f) / 9f), 0, Steps));
    }
}
