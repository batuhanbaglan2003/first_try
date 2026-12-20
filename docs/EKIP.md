# Stüdyo düzeni: hangi yapay zeka ne yapar

Başlatma: `Tools/ajanlar/studyo.ps1` dosyasına sağ tık → "PowerShell ile çalıştır".
Tek bir Windows Terminal penceresi açılır, iki sekme: "Ekip" (2x2: sol üst Gemini Neon, sağ üst Yönetici, sol alt Gemini Carbon, sağ alt Copilot) ve "Soru" (DeepSeek Free).

## Ajanlar

| Bölme | Ajan | Model | İşi | Dokunduğu yer |
|---|---|---|---|---|
| Sol üst | **Gemini Neon** (Antigravity) | gemini-4-neon-medium | İşçi: oynanış kodu ve çizim | `Assets/Scripts/`, `Assets/Art/`, `Tools/aseprite/` |
| Sağ üst | **Yönetici** (OpenCode) | DeepSeek V4 Pro | **Yönetici:** işleri dağıtır, Gemini'nin işini kontrol eder, görev dosyası yazar, belgeler ve README; Unity'de derleme ve sahne eşitleme (`docs/UNITY_CLI.md`) | `docs/`, `README.md`, `CLAUDE.md`, `AGENTS.md`, sahneler (sadece eşitleme) |
| Sol alt | **Gemini Carbon** (Antigravity) | gemini-4-carbon-medium | İkinci görüş: zor hata, büyük plan; yönetici çağırır | Yöneticinin verdiği iş |
| Sağ alt | **DeepSeek Free** (OpenCode) | deepseek-v4.1-flash-free | Soru cevap: "şu kod nerede, bu dosya ne yapıyor" | Hiçbir şey değiştirmez |
| Sağ (uzun) | **Copilot** (CLI, Education) | Copilot'un modelleri | **İkinci kodcu ve git:** Gemini'den ayrı dosyalarda kod işleri (Gemini çizimdeyken kod ona), kod incelemesi; kullanıcı isteyince commit ve push; ekip gelince GitHub işleri | Görevde adı geçen dosyalar; git |
| (bu uygulama) | **Claude Code** | Opus 5.5 | Büyük kararlar, düzenin kendisi, zor Unity işleri ve build; az kullanılır (kota dar) | Her yer |

Not (20 Aralık): Antigravity içindeki Claude Opus'un kotası çok küçük ve bitti; yönetici DeepSeek Pro oldu. `opus.ps1` duruyor, kota yenilenince sadece çok zor işlerde kullanılır.
Kota: Gemini Neon ve Carbon aynı Gemini kotasını paylaşır (22 Aralık'ta yenilenir); DeepSeek Pro 5$ krediden yer.

## Yönetici (Claude Code yokken)
Claude Code'un kotası darken yönetici **DeepSeek Pro** (studyo'da sağ üst, "Yonetici") olur. Kullanıcı emirlerini ona yazar. İşi:
1. Bu dosyadaki "Sıradaki işler" tablosundan sıradaki işi seçer; bağımlılığa ve "Dokunduğu yer" kuralına bakar.
2. İşi bir ajana gönderir (emir tek satır, Türkçe):
   `powershell -ExecutionPolicy Bypass -File Tools\ajanlar\gonder.ps1 -Ajan <gemini|copilot|carbon|deepseek-free> -Emir "<emir>" -Baslik "<ajan: iş>"`
   Emir ajanın kendi bölmesinde açılır (bölmedeki eski oturum kapanır, emirli yenisi gelir). **Sadece işi bitmiş ajana gönder**, çalışan ajan yarıda kalır.
3. Biten işi `git diff` ile kontrol eder, tablodaki kutuyu `[x]` yapar, kısa rapor yazar.
4. Kod değişince Unity'de derler ve sahneyi eşitler (`docs/UNITY_CLI.md`), sonra kullanıcıya "oynamaya hazır" der.
5. **Yapmaz:** commit/push (Copilot'un işi, kullanıcı isteyince), GDD'ye yeni özellik ekleme, kullanıcıya sormadan büyük tasarım kararı. Bunlar Claude Code ve kullanıcının.

## Kurallar
1. **Aynı anda iki ajan aynı dosyaya dokunmaz.** Yukarıdaki "Dokunduğu yer" sütunu bunun için var.
2. **Görev dosyası olmadan iş yok.** Her iş `docs/tasks/` altında tek sayfa. Ajana verilecek söz hep aynı:
   `AGENTS.md ve docs/tasks/<dosya>.md dosyalarını oku, görevi yap, bitince rapor ver.`
3. **Commit ve push sadece kullanıcı isteyince, Copilot yapar.** Önce yönetici kontrol eder, kullanıcı oynar.
4. **Unity'yi kimse açık oyun sırasında bozmasın:** derleme ve sahne eşitlemeyi yönetici yapar, önce oyunun açık olmadığını kontrol eder (`docs/UNITY_CLI.md`).
5. Bir ajan bir komut için onay isterse oku, anlamadıysan onaylama, Claude Code'a sor.

## Sıradaki işler (pazartesiye kadar)

| # | Kim | İş | Durum |
|---|---|---|---|
| 1 | Gemini | F paketi: `docs/tasks/F-denge.md` (sadece .cs dosyaları) | [x] |
| 2 | DeepSeek Pro | Belge toparlama: `docs/tasks/D-belge-toparlama.md` (sadece .md dosyaları) | [x] |
| 3 | Yönetici | 1 bitince: Gemini'nin F değişikliklerini incele (`git diff`), sadece rapor ver | [x] |
| 4 | Opus | PLAN.md'deki I paketinden çizim görev dosyası yaz: `docs/tasks/I-cizim.md` (ART_HANDOFF kurallarıyla) | [x] |
| 4b | Yönetici | README'yi demo için doldur (GDD 1, 2, 3. bölümlerden kısa tanıtım ve "Nasıl oynanır"; sadece README.md) | [x] |
| 5 | Gemini | 1 bittikten sonra: I çizim paketi | [x] |
| 5b | Yönetici | I2 bağlama: mermi/vuruş/Bekçi sprite'larını koda bağla (Copilot yazmadı, yönetici yazdı) | [x] |
| 5c | Gemini | I3 çizim düzeltme: Player hit/shoot + Shooter namlu boş cel (`docs/tasks/I3-cizim-duzeltme.md`) | [x] |
| 5d | Gemini | F2 İngilizce açıklamalar: `docs/tasks/F2-ingilizce-metin.md` (sadece `BuilderSprites.cs`) | [x] |
| H1 | Copilot | Boss barı %50 öfke işareti: `docs/tasks/H1-boss-bar-ofke.md` (sadece `BossHud.cs`) | [x] |
| G | Gemini | Üç zayıf boss: `docs/tasks/G-bosslar.md` (`BossRacer.cs`, `BossShroom.cs`, `BossBrawler.cs`) | [ ] |
| 6 | Sen | G paketini oynayınca geri bildirim ver (boss can barı zaten seçenek 3 ile bağlı, H, commit `4b33fce`) | [ ] |
| 7 | Yönetici → sen → Copilot | F'yi Unity'de derle, sahneyi eşitle → sen oyna → "commit at, pushla" de, Copilot yapar | [x] |
| 8 | Claude Code | Windows demo build ve GitHub Releases linki | [ ] |

1 ve 2 aynı anda çalışabilir (farklı dosyalar). 5, 1 bitmeden başlamaz (ikisi de Gemini).
Not (20 Aralık 04:17): I3 ve F2 doğrulandı; F derlendi, sahneler eşitlendi (#7'de sıra sende: oyna). Shooter.aseprite.meta içe aktarma ayarları düzeltildi (GUID aynı kaldı).
Not (20 Aralık 13:02): F/I/I3/F2 commit + push edildi (`5ac36f8`, Copilot). H1 kodu Copilot yazdı (`BossHud.cs`, RageMark %50) — Unity kapalı, derleme + sahne eşitleme Unity açılınca yapılacak.
