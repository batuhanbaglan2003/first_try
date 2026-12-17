# Çizim devir notu (çizim aracı için)

Bu not, oyunun çizimlerini devralan araç (Gemini / Antigravity) içindir. Kod ve Unity tarafı Claude Code'da kalır. İkisi `Assets/Art/Aseprite/` klasöründe buluşur.

## Oyun kısaca
- 2D, yukarıdan hafif önden (3/4) bakışlı arena nişancı oyunu. Unity 6 (URP), pixel art.
- Hikâye: bozuk bir oyun konsolunun içine düşen çocuk. Düşmanlar virüsün bozduğu eski oyun karakterleri, robotlar ve donanım parçaları.
- Ayrıntılar: `docs/GDD.md`. Görsel kurallar 14. bölümde, değişiklik geçmişi en üstte.
- Oyunun adı yok. "Dört Tüp" sadece çalışma adı.

## Kesin kurallar
1. **Böcek, örümcek, haşere teması yok.** Hiçbir çizimde.
2. **Dört oyun rengi:** kırmızı #E43B44, mavi #3B7DDD, sarı #F4C430, yeşil #3FBF5F. Düşmanlar, orb'lar ve tüp dolgusu **beyaz ya da açık gri** çizilir. Rengi oyun koddan verir (GDD 14.3).
3. **Arayüz ve menülerde bu dört renk kullanılmaz.** Sadece beyaz ve gri. Kırmızı yalnızca hasar ve az can için.
4. **Görünüm:** Arcade + eski CRT ekran hissi. Karanlık zemin, ışıkla verilen atmosfer.
   - Kaçınılacaklar: rastgele gürültü dokusu ("yapay zekâ işi" görünümü), Paint'te çizilmiş gibi düz şekiller, sıkıcı gri plastik.
   - Arena duvarları dalga renginde parlayan neon hatlardır.
5. **Kullanıcının elle düzelttiği bir `.aseprite` dosyasının üstüne yazılmaz.** Değişiklik gerekiyorsa önce sorulur.
6. **Büyük görsel değişikliklerden önce** kullanıcıya 2-3 seçenekli küçük taslak gösterilir.

## Teknik kurallar (oyuna bağlanabilmesi için)
- Her çizim bir `.aseprite` dosyası, `Assets/Art/Aseprite/` altında. Unity'nin Aseprite Importer'ı doğrudan okur.
- **16 piksel = 1 birim.** Point filtre, yumuşatma yok, yarı saydam kenar yok.
- **Boyutlar:**
  - Oyuncu 16x24.
  - Normal düşman 24x24, güçlü düşman 32x32, minyon 12x12, Sürü 10x10.
  - Boss 48x48.
  - Zemin karosu 16x16.
- **Katman adları:** Ana katman `Body`. Ek parçalar ayrı katman: oyuncuda `Scarf`, nişancılarda `Gun`. Katman adını değiştirmek oyunu bozar.
- **Animasyonlar Aseprite etiketleri (tag) ile yapılır.** Örnekler: `idle`, `walk`, `attack`.
  - Mevcut bir dosyada kare sayısı ya da etiket adı değişecekse Claude Code'a haber ver. Kod bu sayılara bağlı.
- **Palet:** `Assets/Art/Aseprite/DortTup.gpl`. GDD 14.2'deki tonlar.
- **Ortak yardımcı:** Mevcut çizimler `Tools/aseprite/*_gen.py` betikleriyle üretildi.
  - `common.py` içinde palet, `write_aseprite` (Lua betiği yazıp Aseprite'ı çalıştırır) ve PNG önizleme bulunur.
  - Bu betikler kullanılabilir de, Aseprite'ta elle çizmek de olur.

## Mevcut çizimler
| Grup | Dosyalar | Üretici |
|---|---|---|
| Oyuncu | Player, Shield | player_gen, shield_gen |
| Silahlar | Weapons | weapons_gen |
| Düşmanlar | Runner, Shooter, Exploder, Dasher, Splitter, Swarm, Shielder, Summoner, Chameleon, Orbiter, Prism, ColorWarden, Miner, Minion, Blinker | enemies_gen, enemies2_gen |
| Boss'lar (yeniden çizilecek; renk boss'ları 0.55'te Dev, Vezir + Piyon, Yarışçı, Mantar oldu, konsept aşamasında) | BossKoc, BossGozcu, BossKovan, BossSpor, BossCekirdek | bosses_gen |
| Arayüz | HudTV, HudBarFill, HudBarBack, HudBarNoise, HudArmor, HudHeart, HudShield, OrbIcons | hud_gen |
| Menü | UiBezel, UiScreen, UiButton | ui_gen |
| Arena | WallBlock, WallFace, WallFrame, FloorA, FloorB | arena_gen |

## Sıradaki çizim işleri
- Boss'ların yeni hikâyeye göre yeniden çizimi.
- Boss arenası ve odanın zemin ve duvarları, arenadaki yeni görünüme uygun.
- Hikâye: açılıştaki resimli anlatım, çocuğun sahte odası, anne, iki NPC (rehber ve önce düşen çocuk).

## Yeni renk boss'ları (GDD 0.55, 16 Aralık)
Kullanıcının seçtiği konseptler: Kırmızı 1A (Perçinli Dev Boksör), Mavi 2B (Prizma Mızraklı Vezir + Mızraklı Nöbetçi Piyon), Sarı 3A (80'ler Geniş Turbo), Yeşil 4B (Yarılmış Şapkalı Kök Canavarı).
Hepsi **beyaz/açık gri** çizilir (renk koddan), 3/4 bakış (araba hariç), ana katman `Body`. Etiket adları ve kare sayıları aşağıdaki gibi olmalı; kod bunlara bağlanacak.

| Dosya | Boyut | Etiketler (kare sayısı) | Not |
|---|---|---|---|
| BossBrawler | 48x48 | `idle` (2), `walk` (4), `charge` (2), `jump` (1), `land` (1), `punch` (2), `stun` (2) | `charge` öne eğilmiş koşu; `jump` havada büyük gövde; `land` yere vurmuş çömelme; `punch` 1. kare geri çekiş, 2. kare yumruk ileri |
| BossQueen | 48x48 | `idle` (2), `aim` (1), `cast` (2), `vanish` (2) | `aim` mızrak nişanda (nişan ışını); `cast` mızrak yukarıda, 8 yönlü çizgi ateşi; `vanish` ışınlanırken parçalanıp kaybolma |
| BossPawn | 24x24 | `idle` (2), `walk` (2), `fire` (1) | Mızraklı nöbetçi piyon; `fire` mızrağı öne uzatmış |
| BossRacer | 48x48 | `drive` (8: yön başına 1 kare; sağ, sağ-üst, üst, sol-üst, sol, sol-alt, alt, sağ-alt sırasıyla), `boost` (8, aynı yön sırası, egzoz alevli), `stun` (1) | Tam üstten görünüş (tek istisna). Drift ayrı çizim değil, kod `drive` karelerini döndürür |
| BossShroom | 48x48 | `idle` (2), `crouch` (1), `air` (1), `land` (1), `spit` (2), `roots` (2) | `crouch` zıplamaya hazırlık; `air` havada; `spit` şapka yarığından spor püskürtme; `roots` kökleri yere saplamış (sarmaşık duvarı) |

## Yeni Bekçi çizimleri (GDD 0.56, 16 Aralık)
Kalkanlı, Çağıran ve Prizma da Bekçi olabilecek. Mevcut `GuardianRunner` vb. gibi: tipin büyük, daha zırhlı/tehditkâr hâli, beyaz çizilir.
**Etiket adları, kare sayıları, yön satırları ve katmanlar normal dosyasıyla birebir aynı olmalı** (kod normal dosyanın düzenini bekler).

| Dosya | Boyut | Normal dosya | Fikir |
|---|---|---|---|
| GuardianShielder | 48x48 | Shielder (32x32) | Kalkanı iki katı genişlikte, ön ve yanları saran duvar gibi; kalkan kenarında perçinler |
| GuardianSummoner | 36x36 | Summoner (24x24) | Etrafında yarım halka hâlinde 3 küçük yavru yuvası, çağırma karesinde yuvalar açık |
| GuardianPrism | 48x48 | Prism (32x32) | Çok yüzlü, içinde kırılan ışık çizgileri; atak karesinde ön yüzü parlıyor |

Küçük efekt:
| Dosya | Boyut | Etiketler | Fikir |
|---|---|---|---|
| GuardianShard | 8x8 | `spin` (2) | Patlayan Bekçisi ölünce saçılan parça: köşeli metal kıymık |

## Karakterlere yeni hareketler (16 Aralık)
Şu an çoğu düşmanda sadece yürüme var. Her karaktere aşağıdaki **yeni etiketler mevcut dosyanın içine eklenir**.
- **Var olan etiketlere ve karelere dokunma** (ad, sıra, kare sayısı aynı kalsın); yeni kareler dosyanın sonuna, yeni etiketlerle.
- Yön satırı olan dosyalarda (`_down`, `_up` etiketleri olanlar) yeni etiketlerin de `_down` ve `_up` sürümleri yapılır.
- Ortak etiketler:
  - `hit` (1 kare): vurulunca geri sarsılma, gövde sıkışmış/yamulmuş.
  - `death` (4 kare): ölüm; her tip kendi tarzında dağılır (aşağıda). Son kare neredeyse boş.
  - `warn` (2 kare): saldırıdan hemen önceki hazırlık (aşağıda yazanlarda).

| Dosya | Var olan | Eklenecek | Not |
|---|---|---|---|
| Player | idle_side, walk_side, dash_side | `hit_side` (1), `shoot_side` (2) | Ölüm zaten PlayerDeath'te |
| Runner | walk | hit, death, `lunge` (2) | Ölüm: öne yuvarlanıp parçalanır; lunge: saldırıya dalış |
| Shooter | idle, fire | hit, death, warn | warn: namlu parlar; ölüm: silahı düşer, gövde çöker |
| Exploder | walk, swell | hit | Ölümü zaten patlama |
| Dasher | idle, dash | hit, death, warn | warn: yere çömelip titreme |
| Splitter | walk | hit, death | Ölüm: ortadan ikiye yarılır |
| Swarm | fly | death (2) | Küçük, kısa sönme |
| Shielder | walk | hit, death, `block` (1) | block: kalkana mermi çarpınca kalkan parlar |
| Summoner | idle, call | hit, death | |
| Chameleon | walk | hit, death, `shift` (2) | shift: renk değiştirirken titreşip bozulma |
| Orbiter | fly | hit, death, warn | |
| Prism | spin | hit, death, warn | warn: ışından önce ön yüz parlar |
| ColorWarden | walk | hit, death, `cast` (2) | cast: renk kalkanı verirken |
| Miner | walk | hit, death, `drop` (2) | drop: mayın bırakırken eğilir |
| Minion | walk | death (2) | |
| Blinker | float, fade | hit, death | |
| Guardian* (7 dosya) | normal dosyanın etiketleri | hit, death | Bekçi ölümü daha büyük ve gösterişli (6 kare) |

Öncelik sırası: Player, Runner, Shooter, Dasher, Exploder (en sık görülenler) → kalan düşmanlar → Bekçiler.

## Oda (hub) yeniden düzeni (16 Aralık)
**DURDURULDU:** 3 taslak kullanıcı tarafından reddedildi. Oda kullanıcı ve Claude Code tarafından baştan tasarlanacak; yeni iş tarifi gelene kadar oda üzerinde çalışma yapma.

Odanın eşyaları hazır (HubTV, HubDesk, HubBed, HubBookshelf, HubArcade, HubDoor, HubTubeBack), ama sahnedeki yerleşim eski ve kullanıcı beğenmiyor.
- **İş:** Odanın 480x270 ekran boyutunda **2-3 farklı yerleşim taslağı** (PNG). Eşyaların yerleri, zemin, duvar, ışık. Oyuncu figürü ölçek için bir köşede.
- Odada olması gerekenler (GDD 12): TV (portal, arenaya giriş), dört tüp, silah standı, gelişim standı, boss kapısı (arka duvar), arcade masası, yatak, masa, kitaplık.
- Kurallar: oyuncu ortada rahat dolaşabilmeli; etkileşimli eşyalar (TV, standlar, tüpler, boss kapısı, arcade) kolay seçilmeli ve birbirine çok yakın olmamalı.
- Taslaklar `docs/mockups/` altına. Kullanıcı seçince Claude Code sahneye kurar.

## Düzeltme: yeşil ara boss (17 Aralık)
Arenadaki yeşil sprite'ta (büyük ihtimalle `BossSpor`) sol kol kafanın içine girmiş gibi görünüyor. Kolu gövdenin yanına, kafanın altına indir; kafa ve kol ayrı okunmalı. Bütün karelerde aynı düzeltme. Etiketler ve kare sayısı değişmesin.

## Teslim
1. Dosyayı `Assets/Art/Aseprite/` altına kaydet.
2. Kullanıcı Claude Code'a "şu dosya hazır, bağla" der. Claude Code dosyayı Unity'ye bağlar, kullanıcı oyunda dener.
3. Dokunma:
   - `Assets/Scripts/`, `Assets/Scenes/`, `Assets/Prefabs/` (Claude Code'un işi).
   - `Library/`, `Temp/`, `Logs/` (Unity'nin klasörleri).
4. Git: commit ve push sadece kullanıcı isteyince yapılır.
