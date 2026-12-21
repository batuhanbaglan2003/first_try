# Görev M: TV kasası tasarımı (önce taslak)

**Kime:** Gemini (Antigravity, çizim). Önce `AGENTS.md` ve `docs/ART_HANDOFF.md` oku.
**Neden:** CRT ekranın TV'li modunda görüntü bir televizyon kasasının içinde. Şu anki kasa kodla çizilmiş düz gri plastik; kullanıcı "sağlam bir tasarım lazım" dedi.

## Düzen (değişmez, kod buna göre)
Ekran 640x360 referans. Oranlar ekranın kesri (sol-alt köşeden):
- **Ekran ağzı:** x 0.03–0.97, y 0.17–0.965 (yuvarlak köşeli; köşeler bombe yüzünden kavisli kesilir). Ağzın içi oyun.
- **Alt panel:** x 0.03–0.97, y 0.02–0.15. Burada arayüz durur: solda can barı (~150 px) ve atılma ikonu, ortada 4 renk sayacı, sağda silah kartları (26x34 kartlar, yelpaze ~150 px genişlik). Panelin bu öğeleri okunur bırakması gerek: koyu, sade bir zemin.
- Kalan her yer kasa (üst kenar ~12 px, yanlar ~19 px).

## İş: 3 taslak
`docs/mockups/M/tv_kasasi.png`: 3 seçenek alt alta, her biri 640x360 tam ekran görünüş, 1x (piksel sanat, büyütme yok); başlıkları üstte.
- Her seçenekte ağzın içine `docs/mockups/CRT/oyun_karesi.png` (640x360 oyun karesi) konsun; ağzın dışı kasa.
- Panelde örnek arayüz (beyaz can barı + kırmızı kalp, 4 renk kare + sayı, 3 kart) çiz ki okunurluk görülsün.
- Tarz fikirleri (sen geliştir): A) 80'ler ahşap kaplamalı TV (koyu ceviz + krom şerit, panelde düğme/hoparlör ızgarası süsü), B) koyu antrasit plastik, ince kabartma çizgiler, köşelerde vida, sağ altta güç ışığı, C) atari kabini havası: koyu kasa, kenarda ince neon şerit (oyun renkleri: kırmızı #FF4D5E, mavi #4DA6FF, sarı #FFD84D, yeşil #5CE07A), panel kontrol paneli gibi.
- Kasa oyunun önüne geçmesin: göze batmayan koyu tonlar, ince ayrıntı. Ağız kenarında ekran camının derinliği (iç gölge / kalın kenar) hissi olsun.
- Böcek/örümcek teması yasak.

## Sınırlar
- Betik: `Tools/aseprite/task_m_tv_mockup.py`. PNG okumak için `Tools/aseprite/crt_mockup.py` içindeki `read_png` kullanılabilir; yazmak için `common.png`.
- Sadece taslak. `.aseprite`, kod, sahne, `.meta` yok. Commit yok.
- Kabuk komutu çalıştıramıyorsan betiği çalışır yaz; Claude Code çalıştırır.

## Rapor (Türkçe)
Her seçenek bir-iki cümle.

## Tur 2 (kullanıcı B'yi seçti: "B'nin daha düzgün hâlini istiyorum")
`docs/mockups/M/tv_kasasi_b2.png`: B'nin iki rafine sürümü (B1, B2) alt alta, aynı 640x360 düzen, aynı oyun karesi. Betik: `Tools/aseprite/task_m_tv_b2.py` (task_m_tv_mockup.py'deki yardımcıları içe aktarabilirsin, o dosyayı değiştirme).
İyileştirmeler:
- Daha temiz, daha az gürültü: oluk ve dikişler simetrik ve düzenli aralıklı; yarım/kesik kalan çizgi yok. Kasa yüzeyinde çok hafif dikey ışık geçişi (üst biraz açık, alt koyu), 3 ton yeterli.
- Ekran ağzı: daha belirgin cam derinliği: ağzın çevresinde 5-6 px kademeli pahlı yuva (sol-üst koyu gölge, sağ-alt ince açık kenar), köşeler yuvarlak ve temiz.
- Vidalar dört köşede aynı ölçü ve hizada; kasa kenarından eşit uzaklıkta.
- Alt panel: kasaya gömülü tek parça koyu yuva, çevresinde ince pah; içinde üç bölge (can+atılma | sayaçlar | kartlar) çok silik ayırıcılarla; panel arayüzü net okutmalı.
- Güç ışığı ve düğmesi sağ altta, panelin dışında, düzgün hizalı; isteğe bağlı küçük bir marka plakası (yazısız, ince gümüş şerit) panelin üstünde ortada.
- B1: düz mat antrasit. B2: aynı ama yanlarda ince dikey hoparlör ızgarası ve hafif sıcak gri ton.
