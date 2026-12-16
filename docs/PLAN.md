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
| 6 | Ses | Müzik ve efektler | Sesler oyunda | [ ] |
| 7 | Cila ve test | Arkadaşlara oynat, hataları düzelt | Başkası açıklamasız oynayabiliyor | [ ] |
| 8 | Yayın | WebGL build, itch.io sayfası, README'ye GIF | Link herkese açık | [ ] |

## Notlar
- Kapsam büyümeye başlarsa önce GDD'deki "Yapmayacaklarımız" listesine bak.
- Yeni fikirler aşamayı bozmasın: `docs/GDD.md` sonundaki "Belki sonra" bölümüne yazılır.
- 13 Aralık: Kullanıcının isteğiyle boss'lar dışındaki kod işleri tek seferde yapıldı (4-8. aşamaların kod tarafı): silah değiştirme ve kartlar, kalp barı, arena HUD'u, tur özeti, duraklatma menüsü, tileset, ışıklar, Pixel Perfect Camera, ekran sarsıntısı, patlama partikülleri, ses altyapısı, WebGL ayarları. Aşamaları bitirmek için kalanlar: Aseprite çizimleri (4), piksel font (5), ses dosyaları (6), arkadaş testi (7), itch.io yayını (8).
- 13 Aralık: Büyük arena, takip kamerası, dash, zamanlı çıkış kapısı ve vuruş hissi eklendi (GDD 0.5).
- 13 Aralık: GDD 0.6 yazıldı. XP kalkıyor, renkli orb'lar hem mermi hem para oluyor, arena raundlara bölünüyor. 5. aşama üç parça halinde yapılacak, her parçadan sonra kullanıcı oynayacak: 1) renk ekonomisi, 2) raundlar, 3) içerik. Yayın tarihi bu parçalardan sonra yeniden belirlenecek.
- 13 Aralık: GDD 0.7 yazıldı. 5 raund bir dalga, çıkış kapısı dalga sonunda açılır, orb değeri dalgalarla büyür (1/3/10/25), tüplere orb elle yüklenir ve hedef 4000, odada silah ve gelişim standı (Kalkan yeni), renklerin silah kimliği (13 silah), renk kullanan düşmanlar ve Bekçi, CRT ekranı. 5. aşamanın parçaları: 1) renk ekonomisi (yapıldı, test bekliyor), 2) raund, dalga ve ekonomi (yapıldı, test bekliyor), 3) oda, 4) içerik, 5) CRT. Sıra GDD 18'de.
- 13 Aralık: GDD 0.8. 5. aşamanın bütün parçaları kodlandı, kullanıcı testi bekliyor: oda standları ve Kalkan, 5 arena düzeni, Bekçi, 10 yeni düşman, 8 yeni silah (şimdilik hepsi açık), CRT ekranı. Üçlü Atış, Nişancı ve Atılan güçlendi, mermi kuralı değişti (bir orb her dalgada aynı atışı verir). Kullanıcı test edip onaylayınca aşama [x] olur.
- 13 Aralık: Kullanıcı 5. aşamayı test etti ve onayladı. 5. aşama bitti.
- 13 Aralık: GDD 0.9 yazıldı. 4 boss yerine tek final boss, dört tüp de 1500'e dolunca arka duvardaki kapı açılır. Odaya çıkış masası (tarayıcıda kaydedip "sekmeyi kapatabilirsin" ekranı) ve boss'tan sonra açılan arcade masası (sınırsız mermi, orb cüzdana gitmez, kendi rekoru) eklendi. 5b aşaması üç parça: 6) oda ve tüpler, 7) final boss, 8) arcade.
- 13 Aralık: 5b'nin 7. parçası kodlandı, kullanıcı testi bekliyor: Boss sahnesi (26x14 arena, 4 sütun, sabit kamera), Çekirdek'in 4 renk aşaması ve saldırıları, aşama renklerine bölünmüş can barı, bitiş ekranı (toplam oynama süresi), boss'a yenilince odaya dönüş notu. Kayda "boss yenildi" ve toplam oynama süresi eklendi. Sıradaki: 8. parça, arcade.
- 14 Aralık: GDD 0.10. Tura her renkten bir silah götürülür (tuşlar 1-5), yeni oyunda sadece Tek Atış açık. Arcade (8. parça) bundan sonra.
- 14 Aralık: Koddan üretilen sprite'lar (A listesi 1. parti: orb, mermi, efekt, ikon). Arena düzeni her dalga sonunda değişir, Kalkanlı'nın kalkanı yavaş döner.
- 14 Aralık: 5b'nin 8. parçası kodlandı, kullanıcı testi bekliyor: arcade masası (boss'tan sonra açılır, üstünde rekor), sınırsız mermili arena, orb yok, kapı yok, "Odaya dön" düğmesi, arcade rekoru kayıtta. Test için Editor menüsü "Dört Tüp/Test: kaydı fulle".
- 14-15 Aralık (gece, kullanıcı uyurken): GDD 0.11. Pompalı hissi (sarsıntı, geri tepme, iri ve sık saçma, güçlü itme), Bumerang 10 birim, Alev ~5,5 birim. Oda menüleri (ikonlu cüzdan, gelişim standında değer → sonraki değer, "Tura götürdüklerin" şeridi, çıkış masası sağda, rekor portalın üstünde). Arena HUD (üst şerit, kalkanlar kalbin yanında, sol altta atılma dairesi, 13 silah ikonu, okların HUD'a binmemesi). Kalkanlı'nın kırılan kalkanı, Buz Tüfeği'nin buz birikintisi. 5 yeni düzen (Çarpı, Dört oda, Adalar, Kum saati, Kale), karışık sıra, duvar rengi döngüsü. Hepsi kullanıcı testi bekliyor.
- 15 Aralık: Çizim aşamasında oyuncu, 13 silah ve ilk 4 düşmanın Aseprite taslakları oyunda (GDD 14.5, aşama 1-2). Test notlarından denge ve menü düzeltmeleri (GDD 0.28).
- 15 Aralık: Kamera 1,5 kat yaklaştı; kalan 10 düşman ve 5 boss'un taslakları oyunda (GDD 14.5, aşama 3-4; GDD 0.29-0.30). Sırada oda eşyaları (aşama 5).
- 15 Aralık: Hikâye yönü seçildi (bozuk konsol, sahte oda, anne, NPC'ler; GDD 0.31). Kamera eski haline döndü; silah tepmesi, seçili kart parlaması, renkli dash ikonu ve kalkan baloncuğu yapıldı. Sırada: düşman ve boss'ların hikâyeye göre yeniden çizimi (24x24 ve 32x32).
- 15 Aralık: Çizim işleri Antigravity'ye geçti (`docs/ART_HANDOFF.md`). Hikâyeden önce oynanışı derinleştirme turu: tasarım `docs/superpowers/specs/2026-12-15-oynanis-derinlesme-design.md`. Sıra: 1) kırmızı ve mavi silahların hissi + lazer dengesi, 2) sarı, yeşil silahlar ve Tek Atış, 3) özel raundlar, raund ağırlıkları ve güçlü düşmanlar, 4) denge. Boss aşamaları ve öfke bundan sonra ayrı konuşulacak, sonra hikâye ve oda. Parça 1 (GDD 0.41) kullanıcı tarafından onaylandı.
- 15 Aralık: Parça 2 (GDD 0.42): sarı ve yeşil silahların hissi, Tek Atış'a hafif öldürme efekti, Şimşek anında giden ark oldu, Bomba ve Roket güçlendi. Plan: `docs/superpowers/plans/2026-12-15-silah-hissi-parca2.md`. Kullanıcı onayladı.
- 15 Aralık: Parça 3a (GDD 0.43): raund ağırlıkları ve dört özel raund (Bekçi baskını, daralan arena, açık alan, tip istilası). Plan: `docs/superpowers/plans/2026-12-15-raund-cesitliligi-parca3.md`. Kullanıcı test etti, commit'lendi.
- 15 Aralık: Parça 3b (GDD 0.44): 14 tipin güçlü türü (oran, beyaz halka, 1,6 kat can, 2 kat orb, tip başına özellik). Kullanıcı test etti, commit'lendi.
- 15 Aralık: Parça 4 (GDD 0.45): denge. Can artışı raund başına %6, Bumerang/Taramalı/Buz/Bomba güçlendi. Kullanıcı testi bekliyor.
- 16 Aralık: Renk boss'ları yenilendi (GDD 0.55): Dev, Vezir (+piyon), Yarışçı, Mantar; her birinde 3 saldırı ve öfke. Kod hazır, kullanıcı testi bekliyor. Çizimler Antigravity'den gelince bağlanacak. Sıradaki: oda (hub), sonra ses.
- 16 Aralık: Bekçiler daha sık ve kendi numaralarıyla (GDD 0.56), dört yeni özel raund: elektrik kesintisi, tek renk, kuşatma, bomba yağmuru (GDD 0.57), gizli dalga kuralları: hızlı, elit, kalabalık (GDD 0.58). Kod yazıldı, Unity'de derleme ve test bekliyor (kullanıcının şarjı yoktu). Sıradaki: Kalkanlı/Çağıran/Prizma Bekçileri (çizim gelince), ara boss (eski boss'ların hafif hâlleri).
