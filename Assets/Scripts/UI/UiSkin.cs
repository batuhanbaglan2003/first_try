using UnityEngine;

// Menü kaplamasının sprite'larını (GDD 0.39) sahne açılırken Ui'ye verir. Paneller koddan kurulduğu için
// onlardan önce çalışır. Builder her sahnenin Canvas'ına ekler.
[DefaultExecutionOrder(-1000)]
public class UiSkin : MonoBehaviour
{
    [SerializeField] private Sprite bezel;
    [SerializeField] private Sprite screen;
    [SerializeField] private Sprite button;
    [SerializeField] private Sprite buttonOn;
    [SerializeField] private Sprite buttonDown;

    private void Awake()
    {
        Ui.BezelSprite = bezel;
        Ui.ScreenSprite = screen;
        Ui.ButtonSprite = button;
        Ui.ButtonOnSprite = buttonOn;
        Ui.ButtonDownSprite = buttonDown;
    }
}
