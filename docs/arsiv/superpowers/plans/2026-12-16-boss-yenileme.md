# Boss yenileme Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Dört renk boss'unu (Koç, Gözcü, Kovan, Spor) hikâyeye uygun dört yeni boss'la değiştirmek: Dövüş devi, Satranç Veziri, Yarış arabası, Mantar canavarı; her birinin 3 saldırısı ve yeni bir şey ekleyen öfkesi olur.

**Architecture:** `FinalBoss` ortak temel olarak kalır (hareket, uyarı, mermi, çizgi, hasar kuralı, Çekirdek'in evre döngüsü). Renk boss'ları `FinalBoss`'tan türeyen dört ayrı sınıf olur ve `SoloCycle`'ı geçersiz kılar. Eski Koç/Gözcü/Kovan/Spor kodu ilgili yeni sınıfa taşınır ya da silinir; Çekirdek'in kodu (`RedCycle`…`GreenCycle`) bu planda değişmez.

**Tech Stack:** Unity 6000.6.6f1, URP 2D, C#. Test çerçevesi yok: doğrulama Unity CLI ile oyun modunda (`unity command script eval`) yapılır, kullanıcı ayrıca oynar.

**Spec:** `docs/arsiv/superpowers/specs/2026-12-16-boss-yenileme-design.md`

## Global Constraints

- Can, hasar ve savaş süresi bugünkü seviyede: renk boss'u 9000 can (EnemyData), boss mermisi `BossBulletDamage = 3f` (24 can), temas 36, ışın 40.
- Her saldırı uyarılıdır (GDD 8: uyarısız hasar yok). Boss başına en fazla 3 saldırı; öfke (can < %50) yeni saldırı ya da kural ekler.
- Hasar kuralı aynı: kendi rengindeki silah (1,5 kat) ve Tek Atış tam vurur, diğerleri engellenir; o renkte silah yoksa %50 (`FinalBoss.ModifyDamage`).
- Dosya ve sınıf adları: `BossBrawler` (kırmızı), `BossQueen` (mavi), `QueenPawn` (piyon), `BossRacer` (sarı), `BossShroom` (yeşil). Görünen adlar: DEV / THE BRAWLER, VEZİR / THE QUEEN, YARIŞÇI / THE RACER, MANTAR / THE SHROOM (Türkçe ve İngilizce `Loc.T`).
- Yeni çizimler gelene kadar eski `Boss*.aseprite` çizimleri yer tutucu olarak kalır; eski `.aseprite` dosyalarına dokunulmaz.
- Commit yalnızca kullanıcı "commit at" deyince; Antigravity'nin dosyaları commit'e girmez.
- Oyun modu testinden hemen önce `dorttup_save` yedeklenir, sonra geri yüklenir. Derlemeden önce `isPlaying` ayrı bir komutla kontrol edilir.

## Review Focus

1. Oyuncu ölünce ya da "Odaya dön" seçilince (`Halt`) bütün yerde kalan şeyler (çizgiler, iz, sarmaşık, spor topları, gölge, piyonlar) temizlenir; boss havadayken (Mantar) durdurulursa dokunulmazlıkta kalmaz.
2. Boss duvara ya da köşeye sıkışmaz: Araba ve Dev'in hücumu arena sınırında biter, Vezir arena dışındaki kareye ışınlanmaz.
3. Öfke tam bir kez tetiklenir ve can %50'nin altına bir vuruşta düşse de yeni saldırı devreye girer.
4. Çekirdek'in dört evresi bu plandan etkilenmez (regresyon).
5. "Tekrar dene" ile sahne yeniden yüklenince boss baştan ve temiz başlar (statik durum kalmaz).

Her maddenin testi ilgili görevin doğrulama adımındadır.

---

### Task 1: FinalBoss'u genişletilebilir yap, renk boss'larını alt sınıflara bağla

**Files:**
- Modify: `Assets/Scripts/Boss/FinalBoss.cs`
- Modify: `Assets/Scripts/Editor/BuilderBoss.cs`

**Interfaces:**
- Produces (FinalBoss, hepsi `protected` ya da `public virtual`):
  - `protected virtual IEnumerator SoloCycle(int cycle)`: varsayılanı bugünkü `SoloLoop` içindeki switch'in tek turu.
  - `public virtual string DisplayName`
  - `protected bool Airborne { get; set; }`: true iken `ModifyDamage` 0 döner ve hitbox kapalıdır (Mantar).
  - `public string CurrentAttack { get; protected set; }`: o anki saldırının adı (test ve ileride çizim için), saldırı başında atanır.
  - `protected virtual void OnHalt()`: `Halt` ve `OnDeath` içinde çağrılır; alt sınıf yerde kalanları temizler.
  - Şu üyeler `private`tan `protected`a: `Drift`, `Hover`, `HoverStep`, `SeekSight`, `Warn`, `BossSteer`, `Predict`, `CanSee`, `Blocked`, `Rotate`, `Shoot`, `ShootFrom`, `AddLine`, `RemoveLine`, `ClearLines`, `AttackPose`, `ToPlayer`, `PlayerPos`, `PlayerVel`, `AngleToPlayer`, `AngleOf`, `Pace`, `arenaHalf`, `moveVelocity`, `playerHealth`, `stunned`, `lastAttack`, `BodyRadius`, `BulletLife`, `BossBulletDamage`.
- Produces (BuilderBoss): `static T CreateColorBoss<T>(string name, string sprite, int color, EnemyData data, Vector2[] perches) where T : FinalBoss`.

- [ ] **Step 1:** Üyeleri yukarıdaki gibi aç, `SoloLoop`'u `SoloCycle(cycle)` çağıran döngüye çevir, `Airborne`, `CurrentAttack`, `OnHalt` ekle. Bugünkü Koç/Gözcü/Kovan/Spor rutinleri şimdilik yerinde kalır (varsayılan `SoloCycle` onları çağırır).
- [ ] **Step 2:** `CreateColorBoss`'u generic yap; bu görevde dört renk de hâlâ `FinalBoss` ile kurulur.
- [ ] **Step 3: Derle, sahneyi yeniden kur, regresyon testi.** Derleme temiz. Boss sahnesini builder ile yeniden kur. Oyun modunda `GameState.Instance.PendingBoss` 0..4 için sırayla `SceneLoader.LoadBoss()`, oyuncu `Invulnerable`, 15 sn bekle. Beklenen: her biri saldırıyor (`CurrentAttack` en az 2 farklı değer aldı), konsolda yeni hata yok. Çekirdek'te (4) `Phase` hasarla 1'e geçiyor.

### Task 2: Kırmızı, Dövüş devi (`BossBrawler`)

**Files:**
- Create: `Assets/Scripts/Boss/BossBrawler.cs`
- Modify: `Assets/Scripts/Boss/FinalBoss.cs` (Koç rutinleri buraya taşınır ve FinalBoss'tan silinir: `RamCycle`, `RamCharges`, `Stunned`, `RamStomp` ve sabitleri)
- Modify: `Assets/Scripts/Editor/BuilderBoss.cs` (kırmızı `CreateColorBoss<BossBrawler>`)

**Interfaces:**
- Consumes: Task 1'deki korumalı üyeler, `CurrentAttack`, `OnHalt`.
- Produces: `CurrentAttack` değerleri `"charge"`, `"slam"`, `"combo"`.

- [ ] **Step 1: Saldırılar** (spec "Kırmızı"):
  - `"charge"`: bugünkü Koç hücumu aynen (tahminli, duvara çarparsa sersemleme 1,1 sn / öfkede 0,75 sn), 3 hücum.
  - `"slam"`: zıplar; düşeceği yerde (oyuncunun 0,8 sn sonraki tahmini konumu) gölge/daire 0,8 sn yanar; iner, 18'li halka. Uzak-orta mesafede seçilir.
  - `"combo"`: oyuncu 4,5 birimden yakınsa; 3 yumruk, her biri öncesi oyuncuya bakan 60° koni 0,35 sn yanıp söner, sonra o koniye 5'li yelpaze.
  - Aynı saldırı üst üste gelmez (`lastAttack`).
- [ ] **Step 2: Öfke:** hücum ikişer gelir; ikinci hücum birincinin bittiği yerden oyuncuya döner (sersemleme yalnız ikincinin sonunda).
- [ ] **Step 3: Doğrula.** Derle, sahneyi kur. PendingBoss 0, 30 sn, oyuncu dokunulmaz: `CurrentAttack` en az `charge` ve (`slam` ya da `combo`) gördü. Oyuncuyu boss'un 3 birim yanına koyunca 5 sn içinde `combo`. Boss canını reflection ile %49'a indir: sonraki hücum turunda iki hücum. Hücum sırasında boss arena sınırının dışına çıkmıyor (konum `arenaHalf` içinde). Konsolda hata yok.

### Task 3: Mavi, Satranç Veziri (`BossQueen`, `QueenPawn`)

**Files:**
- Create: `Assets/Scripts/Boss/BossQueen.cs`, `Assets/Scripts/Boss/QueenPawn.cs`
- Modify: `Assets/Scripts/Boss/FinalBoss.cs` (Gözcü rutinleri taşınır/silinir: `WatcherCycle`, `Teleport`, `Snipe`, `perches` kullanımı)
- Modify: `Assets/Scripts/Boss/BossArena.cs` (`public QueenPawn SpawnPawn(Vector2 position, Vector2 facing, EnemyColor color)`; `minions` listesine eklenir, `maxMinions` sınırına tabi)
- Modify: `Assets/Scripts/Editor/BuilderBoss.cs` (mavi `CreateColorBoss<BossQueen>`, `Pawn` prefab'ı: `QueenPawn` + Shooter'ın EnemyData'sı, can 300, Minion çizimi yer tutucu)

**Interfaces:**
- Produces: `CurrentAttack` değerleri `"move"`, `"lines"`, `"snipe"`, `"pawns"`.
- `QueenPawn : Enemy`: 2 birimlik adımlarla `facing` yönünde yürür, 3 sn'de bir önündeki düz çizgiyi 0,8 sn yakar (`ArenaFx.MakeLine`), sonra ışın atar; ışın Vezir'in ışınıyla aynı hasarı verir (40 can, `PlayerHealth.TakeHit(int hp, Vector2 dir)`). Duvara gelince geri döner.

- [ ] **Step 1: Tahta:** Arena 2x2 birimlik karelere bölünür. Savaş başında zeminde sönük dama (kare başına beyaz %6 / %0 sprite, boss renginde değil) belirir; `OnHalt` ve ölümde kalkar. Kare merkezi hesabı: `Vector2 CellCenter(Vector2Int cell)`, `Vector2Int CellOf(Vector2 pos)`.
- [ ] **Step 2: Saldırılar:**
  - `"move"`: oyuncuya 6-12 birim uzaktaki, oyuncuyu gören bir kareye ışınlanır; hedef kare 0,6 sn önce yanar (bugünkü `Teleport` görseli).
  - `"lines"`: bulunduğu kareden 8 yön (düz ve çapraz) çizgileri yerde 0,8 sn yakar, sonra 0,35 sn delici ışın (ışın genişliği bugünkü `SnipeWidth`, duvarda durur). Öfkede 8 yön yerine 8 yön + 0,4 sn sonra 22,5° kaydırılmış ikinci 8 yön.
  - `"snipe"`: bugünkü Gözcü nişanı aynen (izleyen ince çizgi, kilit, kalın ışın).
  - Döngü: `move` → (`lines` ya da `snipe`, üst üste aynısı değil).
- [ ] **Step 3: Öfke:** Öfkeye girerken bir kez `"pawns"`: iki piyon, Vezir'in sağ ve sol karesinde, oyuncuya bakan yönde. Piyon ölünce 10 sn sonra yerine yenisi (en fazla 2 canlı).
- [ ] **Step 4: Doğrula.** PendingBoss 1, 30 sn: `move`, `lines`, `snipe` görüldü; boss her ışınlanmadan sonra `arenaHalf` içinde ve bir kare merkezinde (±0,05). Canı %49'a indir: 2 sn içinde 2 `QueenPawn` var. `Halt()` çağır: piyon, çizgi ve dama yok. Konsolda hata yok.

### Task 4: Sarı, Yarış arabası (`BossRacer`)

**Files:**
- Create: `Assets/Scripts/Boss/BossRacer.cs`
- Modify: `Assets/Scripts/Boss/FinalBoss.cs` (Kovan rutinleri silinir: `HiveCycle`, `HiveRain`, `HiveDronesAttack`, `HiveSpiral` ve sabitleri)
- Modify: `Assets/Scripts/Arena/ArenaFx.cs` (gerekirse `Hazard`'a sahibi temizleyebilsin diye `public void ClearHazards()`; arena dışı sahnede de çalışmalı)
- Modify: `Assets/Scripts/Editor/BuilderBoss.cs` (sarı `CreateColorBoss<BossRacer>`)

**Interfaces:**
- Produces: `public Vector2 Heading` (birim vektör; çizim gelince 8 yönlü kare seçimi buna bağlanacak). `CurrentAttack` değerleri `"lap"`, `"rush"`, `"drift"`.

- [ ] **Step 1: Sürüş:** Hız `moveVelocity`'ye dönüş hızı sınırlı yumuşak dönüşle (en çok 220°/sn) verilir; `Heading` hız yönüdür. Yer tutucu çizimde sprite `Heading` açısına döndürülür (çizim gelince kaldırılacak).
- [ ] **Step 2: Saldırılar:**
  - `"lap"`: arenanın %70'i boyutunda oval üstünde 4 sn sürer (hız 9), her 0,15 sn arkasına `ArenaFx.Hazard` (yarıçap 0,45, ömür 3 sn, öfkede 5 sn). Hazard dokununca hasar verir (bugünkü Hazard davranışı).
  - `"rush"`: durur, 0,6 sn egzoz parlaması ve yerde oyuncuya doğru ok (çizgi), sonra 20 hızla düz gider; arena sınırına gelince durur ve 0,8 sn sersemler (`stunned`). Öfkede arka arkaya 2 hücum, sersemleme sonda.
  - `"drift"`: 1,5 sn yerinde 540° döner, her 0,08 sn sol ve sağ yanından birer mermi.
- [ ] **Step 3: Doğrula.** PendingBoss 2, 30 sn: üç saldırı görüldü; `lap` sırasında sahnede en az 10 hazard var; `rush` sonunda boss `arenaHalf - BodyRadius` içinde. Canı %49: sonraki `rush`'ta iki hücum. `Halt()`: hazard kalmıyor. Konsolda hata yok.

### Task 5: Yeşil, Mantar canavarı (`BossShroom`)

**Files:**
- Create: `Assets/Scripts/Boss/BossShroom.cs`
- Modify: `Assets/Scripts/Boss/FinalBoss.cs` (Spor rutinleri silinir: `SporeCycle`, `SporeTargets` ve sabitleri)
- Modify: `Assets/Scripts/Arena/ArenaFx.cs` (`public void VineWall(Vector2 from, Vector2 to, float warn, float life, Color color, PlayerHealth player)`: 0,8 sn yanıp sönen çizgi, sonra `life` sn dokunana yarım saniyede bir 12 hasar veren, mermileri durdurmayan sarmaşık şeridi)
- Modify: `Assets/Scripts/Editor/BuilderBoss.cs` (yeşil `CreateColorBoss<BossShroom>`)

**Interfaces:**
- Consumes: `Airborne`, `ArenaFx.AcidPool`, `OnHalt`.
- Produces: `CurrentAttack` değerleri `"jump"`, `"spores"`, `"vines"`.

- [ ] **Step 1: Saldırılar:**
  - `"jump"`: `Airborne = true`, sprite yukarı kalkıp kaybolur; yerde oyuncuyu takip eden gölge 1,2 sn büyür, son 0,5 sn kilitlenir; boss gölgenin yerine iner (`Airborne = false`), 36 temas hasarı yarıçapı 2, çevresine 4 asit havuzu (bugünkü `PoolRadius`, `PoolTime`).
  - `"spores"`: 5 yavaş (hız 3) spor topu oyuncunun çevresine; her biri 2 sn sonra ya da oyuncuya 1 birim yaklaşınca patlar ve küçük havuz (yarıçap 1,0, 3 sn) bırakır.
  - `"vines"`: 2 sarmaşık şeridi, biri oyuncunun 3 birim önünde hareket yönüne dik, biri oyuncuyla boss arasında; ömür 4 sn.
  - Döngü: saldırılar arası bugünkü yavaş takip, aynısı üst üste yok.
- [ ] **Step 2: Öfke:** `jump` üç kez art arda, her inişte havuz.
- [ ] **Step 3: Doğrula.** PendingBoss 3, 30 sn: üç saldırı görüldü; `jump` sırasında boss'a `TakeDamage` 0 hasar (can değişmiyor). `jump` ortasında `Halt()`: `Airborne` false, sprite görünür, gölge ve sarmaşık yok. Canı %49: sonraki `jump` üç iniş. Konsolda hata yok.

### Task 6: Adlar, metinler ve belgeler

**Files:**
- Modify: dört yeni sınıfta `DisplayName`; `Assets/Scripts/Boss/FinalBoss.cs` (eski `DisplayName` switch'i ve kullanılmayan sabitler kalkar)
- Modify: `docs/GDD.md` (11.4 yeni dört boss ile yeniden yazılır, sürüm notu), `docs/PLAN.md` (not), `docs/ART_HANDOFF.md` (Boss'lar satırı: yeni dosya adları)

- [ ] **Step 1:** Adlar Global Constraints'teki gibi. Boss'a girişte ortadaki yazı yeni adı ve kuralı gösterir.
- [ ] **Step 2:** GDD 11.4'ü yeni boss'larla yeniden yaz (saldırılar, öfke, sayılar), eski Koç/Gözcü/Kovan/Spor metnini kaldır; sürüm notu.
- [ ] **Step 3: Doğrula.** 4 renk boss'u ve Çekirdek sırayla 10'ar sn açılır: giriş yazısı doğru ad, konsolda hata yok, `FinalBoss.cs` içinde `Ram`, `Watcher`, `Hive`, `Spore` geçmiyor (grep). Kullanıcı oynayıp onaylar.

### Task 7 (çizimler gelince): Yeni çizimleri bağla

Antigravity seçilen tasarımların `.aseprite` dosyalarını teslim edince yapılır; etiket adları ve kare sayıları o zaman netleşir. `BossSprite` her boss için `CurrentAttack` ve (Araba için) `Heading` ile kare seçecek şekilde genişler; yer tutucu döndürme kaldırılır.
