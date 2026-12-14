using System;
using UnityEngine;

// Oyun dili (GDD 13): İngilizce (varsayılan) ya da Türkçe. Yazılar kodda iki dilde yan yana durur: Loc.T("Türkçe", "English").
// Seçim PlayerPrefs'te saklanır, duraklatma menüsünden değişir. Değişince açık sahne yeniden yüklenmeden
// sadece sonradan kurulan yazılar yeni dilde gelir; bu yüzden menü sahneyi yeniden yükler (odada) ya da bir sonraki sahnede geçer.
public static class Loc
{
    const string Key = "dorttup_lang"; // 1: İngilizce, 0: Türkçe
    static int cached = -1;

    public static bool En
    {
        get
        {
            if (cached < 0) cached = PlayerPrefs.GetInt(Key, 1);
            return cached == 1;
        }
    }

    public static event Action Changed;

    public static void SetEnglish(bool en)
    {
        cached = en ? 1 : 0;
        PlayerPrefs.SetInt(Key, cached);
        PlayerPrefs.Save();
        Changed?.Invoke();
    }

    public static string T(string tr, string en) => En ? en : tr;
}
