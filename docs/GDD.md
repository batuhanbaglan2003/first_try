# Dört Tüp — Oyun Tasarım Belgesi (GDD)

> Çalışma adı. Sürüm 0.5, 13 Aralık 2026.
> Bu belge hem tasarım hem uygulama referansıdır. Sayısal değerler başlangıç değerleridir, oynanış testinden sonra ayarlanacaktır.

---

## 1. Özet

**Tek cümle:** Her ölümde odaya dönüp topladığı XP ile yeni silahlar açan ve dört renk tüpünü doldurarak renk boss'larını çağıran bir nişancının arena oyunu.

- **Tür:** Top-down arena shooter, ölümler arası kalıcı gelişim (roguelite)
- **Motor:** Unity 6, Universal 2D (URP)
- **Platform:** Tarayıcı (WebGL), itch.io
- **Kontrol:** Klavye ve fare
- **Hedef oyuncu:** Arka planda video açıkken bile oynanabilen, kısa turlu, rahat ama aksiyonlu bir oyun arayan oyuncu
- **İlham:** Color Theory (Ayaz Jam 2026) görsel dili; Hades ve Brotato'daki oda/arena döngüsü

---

## 2. Ana döngü

1. **Oda (hub):** Oyun doğrudan odada açılır, ayrı bir giriş menüsü yoktur. Oyuncu tüplerin doluluğunu görür, silah ağacından XP harcar ve portala girer.
2. **Arena:** Dört tip düşman, dört renkten herhangi birinde, gittikçe yoğunlaşan dalgalar halinde gelir. Oyuncu çatışır, açtığı silahlar arasında geçiş yapar ve renkli orb toplar. **Arenada yükseltme seçimi yapılmaz.**
3. **Tur sonu:** Oyuncu ya ara ara açılan çıkış kapısından kaçar ya da ölür. Kaçarsa turda toplanan bütün orb'lar, ölürse yarısı korunur. Korunan orb'lar hem renklerine göre tüplere dolar hem de XP olarak hesaba eklenir. Kısa bir tur özeti gösterilir.
4. **Gelişim:** XP silah ağacında harcanır. Dolan tüp o rengin boss kapısını açar.

İlk turlarda hızlı ölmek tasarımın parçasıdır. Oyuncu her turda biraz daha güçlenip biraz daha uzun dayanır. Çıkış kapısı her turda "biraz daha kalsam mı?" kararı verdirir.

---

## 3. Kontroller

| Tuş | Ne yapar |
|---|---|
| W A S D | Hareket |
| Fare | Nişan alma (silah imlece döner) |
| Sol tık (basılı tut) | Ateş |
| Space / sağ tık | Atılma (dash) |
| 1 2 3 4 / fare tekerleği | Açık silahlar arasında geçiş |
| E | Portal, boss kapısı veya silah ağacı masasıyla etkileşim |
| Fare (ağaç ekranında) | Silah ve yükseltme açma |
| Esc | Duraklatma / açık paneli kapatma |

Unity'nin yeni Input System paketi kullanılır.

---

## 4. Kazanma ve kaybetme

- **Çıkış kapısından kaçmak:** Turda toplanan bütün orb'lar korunur, oyuncu odaya döner.
- **Arenada ölmek:** Turda toplanan orb'ların her renkte yarısı korunur (yukarı yuvarlanır), oyuncu odaya döner. Silah ve XP kaybı yoktur.
- **Boss'a yenilmek:** Tüp dolu kalır, oyuncu güçlenip tekrar dener.
- **Kazanma:** Dört boss'un dördü de yenilince oyun biter ve bitiş ekranı gösterilir.

---

## 5. Oyuncu

| Özellik | Başlangıç değeri |
|---|---|
| Hareket hızı | 5 birim/sn |
| Can | 3 kalp |
| Hasar sonrası dokunulmazlık | 0,8 sn (sprite yanıp söner) |
| Orb çekim yarıçapı | 1,5 birim |
| Atılma | 3,5 birim, 0,15 sn, bekleme 0,9 sn |

1 birim = 16 piksel = 1 tile.

**Atılma (dash):** Hareket yönüne, tuşa basılmıyorsa nişan yönüne atılır. Atılırken hasar almaz, düşmanların ve mermilerin içinden geçer, duvardan geçmez. Atılırken ateş edebilir. Arkasında kısa süren soluk izler bırakır. Bekleme süresi HUD'da kalp barının altında gösterilir.

---

## 6. Silahlar

Oyuncu arenaya açtığı bütün silahlarla girer ve tur içinde aralarında istediği an geçiş yapar (1-4 tuşları ya da fare tekerleği). Silahlar odada, silah ağacı masasından açılır. Başlangıçta sadece Tek Atış açıktır. Son kullanılan silah bir sonraki turda elde olur.

| Silah | Hasar | Atış aralığı | Mermi hızı | Özellik |
|---|---|---|---|---|
| Tek Atış | 10 | 0,35 sn | 14 | Tek mermi, başlangıç silahı |
| Üçlü Atış | 7 x 3 | 0,5 sn | 13 | 15° aralıklı yelpaze |
| Taramalı | 4 | 0,08 sn | 16 | ±5° rastgele sapma |
| Sniper | 40 | 1,2 sn | 30 | 3 düşmanı delip geçer, uzun menzil |

Bütün mermiler 1,5 sn sonra ya da duvara çarpınca yok olur.

---

## 7. Silah ağacı ve yükseltmeler

Odada bir masa vardır, E ile ağaç ekranı açılır. Yetenek ağacı yoktur, sadece silah ağacı ve sınırlı can/hız yükseltmeleri vardır.

### 7.1 Silah açma

| Düğüm | Maliyet (XP) | Gerekli |
|---|---|---|
| Tek Atış | Açık | — |
| Üçlü Atış | 60 | Tek Atış |
| Taramalı | 150 | Üçlü Atış |
| Sniper | 300 | Taramalı |

### 7.2 Silah geliştirmeleri (her silah için ayrı)

| Geliştirme | Seviye 1 | Seviye 2 | Etki |
|---|---|---|---|
| Hasar | 40 XP | 80 XP | Seviye başına +%25 hasar |
| Atış hızı | 40 XP | 80 XP | Seviye başına atış aralığı -%15 |

### 7.3 Ek yükseltmeler

| Yükseltme | Seviyeler | Maliyetler (XP) | Etki |
|---|---|---|---|
| Can | 5 | 50 / 100 / 150 / 200 / 250 | Seviye başına +1 kalp (en fazla 8) |
| Hız | 3 | 60 / 120 / 180 | Seviye başına +%10 hareket hızı |

---

## 8. Düşmanlar

Davranış renge bağlı değildir. Her tip dört renkten (kırmızı, mavi, sarı, yeşil) herhangi birinde çıkabilir. Renk sadece düşürülen orb'un hangi tüpe gideceğini belirler.

| Tip | Can | Hız | Davranış | Orb |
|---|---|---|---|---|
| Koşucu | 20 | 2,5 | Düz oyuncuya koşar. Temas hasarı 1. | 1 |
| Nişancı | 25 | 1,5 | Oyuncuyla 6 birim mesafe korur, 2 sn'de bir oyuncuya mermi atar (mermi hızı 6, hasar 1). | 2 |
| Patlayan | 15 | 3 | Oyuncuya 1,5 birim yaklaşınca durur, 0,6 sn şişip yanıp söner, sonra 2 birim yarıçapta patlar (hasar 1). Patlama diğer düşmanlara da hasar verir. | 1 |
| Atılan | 30 | — | 1,5 sn bekler, 0,5 sn titreyerek uyarır, 0,3 sn boyunca oyuncunun o anki konumuna 14 hızla atılır, sonra yine bekler. Temas hasarı 1. | 2 |

**Uyarı kuralı:** Ani saldırısı olan her düşman (Patlayan, Atılan) saldırıdan önce görünür bir uyarı verir. Uyarısız hasar yoktur.

**Vurulma geri bildirimi:** Vurulan düşman 0,05 sn beyaz yanar ve hafifçe geri itilir.

### 8.1 Aday düşmanlar (eklenip çıkarılabilir)

| Tip | Davranış |
|---|---|
| Bölünen | Ölünce iki küçük, hızlı koşucuya bölünür. |
| Kalkanlı | Önünde oyuncuya dönük bir kalkan var, sadece yandan ve arkadan hasar alır. |
| Çağıran | Uzakta durur, birkaç saniyede bir küçük koşucular çıkarır. Önce o öldürülmeli. |
| Yörüngeci | Oyuncunun etrafında belli mesafede daire çizer, döndükçe ateş eder. |
| Mayıncı | Arenada dolaşıp yere mayın bırakır, mayınlar birkaç saniye sonra patlar. |
| Işınlanan | Belli aralıklarla oyuncunun yakınına ışınlanır, ışınlanmadan önce yerde bir işaret belirir. |

---

## 9. Arena ve dalga sistemi

### 9.1 Arena

- **Boyut:** İç alan 64 x 40 tile, çevresinde 1 tile duvar. Ekranın yaklaşık 2 x 2,5 katı.
- **Kamera:** Oyuncuyu hafif gecikmeyle takip eder, nişan alınan yöne biraz (en fazla 2,5 birim) kayar. Arenanın kenarında durur, duvarın dışını göstermez. Ekranda 480 x 270 piksel (30 x 17 tile) görünür.
- **Engeller:** Arenada 12 duvar bloğu (2x2 ile 6x2 tile arası) siper ve kaçış yolu sağlar. Mermiler engellere çarpınca durur. Düşmanlar engellerin etrafından dolaşır. Orta alan boştur, oyuncu orada başlar.

### 9.2 Dalgalar

| Zaman | Olay |
|---|---|
| 0 sn | Koşucular başlar. 1,5 sn'de bir düşman. |
| 30 sn | Nişancı eklenir. |
| 60 sn | Patlayan eklenir. |
| 90 sn | Atılan eklenir. |
| Her 30 sn | Çıkma hızı %20 artar. |

- Düşmanlar oyuncunun çevresinde, ekranın 4-6 birim dışında ve arenanın içinde çıkar; oyuncu onların ortaya çıktığını görmez. Oyuncuya en az 6 birim uzaktadır, engelin içinde çıkmaz.
- Ekranın dışında yer yoksa (oyuncu köşedeyse) düşman oyuncudan 7-12 birim uzakta, ekranın içinde çıkar: yerde 1 sn boyunca kendi renginde bir yarık açılır (büyüyen halka, ortaya toplanan parçacıklar), düşman yarıktan 0,4 sn'de belirerek çıkar. Belirirken hareket etmez, vurulmaz, çarpmaz.
- Ekran dışındaki düşmanlar için ekran kenarında, düşmanın renginde küçük bir ok görünür (en yakın 12 düşman).
- Dalga yoğunluğu büyük haritada oynanınca yeniden ayarlanacak.
- Renk dağılımı eşittir (her renk %25).
- Aynı anda en fazla 60 düşman bulunur.

### 9.3 Çıkış kapısı

- Turun 2. dakikasında ve sonra her 2 dakikada bir arenada bir çıkış kapısı açılır, 15 sn açık kalır, sonra kapanır.
- Kapı oyuncudan 8-14 birim uzakta, engelin içinde olmayan bir yerde açılır. Ekran dışındaysa ekran kenarında mor bir okla gösterilir.
- Açılınca ekranın üstünde "ÇIKIŞ AÇIK" yazar, yanında kapanmasına kalan saniye sayılır.
- Oyuncu kapının üstüne gelince içine çekilir, tur biter, bütün orb'lar korunur.
- Kapının dışarıdan bir sonraki açılışına kalan süre gösterilmez, oyuncu zamanlayıcıdan takip eder.

---

## 10. Orb'lar, XP ve tüpler

- **Orb:** Ölen düşman, kendi renginde, tipine göre 1 ya da 2 orb düşürür. Orb'lar çekim yarıçapına girince oyuncuya uçar. Arenadaki HUD bu turda toplanan orb'ları renk renk gösterir.
- **Tur sonu:** Korunan her orb (kaçınca hepsi, ölünce yarısı) kendi rengindeki tüpe eklenir ve 1 XP olarak hesaba yazılır.
- **XP:** Silah ağacında harcanır, harcandıkça azalır.
- **Tüp:** Her tüpün hedefi 150 orb'dur. Tüpler boşalmaz. Dolan tüp parlar ve o rengin boss kapısını açar. Hedefe ulaşan tüpe giden fazla orb sadece XP olarak sayılır.
- **Tur özeti:** Odaya dönüşte orb'ların tüplere aktığı kısa bir animasyon ve "+X XP" yazısı gösterilir. Altında "Kaçtın" ya da "Öldün: orb'ların yarısı kaldı" yazar.
- **Denge notu:** Ölüm cezası gelirle birlikte XP fiyatları oynanınca yeniden ayarlanacak.

---

## 11. Boss'lar

Boss'ların tasarımı sonraya kalmıştır, prototipte ve ilk oynanabilir sürümde boss yoktur.

Belli olan kurallar:
- Her rengin bir boss'u vardır (4 boss).
- Dolan tüp, odadaki o rengin boss kapısını açar.
- Boss'u yenmek o rengi tamamlar, ek bir güç ya da ödül vermez.
- Boss'a yenilen oyuncu odaya döner, kapı açık kalır.

---

## 12. Oda (hub)

- **Boyut:** 16 x 10 tile, tek ekran, kamera sabit.
- **Yerleşim:** Üst duvar boyunca 4 tüp (soldan sağa kırmızı, mavi, sarı, yeşil), her tüpün altında kendi boss kapısı (kapalıyken sönük). Solda silah ağacı masası, ortada portal. Oyuncu portalın önünde başlar.
- **Etkileşim:** Oyuncu bir nesneye 1 birim yaklaşınca üstünde "E" işareti belirir.

---

## 13. Arayüz

- **Arena HUD:** Sol üstte kalp barı, altında atılma bekleme çubuğu, sağ üstte bu turda toplanan orb'lar (4 renk, sayılarla), üst ortada çıkış kapısı yazısı ve sayacı, altta geçen süre, sağ altta silah kartları, ekran kenarında ekran dışındaki düşmanların ve kapının okları.
- **Kombo:** Düşmanları 2 sn'den kısa aralıklarla öldürünce sayaç artar, 3 ve üstünde üst ortada "x5 KOMBO" gibi görünür, her ölümde büyüyüp küçülür. 2 sn öldürmeyince ya da hasar alınca sıfırlanır. Şimdilik sadece görseldir, ödül vermez.
- **Kalp barı:** Sayı yok. Solda bir kalp ikonu, yanında kalp sayısı kadar parçaya bölünmüş bir bar. Her hasarda bir parça söner. Can yükseltmesi barı uzatır.
- **Silah kartları:** Sağ altta, Color Theory'deki gibi yelpaze şeklinde dizilmiş kartlar. Seçili silah önde ve büyük, diğerleri yanlarda yarı saydam. Kartların üstünde tuş numarası yazar. Sadece açık silahlar görünür.
- **Oda:** Tüplerin üstünde "doluluk / 150" yazısı, köşede toplam XP.
- **Ağaç ekranı:** Düğümler kilitli (gri), açılabilir (beyaz çerçeve), açık (dolu) olarak gösterilir. Üzerine gelince maliyet ve etki yazar.
- **Duraklatma:** Devam et, ses seviyesi, oyunu sıfırla (onay ister).
- **Font:** Hazır, ücretsiz bir piksel font (ör. m5x7).

---

### 13.1 Vuruş hissi (cila)

- **Hasar sayıları:** Vurulan düşmanın üstünden hasar miktarı yazan küçük bir sayı yükselip söner.
- **Duraklama (hit stop):** Düşman ölünce oyun 0,03 sn, oyuncu hasar alınca 0,08 sn durur. Arka arkaya ölümlerde en fazla 0,15 sn'de bir durur.
- **Namlu parlaması:** Her atışta namlu ucunda 0,05 sn beyaz bir parlama, silah da hafifçe geri teper.

## 14. Görsel stil

### 14.1 Genel

- Color Theory tarzında: karanlık zemin, tek renkli basit karakterler, ışıkla verilen atmosfer.
- **Sprite boyutu:** 16x16 (boss'lar 32x32 ya da 48x48).
- **Çözünürlük:** Arenada 480x270, odada 384x216 iç çözünürlük, Pixel Perfect Camera, itch.io'da 960x540 pencere (1920x1080 tam ekranda 4 kat).
- **Işık:** Oyuncunun etrafında yumuşak bir URP 2D Point Light, orb ve tüplerde hafif parıltı, sahnede düşük bir Global Light.

### 14.2 Palet

| Kullanım | Renk |
|---|---|
| Arka plan | #0B0B12 |
| Zemin / zemin detayı | #1C2033 / #252A40 |
| Duvar üst yüzü / ön yüzü | #3A3F5C / #2A2E45 |
| Oyuncu, mermiler, arayüz | #F2F2F2 |
| Kırmızı / mavi / sarı / yeşil | #E43B44 / #3B7DDD / #F4C430 / #3FBF5F |

### 14.3 Renklendirme kuralı

Düşmanlar, orb'lar ve tüp dolgusu **beyaz ya da açık gri** çizilir. Renk Unity'de SpriteRenderer.color ile verilir. Böylece her düşman tipi için tek sprite çizilir. Vurulma yanıp sönmesi, partiküller ve tüp dolma animasyonu koddan yapılır.

### 14.4 Çizim sorumluluğu

- **Zemin ve duvarlar:** Kod tarafı (Claude Code) basit tile'lar olarak üretir. Ayrıntıya gerek yok, palete uygun ve dikişsiz olması yeterli (bkz. 14.6).
- **Diğer her şey:** Karakterler, düşmanlar, silahlar, mermiler, orb, patlama, tüp, boss kapısı, portal, masa ve bütün arayüz ikonları ekip tarafından Aseprite'ta çizilir. Çizimler gelene kadar kod tarafı bunların yerine düz renkli kare ve dairelerle çalışır.

### 14.5 Ekibin çizim listesi

| Ne | Boyut | Kareler |
|---|---|---|
| Oyuncu | 16x16 | Bekleme 2, yürüme 4 |
| 4 silah | yaklaşık 12x6 | 1'er. Oyuncudan ayrı, fareye döner |
| Koşucu | 16x16 | Yürüme 4 |
| Nişancı | 16x16 | Bekleme 2, ateş 1 |
| Patlayan | 16x16 | Yürüme 2, şişme 3 |
| Atılan | 16x16 | Bekleme 2, atılma 1 |
| Patlama | 32x32 | 4-5 |
| Mermiler (oyuncu / sniper / düşman) | 6x3 / 12x2 / 6x6 | 1'er |
| Orb | 8x8 | Parıltı 2 |
| Doğma yarığı (ekranda doğan düşman) | 32x32 | 4 |
| Çıkış kapısı (arena) | 32x32 | Dönme 4 |
| Namlu parlaması | 8x8 | 2 |
| Tüp | 16x48 | Boş cam 1, ayrı dolgu şeridi 1 |
| Boss kapısı | 16x16 | Kapalı 1, açık 1 |
| Portal | 32x32 | Dönme 4 |
| Silah ağacı masası | 32x16 | 1 |
| Arayüz | 8x8 / 16x16 | Kalp ikonu, kalp barı parçası dolu/boş, XP ikonu, 4 silah kartı, ağaç düğümü kilitli/açık |

### 14.6 Zemin ve duvar tileset'i (kod tarafı üretir)

Görünüm, Color Theory'deki gibi hafif yukarıdan bakış: kuzey (üst) duvarın ön yüzü görünür, diğer duvarların sadece üst kenarı görünür. Tile'lar koddan (ör. bir editör betiğiyle PNG olarak) ya da elle basitçe üretilebilir.

| Tile | Adet | Not |
|---|---|---|
| Zemin | 3 | 1 temel, 2 küçük çatlak/taş detaylı varyasyon. Kenarları birbirine dikişsiz uymalı. Düşük kontrast. |
| Kuzey duvar ön yüzü | 1 | Tuğla/taş dokulu dikey yüz, alt kenarında koyu bir gölge çizgisi |
| Kuzey duvar üst kenarı | 1 | Ön yüzün üstünde duran düz şerit |
| Yan duvar | 1 | Sol duvar olarak çizilir, sağ için yatay çevrilir |
| Güney duvar | 1 | Sadece üst kenar |
| Köşe | 2 | Üst köşe ve alt köşe, karşı taraf için çevrilir |

Toplam 9 tile, tek bir 48x48 ya da 64x48 PNG'de.

**Unity'ye yerleştirme:**
1. Bütün tile'lar tek bir PNG'de, 16 piksellik ızgarada durur.
2. Zemin tile'ları kenarlarından dikişsiz döşenmelidir.
3. Unity'de PNG'yi içe aktar: Sprite Mode Multiple, Pixels Per Unit 16, Filter Point, Compression None. Sprite Editor > Slice > Grid By Cell Size 16x16.
4. Window > 2D > Tile Palette ile bir palet oluştur ve tile'ları sürükle.
5. Sahnede iki Tilemap kullan: "Floor" (çarpışmasız) ve "Walls" (Tilemap Collider 2D + Composite Collider 2D).
6. İsteğe bağlı: 2D Tilemap Extras paketindeki Rule Tile ile duvar köşeleri otomatik yerleşir. Arena tek bir dikdörtgen olduğu için elle döşemek de yeterli.

---

## 15. Ses

Ses en son aşamada eklenir.

- **Efektler:** Her silahın kendi atış sesi, isabet, düşman ölümü, patlama, atılma uyarısı, orb toplama, tüpe orb akışı, tüp dolma, silah açma, portal girişi, oyuncu hasarı, ölüm.
- **Müzik:** Odada sakin bir döngü, arenada tempolu chiptune ya da synthwave, boss'larda daha sert bir parça.
- **Not:** WebGL'de ses ancak oyuncunun ilk tıklamasından sonra başlar. Odadaki ilk etkileşim bunu karşılar.

---

## 16. Kayıt

- PlayerPrefs içinde tek bir JSON anahtarı: `dorttup_save` (WebGL'de tarayıcının IndexedDB'sine yazılır).
- Saklananlar: XP, 4 tüpün doluluğu, açılan silahlar, silah geliştirme seviyeleri, can ve hız seviyeleri, son kullanılan silah, yenilen boss'lar.
- Ne zaman: Odaya dönüşte ve ağaçta her satın almadan sonra.
- Duraklatma menüsünde "Oyunu sıfırla" seçeneği.

---

## 17. Teknik yapı

### 17.1 Sahneler

| Sahne | İçerik |
|---|---|
| Hub | Oda, tüpler, masa, portal, boss kapıları |
| Arena | Arena tilemap'i, oyuncu, düşman çıkarıcı, HUD |
| Boss sahneleri | Sonra |

Kalıcı veri bir `GameState` nesnesinde tutulur, sahneler arasında taşınır (DontDestroyOnLoad).

### 17.2 Klasör yapısı

```
Assets/
  Art/           sprite'lar, Aseprite dosyaları, animasyonlar, tileset
  Audio/
  Data/          WeaponData, EnemyData, UpgradeData varlıkları
  Prefabs/
  Scenes/
  Scripts/
    Core/        GameState, SaveSystem, SceneLoader
    Player/      PlayerController, PlayerHealth, WeaponController
    Weapons/     Bullet, WeaponData (ScriptableObject)
    Enemies/     Enemy, EnemyData (ScriptableObject), Runner, Shooter, Exploder, Dasher
    Arena/       WaveSpawner, Orb, RunTracker
    Hub/         Tube, Portal, BossDoor, Interactable
    UI/          HUD, WeaponTreeUI, PauseMenu, RunSummary
```

### 17.3 Temel kararlar

- **Veri:** Silah, düşman ve yükseltme değerleri ScriptableObject'lerde tutulur. Denge ayarı kod değiştirmeden yapılır.
- **Havuzlama:** Mermiler, düşmanlar ve orb'lar `UnityEngine.Pool.ObjectPool` ile havuzlanır.
- **Fizik:** Rigidbody2D (Kinematic ya da Dynamic, yerçekimi 0), Collider2D, katmanlar: Player, Enemy, PlayerBullet, EnemyBullet, Orb, Wall. Çarpışma matrisi buna göre ayarlanır.
- **Renk:** `EnemyColor` enum'u (Red, Blue, Yellow, Green). Düşman çıkarken renk atanır, SpriteRenderer.color buna göre ayarlanır, orb da bu rengi taşır.
- **Girdi:** Yeni Input System, tek bir Input Actions varlığı.

### 17.4 WebGL ve itch.io

- Compression Format: Gzip, Decompression Fallback açık.
- Çözünürlük: 960x540, itch.io'da "Embed in page", tam ekran düğmesi açık.
- Build boyutu hedefi: 30 MB altı.

---

## 18. Kapsam ve kilometre taşları

| # | Aşama | Bitmiş sayılması için |
|---|---|---|
| 1 | Gri kutu prototipi | Oyuncu hareket eder ve Tek Atış'la ateş eder. Koşucular çıkar ve ölür, orb düşürür. Oyuncu ölünce Hub'a döner, orb'lar tüplere dolar. Portaldan tekrar arenaya girilir. **Ana soru: döngü eğlenceli mi?** |
| 2 | Tam döngü | 4 düşman tipi, dalga sistemi, 4 silah, silah ağacı ekranı, can/hız yükseltmeleri, kayıt. Baştan sona gri kutularla oynanabilir. |
| 3 | Çizimler | Bütün sprite'lar ve tileset, ışıklar, Pixel Perfect Camera. |
| 4 | Arayüz ve cila | HUD, tur özeti, duraklatma menüsü, ekran sarsıntısı, vurulma geri bildirimi, patlama partikülleri. |
| 5 | Ses | Efektler ve müzik. |
| 6 | Yayın | WebGL build, itch.io sayfası, ekran görüntüleri. |
| 7 | Boss'lar | Tasarım, sonra 4 boss. |

- **Oynanış süresi:** Bir arena turu 1-5 dakika. Boss'lar hariç ilerleme yaklaşık 30-45 dakika.
- **Hedef:** 1. aşama 13 Aralık gecesi. 2-6. aşamalar sonrası itch.io'da 20 Aralık 2026. Boss'lar sonraki güncelleme.

---

## 19. Yapmayacaklarımız

- Arenada seviye atlama ya da yükseltme seçimi (bütün seçimler odada, ölümden sonra)
- Boss'lardan kalıcı güç ya da artı/eksi ödül
- Yetenek ağacı (sadece silah ağacı ve sınırlı can/hız)
- 4'ten fazla silah, büyü sistemi
- Hikâye, diyalog, ara sahne
- Ayrı bir giriş menüsü (oda menünün yerini tutar)
- Yakın dövüş, taret, arkaya dizilen takipçiler
- Online skor tablosu, mobil kontrol

## 20. Belki sonra

- Aday düşmanlardan seçilenler (8.1)
- Yetenek ağacı
- Daha fazla silah ve büyüler
- Dört boss'tan sonra açılan final boss
- Zorluk seviyeleri
