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

## Kablolu ağ önyüklemesi

BIOS'ta **Network Boot**, varsa **UEFI IPv4 PXE** veya **UEFI HTTP Boot** girdisini etkinleştirin. I219-LM bağlantısını açılış sunucusunun bulunduğu yerel ağa takın. F12 ile bir kez ağdan açın. Sürekli ağdan açılış için BIOS açılış sırasına ilgili UEFI ağ girdisini koyun.

```sh
make -f tests/drivers/Makefile.drivers ag_acilis_imaj
python3 tools/donanim/ag_acilis_sunucu.py build/ag_acilis
```

Komut varsayılan olarak yerel test için `127.0.0.1` üzerinde HTTP 8080 ve TFTP 6969 dinler. Fiziksel M900 için `--bagla` ile geliştirme makinesinin M900'e bakan IPv4 adresini seçin. Firmware HTTP Boot destekliyorsa önyükleme URI'si `http://SUNUCU:8080/BOOTX64.EFI` olur. PXE için mevcut DHCP sunucusuna M900'ün MAC adresine özel TFTP sunucusu ve `BOOTX64.EFI` önyükleme adı eklenir. PXE firmware genellikle UDP 69'a bağlanır. Bu durumda mevcut yetkili DHCP/TFTP hizmeti imaj dizinini sunar. Test ağı dışındaki DHCP ayarlarını değiştirmeyin.

Doğrudan kabloyla bağlı, başka DHCP sunucusu olmayan test ağı için `tools/donanim/m900-pxe.dnsmasq.conf.ornek` dosyası kullanılabilir. Yönetim makinesinin ilgili arayüzüne `172.30.46.1/24` adresini verin ve şablondaki arayüzü ve imaj yolunu düzenleyin. Ağ yöneticisi şablonu sistemin `dnsmasq` hizmetine ekler. QEMU denetimi ise mevcut OVMF PXE/HTTP kâhiniyle, yerel TFTP ve HTTP sunucularına karşı koşar.

## AMT ve seri konsol

MEBx'e açılışta **Ctrl+P** veya BIOS'taki Intel Manageability menüsünden girin. AMT'yi ve Serial-over-LAN'ı etkinleştirin. Yönetim kimlik bilgilerini cihaz üzerinde tanımlayın. Yönetim IP adresini MEBx ekranından veya size ait DHCP sunucusundan alın.

```sh
amtterm -u admin M900_YONETIM_ADRESI
```

Parola istendiğinde MEBx'te tanımladığınız parolayı girin. KEMGU PCI 16550'yi bağladığında çekirdek iletileri ve kabuk bu konsoldan erişilebilir. Fiziksel AMT oturumu için ağda aynı yönetim adresindeki SOL ve WS-Man hizmetlerinin etkin olması gerekir.

Güç yönetimi betiği WS-Man isteği için parolayı terminalden ister. AMT TLS uç noktası için kurumunuzun sertifikasını doğrulayabilen yönetim makinesini kullanın.

```sh
python3 tools/amt/m900.py ac https://M900_YONETIM_ADRESI:16993/wsman
python3 tools/amt/m900.py kapat https://M900_YONETIM_ADRESI:16993/wsman
python3 tools/amt/m900.py yeniden-baslat https://M900_YONETIM_ADRESI:16993/wsman
python3 tools/amt/m900.py sol M900_YONETIM_ADRESI
```

Bu imajın ESP bölümünde boş `EFI/KEMGU/TANI.AC` işareti bulunur. KEMGU bu
bölüme `EFI/KEMGU/GUNLUK.TXT` yazar. Dosyada sayaç ve UTC Unix zaman
damgasıyla birlikte son dört açılış vardır. İşareti kaldırmak sonraki
açılışlarda günlük yazımını kapatır.
