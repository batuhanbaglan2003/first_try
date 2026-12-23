# İlerleme Planı

Kural: Bir aşama bitmeden sonrakine geçilmez. Her aşamanın sonunda commit atılır.
Durumu güncel tut: `[ ]` yapılacak, `[~]` devam ediyor, `[x]` bitti.

| # | Aşama | Ne yapılıyor | Bitti sayılması için | Durum |
|---|---|---|---|---|
| 0 | İskelet | Unity, Git, GitHub, CLAUDE.md, README | Repo GitHub'da | [x] |
| 1 | Fikir ve GDD | Oyun fikri, `docs/GDD.md` doldurulur | Oyun iki cümleyle anlatılabiliyor | [x] |
| 2 | Prototip | Ana mekanik, sadece gri kutular | Kutularla bile oynamak eğlenceli | [x] |
| 3 | Tek bölüm | Bir bölüm baştan sona: başla, oyna, kazan/kaybet | Oyunun bütün döngüsü çalışıyor | [x] |
| 4 | Çizim | Aseprite sprite'ları ve animasyonlar | Kutuların yerini çizimler aldı | [~] |
| 5 | İçerik | GDD 0.6-0.7 yeniden tasarımı: renk ekonomisi, raund ve dalga ekonomisi, oda standları, içerik (haritalar, Bekçi, düşmanlar, silahlar), CRT ekranı | Oyun baştan sona oynanıyor | [x] |
| 5b | Final boss ve arcade | GDD 0.9: oda düzeni ve çıkış masası, tüp 1500 ve boss kapısı, tek final boss, arcade modu | Boss yenilebiliyor, arcade açılıyor | [~] |
| 5c | İçerik genişletme | Aşağıdaki "5c yol haritası": boss'lar, Bekçiler, ara boss, özel raundlar, şekilli haritalar, harita parçaları, denge | Taze kayıtla oynanınca her dalga farklı hissettiriyor, hiçbir şey üst üste yığılmıyor | [~] |
| 5d | Oda ve hikâye | Odanın yeni eşyalarla kurulması, açılış anlatımı, NPC'ler | Oyun açılıştan bitişe hikâyesiyle oynanıyor | [ ] |
| 6 | Ses | Müzik ve efektler | Sesler oyunda | [ ] |
| 7 | Cila ve test | Arkadaşlara oynat, hataları düzelt | Başkası açıklamasız oynayabiliyor | [ ] |
| 8 | Yayın | WebGL build, itch.io sayfası, README'ye GIF | Link herkese açık | [ ] |

## Notlar
- Kapsam büyümeye başlarsa önce GDD'deki "Yapmayacaklarımız" listesine bak.
- Yeni fikirler aşamayı bozmasın: `docs/GDD.md` sonundaki "Belki sonra" bölümüne yazılır.
- Geçmiş notlar: docs/arsiv/PLAN_GECMIS.md

## Sıradaki paketler (19 Aralık, test notlarından kalanlar)
Kural: tek seferde tek paket. Paket bitince kullanıcı oynar, onaylar, burada kutu işaretlenir, commit.
Düzen: Claude görev dosyası yazar ve kontrol eder; kodu ve çizimi Antigravity yapar (kod için Claude/GPT, çizim için Gemini modelleri).

| Paket | İçerik | Kim | Durum |
|---|---|---|---|
| F. Denge paketi | 2. test notları: O1-O6, O8-O11, T2 (aşağıda). Ayrıca genişletilen haritalar ve Göller (kaçılamayan yer var mı), Alev/Sniper yeniden bak (A1, A2, A5). A6 = O11 | Kod Antigravity; kullanıcı oynar | [x] kod 20 Aralık'ta oyunda; 22 Aralık: kullanıcı sorun görmüyor (maddeler tek tek denenmedi, denge turunda yeniden bakılır) |
| G. Üç zayıf boss | Sarı: koridor-dash (madde 36); yeşil: yeni saldırılar (37); kırmızı: sık saldırı, sert öfke (32). Vezir örnek. Önce kullanıcıyla tasarım konuşması. Kod 20 Aralık'ta derlendi, kullanıcı oynadı: tamam. 21 Aralık: sarıya "daralan pist" eklendi (4 elektrikli duvar arenayı %62'ye sıkıştırır, her 4 döngüde bir, öfkede 3); kullanıcı denemesi bekliyor | Kod Antigravity | [x] |
| H. Boss can barı | `docs/mockups/E/boss_bar_opt1-3.png`'den seçim, bağlama (madde 38) | Kullanıcı seçer, Claude bağlar | [x] seçenek 3 bağlı (4b33fce), %50 öfke işareti (aa400a7) |
| I. Çizim paketi | Bekçilere ayrı çizim (9a), karakter saldırı ve ölüm kareleri (33), mermi sprite'ları ve vuruş efektleri (T4), seçili silah kartına parlama (T1) (15 Aralık notuna göre yapılmış olabilir, önce kontrol) | Antigravity (çizim) | [~] 21 Aralık: Bekçi çizimleri (K), mermiler (L), seçili kart hâlesi, türe göre ölüm efektleri yapıldı; Bekçi kare kesim hatası düzeltildi. Düşman saldırı/ölüm kareleri dosyalarda var. Kullanıcı denemesi bekliyor |
| J. Tasarım konuşması | O7 (tekrar oynama, 25 dk sonrası boşluk), T3 (2.5D; Claude önerisi: yayından sonra) | Kullanıcı + Claude | [ ] |
| S | Çizim turu: var olan sprite'ları güncelleme (baştan değil). Oyunda: asker, nişancı, dalıcı, patlayan, bölünen, kalkanlı; 22 Aralık: çağıran, bukalemun, yörüngeci, kazıcı ve küçük düzeltmeler (Vezir/piyon mızrağını tutan el, Mantar'ın şapkası, karakterin ateş pozu; kullanıcı denemesi bekliyor). Ayrıca Işınlanan, Prizma, Renk Kalkancısı, minyon, Sürü; Koç, Gözcü, Kovan, Spor; 13 silah ve ateş kareleri; 13 vuruş efekti (kullanıcı denemesi bekliyor). Son olarak Çekirdek ve arena parçaları (duvar, zemin, çukur, kapı, bariyer, şerit, kayan blok, elektrikli zemin) oyuna girdi. Ana karakter cilalandı (0.74, 33 kare + ölüm + küçük TV yüzü; kullanıcı denemesi bekliyor). Boss saldırı efektleri yenilendi (0.75: şok dalgası, yumruk alanı, asit gölü, sarmaşık, spor topu); Yedi Bekçi, dört ara boss, dört renk boss'u ve ana boss yeniden çizildi, Bekçi can barı yenilendi (0.76). Hepsi oyunda, kullanıcı denemesi bekliyor. Kalan: istenirse silah ikonları. Eşyalar olduğu gibi kalıyor. Boss odaları (beş ayrı zemin ve duvar, 0.77) çizildi. Sonra: ev, oda, hikâye (5d; açılış akışı kararlaştı, GDD 1.1 ve 12.0; taslaklar `docs/HIKAYE_TASLAK.md`) | Claude çizer ve bağlar; kullanıcı oynar | [~] |

Sonraya bırakılanlar (unutulmasın): her renge bir silah daha / yeni silah seti (madde 8), silah silah sıkma hissi (12; F ile birlikte bakılabilir), mavi boss konuşması (35), oturum incelemesi (27), hikâye ve odalar (28-31, 5d), cila (CRT: iki mod ve TV paneli 21 Aralık'ta yapıldı, modu duraklatma menüsünden de seçilir), oyunun adı, GDD "Belki sonra" listesi.

### 2. test notları (19 Aralık, kullanıcının kâğıdından)
Oynanış:
- O1. Elektrik (Şimşek): etkisi ve gücü artsın.
- O2. Lazer: menzil çok kısa; uzasın, biraz güçlensin, eğlenceli olsun.
- O3. Pompalı: gücü ve etkisi artsın; geri itme azalsın (öldürmek yerine dağıtıyor).
- O4. Genel silah gücü: ileriki turlarda düşman canı artınca silahlar etkisiz kalıyor; hasar ölçeklensin.
- O5. En yüksek: 6. dalga, 28. raunt. 4. dalgadan sonra zorluk birden fırlıyor; eğri yumuşasın.
- O6. Arcade 25 dakikadan sonra oynanamıyor, kaçmak imkânsız.
- O7. 25 dakikalık baskından sonra boşluk; oyuna baştan girmek çok yoruyor (J'de konuşulacak).
- O8. Bazı Bekçiler etkisiz: özellikle kalkanlı ve düz asker Bekçisi sadece mermi yiyor.
- O9. Namludan ateş eden Bekçi: mermi saldırısı iyi, lazerinden kaçmak imkânsız (uyarı süresi / kaçış payı).
- O10. Bombacı (normal ve Bekçi): etkisiz; daha korkutucu olsun, belki hızlansın.
- O11. Sadece kendi renginden hasar alan düşman mermi süngeri; kalsın ama daha tehditkâr olsun (A6).
Tasarım:
- T1. Seçilen silahın kartına parlama efekti.
- T2. Güçlü normal düşmanların etrafındaki eski kod halkası kalksın; düşmanın kendisi parlasın.
- T3. 2.5D'ye geçme fikri (J'de konuşulacak).
- T4. Mermiler hâlâ kod efekti; her silaha mermi sprite'ı ve vuruş efekti (Antigravity).
Not: hikâye ve ev odaları ertelendi (5d).

## 5c yol haritası (16 Aralık)
Kural: **5c'nin 4. parçasından sonra yeni özellik eklenmez** (özellik dondurma). Yeni fikir gelirse GDD "Belki sonra" listesine yazılır.
Her parça: kod → Unity'de derleme ve otomatik deneme → kullanıcı oynar → "commit at".

| Parça | İçerik | Durum |
|---|---|---|
| 1. Sağlamlaştırma | Bekleyen kodu derle ve dene (Bekçi numaraları ve sıklığı, 4 yeni özel raund, dalga kuralları); yeni boss ve Bekçi çizimlerini bağla | [x] 17 Aralık testinde oynandı |
| 2. Bekçi ve ara boss | Kalkanlı, Çağıran, Prizma Bekçileri ve numaraları; ara boss (eski 4 boss'un hafif hâli) | [x] 0.67'de iki kademe (Bekçi + ŞAMPİYON) |
| 3. Şekilli haritalar | Çukur kuralı; Artı, Çerçeve, Halter, Köprüler, Göller | [x] 19 Aralık genişletildi, F paketinde denenecek |
| 4. Harita parçaları | Renk bariyeri ve neon kapılar → hız şeritleri → kayan bloklar ve elektrikli zemin; düzenlere dağıtım (GDD 9.4) | [x] çizimleri 19 Aralık bağlandı |
| 5. Denge turu | Taze kayıtla baştan oyna; sayıları ayarla, sıkıcı ya da fazla olanı çıkar. Yeni özellik yok | [ ] F-I paketlerinden sonra |

### 5c kontrol listesi (Unity açılınca buradan başla, hiçbir madde atlanmaz)

**Parça 1: Sağlamlaştırma** (16 Aralık: Unity'de derlendi, sahneler kuruldu; kullanıcı denemesi bekliyor)
- [x] Unity açılınca `.meta` dosyaları oluşur: Antigravity'nin yeni dosyalarının (BossBrawler/Queen/Pawn/Racer/Shroom, GuardianShielder/Summoner/Prism/Shard) `.meta`'ları sonraki commit'e girer.
- [x] Derle, hataları düzelt. Bekleyen kod: Runner/Shooter/Exploder/Dasher Bekçi numaraları, RoundManager+WaveSpawner Bekçi sıklığı (GuardianPending artık int), Blackout.cs, Bombardment.cs, Tek renk ve Kuşatma (WaveSpawner), gizli dalga kuralları (RoundManager.Rule, OrbSpawner), yeni özel raundlar 3. dalgadan itibaren.
- [ ] ~~Otomatik dene~~ (16 Aralık: kullanıcı testleri kendisi yapar, otomatik oyun testi yok) (oyuncu dokunulmaz, kayıt yedeği al ve geri yükle): her Bekçi tipi numarasını yapıyor; dalga sonu 2 Bekçi; gezgin Bekçi; 4 yeni özel raundun her biri (editorStartRound ile) hatasız başlıyor ve bitiyor; Blackout/Bomba raund bitince temizleniyor; 3 dalga kuralı; konsolda hata yok.
- [x] Yeni boss çizimlerini bağla: BossBrawler, BossQueen, BossPawn, BossRacer (8 yönlü `drive`/`boost`, kod Heading'den kare seçer; geçici `transform.rotation` kalkar), BossShroom. Etiketler ART_HANDOFF "Yeni renk boss'ları" tablosunda. Kod pozları: Dev charge/jump/land/punch/stun, Vezir aim/cast/vanish, Mantar crouch/air/land/spit/roots.
- [x] Yeni Bekçi çizimlerini bağla: GuardianShielder, GuardianSummoner, GuardianPrism (BuilderAseprite "Guardian"+ad kuralı, yön satırları dahil) ve GuardianShard (Patlayan Bekçisi parçası; şu an ArenaFx.Chunk ile düz kare).
- [x] Antigravity "Karakterlere yeni hareketler" teslim ettiyse: `hit`, `death`, `warn` ve özel etiketleri EnemySprite/PlayerSprite'a bağla (gelmediyse sonraki parçaya kaydır, unutma).
- [x] Kullanıcı oynar → "commit at" (17 Aralık testi; commit'ler `013d878`, `4b33fce`).

**Parça 2: Bekçi ve ara boss** (GDD 9.4) (16 Aralık: kodlandı, derlendi; kullanıcı denemesi bekliyor)
- [x] Kalkanlı, Çağıran, Prizma `canBeGuardian`; numaraları: Kalkanlı kalkanını yavaşça döndürür, Çağıran yavrularını halka hâlinde çağırır (yavrular kalkan), Prizma yavaş dönen 3 kollu ışın.
- [x] Ara boss: eski Koç/Gözcü/Kovan/Spor'un hafif hâli (kodları git geçmişinde: f736bea öncesi FinalBoss.cs'te RamCycle, WatcherCycle, HiveCycle, SporeCycle). Normal arenada çalışacak şekilde uyarla (büyük arena + takip kamerası: ışınlanma/hücum yerleri oyuncunun çevresiyle sınırlı). Can Bekçi'nin 2 katı, öfke yok, saldırılar %30 seyrek, Koç 2 hücum, Kovan en fazla 2 dron, Gözcü tek atış. Dalganın renginde olan gelir. 4. dalgadan itibaren; Bekçi baskınında %50, dalga sonunda %25, dalga başına en fazla 1. Ölünce 12 orb + can + kalkan paketi. Ortada adı, şeridin altında can barı. Eski çizimler (BossKoc vb.) biraz küçültülmüş.

**Parça 3: Şekilli haritalar** (GDD 9.1) (16 Aralık: kodlandı, derlendi; kullanıcı denemesi bekliyor)
- [x] Çukur kuralı: yeni katman; oyuncu ve düşman geçemez, mermiler geçer (fizik matrisi). Görünüm daralan arenadaki boşluk + düz neon kenar. Düşman çıkışı, Steer/yön bulma, ClampToArena, kamera çukuru tanır.
- [x] Düzenler: Artı, Çerçeve, Halter, Köprüler, Göller (köşeli, daire yok). Havuzu 15'e çıkar.
- [x] Çakışma: şekilli düzende daralan arena ve açık alan özel raundu gelmez.

**Parça 4: Harita parçaları** (GDD 9.1 ve 9.4 tablosu) (16 Aralık: kodlandı, derlendi; kullanıcı denemesi bekliyor)
- [x] Renk bariyeri, neon kapılar (3. dalga) → hız şeritleri (3. dalga) → kayan bloklar, elektrikli zemin (4. dalga).
- [x] Düzen-parça eşleşmesi 9.4 tablosundaki gibi; çakışma yasakları (elektrikli zeminde elektrik kesintisi yok; ağır parçalı düzende kuşatma, bomba yağmuru, dalga kuralı yok, tek özel raund).
- [x] (E paketinde düzeltildi) Çizim düzeltmesi (17 Aralık, kullanıcı ekran görüntüsü): arenadaki yeşil sprite'ın (büyük ihtimalle Spor ara boss'u, `BossSpor`; yeni sohbette kullanıcıya doğrula) sol kolu kafasının içine girmiş gibi duruyor. Antigravity'ye iş olarak verilecek (ART_HANDOFF), gelince yeniden bağlanır.
- [ ] Bundan sonra özellik dondurma. (19 Aralık: test notlarından kalan F-I paketleri dondurmadan önce bitirilir; yeni fikir yok.)

**Parça 5: Denge turu**
- [x] Kullanıcı için taze kayıt test düğmesi (menü: Dört Tüp > Test: taze kayıtla başla / gerçek kaydı geri yükle) (gerçek kaydı yedekleyip boş kayıtla başlatan), sonra geri yükleme.
- [ ] Taze kayıtla baştan oyna, sayıları ayarla. GDD "Belki sonra" listesini temizle.

**5c'den sonra (unutulmasın)**
- 5d: **Ev ve renk odaları (GDD 12.0)**: önce açık sorular kullanıcıyla konuşulur (görev uzunluğu, son boss, evin planı, standların yeri), sonra Antigravity'ye ev çizimleri verilir, sonra kodlanır.
- 5d: **Oda baştan tasarlanacak, kullanıcıyla birlikte** (16 Aralık: Antigravity'nin 3 taslağı reddedildi: TV halının ortasında dev ve anlamsız, tüpler duvarda sıralı neon çubuk gibi, eşyalar kenarlara saçılmış, oda boş ve ruhsuz). Önce konuşarak oda fikri ve yerleşimi kararlaştırılır (TV, tüpler, standlar, boss kapısı neden orada, hikâyeye nasıl bağlı), sonra Antigravity'ye yeni çizim/taslak işi verilir, sonra sahneye kurulur; açılış anlatımı (IntroPanel1-5) ve NPC'leri (NpcGuide, NpcPrevKid, NpcPortraits) bağla.
- Cila: boss can barı (öfke işareti %50'de), CRT ekran bombesi ve kenar kararması (kendi tarzımız).
- 6 ses, 7 test, 8 WebGL/itch.io.

Sonra: 5d oda ve hikâye → cila (boss can barı, ekran bombesi) → 6 ses → 7 test → 8 yayın.

