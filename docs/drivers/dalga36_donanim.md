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

```sh
make -f tests/drivers/Makefile.drivers calistir_dalga36_donanim
```
