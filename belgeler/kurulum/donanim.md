# Gerçek bilgisayarda deneme

Önce [sanal açılışı](qemu.md) tamamla. Buradaki adımlar x86_64 UEFI
içindir. Donanım uyumluluğunu [model tablosundan](../G6_Mini_Donanim.md)
kontrol et. Bu tarifte iç diske kurulum yapılmaz. Mevcut açılış
ayarlarını kaydet ve geri dönüş için çalışan bir ortam hazır tut.

## USB bellek

Yalnız fiziksel denemeye hazırlanıyorsan depo kökünde normal kullanıcı
olarak şu komutu çalıştır. Sanal kurulum provası bu bloğu atlar.

<!-- fiziksel usb -->
```bash
make -f tests/drivers/Makefile.drivers m900-tiny.img
```

1. Çıktının `build/m900-tiny.img` olduğunu doğrula.
2. Yedeklenmiş boş USB belleği tak. Diskler uygulamasında çıkarıp
   yeniden takarak aygıtı belirle. Modeli, seri numarasını ve kapasiteyi
   ikinci kez karşılaştır. Bölümlerini ayır.

> [!WARNING]
> **Seçilen diskin tüm içeriği silinir.** Aygıtı kesin olarak
> tanıyamıyorsan dur. Diskler uygulamasında yalnız bu USB belleği seç.
> “Disk Kalıbını Geri Yükle” işlemi için yukarıdaki imajı göster.
> Hedefi son kez denetle ve yalnız boş belleğe yaz. İşlem bitmeden çıkarma.

3. Belleği güvenle çıkar. Deneme bilgisayarına tak. Tek seferlik
   açılış menüsünden UEFI USB girdisini seç. HP EliteDesk 800 G6'da
   başlangıçta Esc, ardından F9 kullanılır. Ekran ve klavyeyi dene.
   Sistem kapanınca belleği çıkar. [Modele özel adımları](../G6_Mini_Ilk_Acilis.md#usb-ile-deneme)
   incelemeden kalıcı ayar değiştirme.

## Kablolu ağdan açılış

1. Çalışan USB belleği yedekte tut. Yalnız yetkili, yalıtılmış bir test
   ağında çalış. Deneme bilgisayarını ve açılış sunucusunu ayrı bir
   bağlantıya al. Paylaşılan ağda DHCP sunucusu başlatma.
2. [Ağdan açılış hazırlığını](../G6_Ag_Acilis.md#hazırlık) izle.
   Sunucunun kendi adresi ve yayın anahtarıyla oluşturulan aynı sürümün
   `KEMGU.EFI` ve `KEMGU.KGU` dosyalarını salt okunur TFTP köküne koy.
   Özel anahtarı bu dizinin dışında tut. DHCP'de açılış sunucusunu ve
   ilk dosya olarak `KEMGU.EFI` adını seç.
3. UEFI menüsünde kablolu IPv4 PXE'yi seç. İmza doğrulandıktan sonra
   kabuğu bekle. İmza veya paket hatasında denemeyi durdur. Dosya çiftini
   ve yayın anahtarını denetle. USB ile geri dön. Geçici ağ hizmetlerini
   kapat ve önceki açılış sırasını geri yükle.

Bu iki yol fiziksel makinede ayrıca doğrulanmalıdır.
