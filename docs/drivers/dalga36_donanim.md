# Donanım raporu

```text
donanim rapor
donanim rapor usb
```

İki komut da tam raporu konsola gönderir. İkinci komut bir yazılabilir USB
veri bölümünün köküne `donanim.txt` de yazar. Böyle bir bölüm bulunamazsa
kabuk hata verir.

`PCI_AYGIT` satırlarında kesim:veriyolu:aygıt.işlev, vendor:device,
sınıf/alt sınıf/programlama arayüzü, kesme hattı, MSI ve MSI-X desteği
bulunur. PCI taraması çekirdeğin mevcut kesim 0 tarayıcısını kullanır.
`PCI_BAR` satırlarında onluk BDF, BAR indeksi, onaltılık adres, bayt boyu
ve tür bayrakları bulunur. `USB_AYGIT`, `USB_ARAYUZ` ve `USB_UC`
satırları, yuva numarasını yapılandırma ayrıntılarına bağlar.

UEFI açılışında rapor ACPI imzasını, adresini, boyunu ve OEM adını,
bellek haritası özetini, GOP kiplerini ve SMBIOS üretici/model/BIOS
dizgilerini içerir. CPUID işlemcinin aile ve modelini, çekirdek ise
çevrimiçi işlemci sayısını verir.
`RASTGELE CPUID rdrand rdseed` satırı donanımın bu iki komutu destekleyip
desteklemediğini ayrı ayrı `0` veya `1` olarak bildirir.

`ag phy` etkin Intel denetleyicinin taşıyıcısını, Mbps cinsinden hızını,
çift yönlülüğünü ve erişilebiliyorsa PHY BMSR taşıyıcı bitini gösterir.
`calistir_dalga36_intel` bu komutu, DHCP ve yerel HTTP dosyasıyla birlikte
OVMF'nin e1000e ve igb modellerinde sınar.

`ag durum` DHCP adresini ve DNS sunucusunu, `rota` varsayılan ağ geçidini
gösterir. Bağlantı kesildiğinde otomatik kira düşer. Bağlantı geri geldiğinde
kabuğun yeni kirayı aldığını `ag durum` ile doğrulayabilirsiniz.

```sh
make -f tests/drivers/Makefile.drivers calistir_dalga36_donanim
```
