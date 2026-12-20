# Görev F2: F paketinin İngilizce açıklamaları (küçük düzeltme)

**Kime:** Gemini (Antigravity, kod). Önce `AGENTS.md` dosyasını oku.
**Neden:** F paketinde Pompalı ve Şimşek'in sayıları değişti, Türkçe açıklamalar güncellendi; ama oyunun varsayılan dili İngilizce ve İngilizce açıklamalar eski sayıları gösteriyor.
**Dokunabileceğin dosya:** sadece `Assets/Scripts/Editor/BuilderSprites.cs`, sadece aşağıdaki iki satır. Başka hiçbir şey yok.

## İş
- [x] `"Pompalı" => ("Shotgun", "8 big pellets in a tight cluster. Blasts enemies back.")` → `"9 big pellets in a tight cluster. Brutal up close."`
- [x] `"Şimşek" => ("Lightning", "An instant arc (~10 units) that jumps to 2 enemies within 4 units.")` → `"An instant arc (~11 units) that jumps to 3 enemies within 5 units."`
- [x] Aynı `switch` içinde F'de sayısı değişen başka silahın İngilizce açıklamasında sayı geçiyorsa (Lazer menzili vb.) yeni sayıya göre düzelt; raporda yaz.

## Bitti sayılması için
- Kutular `[x]`. Rapor: değişen satırlar (eski → yeni). Unity açma, commit/push yok.
