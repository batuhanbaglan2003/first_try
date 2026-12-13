using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.TextCore.LowLevel;

// Piksel font (m5x7, Daniel Linssen) için TextMeshPro font asset'i kurar ve varsayılan font yapar.
public static partial class PrototypeBuilder
{
    const string FontTtf = "Assets/Art/Fonts/m5x7.ttf";
    const string FontAssetPath = "Assets/Art/Fonts/m5x7.asset";

    // Oyunda geçen bütün harfler: ASCII + Türkçe + birkaç işaret
    const string FontChars =
        " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~" +
        "ÇĞİÖŞÜçğıöşü·→…×";

    static TMP_FontAsset EnsurePixelFont()
    {
        var fa = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(FontAssetPath);
        if (fa == null)
        {
            var font = AssetDatabase.LoadAssetAtPath<Font>(FontTtf);
            // 16 piksel örnekleme, yumuşatmasız (RASTER) çizim: harfler keskin piksel kalır
            fa = TMP_FontAsset.CreateFontAsset(font, 16, 1, GlyphRenderMode.RASTER, 256, 256,
                                               AtlasPopulationMode.Dynamic, true);
            fa.name = "m5x7";
            AssetDatabase.CreateAsset(fa, FontAssetPath);
            fa.atlasTextures[0].name = "m5x7 Atlas";
            AssetDatabase.AddObjectToAsset(fa.atlasTextures[0], fa);
            fa.material.name = "m5x7 Material";
            AssetDatabase.AddObjectToAsset(fa.material, fa);

            fa.TryAddCharacters(FontChars, out string missing);
            if (!string.IsNullOrEmpty(missing)) Debug.Log("m5x7'de olmayan harfler (yedek fonttan çizilecek): " + missing);
            fa.atlasPopulationMode = AtlasPopulationMode.Static;   // oyun sırasında asset değişmesin
        }

        fa.atlasTextures[0].filterMode = FilterMode.Point;

        // Fontta olmayan işaretler (· → gibi) TMP'nin varsayılan fontundan gelsin
        var fallback = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>("Assets/TextMesh Pro/Resources/Fonts & Materials/LiberationSans SDF.asset");
        if (fa.fallbackFontAssetTable == null) fa.fallbackFontAssetTable = new System.Collections.Generic.List<TMP_FontAsset>();
        if (fallback != null && !fa.fallbackFontAssetTable.Contains(fallback))
            fa.fallbackFontAssetTable.Add(fallback);
        EditorUtility.SetDirty(fa);

        // Bütün TextMeshPro yazılarının varsayılan fontu
        var settings = Resources.Load<TMP_Settings>("TMP Settings");
        var so = new SerializedObject(settings);
        so.FindProperty("m_defaultFontAsset").objectReferenceValue = fa;
        so.ApplyModifiedPropertiesWithoutUndo();
        AssetDatabase.SaveAssets();
        return fa;
    }
}
