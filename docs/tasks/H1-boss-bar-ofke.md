# Görev H1: Boss can barında %50 öfke işareti

**Kime:** Copilot (ikinci kodcu, kod). Önce `AGENTS.md` dosyasını oku.
**Neden:** Boss can barı E paketi seçenek 3 ile zaten bağlı (`Assets/Scripts/UI/BossHud.cs`, commit `4b33fce`); test notu 38 ve E paketi taslağında eksik kalan tek parça: barın %50'sinde öfke işareti (renk boss'ları canı yarıya inince öfkelenir, GDD 11.4).
**Dokunabileceğin dosya:** sadece `Assets/Scripts/UI/BossHud.cs`. Başka hiçbir dosya yok.

## İş
- [x] `BossHud.Build(...)` içinde, **tek aşamalı (renk) boss** barında (`n == 1`) barın tam ortasına (%50) sabit, ince beyaz dikey bir çentik ekle: Çekirdek'in 4 parçalı barındaki aşama çentikleriyle aynı stil ve ölçü (1 birim genişlik, `SegmentH + 8` yükseklik, `Ui.White`), barın dolgu/boş kısmından bağımsız görünsün (örn. ad `RageMark`, `frame` altında; x = bar alanının tam ortası).
- Çok parçalı barda (`n > 1`, Çekirdek) ek işaret ekleme; aşama çentikleri zaten var.
- Başka davranış değiştirme (dolgu, renk, yanıp sönme, ikon, ad aynı kalsın). Yeni `[SerializeField]`, yeni sınıf, yeni dosya yok.
- Değişikliğin yanına kısa Türkçe yorum: `// 0.68: ...`.
- Unity açma, commit/push yok.

## Bitti sayılması için
- Kutu `[x]`.
- Rapor (Türkçe): değişen satırlar (eski → yeni) ve dosya adı.
