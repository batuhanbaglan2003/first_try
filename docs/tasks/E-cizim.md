# Görev E: Çizim paketi (17 Aralık test kararları)

**Kime:** Antigravity (çizim aracı). Önce `AGENTS.md` ve `docs/ART_HANDOFF.md` dosyalarını oku; oradaki kesin ve teknik kurallar burada da geçerli.
**Neden:** 17 Aralık oyun testinde görsellerin bir kısmı eksik ya da ekranı yoruyor bulundu (`docs/arsiv/TEST_NOTLARI_2026-12-17.md`).
**Dokunabileceğin yerler:** `Assets/Art/Aseprite/`, `Tools/aseprite/`, `docs/mockups/`. Başka hiçbir yere dokunma.
**Kodu Claude Code bağlar.** Senden istenen dosyalar, etiketler ve kare sayıları. Boyut ya da etiket önerin varsa kullan ama raporda yaz.

Her çizim **beyaz / açık gri** çizilir (rengi oyun verir), aksi yazmadıkça. Neon, karanlık zemin, CRT hissi.

## Sıra
İşleri bu sırayla yap. "Önce taslak" yazanlarda **önce** `docs/mockups/E/` altına 2-3 seçenekli PNG taslak koy ve dur; kullanıcı seçince asıl dosyayı yap. Diğerlerini doğrudan yap.

### 1. Düzeltmeler (doğrudan)
- [x] **BossSpor:** sol kol kafanın içine girmiş gibi görünüyor. Kolu gövdenin yanına, kafanın altına indir. Bütün karelerde. Etiket ve kare sayısı aynı kalsın.
- [x] **BossShroom (Mantar):** sprite sol taraftan kesik yemiş gibi görünüyor (gövde ya da şapka 48 piksellik kenara dayanıp kesiliyor olabilir). Bütün kareleri kontrol et, kesilen yerleri tamamla; gerekiyorsa çizimi 1-2 piksel içeri kaydır. Etiket ve kare sayısı aynı kalsın.

### 2. Kalkanlar (önce taslak)
Kalkanlar şu an ekranı kaplıyor; bir yerden sonra sadece kalkan görünüyor. Amaç: **ince, okunaklı, az yer kaplayan** kalkanlar.
- [x] **Shield** (oyuncunun kalkanı, var olan dosya): ince bir kenar parlaması gibi olsun, kalın dolu halka değil. Etiket ve kare sayısını koru.
- [x] **ShielderShield** (yeni, 24x8 civarı): Kalkanlı düşmanın önündeki kalkan. Şu an kod düz beyaz bir dikdörtgen çiziyor. Yerine hafif kavisli, kenarı perçinli, kalkan biçimli bir parça. Etiketler: `idle` (2), `hit` (1: kurşun çarpınca parlar), `break` (3: kırılıp dağılır).
- [x] **ColorWardenAura** (yeni, 64x64): Renk Kalkancısı'nın çevresindeki alan. Şu an dolu daire. Yerine silik, kesik çizgili, yavaş dönen bir halka. Etiket: `spin` (4).
- [x] **EnemyShieldBubble** (yeni, 32x32): Renk Kalkancısı'nın başka düşmanlara verdiği kalkan. Gövdeyi saran ince bir kenar çizgisi, içi boş (yarı saydam dolgu yok, kural). Etiketler: `idle` (2), `pop` (3).

### 3. Kombo yazısı (önce taslak)
- [x] **ComboFont** (yeni): "x" işareti, 0-9 rakamları ve "KOMBO" / "COMBO" sözcükleri. Rakam başına 12x16 civarı, kalın, arcade tarzı, beyaz. Her karakter ayrı kare; etiketler: `x`, `digits` (10 kare, 0'dan 9'a), `kombo_tr`, `combo_en`. Oyun bunu öldürülen düşmanın renginde boyayıp büyütüp zıplatacak.

### 4. Harita parçaları (doğrudan)
Şu an koddan düz şekillerle çiziliyorlar. Hepsi köşeli, neon, 16x16 karo tabanlı. Beyaz çiz.
- [x] **ColorBarrier** (16x16): dalga renginde ışık duvarı karosu. `idle` (4: akan ışık).
- [x] **NeonGate** (16x16): koridor kapısı karosu. `open` (1), `warn` (2: kapanmadan yanıp söner), `closed` (2).
- [x] **SpeedLane** (16x16): hız şeridi karosu, sağa bakan oklar. `flow` (4: oklar akar). Kod döndürerek diğer yönleri yapar.
- [x] **SlidingBlock** (16x16): kayan blok karosu. `idle` (1), `warn` (2).
- [x] **ElectricFloor** (16x16): elektrikli zemin karosu. `off` (1), `warn` (2), `on` (3: kıvılcımlı).
- [x] **PitEdge** (16x16): çukur kenarı. Kenar karosu, köşe karosu (dış), köşe karosu (iç): her biri ayrı etiket `edge`, `corner_out`, `corner_in` (1'er kare). Çukurun içi karanlık; kenarda düz neon çizgi.

### 5. Boss saldırı efektleri (doğrudan)
Her biri ayrı dosya, beyaz, efekt başına 2-6 kare, etiket `play`.
- [x] **FxShockwave** (48x48): Dev'in duvara çarpma ve yere vurma şok dalgası.
- [x] **FxPunchCone** (32x32): Dev'in yumruk öncesi koni uyarısı.
- [x] **FxChessLine** (16x16, döşenebilir): Vezir'in ışın çizgisi (uyarı `warn` 2 kare, ateş `play` 3 kare).
- [x] **FxElectricTrail** (16x16, döşenebilir): Yarışçı'nın elektrik izi.
- [x] **FxAcidPool** (32x32): Mantar'ın asit havuzu (`spawn` 3, `idle` 2).
- [x] **FxSporeBall** (12x12): Mantar'ın spor topu (`idle` 2, `pop` 3).
- [x] **FxVineWall** (16x16, döşenebilir): Mantar'ın sarmaşık duvarı (`warn` 2, `idle` 2).

### 6. Silahla sıkma hissi (doğrudan)
`Weapons` dosyasına (elde tutulan silahlar) **yeni etiketler, dosyanın sonuna**; var olan kareler ve etiketler aynı kalsın.
- [x] Tek Atış: `fire_single` (3): namlu geri teper ve döner.
- [x] Pompalı: `pump_shotgun` (4): silah kafaya doğru kalkar, pompa çekilir ("çık çık"), iner.
- [x] Diğer 11 silah için `fire_<ad>` (2-3 kare): her birinin karakterine uygun kısa tepme. Önce Sniper ve Bomba, sonra kalanlar.

### 7. Boss can barı (önce taslak)
- [x] `docs/mockups/E/boss_bar_*.png`: 480x270 ekranda 2-3 seçenek. Kurallar: HUD'da oyunun dört rengi yok; beyaz, zırhlı, TV temalı bar (oyuncunun can barı gibi). Üstünde boss'un adı. %50'de öfke işareti.

## Bitti sayılması için
- Kutuların hepsi `[x]` ya da raporda neden yapılmadığı yazıyor.
- Taslak gerektirenlerde taslaklar `docs/mockups/E/` altında.
- Rapor: her yeni/değişen dosyanın adı, boyutu, etiketleri ve kare sayıları.
- Commit ve push yok.
