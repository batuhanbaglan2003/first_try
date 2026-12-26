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

## 24 Aralık test notları: yeni paketler (sıra onaylı)
Sıra: tek seferde tek paket. Görsel işlerde önce taslak, onay, sonra kod. Paket bitince kullanıcı oynar, sonra commit.

| Paket | İçerik | Maddeler | Durum |
|---|---|---|---|
| 1. Hızlı düzeltmeler | Kasalı ekranda orb sayaçları, iki ekran modunun gösterilmesi, orb'ların yerde kalma süresi, hızlı başlangıç | 15, 16, 18 | [~] 24 Aralık'ta oyunda, kısa denetimden geçti; kullanıcı denemesi bekliyor |
| 2. Senaryo ve kişilik | Bütün konuşmaların metni: uyanış, keşif, tanışma, tur dönüşü, kapılar, boss öncesi ve sonrası. Önce metin onaylanır, sonra sahneler | 6, 8, 11 | [~] onaylanan `docs/SENARYO.md` 24 Aralık'ta oyunda, kısa denetimden geçti; kullanıcı denemesi bekliyor |
| 3. Öbür boyut | Farklı mekân hissi, ışık adaları, pencereler ve camdan düşen ışık | 13, 14 | [~] altı oda ve koridor 24 Aralık'ta yeni ışıkta, kullanıcı denemesi bekliyor. Kullanıcı boşluk ve kopan duvar istemiyor, ışığı beğendi, moru sevmiyor; onaylanan taslak `docs/mockups/5d/boyut/c_ayni_ev.png` |
| 4. Ev önü ve açılış | Canlı ev önü, yürünen sokak, etkileşimler, gizemli kurye ve kutu, yönlendirme, kaseti elle takma | 1, 2, 3, 4, 5, 7 | [~] onaylanan taslaklar (`docs/mockups/5d/sokak/`) 24 Aralık'ta oyunda, kısa denetimden geçti; kullanıcı denemesi bekliyor. 7. maddenin odadaki eşyaları (top, çekmece, ayıcık, komodin lambası) 5. pakette |
| 5. Ev içi etkileşimler | Top, çekmece, ayıcık, komodin lambası ve diğer odalara yenileri | 7, 12 | [~] 17 etkileşim ve dört ipucu resmi 24 Aralık'ta oyuna kondu, kullanıcı denemesi bekliyor |
| 6. Menüler | Tur sonu, silah ve gelişim ekranları (renk başına 4 silah yeriyle), zincirli arcade makinesi ve TV'de kilitli arcade | 9, 10, 17 | [~] 24 Aralık'ta oyuna kondu (iki menüde de A, canlı silah gösterimi, TV'de tur sonucu, zincirli arcade), kullanıcı denemesi bekliyor |
| 7. Yeni silah seti | Her renge bir silah daha (17 Aralık notu 8) | 19 | [~] 24 Aralık'ta oyuna kondu (Dolan Top, Seken Disk, Elektrik Küresi, Yapışkan Bomba), kullanıcı denemesi bekliyor |
| 8. Ses | Efektler, sonra müzik (aşama 6) | 20 | [~] savaş ve menü sesleri 25 Aralık'ta oyunda, kullanıcı denemesi bekliyor. Müzik 25 Aralık'ta oyunda: ev, Arena 1 ve her boss'a ayrı tema; kullanıcı denemesi bekliyor. Ev ve hikâye sesleri de 25 Aralık'ta oyunda, kullanıcı denemesi bekliyor |

Sonra: denge turu (5c, 5. parça), tekrar oynama konuşması (J), arkadaş testi, yayın.

Maddeler (kullanıcının sözlerinden özet) ve kodda bulunan nedenler:
- 1. Ev önü tek resim gibi. Parçalar ayrı sprite, ama ışık çizimin içinde ve hiçbir şey kıpırdamıyor. Kargo aracının far ışığı da sert kesiliyor.
- 2. Evin önünden öteye, yolda yürünebilsin.
- 3. Ev önünde etkileşim yok (ağaç, posta kutusu...).
- 4. Kurye ve kargo gizemli olsun: lanetli oyunu atıp kaçan adam.
- 5. Paketin nereye götürüleceği belli değil, yönlendirme lazım.
- 6. Uyanıştan sonra her şey çok hızlı: keşif, şaşırma, karşılıklı konuşma, neden savaştığımız yok. Boss'larda da öğretici olsun, oyuna nasıl girileceği söylensin.
- 7. Kaseti kutudan al, tak, TV'yi aç, otur. Odada top, çekmece, ayıcık, komodin lambası.
- 8. Şakalar kötü, pilot ve çocuk kişiliksiz. (Çocuk hiç konuşmuyor.)
- 9. Tur sonu ekranı eski (RunSummary: uçan orb'lar ve iki satır yazı).
- 10. Silah ve gelişim ekranları yenilensin; kasalı ekrana sığmıyor (panel 600x340 ve 480x300, camın yüksekliği yaklaşık 286).
- 11. Diyaloglar artsın.
- 12. Ev içi etkileşimler artsın (kullanıcı çok seviyor).
- 13. Öbür boyut evin gece hâli gibi; daha karanlık, ışığı etkili, başka bir yer olsun. Abartmadan; simsiyah değil.
- 14. Camdan düşen ışık ve pencere manzarası kötü ("kar mı yağıyor"). Işık, gündüz çiziminin maviye boyanmış hâli; manzara rastgele beyaz noktalar.
- 15. Kasalı ekranda orb'lar görünmüyor: sayı yalnız renkli silahın yuvasında yazıyor, silahı olmayan rengin orb'u hiç görünmüyor. İki ekran modu olduğu (F8) hiçbir yerde anlatılmıyor.
  - ✅ 26 Aralık, oyunda (kullanıcı deneyecek): kesme taş orb'lar ve ikonlar, atana göre düşman mermileri (`orb_mermi_oyun.py`), yeni ev müziği ve beş boss müziği, arenada sırayla çalan üç müzik (`muzik.py`), Bulut'un ev sohbetleri ve turdaki sözleri, boss'ların savaştaki sözleri ve sesleri (`BossSpeech`; metin `docs/SENARYO.md` 14-16). Kullanıcı arenada daha çok ve farklı tarzda müzik istedi, Arena 1'e alışamadı: dokuz yeni tarz ve Arena 1'in iki yeni hâli (`muzik.py --tarz`) oyuna kondu; Koşu ve Gece ile on üç müzik karışık sırayla çalar, eski Arena 1 çıktı. Müzik yol haritası: ✅ 1 giriş yalnız bir kez çalar (`Music/Giris`), uyarı sesi yükseldi ve müziği kısar (`Sfx.Warn`); ✅ 2 arena 8 müzik, dalgaya göre sakinden serte (`muzik.py --sekiz`), durağan giriş ve orta bölümler hareketlendi; Şelale, Kral, Dişli, Piyanolu, Şakacı çıktı, besteleri betikte duruyor; 3 ezgileri yeniden yaz: ✅ Yürek (oyunun ortak ezgisi 3-2-5-1 üstüne, kullanıcı seçti), ✅ ortak ezgi ev müziğinde ve son boss'ta (`muzik.py --ortak`), ✅ Mızrak ve Koşu (`muzik.py --ezgi`, ortak ezgi yok), öteki arena müzikleri isteğe bağlı; ✅ 4 müzik oyuna tepki verir (`AudioManager.UpdateMood`; boğuklaşma süzgeci tarayıcıda büyük olasılıkla çalışmaz, orada müzik kısılır, yayından önce denenecek); 5 kullanıcı oynayıp seçsin. WebGL'de giriş ile döngünün boşluksuz bağlandığı yayından önce denenecek.
- 16. Başlangıç çok uzun: ilk renkli silah 60 kırmızı, ilk dalga en iyi ihtimalle yaklaşık 25-30 kırmızı veriyor.
- 17. Arcade makinesi salonda zincirli dursun, denenince titresin; TV'de de kilitli görünsün. Ana boss yenilince açılsın.
- 18. Orb'lar 8 saniyede sönüyor, oyunun başında yetişilmiyor.
- 19. Her renge bir silah daha.
- 20. Ses yok (ses dosyası hiç eklenmedi, SoundLibrary boş).

## 24 Aralık, ikinci test: hikâye ve açılış planı (sıra onaylı)
Paket 8'den (ses) önce yapılır. Notların tamamı aşağıda, her birinin paketi yanında.

| Paket | İçerik | Notlar | Durum |
|---|---|---|---|
| 9. Hızlı düzeltmeler | Düşen zincir ve kilit birkaç saniye sonra kaybolur. TV'de kasetlerin yanında arcade seçeneği (ana boss'a kadar zincirli). Öbür boyuta geçiş yaklaşık 0,6 sn'den 3-4 sn'ye çıkar: dalgalanma, renk kayması, karıncalanma. Yeni oyun her renkten 50 orb'la başlar. Kapı dersinin orb'u ayrıca verilir, cüzdandan gitmez | 1, 2, 4, 21, 22 | [~] 24 Aralık'ta oyunda, kısa denetimden geçti; kullanıcı denemesi bekliyor |
| 10. Senaryo, ikinci yazım | Yalnız metin: `docs/SENARYO.md` baştan yazılır, Türkçe ve İngilizce ayrı ayrı (çeviri değil). Onaysız oyuna girmez. Pilotun adı: önce 4812, ilk parçadan sonra Bulut | 5-17, 19, 20, 23 | [x] 24 Aralık'ta onaylandı |
| 11. Konuşmanın oynanışı | Cümle içinde duraksama, farklı yazı hızı, yüz ifadeleri (şaşkın, korkmuş, üzgün), titreyen yazı, araya giren hareketler. Yeni metin oyuna girer | 5, 6, 7 | [~] 24 Aralık'ta oyunda, kısa denetimden geçti; kullanıcı denemesi bekliyor |
| 12. Ölüm ve ara konuşmalar | Ölünce sinyal kaybı ve yakınlaşma aynen kalır, sonra çocuk yatakta uyanır, değişen kısa sözler. Tur sonlarında ve boss'lardan önce ara sıra konuşma | 18, 19 | [~] 24 Aralık'ta oyunda, kısa denetimden geçti; kullanıcı denemesi bekliyor |
| 13. Eksik kalanlar | Aşağıdaki listenin ilk iki maddesi | 3 | [~] 25 Aralık'ta oyunda (taslaklar `docs/mockups/5d/final/`), kısa denetimden geçti; kullanıcı denemesi bekliyor |

Notlar:
- 1. Arcade'in kilidi ve zinciri açıldıktan sonra yerde durmasın.
- 2. TV'den arcade'e ulaşılamıyor (bugün yalnız bitmiş renkli kasetin içinde bir kanal; ana arcade yalnız salondaki makinede).
- 3. Konuşulup eklenmeyenler çıkarılsın.
- 4. Öbür boyuta geçiş cızırtısı daha uzun sürsün.
- 5. Uyanış ve tanışmada duygu ve duraksama yok.
- 6. Pilotun kim olduğu belli değil, çocuk karşısındaki yabancıya tepki vermiyor.
- 7. Konuşmalar fazla basit ve kısa.
- 8. Hikâye hemen "canavarı yen"e geçiyor.
- 9. Son boss baştan söylenmesin, adı geçmesin; gizem kalsın.
- 10. Yalnız kapının açılması gerektiği öğrenilsin; çıkış olduğu bile kesin olmasın.
- 11. Çocuk her şeye hemen uyum sağlıyor ("Parçalar kimde?").
- 12. Pilot boss'ları tek tek saymasın.
- 13. Pilot insan gibi konuşsun.
- 14. Kablolar açıklanmasın, çocuk keşfetsin.
- 15. "I am. From afar." anlaşılmıyor.
- 16. Pilotun adı yok.
- 17. Pilotun sonra odada kalması iyi, kalsın.
- 18. Ölünce yatakta uyanma ve değişen sözler.
- 19. Tur sonunda ve boss'tan önce ara konuşmalar.
- 20. Kapıya orb verme ayin gibi duruyor ("kan", "sıcak", "ısındı", "seni duydu", "hissediyorlar").
- 21. Yeni oyunda her renkten 50 orb.
- 22. Kapı dersi oyuncunun topladığı orb'u almasın.
- 23. Şakalar kötü.

Konuşulup yapılmayanlar (kodla karşılaştırıldı):
1. (25 Aralık'ta oyunda) Çekirdek yenildikten sonraki son sahne (SENARYO 12).
2. (25 Aralık'ta oyunda) Renkli kaseti odaya taşıyıp konsola elle takmak (GDD 12.0).
3. Ses (paket 8).
4. Denge turu, J konuşması, Vezir konuşması, oturum incelemesi.
5. (26 Aralık) Oyunun adı Chroma Rush. Konsolun adı yok.
6. Arkadaş testi ve yayın.
7. (26 Aralık'ta kontrol edildi) Düşman ölüm kareleri oyunda, hepsinin var. Dört renk boss'unun ve Vezir'in piyonunun yenilme çizimleri de oyunda (`BossFall`), kullanıcı deneyecek.
8. Windows deneme build'i: `Dört Tüp/Windows build al` → `Builds/Windows` (26 Aralık'ta alındı, açılıyor).
9. (26 Aralık'ta kontrol edildi) Çağıran, Patlayan ve Blinker'ın saldırı kareleri var ve oyunda (`EnemySprite.actionCount`). Bekçi Patlayan ve Çağıran büyük harekette hazır karelerini kullanmıyordu, bağlandı. Bölünen, sürü ve minyonların ayrı saldırı pozu yok (temasla vuruyorlar).
10. (26 Aralık, İPTAL) Boss barında yarı can işareti: kullanıcı istemedi.
11. (26 Aralık) Ana menü için altı taslak (`docs/mockups/5d/anamenu/yeni_1..6`, `menu_taslak.py`), kullanıcı bugünkü menüyü seçti; menü aynen kalıyor. Yalnız el fikri beğenildi; ilk el çizimi yapay bulundu, ikincisi de zayıf bulundu; üçüncüsü `el_cizim.py` ve `menu_el.py` → `el_taslak.gif` onaylandı ve oyuna kondu (`MenuHand.cs`, `Resources/MenuHand.png`). Silahların sıkma hissi iyi bulundu, iş kapandı.
12. (26 Aralık, YAPILDI) Tarayıcı sürümü: `DevTools.BuildWeb` → `Builds/Web`, sayfası `Assets/WebGLTemplates/ChromaRush`. Yüklenme, menü, açılış, ev, son boss'un başı, kayıt ve hız denendi. Unity Analytics parçası projeden çıkarıldı (oyuncunun cihaz bilgisini gönderiyordu). Kalan: sesi kullanıcı dinleyecek; tam ekranda Esc tarayıcının tam ekranını kapatır, ikinci duraklatma tuşu kullanıcıya soruldu. Sonra itch.io sayfası.
13. Bilerek sonraya bırakılanlar: 2.5D, GDD "Belki sonra".

## Bitirme planı (25 Aralık, kullanıcının yeni maddeleri; sıra öneri, onay bekliyor)
Her paket: taslak ya da kısa tasarım → kullanıcı onayı → oyun. İçerikteki hareketler öneridir, onaysız kodlanmaz.

| Paket | İçerik | Durum |
|---|---|---|
| 14. Boss can barları ve konuşma kutuları | Beş boss'un her birine kendi oyunundan gelen şekilli bar (bugün hepsi aynı düz beyaz bar). Konuşma kutusu ve balon oyunun tarzında; boss'ların balonu ayrı | [~] 25 Aralık, oyunda (kullanıcı deneyecek): beş bar (`boss_bar_oyun.py`, `BossHud`), boss balonları ve televizyon kutusu (`TalkFrame`). %50 öfke çizgisi yeni barlarda yok |
| 14b. Ara sahne geçme | Boşluk basılı tutulur, sahne mavi "ileri sar" ekranının arkasında sonuna kadar oynar (kullanıcının ek maddesi) | [~] 25 Aralık, oyunda (`SceneSkip`), kullanıcı deneyecek |
| 14c. Son boss'la yeniden savaş | Oyun bitince TV'de arcade makinesinin yanına ikinci makine gelir; kazanınca bitiş sahnesi oynamaz (kullanıcının ek maddesi) | [~] 25 Aralık, oyunda (`GameState.Rematch`), kullanıcı deneyecek |
| 15. Bekçiler | Atılan ve Nişancı iyi, ötekiler boş: Patlayan (yalnız yürüyüp mayın bırakıyor, en öncelikli), Kalkanlı (mermi süngeri), Koşucu, Çağıran, Prizma. Her birine bir büyük, uyarılı hareket | [~] 25 Aralık: beşi de oyunda, ayrıntı GDD 8.1. Kullanıcı denemesi bekliyor |
| 16. Dört renk boss'u | Dev, Vezir, Yarışçı, Mantar: yeni hareketler, öfkede savaşın değişmesi. Dördü de oyunda, test bekliyor | [ ] |
| 17. Son boss | Baştan kurulan savaş: her renkte yenilen boss'un oyununa döner, hareketleri ve arena değişir; yüzleri; sonda kendi yüzü (tasarım onaylandı, GDD 11.2). Adımlar: yüz ve el taslağı, kırmızı ve mavi, sarı ve yeşil ve final | [~] tamamı oyunda (dört renk, geri sarma, kendi yüzü), kullanıcı deneyecek |
| 18. Ana menü ve tanıtım | Menü; evdeki silah sandığı, gelişim masası, kapılar, kayıt/çıkış gezilmeden de öğrenilsin (pilot bugün gelişim masasını hiç göstermiyor) | [~] 25 Aralık, oyunda (`MainMenu`, `HomeGuide.ShelfStep/TourStep`), kullanıcı deneyecek |
| 19. Denge turu | Silahlar, canlar, orb kazancı, ses oranları (5c parça 5); 15-17 bittikten sonra | [ ] |
| 20. Kimlik ve yayın | Oyunun adı, masaüstü ikonu, imleç, pencere adı, tekrar oynama konuşması (J), tarayıcı sürümü, arkadaş testi | [~] ad Chroma Rush (26 Aralık), ikon, imleç ve pencere adı oyunda; J, tarayıcı ve test kaldı |

### Test notları (25 Aralık, kullanıcı ve kardeşi)
- [~] Son boss'un mavi aşaması çok basit. Üç hareket oyunda (eksilen tahta, yürüyen piyonlar, kaçan şah), kullanıcı deneyecek.
- [ ] Yeşil aşaması da çok basit, 4. aşama hemen geçiliyor. Üç hareket oyunda (akan adalar, şişen mantar, çatlak ada), kullanıcı deneyecek.
- [~] Son savaş kısa: 1 dakikada yarısı bitti. Oyunda: aşama canı 7500, kapalıyken hasar yarı, saniyelik hasara sınır. Gerçek süre ölçülmedi, kullanıcı deneyecek.
- [~] Bulut daha çok konuşsun (görev bitince, aralarda). Sözler oyunda (SENARYO 17), kullanıcı deneyecek.
- Geri kalan her şey beğenildi.
- Paket 18 ve 20 taslakları `docs/mockups/5d/anamenu/`: seçilenler: C menüsü (kasetler), A ikonu, 1. nişangâh. Üçü de oyunda.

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

