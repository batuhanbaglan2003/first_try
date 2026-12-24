using System.Collections;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;

// TV'nin başına ilk oturuşta iki ekran görünümü tanıtılır (GDD 14.7): sağ-sol canlı değiştirir, E seçer.
// Sonradan F8'le ya da duraklatma menüsünden değişir. Seçim cihaza yazılır, bir daha sorulmaz.
public static class ScreenChoice
{
    private const string AskedKey = "crt_asked";
    private const float Width = 224f, RowHeight = 22f;
    static readonly Color OsdBlue = new Color32(0x26, 0x2E, 0x86, 0xF2);

    public static bool Needed => PlayerPrefs.GetInt(AskedKey, 0) == 0;

    public static IEnumerator Ask()
    {
        var hud = Object.FindAnyObjectByType<HubHud>();
        if (hud == null || !Needed) yield break;

        var panel = Ui.Rect(hud.transform, "ScreenChoice", new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(Width + 12f, RowHeight * 2f + 12f));
        Ui.Border(Ui.Image(panel, null, OsdBlue), Ui.White);
        var rt = Ui.Rect(panel, "Row", new Vector2(0.5f, 1f), new Vector2(0f, -6f), new Vector2(Width, RowHeight));
        var row = rt.gameObject.AddComponent<OsdRow>();
        row.Value = () => CrtEffect.Style == 1 ? Loc.T("TV", "TV") : Loc.T("Tüp", "Tube");
        row.Pressed = CrtEffect.ToggleStyle;
        row.Build(Loc.T("Ekran", "Screen"), Width, RowHeight);
        row.Select(true);
        Ui.Text(Ui.Rect(panel, "Keys", new Vector2(0.5f, 0f), new Vector2(0f, 7f), new Vector2(Width, 16f)),
            Loc.T("A D: değiştir   E: seç   Sonra: F8", "A D: change   E: pick   Later: F8"), 11, TextAlignmentOptions.Center);
        yield return null;

        while (true)
        {
            var k = Keyboard.current;
            if (k != null)
            {
                if (k.aKey.wasPressedThisFrame || k.dKey.wasPressedThisFrame || k.leftArrowKey.wasPressedThisFrame || k.rightArrowKey.wasPressedThisFrame)
                {
                    CrtEffect.ToggleStyle();
                    Sfx.Play(Sfx.Lib?.uiClick, 0.6f);
                }
                if (k.eKey.wasPressedThisFrame || k.enterKey.wasPressedThisFrame || k.spaceKey.wasPressedThisFrame || k.escapeKey.wasPressedThisFrame) break;
            }
            row.Refresh(); // F8 de değiştirebilir
            yield return null;
        }
        PlayerPrefs.SetInt(AskedKey, 1);
        Object.Destroy(panel.gameObject);
    }
}
