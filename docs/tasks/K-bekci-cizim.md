# Görev K: Bekçi (Warden) çizimleri, asıl dosyalar

**Kime:** Gemini (Antigravity, çizim). Önce `AGENTS.md` ve `docs/ART_HANDOFF.md` oku.
**Taslak:** `docs/mockups/K/bekci_taslak.png`, betik `Tools/aseprite/task_k_mockup.py`. Kullanıcı ve Claude Code şu seçenekleri seçti:
Runner **A** (Zırhlı Hücumcu), Shooter **A** (Çift Raylı Taret), Exploder **A** (Basınçlı Kazan), Summoner **A** (Yayın Kulesi), Shielder **A** (Kale Duvarı), Prism **B** (Prizma Kulesi).
Delici (`GuardianDasher`) değişmez, referanstır.

## Taslağa göre düzeltilecek eksik (zorunlu)
- **Koyu kontur:** taslakta dış çizgi yok. Delici ve normal düşmanlar gibi her karede siluetin dışında 1 piksel `#14161F` kontur olsun (`common.outlined` bunu yapıyor). Oyun düşmanı renkle boyar; kontur olmazsa zemine karışır.
- **Biraz hacim:** düz dolgu yerine Delici gibi açık gri/koyu gri ile tek yönlü gölge (ışık sol üstten).

## Dosyalar (etiketler, kare sayıları, sıra, katman adları AYNEN kalır; kod bunlara bağlı)
| Dosya | Boyut | Etiketler (sırayla, kare sayısı) |
|---|---|---|
| GuardianRunner | 36x36 | walk(4) hit(1) death(6) walk_down(4) walk_up(4) hit_down(1) hit_up(1) lunge(2) lunge_down(2) lunge_up(2) |
| GuardianShooter | 36x36, katmanlar `Body`+`Gun` | idle(2) fire(1) hit(1) death(6) warn(2) |
| GuardianExploder | 36x36 | walk(4) swell(3) hit(1) death(6) walk_down(4) swell_down(3) walk_up(4) swell_up(3) hit_down(1) hit_up(1) |
| GuardianSummoner | 36x36 | idle(2) call(2) idle_down(2) call_down(2) idle_up(2) call_up(2) hit(1) death(6) hit_down(1) death_down(6) hit_up(1) death_up(6) |
| GuardianShielder | 48x48 | walk(4) walk_down(4) walk_up(4) hit(1) death(6) hit_down(1) death_down(6) hit_up(1) death_up(6) block(1) block_down(1) block_up(1) |
| GuardianPrism | 48x48 | spin(4) spin_down(4) spin_up(4) hit(1) death(6) hit_down(1) death_down(6) hit_up(1) death_up(6) warn(2) warn_down(2) warn_up(2) |

Katman adlarını şu anki dosyadan oku ve aynen kullan.

## Kare kuralları
- Yan görünüş sağa bakar (kod çevirir). `_down` öne (kameraya), `_up` arkaya bakar.
- `hit`: aynı poz, gövde geriye 1 piksel itilmiş, çekirdek elması koyu/boş. **Düz beyaz kutu ya da leke yasak.**
- Saldırı kareleri (`lunge`, `warn`, `fire`, `swell`, `call`, `block`): bir bakışta "şimdi saldıracak" desin; poz değişir, siluet korunur.
- `death` (6): karakterin kendi parçalarına ayrılması, son kare neredeyse boş (birkaç piksel). **Bütün tiplerde aynı şablon (iki kutu + noktalar) yasak**, her tip kendi parçalarından.
- Her karede her katmanda **en az 1 dolu piksel** olsun (boş cel Unity içe aktarıcısını bozuyor; Shooter'ın `Gun` katmanı ölüm karelerinde de dolu kalsın).
- Sadece 4 renk: `#14161F`, `#8A8FA8`, `#C9CCD9`, `#F2F2F2`. Yarı saydam piksel yok. Havada kopuk parça yok. Böcek/haşere yok.

## Yöntem ve sınırlar
- Betik: `Tools/aseprite/task_k_guardians.py`. **Sadece** yukarıdaki 6 `.aseprite` dosyasını yazar; başka hiçbir dosyayı yeniden üretmez (I paketinde bir betik 17 dosyayı bozdu).
- Dokunabileceğin yerler: o 6 dosya, `Tools/aseprite/task_k_guardians.py`, `docs/mockups/K/`. `.meta`, kod, sahne, prefab yok.
- Kontrol sayfası: `docs/mockups/K/bekci_kareler.png`, her dosyanın bütün kareleri etiket sırasıyla, 4 kat büyük, koyu zemin.
- Commit/push yok.

## Rapor (Türkçe)
Her dosya: boyut, katmanlar, etiketler ve kare sayıları; betiği çalıştıramadıysan söyle (Claude Code çalıştırır).
