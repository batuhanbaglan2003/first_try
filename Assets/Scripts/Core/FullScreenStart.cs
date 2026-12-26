#if UNITY_STANDALONE && !UNITY_EDITOR
using UnityEngine;

// Oyun her açılışta ekranın kendi çözünürlüğünde tam ekran gelir (GDD 13).
// Unity son pencere boyunu bilgisayarda saklar; bir kez küçük pencerede açılınca hep öyle açılıyordu.
// Alt+Enter o oturumda pencereye alır.
public static class FullScreenStart
{
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    private static void Apply()
    {
        var display = Screen.mainWindowDisplayInfo;
        Screen.SetResolution(display.width, display.height, FullScreenMode.FullScreenWindow);
    }
}
#endif
