using UnityEditor;
using UnityEngine;

// Geliştirme kolaylıkları. Oyunun kendisine dahil değildir.
[InitializeOnLoad]
public static class DevTools
{
    const string HomeScene = "Assets/Scenes/Home.unity"; // gerçek ev: açıkken Play oradan başlar
    const string MenuScene = "Assets/Scenes/Menu.unity";
    const string RebuildFlag = "Tools/aseprite/.rebuild_unity";

    // Play'e basınca editörde hangi sahne açık olursa olsun oyun ana menüden başlar (gerçek oyundaki gibi).
    static DevTools()
    {
        EditorApplication.delayCall += () => { SetStartScene(); CheckRebuildFlag(); };
        UnityEditor.SceneManagement.EditorSceneManager.activeSceneChangedInEditMode += (_, _) => SetStartScene();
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
        string open = UnityEngine.SceneManagement.SceneManager.GetActiveScene().path;
        var home = AssetDatabase.LoadAssetAtPath<UnityEditor.SceneAsset>(open == HomeScene ? HomeScene : MenuScene);
        if (home != null) UnityEditor.SceneManagement.EditorSceneManager.playModeStartScene = home;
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

    // Windows deneme build'i: Builds/Windows (git'e girmez). Yeniden alınca üstüne yazar, oyuncunun kaydı durur
    // (kayıt şirket ve ürün adına bağlıdır, ad değişirse sıfırdan başlar).
    [MenuItem("Dört Tüp/Windows build al", priority = 42)]
    public static void BuildWindows()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode) { Debug.LogWarning("[DevTools] Önce Play'den çık."); return; }
        Build("Builds/Windows/" + PlayerSettings.productName + ".exe", BuildTarget.StandaloneWindows64, "Builds/sonuc.txt");
    }

    // Tarayıcı sürümü (itch.io): Builds/Web. Bitince Unity yeniden Windows hedefine döner
    [MenuItem("Dört Tüp/Tarayıcı build'i al", priority = 42)]
    public static void BuildWeb()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode) { Debug.LogWarning("[DevTools] Önce Play'den çık."); return; }
        try { Build("Builds/Web", BuildTarget.WebGL, "Builds/sonuc_web.txt"); }
        finally { EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Standalone, BuildTarget.StandaloneWindows64); }
    }

    static void Build(string path, BuildTarget target, string log)
    {
        var report = BuildPipeline.BuildPlayer(EditorBuildSettings.scenes, path, target, BuildOptions.None);
        var s = report.summary;
        string text = $"{s.result}, {s.totalErrors} hata, {s.totalSize / 1048576} MB, {s.totalTime.TotalSeconds:0} sn";
        foreach (var step in report.steps)
            foreach (var m in step.messages)
                if (m.type == LogType.Error || m.type == LogType.Exception) text += "\n" + m.content;
        System.IO.File.WriteAllText(log, text);
        Debug.Log("[DevTools] Build: " + text);
    }

    // Denge turu (PLAN 5c Parça 5): gerçek kaydı yedekler, boş kayıtla başlar. "Gerçek kaydı geri yükle" eski hâline döndürür.
    // Yedek ayrı bir anahtarda durur; zaten yedek varsa üstüne yazmaz (iki kez basılırsa gerçek kayıt kaybolmasın).
    const string BackupKey = SaveSystem.Key + "_backup";

    [MenuItem("Dört Tüp/Test: taze kayıtla başla (gerçeği yedekle)", priority = 43)]
    public static void FreshSave()
    {
        if (EditorApplication.isPlaying) { Debug.LogWarning("[DevTools] Önce Play'den çık."); return; }
        if (!PlayerPrefs.HasKey(BackupKey))
            PlayerPrefs.SetString(BackupKey, PlayerPrefs.GetString(SaveSystem.Key, ""));
        SaveSystem.Delete();
        PlayerPrefs.Save();
        Debug.Log("[DevTools] Gerçek kayıt yedeklendi, taze kayıtla başlanacak.");
    }

    [MenuItem("Dört Tüp/Test: gerçek kaydı geri yükle", priority = 44)]
    public static void RestoreRealSave()
    {
        if (EditorApplication.isPlaying) { Debug.LogWarning("[DevTools] Önce Play'den çık."); return; }
        if (!PlayerPrefs.HasKey(BackupKey)) { Debug.LogWarning("[DevTools] Yedek yok."); return; }
        string json = PlayerPrefs.GetString(BackupKey);
        if (string.IsNullOrEmpty(json)) PlayerPrefs.DeleteKey(SaveSystem.Key);
        else PlayerPrefs.SetString(SaveSystem.Key, json);
        PlayerPrefs.DeleteKey(BackupKey);
        PlayerPrefs.Save();
        Debug.Log("[DevTools] Gerçek kayıt geri yüklendi.");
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
