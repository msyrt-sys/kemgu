# Lenovo ThinkCentre M900 Tiny ilk açılış

Bu kılavuz makine tipi **10FL** için hazırlanmıştır. KEMGU USB bellekten açılır. Windows'un bulunduğu M.2 SATA SSD açılış ortamı olarak kullanılmaz.

## USB imajı

```sh
make -f tests/drivers/Makefile.drivers m900-tiny.img
lsblk -o PATH,TYPE,TRAN,SIZE,MODEL,MOUNTPOINTS
```

`build/m900-tiny.img`, EFI Sistem Bölümü (ESP), KEMGU sistem bölümü ve tanı dosyalarını aktarmak için `KEMGU_TANI` adlı üçüncü bir FAT32 bölüm içerir. İmaj oluşturma hedefi yalnız `build/` altında dosya yazar.

Aşağıdaki örnek yalnız fiziksel kurulum içindir. USB belleği takmadan önce ve taktıktan sonra `lsblk` çıktısını karşılaştırın. Yeni aygıtın `TYPE=disk`, `TRAN=usb` ve beklenen model ile kapasitede olduğunu doğrulayın. Bağlı bölümlerini ayırın. `/dev/sdX` yerine doğruladığınız **USB diskinin tamamını** yazın. Komut hedefteki mevcut bölümleri siler.

```sh
dd if=build/m900-tiny.img of=/dev/sdX bs=4M conv=fsync status=progress
```

## BIOS

1. Açılışta **F1** ile BIOS Setup'ı açın. Secure Boot'u kapatın, USB önyüklemeyi açın ve CSM'yi kapatarak UEFI açılışı seçin.
2. Ekranı DisplayPort veya VGA üzerinden, klavye ve fareyi USB üzerinden bağlayın. USB belleği takın.
3. **F12** menüsünden USB belleğin UEFI girdisini seçin. İç SSD'yi önyükleme sırasında seçmeyin.
4. KEMGU açılış ekranından sonra masaüstünü veya `>` kabuk istemini bekleyin. Kabukta `donanim rapor`, SMBIOS bilgileri ve PCI sürücülerinin bağlanma durumlarıyla birlikte `MAKINE Lenovo ThinkCentre M900 Tiny (10FL)` satırını gösterir.

## Tanıyı başka bilgisayarda okuma

Bilgisayarı kapatın ve USB belleği öteki bilgisayara takın. `lsblk -o PATH,TYPE,PARTTYPE,LABEL,MOUNTPOINTS` ile ESP'yi ve `KEMGU_TANI` bölümünü bulun. ESP altındaki `EFI/KEMGU` dizini kalıcı açılış ve panik dosyalarının hedefidir. Kabuk `donanim rapor` ile donanım raporunu gösterir. `donanim kaydet` ile raporu USB'deki yazılabilir veri bölümüne alabilirsiniz.

Görüntü yoksa DisplayPort girişini ve kabloyu denetleyin. F12 menüsünde USB girişi yoksa USB önyükleme ve UEFI ayarlarını kontrol edin. Açılışta disk görünmüyorsa, `donanim rapor` SATA denetleyicisinin AHCI veya RAID sınıfında olduğunu gösterir. Windows kurulumunu etkileyebileceği için iç SSD'nin denetleyici kipini değiştirmeden önce mevcut ayarı kaydedin.
