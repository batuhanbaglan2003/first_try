using UnityEditor;
using UnityEngine;

// Geliştirme kolaylıkları. Oyunun kendisine dahil değildir.
public static class DevTools
{
    // Duraklatma menüsündeki "Oyunu sıfırla" gelene kadar kaydı buradan sileriz.
    [MenuItem("Dört Tüp/Kaydı sil", priority = 40)]
    public static void DeleteSave()
    {
        if (Application.isPlaying) GameState.Instance.ResetProgress();
        else SaveSystem.Delete();
        Debug.Log("[DevTools] Kayıt silindi.");
    }

    // WebGL ve itch.io ayarları (GDD 17.4): Gzip, sıkıştırma çözülemezse yedek, 960x540 pencere (480x270 arena görüntüsünün tam 2 katı).
    [MenuItem("Dört Tüp/WebGL ayarlarını uygula", priority = 41)]
    public static void ApplyWebGLSettings()
    {
        PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip;
        PlayerSettings.WebGL.decompressionFallback = true;
        PlayerSettings.defaultWebScreenWidth = 960;
        PlayerSettings.defaultWebScreenHeight = 540;
        PlayerSettings.runInBackground = true;
        AssetDatabase.SaveAssets();
        Debug.Log("[DevTools] WebGL ayarları uygulandı.");
    }
}
