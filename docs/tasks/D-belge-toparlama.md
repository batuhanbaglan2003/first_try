# Görev D: Belge toparlama (20 Aralık)

**Kime:** DeepSeek Pro (OpenCode). Önce `AGENTS.md` ve `docs/EKIP.md` dosyalarını oku.
**Neden:** Belgeler çoğaldı, eski ve yeni bilgi karışıyor. İçerik silinmeyecek, sadece taşınacak ve düzeltilecek.
**Dokunabileceğin dosyalar:** sadece `.md` dosyaları. `Assets/`, `ProjectSettings/`, `.cs` dosyaları kesinlikle yok. Commit ve push yok.
Dosya taşırken `git mv` kullan (geçmiş kaybolmasın).

## İşler
1. [x] `docs/arsiv/` klasörünü oluştur. Şunları oraya taşı: `docs/superpowers/` (tümü), `docs/TEST_NOTLARI_2026-12-17.md`. Bu dosyalara başka belgelerde verilen yolları yeni yerlerine göre güncelle.
2. [x] `docs/GDD.md`:
   - En üstteki sürüm notlarını (başlıktan sonraki `> 0.67 ...`, `> 0.6: ...` gibi `>` ile başlayan değişiklik satırları; ilk satır olan `> Çalışma adı. Sürüm 0.67...` ve altındaki "Bu belge hem tasarım..." satırı hariç) aynen `docs/arsiv/GDD_GECMIS.md` dosyasına taşı. GDD'de onların yerine tek satır: `> Değişiklik geçmişi: docs/arsiv/GDD_GECMIS.md`.
   - İki tane `### 9.4` başlığı var. İkincisini (`### 9.4 Doğma kuralları`) `### 9.6 Doğma kuralları` yap; belgede ona verilen atıf varsa onu da güncelle.
   - `## 12. Oda (hub)` başlığının hemen altına: `> Eski tasarım. Geçerli olan 12.0 (5d'de yapılacak).`
   - `## 18. Kapsam ve kilometre taşları` başlığının hemen altına: `> Eski. Güncel plan: docs/DURUM.md ve docs/PLAN.md.`
   - Başka bir şeyi değiştirme, cümle yeniden yazma.
3. [x] `docs/PLAN.md`: `## Notlar` bölümündeki tarihli maddeleri (`- 13 Aralık: ...` ile başlayıp `- 19 Aralık ...` ile biten liste) aynen `docs/arsiv/PLAN_GECMIS.md` dosyasına taşı. PLAN'da Notlar'ın ilk iki genel maddesi (kapsam ve "Belki sonra") kalsın, altına `- Geçmiş notlar: docs/arsiv/PLAN_GECMIS.md` ekle. Aşama tablosu, sıradaki paketler, 2. test notları, 5c yol haritası ve kontrol listesi aynen kalsın.
   - I paketi satırında "seçili silah kartına parlama (T1)" yazan yerin yanına ekle: `(15 Aralık notuna göre yapılmış olabilir, önce kontrol)`.
4. [x] `CLAUDE.md`:
   - "İlk küçük solo 2D Unity oyunu. Oyun fikri henüz belli değil." → "2D arena nişancı oyunu, çalışma adı Dört Tüp (gerçek adı yok). Şimdilik tek geliştirici; 5 kişilik ekip ileride dahil olacak."
   - "Çizimler: Aseprite (pixel art)." → "Çizimler: Aseprite (pixel art), Antigravity çiziyor (`docs/ART_HANDOFF.md`)."
   - "Plan ve GDD" bölümüne iki madde ekle: `docs/DURUM.md`: genel durum. `docs/EKIP.md`: hangi yapay zeka ne yapar.
   - Başka satıra dokunma.
5. [x] `AGENTS.md`: "Proje" bölümüne ekle: `- Ajan düzeni ve sıradaki işler: docs/EKIP.md.`
6. [x] `docs/DURUM.md`: "4. Yapay zeka araçları" bölümünün tablosunu ve altındaki "En önemli bulgu" paragrafını sil, yerine tek satır: `Güncel araç düzeni ve kim ne yapar: docs/EKIP.md (20 Aralık).`
7. [x] Son kontrol: değiştirdiğin her belgede, artık var olmayan bir dosya yolu kaldı mı? (`docs/superpowers/`, `docs/TEST_NOTLARI_` ara.)

## Bitti sayılması için
- Kutuların hepsi `[x]` (bu dosyada).
- Rapor: taşınan dosyalar, değişen dosyalar ve her birinde ne değişti; yapamadığın ya da emin olmadığın şeyler.
