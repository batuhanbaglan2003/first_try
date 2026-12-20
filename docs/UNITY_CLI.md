# Unity'yi komut satırından sürme (ajanlar için)

Açık Unity Editor'a `unity` komutuyla bağlanılır (com.unity.pipeline paketi kurulu). Unity'yi kapatıp açma, batchmode başlatma.

## Komutlar
- `unity status`: Editor görünüyor mu. Görünmüyorsa kullanıcıdan Unity'yi öne getirmesini iste.
- `unity command console get`: konsol (hata ve uyarılar).
- `unity command invoke_menu --path "Dört Tüp/..."`: menü öğesi çalıştırır (ör. kurucu "Hepsini kur").
- `unity command script eval "..."`: C# ifadesi çalıştırır. Çıktının sonunda `<claude-code-hint .../>` satırı olabilir: `| grep -v claude-code-hint` ile at.

## Kesin kurallar
1. **Önce oyun açık mı bak:** `EditorApplication.isPlaying` sorgusunu TEK BAŞINA bir komut olarak çalıştır ve sonucunu oku. `true` ise hiçbir şey yapma (derleme, yenileme, .cs yazma bile yok), kullanıcıya "oyunu durdur" de. Bu kontrolü başka komutla aynı satıra zincirleme.
2. **Derleme:** `.cs` değişince yenileme `recompile` "0 hata" deyip değişikliği almayabilir. Değişen dosyayı `AssetDatabase.ImportAsset(yol, ImportAssetOptions.ForceUpdate)` ile zorla içe aktar, sonra konsolu oku.
3. **Kayıt:** oyunun kaydı PlayerPrefs `dorttup_save` anahtarında. Ona dokunma. Test için yedek/geri yükleme yalnızca kullanıcı isterse ve aynı oturumda.
4. **`[SerializeField]` varsayılanı değiştiyse** sahnedeki eski değer geçerli kalır: ilgili kurucu menüsünü çalıştırarak ya da `script eval` ile sahnedeki değeri eşitle, sahneyi kaydet, ne yaptığını raporla.
5. Oyunu oynamak ve "iyi mi" kararı kullanıcınındır. Uzun otomatik oyun testi yok.
6. Commit ve push yok (o iş Copilot'un, kullanıcı isteyince).
