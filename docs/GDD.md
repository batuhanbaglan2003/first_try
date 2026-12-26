# Chroma Rush — Oyun Tasarım Belgesi (GDD)

Oyunun adı (karar, 26 Aralık 2026): **Chroma Rush**. Eski çalışma adı Dört Tüp; Unity menüsünde ve kayıt anahtarlarında (`dorttup_`) öyle kaldı.

> Sürüm 0.79, 23 Aralık 2026.
> Bu belge hem tasarım hem uygulama referansıdır. Sayısal değerler başlangıç değerleridir, oynanış testinden sonra ayarlanacaktır.
> Değişiklik geçmişi: docs/arsiv/GDD_GECMIS.md

---

## 1. Özet

**Tek cümle:** Dalga dalga zorlaşan arenada renkli orb toplayan, bu orb'ları hem mermi hem para olarak kullanan ve dört renk tüpünü doldurarak final boss'un kapısını açan bir nişancının arena oyunu.

- **Tür:** Top-down arena shooter, ölümler arası kalıcı gelişim (roguelite)
- **Motor:** Unity 6, Universal 2D (URP)
- **Platform:** Tarayıcı (WebGL), itch.io
- **Kontrol:** Klavye ve fare
- **Hedef oyuncu:** Arka planda video açıkken bile oynanabilen, kısa turlu, rahat ama aksiyonlu bir oyun arayan oyuncu
- **İlham:** Color Theory (Ayaz Jam 2026) görsel dili; Hades ve Brotato'daki oda/arena döngüsü; eski tüplü televizyon ekranı

### 1.1 Hikâye (0.27)

**Kurgu:** 80'ler-90'lar Türkiye'si. Sıradan bir çocuk, odasındaki tüplü televizyona eski, ucuz bir konsol bağlar ve çalıştırır. Ekran parlar, çocuk ekranın içine çekilir ve konsoldaki oyunun dünyasına düşer. Amacı eve dönmek: yeterince orb toplayıp bütün boss'ları yenmek.

- **Oyuncu:** Çocuk konsola düşünce oyunun kahramanına dönüşür; çocuğun kendisi sadece giriş ve final çizimlerinde görünür. Oyun içindeki karakter: kısa saçlı, iri kafalı, nokta gözlü, sade ve sevimli bir figür; boynunda koşarken arkada dalgalanan uzun bir atkı. Beyaz ağırlıklı çizilir (bkz. 14.2).
- **Konsol:** Hayali bir konsol; gerçek marka, isim ve logo kullanılmaz. Adı sonra konacak. Dönemin havası (her konsola "Atari" denmesi, taklit konsollar, bozuk kasetler, karıncalı tüplü TV) ilham olarak alınır, kopyalanmaz.

**Bozuk konsol (0.31):** Konsolun içi bir virüsle bozulmuş. Virüs konsoldaki eski oyunların karakterlerini ve parçalarını ele geçirmiş: yarım çizilmiş, pikselleri dağılmış, rengi kaymış yaratıklar. Bunlar oyunun düşmanlarıdır; sevimli hayvan değil, bozulmuş oyun karakterleri, robotlar ve donanım parçaları. Böcek, örümcek ve benzeri yaratık temaları hiçbir yerde kullanılmaz. Dört tüp, TV'nin dört tüpüdür; her renk bir tüpün bölgesi, her renk boss'u o tüpü ele geçirmiş virüs parçasıdır.

**Mekaniklerin hikâyedeki karşılığı:**

| Oyunda | Hikâyede |
|---|---|
| Ev (hub) | Çocuğun kendi evinin kopyası; TV'den renkli kablolar çıkar, oda kapıları renklidir (0.78) |
| Odanın kapısı | Konsolun dünyasına çıkış (arena) |
| Düşmanlar | Virüsün bozduğu oyun karakterleri, robotlar ve donanım parçaları (siluetleri davranışlarını anlatır, bkz. 14.5) |
| Dört tüp | TV'nin dört tüpü; orb yükledikçe tüpler yeniden yanar |
| Renk boss'ları (Dev, Vezir, Yarışçı, Mantar; 0.55) | Virüsün bozduğu eski oyunların karakterleri; her biri bir tüpü ele geçirmiş |
| Çekirdek | Virüsün kendisi, konsolun işlemcisine yerleşmiş; yenilince çıkış açılır |
| Portal | TV ekranının içi; eve dönüş yolu |
| Pixel art ve CRT ekran | Oyunun eski bir konsolun içinde geçmesinin doğal sonucu |

**Açılış akışı (0.78, kullanıcının kararı; eski 0.31 akışının yerine geçer):** taslaklar `docs/mockups/5d/acilis/`. Yalnız yeni kayıtta oynar, Esc menüsünden atlanır, E basılı tutulunca kargo sahnesi hızlanır. Baştan sona oyunda (24 Aralık).
1. **Ev önü:** Oyun gerçek dünyada, akşamüstü başlar. Farları sönük, yazısız, paslı bir araç gelir. Yüzünü şapka ve atkıyla saklayan kurye kutuyu kendinden uzak tutarak getirir, kapıya bırakır. Kutu kıpırdar, aralığından ışık sızar; kurye zili çalmadan kaçar. Çocuk çıkar, oyuncu E ile kutuyu alır.
   - **Sokak:** beş ev, bizimki ortada; iki uç yol çalışmasıyla kapalı, komşulara girilmez. Bitkiler rüzgârda sallanır, ışık oyunun kendi ışığıdır. E ile: ağaçtan yaprak düşer, posta kutusu açılır, bisiklet zili ve kapı zili çalar, çiçekler sallanır, sokak lambası titrer, duvardaki kedi başını kaldırır, potaya top atılır. Ödül yoktur.
   - **Yönlendirme:** sıradaki yerin üstünde küçük ok ve hafif ışık durur; hedef ekranda değilse ok çocuğun yanında yolu gösterir. Oyuncu 12 saniye oyalanırsa belirginleşir.
2. **Gerçek ev:** Çocuk kutuyu kucağında odasına, TV'nin yanına taşır. Her adımı oyuncu E ile yapar: kutuyu bırakır, açıp kaseti alır, konsola takar, TV'yi açar (karıncalanır), mindere oturur.
3. **İçeri çekilme:** Çocuk mindere oturunca (kaset seçimi açılmaz) ekranda dört renk döner, odaya taşar, çocuğa dolanır ve onu televizyonun içine çeker. Ekran söner, oda boş kalır; sonra yayın bozulur: oda dalgalanır, televizyon görüntüsüne döner, yukarı kayar ve karıncalanmada kaybolur, öbür evin görüntüsü aynı yoldan yerine oturur (yaklaşık 4,5 sn; `ScreenWave`, `TvFeel.Static`). Atlanabilir. (Hazır IntroPanel kareleri kullanılmaz.) Ses (26 Aralık 2026): renkler uyanınca ev müziği pili biten kasetçalar gibi yavaşlayıp bozulur, çocuk yakalanınca susar, yerine oyunun ezgisinden hızlanan kısa bir melodi çalar; ekran sönünce tam sessizlik, öbür evde gözler açılırken ev müziği yavaşça döner. Sahneyi yalnız boşluk hızlandırır, E hızlandırmaz.
4. **Kopya ev:** Çocuk evinin aynısında, yerde uyanır, kalkıp evi tek başına gezer; sonra TV karıncalanır ve pilot gelir. Tek fark: TV'den uzayan dört renkli kablo ve kabloların gittiği dört renkli oda kapısı.
5. **Dış kapı kilitli:** Çocuk evden çıkmak ister. Dış kapı **son boss kapısıdır** ve üstünde dört boş yuva vardır. Açmak için dört parça gerekir (her renk boss'undan bir tane).
6. **Rehber:** Çakma pilot gelir ve oyunu adım adım öğretir.
7. **Final:** Dört parça takılır, kapı açılır, son boss yenilir, çocuk gerçek evin kapısından çıkar.

**Konuşma:** Çocuk ve pilot karşılıklı konuşur; bütün sözler `docs/SENARYO.md`. Ara sahnede altta yazı kutusu, konuşanın küçük yüz resmi (pilot solda, çocuk sağda), tuşla ilerler. Oynarken konuşanın başının üstünde küçük balon (en çok iki kısa satır), kendiliğinden söner. Yüzün altı ifadesi vardır (sakin, korkmuş, üzgün, kızgın, gülümser, gözünü kaçırır); yazı noktalamada duraksar, korkulu yazı titrer.

**Ölünce (24 Aralık 2026):** sinyal kaybı ve TV'deki sonuçtan sonra çocuk yatağında uyanır, sıçrayıp doğrulur, her seferinde değişen kısa bir söz söyler. Kaçınca arada bir pilotla konuşulur.

**Gizem (karar, 24 Aralık 2026):** Kapının arkası, boss'ların listesi ve kabloların ne olduğu söylenmez. Son boss'un adı evde ve konuşmalarda geçmez, savaşa girince öğrenilir (25 Aralık). Bilinen tek şey dış kapının kilitli olduğu ve dört boş yuvası. Pilot kendine 4812 der; ilk parçadan sonra çocuk ona Bulut adını takar.

**Evdeki öğretici (24 Aralık 2026, oyunda, kullanıcının denemesi bekleniyor):** yalnız yeni kayıtta ve bir kez; adım kayda yazılır. Duraklatma menüsünden atlanır, E basılı tutulunca sahne hızlanır.
0. Keşif: çocuk evi tek başına gezer, gördüklerine kısa söz söyler. TV, sandık ve kitaplık daha çalışmaz, oyuncaklar çalışır. Dış kapıyı deneyince (ya da 40 sn yeni bir şey görmeyince) TV gürültü yapar, küçük bir ok odayı gösterir.
1. Tanışma: çocuk odasına dönünce TV karıncalanır, pilot camdan fırlayıp yüzüstü düşer. Zıplama şakası kalktı.
2. Dış kapı: pilot önden yürür, geride kalan çocuğu bekler. Kapıda dört boş yuvayı gösterir.
3. TV: orb'u ve kabloları anlatır, mindere oturtur, ilk tura gönderir.
4. Dönüş: kaçana ve ölene ayrı konuşma. Sandık: ilk renkli silah. 
5. Renkli kapı: pilot 20 orb verir, hangi kapıya verilirse oraya gider; oyuncunun cüzdanından düşmez.
6. Veda: pilot evde, çocuğun odasında kalır; yanına gelince arada laf atar (eski kayıtlarda da).

**Öğreticiden sonra:** yeni bulunan kasetin kahramanı odada bir kez tanıtılır. Yenilmemiş boss'tan önce pilot kutuda tek cümlelik ipucu verir, kutu kendiliğinden kapanır. Boss yenilip dönülünce kaçıncı parça olduğuna göre konuşulur. Dört parça takılınca dış kapıda bir konuşma daha vardır.

Kod: `HomeGuide` (adımlar ve sözler), `GuideWalker` (yürüyüş), `GuideTalk` (kutu ve balon).

**Arenadaki öğretici (24 Aralık 2026, oyunda, kullanıcının denemesi bekleniyor):** yeni kayıtta, ilk turda, 1. dalgadan önce. Adımlar oyuncu yapınca geçer, alıştırmada hasar alınmaz. Pilot arenada durur, düşmanlar ona dokunmaz.
1. Ateş: 3 yavaş kırmızı Koşucu.
2. Orb: düşen orb'lar toplanır (hepsi sönerse yeni düşman gelir).
3. Kırmızıya kırmızı: pilot Üçlü Atış'ı hediye eder (kalıcı, tura takılı), 2 tuşu, toplanan orb mermi olur. Alıştırma atlansa da silah verilir.
4. Atılma: bir Nişancı ateş eder, bir kez atılınca geçer.
5. 1. dalga başlar; bu ilk turda 3 raunddur ve sonundaki Bekçi yarı canlıdır. 2. dalga her zamanki gibi 6. raunddan başlar.
6. Öğretici sürerken 1. dalga bitip kapı açılınca pilot çıkışı söyler ve kapının yanında bekler.

Yarıda çıkılırsa baştan başlar, duraklatma menüsünden atlanır. Kod: `ArenaGuide`; `RoundManager.Start` çağırır.

**NPC'ler (0.31, ayrıntıları sonra):**
- **Rehber (karar, 23 Aralık 2026):** Çakma bir oyun kahramanı, pilot. 90'ların "9999 oyun 1 arada" kasetlerinden birinden; kendini efsane sanır ama oyununu kimse hatırlamaz. Virüs onu ele geçirmedi, çünkü zaten bozuktu. Kısa boylu, göbekli; deri başlık, gözlük, dev eldiven, soluk pelerin, göğsünde yanlış basılmış bir harf, kenarlarında baskı kayması (yalnız onda olur). Her şeyi zıplayarak çözmeye çalışır, zıplaması havada takılır. Göndermeler sözünde ve hareketindedir; bilinen hiçbir karaktere benzemez (kasket, bıyık, tulum, yeşil külah yok). Eski kaset kafalı maskotun yerine geçer. Çizim: `Tools/aseprite/task_5d/esya/pilot.py`, `docs/mockups/5d/maskot/`.
- **Önce düşen çocuk:** Çocuktan önce konsola düşmüş başka bir çocuk. Hikâyenin duygusal tarafını taşır.

Giriş ve final çizimleri oyun içi çizimlerden sonra yapılır.

---

## 2. Ana döngü

1. **Ev:** Oyun doğrudan öbür boyutun evinde açılır, ayrı bir giriş menüsü yoktur (yeni kayıtta önce gerçek evdeki açılış oynar, 1.1). Oyuncu sandıkta silah açar, geliştirir ve tura her renkten götüreceği silahı seçer. Kitaplıkta can, hız, atılma, çekim ve kalkan alır. Cüzdandaki orb'ları dilediği renkli kapıya elle verir. Sonra TV'nin başına oturup kaset seçer.
2. **Arena:** Rastgele bir arena düzeninde raundlar başlar. 5 raund bir dalgadır. Raundlar ilerledikçe düşmanlar çoğalır, güçlenir, yeni tipler eklenir ve düşen orb'ların değeri büyür. Oyuncu renkli silahlarına orb harcar. **Arenada yükseltme seçimi yapılmaz.**
3. **Dalga sonu:** Her dalganın son raundunda bir Bekçi çıkar. Dalga bitince ekranda "1. DALGA TAMAM" yazar ve çıkış kapısı açılır. Oyuncu ya çıkar ya da devam eder.
4. **Tur sonu:** Kapıdan çıkarsa elindeki bütün orb'ları, ölürse %30'unu cüzdanına götürür.
5. **Gelişim ve boss:** Cüzdandaki orb'lar ya sandıkta ve kitaplıkta harcanır ya da renkli kapılara verilir. Kapıya giren orb geri çıkmaz. 1500'e dolan kapı açılır; odadaki kaset o rengin görevini ve boss'unu başlatır (12.0).
6. **Oyun sonu:** Final boss yenilince son sahne oynar (12.0) ve salondaki arcade makinesi açılır.

Oyuncunun iki büyük kararı vardır: arenada "elimdekiyle çıkayım mı, daha büyük orb'lar için kalayım mı?", odada "bu orb'larla güçleneyim mi, boss'a mı yatırayım?"

---

## 3. Kontroller

| Tuş | Ne yapar |
|---|---|
| W A S D | Hareket |
| Fare | Nişan alma (silah imlece döner) |
| Sol tık (basılı tut) | Ateş |
| Space / sağ tık | Atılma (dash) |
| 1 2 3 4 5 / fare tekerleği | Silahlar arasında geçiş: 1 temel silah, 2 kırmızı, 3 mavi, 4 sarı, 5 yeşil (o renkte silah seçilmediyse tuş boştur) |
| E | TV minderi, sandık, kitaplık, masa, arcade makinesi ve dış kapıyla etkileşim |
| E (renkli kapının önünde, basılı tut) | Cüzdandan o kapıya orb verme. Kapı alttan yukarı kendi rengiyle dolar (1500), dolunca itilerek açılır; evde ayrı tüp yoktur |
| E (renk odasında) | Kasetin saklandığı eşyayı açma, sonra kaseti alma. Alınınca kucakta taşınır, konsolun önünde E ile takılır (12.0). Öbür eşyalarla küçük, ödülsüz etkileşimler de E iledir. Her renk odasında bir eşyanın altında ya da içinde bir çocuk resmi saklıdır: takvim (sarı), havlu (mavi), komodin çekmecesi (kırmızı), deterjan kutusu (yeşil). Resim büyüyerek açılır ve o rengin boss'una karşı ne yapılacağını yazısız anlatır |
| Fare (stand ekranlarında) | Satın alma ve silah seçme |
| Esc | Duraklatma / açık paneli kapatma |

Unity'nin yeni Input System paketi kullanılır.

---

## 4. Kazanma ve kaybetme

- **Çıkış kapısından çıkmak:** Elde kalan bütün orb'lar cüzdana gider.
- **Arenada ölmek:** Elde kalan orb'ların her renkte %30'u cüzdana gider (yukarı yuvarlanır). Açılmış silahlar, yükseltmeler ve tüplere yüklenmiş orb'lar kaybolmaz.
- **Boss'a yenilmek:** Tüpler dolu ve kapı açık kalır, oyuncu güçlenip tekrar dener. Tekrar denemek bedavadır.
- **Kazanma:** Final boss yenilince son sahne oynar (12.0), sonra oyuncu odaya döner ve arcade modu açılır.

---

## 5. Oyuncu

| Özellik | Başlangıç değeri |
|---|---|
| Hareket hızı | 5 birim/sn |
| Can | 100 (Can gelişimi seviye başına +5, en fazla 150) |
| Hasar sonrası dokunulmazlık | 0,8 sn (sprite yanıp söner) |
| Orb çekim yarıçapı | 1,5 birim |
| Atılma | 3,5 birim, 0,15 sn, bekleme 0,9 sn |
| Kalkan | Yok (gelişim standından alınır) |

1 birim = 16 piksel = 1 tile.

**Atılma (dash):** Hareket yönüne, tuşa basılmıyorsa nişan yönüne atılır. Atılırken hasar almaz, düşmanların ve mermilerin içinden geçer, duvardan geçmez. Atılırken ateş edebilir. Arkasında kısa süren soluk izler bırakır. Bekleme süresi HUD'da sol alttaki atılma dairesinde gösterilir.

**Hasar:** Hasar türe göre değişir: küçük düşman (Sürü, yavru) teması 8, düşman teması 15, mermi 10, mayın 18, patlama 24, boss mermisi 24, boss teması ve mayını 36, boss ışını 40. Hasar alınca 0,8 sn dokunulmazlık başlar, yani bir düşman en fazla 0,8 sn'de bir vurabilir. Düşmana değince oyuncu geri itilir, düşmanın içinde kalıp art arda hasar yemez.

**İyileşme:**
- Her dalga sonunda canın %20'si dolar, kalkan da yenilenir (kalkan artık her raund başında dolmaz, sadece dalga sonunda ve boss savaşı başında) (dalga yazısının altında "Can +%20").
- Normal düşmanlar ölünce %3 ihtimalle can paketi düşer (+15 can): beyaz zemin üstünde kırmızı artı.
- Bekçi ölünce her zaman bir can paketi ve bir kalkan paketi (+1 kalkan, mavi halka) düşer.
- Paketler hafifçe zıplar, oyuncu 2,5 birim yaklaşınca ona çekilir, değince alınır. 12 sn sonra (son 3 sn yanıp sönerek) kaybolur.

**Kalkan:** Oyuncunun etrafında ince, yarı saydam bir halka. Bir vuruşu tamamen emer ve kırılır (kısa bir kırılma efekti, dokunulmazlık süresi başlar). Dalga sonunda ve boss savaşı başında yenilenir. Seviyeleri 7.3'te.

---

## 6. Silahlar

### 6.1 Temel kurallar

- **Temel silah (beyaz):** Tek Atış. Her zaman elde, 1 tuşunda. Mermisi sınırsızdır, renk bonusu yoktur.
- **Renkli silahlar:** Her biri bir renge aittir ve o rengin orb'larını mermi olarak harcar. Oyuncu tura her renkten en fazla bir silah götürür: en fazla 4 renkli silah. Her rengin tuşu sabittir (2 kırmızı, 3 mavi, 4 sarı, 5 yeşil).
- **Mermi:** Elde tutulan orb'lar hem eve götürülecek kazanç hem mermidir. Renkli silah kendi rengindeki orb'ları harcar. Bir orb her dalgada tablodaki "1 orb = N atış" kadar atış verir: bir orb'luk mermi, eldeki değerden o dalganın orb değeri kadar düşer (1. dalgada 1, 2. dalgada 2, 3. dalgada 5, sonra 12). Böylece ileri dalgalarda büyüyen orb'lar mermiyi şişirmez. Elde orb değerinden azı kaldıysa orantılı atış verir. Orb'u biten renkli silahla ateş edilemez, oyuncu otomatik olarak temel silaha geçer. Kartın altında o rengin eldeki değeri yazar.
- **Renk bonusu:** Renkli silah kendi rengindeki düşmana 1,5 kat hasar verir. Diğer renklere normal hasar verir.
- Tura her zaman 0 orb'la başlanır.
- Bütün mermiler 1,5 sn sonra ya da duvara çarpınca yok olur (aksi yazılmadıkça).

### 6.2 Renklerin kimliği

| Renk | Kimlik | Ne hissettirir |
|---|---|---|
| Kırmızı | Yakın ve sert | Kalabalığın içine dalıp temizlemek |
| Mavi | Hassas ve delici | Uzaktan, sıraya girmiş düşmanları tek atışta biçmek, kontrol |
| Sarı | Hızlı ve seri | Sürekli ateş, çok vuruş, hareket halinde |
| Yeşil | Alan ve tuzak | Yer tutmak, patlamalar, kendiliğinden işleyen hasar |

### 6.3 Silah listesi

| Silah | Renk | Hasar | Atış aralığı | Mermi hızı | 1 orb = | Özellik | Durum |
|---|---|---|---|---|---|---|---|
| Tek Atış | Beyaz | 10 | 0,35 sn | 14 | Sınırsız | Tek mermi, temel silah | Var |
| Üçlü Atış | Kırmızı | 9 x 3 | 0,4 sn | 13 | 6 atış | 8° aralıklı dar yelpaze, yakında üçü birden vurur | Var |
| Pompalı | Kırmızı | 6 x 8 | 0,7 sn | 16 (±%15) | 3 atış | ~20° dar kümede 8 iri saçma (5x5), 0,6 sn ömür (~9,5 birim). Atışta ekran güçlü sarsılır, oyuncu geri teper, büyük namlu parlaması. Vurduğu düşmanı 3 kat geri savurur, isabette çok kısa donma | Var |
| Alev Püskürtücü | Kırmızı | 4 | 0,05 sn | 11 | 25 atış | Basılı tutunca koni, 3 düşmana kadar deler, 0,68 sn ömür (menzil ~7,5 birim), düşmanı itmez (0.28) | Var |
| Sniper | Mavi | 40 | 1,2 sn | 30 | 2 atış | 3 düşmanı delip geçer | Var |
| Lazer | Mavi | 6 / 0,1 sn | sürekli | — | 1 sn = 1 orb | Basılı tutunca ~9 birimlik ışın (duvarda durur). İlk 3 düşmana tam, sonrakilere yarı hasar. 0,5 sn'de ısınır: başta %40 hasar, ısındıkça kalınlaşır (0.41) | Var |
| Buz Tüfeği | Mavi | 11 | 0,3 sn | 15 | 7 atış | Çarptığı yere (düşman ya da duvar) 1,8 birim yarıçaplı buz birikintisi bırakır: 3 sn kalır, üstündeki bütün düşmanlar %60 yavaşlar. Vurduğu düşman ayrıca 1,5 sn %50 yavaşlar | Var |
| Taramalı | Sarı | 5 | 0,08 sn | 16 | 14 atış | ±5° rastgele sapma | Var |
| Şimşek | Sarı | 9 | 0,4 sn | anında | 4 atış | Anında giden ark (~10 birim, duvarda durur). İsabet eden düşmandan 2 yakın düşmana sıçrar (4 birim içinde) (0.42) | Var |
| Bumerang | Sarı | 15 | 0,55 sn | 16 | 3 atış | 10 birim gidip geri döner, gidişte ve dönüşte deler; dönüşte gidişte vurduğu düşmana 1,5 kat (0.45) | Var |
| Bomba Atar | Yeşil | 32 | 0,9 sn | 9 | 2 atış | Çarpınca ya da 0,8 sn sonra 2 birim yarıçapta patlar, şok dalgası çevresindekileri savurur (0.42) | Var |
| Mayın Bırakıcı | Yeşil | 30 | 0,7 sn | — | 2 atış | Oyuncunun ayağının dibine mayın bırakır, düşman değince 1,5 birim patlar, en fazla 6 mayın | Var |
| Güdümlü Roket | Yeşil | 30 | 0,7 sn | 8 | 3 atış | En yakın düşmana döner, 2 birim patlar, şok dalgası savurur (0.42; hasar Parça 4'te kesinleşir) | Var |
| Dolan Top | Kırmızı | 15-60 | 0,9 sn dolum + 0,25 sn | 13 | 1 atış | Basılı tutunca namluda büyür, bırakınca gider; hasar, boy ve tepme doluluğa göre. Tam dolu top herkesi deler ve savurur, kısa basış tek düşmana değen küçük top. Orb bırakınca harcanır, silah değişirse top söner | Var |
| Seken Disk | Mavi | 14 | 0,5 sn | 14 | 2 atış | Düşmanları deler, duvardan 4 kez seker; her sekişte %25 daha sert vurur ve izi beyazlaşır | Var |
| Elektrik Küresi | Sarı | 4 / 0,2 sn | 1,4 sn | 3 | 1 atış | Yavaş gider (3,2 sn), 2,5 birim içindeki en yakın 3 düşmanı sürekli çarpar, itmez. Duvarda durur ve çarpmaya devam eder. Menzilini titreşen noktalar gösterir | Var |
| Yapışkan Bomba | Yeşil | 42 | 0,8 sn | 11 | 2 orb = 1 atış | Düşmana, duvara ya da yere yapışır, 1,2 sn sonra 2 birim patlar; yapıştığı düşman onu taşır. Tepesindeki kırmızı lamba patlamaya doğru hızlanır | Var |

Silah kartı simgeleri ekip çizene kadar yer tutucudur.

---

## 7. Odadaki standlar ve satın alma

Odada iki stand vardır, E ile ekranları açılır. Bütün satın almalar cüzdandaki renkli orb'larla yapılır. Yetenek ağacı yoktur.

### 7.1 Silah standı: silah açma

Oyun başında sadece Tek Atış açıktır. Ön koşul yoktur, her silah doğrudan açılabilir. Fiyat silahın renginden ödenir.

| Silah | Maliyet |
|---|---|
| Tek Atış | Açık |
| Üçlü Atış | 60 kırmızı |
| Sniper / Taramalı | 150 mavi / 150 sarı |
| Bomba Atar | 200 yeşil |
| Her rengin 2. silahı (Pompalı, Buz Tüfeği, Şimşek, Mayın Bırakıcı) | 500 |
| Her rengin 3. silahı (Alev Püskürtücü, Lazer, Bumerang, Güdümlü Roket) | 1500 |
| Her rengin 4. silahı (Dolan Top, Seken Disk, Elektrik Küresi, Yapışkan Bomba) | 1500 |

### 7.2 Silah standı: silah geliştirmeleri (her silah için ayrı, silahın renginden)

| Geliştirme | Seviyeler | Maliyetler | Etki |
|---|---|---|---|
| Hasar | 5 | 30 / 70 / 130 / 230 / 390 | Seviye başına +%21 hasar (en fazla +%105) |
| Atış hızı | 5 | 30 / 70 / 130 / 230 / 390 | Seviye başına atış aralığı -%7,2 (en fazla -%36) |
| Verim | 4 | 60 / 110 / 180 / 300 | Seviye başına orb başına %25 daha fazla atış (renkli silahlar, en fazla iki katı) |

26 Aralık 2026: adımlar çoğaldı ve küçüldü; en yüksek değerler ve toplam fiyat değişmedi. Eski kayıtta seviyeler aynı güce çevrilir, arada kalan yukarı yuvarlanır. Verimin küsuratı birikir: 1 orb = 1,25 atış, dört orb'da bir fazladan atış demektir.

Tek Atış'ın geliştirmeleri her renkten eşit ödenir: sırayla her renkten 10 / 20 / 40 / 70 / 115.

### 7.3 Gelişim standı

| Yükseltme | Renk | Seviyeler | Maliyetler | Etki |
|---|---|---|---|---|
| Can | Kırmızı | 10 | 40 / 60 / 100 / 150 / 220 / 300 / 400 / 500 / 570 / 640 | Seviye başına +5 can (en fazla 150) |
| Hız | Yeşil | 5 | 60 / 120 / 200 / 300 / 420 | Seviye başına +%6 hareket hızı |
| Çekim | Sarı | 5 | 40 / 80 / 130 / 210 / 300 | Seviye başına orb çekim yarıçapı +0,3 birim |
| Atılma | Mavi | 3 | 100 / 200 / 350 | Seviye başına atılma beklemesi -0,1 sn |
| Kalkan | Her renkten | 3 | her renkten 100 / 400 / 1200 | 1: raund başında 1 kalkan. 2: kırılan kalkan 15 sn sonra yenilenir. 3: raund başında 2 kalkan |

### 7.4 Silah seçimi

Silah standında her renkten bir açık silah "tura götür" olarak işaretlenir. Aynı renkten başka bir silah seçilince öncekinin yerine geçer; seçili silaha tekrar tıklanınca o renk boş kalır. Yeni açılan silah, o renkte seçili silah yoksa tura kendiliğinden eklenir. Seçim kayda yazılır, bir sonraki turda aynı kalır.

Eski kayıt (en fazla 2 renkli silah) açılırsa seçili silahlar kendi renklerine yerleşir, boş kalan renklere o rengin ilk açık silahı seçilir.

---

## 8. Düşmanlar

Davranış renge bağlı değildir (renk kullanan düşmanlar hariç). Her tip dört renkten herhangi birinde çıkabilir. Renk, düşürülen orb'un rengini ve hangi renkli silahın ona 1,5 kat hasar verdiğini belirler.

| Tip | Can | Hız | Davranış | Orb | İlk raund |
|---|---|---|---|---|---|
| Koşucu | 15 | 2,5 | Düz oyuncuya koşar. Temas hasarı 1. | 1 | 1 |
| Nişancı | 19 | 1,5 | Oyuncuyla 7 birim mesafe korur. 2,2 sn'de bir, 0,3 sn beyaz yanıp söndükten sonra 0,15 sn arayla 3'lü seri atar (hız 8, hasar 1). Oyuncunun 0,35 sn sonra olacağı yere nişan alır. | 2 | 2 |
| Patlayan | 11 | 3 | 1,5 birim yaklaşınca durur, 0,6 sn şişip yanıp söner, 2 birim yarıçapta patlar (hasar 1). Patlama diğer düşmanlara da vurur. | 1 | 3 |
| Atılan | 22 | 2 | Oyuncuya 9 birime kadar yürür. 0,5 sn titreyerek uyarır, bu sırada atılma yönünü ve uzunluğunu gösteren bir çizgi belirir. 0,55 sn 20 hızla atılır (11 birim), sonra 0,8 sn bekler. Temas hasarı 1. | 2 | 4 |
| Bölünen | 22 | 2 | Ölünce iki küçük, hızlı koşucuya (can 6, hız 3,5) bölünür. | 1 (+1'er) | 6 |
| Sürü | 4 | 4 | 6-8'lik gruplar halinde çıkar, oyuncunun etrafında dolanıp üstüne çullanır. Temas hasarı 1. | 1 / 3 tanede | 7 |
| Kalkanlı | 30 | 1,5 | Önünde oyuncuya dönük bir kalkan var, önden ±55° korur, sadece yandan ve arkadan hasar alır. Kalkan yavaş döner (saniyede 70°): etrafında dolaşan oyuncu arkasını bulur. Kalkanın kendi canı var: önden 30 hasar emince kırılır (kısa sarsıntı), 4 sn sonra geri gelir; hasar aldıkça soluklaşır. Patlamalar kalkanı aşar. | 3 | 8 |
| Çağıran | 26 | 1 | Oyuncudan 8 birim uzakta durur, 6 sn'de bir 2 küçük koşucu çıkarır, aynı anda en fazla 3 küçük koşucusu olur (0.28). Çağırmadan önce 0,5 sn parlar. | 3 | 10 |
| Bukalemun | 22 | 2 | 3 sn'de bir rengini değiştirir. Değiştirmeden 0,5 sn önce yeni renginde yanıp söner. Öldüğü andaki renginde orb düşürür. | 2 | 11 |
| Yörüngeci | 19 | 3 | Oyuncunun etrafında 5 birim mesafede daire çizer, 1,5 sn'de bir mermi atar. | 2 | 12 |
| Prizma | 45 | 1,2 | Kendi rengindeki silahtan tam hasar alır, diğer her şeyden %20. Üstünde dönen bir prizma parlar. | 4 | 13 |
| Renk Kalkancısı | 30 | 1 | 4 birim içindeki düşmanlara kendi renginde bir kalkan verir (her biri bir vuruş emer). Ondan önce öldürülmeli. | 3 | 14 |
| Mayıncı | 22 | 2 | Dolaşıp yere mayın bırakır, mayın 2 sn sonra 1,5 birimde patlar. Mayın yanıp sönerek uyarır. | 2 | 16 |
| Işınlanan | 19 | — | 3 sn'de bir oyuncunun 4 birim yakınına ışınlanır. Önce yerde 0,6 sn işaret belirir. | 2 | 17 |

Tablodaki can ve hız değerleri temel değerlerdir. 0.16'dan beri düşman sayısı azaldı, buna karşılık düşmanların canı tablodakinin %120'si (0.17) ve hızları %110'udur. Bekçi ve final boss bundan etkilenmez.

**Yol bulma:** Düşmanlar oyuncuya düz gider; önleri duvarla kapanırsa ya da bir yere takılırsa (0,2 sn istediği hızın çok altında kalırsa) arenanın yol haritasıyla (duvar hücrelerinden oyuncuya en kısa yol, köşeleri sıyırmadan) duvarın etrafından dolaşır.

**Uyarı kuralı:** Ani saldırısı olan her düşman saldırıdan önce görünür bir uyarı verir. Uyarısız hasar yoktur.

**Vurulma geri bildirimi:** Vurulan düşman 0,05 sn beyaz yanar ve belirgin şekilde geri savrulur (0,12 sn, 15 hız; boss ve Bekçi savrulmaz).

**Yapay zeka (0.17):** Düşmanlar oyuncunun üstüne tek yığın hâlinde koşmaz.
- **Kuşatma:** Yakın dövüşçüler (Koşucu, Bölünen, Bukalemun, Prizma, Kalkanlı, yavrular) geldikleri yönün 40-80° yanındaki bir noktayı hedefler; oyuncunun etrafına farklı yönlerden dağılırlar. 10 birimden uzaktayken doğrudan gelirler.
- **Saldırı sırası:** Yakına gelen düşman oyuncunun 3,5 birim uzağında yan yan dolanır. Aynı anda en fazla 3 düşman saldırıya geçer (1,6 sn oyuncuya dalar); saldıran ölünce ya da geri çekilince sıradaki dalar. Oyuncu bekleyen bir düşmanın 1,6 birim dibine girerse o sıra beklemeden saldırır.
- **Vur-kaç:** Oyuncuya değip hasar veren düşman üstünde sürtünmez, 0,55 sn geri ve yana çekilir, sonra yeniden dolanır.
- **Mermiden kaçma:** Koşucu ve Bukalemun, 3,5 birim içinde üstüne gelen oyuncu mermisini görünce %50 ihtimalle yana atlar (0,22 sn). Bekleme süresi 1,3 sn.
- **Ayrışma:** Düşmanlar birbirinin üstüne yığılmaz, 1,5 birim içindekilerden uzaklaşır.
- **Nişancı:** Oyuncunun gideceği yere nişan alır. Mesafedeyken yan yan kayar, oyuncu yaklaşınca geri çekilir. Arada duvar varsa oyuncuyu görebileceği yere yürür ve o sırada ateş etmez.
- Bekçiler bu kurallara uymaz, doğrudan gelir.

### 8.1 Bekçi (dalga sonu ara boss)

- Her dalganın 5. raundunda, raundun düşmanlarına ek olarak bir Bekçi çıkar; 2. dalgadan itibaren iki Bekçi (her biri %70 can, ikincisi 6 sn sonra, ortada "İKİ BEKÇİ"). Raund, Bekçiler ve diğer düşmanlar ölünce biter.
- **Gezgin Bekçi (0.56):** 3. dalgadan itibaren özel olmayan raundlarda %20 ihtimalle raundun 6. saniyesinde tek bir Bekçi çıkar (%60 can).
- Bekçi, o ana kadar açılmış tiplerden birinin büyük ve elit hâlidir: 2 kat boy, can 300 + dalga başına 300, etrafında kendi renginde parlayan bir halka.
- Tipine göre bir ek saldırısı vardır: Nişancı Bekçisi 5'li yelpaze atar, Patlayan Bekçisi giderken 2,7 sn'de bir mayın bırakır, Atılan Bekçisi üst üste 3 kez atılır.
- **Bekçi numaraları (0.56):** Koşucu Bekçisi 3,5 sn'de bir arkasına yavru Koşucu bırakır (aynı anda en fazla 4). Nişancı Bekçisi 6 sn'de bir durur, gideceğin yerin bir yanından öbürüne 80° tarayan ışın atar (0,7 sn başlangıç çizgisi yanıp söner, 0,9 sn tarar, duvarda durur, tarama başına bir kez 24 hasar). Patlayan Bekçisi ölünce 6 parça saçar, parçalar düştüğü yerde 1 sn yanıp sönüp patlar (1,3 birim). Atılan Bekçisi atılırken duvara çarparsa seker ve atılmaya devam eder (atılma başına 2 sekme).
- **Büyük hareketler (25 Aralık 2026):** Atılan ve Nişancı dışındaki beş Bekçi yaklaşık 4,5 sn yürüdükten sonra büyük hareketini yapar: önce uyarı, sonra hareket, sonunda 2 sn açık kalma. Açık Bekçi durur, başının üstünde üç ışık döner ve iki kat hasar alır. Aynı anda tek Bekçi büyük hareket yapar, ötekiler sırasını bekler.
  - Bombacı: üç bomba atar, düşecekleri yer halkayla görünür, yere inen bomba 1,5 sn sonra patlar (1,7 birim, 18 can). Yerdeki bomba vurulursa Bekçiye geri uçar: canının %5'i kadar hasar ve sersemleme. Yalnız böyle açık verir.
  - Kalkanlı: iki kalkanı döner ve kırılmaz, mermi yuttukça parlar. Hareketinde sana döner, yuttuğu kadar mermiyi (4-11) 120° yelpazeyle saçar, kalkanları parçalanır ve açık kalır.
  - Koşucu: geri çekilir, dört yavrusunu iki yanına dizer, yol çizgileri çıkar, hep birlikte hücum ederler. Aralarında kaçacak boşluk vardır. Hücum bitince açık kalır.
  - Çağıran: halkasından üç yavruyu sırayla fırlatır. Sıradaki yanıp söner, fırlamadan vurulursa o atış boşa gider. Sonra ekranı karlanır, açık kalır.
  - Prizma: sırayla iki hareket yapar. Üçe bölünür, üçü de ışın atar (3 kez); kopyalar soluktur, gerçeği vurulursa kopyalar kırılır ve açık kalır, bulunamazsa açık vermez. Öbür hareketi 3 kollu dönen ışındır, sonunda açık kalır. Açıkken her silah tam hasar verir.
- Ekranın üstünde Bekçi'nin can barı görünür (0.76: dalga yazısının altında aynı genişlikte kutu; solda bekçinin resmi, yanında adı, altında beyaz çerçeveli bar; giden can kısa süre soluk kalır).
- Ölünce kendi renginde 20 orb (o dalganın değerinde) saçar.
- Raund başladıktan 4 sn sonra çıkar, ortada "BEKÇİ" yazar. Düşmanların patlamaları ona vurmaz.

---

## 9. Arena, raundlar ve dalgalar

### 9.1 Arena

- **Boyut:** İç alan 64 x 40 tile, çevresinde 1 tile duvar.
- **Kamera:** Oyuncuyu hafif gecikmeyle takip eder, nişan yönüne en fazla 2,5 birim kayar, arenanın kenarında durur. Ekranda 480 x 270 piksel (30 x 17 tile) görünür (0.29'da 320 x 180'e yaklaşmıştı, 0.31'de geri döndü).
- **Düzenler:** Tura girişte ve her dalga sonunda (çıkış kapısı kapanıp sonraki dalga başlarken) biri rastgele seçilir; dalga sonunda bir öncekinden farklı olur. Bloklar rastgele aynalanır. Düzen değişince oyuncu yeni bir bloğun içinde kalırsa ortaya alınır, dalga yazısının altında düzenin adı yazar. Orta 10 x 8 tile her düzende boştur, oyuncu orada başlar.

| Düzen | Engeller |
|---|---|
| Açık alan | 4-6 küçük blok (2x2), kenarlara yakın |
| Sütunlar | 3x2 ızgarada düzenli 2x2 sütunlar, araları geniş koridor |
| Siperler | 12 blok, 2x2 ile 6x2 arası, dağınık (şu anki düzen) |
| Koridorlar | Arenayı üçe bölen iki uzun yatay duvar, her birinde 3 geçit |
| Halka | Ortayı çevreleyen kırık bir halka (4 parça), dışında birkaç küçük blok |
| Çarpı | Köşelerden ortaya doğru uzanan, basamaklı dört çapraz kol |
| Dört oda | Arena artı şeklinde iki duvarla dört odaya bölünür, her duvar parçasında bir kapı; ortada geniş meydan |
| Adalar | 14 dağınık orta boy blok (3x3 ile 5x3 arası) |
| Kum saati | Sol ve sağ kenardan ortaya uzanan kalın dilimler: arena ortada daralır, geçiş üstten ve alttan; köşelerde 4 küçük blok |
| Kale | Ortada dört kapılı kare sur, köşelerde 4 kule |

- **Şekilli düzenler (0.59, yapılacak):** Arena yine 64 x 40, ama bazı yerleri **çukur** olur: yürünemeyen ve mermi de geçmeyen karanlık alan (0.67: duvar gibi; önce mermi geçiyordu) (daralan arenadaki boşluk gibi görünür, kenarında dalga renginde düz neon çizgi). Oyuncu ve düşmanlar giremez, etrafından dolaşır; mermiyi ve ışınları durdurur. Düşmanlar her zaman çukur dışında çıkar. Şekiller hep köşeli kalır (daire ve çapraz yok, kullanıcı kararı). İlk set 5 düzen, mevcut 10'a eklenir (toplam 15):
  - **Artı:** ortada kare meydan, dört kol; kollar çıkmaz sokak gibi.
  - **Çerçeve:** ortası büyük bir kare çukur, etrafında geniş yol; çukurun karşısına mermi geçmez (0.67).
  - **Halter:** iki kare oda, aralarında tek kalın koridor.
  - **Köprüler:** arena ortadan bir çukurla ikiye ayrılır, 3 dar köprü bağlar.
  - **Göller:** normal dikdörtgen, içinde 2-3 köşeli çukur.
  - Sonra eklenebilir: L, T, U.
- **Harita parçaları (0.60, yapılacak):** Bazı düzenlere kalıcı oyun parçaları eklenir (her haritada değil). Hepsi köşeli, neon, koddan çizilir. Daha cezalandırıcı olanlar (kayan bloklar, elektrikli zemin) ileriki dalgalarda gelir; dağılım ve sayılar yapılırken belirlenecek.
  - **Kayan bloklar:** bazı bloklar birkaç saniyede bir yanıp söner, sonra 2-3 karo kayar; koridorlar açılıp kapanır.
  - **Neon kapılar:** koridorlarda belli aralıkla açılıp kapanan ışık bariyeri, kapanmadan önce yanıp söner.
  - **Renk bariyeri:** dalganın renginde ışık duvarı; o renkteki mermiler ve düşmanlar geçer, diğerleri geçemez.
  - **Hız şeritleri:** yerde ok işaretli şeritler, üstündeki herkesi o yöne iter.
  - **Elektrikli zemin:** bazı karolar sırayla önce yanıp söner, sonra kısa süre hasar verir.
  - Işınlanma kapıları istenmedi.
- **Sıra:** Düzenler karışık bir sırayla gelir: 10'unun hepsi gelmeden aynısı tekrar gelmez (sıra, oyun açık kaldıkça turlar arasında da sürer). Yeni sıranın ilki bir öncekinin aynısı olmaz. Bloklar her seferinde rastgele aynalanır (10 düzen x 4 = 40 görünüm).
- **Duvar rengi:** Duvarlar her dalgada dört renkten birine bürünür, renkler de aynı şekilde karışık sırayla gelir (4'ü bitmeden tekrar yok). Neon görünüm: duvar rengi düşman renginin daha doygun ve parlak hâlidir. Gövde bu rengin %75'ine bürünür; iç blokların üstünde soluk renkli ışıksız bir dolgu, bütün duvarların (çevre duvarlar dahil) kenarında ışıksız parlak bir çekirdek çizgi ve onun etrafında geniş soluk bir hale vardır, karanlıkta da seçilir. Renk değişirken çizgiler 0,7 sn kalınlaşıp beyaza yakın parlar, hale ve dolgu güçlenir, gövde parlak yanıp yavaşça yeni rengine oturur. Renk şimdilik sadece görüntüdür, oynanışa etkisi yoktur.

### 9.2 Raundlar ve dalgalar

- **Raund:** Raundun düşman sayısı bellidir, hepsi ölünce raund biter.
- **Dalga:** 5 raund bir dalgadır (raund 1-5: 1. dalga, 6-10: 2. dalga...). Öğreticili ilk turun 1. dalgası 3 raunddur.
- **Orb'un yerde kalması (24 Aralık 2026):** 1. dalgada 20 sn, 2. dalgada 14 sn, sonra 8 sn. Son 2 sn yanıp söner.
- **Raund arası:** 3 sn. Ara başlayınca yerdeki bütün orb'lar oyuncuya çekilir. (Kalkan burada değil, dalga sonunda yenilenir.)
- **Düşman sayısı:** Raund r'de 10 + 3 x (r - 1) düşman (0.28: ilk dalgalar daha zor).
- **Çıkma aralığı:** Raund 1'de 0,9 sn. Her raundda %8 kısalır, en az 0,25 sn. Aynı anda en fazla 40 düşman.
- **Güçlenme:** 2. dalgadan itibaren (6. raund) her raundda düşmanların canı %6 (0.45; önce %10), hızı %2 artar.
- **Tip karışımı:** Bir tip ilk raundunda düşmanların %15'i kadar çıkar. Koşucu her zaman en az %25. Kalanı açık tipler arasında ağırlıklı (0.43): her raund 2-3 tipi öne çıkarır (3 kat sık), açık tip çoksa 1-2 tipi hiç getirmez. Art arda iki raund aynı öne çıkan tipleri seçmez.
- **Güçlü türler (0.44):** 3. dalgadan itibaren düşmanların %5'i güçlü türüyle çıkar, her dalga +%5, en fazla %30. Bekçi ve yavrular güçlü olmaz. Güçlü tür ince beyaz bir halkayla tanınır, 1,6 kat canı ve 2 kat orbu, tipine göre fazladan bir özelliği vardır (liste: 0.44 notu).
- **Özel raundlar (0.43):** 2. dalgadan itibaren her dalganın 2-4. raundlarından 1-2'si özel raund olur (dalga içinde aynı tür tekrar etmez). Raund başında ortada sadece adı yazar. Düşmanlar 1,5 kat orb düşürür. Bekçi baskını: 3/4/5 Bekçi (2./3./4.+ dalga), canları tek Bekçi'nin %35'i, her biri 8 orb ve tek paket (can ya da kalkan), normal düşman sayısı %35. Daralan arena (0.47): arenanın neon çevre duvarı yerinde 1,5 sn beyaz yanıp söner, sonra dalganın renginde 4 sn'de içeri kayar, alan ~%60'a iner (her kenar %77,5). Duvarın ötesi karanlık boşluk. Duvar zararsız ama katı: oyuncuyu ve düşmanları içeri süpürür, kimse dışarı çıkamaz. Yeni düşmanlar duvarın içinde çıkar, raund bitince duvar 1 sn'de açılır. Açık alan: iç bloklar kalkar, oyuncu ortaya alınır, düşmanlar her yönden ve %30 daha sık çıkar, raund bitince dalganın düzeni geri gelir. Tip istilası: düşmanların %80'i açık tiplerden biri, adı tipe göre ("Nişancı istilası"). **Elektrik kesintisi (0.57):** ekran 0,6 sn'de kararır, oyuncunun çevresinde ~4,5 birimlik yumuşak kenarlı aydınlık kalır; düşmanlar karanlıkta kendi renklerinde iki küçük parlayan göz olarak görünür, mermiler ve oyuncu karanlığın üstündedir. **Tek renk (0.57):** raundun bütün düşmanları tek bir renkte (adı: "TEK RENK: MAVİ"). **Kuşatma (0.57):** düşmanlar tek tek değil, 3 büyük grup hâlinde gelir: her grup ekranın hemen dışında oyuncuyu çevreleyen bir halkada aynı anda çıkar; grup neredeyse bitince (3 ya da daha az düşman) ya da 14 sn sonra sıradaki gelir. **Bomba yağmuru (0.57):** normal düşmanlara ek olarak ~1,1 sn'de bir bomba düşer: yerde gölgesi 1,2 sn büyür, halkası hızlanarak yanıp söner, sonra 1,4 birimlik alanda patlar (18 hasar). Bombaların üçte biri oyuncunun gideceği yere, kalanı 3-6 birim çevresine. Arcade'de de aynı.
- **Dalga kuralı (0.58):** 3. dalgadan itibaren her dalga %35 ihtimalle bir kural alır; art arda iki dalga aynı kuralı almaz. **Ekranda hiçbir yerde yazmaz** (kullanıcı kararı). Hızlı dalga: düşmanlar %20 hızlı, orb +%25. Elit dalga: güçlü tür oranı 2 katı. Kalabalık dalga: düşman sayısı +%30, canları -%20. Arcade'de de aynı.
- **Renk dağılımı:** Eşittir (her renk %25).

### 9.4 İçerik dağılımı ve tanıtım sırası (0.61)

Amaç: her dalga farklı hissettirsin ama hiçbir şey üst üste yığılmasın ("çorba olmasın"). Kurallar:

- **Bir dalgada en fazla bir "baharat" katmanı ağır olur.** Bir dalga şunlardan oluşur: düzen (+ varsa parçası), 1-2 özel raund, belki gizli dalga kuralı, Bekçiler. Ağır parçalı (kayan blok, elektrikli zemin) bir düzende dalga kuralı gelmez ve sadece 1 özel raund olur.
- **Yeni şeyler dalgalara yayılarak tanıtılır**, oyuncu her dalgada en fazla 1-2 yeni şey öğrenir:

| Dalga | İlk kez gelenler |
|---|---|
| 1 | Sade: eski 10 düzen, özel raund yok, 1 Bekçi |
| 2 | Özel raundlar (eski 4: Bekçi baskını, daralan arena, açık alan, tip istilası), dalga sonunda 2 Bekçi |
| 3 | Şekilli düzenler, hafif harita parçaları (renk bariyeri, neon kapı, hız şeridi), yeni özel raundlar (elektrik kesintisi, tek renk, kuşatma, bomba yağmuru), gezgin Bekçi, gizli dalga kuralları |
| 4+ | Ağır harita parçaları (kayan blok, elektrikli zemin), ara boss |

- **Parçalar düzene sabit bağlıdır** (rastgele dağılmaz): bir düzen hep aynı parçayla gelir, böylece düzenin kimliği olur. Parçanın dalgası gelmediyse düzen sade oynanır; aynı düzen ileride parçasıyla döner.

| Düzen | Parça | En erken dalga |
|---|---|---|
| Koridorlar | Neon kapılar (3 geçitte) | 3 |
| Kale | Neon kapılar (4 sur kapısında) | 3 |
| Dört oda | Renk bariyeri (oda kapılarında) | 3 |
| Halter | Renk bariyeri (koridorda) | 3 |
| Açık alan | Hız şeritleri | 3 |
| Çerçeve | Hız şeritleri (yol boyunca, tur attırır) | 3 |
| Sütunlar | Kayan bloklar (sütunlar kayar) | 4 |
| Siperler | Kayan bloklar | 4 |
| Göller | Elektrikli zemin (göl kenarlarında) | 4 |
| Artı, Köprüler, Halka, Çarpı, Adalar, Kum saati | Yok (şekli yeter) | - |

- **Çakışma yasakları:** Daralan arena ve açık alan özel raundu şekilli düzenlerde gelmez (dikdörtgene göre yazıldılar). Elektrik kesintisi elektrikli zeminli düzende gelmez (uyarı görünmez). Kuşatma ve bomba yağmuru ağır parçalı düzende gelmez.
- **Ara boss:** 4. dalgadan itibaren; Bekçi baskınında %50, dalga sonunda %25 ihtimalle bir Bekçinin yerine. Bir dalgada en fazla bir tane.
- **Yeni Bekçi numaraları (öneri, 5c-2'de kesinleşir):** Kalkanlı Bekçisi kalkanını yavaşça döndürür (açık yönü sürekli değişir). Çağıran Bekçisi yavrularını halka hâlinde çağırır ve yavrular ona kalkan olur. Prizma Bekçisi yavaş dönen 3 kollu ışın atar.

### 9.3 Orb değeri

Daha uzun kalanın daha çok kazanması için düşen orb'ların değeri dalgalarla büyür. Ekranda aynı sayıda orb uçar, ama orb'lar büyür ve parlar.

| Dalga | Orb | Değer | Görünüş |
|---|---|---|---|
| 1 | Küçük | 1 | 8x8, sade |
| 2 | Orta | 2 | 10x10, hafif parıltı |
| 3 | Büyük | 5 | 12x12, parlak, ince halka |
| 4 ve sonrası | Dev | 12 | 14x14, çok parlak, dönen halka |

- **Dalga bonusu:** Dalga bitince her renkten 10 x o dalganın orb değeri kadar orb doğrudan ele eklenir (1. dalga her renkten 10, 2. dalga 20, 3. dalga 50). Değerler 0.28'de yarıya indi: bir oyunda binlerce orb birikmesin.
- HUD ve kartlardaki sayılar orb adedini değil toplam değeri gösterir.

### 9.6 Doğma kuralları

- Düşmanlar ekranın 4-6 birim dışında, arenanın içinde çıkar; oyuncu ortaya çıktıklarını görmez. Oyuncuya en az 6 birim uzak, engelin içinde değil.
- **Yönler ve paketler (0.17):** Raundun düşmanları 2-3 yönden gelir (yönler 6-9 sn'de bir değişir, çıkışların %85'i bu yönlerden). Tek tek değil 2-3'lük paketler hâlinde, birbirinden 1,3-2,5 birim uzakta çıkarlar; paketler arasındaki süre paket kadar uzar, toplam çıkış hızı aynıdır.
- Ekranın dışında yer yoksa 7-12 birim uzakta, yerde 1 sn kendi renginde bir yarık açılır, düşman 0,4 sn'de belirerek çıkar (bu sürede hareket etmez, vurulmaz, çarpmaz).
- Ekran dışındaki düşmanlar için ekran kenarında düşmanın renginde küçük bir ok görünür (en yakın 12 düşman).

### 9.5 Dalga sonu ve çıkış kapısı

- Dalga bitince (5., 10., 15. ... raund) ekranın ortasında büyük "1. DALGA TAMAM" yazısı belirir, altında dalga bonusu sayılır.
- Ara 3 sn yerine 12 sn sürer ve oyuncudan 6-10 birim uzakta, engelsiz bir yerde çıkış kapısı açılır. Ekran dışındaysa mor bir okla gösterilir.
- Ekranın üstünde "ÇIKIŞ AÇIK" ve kalan saniye yazar. Son 3 saniyede kapı yanıp söner.
- Oyuncu kapının üstüne gelince içine çekilir, tur biter, elindeki bütün orb'lar cüzdana gider.
- Süre dolunca kapı kapanır, ekranda "2. DALGA" yazar ve sonraki raund başlar.

---

## 10. Orb'lar, cüzdan ve tüpler

### 10.1 Renk serisi (0.48, 0.49'da renk başına, 0.50 ayarı, 0.51 görünüş)

Kalabalık sürüde silah seçmeye zorlamadan öldürmeyi ödüllendirir; full set oyuncuya da temiz oynama hedefi verir.

- **Sayma:** Her rengin ayrı serisi var. Hangi silahla olursa olsun öldürülen düşman kendi renginin serisini 1 artırır; güçlü tür 2 kat, kendi rengindeki renkli silahla öldürmek 2 kat sayar (ikisi birlikte 4).
- **Basamaklar:** Bir rengin serisi 8 → x1,25, 20 → x1,5, 40 → x2. Çarpan yalnız o rengin düşmanlarının düşürdüğü orb'lara uygulanır, özel raund (x1,5) ve güçlü tür (x2) çarpanlarıyla çarpılır.
- **Bozulma:** Canından hasar alınca dört seri birden sıfırlanır; kalkanın emdiği vuruş seriyi bozmaz. Sönme ortak: herhangi bir öldürme hepsini canlı tutar; 5 sn hiç öldürme olmazsa hepsi bir basamak düşer (sayı o basamağın eşiğine iner, basamağı olmayan sıfırlanır). Ekranda düşman yokken (dalga arası, düşmanlar yoldayken) sayaç bekler.
- **Görünüş:** Eski kombonun yerinde, üst ortada tek yazı: "x4 KOMBO". Yazı son öldürülen düşmanın renginde, sayı o rengin serisi (2'den itibaren görünür). Her öldürmede kısa büyür; basamak atlanınca daha büyük büyüyüp beyaza parlar ve o rengin orb sayacı bir an parlar. Son öldürmeden 2,5 sn sonra yazı söner ama seri sürer. Basamak atlayınca yazı kısa parlar, hasarla sıfırlanınca hepsi titreyip söner. Başka yazı ya da sayı yok.
- **Nerede:** Normal tur. Arcade'de seri sayılır ve kombo yazısı çıkar, ama orb düşmediği için çarpan yok. Boss'ta renk serisi yok; onun yerine boss'a vuruş kombosu var: boss'a isabet komboyu 1 artırır ama en fazla 0,25 sn'de bir (Alev gibi seri vuran silahlar sayıyı uçurmasın), 1,5 sn vurulmazsa ya da hasar alınca sıfırlanır. Yazı aynı yerde, boss'un o anki renginde; 25, 50 ve 100'de büyüyüp beyaza parlar. Sadece görsel. Seri tur içinde kalır, kaydedilmez.


- **Orb:** Ölen düşman kendi renginde orb düşürür (değeri 9.3'te). Orb'lar çekim yarıçapına girince oyuncuya uçar. HUD eldeki değeri renk renk gösterir, renkli silahla ateş etmek bunu azaltır.
- **Tur sonu:** Kapıdan çıkınca eldeki orb'ların hepsi, ölünce her renkte %30'u (yukarı yuvarlanır) cüzdana gider. Tüpe otomatik bir şey akmaz.
- **Cüzdan:** Harcanabilir orb. Yeni oyun her renkten 50 orb ile başlar (24 Aralık 2026). Standlardaki satın almalar buradan ödenir.
- **Tüpe yükleme:** Odada bir tüpün önünde E basılı tutulunca cüzdandan o tüpe orb akar. Akış hızlanır (ilk saniye saniyede 10, sonra artarak saniyede 200'e kadar). Tüpe sadece kendi rengindeki orb girer. Tüpe giren orb geri çıkmaz. Hedef 1500'dür, dolunca akış durur.
- **Dolan tüp** parlar ve boss kapısının üstündeki 4 ışıktan kendi rengindekini yakar. Dört ışık da yanınca kapı açılır.
- **Tur sonucu (karar, 24 Aralık 2026):** Eve dönünce kamera TV'ye yaklaşır. Ekranda dört renkli kaset, turun orb'larıyla dolar, altlarında sayıları yazar. Kaçınca "KAÇTIN"; ölünce kasetler dolu gelir, görüntü bozulur, karıncalanma çoğunu yer, %30'u kalır ve "SİNYAL KOPTU" yazar; renk boss'u yenilince "BOSS YENİLDİ". E, boşluk ya da Enter hızlıca geçer. Sonra kalan orb'lar TV'den cüzdana uçar. Dalga sayısı yazmaz.
- **Denge hedefi:** İyi bir tur (3. dalganın sonunda kaçmak) renk başına yaklaşık 1000-1300 orb getirir. Dört tüpün dolması harcamalarla birlikte boss kapısını yaklaşık 45-60 dakikada açsın. Sayı oynanış testine göre ayarlanır.

---

## 11. Boss'lar ve arcade

Dört renk boss'u ve final boss Çekirdek vardır (0.20). Sayılar taslaktır, oynanış testinden sonra ayarlanır.

### 11.1 Boss kapısı ve arena

- Boss kapısı odanın arka (alt) duvarının ortasındadır. Üstünde 4 renk ışığı vardır. **Bir tüp dolunca o rengin boss'u açılır** (ışığı yanıp söner); boss yenilince o tüp **mühürlenir** (ışığı sabit yanar, tüp nabız atmak yerine sabit ve parlak yanar). Açık boss varsa kapı açıktır: ipucu girilecek boss'un adını kendi renginde yazar ("E: GÖZCÜ"), birden fazla açık boss varsa "Q: değiştir" ile seçilir. Boss'ların sırasını oyuncu seçer. **Dört tüp de mühürlenince Çekirdek açılır.** Tüp dolduktan sonra o boss'a **istenince tekrar girilir** (mühürlü olsa da, 0.21); Çekirdek de açıldıktan sonra hep açıktır. **Oyun bitince (Çekirdek yenilince) beş boss da her zaman açıktır** (0.23). Kapı ilk olarak henüz yenilmemiş bir renk boss'unu seçer, yoksa Çekirdek'i; Q sırayla renkleri ve Çekirdek'i dolaşır.
- **Boss arenası:** 36 x 22 tile (kaçacak yer olsun diye ekrandan biraz büyük), kamera oyuncuyu takip eder. İçeride engel yoktur (0.28: sütunlar boss'un hareketini bozuyordu). Duvarlar normal arenadaki gibi neondur ve **boss'un renginde yanar**; Çekirdek her renge geçtiğinde o renge dönüp kısa bir an parlar.
- **Boss odaları (0.77):** Her boss'un kendi oyunundan bir mekânı vardır; zemin sönük kalır ki mermiler okunsun. Dev: dövüş ringi (ipli duvar, ortada VS). Vezir: kale surlu satranç salonu (kareler hamle kareleriyle aynı yerde). Yarışçı: lastik bariyerli pist (orta şerit, tur attığı ovalle aynı yerde). Mantar: yosunlu taş bahçe. Çekirdek: konsolun anakartı, dört köşede tüp yuvası.
- Boss'a tura götürülen silahlarla girilir. **Boss savaşında renkli silahların mermisi sınırsızdır** (güç tüplerden gelir). Orb düşmez.

### 11.2 Final boss (Çekirdek / The Core; adı savaşa girince görünür)

- **Yeni savaş (karar, 25 Aralık 2026; paket 17). Hepsi oyunda, kullanıcı deneyecek:** Çekirdek bir konsol ve oyuncuya kendi kasetlerini oynatır. Renk değişince oda o boss'un odasına dönüşür. Taslak: `docs/mockups/5d/cekirdek/`.
  - **Kırmızı (neşeli sunucu yüzü, ring):** Yerinde durur, iki dev eliyle dövüşür: yumruk, tokat, alkış (iki el ortada birleşir). Son yumruk yere saplanır, çıkana kadar (2,4 sn) açık kalır. Yarı canda bir yumruk fazla, iki tokat peş peşe.
  - **Mavi (kibar yüz, satranç salonu):** Sıralı oyun: kaleler satır ve sütunu süpürür, atlar L çizer, tahta şerit şerit yanar (güvenli şerit kayar); hamlesi bitince sıra oyuncuya geçer, 2,6 sn açık kalır. Yarı canda kaleler çoğalır, atlara kale eşlik eder.
  - **Sarı (telaşlı yüz, pist):** Zemin aşağı akar ve oyuncuyu taşır, alt kenar yakar. Trafik (sekiz şeridin beşi yanar, arabalar iner), sekerek akan lastikler, sonunda üstüne dalış; dibe varınca motoru boğulur, yol durur, 2,6 sn açık kalır. Yarı canda yol hızlanır, trafik artar.
  - **Yeşil (zorlama gülümseme, yarıda düşer; mantar bahçesi):** Asit yükselir, yalnız sekiz ada güvenlidir. Oyuncunun üstüne zıplar, indiği ada batar (kaçacak komşu ada hep kalır), boşa inerse 1,3 sn sersemler. Beş zıplamadan sonra asit çekilir, 2,8 sn açık kalır; ardından asit havuzu ve mermi tükürür.
  - **Geri sarma:** Yeşil bitince görüntü kaset gibi geri sarar, bar dolar, ilk oda döner, yeniden "Hoş geldin!" der. Oyuncunun topladığı dört parça etrafında döner, sırayla tüplerine saplanıp kaseti durdurur; her biri barda bir tüpü boşaltır. Sahne yaklaşık 13 sn sürer, oyuncu bu sırada hasar almaz.
  - **Kendi yüzü (beşinci aşama):** Renksiz ve kırık. Bütün silahlar vurur. Kısa bir karıncalanmayla kanal değiştirir gibi dört oyunun odasına geçip kısa hareketler yapar (yumruk ve alkış, kaleler ve şeritler, trafik, zıplama). Her iki hareketten sonra (yarı canda üç) kendi odasında 2,2 sn açık kalır. Canı %12'nin altına inince saldırmayı bırakır ve sözünü söyler; o sırada hasar almaz, sonra bekler. Son atışı oyuncu yapar, tek isabet yeter.
  - **Mavi ve yeşilin ikinci turu (karar, 25 Aralık 2026):** İkisi çok kolay geçiliyordu.
    - Mavi: tahtanın kareleri çatlayıp düşer (atılma üstünden geçer, bir süre sonra geri gelir); piyonlar satır satır yürür, sona varan Vezir olur; sıra oyuncuya geçince boss kendiliğinden açılmaz, tahtada kaçan şah vurulursa 3,6 sn açılır, kaçırılırsa yalnız 1,2 sn.
    - Yeşil: adalar yavaşça akar ve oyuncuyu taşır; çatlak adaya indirilen boss düşer ve 4 sn açık kalır; vurulmayan mantar şişip patlar.
  - **Süre (karar, 25 Aralık 2026):** Aşama başına 7500 can (eskiden 5000). Açık değilken hasar yarıdır. Saniyede alabileceği hasar da sınırlıdır (kapalı 130, açık 250; fazlası beşte bire iner), böylece güçlü silah aşamayı birkaç saniyede bitirmez. Hedef renk başına yaklaşık 45 sn. Ölünce bulunulan renkten devam edilir. Son aşamada barda dört tüp boş durur, ortadaki yüz çatladıkça canının azaldığı görülür.
- Boss bir duvardır: gelişmemiş silahla ağır hasarı oyuncuyu öldürür, geçmek için önce arenada orb kasıp silahları ve canı geliştirmek gerekir.
- **Hasar:** Her aşamada o rengin silahı (1,5 kat) ve **temel silah (Tek Atış, tam hasar)** vurur; diğer renkli silahlar engellenir. Turda o renkte silah yoksa savaş kilitlenmesin diye diğer her şey %50 vurur. Aşama başındaki yazı bunu söyler ("Sadece KIRMIZI silah vurur"). Boss mermisi 24 can, teması ve mayını 36, ışını 40.
- **Aşama değişimi:** 1,5 sn beyaz parlar ve dokunulmaz olur, sonra yeni rengine geçer. Ekranın ortasında aşamanın rengi yazar.
- Üstte boss'un can barı, aşama renklerine bölünmüş. İlk aşama (kırmızı) en soldadır: bar bütün olarak soldan sağa azalır.
- **Boss barları ve balonları (karar, 25 Aralık 2026):** Her boss'un barı kendi oyunundan gelir ve kendi rengindedir (HUD'da renk olmaz kuralının tek istisnası): Dev dikenli dövüş barı, Vezir piyonları tek tek giden satranç suru, Yarışçı damalı bayraklı devir göstergesi, Mantar yavruları solan sap, Çekirdek ortada kendisi ve dört tüp. Yeni giden can kısa süre beyaz kalır. Çekirdek'in tüpleri soldan sağa boşalır: önce kırmızı, sonra mavi, sarı, yeşil. Bar üst şeridin içinde ve ortadadır, boss'un adı yanında yazmaz (açılışta ortada yazar); kamera savaşta boss'a doğru biraz kayar, arena barın altında başlar. Balonları da kendi biçimindedir. Taslak: `docs/mockups/5d/bar/`.
- **Yenilince:** Beyaz bir patlama, son sahne (12.0), ardından odaya dönüş. Arcade masası açılır.
- **Yenilirse (0.26):** Ortada küçük bir panel (0.39'dan beri monitör kasalı) çıkar: "Tekrar dene" (aynı boss baştan, Çekirdek ulaşılan renkten başlar) ve "Odaya dön (3)". 3 sn içinde seçilmezse odaya dönülür (geri sayım düğmede yazar). Tüpler dolu ve kapı açık kalır. Renk boss'larında da aynıdır.
- Boss'u yenmek kalıcı bir güç vermez.

### 11.4 Renk boss'ları (0.20)

- Her renk boss'u tek aşamalıdır, 48x48 kendi çizimi vardır, 9000 can. Bütün savaş boyunca kendi rengindedir; can barı tek parça ve üstünde boss'un adı yazar. Açılışta ortada adı ve kuralı yazar ("KIRMIZI silah ve Tek Atış vurur").
- **Silahlar (0.24):** Renk boss'una tura götürme seçimiyle değil, **temel silah ve o rengin açık bütün silahlarıyla** girilir (en fazla 4). Tuşları sırayla 1 (temel silah), 2, 3, 4, 5.
- **Hasar:** Kendi rengindeki silah (1,5 kat) ve temel silah vurur. O renkte açık silah yoksa sadece Tek Atış'la savaşılır (açılış yazısı bunu söyler).
- **Yarı can (karar, 25 Aralık 2026):** Boss yalnızca hızlanmaz, savaşın kuralı değişir. Sürdüğü saldırıyı bitirir, 1,3 sn durup parlar, yeni kural ondan sonra başlar. Eski öfkenin fazladan mermileri ve hızlanması kalktı.
- **Açık kalma:** Bekçilerdeki gibi (8.1): boss durur, başında üç ışık döner, iki kat hasar alır.
- **Yenilince:** Patlama, o rengin tüpü mühürlenir (zaten mühürlüyse bir şey değişmez), odaya dönülür. **Yenilirse:** odaya dönülür, boss açık kalır.
- **Renk boss'ları yenilendi (0.55):** Her boss eski bir oyunun virüsle bozulmuş karakteri, kendi sınıfında 3 saldırı ve kendine özgü öfke. Saldırılar sırayla ya da duruma göre seçilir, aynısı üst üste gelmez. Ayrıntılar: `docs/arsiv/superpowers/specs/2026-12-16-boss-yenileme-design.md`.
- **Dev (kırmızı, dövüş oyunu devi):** Yakındaysan (4,5 birim) kombo, uzaktaysan sırayla hücum, fırlayan yumruk, yere vurma, sekme.
  - **Hücum:** uyarı çizgisiyle gideceğin yere duvara kadar koşar (3 kez), çarptığı yerden şok dalgası; son hücumda duvara çarparsa 1,2 sn açık kalır. **Yere vurma:** gideceğin yere zıplar, iner, 20'li halka. **Kombo:** 3 yumruk, her biri önce koni şeklinde yanıp söner.
  - **Fırlayan yumruk:** Yolu geniş şeritle gösterilir, yumruk 12 birim uçar, uçta titreyip geri döner (gidişte de dönüşte de vurur). Eli dönene kadar Dev açıktır.
  - **İpten sekme:** Gideceği bütün yol 1,2 sn yerde sırayla yanar, sonra iplerden üç kez sekerek geçer; bitince 1 sn açık kalır.
  - **Yarı can, büyük kombo:** 2 hücum, yere vurma, 3 yumruk, hücum, yere vurma durmadan peş peşe; sonunda 2,8 sn soluksuz (açık) kalır. Araya tek bir normal saldırı girer.
- **Vezir (mavi, bozuk satranç oyunu):** Savaşta zemin sönük bir satranç tahtasıdır (2x2 birim kareler). Her saldırıdan önce **hamle** yapar: seni gören, 6-12 birim uzaktaki kareye ışınlanır (gideceği kare yanıp söner). Sonra sırayla:
  - **Çizgi ateşi:** düz ve çapraz 8 yönde çizgiler yanıp söner, sonra ışın olur. **Nişan:** izleyen nişan ve kalın ışın.
  - **Kareler:** Tahtanın bir rengi 1,15 sn koyulaşıp patlar, ardından öbürü; dört vuruş. Yarım tahta birden yandığı için sert beyaz parlama yoktur.
  - **At hamlesi:** L çizerek sana doğru üç kez sıçrar; yolu ve ineceği artı biçimli beş kare önceden yanar. Sonunda 1,8 sn açık kalır.
  - **Yarı can, terfi:** Senden uzak kenardan üç piyon karşı kenara yürür (~11 sn), varacakları kare hafifçe yanar. Varan piyon canı dolu bir kaleye döner: yerinden kıpırdamaz, 3 sn'de bir dört düz yöne uyarılı ışın atar, vurulana kadar kalır. Üçü de gidince 7 sn sonra yeni sıra çıkar.
- **Yarışçı (sarı, yarış oyunu arabası):** Hep sürer, yönü yumuşak döner. Sırayla hücum, tur, lastikler, hücum, şeritler, drift, tur, daralan pist; yakındaysan (4 birim) drift öne geçer.
  - **Tur:** ovalde döner, arkasında 4 sn kalan elektrik izi. **Hücum:** hizana gelip iki çizgiyle gösterdiği koridoru geçer, duvarda 1,3 sn açık kalır. **Drift:** yerinde 540° döner, iki yanından mermi savurur. **Daralan pist:** elektrikli duvarlar içeri kayar.
  - **Şeritler:** Pist dört şeride bölünür, üçü 1,3 sn yanar ve arabalar geçer (biri kendisi). Boş şerit hep oyuncunun yanındakidir. Üç dalga; sonunda 2 sn açık kalır.
  - **Lastikler:** Üç lastik fırlatır, duvardan beş kez sekerler; o sırada öbür saldırısına geçer.
  - **Yarı can, hayalet tur:** Sürdüğü yolu 2,2 sn geriden, aynen tekrar süren yarı saydam hayaleti çıkar, dokunursa vurur. Hayalet dururken söner ve vurmaz; şeritler sırasında yoktur (boş şeridi kapatmasın).
- **Mantar (yeşil, platform oyunu canavarı):** Sırayla zıplama, spor topları, oyuklar, sarmaşık, şapka.
  - **Zıplama:** havadayken vurulamaz, gölgesi seni izler, son 0,5 sn kilitlenir; iner, 4 asit havuzu ve yavaş halka bırakır. **Spor topları:** 7 top çevrene süzülür, patlayıp küçük havuz bırakır. **Sarmaşık duvarı:** üç şerit, 5 sn kalır.
  - **Oyuklar:** Yere girer, çevrende üç oyuk açılır, biri titrer; oradan başını uzatır (0,75 sn). O sırada vurursan 2 sn açık kalır, vurmazsan fırlar (yakındaysan 40 hasar, 12'li halka). İki kez.
  - **Şapka:** Şapkasını atar; şapka ineceği yeri göstererek beş kez peşinden zıplar, sonra döner. Şapkasızken açıktır.
  - **Yarı can, asit yükselir:** 3 sn uyarıda beş ada belirir (ilki yakınında, ötekiler atılarak geçilecek uzaklıkta), sonra yeri 10 sn asit kaplar; ada dışında yarım saniyede bir 12 hasar. Çekilir, 7 sn sonra adalar başka yerde çıkar. Asit varken oyuk ve sarmaşık yok, spor topu 3'e iner.
- **Çizimler:** Yeni boss çizimleri Antigravity'den gelecek; gelene kadar eski çizimler kullanılır.
- **Yenilişleri (karar, 26 Aralık 2026):** Her renk boss'u son sözünden sonra kendi oyununa göre yıkılır ve ev açılana kadar yerde kalır: Dev devrilir, kemeri düşer; Vezir çatlayıp satranç taşı gibi yatar, tacı önüne yuvarlanır; Yarışçı'nın tekeri kopar, aradığı bitiş çizgisinde durur; Mantar ezilir, üstünden küçük bir mantar çıkar. Vezir'in piyonu da devrilir. Çekirdek'in sonu ayrıdır (11.2, 12.0). Çizim: `boss_yenilme.py`.

### 11.5 Boss hareketi (0.22)

- Bütün boss'lar (Çekirdek dahil) engelin etrafından dolaşır: önlerini gövde genişliğinde yoklar, kapalıysa 30'ar derece yana döner; yine de ilerleyemezlerse yarım saniye yana kaçarlar.
- Seni göremiyorlarsa (sütun arkası) sütunun etrafından yaklaşırlar. Renk boss'ları her turda duruma (mesafe, görüş, dron sayısı) bakıp saldırı seçer, aynı saldırıyı üst üste yapmaz.

### 11.3 Arcade modu

- Salondaki arcade makinesi final boss yenilene kadar kilitlidir: çevresine birkaç kat zincir dolanır, iki asma kilit asılıdır, ekranı ve tabelası sönüktür. E'ye basınca sarsılır. Boss yenildikten sonra çocuk ilk yaklaştığında zincir yere düşer, ekran yanar, zincirle kilit birkaç saniye sonra kaybolur.
- **TV'den giriş:** Kaset seçiminin altında küçük bir arcade makinesi durur; S ile inilir, W ile kasetlere dönülür. Bu makine de bitmiş kasetlerdeki arcade kanalı da final boss'a kadar zincirlidir.
- **Son boss'la yeniden savaş (karar, 25 Aralık 2026):** Oyun bitince TV'de arcade makinesinin sağına ikinci makine gelir, camında Çekirdek'in yüzü vardır (S ile inilir, D ile geçilir). Buradan ya da dış kapıdan yeniden savaşılınca bitiş sahnesi bir daha oynamaz, doğruca eve dönülür.
- E ile girilir. Silah standındaki tura götürme seçimiyle normal arenaya girilir: rastgele düzen, raundlar, dalgalar, Bekçi.
- Renkli silahların mermisi sınırsızdır. Orb düşmez, cüzdana bir şey gitmez, dalga bonusu ve çıkış kapısı yoktur. Dalga bitince 4 sn ara, sonra yeni harita ve sonraki dalga. HUD'da orb sayaçlarının yerinde "ARCADE · En iyi: ..." yazar.
- Standlardan alınan bütün yükseltmeler arcade'de de geçerlidir.
- Tur ölünce ya da duraklatma menüsünden "Odaya dön" ile biter. Odaya dönünce ortada ulaşılan raund yazar. Normal modun en iyi rekoru arcade'den etkilenmez.
- **Arcade rekoru:** Ulaşılan en yüksek raund kayda yazılır ama şimdilik hiçbir yerde gösterilmez (rekor ve istatistiklerin yeri henüz belli değil). Masanın ipucu sadece "E: Arcade".

---

## 12.0 Ev ve renk odaları (0.62, karar; 5d'de yapılacak, aşağıdaki eski oda tasarımının yerine geçer)

- **Ev (0.78):** Çocuğun **kendi evinin** kopyası (17 Aralık'taki "öbür çocuğun evi" fikrinin yerine geçer). Kat planı (23 Aralık 2026): üstte çocuğun odası (TV), banyo (mavi), anne baba odası (kırmızı) ve antre (dış kapı); ortada koridor; altta çamaşırlık (yeşil), salon, mutfak (sarı). Çizimli plan `docs/HIKAYE_TASLAK.md` 1b. Çocuk evde silahsız ve kapşonludur.
- **Kablolar:** TV'den dört renkli kablo çıkar, her biri kendi renginin odasının kapısına kadar uzanır (oyuncu nereye gideceğini kablodan görür).
- **Kapılar:** Her renk odasının kapısı o rengin 1500 orb'u verilince açılır (eski dört tüpün yerine).
- **Genel arena:** TV'den girilen bugünkü arena (bütün renkler, dalgalar, raundlar) orb toplamak için kalır.
- **Kasetler (0.79, karar):** Konsolda hangi kaset takılıysa o oynanır.
  - Başta **oyunun kendi kaseti** takılıdır (genel arena); boş kutusu solda, kasetlerin yanında durur. Koyu gridir, etiketi dört renk şeritlidir. Eski sarı kasetin yerine geçer, çünkü sarı odanın kasetiyle karışırdı; IntroPanel kareleri de buna göre değişecek.
  - Renk odasının kapısı açılınca içeride o rengin kaseti bulunur. Çocuk onu kucağında odasına taşır (yalnız ilk seferde), çevresi kasetin renginde aydınlanır, koridordaki kablo yolu gösterir. Konsolun önünde E ile takar: kendi kaseti kavis çizip kutusuna uçar, ekran o renkte karıncalanır, kablo parlar, ok minderi gösterir. Takılmamış kasetin görevi açılmaz; takılmadan çıkılırsa kucakta kalır. Sonraki seferlerde TV'den seçilir.
  - Boss yenilince parça dış kapıya, bitmiş kaset TV'nin üstündeki **camlı dolaba** gider (dört yuva). Tekrar oynama TV'den yapılır.
- **Oyuna giriş (karar, 23 Aralık 2026):** Çocuk TV'nin önündeki mindere oturur (E), kolu alır, kamera ekrana yaklaşır ve ekranda kaset seçilir. Bulunmamış kasetler kilitli görünür. Kaset seçilince kamera ekranın içine girer, oyun başlar. Esc ile vazgeçip kalkar.
- **Öbür boyutta hareket (karar, 23 Aralık 2026):** Çocuk evin içinde arenadaki kadar çevik: hızlı yürür (7 birim/sn) ve atılır. Kaset taşımak uzun sürmez. Gerçek evde atılma yoktur (5,5 birim/sn).
- **Odalar arası geçiş (karar, 23 Aralık 2026):** Bütün odalar tek sahnede, kapıya doğru yürüyünce ekran kısaca kararır ve öbür oda açılır. Renkli kapı, yanındaki tüp dolunca (1500 orb) açılır. Arcade makinesi salonda. Dış kapıda takılan her parça mühürdeki kendi çeyreğinde yanar, dördü tamamsa son boss'a girilir.
- **Öbür boyutun odasında eşyaların işi (karar, 23 Aralık 2026):** Oyuncak sandığı silahlar, kitaplık gelişimler, çalışma masasındaki disket kaydet ve çık, TV'nin üstündeki dolap biten kasetler, arcade salonda.
- **Renk odası görevi:** O rengin kaseti takılıp TV'ye girilince görev başlar: bugünkü dalga/raund düzeni, ama **düşmanların hepsi o renkte ve sadece o rengin silahlarıyla savaşılır** (karışık renk yok, odaya özel ek kural yok; kullanıcı kararı). Sonunda o rengin boss'u. Kurallar (karar, 23 Aralık 2026):
  - **Uzunluk:** 3 dalga (15 raund), sonra boss. Zorluk ve orb değeri 2. dalgadan başlar (2, 3, 4), ekranda 1-3 yazar.
  - **Silahlar:** Temel silah ve o rengin açık bütün silahları (boss'taki gibi, tuşlar 1-4). Dalgalarda renkli mermi orb harcar.
  - **Dalga arası:** Çıkış kapısı yok, 4 sn ara ve yeni harita. Duvarlar hep görevin renginde. Dalga bonusu yalnız o renkten. "Tek renk" özel raundu gelmez, Bukalemun renk değiştirmez.
  - **Boss'a geçiş:** 3. dalga bitince yerdeki orb'lar oyuncuya gelir, eldekilerin hepsi cüzdana yazılır, ekran karıncalanır, boss'un odası açılır.
  - **Ölünce:** Dalgalarda orb'ların %30'u kalır, görev baştan başlar. Boss'ta "Tekrar dene" yalnız boss'u yeniden başlatır; eve dönülürse görev baştan başlar.
  - Görev, normal turun en iyi raund rekoruna sayılmaz.
- **Parça (0.78, eski "anahtar"):** Renk boss'u yenilince o rengin parçası alınır ve dış kapıdaki yuvasına takılır. Dördü takılınca dış kapı, yani son boss açılır. Akış (karar, 23 Aralık 2026):
  - **Kaset dolaba:** Eve dönünce görevin kaseti konsoldan çıkar, ışık izi bırakarak camlı dolaptaki gözüne girer. Kendiliğinden olur (yaklaşık 3 sn, çocuk yürüyemez), yalnız boss'un ilk yenilişinde. Oyunun kendi kaseti konsola döner.
  - **Parçayı oyuncu takar:** Parça TV'den çıkar, çocuğun yanında süzülerek onu izler. Dış kapıda E ile yerine uçar, kapının kenarları o renkte parlar. Takılmadan çıkılırsa sonraki girişte yine çocuğun yanındadır.
  - **Mühür:** Dış kapı iki kanatlıdır, ortasında dört çeyrekli yuvarlak mühür vardır. Çeyreklerin işaretleri orb sayaçlarındakilerle aynıdır. Dördü takılınca kapının ortası ve kenarları yanık kalır.
- **Son sahne (karar, 25 Aralık 2026):** Taslağı `docs/mockups/5d/final/son_sahne.png`, sözleri `docs/SENARYO.md` 12. Eşikte sessiz veda, evin önü, geceye dönen ışık, kutudan çıkan tozlu kaset, listede 4812, el sallayan Bulut, geri çekilen kamera. Çekirdek her yenildiğinde oynar, duraklatma menüsünden geçilir. Bitince öbür boyutun evine dönülür, arcade açılır.
- **Tekrar oynama (karar, 23 Aralık 2026):** Boss'u yenilmiş rengin kaseti TV'de seçilince görev yeniden başlamaz, ekran kanal gibi üç oyuna döner; sağa sola basınca kısa bir karıncalanmayla geçilir, Esc kasetlere döner. Dolap yalnız biten kasetleri gösterir.
  - **Boss:** Doğrudan o rengin boss'u. Kazanınca eve dönülür, ölünce "Tekrar dene" ya da ev.
  - **Dalgalar:** Görevin üç dalgası (aynı zorluk), sonra eve.
  - **Arcade:** O renkte sonsuz dalga, ölünce eve. Zorluk görevdeki gibi 2. dalgadan başlar. Final boss yenilene kadar kilitli (11.3).
  - Üçünde de o rengin bütün silahları kullanılır, renkli mermi sınırsızdır. Orb, ilerleme ve rekor yoktur; dolap ve parça sahnesi tekrar oynamaz.
- **Evi gezdirme (karar, 25 Aralık 2026):** İlk turdan sonra Bulut kapılardan önce kitaplığı (gelişimler), vedadan sonra disketi (kayıt ve çıkış) ve televizyonu gösterir; oyuncu beklemek zorunda değildir. Gösterilen eşya ilk kullanılana kadar arada bir parıldar.
- **Öneri ve taslaklar (22 Aralık):** `docs/HIKAYE_TASLAK.md` ve `docs/mockups/5d/`. Kullanıcı kararı bekliyor.
- **Açık sorular:** Son boss Çekirdek mi, çocukla bağlantılı yeni bir şey mi? Ev kaç odalı, odalar nasıl dizilir? Standlar (silah, gelişim) nerede durur?

## 12. Oda

> Tüplü, portallı ve boss kapılı eski oda (Hub) 23 Aralık 2026'da oyundan kaldırıldı; yerini 12.0'daki ev aldı.

- **Öbür boyutun odası (24 Aralık 2026):** Çocuğun odasıyla aynı ev, gece. Duvarlar sağlam, evin dışı düz koyu, pencerede sıradan gece sokağı. Oda karanlık; TV, sandık, kitaplık, disket ve kabloların çevresi aydınlık. Mor gölge yok. Koridor ve öbür odalar da aynı karanlıkta: renk odalarında ışık kasetin saklandığı eşyadan gelir. Koridorun duvarı ve halısı gerçek evdekiyle aynı renktedir.
- **Bozulma (0.46, İPTAL 24 Aralık 2026: kullanıcı kopan duvar, boşluk ve yok olma istemiyor):** Oda yenilen renk boss'u sayısına göre üç aşamada bozulur. 0 boss: neredeyse normal, sadece pencere pikselli ve TV karlı. 1-2 boss: poster titrer, duvarda pikselli çatlaklar, halının kenarı dağılır. 3-4 boss: duvardan parçalar eksik, arkasında neon boşluk, eşyaların renkleri kayar. Çekirdek yenilince final sahnesinde gerçek odaya dönülür.
- **Kaydet ve çık (masa):** E ile oyun kaydedilir, ekran kararır ve "Kaydedildi. Sekmeyi kapatabilirsin." yazar. Bir tuşa basınca odaya geri dönülür. Tarayıcı oyunu kendini kapatamaz; bilgisayara indirilen sürümde oyun gerçekten kapanır.
- **Etkileşim:** Oyuncu bir nesneye yaklaşınca üstünde "E" işareti belirir. Renkli kapının önünde "E basılı tut: orb ver" yazar.

---

## 13. Arayüz

- **Arena HUD:**
  - Üstte 30 piksel, koyu, altında ince çizgi olan bir şerit; üst HUD'un hepsi (can, kalkan, raund, orb'lar) bu şeridin dikey ortasında durur. Odada da aynı şerit var. Şerit tam opaktır ve camın tepesine kadar örter: parlak duvarlar yazının arkasından görünmez (0.73).
  - Ekran moduna göre yerleşim (14.7): **TV'li** modda can, atılma ve silahlar kasanın alt panelindedir; **Tüp** (TV'siz) modunda şerit yoktur, her parça bombenin kavisi içinde kendi opak koyu kutusunda durur (0.70, 0.73).
  - TV'li alt panel, arena: solda TV-yüz ve büyük can barı (kalkan katlarıyla), yanında atılma dairesi; sağda 5 silah yuvası (numara, ikon, eldeki orb). Seçili yuva silahın rengine bürünür.
  - Sol üstte küçük TV (ekranda çocuğun yüzü), yanında beyaz dilimli can barı ve sayısı; kalkanlar barı saran zırh katları (0.38).
  - Sol altta, köşeden biraz içeride atılma göstergesi (34 piksel, ikon 2 kat): duvar stili koyu daire, ince halka ve beyaz ikon. Space'e basınca halka boşalır, saat yönünde dolar, dolunca kısa bir an parlayıp büyür.
  - Sağ üstte eldeki orb değeri (4 renk, her birinin önünde kendi şekliyle ikon: kırmızı üçgen, mavi damla, sarı elmas, yeşil kare; sabit aralıklı). Ateş edilen rengin sayısı harcanınca kısa bir an parlar.
  - Üst ortada "DALGA 2 · RAUND 3/5", altında ince bir ilerleme çizgisi: düşman öldükçe dolar (sayı yazmaz). Çizgi dolunca ve yeni raund başlarken yazı kısa süre arenanın o anki renginde yanar, dolu çizgi raund arasında o renkte kalır; geri kalan her zaman beyazdır (0.76). Bekçi varken altındaki kutuda resmi, adı ve can barı (0.76). Arcade'de orb sayaçlarının yerinde, tek satırda "ARCADE · En iyi: ...".
  - Ekran dışı düşman okları üst şeridin, silah kartlarının ve atılma dairesinin üstüne binmez.
  - Altta geçen süre.
  - Sağ altta silah kartları (5 kart). Her silahın koddan çizilmiş 10x10 ikonu kartta 2 kat büyür (saçma öbeği, nişangâh, kar tanesi, şimşek, bumerang, roket...).
  - Ekran kenarında ekran dışındaki düşmanların ve kapının okları.
- **Dalga yazıları:** Sadece dalga başında ("2. DALGA", altında "Orb değeri: 3") ve sonunda ("1. DALGA TAMAM", altında bonus) ekranın ortasında büyük yazı çıkar, 2 sn'de söner. Raund geçişlerinde sadece üstteki sayaç değişir ve kısa bir an parlar. Raund aralarında kalan düşman sayısı gizlenir.
- **Kombo:** Renk serisinin göstergesidir (10.1): üst ortada son öldürülen düşmanın renginde "x5 KOMBO".
- **Can barı (0.38):** Beyaz, tarama çizgili, 6 dilimli bar, yanında can sayısı; arayüz oyunun dört rengini kullanmaz. Hasar alınca giden kısım kırmızı-beyaz karlanır, kısa bekleyip erir, bar bir an sıçrar ve TV parazitlenir. Can %25'in altındayken bar ve sayı kırmızı, TV karlı.
- **Silah kartları:** Sağ altta yelpaze şeklinde 3 kart. Seçili silah önde ve büyük. Kartın üstünde tuş numarası, kenarı silahın renginde, altında o rengin eldeki değeri. Orb'u biten kart grileşir.
- **Oda:** Renkli kapıların doluluk sayısı sadece oyuncu o kapının önündeyken görünür (dolgu zaten anlatıyor). Üst şeridin ortasında kutusuz cüzdan (0.28) (her rengin önünde küçük orb ikonu, sabit aralıklı), sağı şimdilik boş (ileride ses ve müzik düğmeleri). Odada rekor yazmaz; arcade rekoru masaya yaklaşınca ipucunda yazar.
- **Ara sahne geçme (karar, 25 Aralık 2026):** Ara sahnelerde boşluk tuşu basılı tutulunca sahne geçilir; ipucu sahne başında birkaç saniye görünür. E eskisi gibi hızlandırır ve konuşmayı ilerletir.
- **Konuşma kutusu (karar, 25 Aralık 2026):** Küçük bir televizyon: yüz bir camda, yazı ötekinde, konuşanın adı kasaya bantlı. Pilotun adı tanışana kadar "???", sonra "4812", çocuk ad takınca "Bulut".
- **Silah standı ekranı (0.18):** Sol üstte başlık, sağ üstte ikonlu cüzdan. Solda, silah kartlarının altında tura götürülenler: arenadaki gibi 1-5 numaralı ikonlu kartlar (1 temel silah, 2-5 renkler; tıklayınca o silah seçilir). En üstte 4 renk sekmesi (Red / Blue / Yellow / Green; tıklanır ya da Q / E ile değişir, tuş yazmaz); 0.20'den beri sekmeler üstte, tura götürülenler altta. Seçili sekmede sadece o rengin 3 silahı büyük ikon kartları olarak durur: koyu gövde, silahın renginde ince kenar, ortada ikon, altında ad ve durum (Unlocked / EQUIPPED / fiyat); seçili kart beyaz kalın kenarlı, turadaki kartın üstünde renkli çizgi. Sağda seçili silahın ayrıntısı: ad, açıklama, değerler, açma ya da tura götürme, geliştirmeler. Kapat düğmesi ayrıntı panelinin altında ortada.
- **Oda, TV'li alt panel (0.72):** TV-yüz, konsola takılan oyun kaseti biçiminde dört orb sayacı (renk şeritli etiket, altın uçlar) ve gerçek ses ayarı (müzik ve efekt ayrı). Eve dönerken orb'lar bu kasetlere uçar.
- **Menü stili:** Arenadaki duvarlar gibi: koyu gövde, ince renkli kenar. Düğmeler de bu stilde.
- **Gelişim ekranı (karar, 24 Aralık 2026):** Kitaplığın rafı. Her gelişim rafta bir eşya: Can ilk yardım kutusu, Hız ayakkabı, Çekim mıknatıs, Atılma kaykay, Kalkan dört renkli oyuncak kalkan. Altlarındaki kâğıtta ad, seviye kutucukları ve fiyat; en altta seçilenin şimdiki ve sonraki değeri ile cüzdan. Üstüne gelince seçilir, tıklayınca (klavyede yön ve E) alınır, eşya rafta zıplar.
- **Silah ekranı (karar, 24 Aralık 2026):** Sandığın içi. Dört renk sütununda bütün silahlar tek ekranda, dipte Tek Atış. Tura alınanda pirinç etiket, kilitlide koyu gölge ve fiyat. Sağdaki kâğıtta seçili silahın canlı ateş gösterimi, adı, açıklaması, Hasar, Hız ve Verim geliştirmeleri ve "AÇ" ya da "TURA AL" düğmesi. Fare ya da yön tuşlarıyla gezilir. Fiyat yetmiyorsa soluk yazar.
- **Ana menü (karar, 25 Aralık 2026):** Oyun burada açılır. Masada dört kaset: Devam et, Yeni oyun, Ayarlar, Çıkış (tarayıcıda çıkış yok). Seçilen kalkar; basılınca çocuğun eli uzanıp kaseti tutar, konsola takar, ışık yanar, oyun açılır (el yalnız takarken görünür). Kayıt yoksa "Devam et" soluktur. Kayıt varken yeni oyun önce sorar, "Hayır" seçili gelir. Ayarlar duraklatma menüsünün satırlarını açar. Evdeki duraklatma menüsünde "Ana menü" satırı vardır. Çizim: `menu_kaset.py`. Menü hep TV'siz (camlı) görünümde açılır: TV kasası ve F8 burada yok, masa sığmıyor (26 Aralık 2026).
- **İmleç (karar, 25 Aralık 2026):** Savaşta ortası noktalı artı, eldeki silahın renginde (Tek Atış'ta krem). Menülerde ok, tıklanabilir yerde el. Çizim: `ikon_oyun.py`.
- **Masaüstü ikonu (karar, 25 Aralık 2026):** Ekranında beyaz çocuğun yüzü olan televizyon.
- **Duraklatma (0.72):** Eski TV'lerin mavi ekran üstü menüsü gibi satırlar, seçili satır beyaz şerit: devam et, dil, ekran (TV / Tüp), müzik ve efekt (ayrı, 10 kademeli çubuk), savaşta odaya dön. Fareyle ya da ok tuşları/WASD ve Enter ile kullanılır. Oyunu sıfırlama yok.
- **Dil:** Oyun İngilizce ve Türkçe. Varsayılan İngilizce; duraklatma menüsünden değişir ("Language: English" / "Dil: Türkçe") ve kaydedilir. Odada değiştirince oda yeni dilde yeniden kurulur; arenada menü hemen, geri kalan yazılar sonraki sahnede değişir. Yazılar kodda iki dilde yan yana durur (Loc.T). Silah adları ve açıklamalarının İngilizcesi silah verisinde. Belgeler (GDD, PLAN) Türkçe kalır.
- **Font:** m5x7 piksel font.

### 13.1 Vuruş hissi (cila)

- **Hasar sayıları:** Vurulan düşmanın üstünden hasar yazan küçük bir sayı yükselip söner. Renk bonusuyla vurulanın sayısı onun renginde ve kalın yazar.
- **Duraklama (hit stop):** Düşman ölünce 0,045 sn, oyuncu hasar alınca 0,08 sn. En fazla 0,15 sn'de bir.
- **Oyuncu hasar alınca (0.17):** Karakter 0,16 sn önce beyaz, sonra kırmızı yanar; vuruş yönünde basılıp geri esner ve birkaç piksel titrer. Ekran hasara göre sarsılır. Aynı anda 0,15-0,28 sn CRT bozulması: renk kanalları kayar, tüp camı titrer, birkaç ince yatay bant gri karıncalanır (0.71: göz yormasın diye yumuşak; Tüp modunda çok hafif kırmızılık kalır). Şiddet hasara göre (mermi hafif, patlama ve boss ışını sert); kalkan kırılınca hafif sürümü.
- **Ölüm (0.71):** Yayın kopar: ekran gri karıncalanır, ortada "SİNYAL YOK" yazar, sonra sahne değişir.
- **Ateş duruşu (0.73):** Oyuncu ateş ederken ayakları yerinde kalır, yalnızca üst gövdesi 1 piksel geri teper.
- **Düşman ölümleri (0.73):** Yeni çizilen düşmanlar 4 karede parçalanır (kare başına 0,12 sn), son kare kısa süre yerde kalır. Nişancı ve Yörüngeci ateşten önce namlusunu geri çeker, ağzında ışık büyür.
- **Namlu parlaması:** Her atışta namlu ucunda 0,05 sn silahın renginde parlama, silah hafifçe geri teper.
- **Neon mermiler:** Her merminin (oyuncu ve düşman) arkasında kendi renginin doygun hâlinde, ışıksız, merminin 1,6 katı, çok soluk bir hale vardır; karanlıkta mermiler seçilir.
- **Kıvılcım:** Her isabette vurulan düşmandan 4 küçük kare fırlar (renk bonusuyla vurulduysa düşmanın renginde). Düşman ölünce kendi renginde 10 parça ve 4 beyaz parça dağılır (Bekçide 24).
- **Ses perdesi:** İsabet ve ölüm sesleri her seferinde biraz farklı perdede çalar (%88–%114).
- **Büyük orb:** 3. dalgadan sonraki orb'lar toplanınca küçük bir ışık patlaması ve daha tok bir ses.

## 14. Görsel stil

### 14.1 Genel

- Color Theory tarzında: karanlık zemin, tek renkli basit karakterler, ışıkla verilen atmosfer.
- **Bakış açısı (0.27):** Hafif önden (3/4). Duvarların üst ve ön yüzü zaten bu açıyla çizili.
- **Sprite boyutu:** Oyuncu (çocuk) 16x24, çarpışma kutusu ayaklarda 16x16 kalır. Düşmanlar 24x24, güçlüler 32x32, kalabalık gelenler (Sürü, minyon) daha küçük (0.31); boss'lar 48x48.
- **Oyuncu yönleri:** 4 yön (aşağı, yukarı, sağ; sol sağın aynası). Fareye bakan yöne göre seçilir, silah ayrı sprite olarak fareye döner.
- **Oyuncu animasyonları:** Her yönde bekleme (2 kare, nefes ve atkı sallanır), yürüme (4 kare, atkı arkada dalgalanır), atılma (1 kare, öne eğilir, atkı dümdüz). Vurulma koddan (13.1). Ölüm animasyonu sonra.
- **Atkının rengi:** Atkı ayrı katman/sprite olarak beyaz çizilir, rengi elindeki silahın renginden gelir: Tek Atış beyaz, kırmızı/mavi/sarı/yeşil silahta o renk.
- **Çözünürlük:** Arenada ve boss'ta 480x270, odada 384x216 iç çözünürlük (0.31), Pixel Perfect Camera, itch.io'da 960x540 pencere (2 kat; 1920x1080 tam ekranda 4 kat). Windows sürümü her açılışta tam ekran gelir, Alt+Enter pencereye alır (26 Aralık 2026).
- **Işık:** Oyuncunun etrafında yumuşak bir URP 2D Point Light, orb ve tüplerde hafif parıltı, sahnede düşük bir Global Light.
- **Ekran:** Oyun eski tüplü bir televizyonun camının arkasından bakılıyormuş gibi görünür (bkz. 14.7).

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

### 14.4 Çizim sorumluluğu ve iş akışı (0.27)

- **Aseprite'ta çizilenler:** Oyuncu, silahlar, düşmanlar, boss'lar, oda eşyaları ve arayüz ikonları (liste 14.5).
- **İş bölümü (0.40):** Çizimler (Aseprite dosyaları ve üreticileri) Gemini/Antigravity'ye geçti, devir notu `docs/ART_HANDOFF.md`. Claude Code kod, Unity kurulumu ve çizimlerin oyuna bağlanmasıyla uğraşır. Aşağıdaki akış 0.39'a kadar geçerliydi.
- **İş akışı:** Claude Code taslağı Aseprite'ın Lua betiğiyle `.aseprite` dosyası olarak çizer (palet, boyut ve animasyon etiketleri hazır). Kullanıcı Aseprite'ta açıp düzeltir. Claude Code Unity'ye bağlar (Aseprite Importer, etiketlerden animasyon), kullanıcı oyunda dener. Her aşama bitince sıradakine geçilir.
- **Dokunma kuralı:** Kullanıcının düzelttiği dosyanın üstüne yazılmaz; değişiklik gerekirse önce önerilir.
- **Dosyalar:** `Assets/Art/Aseprite/` altında, ortak palet 14.2.
- **Kodda kalanlar:** Zemin ve duvarlar (14.6), mermiler, lazer, patlamalar, namlu parlaması, kalkan halkaları, orb'lar, doğma yarığı, çıkış kapısı ve parçacıklar. Bunlar koddan neon parıltılı şekiller olarak üretilir.
- **Kurucu kuralı:** Bir çizimin Aseprite dosyası varsa kurucu ("Hepsini kur") o çizimi koddan üretmez, Aseprite dosyasını kullanır.

### 14.5 Çizim listesi ve sırası (0.27)

**Ortak tema (0.31):** Düşmanlar virüsün bozduğu eski oyun karakterleri, robotlar ve donanım parçalarıdır; böcek teması yoktur (bkz. 1.1): yarım çizilmiş, pikselleri dağılmış, rengi kaymış; sevimli hayvan değil. Her düşmanın silueti ne yapacağını anlatır (Patlayan gibi: şişer, patlayacağı anlaşılır). Normal düşmanlar karakter boyunda (24x24), güçlüler karakterden büyük (32x32). 0.31'den önceki taslaklar (Patlayan hariç) yeniden çizilecek. Hepsi beyaz çizilir, rengi koddan verilir (14.3). Her tipin silueti farklıdır, renksiz de tanınır.

**Aşama 1: Oyuncu ve silahlar**

| Ne | Boyut | Kareler | Fikir |
|---|---|---|---|
| Oyuncu | 16x24 | 4 yön (sol, sağın aynası): bekleme 2, yürüme 4, atılma 2, vurulma 1, ateş 2; ölüm 6 | Kısa dağınık saçlı, iri kafalı, nokta gözlü; atkı ayrı katmanda beyaz, rengi silahtan (14.1) |
| 13 silah | 16x8 | 1'er | Oyuncudan ayrı, fareye döner. Beyaz çizilir, renk koddan. Taslak oyunda (`Weapons.aseprite`, 0.28) |
| 4 yeni silah | 16x8 | 1 + ateş 2 | `WeaponsNew.aseprite` (24 Aralık 2026); Dolan Top'un penceresi doldukça parlar (6 kare). Üretici `Tools/aseprite/task_5d/esya/yeni_silah_oyun.py` |

**Aşama 2: İlk düşmanlar** ve **Aşama 3: Kalan düşmanlar** (0.32'de bozuk konsol temasıyla yeniden çizildi; üretici `Tools/aseprite/enemies2_gen.py`)

Durum (0.32): 14 düşmanın ve minyonun yeni taslakları oyunda. Kalkanlı'nın kalkanı, Mayıncı'nın mayını kodda kalır.

| Tip | Boyut | Kareler | Fikir |
|---|---|---|---|
| Koşucu | 24 | Koşu 4, 3 yön; vurulma, ölüm 4 | Ağır zırhlı asker (0.73): kalın miğfer ve omuzluklar, karanlık vizörde gözler |
| Küçük koşucu (minyon) | 12 | Yürüme 4, 3 yön; ölüm 2 | Askerin küçüğü (0.73): iri miğferli; Çağıran ve Bölünen bunu çıkarır |
| Nişancı | 24 | Bekleme 2, ateş 1 + namlu | Bozuk taret: kısa robot bacaklı kubbe, tek göz vizörü; namlu ayrı katman, oyuncuya döner (0.33) |
| Patlayan | 24 | Yürüme, şişme 3, 3 yön; ölüm 4 | Fitilli çelik küre (0.73): perçinli kuşak, yüz ekranı; şiştikçe çatlar ve paniğe kapılır |
| Atılan | 24 | Bekleme 2, atılma 1, uyarı 2, ölüm 4 | Bozuk uzay gemisi, yukarıdan (0.73): kanatları gerilir, motorları dolar, sonra atılır |
| Bölünen | 24 | Yürüme 4, 3 yön; ölüm 4 | Fermuar gibi dişli dikişle birleşen iki yarı (0.73); ölünce ortadan ayrılır |
| Sürü | 10 | Uçma 2, ölüm 2 | Parazit karesi (0.73): karlı, köşeleri kırık küçük kare |
| Kalkanlı | 32 | Yürüme 4, 3 yön; siper, ölüm 4 | Bozuk şövalye (0.73): sorguçlu kova miğfer, iri omuzluklar |
| Çağıran | 24 | Bekleme 2, çağırma 2, 3 yön; ölüm 4 | V antenli, kızgın yüzlü tüplü TV (0.73): ekranı karlanır, sonra halka açılır, antenlerden sinyal çıkar |
| Bukalemun | 24 | Yürüme 4, renk 2, 3 yön; ölüm 4 | Yarısı açık yarısı koyu maske (0.73); renk değiştirince yarılar yer değiştirir |
| Yörüngeci | 24 | Uçma 2, uyarı 2, ölüm 4 + namlu | Cam kubbeli UFO (0.73): kenar ışıkları, iki itici; ateşten önce ışıkları yanar |
| Prizma | 32 | Dönme 4, uyarı 2, ölüm 4 | Kesme taş (0.73): dönerken daralır, ortada tek göz, çevresinde dönen iki kırık parça |
| Renk Kalkancısı | 32 | Yürüme 4, güç 2, 3 yön; ölüm 4 | Ekran yüzlü ağır zırh (0.73): tepesinde dönen dört tonlu halka, güç verirken parlar |
| Mayıncı | 24 | Yürüme 4, mayın 2, 3 yön; ölüm 4 | Paletli zırhlı araç (0.73): arkada uyarı çizgili mayın yuvası, tepede mayın bırakırken yanan lamba |
| Işınlanan | 24 | Süzülme 2, kaybolma 3, 3 yön; ölüm 4 | Başlığı boş, yalnız gözleri parlayan hayalet (0.73): eteği piksellere dağılır, ışınlanırken kayarak silinir |

Çarpışma yarıçapı: 24 piksel düşman 0,6 birim, 32 piksel 0,8 birim; düşmanın üstündeki halkalar ve Kalkanlı'nın kalkanı gövdeyle büyür.

Bekçilerin ayrı, daha ayrıntılı çizimleri vardır (`Guardian*.aseprite`, 0.70).

**Çizim turu (0.73):** Düşmanlar baştan değil, var olan fikirleri korunarak beş tonla (koyu çizgi, beyaz, üç gri) yeniden güncellenir. Bütün düşmanlar, eldeki 13 silah (ateş kareleriyle) ve 13 vuruş efekti yeni hâliyle oyundadır. Eski ara boss'lar da yenilendi: Koç zırhlı koçbaşı, Gözcü gözetleme merceği, Kovan drone taşıyan zırhlı makine (petek değil), Spor kızgın mantar.

**Bekçi ve boss çizimleri (0.76):** Hepsi yeniden çizildi. Bekçiler: boynuzlu miğferli komutan (Koşucu), füzelikli ağır topçu (Nişancı), zırhlı jet (Atılan), sırıtan bomba (Patlayan), kalkanlı şövalye (Kalkanlı), taçlı televizyon (Çağıran), yüzlü kesme taş (Prizma); ölünce parçalara ayrılır. Ara boss'lar: zırhlı koçbaşı, göz kapaklı mercek, dört hangarlı drone gemisi, kızgın mantar. Renk boss'ları: kemerli dövüşçü Dev, taçlı ve mızraklı Vezir, öfkeli ön camlı Yarışçı, dişli Mantar. **Ana boss** ekranın içine yerleşmiş virüs: dört tüplü taç, boynuzlar, yırtık pelerin, havada duran iki el; çevresindeki halka kalktı.

**Boss saldırı efektleri (0.75):** Oyundaki gerçek boyutunda çizilir, büyütülmez. Şok dalgası: zemin levha levha kırılır, taşlar fırlar. Yumruk alanı: net kenarlı koni, içinde dışa akan oklar. Asit gölü: köpürür, kabarcıklar şişip patlar. Sarmaşık duvarı: kesintisiz kalın gövde, iri yuvarlak yapraklar. Spor topu: benekli mantar topu. Vuruş alanları ve hasarlar değişmedi.

**Oyuncu çizimi (0.74):** Aynı çocuk, cilalı: dağınık gölgeli saç, nokta gözler, pembe yanak, ceket, şort, spor ayakkabı ve silahın rengini alan dolgun atkı. Yandan koşuda bacaklar yer değiştirir; atılma 2 kare, öne eğilir. Vurulunca gözlerini sıkar. Ölünce dizlerinin üstüne çöker, piksellere dağılır, yerde atkısı kalır (1,57 sn; kalabalığın üstünde çizilir). Yayın ancak bundan sonra kopar ("SİNYAL YOK"); boss savaşında seçim penceresi de animasyonu bekler. Alt paneldeki küçük TV'de aynı yüz görünür.

**Arena çizimleri (0.73):** Duvar üstleri köşeleri cıvatalı, havalandırma yarıklı metal blok; ön yüz 8 piksel; orta desen esnemez, döşenir. Zemin çok soluk metal plaka. Neon kapı: açıkken soluk düğümler, uyarıda kesik ışınlar, kapalıyken ağ. Renk bariyeri akan çapraz ışık. Hız şeridi seyrek iri oklar. Kayan blokta dört yöne ok, elektrikli zeminde şimşek işareti. Çukurun iç duvarı aşağı doğru kararır.

**Aşama 4: Boss'lar** (48x48, beyaz çizilir, renk koddan)

| Boss | Kareler | Fikir |
|---|---|---|
| Dev (0.55) | Bekleme 2, hücum 1, yere vurma 1, yumruk 1, sersemleme 1 | Dövüş oyunu devi: iri omuzlu, kocaman yumruklu |
| Vezir (0.55) | Bekleme 2, nişan 1; piyon 2 kare | Bozuk satranç veziri: taç, uzun gövde |
| Yarışçı (0.55) | 8 yön sürüş, drift 1, sersemleme 1 | Üstten görünen yarış arabası |
| Mantar (0.55) | Bekleme 2, havada 1, iniş 1 | Platform oyunu mantar canavarı, benekli şapka |
| Çekirdek | Bekleme 2, saldırı 2, aşama değişimi 3 | Virüsün kendisi (0.76): ekran yüzlü, boynuzlu; tacı dört tüp, göğsünde çip, yırtık pelerin, havada iki el. Saldırıda elleri kalkar, tüpler sırayla yanar; aşama değişiminde yayını bozulur; aşama rengine bürünür |

**Aşama 5: Oda eşyaları** (yerleşim 12'deki gibi, konsolun iç dünyasına uygun)

| Ne | Boyut | Fikir |
|---|---|---|
| Tüp ve güç paneli | 16x48 | Boş cam ve ayrı dolgu şeridi; arkada ızgaralı panel |
| Silah tezgâhı / gelişim tezgâhı | 32x24 | Üstünde silahlar / dört renk çubuklu monitör |
| Arcade dolabı | 32x24 | Kilitli 1, açık ekran 2 |
| Çıkış masası | 32x24 | Üstünde disket |
| Portal | 32x32 | Tüplü TV ekranı çerçevesi (eve dönüş yolu), dönme 4 |
| Boss kapısı ve 4 renk ışığı | 32x16 / 4x4 | Konsolun kaset yuvası; kapalı 1, açılma 3, açık 1 / sönük, yanık |

**Aşama 6: Arayüz ikonları:** 13 silah kartı ikonu, can ve kalkan ikonu, orb ikonu, stand öğesi kilitli/açık.

**Aşama 7: Giriş ve final sahneleri** (bkz. 1.1).

### 14.6 Zemin ve duvar tileset'i (kod tarafı üretir)

> 0.40 itibarıyla arenada bu tablo yerine `arena_gen.py` çizimleri kullanılır (bkz. 0.40 satırı). Bu tablo eski plandır.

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

### 14.7 Tüplü televizyon (CRT) ekranı

Oyun, eski bir televizyonun camının arkasından bakılıyormuş gibi görünür. Bombe ve renk kayması bir URP Volume'üyle, tarama çizgileri, cam ve titreme bütün arayüzün üstündeki bir ekran katmanıyla yapılır. İkisi de WebGL'de ucuzdur. Oyun açılınca kendiliğinden kurulur (CrtEffect).

| Öğe | Değer |
|---|---|
| Tarama çizgileri | 2 ekran pikseli koyu, 2 piksel açık (1080p'de arena pikseli başına bir çizgi) |
| Kavis (0.69) | Belirgin dışa bombe: bütün görüntü, arayüz dahil, kavislenir; bombenin dışı siyah, köşeler yuvarlak, sınırda ince iç gölge. Fare nişanı bombeye göre düzeltilir |
| Modlar (0.69) | İki mod: **TV'siz** (bombeli görüntü kenara kadar, siyah yalnızca yuvarlak köşelerde) ve **TV'li** (görüntü kasanın ekran ağzında; can, atılma, cüzdan ve silah kartları kasanın **alt panelinde**, kullanıcı seçimi; siyah bant yok). Kasa: B1 düz mat antrasit (docs/mockups/M/tv_kasasi_b2.png, doku Assets/Resources/CrtBezelB1.png, üretici Tools/aseprite/crt_bezel_b1.py). Duraklatma menüsünden ("Ekran (F8)") ya da F8 ile seçilir; seçim hatırlanır. Öbür boyutta TV'nin başına ilk oturuşta bir kez sorulur (A/D canlı değiştirir, E seçer). TV'li modda normal turda beş yuva sabittir: silahı olmayan rengin yuvasında orb simgesi ve sayısı durur |
| Köşe kararması | Yok (kullanıcı kararı, 0.71); renkler canlı, ışıma güçlü |
| Arayüz (0.71) | Tüp camının içinde: oyunla aynı biçimde bükülür, renk kayması ve ışıma alır. Yalnızca kasanın alt paneli düzdür |
| Kasa ışığı (0.69) | TV'li modda yeşil LED arada kırpışır, hasarda sarı, ölümde kırmızı yanar |
| Renk kayması | Kenarlarda kırmızı ve mavinin hafif kayması, ortada yok |
| Işıma | Parlak renkler (oyuncu, mermiler, orb'lar, yazılar) fosfor gibi hafifçe ışır |
| Kumlanma | Tüp ekranının ince, kumlu dokusu |
| Cam yansıması | Sol üstte çok soluk, çapraz bir parlama |
| Titreşim | Parlaklıkta fark edilmeyecek kadar hafif titreme (%1) |

- Piksel sanatın okunmasını bozmamalı: oynanışta yazılar ve mermiler net kalır.
- Hep açıktır, kapatma ayarı yok (0.28); yalnızca TV'li/TV'siz seçilir (0.69).
- Referans: Color Theory'nin ekranı (kullanıcının gönderdiği görüntüler).

---

## 15. Ses

Ses en son aşamada eklenir.

- **Tarz (karar, 25 Aralık 2026):** Savaş ve menü sesleri eski konsol tarzında, kısa ve hafif. Ürkütücü derin vuruş, çan, ani korkutma sesi ve fısıltı yok. Sesleri `Tools/ses/savas_sesleri.py` üretir, dosyalar `Assets/Audio/Sfx/` içindedir. 
- **Ev sesleri (25 Aralık 2026):** Aynı dokuda ama yumuşak ve tok: adım, kapı, kaset, kutu, televizyon cızırtısı ve evdeki her eşyanın kendi sesi (`Tools/ses/ev_sesleri.py`, `Assets/Audio/Ev/`). Konuşurken harfler tıkırdar; pilotun, çocuğun ve annenin sesi farklıdır. Dış kapının arkası kısa, yumuşak iki vuruştur.

- **Efektler:** Her silahın kendi atış sesi, isabet, düşman ölümü, patlama, atılma uyarısı, orb toplama, tüpe orb akışı, tüp dolma, silah açma, portal girişi, oyuncu hasarı, ölüm.
- **Müzik (karar, 25 Aralık 2026):** Özgün konsol müzikleri, Undertale havasında. Ev sakin ve hüzünlü, arenada sakinden serte sekiz müzik (1. dalga ilk üçü, 2-3. dalga ortadaki üçü, 4-5. dalga son üçü, sonra son beşi karışık; hepsinde vuruş baştan sona sürer, durağan bölüm yok), beş boss'un her birine ayrı tema. Ortak dört notalık ezgi (3-2-5-1) evde yavaş, arenada Yürek'te, son boss'ta hızlı ve sert döner; ötekilerde kısa bir anı olarak geçebilir. Geçişler yumuşak; ölünce müzik kısılır, boss yenilince susar. **Müzik oyuna tepki verir:** dalga bitince yeni dalgaya kadar kısılır ve yumuşar; Bekçi ya da ara boss sahnedeyken yükselir ve sert müziklerden birine geçer (o müzik dalga sonuna kadar kalır); can %30'un altına inince boğuklaşır, %40'ı geçince açılır. Bunun için yeni ses eklenmez. Besteler `Tools/ses/muzik.py`, FamiStudio ile çalınır; dosyalar `Assets/Audio/Music/`.
- **Not:** WebGL'de ses ancak oyuncunun ilk tıklamasından sonra başlar. Odadaki ilk etkileşim bunu karşılar.

---

## 16. Kayıt

- PlayerPrefs içinde tek bir JSON anahtarı: `dorttup_save` (WebGL'de tarayıcının IndexedDB'sine yazılır).
- Saklananlar: 4 tüpün doluluğu (yüklenen orb), 4 rengin cüzdanı, açılan silahlar, silah geliştirme seviyeleri, gelişim seviyeleri (kalkan dahil), tura götürülen 2 silah, son kullanılan silah, en iyi dalga, boss yenildi mi, arcade rekoru, toplam oynama süresi.
- Eski (0.5) kayıt açılırsa XP her renge eşit bölünerek cüzdana aktarılır. Tüplerdeki orb'lar yüklenmiş sayılır.
- 0.8 kaydı açılırsa 1500'ü aşan tüp dolu sayılır, fazlası kendi renginde cüzdana geri döner.
- Ne zaman: Odaya dönüşte, standlarda her satın almadan ya da silah seçiminden sonra ve tüpe yükleme bitince.
- **Savaştan çıkış (0.25):** Arenada ve boss savaşında duraklatma menüsünün altında "Odaya dön" düğmesi var. Boss savaşında cezasızdır (boss açık kalır). Normal turda **ölüm sayılır** (eldeki orb'ların %30'u eve gider), düğmede "Odaya dön (ölüm sayılır)" yazar. Arcade'de rekor yazılır.

---

## 17. Teknik yapı

### 17.1 Sahneler

| Sahne | İçerik |
|---|---|
| HomeNight | Öbür boyutun evi: oyun burada açılır, turlardan sonra buraya dönülür (12.0) |
| Home | Gerçek ev (açılış): ev önü, koridor, çocuğun odası |
| Arena | Arena tilemap'i (düzen açılışta koddan döşenir), oyuncu, raund yöneticisi, HUD. Arcade modu da bu sahneyi kullanır |
| Boss | Küçük boss arenası, final boss, boss HUD'u |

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
    Core/        GameState, SaveSystem, SceneLoader, CrtEffect
    Player/      PlayerController, PlayerHealth, WeaponController
    Weapons/     Bullet, WeaponData (ScriptableObject)
    Enemies/     Enemy, EnemyData (ScriptableObject), Runner, Shooter, Exploder, Dasher, Splitter, Swarm,
                 Shielder, Summoner, Chameleon, Orbiter, Prism, ColorWarden, Miner, Blinker
    Arena/       RoundManager, WaveSpawner, ArenaLayout, ArenaFx, Orb, RunTracker, ExitPortal
    Hub/         Tube, Portal, BossDoor, Interactable, WeaponStand, UpgradeStand, ExitDesk, ArcadeTable
    Boss/        FinalBoss, BossArena
    UI/          HUD, WeaponTreeUI (silah standı ekranı), UpgradeStandUI, PauseMenu, RunSummary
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

> Eski. Güncel plan: docs/DURUM.md ve docs/PLAN.md.

| # | Aşama | Bitmiş sayılması için |
|---|---|---|
| 1 | Gri kutu prototipi | Oyuncu hareket eder ve Tek Atış'la ateş eder. Koşucular çıkar ve ölür, orb düşürür. Oyuncu ölünce Hub'a döner, orb'lar tüplere dolar. Portaldan tekrar arenaya girilir. **Ana soru: döngü eğlenceli mi?** |
| 2 | Tam döngü | 4 düşman tipi, dalga sistemi, 4 silah, silah ağacı ekranı, can/hız yükseltmeleri, kayıt. Baştan sona gri kutularla oynanabilir. |
| 3 | Çizimler | Bütün sprite'lar ve tileset, ışıklar, Pixel Perfect Camera. |
| 4 | Arayüz ve cila | HUD, tur özeti, duraklatma menüsü, ekran sarsıntısı, vurulma geri bildirimi, patlama partikülleri. |
| 5 | Ses | Efektler ve müzik. |
| 6 | Yayın | WebGL build, itch.io sayfası, ekran görüntüleri. |
| 7 | Final boss ve arcade | Tek boss, bitiş ekranı, arcade modu. |

- **Oynanış süresi:** Bir arena turu 3-10 dakika. Boss kapısına kadar yaklaşık 45-60 dakika, sonrası arcade.
- **0.6-0.7 yeniden tasarımı parça parça yapılır, her parçadan sonra kullanıcı oynar:**
  1. **Renk ekonomisi (yapıldı):** XP'nin kalkması, cüzdan, renkli silahlar ve orb mermisi, Bomba Atar, renk bonusu, silah seçimi, Çekim ve Atılma yükseltmeleri, eski kaydın aktarılması.
  2. **Raund, dalga ve ekonomi (yapıldı):** raund ve dalga yöneticisi, dalga yazıları, dalga sonu kapı (zamanlı kapının yerine), ölünce %30, düşman güçlenmesi, orb değerinin büyümesi ve dalga bonusu, tüplere elle yükleme, tüp 4000, yeni fiyatlar, HUD'da dalga ve raund.
  3. **Oda (yapıldı):** silah standı ve gelişim standı, Kalkan, en iyi dalga.
  4. **İçerik (yapıldı):** 5 arena düzeni, Bekçi, 10 yeni düşman, 8 yeni silah. (0.10'dan beri yeni oyunda sadece Tek Atış açık.)
  5. **CRT ekranı (yapıldı).**
- **0.9 parçaları (sırayla):**
  6. **Oda ve tüpler (yapıldı, test bekliyor):** yeni oda düzeni, çıkış masası, tüp hedefi 1500, arka duvardaki boss kapısı ve 4 ışığı, eski kaydın aktarılması.
  7. **Final boss (yapıldı, test bekliyor):** boss arenası, Çekirdek'in 4 aşaması, bitiş ekranı.
  8. **Arcade:** arcade masası, sınırsız mermili arena, arcade rekoru.
- **Hedef:** itch.io yayını final boss ve arcade'den sonra.

---

## 19. Yapmayacaklarımız

- Arenada seviye atlama ya da yükseltme seçimi (bütün seçimler odada, tur bittikten sonra)
- Silahın rengini savaşta değiştirmek (renk silaha bağlıdır)
- Boss'tan kalıcı güç ya da artı/eksi ödül
- Yetenek ağacı (sadece iki stand ve sınırlı yükseltmeler)
- Turda temel silah ve her renkten birden fazla silah taşımak, büyü sistemi
- Tüpten orb geri almak, bir rengin orb'unu başka renk tüpe yüklemek
- Ayrı bir giriş menüsü (oda menünün yerini tutar)
- Yakın dövüş, taret, arkaya dizilen takipçiler
- Online skor tablosu, mobil kontrol

## 20. Belki sonra

- Silahların geliştikçe yeni yetenek kazanması (örneğin 3. seviye Pompalı'nın saçmaları seker, Şimşek bir zincir daha sıçrar). 0.41'de konuşuldu, işi büyütmemek için sonraya kaldı.
- Elit düşmanlar (Bekçi dışında), nadir eşyalar (kalp, mıknatıs, bomba)
- Oynanabilir farklı karakterler
- Yetenek ağacı
- Büyüler
- Zorluk seviyeleri
