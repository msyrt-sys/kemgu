# Pi 4 için TFTP ile ağdan açılış

Bu tarif yalnız Pi 4 EEPROM ürün yazılımının ağdan yüklemesini kapsar.
KEMGU'nun ağ sürücüsü devreye girmeden önceki aşamadır. Örnek dosya
yolları ve IP adresleri yalıtılmış bir test hattı içindir. Bu çalışma
sırasında EEPROM veya ağ hizmeti değiştirilmedi.

## Önyükleme sırası

Mevcut EEPROM yapılandırmasını ve sürümünü kart sahibinin kaydetmesi
gerekir. Ağdan açılışı destekleyen sürümlerde `BOOT_ORDER=0xf12` sağdan
sola okunur. Önce Ethernet (2), sonra SD (1), ardından baştan deneme (f)
gelir. Geri dönüş için çalışan SD kartı ve önceki yapılandırmayı saklayın.
Seri numarası önekini kullanan varsayılan TFTP kipinde her kartın dizini,
seri numarasının düşük 32 bitinin sekiz küçük onaltılık hanesidir. Baştaki
sıfırları koruyun. Özel TFTP öneki veya MAC adresi kipi bu düzeni değiştirir.
Gerçek kart kimliğini test günlüğüne veya depoya yazmayın.

## Ayrı bir kablo için dnsmasq örneği

Sunucu tarafında `eth0` için örnek adres `192.0.2.1/24`. Hat üzerinde
ikinci bir DHCP sunucusu bulunmamalıdır. Yalnız bu arayüz kullanılır.

```ini
port=0
interface=eth0
bind-interfaces
dhcp-range=192.0.2.20,192.0.2.29,255.255.255.0,10m
dhcp-option=3
dhcp-option=6
dhcp-boot=bootcode.bin,,192.0.2.1
pxe-service=0,"Raspberry Pi Boot"
enable-tftp=eth0
tftp-root=/srv/kemgu/pi
```

`/srv/kemgu/pi/<sekiz-hane>/` altında aynı sürümden `start4.elf`,
`fixup4.dat`, `bcm2711-rpi-4-b.dtb`, `overlays/disable-bt.dtbo` ile
`make rpi_imaj` çıktısından `config.txt` ve `kernel8.img` bulunur.
Pi 4'te ilk aşama EEPROM'dadır. DHCP'deki geleneksel önyükleme adı,
Pi 4 dizinine Pi 3 ürün yazılımı koymayı gerektirmez. TFTP kökünü yalnız
okunur tutun ve bu dizine özel veri koymayın.

## Denetim

Örnek blok ayrı bir dosyaya çıkarıldığında `dnsmasq --test --conf-file=ornek.conf`
yalnız sözdizimini denetler. Gerçek kartta önce DHCP yanıtı, sonra önekli
dosya istekleri, ardından seri hatta `PLATFORM Pi 4` beklenir. DHCP var ama
TFTP yoksa sunucu adresini ve EEPROM sırasını, dosya bulunamazsa önek
kipini ve büyük küçük harfi, yükleme sonrası sessizlikte UART ve DTB'yi
kontrol edin. SD takılı olmayan ağ açılışında yerel bölüm bağlanmaz.
