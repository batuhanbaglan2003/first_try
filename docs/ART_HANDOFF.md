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
| Boss'lar (yeniden çizilecek) | BossKoc, BossGozcu, BossKovan, BossSpor, BossCekirdek | bosses_gen |
| Arayüz | HudTV, HudBarFill, HudBarBack, HudBarNoise, HudArmor, HudHeart, HudShield, OrbIcons | hud_gen |
| Menü | UiBezel, UiScreen, UiButton | ui_gen |
| Arena | WallBlock, WallFace, WallFrame, FloorA, FloorB | arena_gen |

## Sıradaki çizim işleri
- Boss'ların yeni hikâyeye göre yeniden çizimi.
- Boss arenası ve odanın zemin ve duvarları, arenadaki yeni görünüme uygun.
- Hikâye: açılıştaki resimli anlatım, çocuğun sahte odası, anne, iki NPC (rehber ve önce düşen çocuk).

## Teslim
1. Dosyayı `Assets/Art/Aseprite/` altına kaydet.
2. Kullanıcı Claude Code'a "şu dosya hazır, bağla" der. Claude Code dosyayı Unity'ye bağlar, kullanıcı oyunda dener.
3. Dokunma:
   - `Assets/Scripts/`, `Assets/Scenes/`, `Assets/Prefabs/` (Claude Code'un işi).
   - `Library/`, `Temp/`, `Logs/` (Unity'nin klasörleri).
4. Git: commit ve push sadece kullanıcı isteyince yapılır.
