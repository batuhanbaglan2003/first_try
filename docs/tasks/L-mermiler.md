# Görev L: Mermi çizimleri, büyük ve ayırt edilir

**Kime:** Gemini (Antigravity, çizim). Önce `AGENTS.md` ve `docs/ART_HANDOFF.md` oku.
**Neden:** Kullanıcı: "silahların mermileri hâlâ boncuk atıyor". I paketindeki mermiler 6x3 gibi çok küçük; oyunda 1 piksel = 1 piksel çiziliyor ve arkasındaki yuvarlak ışıma çizimi yutuyor, hepsi aynı top gibi görünüyor.
**Kod tarafı (Claude Code yaptı):** çarpışma kutusu artık çizim boyutundan bağımsız. Mermiyi büyütmek isabet alanını değiştirmez; serbestçe büyütebilirsin.

## İş
Aşağıdaki 11 mermi dosyasını **yeni boyutta baştan çiz**. Etiket adı ve kare sayısı aynı kalır (kod bunlara bağlı). Katman adı `Body`.
Mermiler **sağa bakar** (kod döndürür), **beyaz/açık gri** çizilir (kod silah rengiyle boyar), koyu kontur `#14161F` 1 piksel. Renkler: `#14161F`, `#8A8FA8`, `#C9CCD9`, `#F2F2F2`. Yarı saydam piksel yok.
Her mermi bir bakışta **silahını anlatsın**; ikisi birbirine benzemesin.

| Dosya | Yeni boyut | Etiket (kare) | Fikir |
|---|---|---|---|
| BulletSingle | 10x6 | fly(2) | kısa, sivri uçlu mermi |
| BulletTriple | 10x6 | fly(2) | üçgen başlı, Tek Atış'tan farklı |
| BulletAuto | 9x4 | fly(2) | ince uzun, arkası izli |
| BulletSniper | 22x5 | fly(2) | çok uzun, iğne gibi, arkada iz |
| BulletShotgun | 7x7 | fly(2) | köşeli saçma parçası (yuvarlak top değil) |
| BulletIce | 12x7 | fly(2) | buz kristali / sivri buz parçası |
| BulletFlame | 12x12 | fly(4) | büyüyüp sönen alev dili |
| BulletBoomerang | 14x14 | spin(4) | gerçek bumerang şekli (V/L kollu), 4 karede 90° döner |
| BulletBomb | 10x10 | fly(2) | fitilli bomba, fitil kıvılcımı yanıp söner |
| BulletRocket | 16x8 | fly(2) | roket gövdesi + egzoz alevi (2 karede alev değişir) |
| BulletMines | 12x12 | idle(2) | yerde duran mayın, ortada yanıp sönen ışık |

## Sınırlar
- Betik: `Tools/aseprite/task_l_bullets.py`, **sadece** bu 11 dosyayı yazar. Başka hiçbir `.aseprite` dosyasını yeniden üretme.
- Kontrol sayfası: `docs/mockups/L/mermiler.png`: her mermi koyu zeminde 6 kat büyük, yanında 1x hâli, bir de silah renklerinden biriyle boyanmış hâli (kırmızı `#FF4D5E`, mavi `#4DA6FF`, sarı `#FFD84D`, yeşil `#5CE07A`).
- Hit*.aseprite, BeamLaser, `.meta`, kod, sahne yok. Commit yok.
- Kabuk komutu çalıştıramıyorsan betiği çalışır şekilde yaz; Claude Code çalıştırır.

## Rapor (Türkçe)
Her dosya: boyut, etiket, kare sayısı, bir cümle fikir.
