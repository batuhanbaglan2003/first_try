# Ev, oda ve hikâye (22 Aralık 2026)

> 1. bölüm senin anlattığın akış (GDD 1.1 ve 12.0'a işlendi). 2. ve 3. bölüm benim önerim, karar değil.

## 1. Akış (karar)
| | Sahne | Oyuncu ne yapar |
|---|---|---|
| 1 | Ev önü, akşamüstü. Kargo aracı paketi bırakır | Yürür, E ile paketi alır |
| 2 | Gerçek ev, sıcak ışık, sıradan kapılar | Paketi odasına taşır, E ile oyunu takar |
| 3 | Hazır animasyon (5 kare) | İzler ya da atlar |
| 4 | Evin kopyası: gece, TV açık, dört renkli kablo ve kapı | Uyanır, dolaşır |
| 5 | Dış kapı kilitli, dört boş yuva | Açmayı dener |
| 6 | Maskot gelir | Adım adım öğrenir |

Eski taslaklar (`mockups/5d/acilis_2`, `acilis_3`, `ev_*`) iptal: kapılar yan yanaydı, ev gibi durmuyordu. `acilis_1_ev_onu.png` 8. adımda yeniden ele alınacak.

## 1b. Kat planı (karar, 23 Aralık 2026)
```
┌───────────────┬─────────┬────────────┬──[DIŞ KAPI]─┐
│ ÇOCUĞUN ODASI │ BANYO   │ ANNE BABA  │ ANTRE       │
│ TV            │         │            │             │
├─────     ─────┴─[mavi]──┴─[kırmızı]──┘             │
│ KORİDOR                                            │
├────────────┬────                ────┬──────────────┤
│ ÇAMAŞIRLIK │         SALON          │ MUTFAK       │
│ yeşil kapı │                        │ sarı kapı    │
└────────────┴────────────────────────┴──────────────┘
```
- Gerçek evde diğer odaların kapısı kapalı. Kopya evde plan aynı, dört kapı renkli ve arenaya açılır; kablolar duvar diplerinden gider.
- Ev ekrandan büyük, kamera çocuğu izler. Girilmeyen oda karanlık, girince aydınlanır; ekran kararmaz.
- Çocuğun ev hali (karar, 23 Aralık 2026): turuncu **kapşonlu**, şort, çorap; silah ve atkı yok. Gerçek evde renkli (`PlayerHome.aseprite`), kopya evde beyaz (`PlayerHomeWhite.aseprite`); 41 kare: durma, yürüme, taşıma, uzanma, oturma. Çizim: `Tools/aseprite/task_5d/cocuk_ev_full.py`. Henüz sahneye bağlı değil.

## 1c. Çocuğun odası
- **Karar (23 Aralık 2026):** TV köşesi duvara dayalı; kasetler solda, TV ve konsol sağda. İki pencere. TV'nin önünde halı ve minderler. Gece kablolar halının altından geçip kapıya, oradan dış kapıya doğru gider.
- **Karar (23 Aralık 2026):** gece oyuncak sandığı silah seçimi, kitaplık gelişimler, çalışma masası kaydet ve çık olur; arcade salona taşınır. Çalışma masası ikinci pencerenin altında, kitaplık yatağın yanında.
- Taslaklar: `mockups/5d/oda_1_gercek.png`, `oda_2_gece.png` (`Tools/aseprite/task_5d/oda_taslak.py`)

**23 Aralık 2026: oda çizimi reddedildi** (`oda_1_gercek`, `oda_2_gece`: basit, karakterle aynı dilde değil). Yerleşim kararı geçerli. Yeni yol: önce eşyalar tek tek, düz zeminde, yanında çocukla gösterilir; onaysız sıradakine geçilmez. Zemin, duvar, ışık en son.
Eşya sırası: TV, TV köşesi (sehpa, konsol, kol, kasetler), yatak, kitaplık, masa, sandık, halı-minder-komodin, pencere-perde-poster-kapı, zemin ve duvar, yerleşim ve gece.
İlk iki TV (`tv_claude`, `tv_antigravity`) fazla şeker ve yeşil bulundu. **Tarz kararı:** eşyalar daha gerçek ve ayrıntılı; TV oyunun kendi CRT kenarlığına benzer. İkinci tur adayları: `mockups/5d/tv/tv2_1.png`, `tv2_2.png`, `tv2_3.png` (`Tools/aseprite/task_5d/esya/tv2.py`). Kullanıcı 1. adaya yakın durdu ama oran yanlıştı (gösterge çocuğun kafası kadar). **Oran kuralı:** eşyaların ayrıntıları çocuğun ölçüsüne göre küçük, eşyalar simetrik. Üçüncü tur: `tv3_boylar.png` (üç boy), `tv3_yakin.png` (`esya/tv3.py`). **Karar: orta boy** (48x36 yüz, `HomeTV.aseprite`).
TV köşesi **(onaylandı, 23 Aralık 2026)**: `mockups/5d/tv/kose_1.png`, `kose_2_esyalar.png` (`esya/kose.py`): TV ortada, solda kasetler, sağda konsol, önde kol; hikâyenin kaseti taslakta sarı, sonra koyu gri ve dört renk şeritli olmasına karar verildi.

**Kaset düzeni (karar, 23 Aralık 2026; ayrıntısı GDD 12.0):** renk odasının kapısı açılınca içinden o rengin kaseti alınır, konsola takılıp oynanır. Başta oyunun kendi kaseti takılıdır, kutusu boş durur. Bitirilen boss'ların kasetleri odada bir dolapta ya da rafta saklanır.

Kasetler, boş kutu, camlı dolap **(onaylandı, 23 Aralık 2026)**: `mockups/5d/tv/kaset_1..4` (`esya/kaset.py`).
Yatak **(karar, 23 Aralık 2026: C, gece mavisi yıldızlı yorgan)**: `mockups/5d/yatak/` (`esya/yatak.py`): A ekose, B şerit, C yıldızlı.
Kitaplık **(onaylandı, 23 Aralık 2026)**: `mockups/5d/kitaplik/` (`esya/kitaplik.py`): boş, dolu ve gece hâli; gece dört renkli kitap parlar, gelişimler buradan alınır.
Masa **(onaylandı, 23 Aralık 2026)**: ilk hâli basit bulundu, yeniden çizildi: `mockups/5d/masa/masa_3_yeni.png`, `masa_4_parcalar.png` (`esya/masa2.py`). Gözlü üst raf, altı çekmece, sümende açık defter, kemerli sandalye, okul çantası; üstünde duvarda camlı dolap. Gece lamba yanar, defterin yerinde kaydetme disketi durur. Sandalyedeki atkı çocuğun arenada taktığı atkıdır (öneri). İkinci pencere TV ile masa arasına gelir.
Oyuncak sandığı (tasarımı duruyor, **yandan yeniden çizilecek**; aşağıdaki kurala bak): `mockups/5d/sandik/sandik_1.png` (`esya/sandik.py`): solmuş mavi boyalı tahta, pirinç kuşaklar. Gündüz kapalı ya da oyuncaklı; gece kapağın içinde oyunun gerçek silahları asılı, içinden ışık yükselir. Yerde tahta kamyon ve harfli küpler.
**Perspektif kuralı (23 Aralık 2026, kullanıcı fark etti):** eşyanın görünen yüzünü dayandığı duvar belirler. Arka duvar: önden. Sol ve sağ duvar: yandan, yüzü odanın ortasına. Ön taraf: arkadan ya da üstten. Bütün üst yüzler aynı açıda.
Yerleşim, ikinci tur (onay bekliyor): `mockups/5d/yerlesim/oda2_kutular.png`, `oda2_hazir_esyalar.png` (`esya/yerlesim2.py`). Yatak, sandık, kitaplık ve kapının yeri kabul edildi. Kullanıcı notlarıyla değişenler: oda 384x220'den 324x190'a indi; masa 74'ten 54'e küçüldü ve üst rafı kalktı (`esya/masa3.py`, önceki masanın yerine geçer); bitmiş kaset dolabı masadan TV'nin üstüne taşındı; minderler TV'nin dibine geldi; pencereler TV'ye göre simetrik ve masadan ayrıldı.
**Çocuğun odası, son hâl (girintili oda seçildi, 23 Aralık 2026):** `mockups/5d/oda/oda_son_gunduz.png`, `oda_son_aksam.png` (`esya/oda_son.py`). Girintide TV ve iki pencere, iki kanatta ampul dizisi, kesik alt köşeler, açık TV'de oyunun arenası. Sıradaki: parçalara ayırıp Unity'ye almak.
**Oda, ikinci son hâl (onaylandı, 23 Aralık 2026):** `oda_son2_gunduz.png`, `oda_son2_aksam.png` (`esya/oda_son2.py`); üsttekinin yerine geçer. Kural: **her eşyanın orada olma sebebi olur**, boşluk doldurmak için eşya konmaz. Halının ucu sehpanın altında; komodinin çekmecesi odaya açılır; sandık açık, oyuncağı ve önündeki küp kalesi oradan çıkmış; çanta masaya yaslı; kitap yığını ve dergi kalktı. Çocuğun oturuşu yeniden çizildi (`SIT`); onaylanınca PlayerHome `sit` kareleri de bununla değişecek.
**Unity denemesi (23 Aralık 2026):** `Assets/Scenes/Home.unity`, menü "Dört Tüp > Ev denemesini kur" (`BuilderHome.cs`, `Scripts/Home/`). Eşyalar tek resim değil, `esya/parcala.py` her birini ayrı katman yapar (`HomeRoom.aseprite`); ışık Unity ışığıdır, aynı çizim gündüz, akşam ve gece kullanılır. Kullanıcı beğendi.
**Öbür boyutun odası (adı bu; "gece odası" denmez. 23 Aralık 2026):** `Assets/Scenes/HomeNight.unity`, aynı menüyle kurulur; değişen parçalar `HomeNight.aseprite` (`esya/gece.py`). Pencerede yıldızlı boşluk, dört renkli kablo halının altından kapıya, ampuller dört renk, kitaplıktaki fotoğrafta çocuklardan biri yok, beyaz çocuk. Sandık silahlar, kitaplık gelişimler, masadaki disket kaydet ve çık, minder arenaya giriş. Öbür boyutun odasından girilen turdan yine oraya dönülür; eski Hub salon bitene kadar durur.
**Oyuna giriş akışı (kullanıcının fikri, onaylandı, 23 Aralık 2026):** çocuk mindere oturur, önündeki kolu alır, kamera TV'ye yaklaşır, ekranda kaset (mod) seçilir. Taslak: `mockups/5d/oda/akis_otur_kolu_al_yaklas.png`. Bulunmamış kasetler kilitli görünür (öneri).
Elenen adaylar, `mockups/5d/oda/` (`esya/odalar.py`), her birinin gündüzü ve akşamı var: `oda1_girintili` (TV girintide, iki pencere), `oda2_cati` (çatı katı, mürdüm duvar, ampuller), `oda3_yesil` (yeşil 90'lar, yatak önden). Önceki tek oda `oda_yeni_*` (`esya/oda.py`).
**Oda çizim kuralları (internet taraması, 23 Aralık 2026):** (1) oda düz dikdörtgen olmaz, girintisi ve kalın duvarı olur; (2) her odada tek baskın renk ve tek vurgu; (3) gölge siyaha değil mora, ışık sarıya kayar; (4) ışığın kaynağı bellidir: pencere, lamba, TV; (5) kenar çizgisi eşyanın kendi koyu tonu, her eşyanın altında gölge; (6) eşyalar birbirine yakın, arada sakin boş alan. Kaynaklar: slynyrd.com Pixelblog 35 ve 6, gamedeveloper.com Eastward söyleşisi, rpgfan.com Eastward görüntüleri, penzilla.itch.io.

**Kullanıcı eleştirileri (23 Aralık 2026):** yandan yürüyüş yeniden çizildi (`esya/yuru.py`, `HomeWalk*.aseprite`); kablolar boru gibiydi, gevşek ve dolanık oldu, üstlerinden sinyal akar (`HomeCables.aseprite`); kol minderin üstünden halıya indi, kablosu konsola bağlı; TV'nin yanındaki dosya kulesi ve renkli kutu kalktı, yerine oyunun geldiği açık kargo kutusu kondu. Çocuk hızlandı, öbür boyutta atılabilir.
**Diğer odalar (taslaklar onaylandı, 23 Aralık 2026; Unity'de kuruldu, kullanıcının denemesi bekleniyor):** `ev_odalar.py katman <klasör>` her odayı eşya eşya katmanlara ayırır (`Ev*.aseprite`), kurucu `BuilderHouse.cs`, geçişler `HomeHouse.cs`. Kasetler şimdilik yalnız görünür; alınıp TV'ye takılması 4. adım. Çizimler: `mockups/5d/ev/` (`esya/ev_odalar.py`): `koridor_antre`, `salon`, `mutfak_sari`, `banyo_mavi`, `anne_baba_kirmizi`, `camasirlik_yesil`. Her renk odasında kablo kapıdan girip o rengin kasetine gider: masanın üstünde, küvette yüzerken, yatakta, çamaşır makinesinin içinde. Renkli kapının yanındaki tüp verilen orb'la dolar. Aile fotoğraflarının bazılarında biri eksik.

**İkinci tur (onaylandı ve oyuna kondu, 23 Aralık 2026; kullanıcının denemesi bekleniyor):** `mockups/5d/ev2/`, çizen `esya/ev_yeni.py`, eşyalar `esya/ev_esya.py`.
- Kullanıcının istekleri: dört renkli kapı aynı duvarda olmaz; kapılar kapalı durur, itilerek açılır; alttaki tüpler kötü duruyor; eşyalar çocuğun odası kadar ayrıntılı olur; mavi kaset sudan çıkar; yeşil kaset sağdaki makinenin içinden alınır; kaset alınınca kablosu kalkar; her odada çevreyle etkileşim artar; kablolar daha az dolanır ve konsolun arkasından çıkar; kol minderden uzak, kablosu kesintisiz.
- Kademeli koridor, her kapı kendi duvarında ve önden görünür. Tüp yok, kapı orb verildikçe alttan yukarı kendi rengiyle dolar.
- Kaset yerleri (E: aç, E: al; uzaklaşınca eşya kapanır): mavi aynalı dolapta, yeşil sağdaki makinede, sarı masadaki kapağın altında, kırmızı yorganın altında.
- Küçük etkileşimler (E, ödülsüz, hepsi kare kare; 23 Aralık'ta zenginleştirildi, kullanıcının denemesi bekleniyor):
  - Çocuğun odası: kurmalı kamyon. Koridor: telefon (çalar, ahize kalkar, cızırtı gelir), montlar, iki saksı, fotoğraftaki silik iz.
  - Salon: ayaklı lamba, saat (akrep ve yelkovan döner, vurur), yastık, dergi, silik iz.
  - Mutfak: buzdolabı, tost makinesi, çaydanlık, musluk, yarış pisti.
  - Banyo: perde, ördek, satranç, çamaşır sepeti, sifon. Anne babanın odası: iki lamba, gardırop, top, silik iz.
  - Çamaşırlık: çamaşır makinesi, mikroskop, ütü, çamaşır ipi.
  - Kareler `esya/ev_oyun.py`'den çıkar (`Ev*Oyun`, `HomeOyun`, `EvBits`); sıraları ve hızları `BuilderHouse.cs` içindeki `AddToy` satırlarında.
- Unity: katmanları `esya/ev_katman.py` yazar (`Ev*`, `EvKapi`, `Ev*Kablo`, `Ev*Oyun`), kurucu `BuilderHouse.cs`. Kod: `HomeDoor` (kapının dolması ve açılması), `HomeCassette` (saklı kaset), `HomeCable` (kablo geri çekilir, ışık söner), `HomeToy` (küçük etkileşim). Bulunan kaset kayda yazılır ve TV'de kilitsiz görünür; seçilince görevi başlar. `HomeReturn`: boss'tan sonra kasetin dolaba girmesi ve süzülen parça (Editor'da J tuşu sahneyi kayda dokunmadan oynatır); `HomeExit`: parçanın mühre takılması. Çizimleri `esya/donus.py oyun` yazar (`HomeDonus`, `HomeParca`). `HomeReplay`: bitmiş kasetin kanal ekranı, çizimleri `esya/tekrar.py oyun` yazar (`HomeTekrar`). Etkileşim sesleri geçici.

Sıra (23 Aralık 2026'da yenilendi): 1 öbür boyutun odası görünüş (yapıldı), 2 işlevleri (yapıldı, deneme bekliyor), 3 koridor ve antre (kuruldu, deneme bekliyor), 4 renk kasetleri (bulup alma kuruldu) ve görevleri (görevin kendisi kuruldu, deneme bekliyor; kasetin dolaba girmesi ve parçanın takılması kuruldu, deneme bekliyor; bitmiş kaseti yeniden oynama da kuruldu, deneme bekliyor), 5 salon (kuruldu; eski Hub'ın kalkması kaldı), 6 maskot ve öğretici, 7 açılış (ev önü, kargo, animasyon). Kat planı, çocuğun ev hali ve gerçek oda bitti.

## 2. Maskotla öğretici (öneri)
Her adımda maskot tek cümle söyler, oyuncu yapınca sıradaki gelir.

| Adım | Maskot | Oyuncu |
|---|---|---|
| 1 | "O kapı öyle açılmaz. Dört parça lazım." | Dış kapıyı dener |
| 2 | "Kablolar TV'den geliyor. Gel, bak." | TV'ye gider, girer |
| 3 | "Ateş et. Sıkışırsan atıl." | Kısa, boş arenada birkaç düşman |
| 4 | "Kırmızıya kırmızı. Renk rengi kırar." | Doğru renkle vurur |
| 5 | "Orb'ları topla, bize onlar lazım." | Orb toplar, eve döner |
| 6 | "Kabloya ver, kapı uyansın." | Orb yükler, kablo biraz yanar |
| 7 | "Gerisi sende." | Serbest |

## 3. Küçük fikirler (öneri)
- Maskot, kargodan çıkan sarı kasetin kendisidir. Virüs onu ele geçirememiştir, çünkü konsola en son o girdi.
- Son sahne ilk sahneye bağlanır: çocuk dış kapıdan çıkar ve yine evin önündedir, akşamüstü.
- Çocuk gerçek evde renkli, konsolun içinde beyaz görünür. Fark hemen anlaşılır.

## Rafa kalkanlar
Öbür çocuğun evi (17 Aralık notları 28-31) ve dört aile üyesi önerisi bu akışta yok. Öbür çocuk istenirse sonra gizli bir ayrıntı olarak dönebilir.

## Açık sorular
1. ~~Renk görevinde boss'tan önce kaç dalga?~~ Karar: 3 (GDD 12.0).
2. Son boss yalnız Çekirdek mi? Önerim evet; akış sade kalır.
