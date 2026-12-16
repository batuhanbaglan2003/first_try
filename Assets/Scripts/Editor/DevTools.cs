using UnityEditor;
using UnityEngine;

// Geliştirme kolaylıkları. Oyunun kendisine dahil değildir.
[InitializeOnLoad]
public static class DevTools
{
    const string HubScene = "Assets/Scenes/Hub.unity";
    const string RebuildFlag = "Tools/aseprite/.rebuild_unity";

    // Play'e basınca editörde hangi sahne açık olursa olsun oyun odadan başlar (gerçek oyundaki gibi).
    static DevTools()
    {
        EditorApplication.delayCall += () => { SetStartScene(); CheckRebuildFlag(); };
        EditorApplication.focusChanged += focused => { if (focused) EditorApplication.delayCall += CheckRebuildFlag; };
    }

    static void CheckRebuildFlag()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling || EditorApplication.isUpdating || !System.IO.File.Exists(RebuildFlag)) return;
        System.IO.File.Delete(RebuildFlag);
        AssetDatabase.Refresh();
        PrototypeBuilder.BuildAll();
    }

    static void SetStartScene()
    {
        var hub = AssetDatabase.LoadAssetAtPath<UnityEditor.SceneAsset>(HubScene);
        if (hub != null) UnityEditor.SceneManagement.EditorSceneManager.playModeStartScene = hub;
    }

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

    // Sadece test için: her şeyi açar ve son seviyeye çıkarır, tüpleri doldurur, boss'u yenilmiş sayar (arcade masası açılır).
    // Play modunda da çalışır: o an oynanan kayda uygulanır.
    [MenuItem("Dört Tüp/Test: kaydı fulle", priority = 42)]
    public static void MaxOutSave()
    {
        var upgrades = AssetDatabase.LoadAssetAtPath<UpgradeData>("Assets/Data/Upgrades.asset");
        if (EditorApplication.isPlaying)
        {
            GameState.Instance.Data.DevMaxOut(upgrades);
            GameState.Instance.SaveLoad();
        }
        else
        {
            var data = SaveSystem.Load();
            data.DevMaxOut(upgrades);
            SaveSystem.Save(data);
        }
        Debug.Log("[DevTools] Kayıt fullendi: bütün silahlar ve yükseltmeler son seviye, tüpler dolu, boss yenildi.");
    }
}
