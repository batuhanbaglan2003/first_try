# AGENTS.md: bu projede çalışan bütün yapay zekalar için

Bu dosya Claude Code dışındaki araçlar (Antigravity, Copilot, DeepSeek tabanlı ajanlar vb.) içindir. Claude Code kendi kurallarını `CLAUDE.md`'den okur; ikisi çelişirse kullanıcıya sor.

## Proje
- Küçük, solo bir 2D Unity oyunu. Unity 6000.6.6f1 (Universal 2D, URP), pixel art (Aseprite).
- Çalışma adı "Dört Tüp"; oyunun gerçek adı yok.
- Tasarım: `docs/GDD.md`. Plan ve sıradaki işler: `docs/PLAN.md`. Çizim kuralları: `docs/ART_HANDOFF.md`.
- Ajan düzeni ve sıradaki işler: docs/EKIP.md.
- Yeni işler `docs/tasks/` altında tek sayfalık görev dosyalarıyla verilir. Görev dosyasında yazmayan bir şeyi ekleme; fikrin varsa raporunda öner.

## Kim neye dokunur
| Alan | Sahibi |
|---|---|
| `Assets/Art/`, `Tools/aseprite/`, `docs/mockups/` | Çizim aracı (Antigravity) |
| `Assets/Scripts/`, `Assets/Scenes/`, `Assets/Prefabs/`, `ProjectSettings/` | Claude Code (ya da görev dosyası açıkça izin verdiyse kod aracı) |
| `docs/GDD.md`, `docs/PLAN.md` | Claude Code, kullanıcıyla konuşarak |
| `Library/`, `Temp/`, `Logs/`, `UserSettings/` | Unity'nin; kimse dokunmaz |

Başkasının alanındaki bir dosyayı değiştirmen gerekirse değiştirme; raporunda neyin neden gerektiğini yaz.

## Kurallar
1. **Commit ve push yok.** Sadece kullanıcı açıkça isterse.
2. **Testi kullanıcı yapar.** Kod ya da çizim "çalışıyor" diye varsayılmaz; kullanıcı Unity'de dener.
3. **Böcek, örümcek, haşere teması hiçbir yerde yok.**
4. Var olan Aseprite dosyalarında etiket adlarını, kare sayılarını, katman adlarını değiştirme: kod bunlara bağlı. Yeni kareler ve etiketler dosyanın sonuna eklenir.
5. Kullanıcının elle düzelttiği bir dosyanın üstüne yazma; önce sor.
6. Büyük görsel değişiklikten önce 2-3 seçenekli küçük taslak (PNG, `docs/mockups/`) hazırla.
7. Dil: belgeler ve raporlar Türkçe.

## İş bitince
Raporunda şunlar olsun: değiştirdiğin ve eklediğin her dosya, her birinin etiketleri ve kare sayıları (çizimse), bilerek yapmadığın ya da yapamadığın şeyler. Görev dosyasındaki kutuları `[x]` yap.
