using System;
using UnityEngine;

// Kaydedilen her şey (GDD 16). Silahlar ağaçtaki sıralarıyla (0-3) tutulur.
[Serializable]
public class SaveData
{
    public int version = 1;
    public int xp;
    public int[] tubes = new int[4];
    public bool[] unlockedWeapons = { true, false, false, false }; // Tek Atış baştan açık
    public int[] damageLevels = new int[4];
    public int[] rateLevels = new int[4];
    public int heartLevel;
    public int speedLevel;
    public int selectedWeapon;
    public bool[] bossesDefeated = new bool[4];

    // Eski ya da bozuk kayıtta eksik dizi kalmasın.
    public void Validate()
    {
        tubes = Fit(tubes);
        unlockedWeapons = Fit(unlockedWeapons);
        unlockedWeapons[0] = true;
        damageLevels = Fit(damageLevels);
        rateLevels = Fit(rateLevels);
        bossesDefeated = Fit(bossesDefeated);
        if (selectedWeapon < 0 || selectedWeapon > 3 || !unlockedWeapons[selectedWeapon]) selectedWeapon = 0;
    }

    static T[] Fit<T>(T[] a)
    {
        if (a != null && a.Length == 4) return a;
        var fixedArr = new T[4];
        if (a != null) Array.Copy(a, fixedArr, Mathf.Min(a.Length, 4));
        return fixedArr;
    }
}

// PlayerPrefs içinde tek bir JSON anahtarı (WebGL'de tarayıcının IndexedDB'sine yazılır).
public static class SaveSystem
{
    public const string Key = "dorttup_save";

    public static SaveData Load()
    {
        SaveData data = null;
        if (PlayerPrefs.HasKey(Key))
        {
            try { data = JsonUtility.FromJson<SaveData>(PlayerPrefs.GetString(Key)); }
            catch (Exception e) { Debug.LogWarning("Kayıt okunamadı, yeni oyun başlıyor: " + e.Message); }
        }
        data ??= new SaveData();
        data.Validate();
        return data;
    }

    public static void Save(SaveData data)
    {
        PlayerPrefs.SetString(Key, JsonUtility.ToJson(data));
        PlayerPrefs.Save();
    }

    public static void Delete()
    {
        PlayerPrefs.DeleteKey(Key);
        PlayerPrefs.Save();
    }
}
