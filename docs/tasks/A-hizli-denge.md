# Görev A: Hızlı denge (17 Aralık test kararları)

**Kime:** Kod aracı (DeepSeek tabanlı ajan, Copilot ya da Antigravity köprüsü). Önce `AGENTS.md` dosyasını oku.
**Neden:** Oyun oyuncuyu yeterince germiyor: can 150'nin altına neredeyse hiç inmiyor, bazı özel raundlar ve harita parçaları etkisiz ya da göz yorucu (`docs/arsiv/TEST_NOTLARI_2026-12-17.md`).
**Dokunabileceğin dosyalar:** sadece aşağıda adı geçen `.cs` dosyaları. Sahne, prefab, `ProjectSettings/`, `Editor/` klasörü ve belgeler yok.
**Unity açamazsın:** derlemeyi ve denemeyi Claude Code ve kullanıcı yapar. Bu yüzden sadece sayı ve küçük mantık değiştir; yeni dosya, yeni sınıf, yeni Unity katmanı ekleme.
Her değişikliğin yanına kısa bir Türkçe yorum yaz: `// 0.67: ...` (neden değişti).

## İşler

### 1. Can ve kalkan (madde 10, 11)
- [x] `Assets/Scripts/Player/PlayerHealth.cs`: dalga sonunda can dolmasın ve kalkan yenilenmesin. `OnWaveCleared` içindeki `Heal(...)` ve `RefillShields()` çağrılarını kaldır (yöntemlerin kendisi kalsın, başka yerler kullanıyor). `WaveHeal` sabitini 0 yap ve yorumla.
  - Dikkat: boss savaşı başında kalkanın dolması kalmalı; sadece dalga sonu kalkıyor.
  - Arayüzde dalga yazısının altında "Can +%20" yazıyorsa o yazı da çıkmalı: `WaveHeal` kullanılan yerleri ara (`git grep WaveHeal`), yazı üreten yerde yüzde 0 ise satırı hiç gösterme.
- [x] `Assets/Scripts/Arena/ArenaFx.cs`, `DropPickups`:
  - `HealthDropChance` 0,03 → **0,015**.
  - Ara boss (`MiniBoss`): sadece **kalkan** paketi (can paketi yok).
  - Dalga sonu Bekçisi: kalkan paketi her zaman, can paketi **%50** ihtimalle.
  - Baskın Bekçisi: tek paket **%50** ihtimalle (yarısı hiç bırakmaz); bırakırsa can ya da kalkan yarı yarıya.

### 2. Hız şeridi (madde 20)
- [x] `Assets/Scripts/Arena/ArenaPieces.cs`: `LanePush` 3,5 → **17,5** (5 kat). Şerit oyuncuyu duvara ya da çukura doğru itiyorsa hareketin duvar kontrolü bozulmamalı; itme mevcut kodda nasıl uygulanıyorsa öyle kalsın, sadece sayı değişsin.

### 3. Renk Kalkancısı: az ama etkili (madde 22, 24)
Renk Kalkancısı başka düşmanlara kalkan veren düşmandır (`ColorWarden`).
- [x] `Assets/Scripts/Arena/WaveSpawner.cs`: tip istilası (`PickInvasionType`) Renk Kalkancısı'nı **hiç seçmesin**.
- [x] Aynı dosyada raundun tip karışımında Renk Kalkancısı'nın ağırlığını **yarıya** indir ve bir raundda aynı anda **en fazla 2** Renk Kalkancısı sahada olsun (sınır doluysa yerine o raundun başka bir tipi çıksın). Ağırlık ve sayım nasıl yapılıyorsa ona uy; yapı uygun değilse en küçük değişikliği yap ve raporda anlat.
- [x] `Assets/Scripts/Enemies/ColorWarden.cs`: daha az ama daha etkili: `AuraRadius` 4 → **5,5**, `Every` 2 → **1,5**. Canı (veri dosyasında) değişmesin.

### 4. Ortası boş düzende baskın (madde 26)
Çukurlu (şekilli) düzenlerde, özellikle ortası büyük çukur olan Çerçeve'de, Bekçi baskını kaçılamaz oluyor.
- [x] `Assets/Scripts/Arena/RoundManager.cs` ve `WaveSpawner.cs`: düzen çukurluysa (`ArenaLayout.Instance.HasPits`):
  - Bekçi baskınında ara boss **gelmesin** (`TryMiniBoss` baskından çağrıldığında false dönsün).
  - Baskındaki Bekçi sayısı **1 eksik** olsun (en az 2).

### 5. Tip istilası daha güçlü (madde 14)
- [x] `Assets/Scripts/Arena/WaveSpawner.cs`: tip istilasında
  - `invasionShare` 0,8 → **0,9**,
  - raundun düşman sayısı **%25 fazla**,
  - güçlü tür oranı normalin **+%15** fazlası (3. dalgadan önce de en az %10).

### 6. Bomba yağmuru daha korkutucu (madde 16)
- [x] `Assets/Scripts/Arena/Bombardment.cs`: tek tek değil **salvolar** hâlinde:
  - Her **1,6 sn**'de bir salvo; salvoda **3** bomba (4. dalgadan itibaren 4, 6. dalgadan itibaren 5).
  - Salvodaki bombalar farklı yerlerde: biri oyuncunun gideceği yere, diğerleri oyuncunun 2-7 birim çevresine, birbirinden en az 2 birim uzak.
  - Uyarı süresi `Fall` 1,2 → **0,95**; `Radius` 1,4 → **1,7**. Hasar aynı.
  - Raund bitince bütün bombalar temizlenmeli (şu an nasılsa öyle).

## Bu görevde OLMAYANLAR (yapma)
- Çukurların mermiyi durdurması (madde 23): `Pit` katmanını renk bariyeri de kullanıyor, fizik matrisine dokunmak bariyerleri bozar. Bunu Claude Code yapacak.
- Silahların orb harcaması (madde 5-7), Bekçi kademeleri (9a), boss'lar: ayrı görevler.

## Bitti sayılması için
- Kutuların hepsi `[x]`.
- Rapor: değişen her dosya ve her sayının eski → yeni değeri; uygulayamadığın ya da farklı uyguladığın her şey ve nedeni.
- Commit ve push yok. Claude Code Unity'de derleyip konsolu kontrol eder, kullanıcı oynar.
