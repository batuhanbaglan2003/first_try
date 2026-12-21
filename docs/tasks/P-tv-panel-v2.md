# Görev P: TV'li modda alt panel, ikinci tur (önce taslak)

**Kime:** Gemini (Antigravity, çizim). Önce `AGENTS.md`, `docs/ART_HANDOFF.md` oku. Önceki tur: `docs/tasks/N-tv-panel-arayuz.md`, taslak `docs/mockups/N/tv_panel.png` (Arena A seçilmişti).
**Neden (kullanıcı, 21 Aralık):** Arena A koda geçti ama kalitesiz duruyor:
- **Sol bölme (can + atılma) "çok kötü":** solda küçük kalp, yanında 10 düz beyaz kutu, sağda "150" sayısı, altında ">>" ve 8 düz beyaz çizgi. Basit ve ucuz duruyor; TV'nin kendi göstergesi gibi hissettirmiyor.
- **Sağ bölme (silah yuvaları) "idare eder, düzenlenmeli":** 5 yuva yan yana, sol üstte tuş numarası, ortada ikon, altta mermi sayısı. Arcade'de mermi sınırsız; sayı yazmamalı.
- Kullanıcı: "daha düzgün, adam akıllı, kaliteli bir tasarım"; "bunun bir televizyon olduğunu hissetmeliyim".

## Panel ölçüsü (değişmez)
Ekran 640x360. Panel `Assets/Resources/CrtBezelB1.png`'deki alt koyu yuva: x 0.03–0.97, y 0.02–0.15 (sol-alttan) = **602x47 px**. Hiçbir şey yuvadan taşmasın.
Ortadaki renk sayacı bölmesi kalktı (kullanıcı kararı); panelde yalnızca iki bölme: **sol can+atılma**, **sağ silah yuvaları**. Oran serbest (ör. 40/60).

## İş: taslak sayfası
`docs/mockups/P/tv_panel_v2.png`: 3 görünüm alt alta, her biri 640x360 tam ekran, 1x piksel sanat, üstünde başlık (A, B, C):
- Zemin: `CrtBezelB1.png` (saydam ekran ağzına `docs/mockups/CRT/oyun_karesi.png`).
- Her seçenek **sol bölme için ayrı bir fikir** ve sağ bölme için düzeltilmiş yuvalar. Fikir örnekleri (sen geliştir, kopyalama zorunlu değil):
  - eski TV'lerin **analog ibreli VU/sinyal göstergesi** gibi can (ibre + kadran), atılma küçük LED sırası;
  - **yeşil fosfor segment ekran** (7-segment "150" + dolum çubuğu), çerçeveli gömülü cam;
  - **"SİNYAL" çubukları** (anten çekim gücü gibi kademeli çubuklar = can), atılma "REC" lambası gibi yanıp sönen nokta;
- Can 150 üzerinden (sayı gösterilebilir), atılma dolum göstergesi (dolu/dolmakta). Kalp ikonu şart değil.
- Silah yuvaları: 5 yuva, seçili belirgin (yanan çerçeve ya da LED), küçük tuş numarası; mermi sayısı yalnızca normal turda (bir seçenekte sayılı, birinde sayısız göster). Yuvalar TV düğmesi/kanal tuşu gibi hissettirebilir.
- Renkler: kırmızı #FF4D5E, mavi #4DA6FF, sarı #FFD84D, yeşil #5CE07A; beyaz #F2F2F2, gri #8A8FA8, koyu #14161F; kasa grileri `CrtBezelB1.png`'den. Yazı çok az (sayılar ve 2-3 harflik etiketler hariç).
- Böcek/örümcek teması yasak.

## Sınırlar
- Betik: `Tools/aseprite/task_p_panel_mockup.py` (`task_n_panel_mockup.py`'den yararlanabilirsin; PNG okuma/yazma oradaki gibi).
- Sadece taslak; kod, sahne, `.aseprite`, `.meta` yok. Başka dosyaya dokunma. Commit yok. Kabuk komutu çalıştıramıyorsan betiği çalışır yaz; Claude Code çalıştırır.

## Rapor (Türkçe)
Her seçenek bir-iki cümle.

## Durum ve devir (21 Aralık gece, Claude Opus 5.5 → sonraki model)
Kullanıcı seçimi: sol A (ibreli can), sağ B (kanal tuşları, seçili ışık beyaz). Koda geçti (`TvPanelHud.cs`), kullanıcı "TV ekranını gayet beğendim" dedi.
**Açık işler:**
1. **Yapıldı (derlendi):** yeşil piksel (TV'siz modda LED kapanmıyordu); seçili silah kutusu silahın rengine bürünür (kullanıcı isteği; burada oyun rengi serbest); ikonlar yuvanın ortasında; yuvanın sağ üstündeki anlamsız nokta kalktı; can sayısının yanındaki "/150" kalktı, sayı kutunun ortasında.
2. **TV'siz modda üst kısım "bozuk":** şu an `bareUiRect = SideInset(0..1)` → üst şerit (`Ui.TopStrip`, 30 birim) ekranın en tepesinde düz bir bant; bombenin üst kavisi görünmüyor. Kullanıcı her denemede başka bir şeye itiraz etti; tahmin etme, **önce TV'siz mod için 2-3 seçenekli taslak göster** (ör. şerit kavisin içinde ve köşeleri yuvarlak / şeritsiz, yazılar doğrudan görüntü üstünde / şerit kavisle aynı eğride). TV'li modu bozma (orada şerit ağzın tepesinde, kullanıcı itiraz etmedi).
3. **Can ve atılma göstergesi anlaşılmıyor (TV'li panel).** Claude önerisi: TV'siz moddaki tanıdık simgeleri panele taşı: can için küçük TV-yüz simgesi + büyük sayı + yatay dolum çubuğu (ibreli kadran süs olarak küçülür ya da kalkar); atılma halkasının ortasına güç simgesi yerine TV'siz moddaki koşan adam simgesi, "DASH" yazısı, dolunca simge yanar. Önce taslak.
Kural hatırlatma: bir yeri düzeltirken öbür modu bozma; her değişiklikte iki modu da düşün (kullanıcının en büyük şikâyeti bu).

## Durum (21 Aralık gece, Claude Opus 5.6): 2. ve 3. açık iş kodlandı, kullanıcı denemesi bekliyor
Taslak: `docs/mockups/Q/` (üretici `node Tools/aseprite/task_q/build.js`). Kullanıcı seçimi: üst **B**, panel **3**.
- **TV'siz mod üstü (B):** şerit yok; can, dalga, renk sayaçları/ARCADE, boss barı ve odadaki cüzdan ayrı küçük kutularda. Yerleşim farkı tek yerde: `TubeLayout.cs` (TV'li modda parçalar eski yerinde, şerit aynen durur).
- **Düz siyah bantların sebebi:** oyun görüntüsü 16:9 (PixelPerfectCamera), ekran 16:10 olunca üstte ve altta bant kalıyor; kavis ve arayüz bütün ekrana göre hesaplanıyordu. `CrtEffect.Picture` ile TV'siz modda gerçek görüntü alanına bağlandı.
- **TV paneli (3):** ibreli kadran ve güç düğmesi kalktı; `TvPanelHud` ArenaHud'daki can barının iki kat büyük, atılma dairesinin aynı boy canlı kopyasını gösterir (kalkan, karlanma, göz kırpma dahil). Can sayısı yok.
