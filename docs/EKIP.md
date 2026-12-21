# Stüdyo düzeni: hangi yapay zeka ne yapar

Başlatma: `Tools/ajanlar/studyo.ps1` dosyasına sağ tık → "PowerShell ile çalıştır".

**20 Aralık akşamından beri yönetici Claude Code.** İşleri o dağıtır, gelen her işi o kontrol eder, Unity'de o derler.
Neden değişti: DeepSeek yönetimindeki I paketinde Gemini bir betikle 17 karakter dosyasını baştan üretti; ölüm, vuruş ve saldırı karelerinin çoğu düz beyaz kutuya döndü (Dasher kayarken beyaz kutu, oyuncunun vuruş karesi beyaz leke). Kontrol `git diff`'e baktığı için görsel bozukluk görülmedi. Bu dosyalar `4b33fce` hâline döndürüldü.

## Ajanlar

| Ajan | Model | İşi | Dokunduğu yer |
|---|---|---|---|
| **Claude Code** (bu uygulama) | Opus 5.5 | **Yönetici.** Plan, görev dosyası, gelen işin kontrolü (çizimde eski/yeni yan yana görsel karşılaştırma), zor kod, Unity'de derleme ve sahne eşitleme, GDD/PLAN | Her yer |
| **Copilot** (CLI) | Copilot'un modelleri | Tek dosyalık, sınırları belli kod işleri (görev dosyasıyla); kullanıcı isteyince commit ve push | Görevde adı geçen dosyalar; git |
| **DeepSeek Pro** (OpenCode, "Yonetici" bölmesi) | DeepSeek V4 Pro | Artık yönetici değil. İkinci kodcu: Copilot doluyken tek dosyalık kod işi | Görevde adı geçen dosyalar |
| **Gemini Neon** (Antigravity) | gemini-4-neon-medium | Sadece çizim, 22 Aralık'ta kota yenilenince. Var olan dosyaya dokunmadan önce taslak gösterir | Görevde adı geçen `.aseprite` dosyaları, `docs/mockups/` |
| **Gemini Carbon** (Antigravity) | gemini-4-carbon-medium | İkinci görüş; Claude Code çağırırsa | Hiçbir şey değiştirmez |
| **DeepSeek Free** (OpenCode) | deepseek-v4.1-flash-free | Soru-cevap ("şu kod nerede") | Hiçbir şey değiştirmez |

## Kurallar
1. **Aynı anda iki ajan aynı dosyaya dokunmaz.**
2. **Görev dosyası olmadan iş yok** (`docs/tasks/`). Ajana verilecek söz: `AGENTS.md ve docs/tasks/<dosya>.md dosyalarını oku, görevi yap, bitince rapor ver.`
3. **Çizim betikleri var olan bir dosyanın tamamını yeniden üretemez.** Sadece görevde adı geçen etiketlerin kareleri değişir; diğer kareler bayt bayt aynı kalır. Claude Code her çizim işinde eski ve yeni kareleri yan yana görüntüleyip kontrol eder.
4. **Commit ve push sadece kullanıcı isteyince.**
5. **Unity'ye sadece Claude Code dokunur**, önce oyunun açık olmadığını kontrol eder (`docs/UNITY_CLI.md`).
6. Bir ajan bir komut için onay isterse ve ne olduğunu anlamadıysan onaylama, Claude Code'a sor.

## Sıradaki işler (20 Aralık planı)

| Paket | İçerik | Kim | Durum |
|---|---|---|---|
| 1 | Sprite kurtarma (17 dosya `4b33fce`'ye), Shooter/Orbiter boş cel düzeltmesi, Bekçi yön hatası, güçlü düşman parlaması (kendi renginde nabızlı hâle), G boss kodunun kontrolü ve derleme | Claude Code | derlendi, kullanıcı testinde |
| 2 | Silah hissi: Pompalı (sarsıntı, tepki, itme), Sniper (ileride öldürücü, tepki), Bumerang (uzaktan etkili), Mayın (avcı mayın) | Claude Code | derlendi, kullanıcı testinde |
| 3 | Can paketi oranı canın azaldıkça artar; Bekçi can barı son vurulanı gösterir; seçili silah kartı daha belirgin; 40. dakikadan sonra sert zorluk | Claude Code | derlendi, kullanıcı testinde |
| 4 | Bekçi çizimleri (Delici hariç 6 tane), `docs/tasks/K-bekci-cizim.md` | Gemini çizdi (çalışma kopyası), Claude Code kontrol edip aldı | derlendi, kullanıcı testinde |
| 5 | CRT ekran bombesi ve kenar kararması, kendi tarzımız (PLAN cila maddesi); önce kullanıcıyla görünüm konuşulur | Claude Code | [ ] |
| 6 | Warden hataları: arada kaybolma, çift sprite görünmesi (Claude Code oyunda inceler), etraftaki halka kalkar, Nişancı Warden'ı yeniden tasarım | Claude Code (kod), Gemini (çizim) | [ ] |
| 7 | Mermiler: 13 silaha büyük ve ayırt edilir mermi çizimi (Bumerang dahil); şu an 6x3 piksel çizim + yuvarlak hale "boncuk" gibi görünüyor. Çarpışma kutusu çizimden ayrılır | Gemini (çizim), Claude Code (kod) | [ ] |
| 8 | Düşman saldırı kareleri daha belirgin (çizim + kodda hazırlık parlaması) | Gemini, Claude Code | [ ] |
| 9 | Ölüm efektleri ve kareleri tipe göre çeşitlenir | Gemini, Claude Code | [ ] |
| - | Windows demo build ve GitHub Releases linki | Claude Code | [ ] |
