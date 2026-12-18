# Dört Tüp — Oyun Tasarım Belgesi (GDD)

> Çalışma adı. Sürüm 0.67, 18 Aralık 2026.
> Bu belge hem tasarım hem uygulama referansıdır. Sayısal değerler başlangıç değerleridir, oynanış testinden sonra ayarlanacaktır.
> 0.67 (17 Aralık testi, `docs/TEST_NOTLARI_2026-12-17.md`): Dalga sonunda can ve kalkan dolmaz. Can paketi %1,5; ara boss sadece kalkan, dalga sonu Bekçisi kalkan + %50 can, baskın Bekçisi %50 ihtimalle tek paket. Hız şeridi 5 kat (17,5). Renk Kalkancısı istilada gelmez, yarı ağırlık, sahada en fazla 2, alanı 5,5, 1,5 sn'de bir. Çukurlu düzende baskında ara boss yok, bir Bekçi eksik. Tip istilası %90, +%25 düşman, +%15 güçlü tür. Bomba yağmuru 1,6 sn'de bir 3-5'lik salvo, uyarı 0,95 sn, alan 1,7. Çukur artık mermiyi, lazeri, şimşeği ve düşman ışınlarını da duvar gibi durdurur. **Bekçi iki kademe:** Bekçi canı 600 x dalga (iki kat). Ara boss artık "üst kademe" (ŞAMPİYON): Bekçiden %25 büyük, canı aynı (600 x dalga). Baskın: 2. dalga 4 Bekçi, 3. dalga 6, 4. dalga 6 + 1 üst kademe, 5. dalga ve sonrası 8 + 2 (üst kademeler Bekçilerden sonra, sahada aynı anda bir tane). Üst kademe gelen dalgada dalga sonunda ayrıca gelmez. **Mermi (B paketi):** 1 orb = Üçlü 3, Pompalı 1, Alev 10, Sniper 1, Buz 3, Lazer 0,5 sn, Taramalı 6, Şimşek 2, Bumerang 2, Roket 1 atış; Bomba ve Mayın 2 orb = 1 atış (silah kartında "2 orb = 1 atış"). Alev menzili ~6 birim. Sniper 0,9 sn aralık, 5 düşman deler, mermisi iki kat kalın. Raund arasında orb'lar artık kendiliğinden çekilmez; yerde toplanmayan orb 8 sn sonra söner (son 2 sn yanıp söner). Dalga bonusu yarıya indi (her renkten 5 x orb değeri).
> 0.6: XP kalktı, para birimi renkli orb'lar oldu, renkli silahlar orb'u mermi olarak harcar.
> 0.7: Arena raund ve dalgalara bölündü (5 raund = 1 dalga, dalga sonunda çıkış). Orb'ların değeri dalgalarla büyür. Tüplere orb oyuncu tarafından elle yüklenir, boss tüpü 4000. Odada iki stand var (silah, gelişim), yeni Kalkan yükseltmesi. Renklerin silah kimliği, renk kullanan düşmanlar, dalga sonu Bekçisi ve CRT ekran estetiği eklendi.
> 0.9: Dört boss yerine tek final boss. Dört tüpün hepsi 1500'e dolunca odanın arka duvarındaki boss kapısı açılır. Odaya çıkış masası (kaydedip çıkma) ve boss'tan sonra açılan arcade masası (sınırsız mermi) eklendi. Stantlar sola alındı.
> 0.66: Harita parçaları kodlandı (9.1), denenmedi. Neon kapı: 4 sn açık, 1 sn yanıp söner, 2,5 sn kapalı (duvar gibi, mermi de geçmez); içinde biri varken kapanmaz, kapılar sırayla kapanır. Koridorlar'da 3 geçitte, Kale'de 4 sur kapısında. Renk bariyeri: dalga renginde; o renkteki mermi ve düşman geçer, oyuncu her zaman geçer. Dört oda'da 4 oda kapısında, Halter'de koridorun iki ucunda. Hız şeridi: üstündekini 3,5 birim/sn iter, oklar akış yönünde parlar; Açık alan'da zıt yönlü 2 şerit, Çerçeve'de yolu dolaşan 4 şerit (tur attırır). Kayan blok (4. dalga): Sütunlar ve Siperler'de 4 blok, 5 sn'de bir 0,8 sn yanıp söner, 2 karo ileri-geri kayar; yolu doluysa (oyuncu, düşman, başka engel, orta alan) kaymaz. Elektrikli zemin (4. dalga): Göller'de her gölün kenarında bir karo halka, göller sırayla 0,9 sn yanıp söner, 0,7 sn elektriklenir, üstündeki oyuncu bir kez 12 hasar alır. Çakışma yasakları 9.4'teki gibi uygulandı.
> 0.65: Şekilli düzenler kodlandı (9.1), denenmedi. Çukur ayrı fizik katmanı: oyuncu ve düşman geçemez, mermiler geçer; düşmanlar çukurda çıkmaz, yol bulmada engel sayar; çukura düşen orb oyuncuya uçar. Görünüm karanlık boşluk ve dalga renginde neon kenar. Düzenler: Artı (dört köşe çukur, ortada artı yol), Çerçeve (ortada 36x20 çukur, oyuncu alttaki yoldan başlar), Halter (iki oda, ortada 8 karo kalın koridor), Köprüler (ortada 8 karo geniş dikey çukur, 3 köprü, ortadaki 4 karo), Göller (4 köşeli göl). Şekilli düzenler 3. dalgadan önce gelmez. Havuz 15 düzen.
> 0.64: Ara boss kodlandı (9.4), denenmedi: dalganın renginde Koç, Gözcü, Kovan ya da Spor, eski çizimiyle, Bekçi boyunda. Can Bekçi'nin 2 katı, öfke yok, aralar %30 uzun. Koç 2 hücum (son hücum duvara çarparsa sersemler) ya da yakındaysa 10'lu halka; Gözcü oyuncunun 5-8 birim çevresine ışınlanır, tek nişanlı ışın, yakındaysa kaçıp halka; Kovan çevrede döner, 4 salvo, sarmal, en fazla 2 dron; Spor yavaş takip eder, 3 asit havuzu, arada 8'li halka. Mermisi 1,5 birim. Ölünce 12 orb, can ve kalkan paketi. Ortada adı yazar, Bekçi barının yerinde adıyla can barı.
> 0.63: Bekçi numaraları kesinleşti (8.1): Kalkanlı Bekçisi önde ve arkada iki kalkanla (90 can) oyuncudan bağımsız saniyede 55° döner. Çağıran Bekçisi 6 yavruyu etrafında halka hâlinde çağırır, yavrular dönerek kalkan olur; 2'nin altına inince 8 sn'de bir yeniler; Bekçi ölünce yavrular serbest kalır. Prizma Bekçisi 7 sn'de bir 1 sn uyarı, sonra 3 sn saniyede 35° dönen 3 kollu ışın (durur, 0,8 sn'de bir vurur). Düşmanlara yeni hareket çizimleri bağlandı (vurulma, saldırı hazırlığı, ölüm, özel hareketler); boss'lar saldırısına göre kendi karelerini oynatır, Yarışçı 8 yönlü.
> 0.62: Ev ve renk odaları kararlaştırıldı (12.0): tüplerin yerine renkli kablolar ve 1500 orb'luk oda kapıları, her odada tek renkli görev ve boss, anahtarlar, son boss, çocuğun ruhunun kurtarılması; tekrar oynama arcade gibi.
> 0.61: İçerik dağılımı ve tanıtım sırası (9.4): dalga başına yeni şey sınırı, düzen-parça eşleşmesi, çakışma yasakları; 5c yol haritası ve özellik dondurma (PLAN).
> 0.60: Harita parçaları kararlaştırıldı (9.1, yapılacak): kayan bloklar, neon kapılar, renk bariyeri, hız şeritleri, elektrikli zemin.
> 0.59: Şekilli düzenler kararlaştırıldı (9.1, yapılacak): çukur kuralı ve Artı, Çerçeve, Halter, Köprüler, Göller.
> 0.58: Gizli dalga kuralları (9.2): hızlı, elit, kalabalık dalga. Ekranda hiçbir yerde yazmaz, oyuncu hisseder.
> 0.57: Dört yeni özel raund (9.2): elektrik kesintisi, tek renk, kuşatma, bomba yağmuru. Özel raund havuzu 8 türe çıktı.
> 0.56: Bekçiler daha sık ve kendi numaralarıyla (8.1): dalga sonunda 2. dalgadan itibaren 2 Bekçi (her biri %70 can, 6 sn arayla); 3. dalgadan itibaren özel olmayan raundlarda %20 ihtimalle tek Bekçi (%60 can, raundun 6. sn'sinde). Koşucu Bekçisi yavru bırakır, Nişancı Bekçisi tarama ışını atar, Patlayan Bekçisi ölünce patlayan parçalar saçar, Atılan Bekçisi duvardan seker. Kalkanlı, Çağıran ve Prizma'nın Bekçi çizimleri istendi.
> 0.55: Renk boss'ları yenilendi (11.4): Dev (kırmızı), Vezir (mavi), Yarışçı (sarı), Mantar (yeşil); her birinde 3 saldırı ve kendine özgü öfke. Koç, Gözcü, Kovan ve Spor'un eski saldırıları kalktı (Vezir nişanı Gözcü'den aldı).
> 0.54: Boss'ta kombo öldürme yerine boss'a vuruşları sayar: isabet 1 artırır ama en fazla 0,25 sn'de bir (saniyede 4), 1,5 sn vurulmazsa ya da hasar alınca sıfırlanır; yazı boss'un renginde, 25/50/100'de parlar. Sadece görsel.
> 0.53: Kombo yazısı boss sahnesinde de çıkar (ödülsüz).
> 0.52: Kombo yazısı Arcade'de de çıkar (orada ödülsüz, orb çarpanı yok).
> 0.51: Renk serisi göstergesi eski kombonun yerine döndü: üst ortada tek yazı ("x4 KOMBO"), son öldürülen düşmanın renginde, sayı o rengin serisi. Orb sayaçlarının altındaki sayılar ve çubuklar kalktı; basamak atlanınca o rengin orb sayacı parlar.
> 0.50: Renk serisi ayarı: eşikler 8/20/40; sönme ortak (herhangi bir öldürme hepsini canlı tutar, ekranda düşman yokken bekler); seri sayısı ilk öldürmeden görünür, çubuk sonraki basamağa ilerlemeyi gösterir.
> 0.49: Renk serisi her renk için ayrı oldu: hangi silahla olursa olsun öldürülen düşman kendi renginin serisini artırır, kendi rengindeki silahla öldürmek 2 sayar; her rengin çarpanı yalnız o rengin orb'larına uygulanır ve kendi sayacının altında görünür.
> 0.48: Renk serisi (10.1). Düşmanı kendi rengindeki silahla öldürmek seriyi artırır (güçlü tür 2 sayar); 10/25/50'de orb x1,25/x1,5/x2. Canından hasar alınca seri sıfırlanır, kalkanın emdiği vuruş saymaz; 5 sn eşleşen öldürme olmazsa bir basamak düşer. Seri x1,25'ten itibaren orb sayaçlarının altında küçük beyaz çarpan ve sönme çubuğu olarak görünür. Arcade ve boss'ta yok.
> 0.47: Daralan arena yenilendi (9.2). Kenardan gelen beyaz çizgi yerine arenanın kendi neon çevre duvarı, dalganın renginde, içeri kayar; duvarın ötesi karanlık boşluktur, hiçbir şey görünmez. Duvar zararsız ama katı: oyuncuyu ve düşmanları önüne katıp içeri süpürür (hasar yok). Kayarken hafif titrer, ekran hafifçe sarsılır.
> 0.46: Oda çocuk odası olarak yeniden çizilecek (12). Yerleşim ve oynanış aynı, eşyaların kılığı değişir: silah standı çalışma masası, gelişim standı kitaplık, arcade odadaki atari makinesi, çıkış yatak, tüp duvarı duvar rafındaki dört lamba-tüp, portal ortadaki tüplü TV, boss kapısı odanın kapısı. Oda yenilen boss sayısına göre üç aşamada bozulur. Rehber NPC kaset kafalı maskot (1.1).
> 0.45: Oynanışı derinleştirme Parça 4, denge. Düşman canı raund başına %10 yerine %6 artar (30. raundda 3,7 kat yerine 2,6 kat); zorluğun bir kısmı güçlü türlere ve özel raundlara geçti. Zayıf kalan silahlar güçlendi: Bumerang 12 → 15 hasar, 0,6 → 0,55 sn, dönüşte gidişte vurduğu düşmana 1,5 kat vurur; Taramalı 4 → 5 hasar, 1 orb 10 → 14 atış; Buz Tüfeği 8 → 11 hasar, 1 orb 5 → 7 atış; Bomba Atar 25 → 32 hasar. Şimşek değişmedi: tek hedefe en düşük hasarı veriyor, gücü hiç ıskalamamasından geliyor. Güçlü tür oranı ve özel raund ödülü (1,5 kat orb) aynı kaldı.
> 0.44: Oynanışı derinleştirme Parça 3b, güçlü türler (9.2). 3. dalgada %5, her dalga +%5, en fazla %30 (Arcade'de de). Bekçiler ve yavrular güçlü olmaz; Sürü grubunda sadece biri (lider). Güçlü tür nabız gibi atan ince beyaz halkayla tanınır, 1,6 kat can ve 2 kat orb. Özellikleri: Koşucu arkasında 1 sn kalan, değene hasar veren iz; Nişancı 3'lü seri yerine 5'li yelpaze; Patlayan 1,6 kat uzaktan patlamaya başlar, alanı 1,5 kat (fitil boyunca beyaz halkayla gösterilir); Kalkanlı önden ve iki yandan korur, sadece arkadan hasar alır; Atılan arka arkaya 2 kez atılır; Bölünen'in yavruları birer kalkanla doğar; Sürü lideri yakınındaki sürüyü %25 hızlandırır, ölünce sürü 0,6 sn duraksar; Çağıran 4 sn'de bir çağırır, en fazla 5 yavru; Bukalemun renk değiştirince 1 sn %60 hızlı; Yörüngeci ara sıra yön değiştirir, 2'li seri atar; Prizma 4 sn'de bir 0,6 sn uyarılı ışın; Renk Kalkancısı 6 birim menzil ve 5 sn'de bir kendine kalkan; Mayıncı üçgen dizilişte 3 mayın; Işınlanan vardığı anda 4 yöne mermi.
> 0.43: Oynanışı derinleştirme Parça 3a, raund çeşitliliği (9.2). Her raund açık tiplerden 2-3'ünü öne çıkarır (3 kat sık), tip çoksa 1-2'sini hiç getirmez; art arda aynı öne çıkan küme gelmez, Koşucu taban kalır. 2. dalgadan itibaren her dalganın 2-4. raundlarından 1-2'si özel raund olur, ortada sadece adı yazar, düşmanlar 1,5 kat orb düşürür: Bekçi baskını (3-5 Bekçi, canları tek Bekçi'nin %35'i, her biri 8 orb ve tek paket; normal düşman %35), daralan arena (sınır 1,5 sn yanıp söner, 4 sn'de alan ~%60'a iner, dışarıda kalan oyuncu 0,6 sn'de bir hasar alır ve içeri itilir, düşmanlar sadece itilir), açık alan (bloklar kalkar, oyuncu ortaya alınır, düşmanlar her yönden ve daha sık gelir, raund bitince düzen geri gelir), tip istilası (düşmanların %80'i tek bir açık tip, adı tipe göre: "Nişancı istilası"). Güçlü türler Parça 3b'de.
> 0.42: Oynanışı derinleştirme Parça 2, sarı ve yeşil silahların hissi ve Tek Atış. Tek Atış'la ölen düşman hafifçe dağılır. Taramalı her atışta yana kovan fırlatır, ölen düşman delik deşik dağılır. Şimşek artık mermi değil: anında giden zikzak ark (~10 birim, duvarda durur), sıçramalar (2 düşman, 4 birim) de zikzak çizgi, isabette cızırtılı kıvılcımlar, ölen düşman kömürleşip dağılır. Bumerang dönen iz bırakır, ele dönünce parlar; dönüşte gidişte vurduğu düşmana değerse tok vuruş (kısa donma, savurma). Bomba Atar: patlama yarıçapı 1,5 → 2, daha sert geri tepme, uçarken fitili yanıp söner, patlamada düşmanları dışarı savuran büyüyen şok dalgası halkası ve yerde 4 sn yanık izi. Yerde sekmez. Mayın kurulunca küçük tık parlaması verir, patlamada şok dalgası ve savurma. Güdümlü Roket: hasar 15 → 30, yarıçap 1 → 2 (kesin sayılar Parça 4'te), ağır atış, arkasında duman izi, büyük patlama, savurma ve yanık izi. Patlayıcılarla ölen düşmanlar patlamadan dışarı savrulur.
> 0.41: Oynanışı derinleştirme turu başladı (tasarım: `docs/superpowers/specs/2026-12-15-oynanis-derinlesme-design.md`; sıra: silah hissi, raund çeşitliliği ve güçlü düşmanlar, denge). Parça 1, kırmızı ve mavi silahların hissi: her silahın kendi isabet ve öldürme efekti var (`WeaponFx`). Üçlü Atış'ın üç mermisi aynı düşmana değince tok vuruş (kısa donma, güçlü savurma), ölen düşman üç parçaya ayrılır. Pompalı'da düşman saçmanın yönünde parçalanır. Alev'de düşman yanarak erir, yerde kısa süre kor kalır, ateş sürerken ekran hafif titrer. Sniper mermisi ince beyaz iz bırakır, deldiği her düşmanda patlama büyür (3.'sünde ekran sarsılır). Buz Tüfeği mermisi buz kristali saçar, yavaşken ölen düşman buz gibi kırılır. Lazer dengesi: menzil ~9 birim (duvara kadar değil), ilk 3 düşmana tam, sonrakilere yarı hasar, basılı tutunca 0,5 sn'de ısınır (başta %40 hasar), ısındıkça kalınlaşıp parlar, ekran ve silah titrer, ölen düşman ışından ikiye ayrılır. Ateş bırakılınca ısı 0,2 sn korunur, silah değişince sıfırlanır.
> 0.40: Arena duvarları ve zemini çizildi (arena_gen.py: WallBlock, WallFace, WallFrame, FloorA, FloorB), arcade/CRT görünümü. Bloklar dalga renginde çift neon hat, koyu renkli dolgu, yumuşak köşeler ve altında ince ön yüz; çevre duvarı içe bakan üç hatlı bir çerçeve, üstte ön yüzü var. Zemin koyu, 32 piksellik çok sönük dama, karo köşelerinde sönük artı işaretleri. Dalga değişiminde renk geçişi ve parlama eskisi gibi. Boss arenası ve oda henüz eski görünümde. Çizim işleri bundan sonra ayrı bir araçla (Gemini/Antigravity) yapılır, bkz. 14.4.
> 0.39: Menü panelleri sprite oldu (ui_gen.py: UiBezel, UiScreen, UiButton). Duraklatma menüsü, yükseltme standı, silah standı ve boss yenilgi paneli eski bir CRT monitör gibi: dışta gri plastik kasa (altta üç küçük düğme, hoparlör delikleri, beyaz güç ışığı), içte taramalı koyu ekran. Düğmeler ekran üstü yazısı gibi: koyu kutu, ince gri çerçeve; fare üstündeyken beyaz şerit, yazı koyulaşır; basılıyken açık gri. Kasa ve düğmeler 9 dilimli, her boyutta keskin. Boss yenilgi panelinin çerçevesi artık boss renginde değil. Silah standı paneli kasa ekrana sığsın diye 600 x 340.
> 0.38: Can arayüzü yeniden (0.37'deki renkli bloklar ve sinyal çubukları kaldırıldı). Arayüz oyunun dört rengini kullanmaz: beyaz ve gri, sadece hasar ve az can kırmızı. Sol üstte küçük bir TV, ekranında çocuğun yüzü: arada göz kırpar, can azalınca parazitlenir, can %25'in altında karlanır. Yanında beyaz, tarama çizgili, 6 dilimli can barı ve sayısı. Hasarda giden kısım kırmızı-beyaz karlanıp erir, bar bir an sıçrar. Kalkanlar barı saran buz beyazı zırh katlarıdır (kalkan başına bir kat): vuruşta dış kat çatlayıp dağılır, boş kat sönük durur, dolunca kısa parlar. Not: oyunun adı henüz yok, "Dört Tüp" çalışma adıdır.
> 0.36: Arayüz çizimleri Aseprite'a geçti (hud_gen.py): kalp ikonu parıltılı, can barının çizilmiş çerçevesi dolgunun üstünde ve barı 6 dilime bölen çentikleri var; kalkanlar dolu ve boş çizimli; orb sayaçlarında her rengin kendi şekli var (kırmızı üçgen, mavi damla, sarı elmas, yeşil kare), odada ve standlarda da.
> 0.35: Ayrıntı turu: bütün düşman gövdelerine hacim gölgesi (alt ve sağ kenar koyu, yumuşak geçiş). Yürüyüşler 4 kare (adım basarken gövde 1 piksel çöker): Kalkanlı, Renk Kalkancısı, Mayıncı, minyon, Bölünen, Bukalemun, Patlayan. Simetrik düşmanların (Patlayan, Bölünen, Bukalemun, Çağırıcı, Göz kırpan, Prizma) gözleri oyuncuya göre aşağı ya da yukarı bakar. Sırada can barı ve arayüz ikonlarının çizimi.
> 0.34: Yürüyen düşmanların (Koşucu, minyon, Kalkanlı, Mayıncı, Renk Kalkancısı) önden ve arkadan çizimleri eklendi: oyuncuya göre yan, ön ya da arka görünürler (oyuncu gibi 3 yön, sol yan aynası). Kalkanlı arkadan pelerinli görünür, Mayıncı'nın bombası arkadan görünür. Sırada: bütün düşmanlara ayrıntı turu (gölgelendirme, 4 kare yürüme, simetriklerde göz takibi), ardından can barı ve arayüz ikonlarının çizimi.
> 0.33: Bomba Atar, Güdümlü Roket ve mayın düşmana isabet edince ekran belirgin titrer ve çok kısa donar, patlama biraz büyük ve uzun görünür; boşlukta patlayınca hafif titrer. Nişancı ve Yörüngeci'nin namlusu ayrı çizildi, oyuncuya döner ve ateşte geri teper; mermi namlunun ucundan çıkar. Atılan (uzay gemisi) yukarıdan çizildi, gittiği ya da baktığı yöne döner.
> 0.32: Düşmanlar bozuk konsol temasıyla yeniden çizildi (bkz. 14.5): piyon, taret, uzay gemisi, bomba robotu, çift görüntü, palet hatası, UFO, tüplü TV, kasma hayaleti, şövalye, kristal, verici, parazit karesi; Patlayan kaldı. Normal düşmanlar 24x24, güçlüler 32x32, minyon 12x12, Sürü 10x10; çarpışma alanları buna göre büyüdü. Böcek teması kullanılmaz.
> 0.31: Hikâye yönü seçildi: bozuk konsol (bkz. 1.1). Açılışta resimli anlatım, ardından çocuğun sahte odası, anneyle konuşma ve kapıdan konsol dünyasına çıkış; konuşma kutusu; iki NPC (rehber ve önce düşen çocuk). Kamera eski haline döndü (arena 480 x 270, oda 384 x 216). Düşmanlar yeniden çizilecek: normal düşmanlar 24x24 (karakter boyu), güçlüler 32x32, kalabalık gelenler küçük; Patlayan kalır. Boss'lar da hikâyeye göre yeniden çizilecek. Silah tepmesi sertleşti (keskin nişancıda en çok), Bomba Atar, Güdümlü Roket ve mayın patlarken ekran hafif titrer (atarken değil). Seçili silah kartı renginde dolup parlar; dash ikonu silahın rengini alır. Oyuncunun kalkanı gövdenin ortasında, çizilmiş baloncuk. Sonraki çizim işleri: orb ikonları (renk başına şekil), can barı ve kalkan ikonları, menü panelleri, sade zemin ve duvarlar (göz yormayan, devre kartı deseni yok).
> 0.30: Beş boss'un Aseprite taslakları oyunda (48x48): Koç (bekleme, hücum, sersemleme), Gözcü (bekleme, nişan), Kovan (bekleme, kapaklar açık), Spor (bekleme, püskürtme), Çekirdek (bekleme, saldırı, aşama değişiminde bozulma). Boss saldırırken saldırı çizimine geçer. Çekirdek'in etrafındaki dönen halka kalır, içteki baklava kalktı.
> 0.29: Kamera 1,5 kat yakın: arenada, boss'ta ve odada 320 x 180 piksel (karakterler daha büyük görünür). Güdümlü Roket'in çizimi omuzda uzun tüp oldu, silahlara küçük detaylar eklendi. Kalan 10 düşmanın Aseprite taslakları oyunda (Bölünen, Sürü, Kalkanlı, Çağıran, Bukalemun, Yörüngeci, Prizma, Renk Kalkancısı, Mayıncı, Işınlanan). Editörde Play hep odadan başlar.
> 0.28: Test notlarından: ESC menüsünde CRT ayarı ve oyunu sıfırlama kalktı (CRT hep açık), ses ayarı menünün altında ayrı bölümde. Odada cüzdan üst ortada. Boss arenasında sütun yok. Alev Püskürtücü güçlendi (hasar 4, menzil ~7,5 birim, itmez, 1 orb = 25 atış). Orb değerleri yarıya indi (1/2/5/12). İlk dalgalar zorlaştı (raund 1'de 10 düşman, 0,9 sn aralık, 3. raunddan sonra güçlenme). Çağıran 6 sn'de bir çağırır, aynı anda en fazla 3 küçük koşucusu olur. Küçük koşucu artık Koşucu'nun çiziminde (orb'la karışmaz). 13 silahın ve ilk 4 düşmanın (Koşucu, Nişancı, Patlayan, Atılan) Aseprite taslakları oyunda. Taslak üreticileri `Tools/aseprite/` altında.
> 0.27: Hikâye eklendi (bkz. 1.1): konsolun içine düşen çocuk eve dönmeye çalışır. Bakış açısı hafif önden, oyuncu 16x24 (bkz. 14.1). Oyun içi karakter atkılı, iri kafalı bir figür; atkı elindeki silahın rengini alır. Çizim planı: Claude Code taslak çizer, kullanıcı Aseprite'ta düzeltir; glitch yaratığı teması, 7 aşamalı çizim listesi (bkz. 14.4-14.5). Oyuncunun ilk taslağı (`Assets/Art/Aseprite/Player.aseprite`) oyunda.
> 0.26: Boss'ta ölünce "Tekrar dene / Odaya dön" seçimi, 3 sn'de seçilmezse odaya dönüş.
> 0.25: Duraklatma menüsünde arenada ve boss savaşında "Odaya dön".
> 0.24: Renk boss'una temel silah ve o rengin açık bütün silahlarıyla girilir (tuşlar 1-4). Spor sadeleşti: 2 havuz, mayın ve Koşucu yok.
> 0.23: Oyun bitince beş boss da her zaman açık.
> 0.22: Boss yapay zekası: engelin etrafından dolaşma, mesafe tutma, görüş kontrolü, duruma göre saldırı seçimi; Koç tahminli hücum ve sersemleme, Gözcü görüşlü ışınlanma, Kovan çevrede dönme ve önüne dron, Spor kaçış yollarına havuz.
> 0.21: Dolu tüplerin boss'larına ve açılmış Çekirdek'e istenince tekrar girilebilir.
> 0.20: Dört renk boss'u (Koç, Gözcü, Kovan, Spor): tüp dolunca açılır, yenilince tüp mühürlenir; dördü de mühürlenince Çekirdek açılır. Kapıda Q ile boss seçilir. Boss arenasının duvarları boss'un renginde. Temel silah her boss'a tam vurur. Silah standında sekmeler üstte, tura götürülenler altta.
> 0.19: Oda 26x16'ya büyüdü, kamera takip ediyor. Tezgâh, arcade dolabı, güç paneli, portal platformu çizimleri. Tüplerden boss kapısına doldukça yanan kablolar.
> 0.18: Silah standı renk sekmeleri ve ikon kartlarıyla yeniden düzenlendi, tura götürülenler üstte. Boss barı sağdan sola azalır. Alev Püskürtücü ikonu yukarı yanan alev.
> 0.17: Düşman yapay zekası (kuşatma, saldırı sırası, vur-kaç, mermiden kaçma, nişancı yer değiştirir), 2-3 yönden paket hâlinde doğma, daha çok geri tepme ve %20 daha çok can. Oyuncu hasar alınca karakter titrer, ekranda CRT bozulması.
> 0.16: Daha az düşman (6 + 3 x (r-1)) ama tam can, %10 daha hızlı ve daha çok hasar (temas 15, mermi 10). Düşmanlar vurulunca daha çok savrulur. Düşmanlar duvara takılmaz (yol haritası). Standlarda ipucu ("E: Weapons", "E: Upgrades"), rekor yazıları kaldırıldı.
> 0.15: Boss çok daha güçlü: aşama başına 6000 can, mermisi 24, teması ve mayını 36, ışını 40 can. Önce arenada kasılmak gerekir.
> 0.14: Boss'un her rengine sadece o rengin silahı vurur; boss saldırıları zorlaştı, sarı sarmal kolaylaştı. Oyuncu daha az dayanıklı (en fazla 150 can, kalkan sadece dalga sonunda dolar, temas ve patlama hasarı arttı). Gelişim standında ikonlar, silah standında sadece renk adları.
> 0.13: Boss arenası 36x22 ve kamera takipli, duvarları faz rengine göre değişir. Neon mermiler, daha canlı duvarlar ve can barı, raund ilerleme çizgisi, büyük atılma göstergesi, Pompalı ~9,5 birim. Odada rekor yazısı yok.
> 0.12: Oyun dili İngilizce (Türkçe seçilebilir). Can sistemi: 100 can ve tek bar, türe göre hasar, temasta geri itilme, dalga sonu %20 can, can ve kalkan paketleri. Normal düşmanların canı %25 düştü, Atılan 11 birim atılır. Pompalı menzili ~8 birim ve daha sert, Buz birikintisi 1,8 birim. İsabet kıvılcımı, ölüm parçaları, değişken ses perdesi. Menüler duvar stilinde, atılma göstergesi yenilendi, tüp sayıları sadece yaklaşınca.
> 0.11: 10 arena düzeni (karışık sıra), dalgaya göre değişen duvar rengi. Kalkanlı'nın kalkanı kırılabilir, Buz Tüfeği buz birikintisi bırakır. Pompalı daha çok hissettirir, Bumerang ve Alev'in menzili uzadı. Oda menüleri ve arena HUD'u yeniden düzenlendi, atılma dairesi ve silah ikonları eklendi.
> 0.10: Arena düzeni her dalga sonunda değişir. Kalkanlı'nın kalkanı yavaş döner. Tura her renkten bir silah götürülür (2 yerine 4 renkli silah, tuşlar 1-5). Oyun başında sadece Tek Atış açıktır.
> 0.8: Üçlü Atış güçlendi. Mermi kuralı değişti: bir orb her dalgada aynı sayıda atış verir. Nişancı ve Atılan daha tehlikeli. 0.7'nin bütün parçaları kodlandı.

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
| Oda (hub) | Çocuğun kendi odasının sahte kopyası; çocuk ilk başta hâlâ evde olduğunu sanır |
| Odanın kapısı | Konsolun dünyasına çıkış (arena) |
| Düşmanlar | Virüsün bozduğu oyun karakterleri, robotlar ve donanım parçaları (siluetleri davranışlarını anlatır, bkz. 14.5) |
| Dört tüp | TV'nin dört tüpü; orb yükledikçe tüpler yeniden yanar |
| Renk boss'ları (Dev, Vezir, Yarışçı, Mantar; 0.55) | Virüsün bozduğu eski oyunların karakterleri; her biri bir tüpü ele geçirmiş |
| Çekirdek | Virüsün kendisi, konsolun işlemcisine yerleşmiş; yenilince çıkış açılır |
| Portal | TV ekranının içi; eve dönüş yolu |
| Pixel art ve CRT ekran | Oyunun eski bir konsolun içinde geçmesinin doğal sonucu |

**Açılış akışı (0.31):**
1. **Resimli anlatım:** 4-6 sahne, 320x180 piksel çizim; her sahnede hafif hareket (yavaş yaklaşma, karlanma) ve altında kısa yazı. Çocuk konsolu tüplü TV'ye bağlar, ekran parlar, içine çekilir. Atlanabilir; ilk açılışta kendiliğinden oynar, sonra menüden izlenebilir.
2. **Sahte oda:** Çocuk kendi odasında uyanır. Her şey normal görünür ama ufak tuhaflıklar vardır: pencere pikselli, TV karlı, bazı eşyalar titrer.
3. **Anne:** Ekran dışından anne seslenir; çocuk cevap verir, anne duymaz.
4. **Kapı:** Çocuk kapıyı açar, dışarıda konsolun dünyası vardır. İlk arena aynı zamanda tutorial'dır.
5. Her koşudan sonra sahte odaya dönülür; hikâye ilerledikçe oda daha çok bozulur.
6. **Final:** Çekirdek yenilince gerçek odaya dönülür, anne kapıyı açar, TV kapanır.

**Konuşma:** Altta yazı kutusu, konuşanın küçük yüz resmi, tuşla ilerler.

**NPC'ler (0.31, ayrıntıları sonra):**
- **Rehber:** Konsolun içinde yaşayan, virüsten kaçmış eski bir oyun karakteri (bir kartuşun maskotu). Tutorial'ı anlatır, boss'lar hakkında ipucu verir. **Görünüş (15 Aralık 2026):** kafası küçük sarı bir kaset olan maskot; kasetin yarım yırtık, dört renk şeritli etiketi yüzüdür. Çocuğun taktığı sarı kasetten çıkmış gibi durur. Bilinen hiçbir oyun karakterine (örneğin kasketli, bıyıklı tesisatçı) benzemez.
- **Önce düşen çocuk:** Çocuktan önce konsola düşmüş başka bir çocuk. Hikâyenin duygusal tarafını taşır.

Giriş ve final çizimleri oyun içi çizimlerden sonra yapılır.

---

## 2. Ana döngü

1. **Oda (hub):** Oyun doğrudan odada açılır, ayrı bir giriş menüsü yoktur. Oyuncu silah standında silah açar, geliştirir ve tura her renkten götüreceği silahı seçer. Gelişim standında can, hız, atılma, çekim ve kalkan alır. Cüzdandaki orb'ları dilediği tüpe elle yükler. Sonra portala girer.
2. **Arena:** Rastgele bir arena düzeninde raundlar başlar. 5 raund bir dalgadır. Raundlar ilerledikçe düşmanlar çoğalır, güçlenir, yeni tipler eklenir ve düşen orb'ların değeri büyür. Oyuncu renkli silahlarına orb harcar. **Arenada yükseltme seçimi yapılmaz.**
3. **Dalga sonu:** Her dalganın son raundunda bir Bekçi çıkar. Dalga bitince ekranda "1. DALGA TAMAM" yazar ve çıkış kapısı açılır. Oyuncu ya çıkar ya da devam eder.
4. **Tur sonu:** Kapıdan çıkarsa elindeki bütün orb'ları, ölürse %30'unu cüzdanına götürür.
5. **Gelişim ve boss:** Cüzdandaki orb'lar ya standlarda harcanır ya da tüplere yüklenir. Tüpe giren orb geri çıkmaz. Dört tüpün dördü de 1500'e dolunca odanın arka duvarındaki boss kapısı açılır.
6. **Oyun sonu:** Final boss yenilince bitiş ekranı gelir ve odadaki arcade masası açılır.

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
| E | Portal, boss kapısı, standlar, çıkış masası ve arcade masasıyla etkileşim |
| E (tüpün önünde, basılı tut) | Cüzdandan o tüpe orb yükleme |
| Fare (stand ekranlarında) | Satın alma ve silah seçme |
| Esc | Duraklatma / açık paneli kapatma |

Unity'nin yeni Input System paketi kullanılır.

---

## 4. Kazanma ve kaybetme

- **Çıkış kapısından çıkmak:** Elde kalan bütün orb'lar cüzdana gider.
- **Arenada ölmek:** Elde kalan orb'ların her renkte %30'u cüzdana gider (yukarı yuvarlanır). Açılmış silahlar, yükseltmeler ve tüplere yüklenmiş orb'lar kaybolmaz.
- **Boss'a yenilmek:** Tüpler dolu ve kapı açık kalır, oyuncu güçlenip tekrar dener. Tekrar denemek bedavadır.
- **Kazanma:** Final boss yenilince bitiş ekranı gösterilir, sonra oyuncu odaya döner ve arcade modu açılır.

---

## 5. Oyuncu

| Özellik | Başlangıç değeri |
|---|---|
| Hareket hızı | 5 birim/sn |
| Can | 100 (Can gelişimi seviye başına +10, en fazla 150) |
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

### 7.2 Silah standı: silah geliştirmeleri (her silah için ayrı, silahın renginden)

| Geliştirme | Seviye 1 | Seviye 2 | Seviye 3 | Etki |
|---|---|---|---|---|
| Hasar | 50 | 200 | 600 | Seviye başına +%25 hasar |
| Atış hızı | 50 | 200 | 600 | Seviye başına atış aralığı -%12 |
| Verim | 150 | 500 | — | Seviye başına orb başına %50 daha fazla atış (renkli silahlar) |

Tek Atış'ın geliştirmeleri her renkten eşit ödenir: seviye 1 her renkten 15, seviye 2 her renkten 60, seviye 3 her renkten 180.

### 7.3 Gelişim standı

| Yükseltme | Renk | Seviyeler | Maliyetler | Etki |
|---|---|---|---|---|
| Can | Kırmızı | 5 | 80 / 200 / 400 / 800 / 1500 | Seviye başına +10 can (en fazla 150) |
| Hız | Yeşil | 3 | 100 / 300 / 700 | Seviye başına +%10 hareket hızı |
| Çekim | Sarı | 3 | 60 / 200 / 500 | Seviye başına orb çekim yarıçapı +0,5 birim |
| Atılma | Mavi | 2 | 150 / 500 | Seviye başına atılma beklemesi -0,15 sn |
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
- Tipine göre bir ek saldırısı vardır: Koşucu Bekçisi kısa atılmalar yapar, Nişancı Bekçisi 5'li yelpaze atar, Patlayan Bekçisi giderken mayın bırakır, Atılan Bekçisi üst üste 3 kez atılır.
- **Bekçi numaraları (0.56):** Koşucu Bekçisi 3,5 sn'de bir arkasına yavru Koşucu bırakır (aynı anda en fazla 4). Nişancı Bekçisi 6 sn'de bir durur, gideceğin yerin bir yanından öbürüne 80° tarayan ışın atar (0,7 sn başlangıç çizgisi yanıp söner, 0,9 sn tarar, duvarda durur, tarama başına bir kez 24 hasar). Patlayan Bekçisi ölünce 6 parça saçar, parçalar düştüğü yerde 1 sn yanıp sönüp patlar (1,3 birim). Atılan Bekçisi atılırken duvara çarparsa seker ve atılmaya devam eder (atılma başına 2 sekme).
- Ekranın üstünde Bekçi'nin can barı görünür.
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
- **Dalga:** 5 raund bir dalgadır (raund 1-5: 1. dalga, 6-10: 2. dalga...).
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

### 9.4 Doğma kuralları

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
- **Cüzdan:** Harcanabilir orb. Standlardaki satın almalar buradan ödenir.
- **Tüpe yükleme:** Odada bir tüpün önünde E basılı tutulunca cüzdandan o tüpe orb akar. Akış hızlanır (ilk saniye saniyede 10, sonra artarak saniyede 200'e kadar). Tüpe sadece kendi rengindeki orb girer. Tüpe giren orb geri çıkmaz. Hedef 1500'dür, dolunca akış durur.
- **Dolan tüp** parlar ve boss kapısının üstündeki 4 ışıktan kendi rengindekini yakar. Dört ışık da yanınca kapı açılır.
- **Tur özeti:** Odaya dönüşte portaldan cüzdana akan orb'lar, her renk için "+X" yazısı, altında "Kaçtın: bütün orb'lar senin" ya da "Öldün: orb'ların %30'u kaldı" ve "3 dalga tamamladın" yazar (hiç dalga bitmediyse "İlk dalga tamamlanmadı"). En iyi dalga odada gösterilir.
- **Denge hedefi:** İyi bir tur (3. dalganın sonunda kaçmak) renk başına yaklaşık 1000-1300 orb getirir. Dört tüpün dolması harcamalarla birlikte boss kapısını yaklaşık 45-60 dakikada açsın. Sayı oynanış testine göre ayarlanır.

---

## 11. Boss'lar ve arcade

Dört renk boss'u ve final boss Çekirdek vardır (0.20). Sayılar taslaktır, oynanış testinden sonra ayarlanır.

### 11.1 Boss kapısı ve arena

- Boss kapısı odanın arka (alt) duvarının ortasındadır. Üstünde 4 renk ışığı vardır. **Bir tüp dolunca o rengin boss'u açılır** (ışığı yanıp söner); boss yenilince o tüp **mühürlenir** (ışığı sabit yanar, tüp nabız atmak yerine sabit ve parlak yanar). Açık boss varsa kapı açıktır: ipucu girilecek boss'un adını kendi renginde yazar ("E: GÖZCÜ"), birden fazla açık boss varsa "Q: değiştir" ile seçilir. Boss'ların sırasını oyuncu seçer. **Dört tüp de mühürlenince Çekirdek açılır.** Tüp dolduktan sonra o boss'a **istenince tekrar girilir** (mühürlü olsa da, 0.21); Çekirdek de açıldıktan sonra hep açıktır. **Oyun bitince (Çekirdek yenilince) beş boss da her zaman açıktır** (0.23). Kapı ilk olarak henüz yenilmemiş bir renk boss'unu seçer, yoksa Çekirdek'i; Q sırayla renkleri ve Çekirdek'i dolaşır.
- **Boss arenası:** 36 x 22 tile (kaçacak yer olsun diye ekrandan biraz büyük), kamera oyuncuyu takip eder. İçeride engel yoktur (0.28: sütunlar boss'un hareketini bozuyordu). Duvarlar normal arenadaki gibi neondur ve **boss'un renginde yanar**; Çekirdek her renge geçtiğinde o renge dönüp kısa bir an parlar.
- Boss'a tura götürülen silahlarla girilir. **Boss savaşında renkli silahların mermisi sınırsızdır** (güç tüplerden gelir). Orb düşmez.

### 11.2 Final boss (çalışma adı: Çekirdek)

- 48x48, arenanın ortasında. Dört aşaması vardır, her aşamada bir renge bürünür: kırmızı, mavi, sarı, yeşil. Her aşama 6000 can (toplam 24.000). Boss bir duvardır: tam gelişmiş bir silahla bir aşama ~40 sn, gelişmemiş silahla birkaç dakika sürer, bu sürede boss'un ağır hasarı gelişmemiş oyuncuyu öldürür. Boss'u geçmek için önce arenada orb kasıp silahları ve canı geliştirmek gerekir.
- **Hasar:** Her aşamada o rengin silahı (1,5 kat) ve **temel silah (Tek Atış, tam hasar)** vurur; diğer renkli silahlar engellenir. Turda o renkte silah yoksa savaş kilitlenmesin diye diğer her şey %50 vurur. Aşama başındaki yazı bunu söyler ("Sadece KIRMIZI silah vurur"). Boss mermisi 24 can, teması ve mayını 36, ışını 40.
- **Aşama değişimi:** 1,5 sn beyaz parlar ve dokunulmaz olur, sonra yeni rengine geçer. Ekranın ortasında aşamanın rengi yazar.
- **Saldırılar** (hepsi uyarılı, bkz. 8):
  - **Kırmızı:** Uyarı çizgisiyle (0,5 sn) oyuncuya 3 kez hücum eder, her hücumun sonunda oyuncuya 5'li yelpaze atar; ardından etrafına 14 mermilik halka.
  - **Mavi:** 3 ince ışının yerini 0,8 sn çizgiyle gösterir, sonra ışınları 3,5 sn ateşler, ışınlar döner. Bu sırada 0,7 sn'de bir oyuncuya tek mermi atar.
  - **Sarı:** 3 kollu, seyrek, dönen mermi sarmalı (kollar arasında geniş boşluk).
  - **Yeşil:** 6 sn'de bir arenaya 9 mayın saçar; 3,5 sn'de bir 3 Koşucu çağırır ve etrafına yavaş 10'lu halka atar.
- Üstte boss'un can barı, aşama renklerine bölünmüş. İlk aşama (kırmızı) en sağdadır: bar bütün olarak sağdan sola azalır.
- **Yenilince:** Beyaz bir patlama, bitiş ekranı ("Dört Tüp tamamlandı", toplam oynama süresi), ardından odaya dönüş. Arcade masası açılır.
- **Yenilirse (0.26):** Ortada küçük bir panel (0.39'dan beri monitör kasalı) çıkar: "Tekrar dene" (aynı boss baştan başlar) ve "Odaya dön (3)". 3 sn içinde seçilmezse odaya dönülür (geri sayım düğmede yazar). Tüpler dolu ve kapı açık kalır. Renk boss'larında da aynıdır.
- Boss'u yenmek kalıcı bir güç vermez.

### 11.4 Renk boss'ları (0.20)

- Her renk boss'u tek aşamalıdır, 48x48 kendi çizimi vardır, 9000 can. Bütün savaş boyunca kendi rengindedir; can barı tek parça ve üstünde boss'un adı yazar. Açılışta ortada adı ve kuralı yazar ("KIRMIZI silah ve Tek Atış vurur").
- **Silahlar (0.24):** Renk boss'una tura götürme seçimiyle değil, **temel silah ve o rengin açık bütün silahlarıyla** girilir (3'ü de açıksa 3'ü, 2'si açıksa 2'si). Tuşları sırayla 1 (temel silah), 2, 3, 4.
- **Hasar:** Kendi rengindeki silah (1,5 kat) ve temel silah vurur. O renkte açık silah yoksa sadece Tek Atış'la savaşılır (açılış yazısı bunu söyler).
- **Öfke:** Canı yarıya inince bir kez beyaz patlar ve öfkelenir: saldırıları %35 sıklaşır ve çoğalır.
- **Yenilince:** Patlama, o rengin tüpü mühürlenir (zaten mühürlüyse bir şey değişmez), odaya dönülür. **Yenilirse:** odaya dönülür, boss açık kalır.
- **Renk boss'ları yenilendi (0.55):** Her boss eski bir oyunun virüsle bozulmuş karakteri, kendi sınıfında 3 saldırı ve kendine özgü öfke. Saldırılar sırayla ya da duruma göre seçilir, aynısı üst üste gelmez. Ayrıntılar: `docs/superpowers/specs/2026-12-16-boss-yenileme-design.md`.
- **Dev (kırmızı, dövüş oyunu devi):** **Hücum:** uyarı çizgisiyle gideceğin yere duvara kadar koşar (3 kez), çarptığı yerden 13'lü şok dalgası; son hücumda duvara çarparsa 1,1 sn sersemler. Yolu çok kısaysa (duvara dayalı) hücum yerine yere vurur. **Yere vurma:** zıplar (yerde iniş dairesi), gideceğin yere iner, 18'li halka. **Kombo:** 4,5 birimden yakındaysan 3 yumruk: her biri önce koni şeklinde yanıp söner, sonra 5'li mermi yelpazesi. **Öfke:** hücumlar ikişer gelir (2 çift; ikincinin uyarısı kısa), sersemleme 0,75 sn.
- **Vezir (mavi, bozuk satranç oyunu):** Savaşta zemin sönük bir satranç tahtası olur (2x2 birim kareler). **Hamle:** seni gören, 6-12 birim uzaktaki bir kareye ışınlanır (gideceği kare yanıp söner). **Çizgi ateşi:** düz ve çapraz 8 yönde çizgiler yanıp söner, sonra delici ışın olur (duvarda durur, boss ışını hasarı). **Nişan:** Gözcü'den kalan izleyen nişan ve kalın ışın (sütun arkasına saklanırsan iptal). **Öfke:** 2 piyon çağırır: piyon baktığı yöne 2 birimlik adımlarla yürür, duvarda döner, 3 sn'de bir önüne ışın atar; ölen piyonun yerine 10 sn sonra yenisi gelir (en fazla 2). Çizgi ateşi 22,5° kaymış ikinci setle gelir, nişan 3'lü yelpaze.
- **Yarışçı (sarı, yarış oyunu arabası):** Hep sürer, yönü yumuşak döner. **Tur:** arenanın %70'i ovalinde tur atar, arkasında 3 sn kalan elektrik izi (dokunana hasar). **Hücum:** durur, egzozu parlar, gideceği çizgi yanıp söner; düz çizgide duvara kadar gider, çarpınca 0,8 sn sersemler. **Drift:** yerinde 540° döner, iki yanından seri mermi savurur (yakındaysan öne geçer). **Öfke (nitro):** iz 5 sn kalır, hücum arka arkaya iki kez.
- **Mantar (yeşil, platform oyunu canavarı):** **Zıplama:** havaya kalkar (havadayken vurulamaz), yerde gölgesi seni izler ve büyür, son 0,5 sn kilitlenip yanıp söner; iner (yakındaysan 40 hasar), çevresine 4 asit havuzu. **Spor topları:** 5 top senin çevrene yavaşça süzülür, 2 sn sonra ya da sana değince patlayıp küçük havuz bırakır. **Sarmaşık duvarı:** biri gittiğin yönün önünde, biri seninle boss arasında iki şerit; yanıp söner, sonra 4 sn kalır, içindeyken yarım saniyede bir 12 hasar. **Öfke:** üç zıplama art arda.
- **Çizimler:** Yeni boss çizimleri Antigravity'den gelecek; gelene kadar eski çizimler kullanılır.
### 11.5 Boss hareketi (0.22)

- Bütün boss'lar (Çekirdek dahil) engelin etrafından dolaşır: önlerini gövde genişliğinde yoklar, kapalıysa 30'ar derece yana döner; yine de ilerleyemezlerse yarım saniye yana kaçarlar.
- Seni göremiyorlarsa (sütun arkası) sütunun etrafından yaklaşırlar. Renk boss'ları her turda duruma (mesafe, görüş, dron sayısı) bakıp saldırı seçer, aynı saldırıyı üst üste yapmaz.

### 11.3 Arcade modu

- Odanın sağındaki arcade masası boss yenilene kadar kilitlidir, üstünde kilit görünür.
- E ile girilir. Silah standındaki tura götürme seçimiyle normal arenaya girilir: rastgele düzen, raundlar, dalgalar, Bekçi.
- Renkli silahların mermisi sınırsızdır. Orb düşmez, cüzdana bir şey gitmez, dalga bonusu ve çıkış kapısı yoktur. Dalga bitince 4 sn ara, sonra yeni harita ve sonraki dalga. HUD'da orb sayaçlarının yerinde "ARCADE · En iyi: ..." yazar.
- Standlardan alınan bütün yükseltmeler arcade'de de geçerlidir.
- Tur ölünce ya da duraklatma menüsünden "Odaya dön" ile biter. Odaya dönünce ortada ulaşılan raund yazar. Normal modun en iyi rekoru arcade'den etkilenmez.
- **Arcade rekoru:** Ulaşılan en yüksek raund kayda yazılır ama şimdilik hiçbir yerde gösterilmez (rekor ve istatistiklerin yeri henüz belli değil). Masanın ipucu sadece "E: Arcade".

---

## 12.0 Ev ve renk odaları (0.62, karar; 5d'de yapılacak, aşağıdaki eski oda tasarımının yerine geçer)

- **Ev:** Tek oda yerine konsolun içindeki evin kopyası. Başlangıç çocuğun odası; ortasında TV.
- **Kablolar:** TV'den dört renkli kablo çıkar, her biri kendi renginin odasının kapısına kadar uzanır (oyuncu nereye gideceğini kablodan görür).
- **Kapılar:** Her renk odasının kapısı o rengin 1500 orb'u verilince açılır (eski dört tüpün yerine).
- **Genel arena:** TV'den girilen bugünkü arena (bütün renkler, dalgalar, raundlar) orb toplamak için kalır.
- **Renk odası görevi:** Kapı açılınca odada bir obje (portal, tüp vb.) olur; onunla etkileşince o rengin görevi başlar: bugünkü dalga/raund düzeni, ama **düşmanların hepsi o renkte ve sadece o rengin silahlarıyla savaşılır** (karışık renk yok, odaya özel ek kural yok; kullanıcı kararı). Sonunda o rengin boss'u.
- **Anahtar:** Renk boss'u yenilince o odanın anahtarı alınır. Dört anahtar toplanınca son boss açılır.
- **Son:** Son boss yenilince içeride kalan çocuğun ruhu kurtarılır, konsol normale döner, bitiş.
- **Tekrar oynama:** Bir rengin boss'u yenildikten sonra (ya da oyun bitince) o odadan "sadece boss", "sadece o rengin dalgaları" ve o rengin arcade'i oynanabilir. Bunlar arcade gibi çalışır: orb ya da ilerleme vermez.
- **Açık sorular:** Renk görevinde boss'tan önce kaç dalga? Son boss Çekirdek mi, çocukla bağlantılı yeni bir şey mi? Ev kaç odalı, odalar nasıl dizilir? Standlar (silah, gelişim) nerede durur?

## 12. Oda (hub)

- **Boyut:** 26 x 16 tile, ekrandan büyük; kamera oyuncuyu takip eder (odada fareye kayma yok).
- **Yerleşim (0.19):**
  - **Üst:** tüp duvarı. 4 tüp (soldan sağa kırmızı, mavi, sarı, yeşil), her birinin arkasında ızgaralı bir güç paneli.
  - **Sol, atölye:** silah tezgâhı (üstünde iki silah), altında gelişim tezgâhı (üstünde dört renk çubuklu monitör).
  - **Sağ:** arcade dolabı (mor başlık, ekran, kol ve düğmeler), altında çıkış masası (üstünde disket).
  - **Orta:** portal, kenarında dört renk ışığı olan yuvarlak bir platformun üstünde. Oyuncu portalın önünde başlar.
  - **Alt:** arka duvarın ortasında boss kapısı.
- **Kablolar:** Her tüpten boss kapısının kendi renk ışığına yerde bir kablo uzanır, portal platformunun etrafından dolaşır. Kablo sönükken rengin koyusudur; tüp doldukça kendi renginde kapıya doğru yanar (yükleme sırasında akarak ilerler), yanan kısmın üstünden kapıya doğru parlak atımlar akar. Dört kablo da kapıya ulaşınca kapı açıktır.
- **Çizimler:** Tezgâhlar, dolap, paneller ve platform koddan üretilen sade piksel çizimlerdir (sabit oda paleti); aynı adla Aseprite'ta yeniden çizilebilir.
- **Çocuk odası (0.46):** Oda, 80'ler-90'lar Türkiye'sinde bir çocuk odasının sahte kopyası olarak çizilir. Yerleşim ve oynanış yukarıdaki gibi kalır, eşyalar kılık değiştirir:

| Oyunda | Odada |
|---|---|
| Silah standı | Çalışma masası, üstünde silahlar |
| Gelişim standı | Kitaplık, rafında dört renk çubuklu küçük monitör |
| Arcade masası | Odadaki atari makinesi |
| Çıkış masası | Yatak (yatınca kaydedilir) |
| Tüp duvarı | Üst duvardaki rafta dört lamba-tüp (tüplerin dolgusu koddan) |
| Portal | Odanın ortasında, yerde duran tüplü TV; ekranı arenaya açılır |
| Boss kapısı | Odanın kapısı, üstünde dört renk ışığı |
| Kablolar | Yerde uzatma kabloları |

  Zemin halı ve parke, duvar kâğıdı, duvarda poster ve pencere. Karanlık oda, ışık TV'den, lambalardan ve pencereden gelir. Dönemin havası verilir, gerçek marka kullanılmaz.
- **Bozulma (0.46):** Oda yenilen renk boss'u sayısına göre üç aşamada bozulur. 0 boss: neredeyse normal, sadece pencere pikselli ve TV karlı. 1-2 boss: poster titrer, duvarda pikselli çatlaklar, halının kenarı dağılır. 3-4 boss: duvardan parçalar eksik, arkasında neon boşluk, eşyaların renkleri kayar. Çekirdek yenilince final sahnesinde gerçek odaya dönülür.

```
     [panel+tüp][panel+tüp][panel+tüp][panel+tüp]
        |   ┌──┘          └──┐   |
 [silah     |   |                |   |     [arcade
  tezgâhı]  |   |   ( portal )   |   |      dolabı]
            |   |                |   |
 [gelişim   |   |     oyuncu     |   |     [çıkış
  tezgâhı]  |   └──┐          ┌──┘   |      masası]
            └────┐ |          | ┌────┘
 ═══════════════[ boss kapısı ]═══════════════
```

- **Çıkış masası:** E ile oyun kaydedilir, ekran kararır ve "Kaydedildi. Sekmeyi kapatabilirsin." yazar. Bir tuşa basınca odaya geri dönülür. Tarayıcı oyunu kendini kapatamaz; bilgisayara indirilen sürümde oyun gerçekten kapanır.
- **Etkileşim:** Oyuncu bir nesneye 1 birim yaklaşınca üstünde "E" işareti belirir. Tüpün önünde "E basılı tut: yükle" yazar.

---

## 13. Arayüz

- **Arena HUD:**
  - Üstte 30 piksel, koyu, altında ince çizgi olan bir şerit; üst HUD'un hepsi (can, kalkan, raund, orb'lar) bu şeridin dikey ortasında durur. Odada da aynı şerit var.
  - Sol üstte küçük TV (ekranda çocuğun yüzü), yanında beyaz dilimli can barı ve sayısı; kalkanlar barı saran zırh katları (0.38).
  - Sol altta, köşeden biraz içeride atılma göstergesi (34 piksel, ikon 2 kat): duvar stili koyu daire, ince halka ve beyaz ikon. Space'e basınca halka boşalır, saat yönünde dolar, dolunca kısa bir an parlayıp büyür.
  - Sağ üstte eldeki orb değeri (4 renk, her birinin önünde kendi şekliyle ikon: kırmızı üçgen, mavi damla, sarı elmas, yeşil kare; sabit aralıklı). Ateş edilen rengin sayısı harcanınca kısa bir an parlar.
  - Üst ortada "DALGA 2 · RAUND 3/5", altında ince bir ilerleme çizgisi: düşman öldükçe dolar (sayı yazmaz), raund arasında kapı renginde. Bekçi varken şeridin altında onun can barı. Arcade'de orb sayaçlarının yerinde, tek satırda "ARCADE · En iyi: ...".
  - Ekran dışı düşman okları üst şeridin, silah kartlarının ve atılma dairesinin üstüne binmez.
  - Altta geçen süre.
  - Sağ altta silah kartları (5 kart). Her silahın koddan çizilmiş 10x10 ikonu kartta 2 kat büyür (saçma öbeği, nişangâh, kar tanesi, şimşek, bumerang, roket...).
  - Ekran kenarında ekran dışındaki düşmanların ve kapının okları.
- **Dalga yazıları:** Sadece dalga başında ("2. DALGA", altında "Orb değeri: 3") ve sonunda ("1. DALGA TAMAM", altında bonus) ekranın ortasında büyük yazı çıkar, 2 sn'de söner. Raund geçişlerinde sadece üstteki sayaç değişir ve kısa bir an parlar. Raund aralarında kalan düşman sayısı gizlenir.
- **Kombo:** Renk serisinin göstergesidir (10.1): üst ortada son öldürülen düşmanın renginde "x5 KOMBO".
- **Can barı (0.38):** Beyaz, tarama çizgili, 6 dilimli bar, yanında can sayısı; arayüz oyunun dört rengini kullanmaz. Hasar alınca giden kısım kırmızı-beyaz karlanır, kısa bekleyip erir, bar bir an sıçrar ve TV parazitlenir. Can %25'in altındayken bar ve sayı kırmızı, TV karlı.
- **Silah kartları:** Sağ altta yelpaze şeklinde 3 kart. Seçili silah önde ve büyük. Kartın üstünde tuş numarası, kenarı silahın renginde, altında o rengin eldeki değeri. Orb'u biten kart grileşir.
- **Oda:** Tüplerin doluluk sayısı sadece oyuncu o tüpün önündeyken görünür (dolgu zaten anlatıyor). Üst şeridin ortasında kutusuz cüzdan (0.28) (her rengin önünde küçük orb ikonu, sabit aralıklı), sağı şimdilik boş (ileride ses ve müzik düğmeleri). Odada rekor yazmaz; arcade rekoru masaya yaklaşınca ipucunda yazar.
- **Silah standı ekranı (0.18):** Sol üstte başlık, sağ üstte ikonlu cüzdan. Solda, silah kartlarının altında tura götürülenler: arenadaki gibi 1-5 numaralı ikonlu kartlar (1 temel silah, 2-5 renkler; tıklayınca o silah seçilir). En üstte 4 renk sekmesi (Red / Blue / Yellow / Green; tıklanır ya da Q / E ile değişir, tuş yazmaz); 0.20'den beri sekmeler üstte, tura götürülenler altta. Seçili sekmede sadece o rengin 3 silahı büyük ikon kartları olarak durur: koyu gövde, silahın renginde ince kenar, ortada ikon, altında ad ve durum (Unlocked / EQUIPPED / fiyat); seçili kart beyaz kalın kenarlı, turadaki kartın üstünde renkli çizgi. Sağda seçili silahın ayrıntısı: ad, açıklama, değerler, açma ya da tura götürme, geliştirmeler. Kapat düğmesi ayrıntı panelinin altında ortada.
- **Menü stili:** Arenadaki duvarlar gibi: koyu gövde, ince renkli kenar. Düğmeler de bu stilde.
- **Gelişim standı ekranı:** Her gelişim, kenarı kendi renginde ince çizgili koyu bir satır (Can kırmızı, Hız yeşil, Çekim sarı, Atılma mavi, Kalkan beyaz). Solda renkli ad, ortada büyük değer ve soluk "→ sonraki değer", sağda fiyat ya da "TAM", satırın altında seviyeyi gösteren ince dolum çizgisi. Satırın kendisine tıklanınca satın alınır. Ne işe yaradığı, satırın üstüne gelince altta tek satır yazar.
- **Stand ekranları:** Silah standında silah kartları (açma, tura götürme, geliştirmeler), gelişim standında yükseltme satırları. Her öğe kilitli (gri), alınabilir (beyaz çerçeve), alındı (dolu). Fiyat, ödenecek rengin renginde yazar. Üzerine gelince etki yazar.
- **Duraklatma (0.28):** Devam et, dil, savaşta odaya dön; altta ince çizgiyle ayrılmış ses seviyesi. CRT ayarı ve oyunu sıfırlama yok.
- **Dil:** Oyun İngilizce ve Türkçe. Varsayılan İngilizce; duraklatma menüsünden değişir ("Language: English" / "Dil: Türkçe") ve kaydedilir. Odada değiştirince oda yeni dilde yeniden kurulur; arenada menü hemen, geri kalan yazılar sonraki sahnede değişir. Yazılar kodda iki dilde yan yana durur (Loc.T). Silah adları ve açıklamalarının İngilizcesi silah verisinde. Belgeler (GDD, PLAN) Türkçe kalır.
- **Font:** m5x7 piksel font.

### 13.1 Vuruş hissi (cila)

- **Hasar sayıları:** Vurulan düşmanın üstünden hasar yazan küçük bir sayı yükselip söner. Renk bonusuyla vurulanın sayısı onun renginde ve kalın yazar.
- **Duraklama (hit stop):** Düşman ölünce 0,045 sn, oyuncu hasar alınca 0,08 sn. En fazla 0,15 sn'de bir.
- **Oyuncu hasar alınca (0.17):** Karakter 0,16 sn önce beyaz, sonra kırmızı yanar; vuruş yönünde basılıp geri esner ve birkaç piksel titrer. Ekran hasara göre sarsılır. Aynı anda 0,15-0,28 sn CRT bozulması: renk kanalları kayar, tüp camı titrer, birkaç yatay satır renkli parazitle yırtılır ve ekran hafifçe kırmızıya çalar. Şiddet hasara göre (mermi hafif, patlama ve boss ışını sert); kalkan kırılınca hafif sürümü.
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
- **Çözünürlük:** Arenada ve boss'ta 480x270, odada 384x216 iç çözünürlük (0.31), Pixel Perfect Camera, itch.io'da 960x540 pencere (2 kat; 1920x1080 tam ekranda 4 kat).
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
| Oyuncu | 16x24 | 4 yön (sol, sağın aynası): bekleme 2, yürüme 4, atılma 1 | Kısa saçlı, iri kafalı, nokta gözlü; atkı ayrı katmanda beyaz, rengi silahtan (14.1) |
| 13 silah | 16x8 | 1'er | Oyuncudan ayrı, fareye döner. Beyaz çizilir, renk koddan. Taslak oyunda (`Weapons.aseprite`, 0.28) |

**Aşama 2: İlk düşmanlar** ve **Aşama 3: Kalan düşmanlar** (0.32'de bozuk konsol temasıyla yeniden çizildi; üretici `Tools/aseprite/enemies2_gen.py`)

Durum (0.32): 14 düşmanın ve minyonun yeni taslakları oyunda. Kalkanlı'nın kalkanı, Mayıncı'nın mayını kodda kalır.

| Tip | Boyut | Kareler | Fikir |
|---|---|---|---|
| Koşucu | 24 | Koşu 4, 3 yön (0.34) | Bozuk piyon: miğferli, yanaklıklı asker, karanlık yüzde yarık gözler |
| Küçük koşucu (minyon) | 12 | Yürüme 2, 3 yön | Piyonun küçüğü; Çağıran ve Bölünen bunu çıkarır |
| Nişancı | 24 | Bekleme 2, ateş 1 + namlu | Bozuk taret: kısa robot bacaklı kubbe, tek göz vizörü; namlu ayrı katman, oyuncuya döner (0.33) |
| Patlayan | 24 | Yürüme 2, şişme 3 | Fitilli şişkin balon (eski fikir, büyütüldü) |
| Atılan | 24 | Bekleme 2, atılma 1 | Bozuk uzay gemisi, yukarıdan; gittiği yöne döner, atılırken motorlar parlar (0.33) |
| Bölünen | 24 | Yürüme 2 | Çift görüntü: ortası çatlak yaratık, arkasında kaymış kopyası |
| Sürü | 10 | Uçma 2 | Parazit karesi: karlı, köşeleri kırık küçük kare |
| Kalkanlı | 32 | Yürüme 2, 3 yön | Bozuk şövalye: kova miğfer, omuzluklar, arkada kılıç |
| Çağıran | 24 | Bekleme 2, çağırma 2 | Tüplü TV: ekranı karlanır, piyon belirir |
| Bukalemun | 24 | Yürüme 2 | Palet hatası: kayan yatay şeritli gövde, maske yüz |
| Yörüngeci | 24 | Uçma 2 + namlu | UFO: kubbede göz, kenar ışıkları sırayla yanar; öndeki top oyuncuya döner (0.33) |
| Prizma | 32 | Dönme 4 | Bozuk kristal: dönen baklava, ortada göz, etrafında kırık parçalar |
| Renk Kalkancısı | 32 | Yürüme 2, 3 yön | Verici: paletli kutu robot, çanak anten, yayılan dalgalar |
| Mayıncı | 24 | Yürüme 2, 3 yön | Tekerlekli bomba robotu, arkasından bomba düşer |
| Işınlanan | 24 | Süzülme 2, kaybolma 3 | Kasma hayaleti: arkasında eski karesinin izi, piksel piksel dağılır |

Çarpışma yarıçapı: 24 piksel düşman 0,6 birim, 32 piksel 0,8 birim; düşmanın üstündeki halkalar ve Kalkanlı'nın kalkanı gövdeyle büyür.

Bekçi, tipinin sprite'ının 2 katı büyütülmüş hâlidir (ayrı çizim yok).

**Aşama 4: Boss'lar** (48x48, beyaz çizilir, renk koddan)

| Boss | Kareler | Fikir |
|---|---|---|
| Dev (0.55) | Bekleme 2, hücum 1, yere vurma 1, yumruk 1, sersemleme 1 | Dövüş oyunu devi: iri omuzlu, kocaman yumruklu |
| Vezir (0.55) | Bekleme 2, nişan 1; piyon 2 kare | Bozuk satranç veziri: taç, uzun gövde |
| Yarışçı (0.55) | 8 yön sürüş, drift 1, sersemleme 1 | Üstten görünen yarış arabası |
| Mantar (0.55) | Bekleme 2, havada 1, iniş 1 | Platform oyunu mantar canavarı, benekli şapka |
| Çekirdek | Bekleme 2, saldırı 2, aşama değişimi 3 | Kare işlemci çipi, kenarlarında bacaklar, ortada yüz; aşama rengine bürünür |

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

Oyun, eski bir televizyonun camının arkasından bakılıyormuş gibi görünür. Bombe, renk kayması ve köşe kararması bir URP Volume'üyle, tarama çizgileri, cam ve titreme bütün arayüzün üstündeki bir ekran katmanıyla yapılır. İkisi de WebGL'de ucuzdur. Oyun açılınca kendiliğinden kurulur (CrtEffect).

| Öğe | Değer |
|---|---|
| Tarama çizgileri | 2 ekran pikseli koyu, 2 piksel açık (1080p'de arena pikseli başına bir çizgi) |
| Kavis | Kenarlarda çok hafif dışa bombe. Çerçeve ve yuvarlak köşe yok, görüntü ekranı doldurur |
| Köşe kararması | Kenarlara doğru yumuşak kararma (%35), arayüzü de kaplar |
| Renk kayması | Kenarlarda kırmızı ve mavinin hafif kayması, ortada yok |
| Işıma | Parlak renkler (oyuncu, mermiler, orb'lar, yazılar) fosfor gibi hafifçe ışır |
| Kumlanma | Tüp ekranının ince, kumlu dokusu |
| Cam yansıması | Sol üstte çok soluk, çapraz bir parlama |
| Titreşim | Parlaklıkta fark edilmeyecek kadar hafif titreme (%1) |

- Piksel sanatın okunmasını bozmamalı: oynanışta yazılar ve mermiler net kalır.
- Hep açıktır, kapatma ayarı yok (0.28).
- Referans: Color Theory'nin ekranı (kullanıcının gönderdiği görüntüler).

---

## 15. Ses

Ses en son aşamada eklenir.

- **Efektler:** Her silahın kendi atış sesi, isabet, düşman ölümü, patlama, atılma uyarısı, orb toplama, tüpe orb akışı, tüp dolma, silah açma, portal girişi, oyuncu hasarı, ölüm.
- **Müzik:** Odada sakin bir döngü, arenada tempolu chiptune ya da synthwave, boss'ta daha sert bir parça.
- **Not:** WebGL'de ses ancak oyuncunun ilk tıklamasından sonra başlar. Odadaki ilk etkileşim bunu karşılar.

---

## 16. Kayıt

- PlayerPrefs içinde tek bir JSON anahtarı: `dorttup_save` (WebGL'de tarayıcının IndexedDB'sine yazılır).
- Saklananlar: 4 tüpün doluluğu (yüklenen orb), 4 rengin cüzdanı, açılan silahlar, silah geliştirme seviyeleri, gelişim seviyeleri (kalkan dahil), tura götürülen 2 silah, son kullanılan silah, en iyi dalga, boss yenildi mi, arcade rekoru, toplam oynama süresi (bitiş ekranı için).
- Eski (0.5) kayıt açılırsa XP her renge eşit bölünerek cüzdana aktarılır. Tüplerdeki orb'lar yüklenmiş sayılır.
- 0.8 kaydı açılırsa 1500'ü aşan tüp dolu sayılır, fazlası kendi renginde cüzdana geri döner.
- Ne zaman: Odaya dönüşte, standlarda her satın almadan ya da silah seçiminden sonra ve tüpe yükleme bitince.
- **Savaştan çıkış (0.25):** Arenada ve boss savaşında duraklatma menüsünün altında "Odaya dön" düğmesi var. Boss savaşında cezasızdır (boss açık kalır). Normal turda **ölüm sayılır** (eldeki orb'ların %30'u eve gider), düğmede "Odaya dön (ölüm sayılır)" yazar. Arcade'de rekor yazılır.

---

## 17. Teknik yapı

### 17.1 Sahneler

| Sahne | İçerik |
|---|---|
| Hub | Oda, tüpler, silah standı, gelişim standı, çıkış masası, arcade masası, portal, boss kapısı |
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
