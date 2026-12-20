# Görev I: Çizim paketi (Bekçiler, saldırı/ölüm kareleri, mermiler)

**Kime:** Gemini (Antigravity, çizim). Önce `AGENTS.md` ve `docs/ART_HANDOFF.md` dosyalarını oku; oradaki kesin ve teknik kurallar burada da geçerli.
**Neden:** 17 ve 19 Aralık test notları: 9a, 33 (`docs/arsiv/TEST_NOTLARI_2026-12-17.md`), T4 (`docs/PLAN.md`, 2. test notları).
**Dokunabileceğin yerler:** `Assets/Art/Aseprite/`, `Tools/aseprite/`, `docs/mockups/I/`. Başka hiçbir yere dokunma (bu görev dosyasındaki kutular hariç).
**Kodu Claude Code bağlar.** Senden istenen dosyalar, etiketler ve kare sayıları. Boyut ya da etiket önerin varsa raporda yaz; tabloyu kendin değiştirme.

Ortak kurallar:
- Hepsi **beyaz / açık gri** (rengi oyun verir). Neon, karanlık zemin, CRT hissi. Böcek/örümcek/haşere yok. Yarı saydam piksel yok.
- **Var olan dosyalarda** etiket adları, kare sayıları, kare sırası ve katman adları aynı kalır. Var olan kareleri yeniden çizebilirsin; **yeni etiketler dosyanın sonuna** eklenir.
- Kullanıcının elle düzelttiği bir dosya varsa üstüne yazma, önce sor (emin değilsen `git log -- <dosya>` ile bak).
- Var olan karelerin çoğu `Tools/aseprite/add_char_anims.py` ile otomatik (sıkıştırma/kaydırma) üretildi; bu pakette amaç onları **elle çizilmiş gibi, okunaklı** hâle getirmek.

## Sıra
"Önce taslak" yazanlarda **önce** `docs/mockups/I/` altına 2-3 seçenekli PNG koy ve dur; kullanıcı seçince asıl dosyaları yap.

### 1. Taslaklar (önce taslak, sonra dur)
- [x] `docs/mockups/I/guardian_opt1-3.png`: GuardianRunner ve GuardianShooter için 3 farklı yön. Normal düşmanla yan yana, oyun ölçeğinde. Bekçi bir bakışta "büyütülmüş normal düşman" değil, **ayrı, zırhlı, tehditkâr** bir karakter olarak okunmalı (ek zırh, farklı siluet, parlayan çekirdek vb.).
- [x] `docs/mockups/I/moves_opt1-3.png`: Runner `lunge` + `death` ve Shooter `warn` + `death` için 3 farklı çizim tarzı (kare kare şerit).
- [x] `docs/mockups/I/bullets_opt1-2.png`: 13 silahın mermisi ve vuruş efekti, 2 seçenek, koyu zemin üstünde silah renkleriyle boyanmış önizleme.

### 2. Bekçilere ayrı çizim (9a)
7 Bekçi dosyası var ama testte normal düşmanın büyütülmüşü gibi göründü. Seçilen taslağa göre **bütün karelerini yeniden çiz**; boyut, etiket, kare sayısı aynı. Sonra sondaki yeni etiketleri ekle.

| Dosya | Boyut | Var olan etiketler (aynı kalır) | Sona eklenecek |
|---|---|---|---|
| [x] GuardianRunner | 36x36 | walk(4) hit(1) death(6) | walk_down(4) walk_up(4) hit_down(1) hit_up(1) lunge(2) lunge_down(2) lunge_up(2) |
| [x] GuardianShooter | 36x36, katman `Body`+`Gun` | idle(2) fire(1) hit(1) death(6) | warn(2) |
| [x] GuardianExploder | 36x36 | walk(4) swell(3) hit(1) death(6) | walk_down(4) swell_down(3) walk_up(4) swell_up(3) hit_down(1) hit_up(1) |
| [x] GuardianDasher | 36x36 | idle(2) dash(1) hit(1) death(6) | warn(2) |
| [x] GuardianShielder | 48x48 | walk/walk_down/walk_up(4'er) hit, hit_down, hit_up(1'er) death, death_down, death_up(6'şar) | block(1) block_down(1) block_up(1) |
| [x] GuardianSummoner | 36x36 | idle/call (+_down, _up, 2'şer) hit(1'er) death(6'şar) | yok |
| [x] GuardianPrism | 48x48 | spin/spin_down/spin_up(4'er) hit(1'er) death(6'şar) | warn(2) warn_down(2) warn_up(2) |

### 3. Karakter saldırı ve ölüm kareleri (33)
Etiketler zaten var; **kareleri yeniden çiz**, sayılar aynı. Yön satırı olan dosyalarda `_down` ve `_up` sürümleri de. Saldırı karesi bir bakışta "şimdi saldıracak" demeli; ölüm her tipte kendi tarzında, son kare neredeyse boş.

Öncelik A (en sık görülenler):
- [x] **Player** 16x24: `shoot_side/down/up` (2), `hit_side/down/up` (1).
- [x] **Runner** 24x24: `lunge` (2) dalış, `death` (4) öne yuvarlanıp parçalanma, `hit` (1).
- [x] **Shooter** 24x24 (`Body`+`Gun`): `warn` (2) namlu parlar, `fire` (1), `death` (4) silah düşer gövde çöker, `hit` (1).
- [x] **Dasher** 24x24: `warn` (2) çömelip titreme, `dash` (1), `death` (4), `hit` (1).
- [x] **Exploder** 24x24: `swell` (3) daha korkutucu şişme (test O10: "korkutucu olsun"), `hit` (1). Ölüm yok, patlama zaten var.
- [x] **BossBrawler** (kırmızı boss Dev, 48x48): `punch` (2), `charge` (2), `land` (1). Not: 33'teki "kırmızı dahil" böyle anlaşıldı; yanlışsa atla ve raporda yaz.

Öncelik B (kalanlar, `hit` + `death` (4) + özel etiket):
- [x] Splitter (death: ortadan yarılma) · [x] Shielder (`block` 1) · [x] Summoner (`call` 2) · [x] Chameleon (`shift` 2) · [x] Orbiter (`warn` 2) · [x] Prism 32x32 (`warn` 2) · [x] ColorWarden 32x32 (`cast` 2) · [x] Miner (`drop` 2) · [x] Blinker (`fade` 3) · [x] Swarm 10x10 (`death` 2) · [x] Minion 12x12 (`death` 2)

### 4. Mermi sprite'ları ve vuruş efektleri (T4)
Şu an mermiler koddan çizilmiş küçük şekiller. Her silaha ayrı dosya. Mermiler **sağa bakar** (kod döndürür), arkasına kod ışıma ekler. **Mermi boyutu çarpışma kutusunu belirler**: aşağıdaki boyutlar bugünküyle aynı, değiştirme; daha büyük gerekiyorsa raporda öner.

| Silah | Mermi dosyası | Boyut | Etiket | Vuruş dosyası | Boyut | Etiket |
|---|---|---|---|---|---|---|
| [x] Tek Atış | BulletSingle | 6x3 | `fly` (2) | HitSingle | 12x12 | `play` (3) |
| [x] Üçlü Atış | BulletTriple | 6x3 | `fly` (2) | HitTriple | 12x12 | `play` (3) |
| [x] Taramalı | BulletAuto | 6x3 | `fly` (2) | HitAuto | 8x8 | `play` (2) |
| [x] Sniper | BulletSniper | 12x2 | `fly` (2) | HitSniper | 16x16 | `play` (4): delip geçen çizgi |
| [x] Pompalı | BulletShotgun | 5x5 | `fly` (2) | HitShotgun | 12x12 | `play` (3) |
| [x] Buz Tüfeği | BulletIce | 6x3 | `fly` (2): buz kristali | HitIce | 16x16 | `play` (4): kırılan buz |
| [x] Alev | BulletFlame | 8x8 | `fly` (4): büyüyüp sönen alev | HitFlame | 12x12 | `play` (3): kıvılcım |
| [x] Şimşek | BulletLightning | 12x4 | `fly` (3): titreşen ark parçası | HitLightning | 16x16 | `play` (3): çakma |
| [x] Bumerang | BulletBoomerang | 8x8 | `spin` (4) | HitBoomerang | 12x12 | `play` (3) |
| [x] Bomba Atar | BulletBomb | 6x6 | `fly` (2) | HitBomb | 32x32 | `play` (5): patlama |
| [x] Güdümlü Roket | BulletRocket | 8x4 | `fly` (2): egzoz alevi | HitRocket | 32x32 | `play` (5): patlama |
| [x] Mayın Bırakıcı | BulletMines | 8x8 | `idle` (2): yanıp sönen ışık | HitMines | 32x32 | `play` (5): patlama |
| [x] Lazer | BeamLaser | 16x6, yatay döşenebilir | `flow` (3) | HitLaser | 12x12 | `play` (3): yanık noktası |

## Bilerek yok
- **T1 (seçili silah kartına parlama):** 15 Aralık'ta kodla yapıldı (`Assets/Scripts/UI/WeaponCards.cs`, GDD 0.31: seçili kart silah renginde nabız gibi parlar). Listeye konmadı.
- ŞAMPİYON (üst kademe, ara boss) çizimi, düşman mermisi (`BulletEnemy`), oda: bu pakette yok.

## Bitti sayılması için
- Kutuların hepsi `[x]` ya da raporda neden yapılmadığı yazıyor. Taslaklar `docs/mockups/I/` altında.
- Rapor (Türkçe): her yeni/değişen dosyanın adı, boyutu, etiketleri ve kare sayıları; kullandığın/eklediğin `Tools/aseprite/` betikleri.
- Commit ve push yok.
