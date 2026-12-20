# Silah hissi, Parça 1 (kırmızı + mavi, Lazer dengesi) Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Kırmızı (Üçlü Atış, Pompalı, Alev) ve mavi (Sniper, Lazer, Buz Tüfeği) silahlara kendi isabet ve öldürme imzalarını vermek. Lazeri kısmak (menzil, hasar düşüşü, ısınma), ama daha güçlü hissettirmek.

**Architecture:** Silahın hangi imzayı kullanacağı `WeaponData`'daki yeni `feel` alanında durur. İsabet ve öldürme anında hangi silahın vurduğu `Enemy` üstüne yazılır (`LastHitWeapon`, `LastHitDirection`, `LastHitPierce`). Bütün silaha özel efektler tek bir yeni dosyada toplanır: `Effects/WeaponFx.cs`. Bu dosya `Enemy.Died` ve `Enemy.Damaged` olaylarını dinler ve `ArenaFx`'in parçacık havuzunu kullanır. Lazer hesapları test edilebilsin diye saf bir statik sınıfta durur (`Weapons/LaserMath.cs`).

**Tech Stack:** Unity 6000.6.6f1, URP 2D, C# (Assembly-CSharp, asmdef yok), Unity CLI + `com.unity.pipeline` (`unity command script eval`, `unity command console get`).

**Spec:** `docs/arsiv/superpowers/specs/2026-12-15-oynanis-derinlesme-design.md` (5.1 Parça 1, 6b)

## Global Constraints

- Arayüzde oyunun dört rengi kullanılmaz. Efektler düşmanın rengi (oyun rengi) + beyaz ile yapılır.
- Böcek teması yok (efektlerde de).
- Silah değerleri `Assets/Data/Weapons/*.asset` içinde. Denge koddan değil buradan yapılır.
- Mevcut `.aseprite` dosyalarının katman adlarına ve etiketlerine dokunulmaz. Yeni çizim yok, efektler koddan (kare sprite, `ArenaFx`).
- Silah değiştirmeye zorlayan mekanik yok (aşırı ısınma gibi).
- 40 düşman aynı anda, WebGL'de akıcı. Parçacıklar `ArenaFx` havuzundan, yeni `GameObject` üretimi kare başına değil.
- Kullanıcı test eder. Commit yalnız kullanıcı "commit at" deyince.
- Unity CLI kuralları (hafıza): `isPlaying` kontrolü ayrı komut olarak, yenilemeden hemen önce. Script değişikliğinden sonra `AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate)` ile zorla içe aktar ve yeni kodun çalıştığını doğrula. Play testinden önce `dorttup_save` yedeği aynı turda alınır.

## Review Focus

1. **Boss'a ve Bekçi'ye vuruş:** `FinalBoss` (renk boss'ları dahil) `Enemy`'den türer. Silaha özel ölüm efekti ve parçalanma boss'a ve Bekçi'ye uygulanmamalı (`e is FinalBoss || e.IsGuardian`), mevcut büyük ölüm efektleri kalır. Lazer hasar düşüşü boss'a da doğru işlemeli (tek hedef = tam hasar).
2. **Kalkanlı / Renk Kalkancısı emişi:** Vuruş kalkana çarpıp hasar vermediğinde `LastHitWeapon` yine yazılmalı ama "üçlü isabet" bonusu ve isabet efekti hasar verilmemiş vuruşta çalışmamalı.
3. **Silah değiştirince ve duraklatınca Lazer:** Silah değişince ısınma sıfırlanır. `GamePause` sırasında ısınma artmaz.
4. **Odada (hub) ateş:** Odada da silah sıkılıyor. `WeaponFx` arena olmayan sahnede `ArenaFx.Instance == null` olunca sessizce hiçbir şey yapmamalı.
5. **Havuzdan dönen düşman:** `Enemy` havuzlanıyor. `LastHit*` alanları `Spawn`'da sıfırlanmalı, yoksa önceki ölümden kalan silah yeni düşmanın ölümüne efekt verir.

---

### Task 1: Lazer hesapları ve dengesi

**Files:**
- Create: `Assets/Scripts/Weapons/LaserMath.cs`
- Modify: `Assets/Scripts/Player/WeaponController.cs` (`FireBeam`, `Update`, `Select`)
- Modify: `Assets/Data/Weapons/Lazer.asset` (sadece gerekirse)

**Interfaces:**
- Produces:
  - `public static class LaserMath`
    - `public const float Range = 9f;`
    - `public const int FullHits = 3;`
    - `public const float FalloffFactor = 0.5f;`
    - `public const float WarmupTime = 0.5f;`
    - `public const float ColdDamage = 0.4f;`
    - `public const float ReleaseGrace = 0.2f;`
    - `public static float HitFactor(int hitIndex)`: 0, 1, 2 için 1. 3 ve sonrası için 0,5.
    - `public static float Warmup01(float heldTime)`: 0..1, `heldTime / WarmupTime`, sınırlı.
    - `public static float WarmupDamage(float heldTime)`: `Lerp(ColdDamage, 1, Warmup01)`.
  - `WeaponController.BeamHeat01` (public float, 0..1): Task 5'teki görsel bunu okur.

- [ ] **Step 1:** `LaserMath`'i yaz (yukarıdaki imzalar ve değerler).
- [ ] **Step 2: Doğrulama (eval):** `isPlaying` kontrolünden sonra zorla içe aktar. `unity command script eval` ile şunları yazdır ve beklenenle karşılaştır:
  - `LaserMath.HitFactor(0)`, `(2)`, `(3)`, `(7)` → `1, 1, 0.5, 0.5`
  - `LaserMath.WarmupDamage(0)`, `(0.25f)`, `(0.5f)`, `(2f)` → `0.4, 0.7, 1, 1`
- [ ] **Step 3: `FireBeam`'i değiştir:**
  - Işın uzunluğu: `min(duvar mesafesi, LaserMath.Range)`.
  - `CircleCastAll` sonuçları mesafeye göre sıralanır.
  - i. düşmana hasar: `w.damage * s.damageMultiplier * LaserMath.HitFactor(i) * LaserMath.WarmupDamage(beamHeld)`.
- [ ] **Step 4: Isınma sayacı (`Update`):**
  - Lazer ateşlenirken `beamHeld += dt`.
  - Ateş bırakılınca `beamReleased += dt`. `ReleaseGrace`'i geçince `beamHeld = 0`.
  - `Select` çağrılınca hemen `beamHeld = 0`.
  - Duraklatmada `Update` zaten erken döner, sayaç artmaz.
- [ ] **Step 5: Doğrulama (eval):** Arena sahnesinde play modunda bir düşman sırasına reflection ile `FireBeam` çağrısı yerine, `LaserMath` üzerinden sıralı hasar listesini hesaplayan bir eval. Konsolda hata yok (`unity command console get`).
- [ ] **Step 6:** GDD 6.3 Lazer satırını güncelle: "~9 birim, ilk 3 düşmana tam, sonrakilere yarı hasar; 0,5 sn ısınma (başta %40 hasar), bırakınca 0,2 sn tolerans".

### Task 2: İsabet ve öldürme bilgisinin düşmana yazılması

**Files:**
- Modify: `Assets/Scripts/Weapons/WeaponData.cs`
- Modify: `Assets/Scripts/Weapons/Bullet.cs` (`ApplyHit`, `Hit`, `Launch`/`Configure`)
- Modify: `Assets/Scripts/Enemies/Enemy.cs`
- Modify: `Assets/Scripts/Player/WeaponController.cs` (`Fire`, `FireBeam`)
- Modify: `Assets/Data/Weapons/*.asset` (her silaha `feel` değeri)

**Interfaces:**
- Produces:
  - `public enum WeaponFeel { None, Triple, Shotgun, Flame, Sniper, Laser, Ice }` (`WeaponData.cs`). Sarı ve yeşil değerler Parça 2'de eklenir.
  - `WeaponData.feel` (public `WeaponFeel`).
  - `Bullet.ApplyHit` için yeni aşırı yükleme: `public static void ApplyHit(IDamageable target, float damage, bool colored, EnemyColor color, Vector2 direction, WeaponData weapon, int shotId, int pierceIndex)`. Eski imza `weapon: null, shotId: 0, pierceIndex: 0` ile buna gider.
  - `Enemy` alanları (salt okunur dışarıya):
    - `WeaponData LastHitWeapon`
    - `Vector2 LastHitDirection`
    - `int LastHitShot`
    - `int LastHitPierce`
  - Bunları yazan statik bağlam: `Enemy.HitContext` (`BaseWeaponHit` desenindeki gibi). `ApplyHit` hasar vermeden önce yazar, sonra temizler.
  - `Spawn` içinde `LastHit*` sıfırlanır.
  - `Enemy.Damaged` olayı değişmez. Yeni olay: `public static event Action<Enemy> Hit;`. Hasar gerçekten uygulandığında (kalkan emişinde ve `amount <= 0`'da değil) tetiklenir.
  - `Bullet.ShotId`: aynı atıştaki (Üçlü, Pompalı) mermiler aynı kimliği taşır. `WeaponController.Fire` her çağrıda sayacı 1 artırır.
  - Delme sırası: `pierceIndex = maxHits - hitsLeft`, mermi her isabette artar. Lazerde ışın sırası.

- [ ] **Step 1:** `WeaponFeel` enum'unu ve `feel` alanını ekle. Asset'lere değerleri yaz: UcluAtis=Triple, Pompali=Shotgun, AlevPuskurtucu=Flame, Sniper=Sniper, Lazer=Laser, BuzTufegi=Ice, diğerleri None.
- [ ] **Step 2:** `ApplyHit` aşırı yüklemesi, `HitContext`, `Enemy.LastHit*`, `Enemy.Hit` olayı, `Spawn`'da sıfırlama. Mermiler, Şimşek sıçraması ve Lazer yeni imzayı silahla birlikte çağırır.
- [ ] **Step 3: Doğrulama (eval, play modu, arena):** Bir düşmanı Sniper `WeaponData` ile `ApplyHit` üzerinden vur.
  - `LastHitWeapon.feel == Sniper`, `LastHitPierce` doğru.
  - Kalkanlı bir düşmana önden vuruşta `Enemy.Hit` tetiklenmez (sayacı eval'de dinleyerek).
  - Konsolda hata yok.

### Task 3: WeaponFx iskeleti ve yönlü parçacık

**Files:**
- Create: `Assets/Scripts/Effects/WeaponFx.cs`
- Modify: `Assets/Scripts/Arena/ArenaFx.cs`

**Interfaces:**
- Consumes: `Enemy.Died`, `Enemy.Hit`, `Enemy.LastHit*`, `WeaponFeel`.
- Produces:
  - `ArenaFx.SparksDir(Vector2 pos, Vector2 dir, float spreadDeg, int count, Color color, float speed, float life, float size)`: mevcut `Sparks` gibi ama açı `dir` etrafında ±`spreadDeg/2`.
  - `ArenaFx.Chunk(Vector2 pos, Vector2 vel, Color color, float size, float life)`: büyük, yavaşlayan, dönerek sönen tek parça (öldürme parçaları için). Kıvılcım havuzunu kullanır, dönme eklenir.
  - `public class WeaponFx : MonoBehaviour`: `ArenaFx` ile aynı nesnede. `OnEnable`'da olaylara abone olur. `switch (feel)` ile silah başına `OnHit(Enemy, WeaponData)` ve `OnKill(Enemy, WeaponData)`.
  - Boss ve Bekçi için öldürme efekti uygulanmaz, mevcut büyük patlama kalır (`e is FinalBoss || e.IsGuardian`). İsabet efektleri (kıvılcım, lazer) boss'ta da çalışır.
- [ ] **Step 1:** `SparksDir` ve `Chunk`'ı yaz.
- [ ] **Step 2:** `WeaponFx` iskeleti: abonelik, `switch`, boş durumlar. Arena prefab/sahnesinde `ArenaFx`'in olduğu nesneye ekle (builder menüsü üzerinden, ArenaFx nasıl ekleniyorsa öyle).
- [ ] **Step 3: Doğrulama:** Arena sahnesinde `WeaponFx` var. Odada ateş edip öldürünce hata yok (Review Focus 4). Konsol temiz.

### Task 4: Kırmızı silahların imzaları

**Files:**
- Modify: `Assets/Scripts/Effects/WeaponFx.cs`
- Modify: `Assets/Scripts/Player/WeaponController.cs` (Alev sürekli titreme)
- Modify: `Assets/Data/Weapons/UcluAtis.asset`, `Pompali.asset`, `AlevPuskurtucu.asset` (his alanları)

Spec 5.1 tablosundaki imzalar. Kesin değerler uygulayıcıda. Başlangıç değerleri:

- [ ] **Step 1: Üçlü Atış.**
  - Aynı `LastHitShot` ile aynı düşmana 3. isabet 0,15 sn içinde gelirse: `HitStop.Freeze(0.03f)`, `Knock(dir, 2f)`, beyaz kıvılcım halkası.
  - Öldürme: düşmanın renginde 3 `Chunk`, atış yönünde ±25°'ye savrulur.
  - Asset: `fireShake 0.05`, `gunKick 0.2`, `flashScale 1.2`.
- [ ] **Step 2: Pompalı.** Öldürme: `SparksDir` 14 parça, saçma yönünde 40° koni, hızlı. 2 `Chunk`. Asset'teki mevcut his değerlerine dokunulmaz.
- [ ] **Step 3: Alev.**
  - İsabet: düşmanın üstünde turuncu-beyaz (düşman rengiyle karışık) 2 kıvılcım, yukarı doğru.
  - Ateş sürerken her 0,1 sn'de `CameraShake.Shake(0.03f, 0.1f)`.
  - Öldürme: sprite yerinde kısa süre (0,25 sn) küçülerek söner ("erime" kopyası, `ArenaFx`'te kısa ömürlü sprite) ve yerde 1,5 sn kalan sönük kor işareti (`ArenaFx.Mark`).
- [ ] **Step 4: Doğrulama:** Konsol temiz. Eval ile arena play modunda bir Üçlü Atış mermisi üçlüsünü aynı düşmana uygulayıp donmanın tetiklendiğini (`HitStop` sayacı) gör. Kullanıcıya bırakılan: hissin kendisi.

### Task 5: Mavi silahların imzaları

**Files:**
- Modify: `Assets/Scripts/Effects/WeaponFx.cs`
- Modify: `Assets/Scripts/Player/WeaponController.cs` (Lazer görüntüsü, Sniper izi)
- Modify: `Assets/Scripts/Enemies/Enemy.cs` (yavaşlarken buz tonu)
- Modify: `Assets/Data/Weapons/Sniper.asset`, `Lazer.asset`, `BuzTufegi.asset`

- [ ] **Step 1: Sniper.**
  - Mermi arkasında 0,12 sn kalan ince beyaz iz: `ArenaFx.Flash` her karede önceki konumdan şimdikine ya da `TrailRenderer`, hangisi havuzla daha ucuzsa.
  - Öldürme: `LastHitPierce`'e göre büyüyen patlama: 0 → küçük, 2 → büyük + `CameraShake.Shake(0.15f, 0.12f)`.
- [ ] **Step 2: Lazer görüntüsü.**
  - Kalınlık `Lerp(0.08, 0.2, BeamHeat01)`, renk `BeamHeat01` ile beyaza doğru parlar.
  - Işın boyunca rastgele 2 kıvılcım/kare.
  - Değdiği her düşmanda kıvılcım, ışın ucunda çarpma parlaması (kısa daire).
  - Ateş sürerken sürekli `CameraShake.Shake(0.02f + 0.03f * BeamHeat01, 0.1f)` ve silahta ±0,02 birim titreme.
  - Öldürme: iki `Chunk`, ışına dik iki yöne ayrılır.
- [ ] **Step 3: Buz Tüfeği.**
  - Mermi arkasından seyrek beyaz-mavi kıvılcım (buz kristali).
  - Yavaşlayan düşman yavaşlama süresince beyaz-mavi tona kayar (`Enemy`, `slowTimer > 0` iken renk `Lerp(renk, buzBeyazı, 0.45)`; buz beyazı sabit `#D8ECFF`, oyun rengi değil).
  - Yavaşken ölen düşman: 12 küçük buz kırığı (`Sparks`, beyaz-mavi) + 3 `Chunk`.
- [ ] **Step 4: Doğrulama:** Konsol temiz. Eval ile `BeamHeat01` ısınma eğrisi (0, 0,25 sn, 0,5 sn) beklenen değerleri veriyor. Silah değişince 0'a dönüyor.

### Task 6: Belgeler ve kullanıcı testi

**Files:**
- Modify: `docs/GDD.md` (sürüm satırı 0.41, 6.3 tablo notları, 13.1 vuruş hissi)
- Modify: `docs/PLAN.md` (15 Aralık notu: oynanışı derinleştirme turu, Parça 1 test bekliyor)

- [ ] **Step 1:** GDD 0.41 notu: Parça 1'in özeti (silah başına imzalar, lazer dengesi). GDD 20 "Belki sonra"ya "silahların geliştikçe yetenek kazanması" eklenir. 19. bölümdeki eski "Hikâye, diyalog, ara sahne" ve "Birden fazla boss" maddeleri güncel tasarıma göre düzeltilir.
- [ ] **Step 2:** PLAN.md notu.
- [ ] **Step 3:** Play testinden önce kayıt yedeği alınır, kullanıcıya test listesi verilir (her silah için neye bakacağı). Commit kullanıcı isteyince.

---

## Self-review notları

- Spec 5.1 Parça 1 satırları: Üçlü (T4), Pompalı (T4), Alev (T4), Sniper (T5), Lazer görüntü (T5) ve denge (T1), Buz (T5). "Ortak öldürme kuralı" (düşman rengi, mevcut parçalanmanın üstüne) T3'te. 6b Lazer toleransı T1.
- Testler NUnit değil, Unity CLI `script eval` ile. Projede test assembly'si yok, scriptler asmdef'siz (Assembly-CSharp). His kısmı sadece kullanıcının oynamasıyla doğrulanır (CLAUDE.md).
