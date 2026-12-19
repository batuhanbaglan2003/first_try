# Durum ve toparlanma (19 Aralık 2026)

Tek sayfada: nerede olduğumuz, ne yaptık, ne kaldı, hangi yapay zeka ne yapıyor, nasıl ilerleyeceğiz.
Ayrıntılar: `docs/PLAN.md` (aşamalar), `docs/GDD.md` (tasarım, sürüm 0.67), `docs/TEST_NOTLARI_2026-12-17.md` (38 madde).

---

## 1. Büyük resim: hangi aşamadayız

| # | Aşama | Durum |
|---|---|---|
| 0-3 | İskelet, fikir, prototip, tek bölüm | bitti |
| 4 | Çizim | büyük kısmı bitti (Antigravity çiziyor, ben bağlıyorum) |
| 5 | İçerik (renk ekonomisi, raund/dalga, oda standları, CRT) | bitti |
| 5b | Final boss ve arcade | kodlandı, onaylanmadı |
| **5c** | **İçerik genişletme (boss'lar, Bekçiler, haritalar, harita parçaları, denge)** | **şu an buradayız** |
| 5d | Oda ve hikâye | başlamadı |
| 6 | Ses | başlamadı |
| 7 | Cila ve arkadaş testi | başlamadı |
| 8 | Yayın (WebGL, itch.io) | başlamadı |

**Ana sorun:** 5c'nin 4 parçası hızla kodlandı, sonra 17 Aralık testinden 38 madde çıktı ve onlar da yapıldı.
Üst üste çok iş geldiği için "ne onaylandı, ne sadece kodlandı" karıştı. Bu belge o yüzden var.

---

## 2. Ne yaptık (son 4 gün)

**16 Aralık: 5c'nin 4 parçası kodlandı**
- Parça 1: Bekçi numaraları ve sıklığı, 4 yeni özel raund (elektrik kesintisi, tek renk, kuşatma, bomba yağmuru), gizli dalga kuralları (hızlı, elit, kalabalık), yeni boss ve Bekçi çizimleri bağlandı.
- Parça 2: Kalkanlı/Çağıran/Prizma Bekçileri, ara boss (eski 4 boss'un hafif hâli).
- Parça 3: Çukur kuralı ve 5 şekilli harita (Artı, Çerçeve, Halter, Köprüler, Göller).
- Parça 4: Harita parçaları (renk bariyeri, neon kapı, hız şeridi, kayan blok, elektrikli zemin).

**17 Aralık: test** (sen + bir arkadaş) → 38 madde, kararlar alındı, görev dosyaları yazıldı.

**17-18 Aralık: testten çıkan işler (GDD 0.67, commit `013d878`)**
- A paketi: dalga sonu can/kalkan dolmuyor, paketler azaldı, hız şeridi 5 kat, Renk Kalkancısı sınırlandı, tip istilası ve bomba yağmuru güçlendi, çukurlu düzende baskın hafifledi.
- Çukurlar mermiyi de durduruyor.
- B paketi: orb harcaması (güçlü silah daha çok orb yer), orb'lar raund arasında çekilmiyor ve 8 sn'de sönüyor.
- C paketi: Bekçi iki kademe (Bekçi + ŞAMPİYON), yeni baskın düzeni.

**18 Aralık: E çizim paketi (Antigravity, commit `365c149`)**: kalkanlar, kombo harfleri, harita parçası karoları, çukur kenarı, boss saldırı efektleri, silah ateş kareleri, boss can barı taslakları.

**18-19 Aralık: bu oturum (commit `4b33fce`)**
- E çizimleri oyuna bağlandı.
- Oyuncu kalkanı yarım görünüyordu: Unity eski kare sınırlarını kullanıyordu, düzeltildi.
- Kombo: çizilmiş harfler eski yazı boyunda; basamakla az büyür ve parlar; 5 öldürmeden önce çıkmaz.
- Şekilli haritalar genişletildi (Artı, Halter, Köprüler, Çerçeve); Halter'in bariyeri ağzı tamamen kapatmıyor.

---

## 3. Neyi yapmadık: test notlarından kalanlar

| Madde | Konu | Durum / not |
|---|---|---|
| 1, 2, 36 | Sarı boss (Yarışçı) çok basit | **Yapılmadı.** Fikir hazır: arena dar koridora dönüşür, boss koridor boyunca dash atar, oyuncu üst/alt şeride kaçar. |
| 1, 37 | Yeşil boss (Mantar) sıkıcı ve kolay | **Yapılmadı.** Sprite kesikliği E'de düzeltildi, oynanış duruyor. |
| 32 | Kırmızı boss (Dev) kolay | **Yapılmadı.** Daha sık saldırı ve sert öfke. |
| 35 | Mavi boss (Vezir) | Beğenildi; "sonra konuşulacak". Diğer boss'lar onun gibi olmalı. |
| 33, 34 | Karakter hareket ve özel saldırı sprite'ları | Kısmen: boss efektleri çizildi ve bağlandı; karakter başına saldırı/ölüm kareleri yok. |
| 38 | Boss can barı | Antigravity 3 taslak yaptı (`docs/mockups/E/boss_bar_opt*.png`). **Seçim yapılmadı.** |
| 8 | Her renge bir silah daha | Kararlı ama "acil değil, sonra". |
| 12 | Silahla sıkma zevki | Kısmen: ateş kareleri eklendi. Silah silah his ayarı yapılmadı. |
| 9a | Bekçilere ayrı çizim (normal düşmanın büyüğü) | Kademe kodu var, **ayrı çizim yok.** |
| A1-A6 | Arkadaş testi: Alev çok güçlü, Sniper zayıf, sadece kendi rengine hasar alan düşman güçlenmeli | B paketinde Alev ve Sniper ayarlandı; **A6 yapılmadı.** Yeniden denenmeli. |
| 27 | Oynadığın oturumu kayıttan incele | Yapılmadı. |
| 28-31 | Hikâye (öbür çocuğun evi, NPC'ler, sonlar) | 5d aşamasına ait, bilerek bekliyor. |

**Haritalarda açık kalan:** Göller ve harita parçalı düzenler genişletme sonrası denenmedi. Kaçacak yer olmayan başka düzen varsa listeye eklenmeli.

**PLAN.md'de işaretlenmemiş kutular:** 5c'nin dört parçası kodlandı ama hiçbiri senin onayınla `[x]` olmadı. Parça 5 (denge turu) de başlamadı.

---

## 4. Yapay zeka araçları: kim ne yapıyor, ne kadar kullanıyoruz

| Araç | Nereden | Ne için | Kota (19 Aralık sabahı) |
|---|---|---|---|
| **Claude Code** (bu sohbet) | Claude masaüstü uygulaması, Code sekmesi | Planlama, kod, Unity'yi sürmek (derleme, konsol, builder), çizimleri bağlama, commit | Pro plan: **haftalık %69 dolu**, 21 Aralık 15:00'te sıfırlanır. 5 saatlik pencere %4. |
| **Antigravity** | Kendi uygulaması + bu oturumdaki Antigravity bağlantısı | Bugüne kadar sadece çizim (Aseprite betikleri, taslaklar) | **Gemini haftalık %62 kaldı** (22 Aralık'ta yenilenir). **İçindeki Claude ve GPT modelleri: %100 kaldı, hiç kullanılmamış.** |
| DeepSeek / Copilot Education | Henüz kurulmadı | A görevi onlar için yazılmıştı, sonunda Claude yaptı | Kullanılmıyor |

**En önemli bulgu:** Antigravity'nin içinde Claude ve GPT modelleri var ve kotası hiç kullanılmamış.
Yani kod işleri de oraya verilebilir. Bu oturumda Antigravity'ye doğrudan iş gönderebildiğim bir bağlantı da var:
görevi ben yazıp gönderiyorum, Antigravity yapıyor, ben değişikliği okuyup Unity'de derliyorum.

---

## 5. Nasıl ilerlemeliyiz

### Çalışma düzeni (öneri)
1. **Claude = koordinatör ve son kontrol.** Görev dosyası yazar, gelen işi okur, Unity'de derler, bağlar, commit atar. Kendisi büyük kod yazmaz.
2. **Antigravity = iki iş: çizim (Gemini) ve kod (Claude/GPT modelleri).** Her iş `docs/tasks/` altında tek sayfalık görev dosyasıyla verilir. Kurallar `AGENTS.md`'de.
3. **Sen = test ve karar.** Taze kayıtla oynarsın, notları `docs/TEST_NOTLARI_<tarih>.md` dosyasına yazarsın (ya da bana söylersin, ben yazarım).
4. **Bir seferde bir paket.** Paket bitmeden yenisi açılmaz; her paket sonunda sen oynarsın, onaylarsın, commit.
5. **Oyun açıkken kod değişmez.** Unity oyun ortasında derleyip bozuyor; ben kontrol ediyorum, ama sen de "oynuyorum" dersen dokunmam.

### Sıradaki paketler (önerilen sıra)
| Paket | İçerik | Kim |
|---|---|---|
| **F: Harita ve denge kontrolü** | Genişletilen haritaları ve Göller'i oyna; kaçılamayan yer varsa not al. A6 (kendi rengine hasar alan düşman). Alev/Sniper yeniden bak. | Sen oynarsın, kod düzeltmesi Antigravity (kod) ya da Claude |
| **G: Boss'lar** | Sarı (koridor dash), yeşil (yeni saldırılar), kırmızı (sıklık ve öfke). Vezir örnek alınır. | Tasarımı benimle konuş → kod Antigravity (Claude/GPT) → ben derlerim |
| **H: Boss can barı** | 3 taslaktan birini seç → bağlanır | Sen seçersin, ben bağlarım |
| **I: Bekçi çizimleri ve saldırı kareleri** | 9a ve 33 | Antigravity (çizim) |
| 5c Parça 5 | Taze kayıtla baştan sona denge turu, sonra **özellik dondurma** | Sen + Claude |
| 5d | Oda ve hikâye: önce konuşup karar, sonra çizim, sonra kod | Hepsi |
| 6-8 | Ses, arkadaş testi, itch.io | Hepsi |

### Kural hatırlatma
- 5c'nin 4. parçasından sonra yeni özellik yok (PLAN'daki dondurma kuralı). Yeni fikirler GDD "Belki sonra"ya.
- Claude'un haftalık kotası sıkışık (%69). Büyük kod işleri Antigravity'ye; Claude'da kısa oturumlar.
