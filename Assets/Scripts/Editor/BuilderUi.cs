using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

// Builder'ın arayüz kısmı: her sahnede bir Canvas ve EventSystem.
// Arayüzün içeriğini sahne açılınca ilgili scriptler koddan kurar (ArenaHud, WeaponTreeUI, PauseMenu...).
public static partial class PrototypeBuilder
{
    // 640x360 referans (GDD 14.1). 1280x720'de tam 2 kat büyür.
    static RectTransform CreateCanvas()
    {
        var go = new GameObject("UI", typeof(RectTransform));
        var canvas = go.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.pixelPerfect = false;

        var scaler = go.AddComponent<CanvasScaler>();
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(640, 360);
        scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.MatchWidthOrHeight;
        scaler.matchWidthOrHeight = 0.5f;

        go.AddComponent<GraphicRaycaster>();
        SetUiSkin(go.AddComponent<UiSkin>());

        var es = new GameObject("EventSystem");
        es.AddComponent<EventSystem>();
        es.AddComponent<InputSystemUIInputModule>(); // yeni Input System (GDD 3)

        return (RectTransform)go.transform;
    }

    // Canvas altında tam ekran bir katman (sıra: önce eklenen arkada kalır)
    static RectTransform CreateLayer(RectTransform canvas, string name)
    {
        var go = new GameObject(name, typeof(RectTransform));
        var rt = (RectTransform)go.transform;
        rt.SetParent(canvas, false);
        rt.anchorMin = Vector2.zero;
        rt.anchorMax = Vector2.one;
        rt.offsetMin = rt.offsetMax = Vector2.zero;
        return rt;
    }

    // Sprite dizisi alanı (SetRefs sadece tek referans yazar)
    static void SetSprites(Object target, string name, Sprite[] sprites)
    {
        var so = new SerializedObject(target);
        var prop = so.FindProperty(name);
        if (prop == null) { Debug.LogError($"[PrototypeBuilder] {target.GetType().Name}.{name} bulunamadı"); return; }
        prop.arraySize = sprites.Length;
        for (int i = 0; i < sprites.Length; i++) prop.GetArrayElementAtIndex(i).objectReferenceValue = sprites[i];
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    static void SetRefs(Object target, params (string name, Object value)[] refs)
    {
        var so = new SerializedObject(target);
        foreach (var (name, value) in refs)
        {
            var prop = so.FindProperty(name);
            if (prop == null) Debug.LogError($"[PrototypeBuilder] {target.GetType().Name}.{name} bulunamadı");
            else prop.objectReferenceValue = value;
        }
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // Müzik açılmadan bellekte durur
    static void KeepCompressed(string file)
    {
        if (AssetImporter.GetAtPath(file) is not AudioImporter imp || imp.defaultSampleSettings.loadType == AudioClipLoadType.CompressedInMemory) return;
        var set = imp.defaultSampleSettings;
        set.loadType = AudioClipLoadType.CompressedInMemory;
        imp.defaultSampleSettings = set;
        imp.SaveAndReimport();
    }

    // Ses yöneticisi ve kütüphanesi (GDD 15). Kütüphane sadece yoksa oluşturulur, sesler sonra elle eklenir.
    // Sesler (GDD 15): Assets/Audio/Sfx içindeki dosya adı, SoundLibrary alanının adıdır; silah atışları "at_<silah dosyası>".
    // Müzikler Assets/Audio/Music içinde. Dosyaları Tools/ses/savas_sesleri.py ve muzik.py üretir.
    public static string BindSounds()
    {
        const string dir = "Assets/Audio/Sfx/";
        var lib = AssetDatabase.LoadAssetAtPath<SoundLibrary>("Assets/Data/SoundLibrary.asset");
        int n = 0;
        string missing = "";
        foreach (var f in typeof(SoundLibrary).GetFields())
        {
            if (f.FieldType != typeof(AudioClip)) continue;
            bool song = f.Name.EndsWith("Music");
            string file = song ? "Assets/Audio/Music/" + f.Name + ".ogg" : dir + f.Name + ".wav";
            if (song) KeepCompressed(file);
            var clip = AssetDatabase.LoadAssetAtPath<AudioClip>(file);
            if (clip == null) { missing += f.Name + " "; continue; }
            f.SetValue(lib, clip);
            n++;
        }
        AudioClip[] Songs(string folder) => AssetDatabase.FindAssets("t:AudioClip", new[] { "Assets/Audio/Music/" + folder }).Select(AssetDatabase.GUIDToAssetPath).OrderBy(p => p)
            .Select(p => { KeepCompressed(p); return AssetDatabase.LoadAssetAtPath<AudioClip>(p); }).ToArray();
        lib.arenaSongs = Songs("Arena");
        lib.intros = Songs("Giris");
        n += lib.arenaSongs.Length + lib.intros.Length;
        EditorUtility.SetDirty(lib);
        foreach (var guid in AssetDatabase.FindAssets("t:WeaponData", new[] { "Assets/Data/Weapons" }))
        {
            var w = AssetDatabase.LoadAssetAtPath<WeaponData>(AssetDatabase.GUIDToAssetPath(guid));
            var clip = AssetDatabase.LoadAssetAtPath<AudioClip>(dir + "at_" + w.name + ".wav");
            if (clip == null) { missing += w.name + " "; continue; }
            w.fireSound = clip;
            EditorUtility.SetDirty(w);
            n++;
        }
        AssetDatabase.SaveAssets();
        return n + " ses bağlı, eksik: " + (missing == "" ? "yok" : missing);
    }

    static void CreateAudioManager()
    {
        const string path = "Assets/Data/SoundLibrary.asset";
        var lib = AssetDatabase.LoadAssetAtPath<SoundLibrary>(path);
        if (lib == null)
        {
            lib = ScriptableObject.CreateInstance<SoundLibrary>();
            AssetDatabase.CreateAsset(lib, path);
        }
        var am = new GameObject("AudioManager").AddComponent<AudioManager>();
        SetRefs(am, ("library", lib));
    }

    // Odadaki nesnenin üstündeki "E" işareti (dünya içinde sprite)
    static GameObject CreatePrompt(GameObject owner, float height)
    {
        var go = new GameObject("Prompt");
        go.transform.SetParent(owner.transform, false);
        // Sahibin ölçeği işareti bozmasın: dünya ölçeği 1 olacak şekilde ters ölçek
        Vector3 s = owner.transform.lossyScale;
        go.transform.localScale = new Vector3(1f / s.x, 1f / s.y, 1f);
        go.transform.position = owner.transform.position + Vector3.up * height;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = LoadSprite("KeyE");
        sr.color = White;
        sr.sortingOrder = 30;
        sr.sharedMaterial = UnlitMaterial;
        go.SetActive(false);
        return go;
    }
}
