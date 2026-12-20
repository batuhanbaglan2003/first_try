# Oynanışı derinleştirme: silah hissi, raund çeşitliliği, güçlü düşmanlar, denge

Tarih: 15 Aralık 2026. Durum: taslak, kullanıcı onayı bekliyor.
İlgili: `docs/GDD.md` (6. silahlar, 8. düşmanlar, 9. raund ve dalgalar), `docs/PLAN.md`.

## 1. Neden

Kullanıcı 30. raunda kadar (arcade dahil) oynadı. Sorunlar:

- **Tekrar ve tek taktik.** İleri raundlarda düşmanlar ortada büyük bir yığın olur. Oyuncu etrafında daire çizip temizler. Dash'e, yer değiştirmeye, silah değiştirmeye ihtiyaç kalmaz.
- **Lazer rakipsiz.** Işın değdiği her düşmana vurur, yığın büyüdükçe gücü kendiliğinden büyür. Arcade'de mermi sınırsız olduğu için tek freni de kalkar. Keyfi hissinden değil, durmadan sıkılabilmesinden gelir.
- **Silahlarda his yok.** Pompalı ve Sniper'da var (bunlar özellikle çalışıldı: tepme, sarsıntı, isabette donma, savurma). Diğerleri "boncuk fırlatmak" gibi. Bomba Atar sıkıcı. Güdümlü Roket "kocaman füze" ama zayıf.
- **Silahlar ileri raundlarda geride kalıyor.** 6. raunddan sonra düşman canı her raund +%10 (doğrusal): 15. raundda 2 kat, 30. raundda 3,5 kat. Silah geliştirmeleri en fazla yaklaşık 2,7 kat güç verir. Tek hedefe vuran silahlar (Şimşek, Roket) 15. raund civarında etkisizleşir.
- **Raundlar hep aynı formül.** Aynı tipler, artan sayılarla gelir.

Kullanıcının hedefi (kendi sözleriyle özetle): Oyun arkada bir şey dinlerken oynanabilir kalsın ama bir tık daha odak istesin. Oyuncuyu dash atmaya, hareket etmeye ve silah değiştirmeye **zorla değil, keyifle** sevk etsin. Her silahı sıkmak zevkli olsun, "bu silahı sıkmak çok eğlenceli" dedirtsin. Abartılı olması sorun değil.

## 2. Hedefler, hedef olmayanlar, kaçınılacaklar

**Hedefler**
- Her renkli silahın kendine özgü, güçlü bir hissi olsun (atış, mermi, isabet, öldürme).
- Lazer keyifli kalsın ama tek başına her şeyi çözmesin.
- Raundlar çeşitlensin: adı olan özel raundlar ve her raundun kendi tip ağırlığı.
- Düşmanlar ileri dalgalarda yalnızca canları artarak değil, güçlü türleriyle gelişsin.
- 30. raundda da bütün silahlar işe yarasın.

**Hedef olmayanlar (bu turda yok)**
- Silahların geliştikçe yeni yetenek kazanması. Kullanıcı fikri beğendi ama işi büyütür. Sonra konuşulacak, GDD 20 "Belki sonra"ya yazılır.
- Ses. En son aşama (PLAN 6). Ses altyapısı (`AudioManager`, `WeaponData.fireSound`) dokunulmadan kalır.
- Boss'lar. Renk boss'larına aşamalar ve öfke eklenmesi ilkesel olarak kabul edildi, ayrı bir tasarım turunda konuşulacak.
- Hikâye, oda düzeni. Bu işten sonra.

**Kaçınılacaklar (çalışsa bile başarısızlık sayılır)**
- Oyuncuyu silah değiştirmeye zorlamak: "bu düşmanı sadece şu silah öldürür" türü kurallar, aşırı ısınma gibi cezalandıran mekanikler.
- Her şeyin bölünmesi. Patlayan bölünmez. Yeni bölünen düşman eklenmez.
- Lazeri "artık işe yaramıyor" denecek kadar kısmak.
- Arayüzde oyunun dört rengini kullanmak, özel raund adlarının dışında ekrana bilgi yazısı yığmak (kısa, sadece adı).
- Böcek, örümcek teması (efektlerde de).

## 3. Kısıtlar

- Unity 6, URP 2D, pixel art. 16 piksel = 1 birim. Point filtre.
- Silah değerleri `WeaponData` varlıklarında (`Assets/` altında ScriptableObject). Denge mümkünse koddan değil bu varlıklardan yapılır. His alanları zaten var: `fireShake`, `playerRecoil`, `gunKick`, `cameraKick`, `fireFreeze`, `knockback`, `hitStop`, `flashScale`, `speedJitter`.
- Efektler `ArenaFx` (kıvılcım, patlama, çizgi, işaret, buz, asit, mayın), `CameraShake`, `HitStop` üzerinden.
- Yeni çizim gerekiyorsa (efekt sprite'ı, güçlü tür işareti) önce koddan üretilen basit bir görsel kullanılır. Kalıcı çizim Antigravity'ye gider (`docs/ART_HANDOFF.md`). Mevcut `.aseprite` dosyalarının katman adları ve etiketleri değişmez.
- Arayüz sadece beyaz ve gri. Kırmızı sadece hasar ve az can için.
- Arcade'de renkli silahların mermisi sınırsızdır, bu kural değişmez. Denge arcade'de de tutmalı.
- Kullanıcı oyunu kendisi test eder. Her parça bitince oynayıp onaylar.

## 4. Yaklaşım

Değerlendirilen yollar:

- **A) Önce his, sonra sistemler, en son denge (seçildi).** His turu iki parça (kırmızı+mavi, sonra sarı+yeşil+Tek Atış), sonra raund çeşitliliği ve güçlü türler, en son sayı dengesi. Artısı: kullanıcının en çok şikâyet ettiği "his yok" sorunu ilk parçada çözülmeye başlar. Denge, son yapı belli olunca bir kez yapılır. Eksisi: tekrar sorunu 3. parçaya kadar sürer.
- **B) Önce sistemler, sonra his.** Oyun baştan daha az tekrar eder ama yeni düşmanlar "boncuk fırlatan" silahlarla test edilir ve denge iki kez yapılır.

Kullanıcı A'yı seçti.

## 5. Tasarım

### 5.1 Parça 1 ve 2: Silah his turu

Her renkli silah dört anda kendi imzasını alır:

1. **Atış anı:** tepme, namlu parlaması, ekran sarsıntısı, gerekiyorsa oyuncunun geri itilmesi.
2. **Mermi:** kendine özgü görüntü, iz ya da parıltı.
3. **İsabet:** silaha özel vuruş efekti, savurma, kısa donma.
4. **Öldürme:** silaha göre farklı ölüm efekti.

Pompalı ve Sniper bugünkü hislerini korur, öldürme efekti eklenerek biraz daha parlatılır.

Silah başına imzalar (yön; kesin sayılar uygulamada, kullanıcı oynayınca ayarlanır):

**Parça 1: kırmızı ve mavi**

| Silah | İmza |
|---|---|
| Üçlü Atış | Üç mermi birlikte isabet edince ekstra tok bir vuruş (küçük donma, daha güçlü savurma). Namluda üçlü parlama. Ölümde düşman üç parçaya ayrılıp savrulur. |
| Pompalı | Bugünkü his kalır. Öldürmede düşman saçmanın yönünde parçalanarak uçar. |
| Alev Püskürtücü | Koni içinde titreyen, büyüyüp sönen alev parçacıkları; vurulan düşmanın üstünde kısa yanma izi (kıvılcım). Ölümde düşman yanarak erir, yerde kısa kor izi kalır. Sürekli atışta hafif, sürekli ekran titremesi. |
| Sniper | Bugünkü his kalır. Mermi arkasında kısa süren ince iz. Öldürmede delip geçtiği her düşmanda ayrı patlama, sonuncusunda daha büyük. |
| Lazer | Basılı tutuldukça ışın 0,5 sn içinde kalınlaşır ve parlar (ısınma). Işın boyunca titreşen parıltı, değdiği her düşmanda sürekli kıvılcım, ucunda çarpma parlaması. Sürekli hafif ekran titremesi ve silahta titreme. Ölümde düşman ışından ikiye ayrılır gibi dağılır. |
| Buz Tüfeği | Mermi arkasında buz kristali izi. Vurulan düşman kısa süre beyaz-mavi donar (donma görünür). Buz birikintisi üstünde ölen düşman buz parçalarına ayrılıp kırılır. |

**Lazer dengesi (Parça 1'de yapılır, çünkü kullanıcının en büyük şikâyeti):**
- Menzil sınırlanır: duvara kadar değil, yaklaşık 9 birim.
- Işın en fazla 3 düşmana tam hasar verir. Sonrakiler azalan hasar alır (4. düşmandan itibaren yarı). Kalabalığı tek ışınla eritemez ama sırayı biçer (mavinin kimliği: "sıraya girmiş düşmanları biçmek").
- Isınma: ilk 0,5 sn düşük hasar, sonra tam hasar. Böylece dalgalanarak sürekli açıp kapamak ödüllenmez, ama tutup yönetmek ödüllenir.
- Hedef: Lazer hâlâ en keyifli silahlardan biri, ama 30. raundda tek başına bir yığını temizleyemez.

**Parça 2: sarı, yeşil ve Tek Atış**

| Silah | İmza |
|---|---|
| Tek Atış | Bugünkü his iyi (kullanıcı "normal tüfeğin bir tık hissi güzel" dedi). Hafif öldürme efekti eklenir, başka dokunulmaz. |
| Taramalı | Hızlı, keskin namlu parlamaları; mermi kovanı gibi yana sıçrayan küçük parçacıklar. Art arda isabetlerde düşman giderek beyazlaşıp titrer. Ölümde delik deşik olup dağılır. |
| Şimşek | Mermi değil, anlık zikzaklı elektrik yayı (mermi hızı çok yüksek ya da anında). Sıçramalar görünür zikzak çizgilerle, cızırtılı kıvılcımlarla. Vurulan düşman kısa süre elektrikle titrer (iskelet parlaması gibi beyaz yanıp sönme). Ölümde kömürleşip dağılır. Kullanıcının beğendiği "cızırtılı çarpma" hissi büyütülür. |
| Bumerang | Dönen, iz bırakan bıçak görüntüsü; geri dönüşte hafif hızlanma ve yakalanınca oyuncu elinde küçük parlama. Gidiş-dönüşte aynı düşmana iki kez vurursa ikinci vuruş daha tok. |
| Bomba Atar | Tok atış, oyuncu hafif geri teper. Bomba yerde seker, fitili yanıp söner. Büyük patlama, etrafındakileri dışarı savuran şok dalgası halkası, yerde kalan yanık izi, belirgin ekran sarsıntısı. Patlama yarıçapı büyür (yaklaşık 2 birim). |
| Mayın Bırakıcı | Mayın yere konunca küçük "tık" parlaması ve kurulma ışığı. Patlamada Bomba Atar gibi şok dalgası, havaya savrulan düşmanlar. Zincirleme patlayan mayınlar art arda sarsıntı verir. |
| Güdümlü Roket | "Kocaman füze" hissi: ağır atış, oyuncu geri teper, arkasında duman izi, dönerken kıvrılan iz. İsabette büyük patlama (yaklaşık 2 birim), donma ve sarsıntı. Hasar belirgin artar (sayı Parça 4'te kesinleşir, yön: tek roket normal bir düşmanı 15. raundda da tek atışta öldürmeli). |

**Ortak öldürme efekti kuralı:** Her silahın ölüm efekti, düşmanın renginde (oyun rengi) parçacıklarla yapılır. Silahın efekti düşmanın kendi parçalanmasının üstüne eklenir, yerini almaz.

### 5.2 Parça 3: Raund çeşitliliği ve güçlü türler

**Raund ağırlıkları.** Bugün bütün açık tipler eşit ağırlıkla gelir (Koşucu en az %25). Yeni kural: her normal raund açık tiplerden 2-3 tanesini **öne çıkarır** (o tipler daha sık gelir), 1-2 tanesini hiç getirmez. Ardışık iki raund aynı öne çıkan tipleri seçmez. Koşucu taban olarak kalır.

**Özel raundlar.** Her dalganın 5 raundundan 1-2'si (Bekçi raundu olan 5. raund hariç) özel raund olur, bir havuzdan rastgele seçilir. Raund başında ortada büyük yazıyla sadece adı çıkar. İlk dalgada özel raund yok (oyuncu temeli öğrensin). Havuz:

| Özel raund | Ne olur |
|---|---|
| Bekçi baskını | 3-5 Bekçi (dalgaya göre), yanında az sayıda normal düşman. Bekçilerin canı tek Bekçi'ye göre düşük tutulur. |
| Daralan arena | Arenanın kenarından içeri parlayan bir sınır kapanır, alan küçülür (yaklaşık %60'ına), raund sonunda geri açılır. Sınırın dışında kalan oyuncu hasar alır ve içeri itilir. Uyarılı (sınır önce yanıp söner). |
| Açık alan | Bu raund için engelsiz geniş düzen; düşmanlar her yönden aynı anda gelir. Raund bitince eski düzene dönülür. |
| Tip istilası | Raundun büyük çoğunluğu tek bir açık tipten oluşur (örnek: nişancı yağmuru, Sürü seli, Atılan hücumu). Adı tipe göre değişir. |

Özel raundun ödülü: normal raunddan biraz daha fazla orb (örneğin %50 fazla). Kesin oran Parça 4'te.

**Güçlü türler (elit).** 3. dalgadan sonra bazı düşmanlar güçlü türleriyle çıkar. Güçlü tür üstündeki beyaz bir işaret ya da parıltıdan tanınır (oyun rengi değil; düşmanın rengi zaten oyun rengi). Biraz daha fazla canı ve fazladan bir özelliği olur. Oran dalgayla artar (örneğin 3. dalgada %5, sonra her dalga +%5, en fazla %30).

| Tip | Güçlü türün özelliği |
|---|---|
| Koşucu | Arkasında kısa süre kalan, değene hasar veren iz bırakır. |
| Nişancı | 3'lü seri yerine 5'li yelpaze atar. |
| Patlayan | Daha uzaktan patlar ve patlama alanı daha geniştir. **Bölünmez.** |
| Kalkanlı | Kalkanı iki yanı da korur (sadece arkadan hasar alır). |
| Atılan | Arka arkaya 2 kez atılır. İkinci atılmadan önce yeni bir uyarı çizgisi çıkar. |
| Bölünen | Yavruları birer kalkanla doğar (ilk vuruşu emer). Bölünme sayısı aynı kalır. |
| Sürü | Grubun biri lider olur (beyaz işaretli). Lider yaşadıkça grup %25 daha hızlıdır, lider ölünce grup bir an duraksar. |
| Çağıran | 6 yerine 4 sn'de bir çağırır, aynı anda en fazla 5 yavrusu olur (3 yerine). |
| Bukalemun | Renk değiştirdiği anda 1 sn boyunca %60 hızlanır. |
| Yörüngeci | Ara sıra dönme yönünü değiştirir, tek mermi yerine 2'li seri atar. |
| Prizma | 4 sn'de bir, 0,6 sn uyarı çizgisinden sonra kısa bir ışın atar. Hasar kuralı aynı kalır (%20). |
| Renk Kalkancısı | Kalkan menzili 4 → 6 birim. Kendine de bir kalkan verir, kalkan 5 sn'de yenilenir. |
| Mayıncı | Tek mayın yerine üçgen dizilişte 3 mayın bırakır. |
| Işınlanan | Işınlandığı anda 4 yöne mermi atar. Yerdeki işaret zaten uyarı veriyor. |

Diğer on tipin güçlü türleri 15 Aralık 2026'da kullanıcı tarafından onaylandı.

**Can artışı.** Güçlü türler zorluk taşıdığı için düz can artışı azalır (Parça 4'te kesinleşir).

### 5.3 Parça 4: Denge

Son yapı (his turu, özel raundlar, güçlü türler) belli olunca bir kez yapılır.

- **Düşman can artışı:** raund başına +%10 doğrusal artış düşürülür (yön: yaklaşık +%5-6), zorluğun bir kısmı güçlü türlere ve özel raundlara geçer.
- **Silah hedefleri:** Tam geliştirilmiş her renkli silah 30. raundda işe yaramalı. Ölçüt: normal bir düşmanı makul sürede (uygulayıcı silah başına hedef öldürme süresi tablosu çıkarır) öldürebilmeli. Tablo kullanıcıya gösterilir.
- **Güdümlü Roket ve Şimşek** güçlenir (kullanıcının "zayıf" dediği silahlar).
- **Lazer** Parça 1'deki değişikliklerden sonra yeniden ölçülür.
- **Güçlü tür oranı ve özel raund ödülleri** burada ayarlanır.
- Değerler `WeaponData` varlıklarında ve spawner ayarlarında. GDD 6.3, 8, 9.2 tabloları güncellenir.

## 6. Kullanıcının kararları (değişmez)

- Sıra: A (his → sistemler → denge).
- Silah değiştirmeye zorlama yok, her silah kendi başına keyifli olacak.
- Özel raund fikri ve havuzdaki dört tür (Bekçi baskını, harita daralma/genişleme, tip ağırlığı) onaylandı.
- Güçlü türler onaylandı. Patlayan bölünmez, daha uzaktan ve daha geniş patlar.
- Yetenek kazanma, ses, boss'lar bu turda yok.

## 6b. Okuyucu kontrolünden sonra verilen kararlar (Claude'un kararı, kullanıcı itiraz edebilir)

- **Arcade:** Özel raundlar, raund ağırlıkları ve güçlü türler arcade'de de aynen geçerli. Arcade sonsuzdur. 30. raunddan sonra güçlü tür oranı %30'da sabit kalır, can artışı aynı doğrusal kuralla sürer. Denge hem normal tur hem arcade için 30. raund hedeflenerek yapılır.
- **Geliştirme tavanı:** Standlardaki geliştirme seviyeleri ve fiyatları bu turda değişmez (yetenek kazanma sonraya kaldı). Denge kolları: düşman can eğrisi ve silahların temel değerleri.
- **Daralan arena:** Sınır düşmanları da içeri iter, düşmanlara hasar vermez. Yeni düşmanlar sadece sınırın içinde doğar. Duvar blokları yerinde kalır, sınır sadece görsel bir çizgi ve itme alanıdır.
- **Açık alan:** Mevcut düzen değiştirme sistemi kullanılır. Raund başında engelsiz geçici bir düzen kurulur, oyuncu dalga sonundaki gibi ortaya alınır. Raund bitince dalganın asıl düzenine dönülür.
- **Şimşek:** Mermi yerine anlık zikzak ark olur (isabet anında görünür, bekleme yok). Sıçrama kuralları (2 düşman, 4 birim) aynı kalır.
- **Lazer ısınması:** Ateş bırakılınca 0,2 sn tolerans, sonra ısınma sıfırlanır. Silah değiştirince hemen sıfırlanır.
- **Güçlü tür verisi:** Her düşman tipinde ayrı alanlar (güçlü türün can çarpanı, orb çarpanı, özelliği). Başlangıç: can x1,6, orb x2.

## 7. Uygulayıcıya kalanlar

- Silah başına kesin his değerleri (sarsıntı, donma, tepme miktarları). Kullanıcı oynayınca ayarlanır.
- Efektlerin teknik yapısı (parçacık sistemi, `ArenaFx` genişletmesi, havuzlama).
- Daralan arenanın uygulanışı (hareketli sınır, tilemap'e dokunmadan).
- Özel raund seçim olasılıkları ve hangi dalgadan itibaren hangi özel raundların açıldığı.
- "Diğerleri" satırındaki güçlü tür özelliklerinin önerisi (kullanıcı onayıyla).
- Performans: 40 düşman ve çok sayıda efekt aynı anda; WebGL'de de akıcı kalmalı.

## 8. Teslim ve test

Her parça ayrı teslim edilir, kullanıcı oynar, onaylar, sonra commit (kullanıcı isteyince). Her parçada GDD'nin ilgili bölümü ve sürüm notu güncellenir, PLAN.md'ye not düşülür.
