# Chroma Rush (klasör adı first_try)

2D arena nişancı oyunu, adı Chroma Rush (eski çalışma adı Dört Tüp). Şimdilik tek geliştirici; 5 kişilik ekip ileride dahil olacak.

## Plan ve GDD
- `docs/PLAN.md`: aşama aşama ilerleme planı. Oturum başında hangi aşamada olduğumuza bak, sırayla ilerle, aşama atlama.
- `docs/GDD.md`: oyun tasarım belgesi. Oyunla ilgili kararlar buraya yazılır; GDD'de olmayan özelliği önermeden ekleme.
- `docs/DURUM.md`: genel durum.
- `docs/EKIP.md`: hangi yapay zeka ne yapar.
- Bir aşama bitince PLAN.md'deki durumu güncelle.

## Proje
- Unity sürümü: **6000.6.6f1** (Unity 6), şablon: Universal 2D (URP)
- Versiyon kontrolü: Git + GitHub. Unity Version Control kullanılmıyor.
- Çizimler: Aseprite (pixel art), Antigravity çiziyor (`docs/ART_HANDOFF.md`). Ses en sona kalacak.

## Klasör yapısı (Assets/ altında)
- `Art/`: sprite'lar, Aseprite dosyaları, animasyonlar
- `Scripts/`: C# kodları
- `Scenes/`: sahneler
- `Audio/`: müzik ve ses efektleri

Yeni dosyaları bu klasörlere koy. `Library/`, `Temp/`, `Logs/` Unity'nin ürettiği klasörlerdir, dokunma.

## Çalışma kuralları
- **Testi ben yaparım.** Kodu yazdıktan sonra Unity'de kendim deneyip sonucu söyleyeceğim. Çalıştığını varsayma.
- Git: "commit at" veya "pushla" dediğimde git komutlarını sen çalıştır ve ne yaptığını kısaca söyle. Ben istemeden commit atma, push yapma.
- Kısa ve adım adım ilerle, her adımdan sonra beni bekle.
