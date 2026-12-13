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
}
