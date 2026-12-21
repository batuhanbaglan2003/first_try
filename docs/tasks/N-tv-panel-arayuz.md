# Görev N: TV'li modda alt panel arayüzü (önce taslak)

**Kime:** Gemini (Antigravity, çizim). Önce `AGENTS.md`, `docs/ART_HANDOFF.md` oku.
**Neden:** TV'li CRT modunda (kasa B1: `Assets/Resources/CrtBezelB1.png`, 640x360) normal arayüz parçaları alt panele taşındı ama kötü duruyor (kullanıcı: "gerekirse televizyon ekranına geçince başka tasarımlar gelmesi lazım"):
- Arenada: can göstergesi (küçük TV ikonu + 6 bölmeli beyaz bar + sayı "150"), atılma göstergesi (büyük kırmızı daire içinde koşan adam ikonu, 34 px, panelde çok iri), 4 renk sayacı (üçgen/damla/elmas/kare ikon + sayı), silah kartları yelpazesi (5 kart, 26x34, seçili kart büyük ve yukarıda, üstünde tuş numarası, altında mermi sayısı) panelin üstünden ve altından taşıyor.
- Hub'da: panelde yalnızca 4 renk sayacı var, panelin geri kalanı büyük boş siyah alan: kötü.

## Panel ölçüsü (değişmez)
Ekran 640x360. Panel: x 0.03–0.97, y 0.02–0.15 (sol-alttan) = yaklaşık **602x47 px**, ekranın altında. Panelin yeri `CrtBezelB1.png`'deki koyu yuva.

## İş: taslak sayfası
`docs/mockups/N/tv_panel.png`: 4 görünüm alt alta, her biri 640x360 tam ekran, 1x (piksel sanat), başlıkları üstte:
1. **Arena A**, 2. **Arena B**: panel için iki farklı arayüz düzeni.
3. **Hub A**, 4. **Hub B**: Hub'da panel boş kalmasın diye iki fikir.
- Zemin: `CrtBezelB1.png` (saydam ekran ağzına `docs/mockups/CRT/oyun_karesi.png` koy, ağız dışını doku bırakır).
- Panel öğeleri **panelin içine sığmalı** (47 px yükseklik; hiçbir şey taşmasın), TV'nin kendi göstergeleri gibi görünmeli: LED/segment ekran, küçük gömülü göstergeler, ince çerçeveli bölmeler. Sade ve okunur.
- Arena öğeleri: can (bar + sayı; kalp ya da küçük TV ikonu), atılma (küçük dolum göstergesi, 12-16 px), 4 renk sayacı, silah yuvaları (5 yuva sıra hâlinde, seçili olan belirgin; tuş numarası ve varsa mermi sayısı; kartlar küçük ikonlu yuvalar olabilir).
- Hub fikirleri (sen geliştir): sayaçları büyük segment rakamlarla ortala ve yanlara TV kontrolleri (kanal göstergesi "CH", ses barları, düğmeler) koy; ya da sayaçlar + kısa durum göstergesi (en iyi dalga, sonraki boss gibi değil: kullanıcı istatistik istemiyor; yalnızca süs/kontrol).
- Renkler: oyun renkleri kırmızı #FF4D5E, mavi #4DA6FF, sarı #FFD84D, yeşil #5CE07A; arayüz beyaz #F2F2F2, gri #8A8FA8, koyu #14161F. Yazı yok denecek kadar az (sayılar hariç).
- Böcek/örümcek teması yasak.

## Sınırlar
- Betik: `Tools/aseprite/task_n_panel_mockup.py`. PNG okumak için `Tools/aseprite/crt_mockup.py` `read_png` (RGBA dosyayı okuyabilmesi için gerekirse kendi okuyucunu yaz), yazmak için `common.png`.
- Sadece taslak; kod, sahne, `.aseprite`, `.meta` yok. Commit yok. Kabuk komutu çalıştıramıyorsan betiği çalışır yaz; Claude Code çalıştırır.

## Rapor (Türkçe)
Her görünüm bir-iki cümle.
