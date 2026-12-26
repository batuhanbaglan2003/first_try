using System;
using UnityEngine;

// Kaydedilen her şey (GDD 16). Silahlar standdaki sıralarıyla tutulur:
// 0 Tek Atış, 1 Üçlü Atış, 2 Sniper, 3 Taramalı, 4 Bomba Atar,
// 5 Pompalı, 6 Buz Tüfeği, 7 Şimşek, 8 Mayın Bırakıcı, 9 Alev Püskürtücü, 10 Lazer, 11 Bumerang, 12 Güdümlü Roket,
// 13 Dolan Top, 14 Seken Disk, 15 Elektrik Küresi, 16 Yapışkan Bomba.
[Serializable]
public class SaveData
{
    public const int CurrentVersion = 8;
    public const int MaxWeapons = 17;

    public int version = CurrentVersion;
    public int[] tubes = new int[4];   // eve getirilen toplam orb, hiç azalmaz (GDD 10)
    public int[] wallet = { 50, 50, 50, 50 }; // harcanabilir orb; yeni oyun her renkten 50 ile başlar
    public bool[] unlockedWeapons = NewUnlocked();
    public int[] damageLevels = new int[MaxWeapons];
    public int[] rateLevels = new int[MaxWeapons];
    public int[] efficiencyLevels = new int[MaxWeapons];
    public int heartLevel;
    public int speedLevel;
    public int magnetLevel;
    public int dashLevel;
    public int shieldLevel; // GDD 7.3
    public int[] loadout = { -1, -1, -1, -1 }; // renk başına tura götürülen silah: kırmızı, mavi, sarı, yeşil (-1: boş)
    public int selectedWeapon;
    public int bestRound;
    public bool[] bossesDefeated = new bool[4]; // eski (0.8) dört boss, kullanılmıyor
    public bool[] sealedTubes = new bool[4]; // renk boss'u yenilen tüp mühürlenir (GDD 11.1)
    public bool[] placedPieces = new bool[4]; // boss'tan alınıp dış kapıya takılan parçalar (GDD 12.0)
    public bool[] cassettes = new bool[4]; // evde bulunan renk kasetleri (5d)
    public bool[] insertedCassettes = new bool[4]; // odaya taşınıp konsola takılanlar (HomeInsert)
    public int introStep;      // açılış (HomeCargo): kargo geldi, paket taşınıyor, kaset takıldı, bitti
    public int guideStep;      // rehber pilotun evdeki öğreticisi (HomeGuide): kaçıncı adımda
    public int told;           // pilotun bir kez söyledikleri: 0-3 renk kasetleri, 4 dış kapı (HomeGuide)
    public int toldMore;       // aynı şeyin 32'den sonraki bitleri
    public long lastSeen;      // son kaydın zamanı (UTC, DateTime.Ticks): uzun aradan sonra Bulut sorar
    public bool bossDefeated;  // final boss yenildi mi (GDD 11.2): arcade masası açılır
    public float playTime;     // toplam oynama süresi, saniye (bitiş ekranı için)
    public int arcadeBestRound; // arcade rekoru: ulaşılan en yüksek raund (GDD 11.3)

    // Sadece eski (sürüm 1) kayıttan aktarmak için. Yeni kayıtta hep 0.
    public int xp;

    static bool[] NewUnlocked()
    {
        var a = new bool[MaxWeapons];
        a[0] = true; // Tek Atış baştan açık
        return a;
    }

    // Silahın rengi stand sırasından gelir: 1-4, 5-8, 9-12, 13-16 hep kırmızı, mavi, sarı, yeşil. 0 temel silah (renksiz).
    public static EnemyColor ColorOf(int weaponIndex) => (EnemyColor)((weaponIndex - 1) % 4);

#if UNITY_EDITOR
    // Sadece test için (Editor menüsü): her şeyi açar ve son seviyeye çıkarır, tüpleri doldurur, boss'u yenilmiş sayar.
    public void DevMaxOut(UpgradeData u)
    {
        for (int i = 0; i < unlockedWeapons.Length; i++) unlockedWeapons[i] = true;
        for (int i = 0; i < SaveData.MaxWeapons; i++)
        {
            bool basic = i < u.weapons.Length && !u.weapons[i].weapon.colored;
            damageLevels[i] = basic ? u.baseWeaponCosts.Length : u.damageCosts.Length;
            rateLevels[i] = basic ? u.baseWeaponCosts.Length : u.rateCosts.Length;
            efficiencyLevels[i] = basic ? 0 : u.efficiencyCosts.Length;
        }
        heartLevel = u.heartCosts.Length;
        speedLevel = u.speedCosts.Length;
        magnetLevel = u.magnetCosts.Length;
        dashLevel = u.dashCosts.Length;
        shieldLevel = u.shieldCosts.Length;
        for (int c = 0; c < 4; c++)
        {
            tubes[c] = GameState.TubeTarget;
            wallet[c] = Mathf.Max(wallet[c], 9999);
            if (loadout[c] < 0) loadout[c] = c + 1;
            sealedTubes[c] = true;
            placedPieces[c] = true;
        }
        bossDefeated = true;
    }
#endif

    // Eski ya da bozuk kayıtta eksik dizi kalmasın.
    public void Validate()
    {
        if (version < 2) MigrateFromV1();
        if (version < 3) MigrateLoadoutV3();

        tubes = Fit(tubes, 4);
        wallet = Fit(wallet, 4);
        // Tüp hedefi düşünce (0.9: 4000 -> 1500) hedefi aşan orb kendi renginde cüzdana döner
        for (int i = 0; i < 4; i++)
            if (tubes[i] > GameState.TubeTarget)
            {
                wallet[i] += tubes[i] - GameState.TubeTarget;
                tubes[i] = GameState.TubeTarget;
            }
        unlockedWeapons = Fit(unlockedWeapons, MaxWeapons);
        unlockedWeapons[0] = true;
        damageLevels = Fit(damageLevels, MaxWeapons);
        rateLevels = Fit(rateLevels, MaxWeapons);
        efficiencyLevels = Fit(efficiencyLevels, MaxWeapons);
        bossesDefeated = Fit(bossesDefeated, 4);
        sealedTubes = Fit(sealedTubes, 4);
        cassettes = Fit(cassettes, 4);
        placedPieces = Fit(placedPieces, 4);
        // Sürüm 3: parça boss yenilince kendiliğinden takılıydı
        if (version < 4)
        {
            for (int i = 0; i < 4; i++) placedPieces[i] = sealedTubes[i];
            version = 4;
        }
        // Sürüm 4: rehber yoktu, evi zaten biliyor
        if (version < 5)
        {
            guideStep = HomeGuide.Done;
            version = 5;
        }
        // Sürüm 5: açılış yoktu
        if (version < 6)
        {
            introStep = HomeCargo.Done;
            version = 6;
        }
        // Sürüm 6: bulunan kaset kendiliğinden takılıydı
        insertedCassettes = Fit(insertedCassettes, 4);
        if (version < 7)
        {
            for (int i = 0; i < 4; i++) insertedCassettes[i] = cassettes[i];
            version = 7;
        }
        // Sürüm 7: geliştirmelerin adımı az ve büyüktü (UpgradeData 5). Aynı güç, arada kalan yukarı yuvarlanır
        if (version < 8)
        {
            for (int i = 0; i < MaxWeapons; i++)
            {
                damageLevels[i] = Steps(damageLevels[i], 3, 5);
                rateLevels[i] = Steps(rateLevels[i], 3, 5);
                // Eski ilk seviye atışı yukarı yuvarlıyordu: tek atışlık silahlarda iki katıydı, Lazer'de (10) 8 atıştı
                bool single = i == 2 || i == 4 || i == 5 || i == 8 || i == 12 || i == 13 || i == 15 || i == 16;
                efficiencyLevels[i] = efficiencyLevels[i] == 1 ? (single ? 4 : i == 10 ? 3 : 2) : Steps(efficiencyLevels[i], 2, 4);
            }
            heartLevel = Steps(heartLevel, 5, 10);
            speedLevel = Steps(speedLevel, 3, 5);
            magnetLevel = Steps(magnetLevel, 3, 5);
            dashLevel = Steps(dashLevel, 2, 3);
            version = 8;
        }
        loadout = Fit(loadout ?? new[] { -1, -1, -1, -1 }, 4);
        for (int c = 0; c < 4; c++)
        {
            int w = loadout[c];
            if (w <= 0 || w >= MaxWeapons || !unlockedWeapons[w] || (int)ColorOf(w) != c) loadout[c] = -1;
        }
        if (selectedWeapon < 0 || selectedWeapon >= MaxWeapons || !unlockedWeapons[selectedWeapon]) selectedWeapon = 0;
    }

    // Sürüm 1: XP vardı, silah sırası Tek, Üçlü, Taramalı, Sniper idi.
    // XP her renge eşit bölünür, silahlar yeni sıraya taşınır, açık renkli silahlar tura seçilir.
    private void MigrateFromV1()
    {
        wallet = Fit(wallet, 4);
        for (int i = 0; i < 4; i++) wallet[i] += xp / 4 + (i < xp % 4 ? 1 : 0);
        xp = 0;

        int[] newIndex = { 0, 1, 3, 2 }; // eski sıra -> yeni sıra
        var oldUnlocked = Fit(unlockedWeapons, 4);
        var oldDamage = Fit(damageLevels, 4);
        var oldRate = Fit(rateLevels, 4);
        unlockedWeapons = new bool[MaxWeapons];
        damageLevels = new int[MaxWeapons];
        rateLevels = new int[MaxWeapons];
        for (int i = 0; i < 4; i++)
        {
            unlockedWeapons[newIndex[i]] = oldUnlocked[i];
            damageLevels[newIndex[i]] = oldDamage[i];
            rateLevels[newIndex[i]] = oldRate[i];
        }
        selectedWeapon = selectedWeapon >= 0 && selectedWeapon < 4 ? newIndex[selectedWeapon] : 0;

        loadout = new[] { -1, -1 };
        int n = 0;
        for (int i = 1; i < MaxWeapons && n < 2; i++)
            if (unlockedWeapons[i]) loadout[n++] = i;

        version = 2;
    }

    // Sürüm 2: tura en fazla 2 renkli silah gidiyordu. Seçilenler kendi renklerine yerleşir,
    // boş kalan renge o rengin ilk açık silahı seçilir (GDD 7.4).
    private void MigrateLoadoutV3()
    {
        unlockedWeapons = Fit(unlockedWeapons, MaxWeapons);
        var next = new[] { -1, -1, -1, -1 };
        if (loadout != null)
            foreach (int w in loadout)
                if (w > 0 && w < MaxWeapons && unlockedWeapons[w] && next[(int)ColorOf(w)] < 0) next[(int)ColorOf(w)] = w;
        for (int w = 1; w < MaxWeapons; w++)
            if (unlockedWeapons[w] && next[(int)ColorOf(w)] < 0) next[(int)ColorOf(w)] = w;
        loadout = next;
        version = 3;
    }

    // Eski adım sayısındaki seviyenin yeni adım sayısındaki karşılığı
    static int Steps(int level, int from, int to) => (Mathf.Clamp(level, 0, from) * to + from - 1) / from;

    static T[] Fit<T>(T[] a, int length)
    {
        if (a != null && a.Length == length) return a;
        var fixedArr = new T[length];
        if (a != null) Array.Copy(a, fixedArr, Mathf.Min(a.Length, length));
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
            try
            {
                string json = PlayerPrefs.GetString(Key);
                data = JsonUtility.FromJson<SaveData>(json);
                // Sürüm alanı olmayan çok eski kayıt da sürüm 1 sayılır
                if (data != null && !json.Contains("\"version\"")) data.version = 1;
            }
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
