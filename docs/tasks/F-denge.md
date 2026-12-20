# Görev F: Denge paketi (19 Aralık, 2. test notları)

**Kime:** Kod aracı (Antigravity, Claude/GPT modeli). Önce `AGENTS.md` dosyasını oku.
**Neden:** Kullanıcının 2. testi (`docs/PLAN.md` → "2. test notları", O1-O11, T2): silahlar ileriki turlarda zayıf, 4. dalgadan sonra zorluk birden fırlıyor, bazı Bekçiler ve düşmanlar sadece mermi yiyor, bir Bekçi lazerinden kaçılamıyor.
**Dokunabileceğin dosyalar:** sadece aşağıda adı geçen `.cs` dosyaları. Bu görevde istisna olarak `Assets/Scripts/Editor/PrototypeBuilder.cs` içindeki silah sayılarına da dokunabilirsin (silah verisi orada kuruluyor). Sahne, prefab, `ProjectSettings/`, belgeler yok.
**Unity açamazsın:** derlemeyi, sahnedeki kayıtlı değerlerin eşitlenmesini ve konsolu Claude Code yapar, kullanıcı oynar. Yeni dosya, yeni sınıf, yeni Unity katmanı ekleme.
`[SerializeField]` alanların varsayılanını değiştirdiğinde sahnedeki eski değer geçerli kalabilir: raporda hangi alanları değiştirdiğini ayrıca listele, Claude Code sahneyi eşitler.
Her değişikliğin yanına kısa Türkçe yorum: `// 0.68: ...` (eski → yeni, neden).

## İşler

### 0. Önce düzelt: yoruma kaymış satırlar (hata)
`PrototypeBuilder.cs` silah tanımlarında 0.67 yorumları kodun ortasına girmiş, arkasındaki kod çalışmıyor:
- [x] Sniper: `// 0.67: 1,2 → 0,9 w.bulletSpeed = 30f;` → `w.bulletSpeed = 30f;` yeniden kod olsun, yorum satır sonunda kalsın.
- [x] Alev Püskürtücü: `// 0.67: menzil ~7,5 → ~6 birim w.randomSpread = 12f; w.bulletSize = ...; w.fadeOut = true;` → bu üç atama yeniden kod olsun.
- [x] Dosyada başka böyle satır var mı tara (`//` den sonra `w.` geçen satırlar); varsa düzelt, raporda yaz.

### 1. Silahlar (O1-O4)
`Assets/Scripts/Editor/PrototypeBuilder.cs`, `Assets/Scripts/Weapons/LaserMath.cs`, `Assets/Scripts/Core/UpgradeData.cs`
- [x] **Şimşek (O1):** hasar 9 → **13**, `chainCount` 2 → **3**, `chainRange` 4 → **5**, `arcRange` 10 → **11**. Açıklama yazısını yeni sayılara göre güncelle.
- [x] **Lazer (O2):** `LaserMath.Range` 9 → **13**, hasar 6 → **7**, `FullHits` 3 → **4**. Işın görüntüsü menzili `Range`'den okuyorsa ayrıca bir şey yapma; sabit sayı varsa onu da güncelle.
- [x] **Pompalı (O3):** hasar 6 → **9**, `projectiles` 8 → **9**, `knockback` 3 → **1,3** (düşmanları dağıtmasın, hafif sarssın), `lifetime` 0,6 → **0,65**. Açıklama: "9 iri saçma, dar küme. Yakından çok sert."
- [x] **Genel güç (O4):** `UpgradeData.damagePerLevel` 0,25 → **0,35**. Ayrıca bütün renkli silahlara (Tek Atış hariç) taban hasar **+%15**: her silahın `damage` değerini tek tek güncelle (yukarıdaki üç silah hariç, onlar zaten arttı), yuvarla, eski → yeni listesini rapora yaz.

### 2. Zorluk eğrisi (O5, O6)
`Assets/Scripts/Arena/WaveSpawner.cs` (gerekirse `RoundManager.cs`)
4. dalga 16. raundda başlar; şu an düşman sayısı raund başına +3 sınırsız artıyor, aralık 0,25'e iniyor, güçlü tür oranı ve Bekçi canı da artıyor; hepsi aynı anda bindiği için eğri kırılıyor.
- [x] Düşman sayısı: 15. raunddan sonra raund başına artış **yarıya** insin (`countPerRound` 3 → o raunddan sonra 1,5; yuvarla).
- [x] `minInterval` 0,25 → **0,32**.
- [x] Hız çarpanı en fazla **1,3** olsun (`speedMultiplier` için üst sınır).
- [x] Güçlü tür oranının üst sınırı %30 → **%25**.
- [x] `guardianHealthPerWave` aynı kalsın; ama 5. dalgadan sonra dalga başına artış yarıya insin (ör. 6. dalga: 600×5 + 300).
- [x] **Arcade (O6):** arcade'de 20. raunddan sonra düşman sayısı, hız ve aralık artık büyümesin (sabit kalsın); sadece can çarpanı yavaşça artmaya devam etsin. Arcade olup olmadığını `RunTracker.Arcade`'den oku.

### 3. Etkisiz Bekçiler ve düşmanlar (O8-O11)
- [x] **Kalkanlı Bekçi (O8)**, `Assets/Scripts/Enemies/Shielder.cs`: dönen kalkanına ek olarak **5 sn'de bir kalkan hamlesi**: 0,6 sn yerinde titreyip uyarı (mevcut `WarnProgress` düzeni varsa onu kullan), sonra oyuncuya doğru 0,35 sn hızlı atılma (hızı `moveSpeed`×3,5). Değerse temas hasarı normal.
- [x] **Düz asker Bekçisi (O8)**, `Assets/Scripts/Enemies/Runner.cs`: `GuardianDashEvery` 3 → **1,8**; her atılmanın sonunda etrafına **6 mermilik halka** (düşman mermi havuzu `EnemyBulletPool` ile; hız ve hasar Atıcı'nınkiyle aynı).
- [x] **Atıcı Bekçisinin lazeri (O9)**, `Assets/Scripts/Enemies/Shooter.cs`: mermi yelpazesi aynı kalsın. Lazer süpürmesi kaçılabilir olsun: `SweepWarn` 0,7 → **1,1**, `SweepTime` 0,9 → **1,6**, `SweepArc` 80 → **60**. Uyarı süresince süpürmenin **tamamı** (başlangıç ve bitiş açısı arası) soluk bir koni olarak görünsün, oyuncu nereye kaçacağını görsün. Oyuncu Bekçiye 3 birimden yakınsa süpürme başlamasın (yelpaze atsın).
- [x] **Bombacı (O10)**, `Assets/Scripts/Enemies/Exploder.cs`:
  - Normal: oyuncuya 6 birimden yakınken **1,5 kat hızlansın** (koşma), hızlanırken kendi renginde yanıp sönsün.
  - Bekçi: yürüme hızı `moveSpeed × 0,8` → **× 1,1**; mevcut Bekçi saldırısının (satır ~83) sıklığı **%50 artsın**.
- [x] **Prizma (O11)**, `Assets/Scripts/Enemies/Prism.cs` (sadece kendi renginden tam hasar alan): hasar kuralı aynı (`OtherDamage` 0,2). Daha tehditkâr olsun: `BeamEvery` 4 → **2,5**, `BeamLength` 9 → **12**, yürüme hızı **+%30**; güçlü (elit) Prizma tek ışın yerine **3 ışınlık yelpaze** (±20°) atsın.

### 4. Güçlü düşman görünümü (T2)
`Assets/Scripts/Enemies/Enemy.cs`
- [x] Elit (güçlü) normal düşmanların etrafındaki halka (`eliteRing`, `MakeRing("EliteRing"...)`) kalksın.
- [x] Yerine düşmanın kendisi parlasın: gövde sprite'ının arkasında aynı sprite'tan, biraz büyük (×1,15), beyaz ve yarı saydam bir kopya; alfası 0,25-0,6 arasında nabız gibi atsın (eski halkanın nabız kodunu kullan). Sprite her karede değiştiği için kopyanın sprite'ı `LateUpdate`'te gövdeyle eşitlensin. Bekçilerin kendi halkasına/efektine dokunma.

## Bu görevde OLMAYANLAR (yapma)
- Boss'lar (G paketi), boss can barı (H), çizimler, mermi sprite'ları, kart parlaması (I).
- Harita düzenleri (`ArenaLayout`, `ArenaPieces`): kullanıcı önce oynayıp bakacak.
- Renk Kalkancısı (`ColorWarden`) ve düşman kalkan baloncuğu: kullanıcı sorun görmüyor.
- Yeni silah, yeni düşman, yeni mekanik.

## Bitti sayılması için
- Kutuların hepsi `[x]`.
- Rapor: değişen her dosya, her sayının eski → yeni değeri, değiştirdiğin `[SerializeField]` alanların listesi, uygulayamadığın ya da farklı uyguladığın her şey ve nedeni.
- Commit ve push yok. Claude Code Unity'de derler, sahneyi eşitler, konsolu kontrol eder; kullanıcı oynar.
