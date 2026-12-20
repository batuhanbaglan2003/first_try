# Görev I3: Çizim düzeltmeleri (Player + Shooter)

**Kime:** Gemini (Antigravity, çizim). Önce `AGENTS.md` ve `docs/ART_HANDOFF.md` dosyalarını oku.
**Neden:** Kullanıcının testi: oyuncu karakteri oyunda "yarım kalıyor / kareler birbirine giriyor"; Nişancı'nın çizimi kurucuda "aynı adlı sprite: Gun_Frame_9" çakışması yüzünden hiç yüklenmiyor. İkisinin de kök nedeni Unity'nin Aseprite içe aktarıcısının **boş/bağlı (linked) cel**'leri yanlış dilimlemesi.
**Dokunabileceğin yerler:** `Assets/Art/Aseprite/Player.aseprite`, `Assets/Art/Aseprite/Shooter.aseprite`, `Tools/aseprite/task_i_moves.py`. Başka hiçbir dosya yok.

## 1. Player.aseprite — oyuncu yarım kalıyor / kareler karışıyor
- Semptom: oyunda oyuncu bazen yarım görünüyor, kareler üst üste biniyor (özellikle `hit_*` ve `shoot_*` karelerinde).
- Muhtemel neden: `hit_*`/`shoot_*` karelerinde bir katmanda boş ya da bağlı cel var; içe aktarıcı bu kareleri yanlış dilimliyor. `Scarf` katmanı dahil her karede **en az 1 dolu piksel** kalsın.
- İş: `build_player` içindeki hit/shoot üretimini, hiçbir karede katmanın boş kalmayacağı şekilde düzelt. Etiket adları, kare sayısı (30) ve katman adları (`Body`, `Scarf`) aynı kalır.

## 2. Shooter.aseprite — "Gun_Frame_9" çakışması
- Semptom: kurucu `PrototypeBuilder.AsepriteLayer` "An item with the same key has already been added. Key: Gun_Frame_9" diye çöküyor; Nişancı'nın bütün çizimi düşüyor.
- Neden: ölüm karelerinin son 3'ünde (kare 7-9) `Gun` katmanı tamamen boş; içe aktarıcı çift "Gun_Frame_9" sprite'ı üretiyor.
- İş: ölüm karelerinde boş namlu bırakma; her karede `Gun` katmanına küçük de olsa bir piksel koy (ör. düşen/uzaklaşan namlunun izi). Etiket adları, kare sayısı (10) ve katman adları (`Body`, `Gun`) aynı kalır.

## Kurallar
- Etiket adları, kare sayıları, kare sırası ve katman adları **değişmez** (kod bunlara bağlı).
- Beyaz/açık gri (renk koddan); böcek/örümcek/haşere yok; yarı saydam piksel yok.
- Düzeltmeyi `Tools/aseprite/task_i_moves.py` içinde yap (böylece ileride yeniden üretimde aynı hata geri gelmez); sonra `python Tools/aseprite/task_i_moves.py` ile yeniden üret. Bu betik bütün düşmanları da üretir — deterministik olduğu için yalnızca değiştirdiğin kareler farklı olur, gerisi aynı kalır. Emin olmak için üretimden sonra sadece Player ve Shooter'ın `git diff`'ini kontrol et.
- Commit ve push yok.

## Rapor (Türkçe)
Her dosya için: hangi karelerde boş/bağlı cel olduğunu bulduysan yaz; neyi değiştirdin; etiket/kare/katman adlarının korunduğunu ve hangi dosyaları yeniden ürettiğini belirt.
