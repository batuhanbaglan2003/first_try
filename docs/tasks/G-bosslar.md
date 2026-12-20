# Görev G: Üç zayıf boss (Sarı Yarışçı, Yeşil Mantar, Kırmızı Dev)

**Kime:** Gemini (Antigravity, kod). Önce `AGENTS.md` ve `docs/GDD.md` 11.4 bölümünü oku.
**Neden:** 17 Aralık testi madde 36 (sarı çok basit, izi etkisiz), 37 (yeşil sıkıcı ve kolay), 32 (kırmızı kolay). Vezir (mavi) örnek alınır.
**Dokunabileceğin dosyalar:** sadece `Assets/Scripts/Boss/BossRacer.cs`, `Assets/Scripts/Boss/BossShroom.cs`, `Assets/Scripts/Boss/BossBrawler.cs`. Başka hiçbir dosya yok (`FinalBoss.cs`, `BossQueen.cs`, sahne, prefab, `.aseprite`, belge yok).
**Kurallar:** Yeni dosya, sınıf, etiket ya da çizim yok; yeni `[SerializeField]` ekleme. Mevcut çizim/efektleri ve yardımcıları kullan (`electricTrailFrames`, `shockwaveFrames`, `punchConeFrames`, `sporeBall*`, `acidPool*`, `vineWall*`, `ArenaFx`, `Shoot`, `AddLine`, `PoseAs`...). Her değişikliğin yanına kısa Türkçe yorum: `// 0.68: ...` (eski → yeni, neden). Saldırı sayısı boss başına 3'ü geçmesin; can/hasar/savaş süresi (9000 can) bugünkü seviyede kalsın. Böcek/haşere teması yok. Unity açma, commit/push yok (derleme, sahne eşitleme ve test yönetici/kullanıcıda).

## 1. Sarı: Yarışçı (`BossRacer.cs`) — koridor dash'ı
Amaç: arena dar bir koridora dönüşür, boss koridor boyunca dash atar, oyuncu üst/alt şeride kaçar; iz daha tehditkâr olur.
- [ ] **Hücum = koridor dash'ı** (mevcut serbest nişanlı `Rush` yerine):
  - Koridor: arenayı soldan sağa boydan boya geçen yatay bir şerit. Merkez çizgisi oyuncunun o anki y'sine oturur (duvar payı kadar kırpılmış), yarı genişlik ~1.6 birim. Uyarı boyunca koridorun iki kenarı paralel çizgilerle yanıp söner (mevcut hücum çizgisi stili; `AddLine`/`ArenaFx.PlaceLine`).
  - Boss hücumdan önce koridorun bir ucuna (en yakın yan duvara) sürer; uyarı ~0.9 sn (öfkedeki ikinci hücumda ~0.5 sn). Sonra koridor boyunca `RushSpeed` (~20) ile karşı duvara geçer; duvara çarpınca mevcut sersemleme + patlama kalır.
  - Hücum sırasında/hemen sonrasında koridorun iki kenarı ~1 sn elektrik yüklü kalır (mevcut elektrik izi gibi dokunana `SmallContactHp` hasarı; `SpawnTrailSeg`/`ArenaFx.Hazard` benzeri mevcut bir yolla). Oyuncu koridorun dışına (üst/alt şeride) kaçarak kurtulur.
  - Öfke (nitro) aynı: iki hücum art arda; ikinci koridor oyuncunun yeni konumuna göre yeniden çizilir, uyarısı kısa.
- [ ] **Tur (iz güçlendirme):** `TrailLife` 3→4, `TrailLifeRage` 5→6, `TrailRadius` 0.45→0.6, `TrailEvery` 0.15→0.12; `LapTime` 4→4.5; oval `arenaHalf * 0.7` → `0.78`; iz hasar kontrolü 0.1→0.08 sn. İz çizimi `FxElectricTrail` ile aynen devam etsin.
- [ ] **Tempo:** saldırı arası `Cruise(1f * Pace)` → `0.6f * Pace`; `CruiseSpeed` 6→7.5, `LapSpeed` 9→10.5. Öfkede drift (`Spin`) her seferinde 4 yöne (sol/sağ + ön/arka) mermi savursun (şu an 2 yön).
- `CurrentAttack` adları (`lap`, `rush`, `drift`) ve çizim seçimi (`drive`/`boost`, `Heading` 8 yön) aynı kalsın.

## 2. Yeşil: Mantar (`BossShroom.cs`) — yeni saldırılar ve sıkılaşan alan
Amaç: mevcut 3 saldırı ailesi (zıplama, spor, sarmaşık) daha tehditkâr ve varyasyonlu olsun.
- [ ] **Zıplama:** inişte mevcut 4 asit havuzuna ek olarak **10'lu (öfkede 12'li) yavaş spor halkası** (`Shoot`, hız ~4.5) savursun; `LandRadius` 2→2.3, `JumpShadow` 1.2→1.1, gölge takip hızı 9→11.5. Havadayken vurulamazlık aynı; öfke 3 zıplama aynı.
- [ ] **Spor topları:** `SporeBalls` 5→7 (öfkede 9), `SporeSpeed` 3→4, `SporeFuse` 2→1.6; öfkede bir top patlarken mevcut havuzun yanına 1.5 birim ötede 2 küçük havuz (`SpawnAcidPool`) daha bıraksın.
- [ ] **Sarmaşık duvarı:** her zaman **3 şerit**: mevcut iki şerit + arenayı boydan boya kesen bir şerit (oyuncunun kaçışını kapatacak şekilde; uzunluk `Clamp` ile arena kenarına kadar). `VineLife` 4→5, `VineWarn` 0.8→0.7. Öfkede dördüncü şerit: oyuncunun o anki gidiş yönüne dik ek bir şerit.
- [ ] **Tempo:** `Hover(1.4f * Pace, 1.6, 4f, 0.5f)` → `Hover(0.8f * Pace, 2.1, 4.5f, 0.5f)`.
- Mevcut çizim/efektler (`FxAcidPool`, `FxSporeBall`, `FxVineWall`) aynen kullanılsın.

## 3. Kırmızı: Dev (`BossBrawler.cs`) — sık saldırı ve sert öfke
Amaç: saldırılar sıklaşsın, öfke belirgin şekilde sertleşsin.
- [ ] **Tempo:** `Hover(0.9f * Pace, 2.2f, 5f)` → `Hover(0.5f * Pace, 2.8f, 6f)`; `SeekSight(1.5f, 2.5f)` → `SeekSight(1.0f, 3.0f)`.
- [ ] **Hücum (`Charges`):** `DashSpeed` 18→20; uyarı `ChargeWarn * (rage ? 0.8f : 1f) + 0.1f` → `... + 0.02f`; öfkedeki ikinci hücum uyarısı 0.3→0.25; sersemleme 1.1→0.9 (öfke 0.75→0.6); hücum sonu halka `ChargeWave` 13→16; patlama görseli 1.6→1.8. Öfke 4 hücum (2 çift) aynı.
- [ ] **Yere vurma (`Slam`):** `SlamAir` 0.8→0.65, `SlamRing` 18→20, patlama görseli 2.2→2.5. Öfkede **çift halka:** ilk halkadan 0.35 sn sonra dönüşümlü açıyla ikinci bir 12'li halka.
- [ ] **Üçlü yumruk (`Combo`):** `PunchWarn` 0.35→0.28, `PunchReach` 4→4.5, `PunchBullets` 5→6. Öfkede **4 yumruk**; dördüncüsü geniş koni (72°) ve 7 mermi. Yumruk adımı 0.12→0.16 sn.
- Mevcut çizim/efektler (`shockwaveFrames`, `punchConeFrames`, `PoseAs` etiketleri `charge`/`jump`/`land`/`punch`) aynen kullanılsın.

## Bu görevde OLMAYANLAR (yapma)
- Çekirdek (`FinalBoss.cs`) ve Vezir (`BossQueen.cs`) değişmez.
- Yeni çizim/aseprite/mockup yok (çizim gerekiyorsa raporda öner).
- Can, hasar, boss canı (9000), ölüm/bitiş ekranı, HUD, sahne/prefab yok.
- Yeni silah, düşman, mekanik yok.

## Bitti sayılması için
- Kutular `[x]`.
- Rapor (Türkçe): değişen dosyalar, her sayının eski → yeni listesi, eklenen/çıkarılan davranışlar, uygulayamadığın ya da farklı yaptığın şeyler ve nedeni.
- Commit/push yok; Unity açma yok.
