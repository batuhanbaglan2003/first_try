# Silah hissi, Parça 2 (sarı + yeşil, Tek Atış) Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Sarı (Taramalı, Şimşek, Bumerang) ve yeşil (Bomba Atar, Mayın Bırakıcı, Güdümlü Roket) silahlara kendi atış, mermi, isabet ve öldürme imzalarını vermek. Tek Atış'a hafif bir öldürme efekti eklemek. Şimşek mermi yerine anlık zikzak ark olur.

**Architecture:** Parça 1'in deseni sürer. Silahın imzası `WeaponData.feel`'de, efektler `Effects/WeaponFx.cs`'te, parçacıklar `ArenaFx` havuzunda. `ArenaFx`'in kıvılcım havuzu sprite ve büyüyen ölçek desteği kazanır. Böylece çizgi (Şimşek), büyüyen halka (şok dalgası), duman ve yanık izi aynı havuzdan çıkar, her atışta yeni `GameObject` üretilmez. Patlama efektleri silaha göre `WeaponFx.Explosion`'dan geçer (`Bullet.Explode` çağırır). Şimşek yeni bir atış biçimi olur (`WeaponKind.Arc`), `WeaponController.FireArc` ışın gibi anında vurur.

**Tech Stack:** Unity 6000.6.6f1, URP 2D, C# (Assembly-CSharp, asmdef yok), Unity CLI (`unity command script eval`, `unity command console get`).

**Spec:** `docs/arsiv/superpowers/specs/2026-12-15-oynanis-derinlesme-design.md` (5.1 Parça 2, 6b). Önceki parça: `docs/arsiv/superpowers/plans/2026-12-15-silah-hissi-parca1.md`.

## Global Constraints

- Arayüzde oyunun dört rengi yok. Efektler düşmanın rengi ya da silahın rengi + beyaz/gri ile yapılır.
- Böcek teması yok.
- Silah değerleri `Assets/Data/Weapons/*.asset`'te. `PrototypeBuilder.EnsureWeapons` bu değerleri her kurulumda yeniden yazar: değişen değerler builder'a da yazılır, yoksa `.rebuild_unity` bayrağıyla gelen bir kurulum onları geri alır.
- Enum'lar sayı olarak kaydedilir: yeni değerler sona eklenir, eskilerin sırası değişmez.
- Yeni çizim yok. `.aseprite` dosyalarına ve Antigravity'nin `Tools/aseprite` betiklerine dokunulmaz.
- Kullanıcının kararları: Bomba yerde sekmez. Şimşek ~10 birim, duvarda durur, sıçrama 2 düşman / 4 birim. Roket hasarı 15 → 30, yarıçap 1 → 2 (kesin sayı Parça 4'te). Bomba yarıçapı 1,5 → 2.
- Commit yalnız kullanıcı isteyince. Play testinden önce `dorttup_save` yedeği, sonra geri yükleme.

## Review Focus

1. **Odada (Hub) Şimşek:** Hub'da `ArenaFx` yok. Ark yine görünmeli (yedek düz çizgi), hata vermemeli.
2. **Kalkan, boss, Bekçi:** Ark ve şok dalgası `ApplyHit`/`Knock` üzerinden gider. Boss ve Bekçi savrulmaz (`Knock` zaten `CanBeKnockedBack`'e bakar), öldürme efekti onlarda yok.
3. **Havuzdan dönen parça:** Kare kıvılcım havuzdan halka ya da daire sprite'ıyla dönebilir. `Sparks`, `SparksDir`, `Chunk` her alışta sprite'ı kareye geri koymalı.
4. **Bumerang ikinci vuruşu:** Gidiş listesi her fırlatmada temizlenmeli (havuzlu mermi). Duvara çarpıp dönen Bumerang'da da çalışmalı.
5. **Mayın zinciri ve çok patlama:** Aynı karede birkaç patlama `Knock` ve `HitStop`'u üst üste bindirebilir. Donma `HitStop`'un kendi aralık kuralına bırakılır, sarsıntı en büyüğü alır.

---

### Task 1: ArenaFx havuz genişletmesi

**Files:** Modify `Assets/Scripts/Arena/ArenaFx.cs`

**Interfaces (Produces):**
- `Spark` kaydına `scale0`, `scale1` (Vector3), `grow` (bool) eklenir. `Update` ömre göre ölçeği `Lerp(scale0, scale1)` yapar.
- `public void Line(Vector2 from, Vector2 to, Color color, float width, float life, int order = 12)`: havuzdan kare, iki nokta arası, söner.
- `public void Zigzag(Vector2 from, Vector2 to, Color color, float width, float life, float jitter = 0.3f)`: ~0,6 birimlik parçalar, uçlar sabit, ara noktalar dik yönde ±jitter. Altına aynı yoldan 2,5 kat kalın, %35 saydam hale çizgisi.
- `public void Ring(Vector2 pos, Color color, float fromSize, float toSize, float life, int order = 11)`: halka sprite'ı büyüyerek söner (şok dalgası, tık).
- `public void Puff(Vector2 pos, Vector2 vel, Color color, float fromSize, float toSize, float life, float alpha = 0.6f)`: daire sprite'ı büyüyerek söner (roket dumanı).
- `public void Scorch(Vector2 pos, float size, float life)`: yerde koyu daire (renk `#1A1A1A`, alfa 0,55, order 1).
- `public void Char(SpriteRenderer source, float duration)`: düşman çiziminin kopyası titreyerek kömür rengine (`#262626`) döner, sonra koyu parçalara ayrılır (Şimşek öldürmesi). `Melt` gibi coroutine.
- [ ] Yaz, derle, konsol temiz.

### Task 2: Yeni his değerleri ve veri

**Files:** Modify `WeaponData.cs`, `Assets/Data/Weapons/*.asset` (sarı, yeşil, Tek Atış), `Editor/PrototypeBuilder.cs`

**Interfaces (Produces):**
- `WeaponKind { Bullet, Beam, Mine, Arc }`
- `WeaponFeel { None, Triple, Shotgun, Flame, Sniper, Laser, Ice, Basic, Rapid, Lightning, Boomerang, Bomb, Mine, Rocket }`
- `WeaponData.arcRange = 10f` (Şimşek arkının menzili).
- Asset ve builder değerleri:
  - TekAtis: feel Basic.
  - Taramali: feel Rapid.
  - Simsek: feel Lightning, kind Arc, arcRange 10, `fireShake 0.05`, `flashScale 1.3`.
  - Bumerang: feel Boomerang.
  - BombaAtar: feel Bomb, radius 2, `playerRecoil 5`, `gunKick 0.45`, `cameraKick 0.24`, `flashScale 1.5`.
  - MayinBirakici: feel Mine.
  - GudumluRoket: feel Rocket, damage 30, radius 2, `playerRecoil 5`, `gunKick 0.45`, `cameraKick 0.26`, `fireShake 0.08`, `flashScale 1.6`.
  - Açıklamalar yeni değerlere göre (Bomba "2 birimde", Roket "2 birimde", Şimşek "Anında giden ark").
- [ ] Eval: yedi asset'in `feel`/`kind`/`damage`/`explosionRadius` değerleri yukarıdaki gibi.

### Task 3: Şimşek arkı

**Files:** Modify `WeaponController.cs`, `Bullet.cs`

**Interfaces:**
- `Bullet.Chain(Enemy first, WeaponData w, float damage, int shotId)`: statik olur, sıçramaları `ArenaFx.Zigzag` ile çizer. Mermi yolundaki çağrı bunu kullanır.
- `WeaponController.FireArc(Slot s, Vector2 from, Vector2 dir)`: duvara `Raycast` (en fazla `arcRange`), yoldaki ilk düşman `CircleCast` (0,25 yarıçap). Düşman varsa ark onun merkezinde biter, `ApplyHit` + `Chain`. Yoksa ark duvarda / menzil sonunda kıvılcımla söner. `ArenaFx` yoksa (Hub) önceden yaratılmış tek bir yedek çizgi 0,06 sn görünür.
- `Fire` içinde `kind == Arc` ise mermi döngüsü yerine `FireArc`; tepme, sarsıntı, parlama ortak kısımdan gelir.
- [ ] Eval (play, arena): Şimşek slotuyla `FireArc` bir düşmana doğru → düşmanın canı azalır, `LastHitWeapon.feel == Lightning`. Konsol temiz.

### Task 4: WeaponFx imzaları ve patlama girişi

**Files:** Modify `Effects/WeaponFx.cs`, `Bullet.cs`, `WeaponController.cs`

**Interfaces:**
- `public static WeaponFx Instance`.
- `public void OnFire(WeaponData w, Vector2 muzzle, Vector2 aim, Vector2 playerPos)`: `WeaponController.Fire` çağırır.
- `public void Explosion(Vector2 center, float radius, Color color, int hits, WeaponData w)`: `Bullet.Explode` hasardan sonra çağırır.
- `Bullet` mermi izleri `UpdateTrail` içinde: Bumerang dönen iz, Bomba fitil yanıp sönmesi + kıvılcım, Roket duman.

İmzalar (başlangıç değerleri, kullanıcı oynayınca ayarlanır):
- [ ] **Tek Atış:** Öldürme: atış yönünde 6 kıvılcım + 1 küçük beyaz parça.
- [ ] **Taramalı:** Her atışta yana sıçrayan açık gri kovan (`Chunk`, nişana dik ±, hafif geri). Öldürme "delik deşik": 10 küçük parça her yöne + atış yönünde 8 kıvılcım.
- [ ] **Şimşek:** Ark: çekirdek beyaz 0,07 genişlik, hale silah renginde. İsabet: beyaz ve silah rengi cızırtılı kıvılcımlar. Öldürme: `Char` + 6 koyu parça + 4 beyaz kıvılcım.
- [ ] **Bumerang:** Uçarken her karede arkasında silah renginde, dönen, 0,15 sn kalan parça. Oyuncuya dönünce elde küçük `Ring` + kıvılcım. Dönüşte gidişte vurduğu düşmana değerse: `HitStop.Freeze(0.035f)`, `Knock(dir, 2.2f)`, beyaz kıvılcım halkası. Öldürme: düşman dönme yönünde savrulan 2 parça.
- [ ] **Bomba Atar:** Uçarken fitil: renk silah rengi ↔ beyaz, sona doğru hızlanır; arkasından kıvılcım. Patlama: şok dalgası `Ring` (yarıçap 0,4 → 2,6 kat), yarıçapın 1,5 katındaki düşmanlara dışarı `Knock(.., 2.5f)`, `Scorch` 4 sn, `CameraShake.Shake(0.3f, 0.22f)`.
- [ ] **Mayın:** Kurulunca `Ring` (0,2 → 0,9, beyaz) + 3 kıvılcım. Patlama: Bomba gibi şok dalgası ve savurma, yanık izi yok.
- [ ] **Güdümlü Roket:** Uçarken duman (`Puff`, gri, büyüyerek söner). Patlama: iki halka, savurma `3f`, yanık izi, `CameraShake.Shake(0.35f, 0.25f)`, 12 kıvılcım.
- [ ] **Patlayıcı öldürmeleri (Bomba, Mayın, Roket):** Patlamadan dışarı savrulan 3 parça + kıvılcım (Roket daha büyük).
- [ ] Konsol temiz. Hub'da ateş: hata yok.

### Task 5: Belgeler, doğrulama, test listesi

- [ ] GDD: sürüm 0.42 notu, 6.3 tablosunda Şimşek, Bomba, Roket satırları. PLAN.md notu.
- [ ] `dorttup_save` yedeği → play modu eval'leri → geri yükleme.
- [ ] Taze gözden geçirme (tek reviewer, bütün değişiklik). Kullanıcıya test listesi.
