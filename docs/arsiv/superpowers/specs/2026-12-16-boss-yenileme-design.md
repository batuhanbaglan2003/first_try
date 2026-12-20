# Boss yenileme tasarımı (taslak, 16 Aralık 2026)

Durum: kullanıcı 16 Aralık'ta onayladı. Çizimler Antigravity'de; çizimler gelince saldırıların görünüşü buna göre ayarlanır.

## Neden

- Dört renk boss'u (Koç, Gözcü, Kovan, Spor) hikâyeden önce tasarlandı. Hikâyede her renk boss'u "bir tüpü ele geçirmiş virüs parçası"; boss'lar bunu yansıtmıyor.
- Yeşil (Spor) çok basit: tek saldırı (asit havuzu), yavaş takip. Güdümlü Roket kendiliğinden vurduğu için hiç tehdit oluşturmuyor.
- Öfke sadece "daha çok aynısı", fark edilmiyor.
- Kırmızı, mavi, sarı zorluk olarak iyi (kullanıcı). Zorluk seviyesi korunur.

## Hedefler

- Her renk boss'u, virüsün ele geçirdiği **uydurma eski bir oyunun bozulmuş karakteri**dir. Çizim ve saldırılar aynı fikirden çıkar.
- Boss, kendi renginin silah kimliğini (GDD 6.2) düşman olarak yaşatır: kırmızı yakın ve sert, mavi hassas ve kontrol, sarı hızlı ve seri, yeşil alan ve tuzak.
- Her boss'un 2-3 saldırısı vardır. Her saldırının kendine has, okunur bir uyarısı vardır.
- **Öfke** (can yarıya inince) yeni bir saldırı ya da yeni bir kural ekler; sadece sıklaşmaz.

## Yapılmayacaklar

- Gerçek bir oyunun karakterine benzeyen boss yok (adı, görünüşü, hareketi).
- Böcek, örümcek, haşere teması yok.
- Saldırı sayısı 3'ü geçmez (kafa karıştırmasın).
- Can, hasar ve savaş süresi bugünkü seviyede kalır (renk boss'u 9000 can).

## Boss'lar

### Kırmızı: Dövüş devi (eski bir dövüş oyununun bozulmuş devi), Koç'un yerine

- **Hücum:** Bugünkü Koç hücumu kalır: uyarı çizgisi, gideceğin yere koşar, duvara çarparsa sersemler (vurma fırsatı).
- **Yere vurma:** Zıplar, gölgesi düşeceği yeri gösterir (0,8 sn), iner, çevreye şok halkası.
- **Kombo yumruk:** Yakındaysan üç adımlı yumruk serisi; her yumruktan önce önündeki koni yanıp söner, her yumruk bir yelpaze mermi atar.
- **Öfke:** Hücum ikişer gelir, ikinci hücum birincinin bittiği yerden döner.

### Mavi: Satranç Veziri (eski bir satranç oyununun bozulmuş veziri), Gözcü'nün yerine

- **Hamle:** Kareden kareye ışınlanır (gideceği kare önceden yanar). Zemin savaşta satranç tahtası gibi sönük parlar.
- **Çizgi ateşi:** Bulunduğu kareden düz ve çapraz çizgileri yerde yakar (0,8 sn), sonra bu çizgiler boyunca delici ışınlar. Çizgiden çıkmak kaçıştır.
- **Nişan:** Bugünkü Gözcü nişanı kalır: seni izleyen ince çizgi, kilitlenip kalın ışın.
- **Öfke:** İki piyon çağırır. Piyonlar yürür, kendi önlerindeki çizgiye ateş eder; piyon öldürülebilir.

### Sarı: Yarış arabası (eski bir yarış oyununun bozulmuş arabası), Kovan'ın yerine

- **Tur:** Arenada geniş oval çizer, arkasında birkaç saniye kalan elektrik izi bırakır; ize değen hasar alır. İz kaçış yolunu daraltır.
- **Hücum:** Durur, motoru kükretir (egzoz parlar, yerde 0,6 sn yön oku), düz çizgide arenayı boydan boya geçer. Duvara çarparsa kısa sersemler.
- **Drift:** Yerinde kayarak döner, yanlarından çevreye seri mermi savurur.
- **Öfke (nitro):** İz daha uzun kalır, hücum arka arkaya iki kez gelir.
- Araba yönüne göre çizilir (dönen tek boss), bkz. çizim notu.

### Yeşil: Mantar canavarı (eski bir platform oyununun bozulmuş mantar ya da bitki canavarı), Spor'un yerine

- **Zıplama:** Yükseğe zıplar, gölgesi senin üstünde büyür (takip eder, son 0,5 sn kilitlenir), çarpınca çevresine asit havuzları saçar.
- **Spor bulutu:** Arenaya yavaş süzülen, patlayan spor topları atar; patlayınca küçük havuz bırakır (yeşilin "kendiliğinden işleyen hasar"ı).
- **Sarmaşık duvarı:** Arenayı bölen, birkaç saniye duran sarmaşık çizgileri çıkarır (yer tutma, kaçış yolunu kapatma). Sarmaşığa değen hasar alır.
- **Öfke:** Zıplama üçlü gelir, her inişte havuz.
- Güdümlü Roket'e karşı: havuzlar ve sarmaşıklar oyuncuyu sürekli hareket ettirir; boss'un kendisi de zıplarken (havadayken) vurulamaz.

### Çekirdek (final boss)

- Dört evresi bu boss'ların birer saldırısını kullanır (bugün renk boss'larının basit kopyası). Ayrıntısı renk boss'ları bitince konuşulur.

## Sonraki cila işleri (bu işin dışında, not)

- Boss can barı: ortada öfke noktası işareti, adın ve yüzdenin yeri, kendi TV ve kaset havamızda (başka bir oyunun barı kopyalanmaz).
- Ekran: mevcut CRT efektine TV camı gibi hafif bombe ve kararan köşeler.

## Çizimden kodun beklediği

- Dosyalar: `BossBrawler`, `BossQueen` (+ `BossPawn` 24x24), `BossRacer`, `BossShroom`. Eski `Boss*.aseprite` dosyalarına dokunulmaz.
- Boss 48x48, beyaz ve gri (rengi kod verir), katman `Body`.
- Etiketler çizim seçilince Antigravity ile netleşir; kod bugünkü bekleme / saldırı / özel kare düzenini genişletir. Araba için 8 yön.

## Uygulama yaklaşımı

Bugün dört renk boss'u ve Çekirdek tek dosyada (`FinalBoss.cs`, 1100 satır). Yeni boss'lar için iki yol:

1. **Her boss kendi dosyasında (seçilen, Claude'un kararı; kullanıcı nasıl yapılacağını bıraktı):** Ortak hareket, uyarı ve hasar kodu bir temel sınıfta kalır; her renk boss'u kendi sınıfında. Dosya küçük kalır, bir boss'u değiştirmek diğerini bozmaz.
2. **FinalBoss.cs içine eklemek:** Daha az taşıma işi, ama dosya 2000 satıra yaklaşır ve okunması zorlaşır.
