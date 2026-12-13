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
| 5 | İçerik | Diğer bölümler, menü, arayüz | Oyun baştan sona oynanıyor | [ ] |
| 6 | Ses | Müzik ve efektler | Sesler oyunda | [ ] |
| 7 | Cila ve test | Arkadaşlara oynat, hataları düzelt | Başkası açıklamasız oynayabiliyor | [ ] |
| 8 | Yayın | WebGL build, itch.io sayfası, README'ye GIF | Link herkese açık | [ ] |

## Notlar
- Kapsam büyümeye başlarsa önce GDD'deki "Yapmayacaklarımız" listesine bak.
- Yeni fikirler aşamayı bozmasın: `docs/GDD.md` sonundaki "Belki sonra" bölümüne yazılır.
- 13 Aralık: Kullanıcının isteğiyle boss'lar dışındaki kod işleri tek seferde yapıldı (4-8. aşamaların kod tarafı): silah değiştirme ve kartlar, kalp barı, arena HUD'u, tur özeti, duraklatma menüsü, tileset, ışıklar, Pixel Perfect Camera, ekran sarsıntısı, patlama partikülleri, ses altyapısı, WebGL ayarları. Aşamaları bitirmek için kalanlar: Aseprite çizimleri (4), piksel font (5), ses dosyaları (6), arkadaş testi (7), itch.io yayını (8).
