# Görev O: CRT düzeltmeleri (kullanıcı geri bildirimi, 21 Aralık 2026; bir sonraki oturumda yapılacak)

Kullanıcı: "hemen yapma, bilgisayarı kapatıyorum". Örnek: kullanıcının gönderdiği "Duelist Siblings" ekranı: görüntü neredeyse tam ekran, bombe yalnızca kenarlarda hafif kavis, siyah yalnızca ince bir kenar; arayüz de tüpün içinde.

## Sorunlar ve sebepleri (Claude Code incelemesi)
1. **TV'siz modda ekran küçük.** Sebep: `CrtEffect` BareLens 0,45 ve BareScale 0,93: görüntü %7 küçülüyor, bombe çok güçlü. Çözüm: bombe ~0,2, ölçek ~0,98-1; siyah kenar ince kalsın.
2. **Orantısız (yanlar üst-alttan çok daha kavisli).** Sebep: URP Lens Distortion uzaklığı ekranın 0-1 koordinatında ölçüyor; 16:9 ekranda yatay kavis dikeyden fazla çıkıyor. Çözüm: `lens.yMultiplier`/`xMultiplier` ile en-boy düzeltmesi; `CalcDistortion`/`DistortUV` içinde DistAxis de hesaba katılmalı (fare düzeltmesi ve maske aynı formülü kullanıyor).
3. **İkonlar ekranın dışına taşıyor (TV'siz mod).** Can barı ve üst şerit kavisli kenarın üstüne biniyor. Sebep: `bareUiRect` yalnızca köşegenden hesaplanıyor; üst-alt ve yan kenar ortaları ayrı hesaplanmalı ve köşeler için ek pay verilmeli. Ayrıca arayüz düz kalıyor, görüntü kavisli (örnekte arayüz de kavisli). Arayüzü kameraya bağlamak yazıları bozmuştu (TMP Bitmap); bu yüzden arayüz düz kalıp kavisli alanın içine sığdırılmalı.
4. **"ARCADE" yazısı yarım (TV'li mod).** Sebep: arayüz kabı (TvInset) ekran ağzının dikdörtgenine eşit; ağzın köşeleri kavisli kesildiği için sağ üst köşedeki yazı kesiliyor. Çözüm: TvInset'e köşe payı (birkaç yüzde) ekle.
5. **"Altta yine orb sayma ikonları var, sebebi ne?"** Arena A tasarımının orta bölmesi: turda toplanan renk orb'ları (normal arayüzde sağ üstteki sayaçlar). Renkli silahların mermisi bunlar. **Kullanıcı kararı: kaldır.** Orta bölme kalkar; silah yuvaları ve can bölmesi genişler (`TvPanelHud.BuildArena`).

## Yapılacak sıra
1-2-3 (TV'siz mod bombesi, örneğe benzesin) → 4 → 5 (orta bölmeyi kaldır). Değişiklikler yalnızca `Assets/Scripts/Core/CrtEffect.cs` (ve gerekirse `TvPanelHud.cs`).

## Durum (22 Aralık 2026)
1-5 yapıldı ve derlendi: bombe 0,3 / ölçek 0,98, yatay çarpan 0,88 (en-boy), arayüz kavisli kenar ve köşelerin içine sığar (FitUiRect, iki modda), TV panelinde orta bölme kalktı. Kullanıcı testinde.
