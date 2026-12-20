# Raund çeşitliliği ve güçlü türler, Parça 3 Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Raundlar aynı formülü tekrar etmesin: her raund bazı tipleri öne çıkarır, bazılarını getirmez; dalgada 1-2 adlı özel raund olur; 3. dalgadan sonra güçlü türler çıkar.

**Architecture:** İki teslim. **3a:** raund ağırlıkları (`WaveSpawner`), özel raund seçimi ve duyurusu (`RoundManager`), dört özel raund (Bekçi baskını ve tip istilası `WaveSpawner`'da, daralan arena yeni `Arena/ArenaShrink.cs`'te, açık alan `ArenaLayout`'ta geçici düzen olarak). **3b:** güçlü türler: `Enemy.IsElite` + `EnemyData` alanları, beyaz işaret, tip başına özellik her tipin kendi sınıfında.

**Tech Stack:** Unity 6000.6.6f1, URP 2D, C#, Unity CLI.

**Spec:** `docs/arsiv/superpowers/specs/2026-12-15-oynanis-derinlesme-design.md` (5.2, 6, 6b; güçlü tür listesi 15 Aralık'ta onaylandı).

## Global Constraints

- Oyuncuyu belli bir silaha zorlayan kural yok. Yeni bölünen düşman yok, Patlayan bölünmez.
- Arayüzde oyunun dört rengi yok. Özel raund duyurusu sadece adı (alt satır boş). Güçlü tür işareti beyaz.
- Uyarısız hasar yok: daralan arena sınırı önce yanıp söner; güçlü türlerin yeni saldırıları uyarılı.
- Özel raundlar, ağırlıklar ve güçlü türler arcade'de de aynen geçerli.
- 40 düşman sınırı ve WebGL akıcılığı korunur.
- Commit yalnız kullanıcı isteyince. Play testinden önce `dorttup_save` yedeği, sonra geri yükleme.

## Review Focus

1. **Raund biterken özel raund durumu:** Daralan sınır ve açık alan raund bitince (ölüm/kaçış dahil) mutlaka geri alınmalı; sonraki dalganın `NextMap`'i açık alanın üstüne kurulmamalı.
2. **Bekçi baskını bitişi:** Birden fazla Bekçi bekliyorken raund erken bitmemeli (`Remaining` bekleyen Bekçileri sayar). HUD can barı yaşayan bir Bekçi'yi gösterir.
3. **Daralan sınırda doğma:** Yeni düşmanlar sınırın içinde doğar; ekran dışı nokta bulunamazsa yarık yolu da sınırı gözetir.
4. **Ağırlıkta tip azlığı:** İlk raundlarda açık tip sayısı az: hiçbir tip dışlanmamalı, Koşucu asla dışlanmaz, liste boş kalmamalı.
5. **Editor test başlangıcı:** `editorStartRound` dalga ortasından başlarsa da özel raund seçimi çalışmalı.

---

## 3a

### Task 1: Raund ağırlıkları

**Files:** Modify `Assets/Scripts/Arena/WaveSpawner.cs`

- Yeni alanlar: `featuredWeight = 3f`, `List<int> featured`, `List<int> excluded`, `List<int> lastFeatured`.
- `BeginRound` içinde `PickRoundMix()`: açık eski tipler (Koşucu hariç) arasından 2-3 öne çıkan seçilir, önceki raundla aynı küme olmaz. Kalan tip sayısı 3'ten fazlaysa 1-2 tip dışlanır. Az tip varsa dışlama yok.
- `PickType`: yeni tip payı (%15) ve Koşucu payı (%25) aynı. Kalan seçim ağırlıklı: öne çıkan 3, diğer 1, dışlanan 0.
- [ ] Eval: 20 raund için `PickRoundMix` + 2000 `PickType` örneği; öne çıkanların payı diğerlerinden belirgin fazla, dışlanan hiç gelmiyor, art arda aynı öne çıkan küme yok.

### Task 2: Özel raund seçimi ve duyurusu

**Files:** Modify `RoundManager.cs`, `OrbSpawner.cs`, `ArenaFx.cs` (Bekçi düşüşü)

- `public enum SpecialRound { None, GuardianRaid, Shrink, OpenField, Invasion }`, `RoundManager.Special`.
- Dalganın 1. raundunda (dalga ≥ 2): 1-2 özel raund, 2-4. raundlardan, dalga içinde aynı tür tekrar etmez. Editor'de ortadan başlanırsa o dalga için de seçilir.
- Raund başında özel raundsa ortada büyük yazı: sadece ad (TR/EN). İstila adı tipe göre: "NİŞANCI İSTİLASI" / "SHOOTER INVASION".
- Ödül: özel raundda düşmanların orb sayısı 1,5 kat (olasılıklı yuvarlama). Bekçi baskınında her Bekçi 8 orb ve rastgele tek bir paket (can ya da kalkan).
- [ ] Eval: 50 dalga için seçim: dalga 1'de yok, her dalgada 1-2, sadece 2-4. raundlarda, tekrar yok.

### Task 3: Bekçi baskını ve tip istilası

**Files:** Modify `WaveSpawner.cs`

- `BeginRound(int number, SpecialRound special, int invasionType)`.
- Baskın: normal düşman sayısı %35. 3/4/5 Bekçi (dalga 2/3/≥4), canı normal Bekçi'nin %35'i, 2 sn sonra başlayıp 1,5 sn arayla, mümkünse farklı tiplerden. `guardiansPending` sayacı `Remaining`'e eklenir. `Guardian` ilk yaşayan Bekçi'yi döner.
- İstila: `PickInvasionType()` açık tiplerden birini seçer (RoundManager duyurudan önce sorar). Düşmanların %80'i o tip, kalanı normal seçim.
- [ ] Eval: baskın raundunda `Remaining` bekleyen Bekçileri sayıyor; istila raundunda 500 seçimde istila tipinin payı ~%80.

### Task 4: Daralan arena

**Files:** Create `Assets/Scripts/Arena/ArenaShrink.cs`; Modify `WaveSpawner.cs` (`ClampToArena`, nokta seçimi), `RoundManager.cs`

- `ArenaShrink.Begin()`: 1,5 sn yanıp sönen beyaz çerçeve (uyarı), sonra 4 sn'de iç alanın yarı boyutu (32×20) %77,5'e kapanır (alan ~%60). `End()`: 1 sn'de geri açılır, çerçeve kaybolur.
- `public static Rect Bounds` (WaveSpawner kullanır), `Active`.
- Sınır dışındaki oyuncu: 0,6 sn'de bir `PlayerHealth.ContactHp` hasar ve içeri `Recoil`. Sınır dışındaki düşman: içeri `Knock` (hasar yok). Duvarlar yerinde kalır.
- Çerçeve 4 kenar `SpriteRenderer` (bir kez yaratılır), beyaz, sorting üstte.
- [ ] Eval: Begin sonrası 6 sn'de `Bounds` hedef boyda; End sonrası tam boy; `WaveSpawner` nokta seçimi sınır içinde.

### Task 5: Açık alan

**Files:** Modify `ArenaLayout.cs`, `WaveSpawner.cs`, `RoundManager.cs`

- `ArenaLayout.ShowOpen()`: mevcut düzeni (tür + aynalama) saklar, blokları kaldırır, oyuncuyu ortaya alır (işaret + sarsıntı). `RestoreLayout()`: saklanan düzeni geri kurar, oyuncu blok içindeyse ortaya alır.
- Spawner: açık alanda doğma yönü tercihi kapalı (her yönden), aralık %70.
- [ ] Eval: ShowOpen sonrası duvar tile sayısı sadece çevre; Restore sonrası eski sayı.

### Task 6 (3a sonu): Belgeler ve test
- [ ] GDD 9.2'ye özel raund ve ağırlık kuralları, 0.43 notu. PLAN notu. Play testi, gözden geçirme, test listesi.

## 3b

### Task 7: Güçlü tür altyapısı
**Files:** `Enemy.cs`, `EnemyData.cs`, `WaveSpawner.cs`, `OrbSpawner.cs`
- `EnemyData.eliteHealth = 1.6f`, `eliteOrbs = 2f`. `Enemy.IsElite`, `Spawn(..., bool elite)`. Beyaz işaret (küçük dönen beyaz halka, `MakeRing`). Oran: dalga 3'te %5, her dalga +%5, en fazla %30 (dalga < 3: 0). Bekçi ve yavrular güçlü olmaz.

### Task 8: Tip özellikleri (onaylı liste)
Koşucu iz, Nişancı 5'li yelpaze, Patlayan uzaktan ve geniş, Kalkanlı iki yan, Atılan çift atılma, Bölünen kalkanlı yavru, Sürü lideri, Çağıran sık ve 5 yavru, Bukalemun hızlanma, Yörüngeci yön değiştirme + 2'li seri, Prizma uyarılı ışın, Renk Kalkancısı 6 birim + kendi kalkanı, Mayıncı 3 mayın, Işınlanan 4 yöne mermi.

### Task 9 (3b sonu): Belgeler, test, gözden geçirme.
