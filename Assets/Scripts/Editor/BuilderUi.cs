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

    // Ses yöneticisi ve kütüphanesi (GDD 15). Kütüphane sadece yoksa oluşturulur, sesler sonra elle eklenir.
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
