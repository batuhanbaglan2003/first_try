# Görev I2: I çizim paketini koda bağla

**Kime:** Copilot (ikinci kodcu). Önce `AGENTS.md` ve `docs/ART_HANDOFF.md` dosyalarını oku.
**Önkoşul:** Gemini'nin I çizim paketi bitti. Yeni/çizilen `.aseprite` dosyaları `Assets/Art/Aseprite/` altında; etiket adları ve kare sayıları `docs/tasks/I-cizim.md` tablolarıyla birebir aynı. **Çizimlere dokunma.**
**Dokunabileceğin yerler:** `Assets/Scripts/` ve sadece `Assets/Data/Weapons/*.asset` içindeki silah verileri. Sahneleri/prefabları elle düzenleme; bağlantıları kurucu (PrototypeBuilder) yapsın, kullanıcı Unity'de "Hepsini kur" çalıştıracak.
**Bitti sayılması:** aşağıdaki 3 bağlantı çalışır, kurucu yeniden çalışınca sprite'lar dolar; commit ve push yok.

---

## Arka plan: ne zaten bağlı, ne eksik

Zaten bağlı (bu görevde değişme, sadece kurucu çalışınca kendiliğinden dolar):
- Normal düşmanların `hit` / `warn` / `death` / özel hareket (`lunge`,`block`,`shift`,`cast`,`drop`) kareleri: `Assets/Scripts/Editor/BuilderAseprite.cs` içindeki `AddEnemyMoves`, `Assets/Scripts/Enemies/EnemySprite.cs` ile oynatılıyor. Etiket adları I paketinde de aynı kaldığı için bunlar hazır.
- `BossBrawler` `punch`/`charge`/`land`: `BossSprite` klipsleriyle zaten oynatılıyor.

Eksik olan 3 bağlantı aşağıda.

---

## 1. Bekçi (Guardian) yeni etiketleri: yön + warn + özel hareket

Bekçi dosyaları artık normal düşmanla aynı etiket düzenini taşıyor (yönler, warn, lunge/block). Ama kod bekçiyi tek yönde ve sadece `loop+action` kareyle okuyor:

- `BuilderAseprite.cs` → `AddEnemyArt`: `guardianFrames` şu an `loopCount + actionCount` kareyle yükleniyor (yön çarpanı yok). Bunu normal düşman gibi `(loopCount + actionCount) * directions` ile yükle (`ppu * 2f` kalsın).
- `BuilderAseprite.cs` → `AddEnemyMoves`: bekçinin `hit`/`death` okunuyor ama `warn`, `hit_down`/`hit_up`, `death_down`/`death_up` ve özel hareket (`lunge`/`block`) okunmuyor. Normal düşmanla aynı okumaları `Guardian` + dosya adı ve `ppu * 2f` ile ekle. Yeni alanlar gerekirse `EnemySprite`'a eklenir (örn. `guardianWarnFrames`, `guardianSpecialFrames`).
- `EnemySprite.cs`: iki yer bekçiyi kısıtlıyor:
  - `int activeDirs = useGuardian ? 1 : directions;` → bekçi için de `directions` kullan.
  - `warn` ve `special` dalları `!useGuardian` şartıyla korunuyor → bekçi için de oynasın (bekçiye özel kare dizileriyle).

Düşman betikleri (`Runner`,`Shielder`,`Prism`, `Shooter` vb.) `WarnProgress`, `SpecialFor`, `ActionProgress` sinyallerini bekçi için zaten veriyor; sadece sprite tarafı eksik.

Bekçi etiketleri (I-cizim.md bölüm 2 tablosu, dosyanın sonuna eklenenler): `GuardianRunner` walk_down/up, hit_down/up, lunge(_down/_up); `GuardianShooter` warn; `GuardianExploder` walk_down/up, swell_down/up, hit_down/up; `GuardianDasher` warn; `GuardianShielder` block(_down/_up); `GuardianPrism` warn(_down/_up). `GuardianSummoner` yeni etiket yok.

---

## 2. Mermi sprite'ları (13 silah)

Şu an mermiler koddan çizilen tek kare sprite'lar (`BuilderSprites.cs` → `AssignWeaponSprites`, `GameSprite`). Yeni çok kareli Aseprite dosyaları hazır; bağlanması gerek:

- `Assets/Scripts/Weapons/WeaponData.cs`: mermi animasyonu için `bulletSprite` yanına kare dizisi alanı ekle (örn. `Sprite[] bulletFrames`, `float bulletFrameTime`) — ya da mermi animasyonunu tek alanla çöz.
- `Assets/Scripts/Weapons/Bullet.cs`: mermi şu an tek `sprite.sprite` gösteriyor; çok kareli mermi için kare döngüsü ekle (Bumerang `spin` dönüşü kodun `transform.Rotate`'iyle çakışmasın: sprite kareleri değişsin, dönüş kalsın).
- `BuilderSprites.cs` → `AssignWeaponSprites`: silah adı → yeni dosya eşlemesini yaz. Eşleme (dosya → etiket/kare):

| Silah | Mermi dosyası | Etiket (kare) |
|---|---|---|
| Tek Atış | BulletSingle | fly (2) |
| Üçlü Atış | BulletTriple | fly (2) |
| Taramalı | BulletAuto | fly (2) |
| Sniper | BulletSniper | fly (2) |
| Pompalı | BulletShotgun | fly (2) |
| Buz Tüfeği | BulletIce | fly (2) |
| Alev Püskürtücü | BulletFlame | fly (4) |
| Bumerang | BulletBoomerang | spin (4) |
| Bomba Atar | BulletBomb | fly (2) |
| Güdümlü Roket | BulletRocket | fly (2) |
| Mayın Bırakıcı | BulletMines | idle (2) |

- **Şimşek** (`BulletLightning`) ve **Lazer** (`BeamLaser`): ikisi mermi atmaz (Şimşek = Ark, Lazer = Beam). `BulletLightning` ark görseline, `BeamLaser` (16x6 yatay döşenebilir `flow` 3) lazer ışınına bağlanabilir; zor gelirse raporda "şimdilik bağlanmadı" yaz, kalanını bozma.

Mermi boyutu çarpışma kutusunu belirler: yeni sprite'ın boyu `WeaponData.bulletSize` ile uyumlu (I-cizim.md bölüm 4 tablosu); gerekirse `bulletSize` değerini tablodaki boyla eşitle (ama I-cizim.md'deki boyutlar bugünküyle aynı olmalı).

## 3. Vuruş efektleri (13 Hit*.aseprite)

Vuruş efektleri şu an parçacık/çizgi (`WeaponFx.cs` → `ArenaFx`). Yeni `Hit*.aseprite` dosyaları hazır:

- `WeaponData.cs`'e vuruş kareleri alanı ekle (örn. `Sprite[] hitFrames`).
- İsabet anında (`WeaponFx.OnHit`) ve büyük patlamalarda (`WeaponFx.Explosion` / `WeaponController.ShowExplosion`) uygun `Hit*.aseprite` karelerini `SpriteFlipbook` ile oynat. 32x32 patlamalar (`HitBomb`, `HitRocket`, `HitMines`) patlama efektine, küçükler isabete.
- Eşleme (I-cizim.md bölüm 4):

| Silah | Vuruş dosyası | Etiket (kare) |
|---|---|---|
| Tek Atış | HitSingle | play (3) |
| Üçlü Atış | HitTriple | play (3) |
| Taramalı | HitAuto | play (2) |
| Sniper | HitSniper | play (4) |
| Pompalı | HitShotgun | play (3) |
| Buz Tüfeği | HitIce | play (4) |
| Alev | HitFlame | play (3) |
| Şimşek | HitLightning | play (3) |
| Bumerang | HitBoomerang | play (3) |
| Bomba Atar | HitBomb | play (5) |
| Güdümlü Roket | HitRocket | play (5) |
| Mayın Bırakıcı | HitMines | play (5) |
| Lazer | HitLaser | play (3) |

Vuruş efektleri "olmazsa olmaz" değil; mermi sprite'ları (bölüm 2) öncelikli. Vuruşları bağlamak çok büyürse tek/iki tanesini örnek bağlayıp kalanı raporda net tarif et.

---

## Kurallar
- Etiket adlarını, kare sayılarını, katman adlarını (`Body`, `Gun`, `Scarf`) **değiştirme**; kod bunlara bağlı. Yeni kareler dosyanın sonunda.
- `Assets/Art/`, `Tools/aseprite/`, `docs/mockups/` alanlarına dokunma.
- Sahneleri/prefabları elle değiştirme; sprite doldurmayı kurucu (PrototypeBuilder) yapsın.
- Commit ve push yok.

## Rapor
Türkçe: değiştirdiğin her dosya, hangi alanı eklediğin/değiştirdiğin, bağlayamadığın/atlattığın şey (varsa) ve kullanıcının Unity'de ne görmesi gerektiği.
