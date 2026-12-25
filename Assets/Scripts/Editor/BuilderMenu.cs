using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Ana menü sahnesi: kamera, tuval, menü ve ayar paneli. İçeriği MainMenu kurar.
public static partial class PrototypeBuilder
{
    const string MenuPath = SceneDir + "/Menu.unity";

    [MenuItem("Dört Tüp/Menüyü kur", priority = 23)]
    public static void BuildMenu()
    {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        foreach (var name in new[] { "MenuTable", "MenuConsole", "MenuTapes", "MenuTitle", "MenuHand" }) PixelTexture("Assets/Resources/" + name + ".png");
        var previous = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Additive);
        UnityEngine.SceneManagement.SceneManager.SetActiveScene(scene);
        try
        {
            CreatePixelCamera(480, 270);
            CreateGlobalLight(1f);
            var canvas = CreateCanvas();
            CreateLayer(canvas, "Menu").gameObject.AddComponent<MainMenu>();
            CreateLayer(canvas, "Pause").gameObject.AddComponent<PauseMenu>();
            CreateAudioManager();
            EditorSceneManager.SaveScene(scene, MenuPath);
            AddSceneToBuild(MenuPath, first: true); // oyun menüyle açılır
        }
        finally
        {
            UnityEngine.SceneManagement.SceneManager.SetActiveScene(previous);
            EditorSceneManager.CloseScene(scene, true);
        }
    }

    // Masaüstü ikonu ve imleçler (ikon_oyun.py)
    [MenuItem("Dört Tüp/İkonu bağla", priority = 24)]
    public static void BindIcon()
    {
        PixelTexture("Assets/Resources/Cursors.png");
        var i = (TextureImporter)AssetImporter.GetAtPath("Assets/Resources/Cursors.png");
        i.isReadable = true;
        i.SaveAndReimport();
        var target = UnityEditor.Build.NamedBuildTarget.Standalone;
        var icons = System.Array.ConvertAll(PlayerSettings.GetIconSizes(target, IconKind.Application), size =>
        {
            string path = "Assets/Art/Icon/icon_" + size + ".png";
            PixelTexture(path);
            return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        });
        PlayerSettings.SetIcons(target, icons, IconKind.Application);
        PlayerSettings.SetIcons(UnityEditor.Build.NamedBuildTarget.Unknown, new[] { AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Icon/icon_256.png") }, IconKind.Any);
        AssetDatabase.SaveAssets();
    }

    static void PixelTexture(string path)
    {
        var i = (TextureImporter)AssetImporter.GetAtPath(path);
        i.textureType = TextureImporterType.Sprite;
        i.filterMode = FilterMode.Point;
        i.textureCompression = TextureImporterCompression.Uncompressed;
        i.mipmapEnabled = false;
        i.npotScale = TextureImporterNPOTScale.None;
        i.SaveAndReimport();
    }
}
