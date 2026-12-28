# Dalga 137 · ilk gün bulguları

İlk not deneme belleğinde yazılabiliyor, ancak kalıcı kayıt için klasörün yolunu bilmek gerekiyor.
Masaüstündeki Kapat seçeneği oturumu bitiriyor ve bilgisayar çalışmayı sürdürüyor.
Aşağıda yedi masaüstü eksiğinin bugünkü yolları ve seçili koşumu durduran eski tanı uyuşmazlığı var.

## C · Kurulu x86_64 masaüstü

| No | Eksik ve kanıt | Bugünkü yol | Küçük değişiklik |
|---|---|---|---|
| C137-001 | Kaydederken klasör seçilemiyor. Düzenle tek satırda “Kaydet:” gösterdi. `belge_girdi_uygula` girilen metni çalışma diziniyle birleştiriyor. | Önce Dosyalar'da F4 ile klasör oluştur. Ctrl+S sonrası tam yolu yaz. | Kayıt alanının yanına mevcut Dosyalar görünümünden klasör seçen bir düğme koy. |
| C137-002 | Elle tarih ve saat girişi yok. Ayarlar'da +03:00 girişi “UTC farkı (dk): 180” oldu. `masa_ayar_tus` ve Saat uygulamasında takvim tarihini değiştiren işlem yok. | Saat dilimini düzelt. Gerçek saat yanlışsa yönetici kabukta `saat esitle` ile ağdan eşitlemeyi deneyebilir. | Tarih ve saat satırına yalnız yöneticinin onaylayabildiği bir ayar alanı ekle. |
| C137-003 | `MENU_KAPAT` masaüstünden çıkar. Kapat sonrası kabukta dosyayı okudum. Güç menüsünün `guc_sirasi` listesinde sistem bilgisi, yeniden başlatma ve destekleniyorsa uyku var. | Dosyaları kaydet. Güç düğmesine kısa basıp onayla veya oturumdan çıkıp yönetici olarak `kapat` yaz. | Eski öğeyi “Masaüstünden çık” olarak adlandır. Güç menüsüne mevcut kayıtsız belge onayını kullanan “Bilgisayarı kapat” ekle. |
| C137-004 | Dosyalar'da not.txt seçip Ctrl+C, boş klasörde Ctrl+V yaptım. FAT dizini boş kaldı. Aynı dosyanın F5 kopyası “not” içerdi. `pano_resim.fd` dalı yalnız ekran görüntüsünü yapıştırıyor. | F5 ve hedef yol. Metin için Düzenle'de Ctrl+C ve Ctrl+V çalışır. | Dosya yolunu panoda ayrı türde tut. Yapıştırırken F5'in çakışma denetimini kullan. |
| C137-005 | Görev yöneticisinde “Süreç seçin, Delete ile sonlandırın” görüldü. `masa_izleme_ciz_yazi` sayaç ve süreç gösteriyor. Yanıt süresi ölçümü ve donma etiketi yok. Gerçek bir kilitlenme oluşturulmadı. | Alt+Tab ile diğer pencereleri dene. Yalnız tanıdığın işi seçip Delete ve Enter kullan. Masaüstünün kendisi listeden durdurulamıyor. | Pencere olayına son yanıt süresini göster. Yalnız CPU kullanımına bakarak dondu kararı verme. |
| C137-006 | Giriş panelinde unutulan parola için sıfırlama yok. `parola` eski parolayı istiyor. | Düzeni kontrol et, yöneticiye başvur. Tek yönetici için doğrulanmış bir kurtarma akışı yok. | Girişte klavye ve büyük harf durumunu göster, kurtarma desteğine yönlendir. |
| C137-007 | Ağ sayfasında adres ve geçit ayarı var, kablosuz ağ seçimi yok. | Kablolu bağlantı kullan. | Desteklenen bağlantı türünü ağ sayfasında belirt. |

## A · Aynı tuşun farklı yerlerdeki etkisi

- Aynı adla ikinci `yaz` komutu kurulu FAT32 üzerinde `HATA var`, /ram üzerinde
  `HATA hedef zaten var` verdi. İkisinde de `cat` ilk metni döndürdü.
  `drivers/fs/ram.kem` ve ortak dosya sistemi yolu bunu ayrı ayrı ele alıyor.
- Super+L ve Ctrl+Alt+L ile aynı hesap kilitlendi ve parolayla geri açıldı.
  Parolasız denemede “Kilit için parola gerekli” bildirimi göründü.
- Kurulu Dosyalar'da F7 çöp kutusunu açtı. Kabuktaki tam ekran
  `dosyalar.elf` F7 ile dizin oluşturdu. `--pencere` dalında F5–F7 yok.
  Yardım metnindeki kip ayrımını teknik başvuruda açıkladım.
- Ctrl+Boşluk düşük düzeyde US ile Türkçe Q arasında geçiş yaptı.
  Ctrl+Alt+Boşluk masaüstünde US, TR-F ve TR-Q etiketlerini sırayla gösterdi.
- Kullanıcı programları ve masaüstü kodu değiştirilmedi.
  Deneyler fiziksel USB, kablolu internet veya gerçek güç donanımı için kanıt sağlamaz.

## C137-008 · Dalga 98 ve L013 tanı metni

`make -j1 -f tests/drivers/Makefile.drivers calistir_girdi98` içinde
`nul sonda` karşılaştırması başarısız. Küçük örnek için depo kökünde çalıştır.

```sh
printf 'işlev f() { }\n\000 @' | build/kemgu --check -
```

Çıkış 1, L013, satır 2 ve sütun 1 doğru. Tanının sonu “NUL veya geçersiz UTF-8”.
Test “NUL bayti” alt dizisini arıyor. İki metin `275a7aa0` tabanında da
farklı. Kaynaklar `selfhost/codegen.kem` satır 1013 ve
`tests/girdi98/kapi.py` satır 90. İkisi de bu dalganın kapsamı dışında kaldı.

Tanı ve test sorumluları aynı iletiyi esas almalı. Kod, konum ve çıkış
kontrolleri korunmalı. Burada bir yanlış kabul veya konum hatası ölçülmedi.
